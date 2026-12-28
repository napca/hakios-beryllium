# hakios-beryllium

[December kernel snapshot, reconstruction and local archive recovery](docs/build/RECREATE.md)

**Experimental Darwin/XNU bring-up for Xiaomi POCO F1 (`beryllium`). Not ready for daily use.**

Device source patches and documentation for **Snapdragon 845 / SDM845**, Adreno 630, and WCN3990, built on [HakiOS](https://github.com/oosexgang/hakios-xnu-kernel) and [xnu-opencore](https://github.com/oosexgang/xnu-opencore). The current development workspace targets XNU `12377.121.6` and locally supplied iOS 27 userland; iOS 16.5 is also used as a reference target.

> [!IMPORTANT]
> This repository contains **pinned upstream revisions, source patches, board definitions, and replay tooling**. Source replay has been verified; a complete clean build and hardware qualification of the sanitized export have not. No Apple software, SDKs, system images, or vendor firmware is distributed here.

## Hardware & Boot Chain

| Component | Target |
| --- | --- |
| Device | Xiaomi POCO F1 (`beryllium`) |
| SoC / GPU | Qualcomm SDM845 / Adreno 630 |
| Display / touch tested | 1080 × 2246 / Novatek NT36672A; other panel variants unverified |
| Wireless | Qualcomm WCN3990 |
| Audio hardware | TAS2559 + WCD9340 + ADSP; not yet ported |
| Kernel | XNU `12377.121.6` |
| Userland | Locally supplied iOS 27; separate iOS 16.5 experiments |

```text
Android bootloader → fastboot boot → UEFI / OpenDuet → loader.efi → XNU → iOS userland
```

**RAM-loading the boot image does not mean storage is untouched.** Current experiments use native UFS system/data partitions, persistent `/private/var`, and explicitly bounded diagnostic writes. Rebooting returns to Android, but does not undo storage writes. See [device safety](docs/install/SAFETY.md).

## Hardware Status

Summary of existing development reports, reviewed **2026-12-26**. This audit did not run a device test. “Reported working” is not a full regression or a daily-use guarantee. The latest bounded RAM capture restored SpringBoard/Preferences tracing, but no observer was watching, Preferences hit a watchdog kill (`0x8badf00d`) and the replacement process showed multi-second wake latency; repeated responsive Settings/Home cycles and authenticated return remain unqualified.

| Subsystem | Status | Current boundary |
| --- | --- | --- |
| Boot / CPU | Reported working | XNU boots with eight cores; current UI health is not qualified |
| Display / Metal GPU | Partial | Adreno 630 rendering available; iOS 27 UI is laggy and still under diagnosis |
| Touch / buttons | Reported working | Novatek touch, power, and volume; other touch variants unverified |
| Hardware brightness | Reported working | PMI8998 WLED + brightness userland shim |
| Haptics | Reported working | PMI8998 LRA; physical vibration reported |
| UFS / persistent data | Partial | Cross-boot marker and xattr verified; one later runtime probe was inconclusive |
| Battery / thermal | Bring-up reported | Telemetry enabled; long-term charging and thermal behavior unqualified |
| Wi-Fi | In progress | WCN3990 / ath10k blocked on modem/remoteproc bring-up |
| Bluetooth | In progress | UART loopback reported; external controller communication and pairing unverified |
| Speaker / microphone | Not working | TAS2559 / WCD9340 / ADSP path not ported |
| Cellular / cameras / GPS | Not working | Not enabled |

Details, known issues, and verification limits: [docs/STATUS.md](docs/STATUS.md).

## Repository Layout

```text
docs/
  build/BUILD.md               External inputs and current manual build workflow
  development/DEVELOPMENT.md   Workspace boundaries and reproducibility roadmap
  install/SAFETY.md            Device and storage safety
  legal/LEGAL.md               Distribution and licensing boundaries
  validation/VALIDATION.md     Evidence standards and current qualification limits
  STATUS.md                   Hardware status and known issues
tools/
  prepare/                    Source export and checksum-verified patch application
  tests/check-docs.py          Offline documentation and source-metadata checks
patches/                      Kernel/driver/userland and standalone OpenCore patches
configs/beryllium/             Board and SoC definitions (private GUID removed)
upstream.lock.json             Exact upstream patch baselines
source-manifest.json           Patch, board, and per-source content checksums
sources.json                  Observed source revisions, not a reproducible lockfile
CONTRIBUTING.md                Contribution and privacy rules
ACKNOWLEDGEMENTS.md            Upstream and reference projects
```

Existing local source trees and evidence are intentionally not moved or vendored. Their roles are documented in [the development guide](docs/development/DEVELOPMENT.md).

## Building & Booting

1. Read [build prerequisites and the manual workflow](docs/build/BUILD.md).
2. [Obtain your own device inputs](docs/build/INPUTS.md), Apple inputs, SDK, toolchain, and firmware. No personal phone dumps are included.
3. Prepare pinned upstream checkouts and apply [the source layer](patches/README.md) using the commands below. [Source provenance](sources.json) distinguishes the sanitized public export from the private tested workspace.
4. Before any owner-operated device test, read [safety requirements](docs/install/SAFETY.md) and [validation requirements](docs/validation/VALIDATION.md).

There is no supported one-click installer or generic partitioning recipe. Do not substitute Mi 8 or Pixel 7a images/configurations for POCO F1 artifacts.

### Prepare the source layer

Use fresh checkouts, not the existing dirty development trees:

```sh
git clone https://github.com/oosexgang/hakios-xnu-kernel.git /path/to/fresh-kernel
git -C /path/to/fresh-kernel checkout --detach 81aa0e7c76d9a6ff1242a58c4d3dc1709766fe8e
python3 -B tools/prepare/apply-source.py kernel /path/to/fresh-kernel --check
python3 -B tools/prepare/apply-source.py kernel /path/to/fresh-kernel

# Optional standalone boot tools; the kernel also includes boot/opencore.
git clone https://github.com/oosexgang/xnu-opencore.git /path/to/fresh-opencore
git -C /path/to/fresh-opencore checkout --detach f6ce870d39b4f38bdafbb49fa5cf1804f4cf0afb
python3 -B tools/prepare/apply-source.py opencore /path/to/fresh-opencore
```

Read [public export differences](patches/README.md) before building. Private storage identity is deliberately unconfigured and the final-oops writer is disabled by default.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Check the public documentation offline:

```sh
python3 -B tools/tests/check-docs.py
```

## Credits & Licensing

See [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) for HakiOS, Apple Open Source, SDM845 reference ports, and driver/toolchain projects. This port and its documentation were developed with extensive AI assistance (“fully vibecoded” in the original project notes).

Upstream components retain their own licenses; no blanket license is asserted over their code. See [distribution and licensing notes](docs/legal/LEGAL.md). This is an independent research project, not affiliated with Apple, Xiaomi, or Qualcomm.
