# Validation and evidence

## Current qualification boundary

The public hardware status pages summarize pre-existing local development reports reviewed on 2026-12-11. This repository publishes sanitized source changes but not raw captures, private configuration, Apple inputs, SDKs, or firmware. No new device test was performed for the source export.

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
