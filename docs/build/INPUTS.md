# Obtain your own device inputs

**Phone dumps, extracted firmware, Apple files, and device-specific configuration are not distributed with this port.** Obtain inputs from your own POCO F1 or the vendor's official package for that exact device/version, subject to its terms. Never use the maintainer's dumps or another phone's calibration data.

These instructions are for owner-operated collection. They do not unlock, reboot, root, flash, or write partitions. Some reads require an **already** authorized root shell or recovery. If access is denied, stop; do not change device security or boot state just to complete this guide.

## 1. Identify the device and make a private directory

Use an explicit serial on every command. Replace the example value yourself; do not copy anyone else's identifier.

```sh
export POCO_SERIAL='YOUR_POCO_SERIAL'
adb -s "$POCO_SERIAL" shell getprop ro.product.device
adb -s "$POCO_SERIAL" shell getprop ro.build.fingerprint
mkdir -p local/inputs
```

Confirm the product is `beryllium`. Check the exact serial against the device you own before continuing. `local/` is ignored, but ignore rules do not protect files already tracked or force-added. A directory outside the repository is also suitable. Keep files private and never upload a collected directory to an issue.

## 2. Live Android device tree (optional hardware reference)

On a device that permits this read:

```sh
adb -s "$POCO_SERIAL" exec-out cat /sys/firmware/fdt > local/inputs/android-live.dtb
```

If the node is inaccessible, use your existing authorized recovery/root environment; do not assume an empty or permission-denied output is a valid DTB. Check its size and flattened-device-tree magic (`d0 0d fe ed`) before parsing. With the host device-tree compiler installed:

```sh
dtc -I dtb -O dts -o local/inputs/android-live.dts local/inputs/android-live.dtb
```

The dump and decompiled text stay private. Use them to verify panel/touch variant, reserved memory, framebuffer, and hardware wiring—not as permission to use arbitrary addresses. The public board definitions are source descriptions, not a shipped copy of the raw Android tree.

## 3. GPU, Bluetooth, Wi-Fi, and audio firmware

Locate the firmware actually installed on your device. Common locations are `/vendor/firmware`, `/vendor/firmware_mnt/image`, and `/vendor/etc/firmware`; location and accessibility depend on the Android release. Inspect filenames with serial-qualified `adb shell ls` and consult the driver/source configuration before selecting files.

Copy individual required files, not whole vendor partitions. For example, **after confirming that exact path exists on your device**:

```sh
adb -s "$POCO_SERIAL" pull /vendor/firmware_mnt/image/a630_sqe.fw local/inputs/
```

The board configuration refers to A630 GPU firmware and WCN3990 Bluetooth files such as `crbtfw21.tlv` / `crnv21.bin`. Other expected GPU names include `a630_gmu.bin` and the matching `a630_zap` image/segments. Remoteproc and audio experiments may need matched `.mdt`/segment sets. Verify exact names, formats, and destinations against the pinned driver and build scripts; these examples are not a complete firmware manifest or a claim that wireless/audio works.

If a filename is absent, do not substitute a Mi 8, OnePlus, Pixel, or random downloaded blob. An official matching stock firmware package is an alternative source where permitted; extraction depends on that package's format. Do not redistribute the results. Device-specific calibration, `persist`, modem configuration, and wireless addresses must never be copied from another phone or published.

## 4. Boot image / DTB bundle for optional host audits

Prefer extracting the exact matching stock boot image from the official POCO firmware package. Keep both package provenance and SHA-256 locally. A stock Android boot image is different from the locally packed HakiOS boot image used by some correspondence tests.

If collecting from your own phone instead, first inspect its existing by-name symlinks in your already authorized shell:

```sh
adb -s "$POCO_SERIAL" shell ls -l /dev/block/by-name
```

Device layouts and paths vary. Only after confirming the actual **boot** symlink and read permission, an already rooted device can read that partition with a command of this form:

```sh
adb -s "$POCO_SERIAL" exec-out su -c 'cat /dev/block/by-name/boot' > local/inputs/stock-boot.img
```

This reads the phone and writes a host file; it does not write the partition. Root command syntax may differ. Verify command success, image format, plausible size, and checksum. Keep stderr separate from binary stdout; do not accept shell diagnostics as image bytes. Never replace the path with a guessed partition number or dump `userdata`, `persist`, metadata, or a full disk for this workflow.

Some exported ADSP audits retain assumptions from the original experiment, including a fixed expected DTB hash and sibling-source layout. Those tests are **not portable acceptance tests for your own dump**. Review and parameterize their input/hash assumptions for your exact image before use; do not bypass a mismatch by treating another image as equivalent. `ADSP_BOOT_IMAGE` selects a local packed image but does not by itself remove those assumptions. Source-only host tests do not require a phone dump.

## 5. Storage identity and boot configuration

The public board storage GUID is zeroed and the final-oops writer is disabled. Neither is a ready-to-boot storage configuration. Partition identities and bounds must come from the owner's own verified GPT, using an existing read-only inspection tool in an authorized environment. Keep the output private. This guide intentionally supplies no repartitioning, formatting, unlocking, or generic raw-storage writer recipe.

Do not infer a storage layout from the example POCO ranges in source. Before any storage-enabled boot, separately qualify exact disk/partition identities, write ranges, backups, protected partitions, and readback. See [device safety](../install/SAFETY.md). A missing input is a reason to stop, not disable checks.

## 6. Apple userland and identity (separate from POCO dumps)

Supply your own legally obtained IPSW and SDK. Apple userland and the Apple device tree must correspond to the selected restore image, not to the POCO's Android DTB. Follow the pinned upstream unpack/build instructions; do not use the maintainer's extracted tree or generated `identity.h`.

The upstream `arch/arm64/boot/mkidentity.py` accepts an IPSW `Firmware/all_flash/DeviceTree.<board>.im4p` member (or its unwrapped Apple tree). To produce a private payload identity:

```sh
python3 /path/to/fresh-kernel/arch/arm64/boot/mkidentity.py \
  --blob local/inputs/identity.bin /path/to/your/DeviceTree.im4p
```

Its `--placeholder` mode contains no Apple tree data but does not make Apple userland bootable. Neither generated identity files nor extracted Apple files belong in commits.

## 7. Validate locally; publish only source

Hash collected files and store a private input manifest with origin, device/version, date, filename, size, and SHA-256. Hash equality records provenance/integrity; it does not prove compatibility or redistribution rights.

Before staging public changes:

```sh
python3 -B tools/tests/check-docs.py
git status --short
git diff --cached --name-only
```

Review every staged path and its contents, including text, source arrays, and archives. Never `git add .` or force-add dumps. No dump is required to apply the published source patches. Existing local archives must remain local and must not be deleted merely to tidy the repo.
