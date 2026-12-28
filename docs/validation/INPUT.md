# Input, buttons, brightness, and haptics qualification

T11 verifies the human-interface hardware on the actual device variant. A
compiling driver and a device-tree node are not proof that hardware works, and
evidence from one panel or touch controller does not transfer to another. This
document records what the current device tree describes, what is missing before
any claim can be made, and what evidence each function will require.

No T11 function is qualified. Nothing in this document is a hardware result.

The runnable procedure — boot arguments per function, the log line that proves
each, the observer script, and the gate that must be passed first — is
[T11-RUN.md](T11-RUN.md).

## What the device tree currently describes

From `configs/beryllium/board.dts` and `configs/beryllium/soc.dtsi`.

### Touch

- `touch-i2c`: SDA GPIO 33, SCL GPIO 34 (qupv3_se14_i2c, north TLMM), interrupt
  GPIO 31 (bias-pull-down, rising), reset GPIO 32.
- Bootloader address `0x62`; runtime parameter and touch reporting at `0x01`.
- 10 contacts, nominal coordinates 1080 x 2246, overridden by the chip's own
  `0x78` parameters when those are non-zero.
- `features` lists `touch-novatek` and nothing else input-adjacent.

### Buttons

- `buttons`: PON `0x008` on `pm8998@0 pon@800` ("PM8998 PON"), volume-up on
  `0x0c5` (`pm8998@0 gpio@c000` gpio6, "GPIO6 of PM8998").
- Power key and volume-down both ride the PON block; volume-down is the
  RESIN_N path and has no node of its own.

### Brightness

- `backlight`: `type = "wled"`, the PMI8998 WLED sink at `0x3d900` over SPMI
  (four strings, CABC snapshot and restore, brightness registers `0x57+0x10n`).
- The ladder is defined in the driver, not the device tree:
  `drivers/board/backlight.c` sets `WLED_RAW_MIN` 12 and `WLED_RAW_MAX` 4095,
  and `drivers/board/backlight_core.h` carries the 17-point `bl_gamma_table`
  (`(i/16)^2.2`) with `bl_level_to_raw()` mapping the slider's 0–1000 onto
  `[raw_min, raw_max]`. Level 0 is dim, not black.
- Control surface: `level` 0–1000 and `auto` 0/1 sysctls, fed by
  `components/brightness/inject_brightness.c` (slider) and
  `inject_backlight.c` (display modes, side button, idle timer). Boot args
  `bl_min=`, `bl_max=`, `bl_auto=`. A `thermal_cap` governor clamps the level
  while the phone is hot, and a dimmed cap of 150 applies on the idle step.

### Haptics

- `haptic-spmi`: peripheral `0x3c0`, misc peripheral `0x209`, trim register
  `0xf3`, wave period 4878 us, vmax 2812 mV, effect
  `<0x3e 0x3e 0xbe 0xa0 0 0 0 0>`.
- Commented as matching the stock live device tree: PMI8998 buffer mode, first
  short effect, no overdrive; misc phandle to slave 2 misc@900, RC trim at 0xf3.
- The trigger path is implemented in `drivers/board/haptic.c`, in the PMI8998
  SPMI branch (line 998 onward; the AW86927 path in the same file is for a
  different phone and does not apply here). `spmi_hap_config()` writes
  VMAX/ILIM/rate/brake/effect from the device tree; `spmi_hap_tap()` runs a
  bounded playback capped at 80 ms and always leaves `PLAY` and `EN_CTL1`
  cleared, then reads back the fault status.
- Boot args select the test: `haptic=1` look-only, `2` release reset and read,
  `3` configure and load, `4` one short effect (`haptic_effect=N`), `5` route
  Darwin's "Actuator" PCM through `/dev/hakios-haptic` for the whole run.

## Gaps that block qualification

These are missing pieces, not defects in shipped behavior. Each must be settled
before the corresponding function can be qualified.

1. **Brightness has no ILED current ceiling.** The ladder, the minimum and the
   maximum are defined, but the WLED backend only ever writes the per-string
   brightness registers (`WLED_SINK_REG_BRIGHT(n)`, `0x57 + 0x10n`) and
   snapshots/restores CABC (`0x56 + 0x10n`). Nothing in
   `drivers/board/backlight.c` programs the sink's ILED / current-limit
   register, so the highest level is whatever the bootloader left behind rather
   than a value this repository chose. That is acceptable for observing
   brightness, but a qualification run should record the inherited value (or
   set one explicitly) before the maximum level is exercised and before a
   sustained-brightness test is attempted in T12.
2. **The WLED backend has never been exercised on this unit by this project's
   own evidence.** Recorded physical results exist (see
   "Prior evidence" below) but they are observations from an earlier date, not
   a re-verification against the current tree.
3. **Volume-down has no node.** It arrives through PON RESIN_N rather than a GPIO
   of its own. Any button test must therefore assert volume-down through the PON
   event source specifically, and must not treat a missing GPIO as a fault.
4. **Touch variant is unconfirmed.** The tree describes Novatek only. The panel
   and touch controller fitted to the unit under test has to be read from the
   device before results are attributed to this configuration.

## Prior evidence (not re-qualified by this document)

`hakios-xnu-kernel/Documentation/beryllium-status.md` carries observations from
**2026-12-10** in which the device owner confirmed, on physical hardware:

- physical brightness control working after the WLED/CoreBrightness fixes, with
  register and hook logs explicitly judged insufficient on their own;
- automatic brightness working, with lux calibration and settings persistence
  *not* established by that observation;
- physical vibration working with the stock buffered PMI8998 effect and
  calibration, with native logs showing startup and bounded PCM-triggered
  playback and no reported short-circuit fault;
- touch and buttons (Novatek `nt36672a`, power and volume keys) working.

These are dated, single-observer reports recorded in the status document. They
are **not** re-verification, they name no run identifier for the automatic
brightness case, and they predate the current tree. T11 therefore still requires
fresh per-function evidence under the rules below; the entries above only
establish that the hardware and the backends have worked at some point, and they
are the reason brightness and haptics are *not* listed as unsupported.

## Rules that apply to every T11 test

- Panel and touch variant is established first; a result is only meaningful for
  the variant actually fitted.
- **Novatek evidence must never be generalized to FocalTech.** A passing Novatek
  test says nothing about a FocalTech unit, and no FocalTech support may be
  claimed from Novatek results.
- Each function is qualified separately. A working touchscreen does not qualify
  buttons, brightness, or haptics.
- Physical functional checks require observer confirmation *and* matching event
  logs. Either alone is insufficient: an observer can misremember which screen
  they were on, and a log can record an event that produced no visible effect.
- Power and reboot behavior are exercised through the documented safe paths;
  a button test that leaves the device in an unrecoverable state is a failed
  test regardless of whether the button itself worked.
- T11 interaction testing depends on T10. Full interaction checks cannot be
  claimed before the Settings/UI milestone has an authenticated, observed,
  smooth-responsiveness result.

## Evidence each function will require

| Function | Configuration readiness | Evidence required |
| --- | --- | --- |
| Touch | Described (address, IRQ, reset, contacts) | Variant read from device; pointer events in log matching observer touches at known screen coordinates; no stuck contacts |
| Power key | Described (PON `0x008`) | Event log entry per press; observed screen on/off or menu behavior per press |
| Volume up | Described (GPIO6 `0x0c5`) | Event log entry per press; observed volume or boot-menu movement |
| Volume down | Described only via PON RESIN_N | Event log entry from the PON source per press; observed effect; explicitly not reported as a missing GPIO |
| Brightness | Backend complete (ladder 12–4095 over 0–1000, gamma table, `level`/`auto` sysctls); ILED current ceiling not programmed by this driver | Observed panel brightness at a recorded level set 0 / 250 / 500 / 750 / 1000, the inherited-or-set current limit recorded before the maximum is used, matching `backlight: wled:` log per step, and automatic-brightness behaviour under a recorded lux change |
| Haptics | Backend complete (PMI8998 SPMI `spmi_hap_config()` + bounded `spmi_hap_tap()`, `haptic=1..5`) | Observed vibration per request with the boot arg and effect in the record, matching `haptic: spmi` log, and no reported short-circuit/status fault after playback |

## Unsupported variants

FocalTech touch is **not supported and not claimed**. No evidence for it exists
in this repository, and Novatek results are not evidence for it. Any other panel
variant likewise remains unqualified until it is separately tested and recorded
here.
