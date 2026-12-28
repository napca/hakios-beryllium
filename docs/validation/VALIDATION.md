# Validation and evidence

## Current qualification boundary

Updated 2026-12-29. This repository publishes sanitized source changes but not raw captures, private configuration, Apple inputs, SDKs, or firmware. Physical results from privately configured builds do not qualify the public export. See [Settings/UI qualification](UI.md) for candidate state and the missing interactive acceptance evidence, and [input/buttons/brightness/haptics](INPUT.md) for the T11 gaps that block those functions from being tested at all.

The runnable procedures for the remaining hardware groups are [T11-RUN.md](T11-RUN.md) (touch, buttons, brightness, haptics), [T12-RUN.md](T12-RUN.md) (battery, charging, thermal), and [T13-RUN.md](T13-RUN.md) (WCN3990 Wi-Fi). They are procedures only: none has been run on this unit, and no function in those groups is qualified. T13 also records that shared LX still refuses the WCN3990 register window and has no WCN3990 callback routing.

## Build-input qualification (2026-12-22)

This was an offline source/toolchain/input qualification only; no device I/O,
kernel payload rebuild, system-image rebuild, or hardware test was performed.

- Fresh disposable checkouts at the pinned kernel and OpenCore revisions replayed both exported patches: **364 kernel** and **5 OpenCore** source files matched the manifest hashes. Replay board checks (**3 boards / 3 SoCs**) and the exported boards suite (**117 tests**) passed.
- The optional ath10k input pin was verified against the Linux 7.0.14 archive (`SHA256` `de9999b784d2293f00d39c62d8f92a08ab8a54bc4e80ffd250a0c09cb07a0f98`): all **70** driver and shared regulatory files staged with matching hashes. Modified, extra, symlinked, and nonregular inputs were rejected without overwriting existing stages. The pinned-input unit suite passed (**9 tests**).
- A clean host component build of the optional ath10k backend from a fresh disposable stage and FreeBSD 15.1 source archive (`SHA256` `cf5762da53fd52e1eaf0f9ceee9bf58cbe314c821031d0d9ffa76823185a89e1`) completed with cctools and produced the expected exported symbols. This is a host component build only, not a kernel/system image or hardware qualification.
- Offline repository checks passed: `check-docs.py` (**22 public Markdown files and source metadata**), export/source tests (**4 tests**), review-runner tests (**9 tests**), APFS host tooling tests, and `git diff --check`.
- Private host/toolchain/SDK/Theos/cctools, firmware, Apple userland/IPSW, identity and APFS-tooling inputs were inventoried with versions, paths and hashes in local evidence only. They are not distributed, and the public export remains **not reproducible** as a full system until a complete build and hardware qualification are established.

## Audit revalidation (2026-12-16)

- Fresh local checkouts replayed the refreshed kernel and OpenCore patches against the pinned upstreams, with resulting hashes verified. The current source counts and kernel build boundary are recorded in [status](../STATUS.md); older counts below describe prior exports.
- The public loader compiled and linked with Clang/LLD, placeholder identity and legacy raw logging disabled. It is a host component artifact, not a device candidate.
- Nineteen focused host jobs passed across public documentation, private analysis tools and the separate reviewed kernel source, including callback concurrency/recovery, boards, DMA lifetime, USB models, framebuffer retirement and APFS admission/persistence. The reviewed ath10k component rebuilt with cctools; imported tests passed 58 scenarios and 30 mutation controls in each normal/sanitized mode. Those results apply to the recorded reviewed source. Follow-up host repairs have since been exported and independently replay-tested.
- The existing private UI kernel's source, compiled-object and toolchain hashes were rechecked. The closed RAM run's raw terminal record was independently decoded and matched its saved final log, fresh token/config binding and successful return. This is artifact/evidence revalidation, not a new kernel build or physical test.
- Newly available persistent-run evidence was also decoded and reviewed offline: Settings remains functional with reported stutters, with no counted repeated cycles. Sampled process continuity and zero recorded Preferences watchdogs in that bounded capture do not prove smooth or repeated responsive transitions.
- The 2026-12-26 bounded RAM capture (attempt 08) used a fresh write-disabled candidate after independent review and owner authorization. It restored SpringBoard/Preferences diagnostics, but no observer was present; logs show a Preferences watchdog SIGKILL (`0x8badf00d`), a 2.28 s first wake on the replacement process, 1191 Novatek touch positions and active compositor traces, with no authenticated loader return. This remains unqualified UI evidence, and protected storage readbacks matched pretest.
- Known host-regression failures were reproduced and repaired for maintainers/inventory, Darwin image pruning, generated boot-argument references, porting, defconfig readers and test source paths. Repository tools still rejects chip addresses in imported drivers; no complete workbench pass is claimed.
- The SpringBoard callback-type failure was repaired and exported with its standalone runner: six scenarios pass normally and under strict ASan/UBSan; production source passes arm64 iOS16.5 target syntax. This does not establish a physical stutter fix.
- A fresh assembled public kernel compiles and links using cctools, local SDK/dependencies, Wi-Fi backend `none` and DEVELOPMENT/ARM64/BCM2837. This verifies the kernel build path, not a complete system rebuild, optional Wi-Fi backend, device boot or hardware acceptance. Replay tests also pass boards, console, dispatch/MIG and affected reference/inventory suites.
- Existing patch whitespace warnings were retained to preserve manifest-bound source. Raw captures, run identities and detailed logs remain private.

## Public source replay (2026-12-11)

- Kernel patch replayed against `81aa0e7c76d9a6ff1242a58c4d3dc1709766fe8e`: **287 changed/new source files**, all resulting hashes matched.
- Standalone OpenCore patch replayed against `f6ce870d39b4f38bdafbb49fa5cf1804f4cf0afb`: **5 source files**, all resulting hashes matched.
- Replay used fresh disposable checkouts with no SDK, firmware, or private identity copied. Active source trees were not changed.
- Replayed board checker: **3 boards / 3 SoCs passed**.
- Focused replayed host tests passed: LaunchServices identity (24 checks), USB lifecycle (normal and strict ASan/UBSan), APFS mount admission (12 scenarios), and persistence probe (8 scenarios).
- Sanitized final-oops logger host fixtures passed enabled and compile-time-disabled variants under strict ASan/UBSan. These synthetic fixtures do not configure a real device identity or authorize writes.
- Console-return host test **could not run** because it reads `serial_console.c` from the separately assembled XNU tree, absent in the replay checkout. Not a pass.
- Git reported whitespace warnings in imported source/inner patch context. Replay preserved exact exported content rather than silently rewriting those patches.
- No full build, full workbench regression, firmware qualification, or hardware run of the sanitized export has been completed. Existing full-workbench failures recorded in the local handoff are not resolved by patch replay.

| Claim | Existing evidence described in local handoff | Limit |
| --- | --- | --- |
| Persistent APFS data | Marker and xattr verified across boots and by independent readback | Not a general filesystem durability or UI qualification; one later runtime probe remained inconclusive |
| Final returned log | Opt-in final capture recovered and authenticated on a physical run | Not every crash, power-loss, or all runtime bytes |
| Teardown console mitigation | Host regressions and subsequent physical returned-log review | Not a universal shutdown guarantee |
| UI responsiveness | Rendering activity and sampled userspace stacks | No current full interactive UI qualification |
| Wi-Fi / Bluetooth | Bring-up diagnostics and UART loopback | No verified usable Wi-Fi or Bluetooth pairing claim |

Local evidence may be more recent than these public summaries. Review it read-only and publish only sanitized conclusions; never infer a new pass from incomplete reports.

## Reporting a test

Record source revisions **and dirty/merge state**, build commands, relevant input hashes, image/config hashes, expected outcome, observed outcome, and validation limits. Keep host checks, device observations, and hypotheses separate.

For device runs, authenticate capture freshness, payload checksums, run/config binding, and exact partition boundaries. Verify protected regions and archive readback before another run. Do not relabel a failed or inconclusive probe as PASS because another check later succeeded. A timer-triggered return is not itself a UI crash; a successful log capture is not itself proof of UI health.

Public reports must omit serials, partition GUIDs, MAC addresses, credentials, raw images, proprietary firmware, and personal log contents. Raw evidence stays local. Sanitized evidence should retain enough methodology to explain the claim without exposing private identifiers.

## Offline repository checks

```sh
python3 -B tools/tests/check-docs.py
git diff --check
```

These check local Markdown file links, source metadata, and source artifact checksums, plus whitespace. They do not fetch dependencies, compile the kernel, replay patches, verify licenses, or contact hardware. Use `tools/prepare/apply-source.py` for destination checks and replay; this validates source content, not complete builds.
