# T12 run procedure — battery, charging, thermal

This is the runnable procedure for T12. It says how a run is prepared, which
boot arguments each part needs, which log lines and sysctls carry the evidence,
and what the observer must state. It does **not** qualify anything: T12 stays
`[ ]` until every part below has a recorded run that satisfies its own evidence
row.

It also states, before anything else, the one thing that makes T12 different
from T11: **XNU does not program the charger on this phone.** What follows can
observe charging and read the thermal sensors, and can hold the processor rows
back when the phone gets hot. It cannot set a charge current, a termination
voltage or a JEITA window, because no code in this tree does.

## What this procedure inherits

The run mechanics are the ones already used for the T10 attempts, the storage
probe, and [T11-RUN.md](T11-RUN.md):

- A fresh, never-attempted candidate in a private run directory, bound by exact
  hashes (payload, config, kernel, root, identity, resident image).
- One bounded RAM boot: `fastboot boot resident.img` (RAM only), then
  `fastboot stage run-payload.bin` and `fastboot oem run`. Nothing is flashed.
- `Misc.Debug.ReturnAfter=0` in the configuration and exactly one
  `loader_return_after=<60–300>` on the kernel command line
  ([firmware-storage-probe-beryllium.md](https://github.com/napca/hakios-xnu-kernel/blob/61c0ff3c878528333f812cd96d05c0fea8df4c57/Documentation/firmware-storage-probe-beryllium.md)).
- Read-only guards in every boot argument set: `ufs_write=0`, `ufs_oops_log=0`,
  `var_apfs=0`. The protected regions (`oops`, `logdump`, `boot`) are read back
  before and after and must be byte-identical.
- Recovery to the rooted Android `beryllium` boot is verified after the window,
  and the run is recorded as such even when the return banner is absent.

A T12 run is a **new** run: it may not reuse a consumed T10 or T11 candidate.

## Gate that applies to every part here

The physical run is gated exactly as T10 and T11 are: an independent read-only
review of the exact candidate, then the owner's explicit authorization naming
that candidate's hashes, the empty diagnostic write ranges, the bounded
duration, and the recovery conditions, and an owner-present observer. Without
all three, no part below may be recorded as tested.

## What charging is, and is not, in this tree

`drivers/board/battery.c` says it in its own header: the battery comes from
either the resident UEFI (`battery-uefi`) or a read-only PMI8998 fuel gauge
(`battery-pmi8998`), and **neither path programs charger configuration**. On a
phone whose charger sits behind the audio DSP (PMIC GLINK), the resident UEFI
carries Qualcomm's charger drivers and XNU only consumes a read-only cache:

- the loader's cache is `struct loader_battery` (magic `RDWRBATT!`, `0x2154544142574452`)
  at page size `0x4000`, with `soc_percent`, `voltage_mv`, `current_ma`,
  `temperature_c`, `charger_action`, `polls`, `failures`;
- `battery_charger_action` (`_kern.hakios.battery_charger_action`) is the *last
  Qualcomm charger action*, for diagnostics — a firmware decision, not ours.

So a T12 charging result is a statement about **what the firmware did and
whether our telemetry agreed with it**, never about a limit we imposed. Charge
current limits, termination and JEITA protection remain firmware-owned and
unverified by this project until someone reads them out on purpose.

## Phase 0 — establish which telemetry source answers

Nothing else is meaningful before this, because a reading from the UEFI cache
and a reading from the PMI8998 fuel gauge are different evidence.

Boot arguments: the guards, plus `battery=1` and no other change.

- `battery-pmi8998` announces `battery: PMI8998 fuel gauge on SPMI (soc ch %u,
  info ch %u); polling every 5 seconds` (`drivers/board/battery.c:647`).
- The UEFI path announces `battery: Qualcomm UEFI cache at pa %#llx; polling
  every 5 seconds` (`:636`), and a bad cache says so at `:632`.
- With no shared page at all, `battery: xnuloader did not provide
  battery_shared_pa` (`:653`) — that is "no telemetry", not "battery absent".

Record: which of those lines appeared, the `soc ch`/`info ch` numbers if the
fuel gauge answered, and `_kern.hakios.battery_from_dsp` (1 when the values come
from the audio DSP's battery manager). Then confirm the source is alive:

- a source that goes silent for `BATTERY_QUIET_SECONDS` (60 s) is treated as
  quiet and its temperature becomes `-273`
  (`battery: nothing new from %s for %d s: ...`, `:159`); it says so when the
  news returns (`:162`). A run that shows either line must record it.

## Phase 1 — battery telemetry at defined states

Boot arguments: the guards, `battery=1`, and for the richest log `adsp=1
battmgr=2` **only if the ADSP is already up in that candidate** — see the
limitation at the end. Without the ADSP, the fuel gauge or UEFI cache path is
the evidence.

The once-per-run baselines:

- `battery: fg soc=%d.%02d%% vb=%u mV ib=%d mA temp=%d.%02d C ext=%d st=%d`
  (`:597`, once, fuel-gauge path only);
- `battery: SOC=%d%%%s, V=%d mV, I=%d mA, T=%d C, battery=%d charger=%d
  charging=%d action=%d (%llu reads, %llu failed)` (`:469`, every 12 polls = 60 s);
- `battery: fg read failed: %s` (`:562`) counts as a failed read and must be
  quoted if present.

The sysctls to sample at each state, read-only:

| sysctl | meaning |
| --- | --- |
| `_kern.hakios.battery_soc` | state of charge, 0..100, or -1 unknown |
| `_kern.hakios.battery_voltage_mv` | pack voltage, or -1 |
| `_kern.hakios.battery_current_ma` | firmware's current (positive = leaving the cell) |
| `_kern.hakios.battery_temperature_c` | firmware's temperature, `-273` when quiet |
| `_kern.hakios.battery_present` | 1 if firmware says a battery is there |
| `_kern.hakios.battery_charger_present` | 1 if an attached charger is reported |
| `_kern.hakios.battery_charging` | 1 while an attached charger charges a non-full cell |
| `_kern.hakios.battery_charger_action` | last Qualcomm charger action (diagnostic) |
| `_kern.hakios.battery_soc_estimated` | 1 when the percentage came from the voltage |
| `_kern.hakios.battery_shown` | what iOS is shown, tenths of a percent |
| `_kern.hakios.battery_minutes` | time remaining, or until full |
| `_kern.hakios.battery_average_ma` | the average the time figure came from |
| `_kern.hakios.battery_full_uah` / `battery_design_uah` / `battery_cycles` | gauge-learned capacity, design capacity, cycles |

The percentage is not taken on trust. `drivers/board/battery_core.h` judges the
firmware's figure against the open-circuit voltage (`bat_ocv_mv`,
`bat_tenths_at`, `BAT_R_MOHM` 80 mOhm, `bat_ocv_table[]` 3400 mV → 0 ‰ up to
4380 mV → 1000 ‰), takes the firmware's number only within
`BAT_AGREE_TENTHS` (15 points), and otherwise believes the voltage — which is
why `battery_soc_estimated` exists and why it must be recorded rather than
skipped.

Observer script, with the phone at rest on a table and nothing running:

1. Wired to a charger: read the table above once a minute for five minutes.
   State whether the percentage rose or stayed, and whether the panel's battery
   indicator agreed.
2. Unplugged and idle: read the table once a minute for five minutes. State
   whether the percentage fell or stayed.
3. State the phone's starting percentage aloud before step 1 and the finishing
   one after step 2, so the two halves can be checked against the logs.

Pass requires: a source established in phase 0, `battery_present == 1`, a
temperature that is neither `-273` nor absurd, `battery_charger_present` /
`battery_charging` changing with the cable, the observed direction matching the
logged direction in both halves, no `fg read failed` line, and no quiet line.
A percentage that moves the wrong way while the current says otherwise is a
failure of the estimate, not a rounding matter, and must be recorded as such.

## Phase 2 — charging: observed, not controlled

There is nothing to configure here, so this phase is shorter and its claim is
narrower.

Boot arguments: the guards plus `battery=1` (and `adsp=1 battmgr=2` only under
the same ADSP caveat). While the charger is attached the DSP's battery manager,
if it is asked, answers with `adsp: battmgr: %s capacity %u (hundredths of a
percent), status %u, present %u, %d uV, %d uA, temperature %d ...`
(`drivers/board/adsp.c:3190`), `adsp: battmgr: full charge %u uAh, as designed
%u uAh, %u cycles` (`:3195`), and per-property lines with `battmgr=2`
(`adsp: battmgr: battery property %u: %s %u (%d)`, `:3137`). If the DSP never
opened the channel it says `adsp: battmgr: the DSP has not opened
PMIC_RTR_ADSP_APPS: nothing is asked` (`:3124`) — that is a missing path, not a
charging fault.

Observer script:

1. Plug in and state, per minute for five minutes: whether the charge indicator
   moved, whether the phone got noticeably warm at the port or the middle, and
   whether anything on screen said "not charging".
2. Unplug, state the same for two minutes.
3. Leave the cable out and confirm the phone still boots to Android afterwards.

Pass requires: charging state reported by telemetry matching what the observer
saw, temperature staying within the range the fuel gauge reported at the start
plus a recorded margin, no thermal-threshold trip during the five minutes, and
recovery intact. **Nothing in this phase may be reported as "charging limits
verified"** — no limit was written by us, and the firmware's own are not read by
this procedure.

## Phase 3 — thermal, looking only

Boot arguments: the guards, `battery=1`, and `thermal=1` (which is also the
default).

- At start: `thermal: %s: trip %d.%d C, clear %d.%d C, critical %d.%d C; the
  groups at rows %s, floors %s (thermal=1: looking only)`
  (`drivers/board/thermal.c:436`) — the board, the three thresholds, the rows
  and the floors.
- Every look (default 1 s, `th_period_ms=` 100..10000): `tl: h at %llu hottest
  %d sensor %u limit %s asked %s gpu %u` (`:193`), which carries the hottest
  sensor in tenths of a degree and what the hardware says its limits are.
- Every ten looks: `thermal: hottest sensor %s C (thermal=1: looking only)`
  (`:305`).
- `thermal: this board's file has no thermal { } ...: nothing read` (`:372`)
  means the board file did not merge — a candidate defect, not a cool phone.

Sysctls: `_hw.thermal.hottest` (int, tenths of a degree), `_hw.thermal.step`,
`_hw.thermal.most` — all read-only.

Observer script:

1. Idle for two minutes with the screen on. Read `_hw.thermal.hottest` each
   minute and state whether the phone felt warm.
2. Run something sustained (the observer's choice, stated), for two minutes.
   Read the same value each minute and state the same.
3. Stop, and read once more after one minute of rest.

Pass requires: `thermal.hottest` responding in the expected direction to load,
values within a plausible band rather than a constant, no silent-sensor line
unless the run explains it, and `thermal.step == 0` throughout — in look-only
mode nothing may be held back.

## Phase 4 — thermal holding the rows back

Boot arguments: the guards, `battery=1`, `thermal=2`, and — for a run that is
meant to produce a *deterministic* transition rather than waiting for the phone
to get hot — an explicit set of thresholds, e.g. `th_trip=450 th_clear=400
th_critical=700 th_period_ms=200`.

The defaults are trip 70.0 °C, clear 62.0 °C, critical 95.0 °C
(`policy = { 700, 620, 950 }`); they must satisfy
`0 <= th_clear < th_trip < th_critical <= 1250`, or the driver says
`thermal: 0 <= th_clear < th_trip < th_critical <= %d does not hold (%d, %d,
%d): the defaults` (`:403`) and uses the defaults anyway.

- A transition is `thermal: %s C: held back %u of %u (rows %s)` (`:297`), one
  per step change.
- A sensor that answered before and is now silent holds the step:
  `thermal: %u sensor%s that answered before %s silent: held back %u of %u,
  nothing given back until every one answers again` (`:284`).
- At the run's end `thermal: at the run's end: the groups back at rows %s`
  (`:465`) proves the rows were given back.
- `thermal: group %u: the hardware is not in charge of its clock: looked at,
  never held back` (`:426`) means that group cannot be held back at all and must
  be recorded as such.

The thresholds are also writable at run time through `_hw.thermal.trip`,
`.clear` and `.critical` (0..1250; anything else is `EINVAL` and the old value
stays). That is how a run changes the window without another boot, and a write
that returns an error must be recorded rather than ignored.

Observer script:

1. With the low thresholds above, start the same sustained load as phase 3 and
   state when the phone first felt warm, and whether the interface stayed
   responsive enough to notice — slowness here is the row being held back, and
   is expected, not a defect.
2. Stop the load and wait for the clear threshold. State whether the interface
   returned to its earlier speed.
3. Read `_hw.thermal.step` and `_hw.thermal.most` at each of those moments.

Pass requires: a `held back` line at or just after the trip threshold with
`step` rising as `hottest` crosses it, a give-back as it falls below clear,
`thermal: at the run's end: the groups back at rows %s` at the end of the run,
no threshold-ordering warning, and no case where the phone had to be
power-cycled. **Holding rows back is a safety function: a run where the phone
got hot and `step` stayed 0 has failed, whatever else looked well.**

## Recording the run

Every T12 run records, in one place: the candidate hashes, the exact boot
argument string, the duration and the return result (banner present or absent),
the telemetry source established in phase 0, the sysctl table sampled at each
state, the log extracts quoted above, the observer's verbatim statements, the
protected-region readbacks before and after, and the recovery result.

## What this procedure cannot claim

- **Charging limits, termination and JEITA.** They are firmware-owned; this
  tree never writes them. A T12 result may say "the firmware charged, and our
  telemetry and the observer agreed about it", and nothing stronger.
- **The audio-DSP battery manager path** (`adsp=1`, `battmgr=`) depends on ADSP
  bring-up, which is T15 and is not yet qualified. A T12 run that wants those
  lines must say the ADSP path is unqualified evidence.
- **Long-term behaviour.** A five-minute observation at each state says nothing
  about a night of charging, a full discharge, or sustained heat.
  [ARCHITECTURE.md](../../ARCHITECTURE.md) already puts long-term qualification
  outside T12's completion evidence; this procedure does not weaken that.
- **Anything needing an authenticated, smooth UI.** A T12 run that wants the
  observer to read a charge indicator or feel for slowness is reading the
  interface, and that part is only as good as T10 ([UI.md](UI.md)).
