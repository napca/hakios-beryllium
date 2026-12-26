# Hakios Poco F1 (`beryllium`) Architecture and Engineering Roadmap

**Status:** Proposed architecture for review; no implementation work is included in this phase.  
**Source of truth:** the completed read-only repository audit and existing project documentation.  
**Target:** Xiaomi Poco F1 (`beryllium`).

## 1. Evidence baseline and completion boundary

Existing reports state that private experimental images have reached Darwin and an iOS userland on the Poco F1, with a working 0.7.5 embedded-payload path. They also state that the iOS 27 UI remains frozen or laggy, that several kernel/userspace experiments did not resolve it, and that one unstick-enabled run reportedly rebooted after about eight minutes without a captured Darwin crash log. These are historical private-workspace observations, not a qualification of the public export and not new tests performed by this roadmap.

Existing documentation reports a fresh public kernel compile/link and verified source replay, while explicitly disclaiming a complete clean system build and sanitized-export hardware qualification. The current outer repository and nested kernel/runtime checkouts contain uncommitted work; a tested binary must be tied to its exact source state before conclusions are reused.

The roadmap treats the following as separate evidence levels:

1. Static source inspection.
2. Patch replay and device-tree/config validation.
3. Host compilation and image generation.
4. UEFI discovery/loading of the exact kernel and system images.
5. Physical Poco F1 boot and entry into the intended operating environment.
6. Interactive and hardware-function qualification.

Compilation, image generation, UEFI recognition, or a logo/display transition is not completion. Physical boot testing and captured evidence are mandatory.

## 2. Proposed system architecture

```text
Poco F1 bootloader / fastboot boot
        |
        v
Poco F1 OpenDuet/UEFI + device-specific platform/display initialization
        |
        v
Hakios loader.efi + beryllium boot configuration/DTB payload
        |
        +--> XNU/HakiOS arm64 kernel payload (beryllium board/drivers)
        +--> boot APFS / ramdisk and Darwin root/system APFS image
        |
        v
Darwin kernel + IOKit/board drivers + userspace launch/init
        |
        +--> Display/GPU/Arcturus userspace and Metal
        +--> Input, brightness, haptics, power/thermal
        +--> UFS/storage and persistent data (when explicitly authorized)
        +--> Optional post-boot WCN3990/audio and other peripherals
```

The outer `hakios-beryllium` repository remains the source-export, board-definition, documentation, and replay-verification layer. The HakiOS kernel/XNU work belongs in the pinned kernel source workflow; OpenCore/OpenDuet work belongs in the boot-tools source workflow. Device-specific beryllium definitions, firmware references, and identity/configuration inputs must not be silently replaced with another device's values.

## 3. Component reuse versus beryllium-specific adaptation

| Component | Reusable basis | Required Poco F1-specific work / boundary |
| --- | --- | --- |
| XNU arm64, HakiOS kernel core, scheduler, VM, IOKit infrastructure | Shared upstream HakiOS/XNU | Build configuration, early platform handoff, memory layout, and board-driver integration must be qualified for beryllium; no assumption from another SDM845 device is proof. |
| Device-tree infrastructure and public board files | Existing `configs/beryllium/board.dts` and `soc.dtsi` | Validate against the target phone's live DTB and exact panel/touch variant; preserve private storage identity outside the public export. |
| Boot/UEFI and loader | Existing OpenCore/OpenDuet tooling and report of a 0.8.1 framebuffer handoff | Exact OpenDuet/loader/kernel payload pairing, DTB/config binding, verified image loading, and physical boot must be demonstrated; the hung 0.8.1 push-boot attempt is not a qualified path. |
| Display/framebuffer | Reported 1080×2246 output and Adreno 630 render path | Display pipeline, GPU/Arcturus integration, and userspace behavior must be tied to exact artifacts; persistent UI freeze is unresolved. |
| Storage/APFS | Shared APFS/storage code and reported persistence experiments | Owner-specific GPT identity, bounds, protected ranges, and write policy are required; public zeroed GUIDs are deliberately unconfigured, not a usable identity. |
| Firmware | Locally present A630/WCN3990/ADSP/modem files | Firmware provenance, matching device/version, loading ownership, and functional operation remain unverified by this audit. |
| Input, brightness, haptics, battery/thermal | Existing HakiOS concepts plus private beryllium bring-up reports | Confirm exact hardware variant and test each function on hardware; FocalTech/touch variants and sustained thermal/charging behavior are unqualified. |
| Wi-Fi/Bluetooth/audio/cellular/cameras/GPS | Not proven reusable for POCO | WCN3990, hardware pairing, POCO-specific TAS2559/WCD9340/ADSP audio, and other peripherals require dedicated adaptation and qualification. Presence of firmware or code is not support. |
| Userspace/UI integration | Locally supplied iOS 27 and separate iOS 16.5 experiment inputs | Exact restore-image and identity pairing, system-image correctness, launch/UI health, and persistence must be qualified; no generic “iOS 27” label is a reproducible input pin. |

**Rule:** reusable infrastructure is not permission to transfer hardware-specific register values, addresses, firmware assumptions, panel data, partition identities, or initialization sequences from Mi 8, fajita, dipper, Pixel 7, or any other device.

## 4. Mandatory boot path versus post-boot functionality

### Mandatory to reach the intended operating environment

- A reproducible, beryllium-specific kernel payload built from an identified source state.
- A validated beryllium boot image containing the correct UEFI/loader, kernel, DTB/config, identity, and boot/system images.
- UEFI successfully locating, authenticating/size-checking, and loading the kernel and system images.
- Physical Poco F1 boot through that UEFI path.
- Sufficient early boot drivers: memory/platform handoff, display/framebuffer, storage access needed by the chosen boot/root model, and whatever minimum input/power support is needed to confirm the environment is live.
- Captured evidence that the intended Darwin/XNU and userspace environment actually started; the exact success criterion must be defined before a test and must include more than a logo.

### Post-boot hardware and functionality

Once boot entry is established, qualify display responsiveness, touch/buttons, brightness, haptics, UFS persistence, battery/thermal behavior, Wi-Fi, Bluetooth, audio, and the remaining peripherals as separate tasks. A kernel driver compiling or a device tree describing a node is not proof that its hardware works.

## 5. Dependency graph

```text
T0 exact source/artifact manifest
 //\
T1 authoritative beryllium hardware/DTB inputs      T2 build inputs/toolchain qualification
 \ //                                                 \
  P0 device-tree validation ----------------------------+
  |                                                     |
  P1 kernel payload build -------------------------------+--> P3 packed boot image / image manifest
  |                                                     |             |
  |                                                     |             v
  |                                                     +--> P4 UEFI load/recognition test (must pass)
  |                                                                     |
  +--> P2 system-image generation/validation ---------------------------+
                                                                         |
                                                                         v
                                                               P5 physical boot test
                                                                         |
               +---------------------------------------------------------+---------------------+
               |                         |                         |             |               |
           P6 boot/init evidence   P7 UI/display health     P8 touch/brightness   P9 storage   P10 power
               |                         |                         |             |               |
               +-------------------------+-------------------------+-------------+---------------+
                                                   |
                                 P11 wireless   P12 audio   P13 remaining peripherals
```

Constraints:

- No hardware test is meaningful without a source/artifact manifest.
- Device-tree and firmware inputs must be qualified before relying on hardware addresses or loading.
- Kernel and system images must both be built and validated before the UEFI load test and physical boot test.
- UEFI recognition is a prerequisite check, not a substitute for physical boot.
- Storage-enabled tests require an independent safety/identity gate; RAM-only tests must not be described as storage-free.
- Post-boot tasks must not delay fixing a mandatory boot blocker.

## 6. Ordered implementation tasks

Each task is small enough to validate independently. Paths are expected touchpoints; exact names may be adjusted during implementation after inspection, without silently changing scope or discarding existing work.

### T0 — Establish exact beryllium source and artifact manifest

- **Objective:** Identify the exact source revisions, dirty diffs, build inputs, configuration, and hashes for every current candidate and historical result used as evidence.
- **Files affected:** No implementation source changes initially; produce a private run manifest and update local tracking documentation if authorized. Public docs must remain free of private identifiers and proprietary inputs.
- **Dependencies:** None. Blocks every other task.
- **Implementation approach:** Record outer/nested Git revisions and dirty-state diffs; hash kernel payload, loader/OpenDuet, DTB, config, boot/ramdisk/root/system images, identity, firmware, and SDK/toolchain inputs. Record commands and timestamps. Do not clean or reset dirty trees.
- **Validation procedure:** Independently recompute hashes and verify each manifest entry corresponds to the exact staged candidate. Cross-check against recorded test results and identify mismatches.
- **Completion evidence:** A reproducible manifest and an explicit mapping from each candidate to its test result and evidence level; unresolved or mismatched entries are listed.

### T1 — Collect and validate authoritative beryllium hardware and device-tree inputs

- **Objective:** Confirm the target phone's hardware variant, memory/framebuffer layout, panel/touch variant, and relevant peripheral wiring against an authorized live DTB and private input records.
- **Files affected:** `configs/beryllium/board.dts`, `configs/beryllium/soc.dtsi`; corresponding beryllium board files in nested kernel/UEFI trees only if later authorized; private input manifest.
- **Dependencies:** T0.
- **Implementation approach:** Obtain an authorized device DTB/firmware inventory; compare it with public board definitions and existing nested definitions. Keep private dumps outside tracked/public content. Do not alter addresses without evidence.
- **Validation procedure:** Use `dtc`/board-check tooling and a source-level comparison table for addresses, reserved ranges, panel/touch variant, and firmware names. Verify DTB magic and provenance.
- **Completion evidence:** Documented variant, comparison results, and resolved or explicitly deferred differences; validation commands and outputs recorded.

### T2 — Qualify build environment and exact input pins

- **Objective:** Make the host build inputs reproducible and sufficient for a beryllium-specific kernel and system image.
- **Files affected:** Build documentation, `upstream.lock.json`, `sources.json`, manifests/build scripts as needed; external SDK/toolchain/private input records outside public distribution.
- **Dependencies:** T0.
- **Implementation approach:** Inventory OS/toolchain/SDK/Theos/cctools, Python, compiler, APFS tooling, firmware, and Apple userland inputs. Pin any unpinned dependency, especially ath10k source inputs. Keep private paths and identities out of public files.
- **Validation procedure:** Run offline dependency/checksum checks; verify replay against pinned upstream revisions in disposable directories; perform a clean host build only when authorized and needed.
- **Completion evidence:** Exact command/toolchain manifests, checksums, replay/build logs, and a clear distinction between host-build success and hardware qualification.

### T3 — Validate and finalize beryllium device tree and board configuration

- **Objective:** Produce a beryllium configuration that matches T1 evidence and contains no other-device assumptions or unconfigured placeholders required for boot.
- **Files affected:** `configs/beryllium/board.dts`, `configs/beryllium/soc.dtsi`, nested beryllium DTS files, board configuration references.
- **Dependencies:** T1.
- **Implementation approach:** Apply only evidence-backed changes for display/memory/platform/storage/input configuration; retain deliberate privacy sanitization for public export and use separately validated owner config for physical tests.
- **Validation procedure:** Compile/parse DTS with the appropriate compiler, run board validation tooling, review diffs against T1, and check boot arguments and feature selectors for consistency.
- **Completion evidence:** Validated DTS/config artifacts with hashes and a mapping of every boot-critical node to evidence; no unresolved mandatory node.

### T4 — Build the beryllium-specific kernel payload

- **Objective:** Produce a kernel payload from the identified source state with mandatory beryllium platform/driver configuration enabled and documented.
- **Files affected:** Kernel build configuration, beryllium board/driver integration in the HakiOS kernel source, assembled XNU build outputs, staging kernel artifact.
- **Dependencies:** T0, T2, T3.
- **Implementation approach:** Reproduce the documented kernel build in a controlled environment; keep a clean/identified source state or record exact dirty diff; preserve existing experimental changes until reviewed. Do not assume generic SDM845 support covers beryllium.
- **Validation procedure:** Build with warnings reviewed; inspect kernel format/arch/size, embedded configuration, and build identity; compare source/build hashes; run available kernel host tests.
- **Completion evidence:** Kernel payload hash, build log, source/config manifest, and explicit unqualified limitations. This is only a prerequisite, not boot success.

### T5 — Generate and validate the Poco F1 system image

- **Objective:** Create a correctly paired boot/root/system image for the intended operating environment.
- **Files affected:** Locally supplied Apple userland/identity, APFS/image generation scripts and owner-specific configuration, staging `boot.apfs`/`root.apfs` or equivalents; public docs if procedures change.
- **Dependencies:** T0, T2, T3.
- **Implementation approach:** Use legally obtained matching userland and identity; build APFS/ramdisk/system artifacts with reproducible commands. Keep private Apple data and identities out of public source.
- **Validation procedure:** Verify APFS/image structure, sizes, checksums, identity pairing, expected files/init entries, and boot-image packing references. Confirm image was actually regenerated, not a stale artifact.
- **Completion evidence:** Image hashes, generation logs, validation output, and a signed-off image manifest tied to the kernel/config candidate.

### T6 — Assemble and validate the beryllium boot image

- **Objective:** Pack UEFI/OpenDuet, loader, kernel payload, DTB/config, identity, and system images into a coherent boot image.
- **Files affected:** Staging EFI tree/config, packing scripts/tools, owner-specific boot image output.
- **Dependencies:** T4, T5.
- **Implementation approach:** Use the tested packing workflow; ensure every payload entry resolves to the intended artifact and no stale image remains. Keep separate candidate directories per experiment.
- **Validation procedure:** Parse the packed image and verify byte-exact payload match for each component; inspect payload layout, sizes, addresses, DTB/config, and UEFI boot entries.
- **Completion evidence:** Boot-image hash, component hash table, packing log, and parsed-image verification output.

### T7 — Verify UEFI discovery and loading

- **Objective:** Prove that the target Poco F1 UEFI can locate, recognize, and load both the kernel payload and system image.
- **Files affected:** Boot/UEFI configuration, loader diagnostics, staging test images.
- **Dependencies:** T6.
- **Implementation approach:** On physical hardware, boot the candidate UEFI/loader path and capture loader/UEFI logs showing discovery, validation, and loading outcomes. Compare 0.8.1 and 0.7.5 paths only as controlled experiments.
- **Validation procedure:** Check logs for kernel and system image recognition/loading with exact hashes/sizes; distinguish recovery-shell/framebuffer success from full image loading. Use physical-device evidence.
- **Completion evidence:** Physical test log/capture showing both images loaded as intended, plus explicit failure diagnostics if not.

### T8 — Perform physical Poco F1 boot test and capture evidence

- **Objective:** Boot the exact candidate on the physical Poco F1 and establish that it reaches the intended operating environment.
- **Files affected:** No source changes necessarily; test manifest, private capture logs, and tracking documents.
- **Dependencies:** T7.
- **Implementation approach:** Before testing, define expected boot sequence, recovery method, observer checks, test duration, and capture channels. Fastboot-boot the candidate with explicit device identification; avoid storage writes until T9 gates pass. Capture UEFI, kernel, and Darwin/userspace evidence independent of user impressions where possible.
- **Validation procedure:** Verify physical boot, kernel launch, init/userspace start, and the predefined operating-environment evidence criterion. Check whether device is reachable via intended diagnostic channel; record hangs/reboots precisely. Do not infer success from framebuffer output or a logo.
- **Completion evidence:** Time-stamped physical test record with image hashes, captured logs/screenshots/observer notes, exit/reboot behavior, and a pass/fail against the predefined criterion.

### T9 — Establish storage identity, persistence safety, and storage validation

- **Objective:** Make storage access safe and verify persistence only with owner-specific identity and bounds.
- **Files affected:** Owner-specific private board/config and security gates; storage drivers/persistence tests if defects found.
- **Dependencies:** T1, T3, T8 for storage-enabled runs; independent safety review before any write.
- **Implementation approach:** Inspect exact GPT/partition identity and ranges; compare with drivers and write guards; keep final-oops writer disabled unless separately qualified. Preserve existing persisted data.
- **Validation procedure:** Read-only identity verification, backup/readback plan, then controlled marker/xattr cross-boot test only with explicit authorization and bounded writes. Validate teardown without corrupting Android partitions.
- **Completion evidence:** Identity/bounds manifest (private), guard review, controlled test logs and independent readback; explicitly distinguish inconclusive probes from passes.

### T10 — Qualify post-boot display, GPU, and interactive UI health

- **Objective:** Resolve the persistent UI freeze/stutter and qualify a responsive operating environment.
- **Files affected:** GPU/display kernel drivers, Arcturus/HakiosMetal runtime (`BoardGPU.cpp`, `ArcturusEngineCA.m`), display/input/userland integration, test tooling.
- **Dependencies:** T8; T4/T5 for candidate generation. Independent of T9 for RAM-boot experiments but related to persistence behavior.
- **Implementation approach:** First reconcile current dirty source edits with staged binaries, then define a reproducible baseline and a new hypothesis from diagnostics. Make one change per candidate where practical. Existing ruled-out hypotheses remain ruled out unless new evidence contradicts them.
- **Validation procedure:** Physical runs with exact candidate hashes, observer-timed interactive tasks, frame/GPU and process/log capture, and crash/reboot monitoring. Repeated Settings/Home transitions and input responsiveness must be explicitly observed.
- **Completion evidence:** Counted responsive interactive test results, matched logs, and no unresolved freeze in the tested scenario; retain known limitations and do not generalize beyond tested workload.

### T11 — Qualify input, buttons, brightness, and haptics

- **Objective:** Verify mandatory and post-boot human-interface hardware on the actual variant.
- **Files affected:** Beryllium input/touch drivers, PMI8998 WLED/brightness, haptics, board DTS and userspace shims.
- **Dependencies:** T3, T8; T10 for full interaction checks.
- **Implementation approach:** Validate panel/touch variant first; exercise touch, power/volume buttons, brightness backend, and vibration with targeted logs. Do not claim FocalTech support from Novatek evidence.
- **Validation procedure:** Physical functional checks for each input device and backend, with event logs and observer confirmation; test reboot/power behavior safely.
- **Completion evidence:** Per-function physical evidence, tested variant, and explicit unsupported variants.

### T12 — Qualify battery, charging, and thermal behavior

- **Objective:** Establish safe and usable power/thermal behavior under controlled conditions.
- **Files affected:** Battery/thermal/PMIC/RPMh drivers and configuration, telemetry/test scripts.
- **Dependencies:** T3, T8.
- **Implementation approach:** Validate telemetry, charging state, thermal limits, and CPU frequency behavior with bounded tests and safe shutdown/recovery paths.
- **Validation procedure:** Read telemetry at defined states, compare against device-safe expectations, monitor temperature and charge over controlled periods, and verify no unsafe behavior.
- **Completion evidence:** Physical telemetry logs and test conditions; long-term qualification remains a separate limitation until actually exercised.

### T13 — Bring up and qualify WCN3990 Wi-Fi

- **Objective:** Establish wireless connectivity as a post-boot capability.
- **Files affected:** WCN3990/remoteproc/modem/ath10k source, firmware paths, board DTS, network configuration.
- **Dependencies:** T3, T8, T2 for pinned build inputs; T12 for power/thermal awareness.
- **Implementation approach:** First pin/authenticate firmware and ath10k source inputs, then resolve modem/remoteproc prerequisites, verify controller communication, and enable networking only after lower layers work.
- **Validation procedure:** Layer-by-layer physical diagnostics: firmware load, remoteproc/modem state, controller response, firmware ready, interface creation, association, and traffic test.
- **Completion evidence:** Logs and functional network evidence at each layer; do not treat staged firmware or driver compilation as Wi-Fi support.

### T14 — Bring up and qualify Bluetooth

- **Objective:** Move from UART loopback to verified external controller communication and pairing.
- **Files affected:** WCN3990 Bluetooth UART/clock/power configuration, board DTS, firmware paths, Bluetooth stack integration.
- **Dependencies:** T3, T8, T2, T13 where shared WCN3990/modem prerequisites apply.
- **Implementation approach:** Validate UART clocks/power/FIFO, controller download/response, then pairing and data transfer separately.
- **Validation procedure:** Physical controller response logs, scan/pair test with a known device, and profile/data test. Loopback is only an intermediate check.
- **Completion evidence:** Physical pairing/communication evidence and exact tested firmware/stack versions.

### T15 — Port and qualify POCO-specific audio

- **Objective:** Implement the TAS2559/WCD9340/ADSP audio path without borrowing Mi 8 TAS2557 assumptions.
- **Files affected:** Audio drivers/board config/DSP/mixer/userspace integration and firmware inputs.
- **Dependencies:** T3, T8, T2, T12.
- **Implementation approach:** Port and verify the POCO-specific hardware path, microphone/speaker routing, firmware loading, and mixer configuration using evidence from the device.
- **Validation procedure:** Playback and capture tests on physical hardware with logs and observer confirmation; check levels, routing, and no unsafe power states.
- **Completion evidence:** Reproducible playback/capture evidence for intended outputs/inputs, with untested routes documented.

### T16 — Evaluate and qualify remaining peripherals

- **Objective:** Establish status for cellular, cameras, GPS, and any other unenabled hardware.
- **Files affected:** Corresponding driver/configuration/integration areas.
- **Dependencies:** T3, T8, T12; may depend on T13 for modem-related work.
- **Implementation approach:** Triage hardware/path requirements per peripheral; implement only after specific evidence and safe test plans exist. Keep unsupported status explicit.
- **Validation procedure:** Subsystem-specific physical tests; no claim from probe existence or firmware presence alone.
- **Completion evidence:** Updated support matrix with working, partial, unsupported, and untested statuses.

### T17 — Complete reproducibility, provenance, and final qualification

- **Objective:** Make the beryllium build and qualification path reproducible from documented inputs and close audit gaps.
- **Files affected:** `ARCHITECTURE.md`, `TASKS.md`, `PROGRESS.md`, `BLOCKERS.md`, `README.md`, docs, manifests, patch export, tooling.
- **Dependencies:** Corresponding implementation milestones; can proceed incrementally alongside T0–T16.
- **Implementation approach:** Pin remaining external inputs (especially ath10k), finish component/licensing review, record exact commands/hashes, update public sanitized docs, and preserve private artifacts out of public commits.
- **Validation procedure:** Full offline checks, source replay, clean build, complete system-image generation, and end-to-end physical boot/hardware qualification as applicable.
- **Completion evidence:** A final report separating built, loaded, physically booted, tested, and unverified items, with remaining limitations and exact artifact locations.

## 7. Technical risks and potential failure points

- **Stale artifact/source mismatch:** Existing progress explicitly found a previous userspace fix had not reached the tested root image. Without T0 manifests, results can be misattributed.
- **Dirty/unreviewed source:** Uncommitted GPU/runtime edits and multiple nested trees complicate reproducibility; cleaning or resetting them would destroy work.
- **Device-variant mismatch:** POCO panel/touch variants, firmware versions, and memory/DTB assumptions may differ; wrong variant can cause display/input failures or unsafe initialization.
- **Boot-chain ambiguity:** The 0.8.1 framebuffer-shell success and push-boot hang leave the full UEFI load path unqualified. Mixing 0.8.1 and 0.7.5 components can create misleading results.
- **Image/identity mismatch:** A system image, identity, and kernel from different runs may appear packed correctly yet fail at boot.
- **Storage corruption or unintended writes:** Live Android metadata/partitions and existing persistent data must be protected; RAM-boot is not proof of no writes. Public zeroed GUIDs are not a valid identity.
- **UI freeze and untested hypotheses:** Current ruled-out experiments leave root cause unknown; reusing a “fixed” candidate without matched source/artifact evidence can repeat failed work. A crash without Darwin logs limits diagnosis.
- **GPU/userspace instability:** Arcturus/Metal, drawable recovery, buffer management, and suspend/teardown paths can hang or panic; rendering activity does not prove interactive health.
- **Firmware provenance and ownership:** Wrong/missing/unmatched firmware can stall remoteproc or cause unpredictable behavior; loading paths need explicit ownership and failure handling.
- **Power/thermal safety:** Long-duration bring-up can stress charging, PMIC, thermal, and shutdown paths that are not yet qualified.
- **Private-input leakage:** SDKs, Apple userland/identity, firmware, serials, GPT GUIDs, and captures must remain local and out of public commits.
- **Build environment drift:** SDK/toolchain/dependency changes can invalidate binary equivalence; pinning and manifests are mandatory.
- **Misleading completion claims:** Compilation, DTB parsing, image packing, UEFI recognition, framebuffer handoff, or a logo must never be marked as successful operating-environment boot.

## 8. Proposed next gate for review

Before implementation begins, review and approve the task order, especially:

1. T0 manifest discipline and non-destructive worktree handling.
2. The exact definition of “intended operating environment” and physical boot acceptance evidence in T8.
3. Whether the current 0.7.5 private path or a 0.8.1 replacement path is the primary boot candidate after T6/T7 comparison.
4. The safety gate for any storage-enabled test (T9).
5. Ownership and provenance of all external/private inputs and firmware.

No implementation, build, or physical-device test was performed in this roadmap phase.
