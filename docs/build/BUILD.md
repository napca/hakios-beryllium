# Manual build workflow

[December kernel snapshot, reconstruction and local archive recovery](RECREATE.md)

## Reproducibility boundary

The source layer is exported as two patches plus board definitions. Follow [source preparation](../../README.md#prepare-the-source-layer) using the exact [upstream pins](../../upstream.lock.json). The application tool verifies baseline identity, clean destination, baseline file hashes, artifact checksums, and resulting source hashes. Source replay and a fresh assembled kernel compilation/link are verified; a complete system rebuild is not. The kernel check used cctools, `WIFI_BACKEND=none`, DEVELOPMENT/ARM64/BCM2837, local SDK/dependencies, fresh generated headers and an empty object directory. The optional `WIFI_BACKEND=ath10k` component also builds cleanly as a host component with cctools from pinned Linux 7.0.14 inputs staged from a checksum-verified archive; that does not qualify the backend on hardware or a full system image. See [public export differences](../../patches/README.md): sanitized source is intentionally not byte-identical to the privately configured phone-tested workspace. This host build has not been booted or qualified for the phone.

## External inputs

See [how to obtain your own inputs](INPUTS.md) for read-only device collection, official-package alternatives, privacy boundaries, and Apple identity generation. No maintainer phone dump is an input distributed by this repository.

- Linux x86_64 host with Git, Python 3, 7-Zip with APFS support, GCC/Clang, Meson, Ninja, Bison, and Flex.
- Theos/cctools and a locally supplied `iPhoneOS16.5.sdk` for the existing build workflow.
- Separate HakiOS kernel and xnu-opencore checkouts; board definitions qualified for the actual POCO panel/device.
- Your own legally obtained IPSW, extracted userland, and device firmware. None is supplied here.
- A matching, qualified POCO F1 UEFI/OpenDuet build. Do not use another device's boot image.

## Kernel

The existing manual workspace workflow uses:

```sh
cd /path/to/hakios-xnu-kernel
THEOS=/path/to/theos \
DARWIN_SDK=/path/to/sdks/iPhoneOS16.5.sdk \
TOOLCHAIN=cctools \
WIFI_BACKEND=ath10k \
JOBS=9 \
kernel/build.sh -j9
```

Reported output: sibling `xnu-12377-hakios/BUILD/obj/mach.development.bcm2837`. That filename is a build-system artifact, not the target phone's codename. Update the assembled XNU tree through `kernel/assemble.sh --update` or `kernel/build.sh`, not by editing the generated tree directly.

## Loader

```sh
cd /path/to/hakios-xnu-kernel
LOADER_CFLAGS="-DHAKIOS_LOADER_NO_RAW_LOG=1" arch/arm64/boot/build.sh
```

Disabling legacy raw logging is mandatory for this device: `logdump` is Android `/metadata`. The later opt-in final-oops logger requires additional locally qualified source/configuration and exact partition guards; the command above alone does not enable or qualify it.

## Userland and staging

The previous workflow used `darwin/tools/unpack.sh` and `darwin/userland/inj26.sh` for newer userland, and `sysimage/unpack.sh` plus `userland/userland/build.sh` for iOS 16.5. These paths and inputs are revision-dependent; use the instructions in the actual source checkout. A generic reference to “iOS 27” is not an exact restore-image pin.

The existing EFI layout contains:

```text
EFI/
  BOOT/BOOTAA64.EFI
  OC/Kernel/kernel
  OC/Darwin/boot.apfs
  OC/Darwin/root.apfs
  OC/Darwin/identity.bin
  OC/DeviceTree/board.dts
  OC/DeviceTree/soc.dtsi
  OC/config.plist
```

Preserve the active EFI tree. Stage each experiment in a fresh output directory. Kernel, loader, userland helpers, board data, configuration, and image hashes must describe the same qualified run; do not combine unrelated artifacts.

Host-side packing in the existing workspace:

```sh
python3 /path/to/xnu-opencore/opencore pack /path/to/staging/EFI -o /path/to/run/boot.img
```

This command produces a local image, not a redistributable release. It neither prepares storage nor proves bootability. There is no supported fresh-device installation procedure in this repository; review [safety](../install/SAFETY.md) before any owner-operated boot.
