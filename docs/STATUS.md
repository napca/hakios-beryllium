# POCO F1 status

**Reviewed 2026-12-26 (offline evidence update); experimental, not daily-driver ready.** This page summarizes workspace evidence reviewed offline, not a new hardware qualification by this audit. See [validation boundaries](validation/VALIDATION.md).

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
| iOS 27 UI | Latest RAM capture restored SpringBoard/Preferences diagnostics and active compositor traces, but no observer was watching. `Preferences[386]` was killed by runningboardd with `0x8badf00d`; replacement `Preferences[407]` was traced with a 2.28 s first wake latency and 342 main-loop turns. Repeated responsive Settings/Home cycles and authenticated return remain unqualified |
| LaunchServices persistence | Init retained the labeled database state, but readback did not establish a completed reusable LaunchServices database |
| Wi-Fi | SDM845 remoteproc preparation progresses, but modem loading / ath10k bring-up remains blocked |
| Bluetooth | UART clocks, power, FIFO configuration, and internal loopback improved; controller response and pairing remain unverified |
| Audio | POCO F1 uses TAS2559, not Mi 8's TAS2557; speaker/microphone path is not ported |
| Cellular / cameras / GPS | Not enabled |
| Reproducibility | Refreshed source replay verifies 364 kernel and 5 OpenCore files. A fresh assembled public kernel and subsequent board-data updates compile/link with cctools and Wi-Fi backend `none`, using local SDK/dependencies; public loader also compiles/links. The tools suite, including the chip-address architecture assertion, and focused board/USB/modem suites pass. Full workbench is being rechecked. Optional ath10k Linux 7.0.14 inputs are pinned per file and its clean host component rebuild with cctools succeeded from the checksum-verified archive. Complete system rebuild and sanitized-export hardware qualification remain open |

## Diagnostics and shutdown

Earlier physical runs showed console-related teardown panics. A revised terminal console-output gate and an opt-in loader final-log capture were subsequently exercised on hardware. One bounded returned log established timer expiry and no earlier console panic indicators in that captured log. This does **not** qualify every shutdown, crash, power-loss, or UI path.

Native periodic UFS snapshots can miss late teardown after UFS quiescence. Missing fresh panic records alone is not proof of a panic-free run. The legacy `logdump` logger is unsafe here because that partition is live Android `/metadata`.

## Next milestones

1. Qualify counted responsive Settings transitions on a fresh candidate with explicit authorization and an owner-present observer, addressing the observed Preferences watchdog kill and slow first wake; authenticate loader return. Never reuse an attempted image (candidates 01–08 are consumed).
2. Complete full host regression, [component provenance review](legal/COMPONENTS.md) and full-system build qualification. The refreshed source includes callback, inventory, configuration/reference, pruning, test-path and board-data repairs for SMEM/mailbox/RPMh, modem controls, audio SMMU/TLMM tiles and USB mappings/loader ownership identity. Passing source/host checks do not qualify hardware ownership or operation.
3. Regress persistent data and normal shutdown without reseeding existing data.
4. Verify WCN3990 controller communication, then networking/pairing independently.
5. Port and qualify the POCO-specific audio path.

These are development goals, not promises of supported functionality.
