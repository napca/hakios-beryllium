# T11 run procedure — touch, buttons, brightness, haptics

This is the runnable procedure for T11. It says how a run is prepared, which
boot arguments each function needs, which log lines prove the driver acted, and
what the observer must state. It does **not** qualify anything: T11 stays `[ ]`
until every function below has a recorded run that satisfies its own evidence
row. See [INPUT.md](INPUT.md) for the device-tree description, the blocking
gaps, and the unsupported variants.

## What this procedure inherits

The run mechanics are not new. They are the ones already used for the T10
attempts and for the storage probe:

- A fresh, never-attempted candidate in a private run directory, bound by exact
  hashes (payload, config, kernel, root, identity, resident image).
- One bounded RAM boot: `fastboot boot resident.img` (RAM only), then
  `fastboot stage run-payload.bin` and `fastboot oem run`. Nothing is flashed.
- `Misc.Debug.ReturnAfter=0` in the configuration and exactly one
  `loader_return_after=<60–300>` on the kernel command line, so the loader takes
  control back inside a bounded window
  ([firmware-storage-probe-beryllium.md](https://github.com/napca/hakios-xnu-kernel/blob/61c0ff3c878528333f812cd96d05c0fea8df4c57/Documentation/firmware-storage-probe-beryllium.md)).
- Read-only guards in every boot argument set: `ufs_write=0`, `ufs_oops_log=0`,
  `var_apfs=0`. The protected regions (`oops`, `logdump`, `boot`) are read back
  before and after and must be byte-identical.
- Recovery to the rooted Android `beryllium` boot is verified after the window,
  and the run is recorded as such even when the return banner is absent.

A T11 run is a **new** run: it may not reuse a T10 candidate that is already
consumed, and it may not reuse a T11 run directory.

## Gate that applies to every function here

The physical run itself is gated exactly as T10 is: an independent read-only
review of the exact candidate, then the owner's explicit authorization naming
that candidate's hashes, the empty diagnostic write ranges, the bounded
duration, and the recovery conditions, and an owner-present observer. Without
all three, no function below may be recorded as tested.

## Phase 0 — establish the fitted variant first

Nothing else is meaningful before this, because Novatek evidence says nothing
about a FocalTech unit ([INPUT.md](INPUT.md#unsupported-variants)).

Boot arguments: `touchscreen=-1 nvt_trace=1` plus the read-only guards.

- `touchscreen=-1` makes the touch driver look only: it logs
  `novatek: touchscreen=-1: looking only` and
  `novatek: touchscreen=-1: nothing powered, configured or written`, and touches
  nothing.
- The identity line is `novatek: params at 0x%02x: %u x %u, max_touches=%u,
  irq_type=%u, chip_id=0x%02x` (`drivers/board/novatek_ts.c:436`). The
  `chip_id` and the reported resolution in **that** line are the variant record.
- A failed read is `novatek: no response at 0x%02x (%s); bootloader 0x%02x
  ack=%s` (`:431`), and an unknown id is warned about at `:439`. Either one is
  "variant not established", not "touch works".

Record: the exact `chip_id`, resolution, `max_touches`, and `irq_type` strings
from the log, plus the candidate hashes. If the variant is not Novatek, stop:
T11 touch is unqualified and no further touch step may be run.

## Phase 1 — touch

Boot arguments: `touchscreen=1 nvt_trace=1` plus the guards.

- The driver configures step by step and logs each one: pin dump (`:363`),
  reset and interrupt setup (`:462`), reset pulse (`:482`), parameter read
  (`:487`).
- The pointer evidence is `novatek: finger %u down at %u, %u (of %u x %u)`
  (`:325`). An invalid report is logged at `:566` and counts against the run.

Observer script (the observer must be told these coordinates in advance, using
the resolution recorded in phase 0):

1. Touch the four corners and the centre, one at a time, holding each for about
   a second. State which corner, in order, and whether anything on screen
   reacted.
2. Draw one slow horizontal line across the middle and one slow diagonal.
   State whether the line appeared under the finger without gaps or jumps.
3. Press two fingers about 10 cm apart and move them together and apart. State
   whether the reported contacts tracked the fingers.
4. Release everything and wait 10 s. State whether any contact stayed stuck.

Pass requires, for this run only: a `finger ... down` line per observed touch
with coordinates inside the reported resolution and consistent with where the
observer touched, multi-touch contacts reported for step 3, no stuck contact
after step 4, and no invalid-report lines.

## Phase 2 — buttons

Boot arguments: `buttons=1` (or `touchscreen=1` with no `buttons=`, which starts
both) plus the guards. `buttons_steps=1..5` stops the driver after that step; use
`buttons_steps=4` once to record how the keys' inputs are set up before a real
press run.

- The block is described as `buttons: ... a power-on block of %s: power in bit
  %u of its status, volume down in bit %u` (`drivers/board/buttons.c:423`), with
  the status/edge dump at `:446` and the volume-up pin setup at `:475`.
- Each press is `buttons: %s PRESSED at %s` (`:266`) and each release
  `buttons: %s released at %s, after %llu ms` (`:269`). A power press that wakes
  the phone is `buttons: power PRESSED to wake the system (released before it
  was awake)` (`:327`).
- The run record line is `buttons: so far %u presses of power, %u of volume up,
  %u of volume down; ... %llu reads of the bus` (`:492`).

**Volume-down is the PON RESIN_N path and has no node of its own**
([INPUT.md](INPUT.md#buttons)). A volume-down press must appear as a volume-down
event in this log; an absent event is reported as "no RESIN_N event observed",
never as "the GPIO is missing".

Observer script, in this order, with the count stated aloud each time:

1. Power: three short presses (~200 ms) and three long presses (~2 s). State
   what the screen did for each.
2. Volume up: five presses. State whether the volume or a screen indicator moved
   each time.
3. Volume down: five presses. Same statement.
4. Power for 2 s until a menu or power-off prompt appears, then abandon it with
   volume-down or by dismissing on screen, and confirm the phone is still
   running.

Pass requires a `PRESSED`/`released` pair per press with a plausible duration,
the tally line matching what the observer counted, and no case where the phone
had to be power-cycled to recover. A button test that leaves the device
unrecoverable fails regardless of the button's behaviour.

## Phase 3 — brightness

Boot arguments: `backlight=2 bl_level=600` plus the guards. `backlight=2` is the
live WLED backend; `backlight=1` is look-only and must not be used for a
qualification run.

- The backend announces itself with `backlight: wled: channel %d (%#x), initial
  brightness %u (owner %u)` (`drivers/board/backlight.c:481`) and each update
  with `backlight: wled: wrote %u` (`:372`).
- **The inherited current limit must be recorded before the maximum is used.**
  That is `backlight: wled: current limit left at sink %#x, strings %u %u %u %u
  of %u (not written)` (`:484`). If the log instead says `backlight: wled:
  current limit not readable; the full brightness range is assumed` (`:487`),
  the run must say so and the level-1000 result is only meaningful with that
  caveat.
- The ceiling that follows from the inherited limit is why the observed
  brightness at level 1000 may be below full scale; the ceiling itself is
  computed from those registers and is not a measurement.

Observer script, with the phone handed over untouched between steps:

1. For each level in 0, 250, 500, 750, 1000: set
   `sysctl _hw_backlight.level=<level>`, wait 2 s, and state whether the panel
   got brighter, dimmer, or stayed the same, and whether it is still legible.
2. Set `_hw_backlight.auto=1`, cover the light sensor with a hand, then uncover
   it. State whether the panel brightness changed in the expected direction.

Each step produces `backlight: sysctl level=%u auto=%u power=%u`
(`:957`) and a `wrote` line. Pass requires the observed direction to match the
level order, no step where the screen went blank or unresponsive, and the
current-limit line (or its unreadable variant) quoted in the record.

## Phase 4 — haptics

Boot arguments: the guards, plus one of `haptic=1`, `2`, `3`, `4`, `5`, in that
order:

- `1` look only, `2` release reset and read, `3` configure and load, `4` one
  short effect (`haptic_effect=N`, default 1 = Android's effect 0), `5` route
  Darwin's Actuator PCM through `/dev/hakios-haptic` for the whole run.

Driver lines: `haptic: spmi: PMI8998 haptics %#x ch %u ready (level %u)`
(`drivers/board/haptic.c:1204`), `haptic: spmi buffer configured: rate %u trim
%#x, %u mV, no overdrive` (`:1116`), `haptic: spmi: test tap done` (`:1222`),
and the post-playback readback `haptic: spmi: bounded buffer playback ended
(status %#x, fault %u)` (`:1140`). A fault is `haptic: spmi fault status %#x
(%s)` (`:1081`) and fails the step.

Only the `haptic: spmi` prefixed lines are Poco F1 evidence. The AW86927 lines
in the same file belong to a different phone and must not be quoted.

Observer script: for `haptic=4`, state whether a single short vibration was felt
and roughly how strong it was, once per effect value tried. For `haptic=5`,
trigger a system vibration from the UI and state whether it was felt. A step
"passes" only with a felt vibration, the matching `spmi` log line, and no fault
status.

## Recording the run

Every T11 run records, in one place: the candidate hashes, the exact boot
argument string, the duration and the return result (banner present or absent),
the per-phase log extracts quoted above, the observer's verbatim statements,
the protected-region readbacks before and after, and the recovery result. A
function is qualified only for the variant recorded in phase 0 and only for the
run that produced that evidence.

## Interaction checks that need T10

Brightness and haptics steps above need the UI only to *see* an effect. Anything
that depends on Settings being open, on scrolling a list, or on repeated
navigation is a T10 interaction check and cannot be claimed from these phases
until T10 has an authenticated, observer-confirmed, smooth-responsiveness
result ([UI.md](UI.md)).
