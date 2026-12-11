# POCO F1 status

**Reviewed 2026-12-11; experimental, not daily-driver ready.** This page summarizes existing workspace reports, not a new hardware qualification. See [validation boundaries](validation/VALIDATION.md).

## Reported hardware progress

- **Boot:** `fastboot boot` through UEFI/OpenDuet and `loader.efi` into XNU, with eight CPU cores, CPU frequency control, and DDR control reported.
- **Display/GPU:** 1080 × 2246 output and Adreno 630 Metal rendering via HakiOS graphics components. iOS 27 remains laggy. Boot, rendering activity, and a healthy interactive UI are separate claims.
- **Input:** Novatek NT36672A touch and power/volume buttons reported working. FocalTech-equipped POCO F1 variants are not qualified by those results.
- **Brightness:** PMI8998 WLED hardware backend and brightness injection reported working (`backlight=2 bl_backend=wled`).
- **Haptics:** PMI8998 LRA vibration physically reported (`haptic=5`).
- **Storage:** Native UFS and persistent APFS data experiments verified a marker and xattr across boots. A later runtime probe produced neither a captured PASS nor FAIL; independent readback verified the data but does not retroactively make that runtime probe pass.
- **Battery/thermal:** Enabled in bring-up; full charging/discharging cycles, sustained load, and long-term thermal safety are not qualified.

## Blocked or incomplete

| Area | Current limitation |
| --- | --- |
| iOS 27 UI | SpringBoard samples show LaunchServices lock/reseed waits; this is not proof of permanent deadlock or a single root cause |
| LaunchServices persistence | Init retained the labeled database state, but readback did not establish a completed reusable LaunchServices database |
| Wi-Fi | SDM845 remoteproc preparation progresses, but modem loading / ath10k bring-up remains blocked |
| Bluetooth | UART clocks, power, FIFO configuration, and internal loopback improved; controller response and pairing remain unverified |
| Audio | POCO F1 uses TAS2559, not Mi 8's TAS2557; speaker/microphone path is not ported |
| Cellular / cameras / GPS | Not enabled |
| Reproducibility | Source patches and board inputs exported; clean replay verified, complete clean build and sanitized-export hardware tests not yet performed |

## Diagnostics and shutdown

Earlier physical runs showed console-related teardown panics. A revised terminal console-output gate and an opt-in loader final-log capture were subsequently exercised on hardware. One bounded returned log established timer expiry and no earlier console panic indicators in that captured log. This does **not** qualify every shutdown, crash, power-loss, or UI path.

Native periodic UFS snapshots can miss late teardown after UFS quiescence. Missing fresh panic records alone is not proof of a panic-free run. The legacy `logdump` logger is unsafe here because that partition is live Android `/metadata`.

## Next milestones

1. Complete component-level license review and clean-build qualification of the exported source/config changes.
2. Complete LaunchServices/UI diagnosis with authenticated logs and explicit interactive checks.
3. Regress persistent data and normal shutdown without reseeding existing data.
4. Verify WCN3990 controller communication, then networking/pairing independently.
5. Port and qualify the POCO-specific audio path.

These are development goals, not promises of supported functionality.
