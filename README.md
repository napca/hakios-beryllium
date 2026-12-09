# HakiOS on POCO F1 (`beryllium`)

Open-source Darwin/XNU (`xnu-12377.121.6`) bring-up for the **Xiaomi POCO F1 (`beryllium`, Snapdragon 845 / SDM845)**, running Apple's userland via `xnu-opencore` + `loader.efi` without shipping any Apple-owned files or vendor firmware.

> [!IMPORTANT]
> **No Apple software or vendor firmware is included in this repository.**
> You must supply your own IPSW (downloaded from Apple's CDN) and extract vendor firmware from your own device.

---

## Hardware Support Report (`beryllium`, SDM845)

Status legend: ✅ Working · 🟡 Partial / In Progress · ❌ Not Working Yet

| Subsystem | Status | Details & Evidence |
|---|:---:|---|
| **Boot & XNU Kernel** | ✅ | Boots via `fastboot boot` (`xnu-opencore` + `loader.efi`) into iOS 27 (`root_apfs=ufs_darwin` on `sda22` `darwin` partition); 8 CPU cores (`cpus=8`), `cpufreq=1`, `ddr=1`. |
| **Display & UI (iOS 27)** | 🟡 | 1080×2246 DSI panel (`console_screen=1`), **UI is laggy on iOS 27** (Metal compositing overhead on Adreno 630 even with `metal_gmem_binning=1`, `gpu_keep=1`, `adreno_speed=4`, without `metal_fps`). |
| **Touchscreen** | ✅ | Novatek `nt36672a` (`touchscreen=1`) works for lock screen, gestures, and apps. |
| **Buttons** | ✅ | Power & volume keys (`buttons=1`). |
| **Brightness Slider** | ✅ | **Working** (`backlight=2 bl_backend=wled`): PMI8998 WLED hardware driver + `libhakios-brightness.dylib` (`CBBrightnessControlAvailable`, `DisplayBrightnessFactor`). |
| **GPU (Adreno 630)** | 🟡 | Cold bring-up (`gpu=1 gpu_va=1 gpu_keep=1 adreno_speed=4`), Metal via `HakiosMetalCA` + Mesa; iOS 27 UI remains laggy. |
| **Haptics (Vibration)** | ✅ | **Working** (`haptic=5`): PMI8998 LRA registers (`HAP_PLAY = 0x70`, `VMAX = 2812 mV`, `RATE = 975`) ported from `beryllium` DT & `hakios-fajita`; physical vibration confirmed on device. |
| **UFS Storage & Persistence** | 🟡 | Standalone native UFS (`ufs_native=1`) discovers all 6 LUNs / 86 partitions. Dual UFS write windows (`ufshc_allow_oops_write` for `oops` + `ufshc_set_write_window` for `darwin` `sda22` `26886656..30038010`) and `/dev/rufs_darwin` + `/dev/ufs_darwin_var` work; `var_store=1` registers (`ready=1 write_part=21 native=1`) and runs at shutdown, but end-to-end settings persistence across reboots is still being verified. |
| **Thermal & Battery** | ✅ | `thermal=1` and `battery=1` enabled and running. |
| **Wi-Fi (WCN3990 `ath10k`)** | 🟡 | `wifi-snoc` + `remoteproc-memory` DTS nodes added; `mi8rp_mss=4` (TZ `MP_ASSIGN`) and `mi8rp_mss=5` (`mba.mbn` Q6 boot, XPU unlock, reclaim) pass. `mi8rp_mss=6` (`modem_load_and_run`) panics early before 25 s oops flush — blocked on `modem_load_and_run` / `ath10k` bring-up. |
| **Bluetooth (WCN3990 UART6)** | 🟡 | Power rails (`ldoa7`, `smpa4`, `ldoa17`, `ldoa25`), `rfclka2`, GENI UART6 clocks (7.3728 MHz), and GENI FIFO packing (`0x4380e`/`0xc3e0e`) fixed — internal loopback passes. `0xc0` @ 2400 baud + `0xfc` @ 115200 baud + transient `S_ERRORS` clearing and `2000 ms` `getver` timeout implemented; awaiting readback verification. |
| **Audio (Speaker / Mic)** | ❌ | `audio=0 adsp=0`: `beryllium` uses `tas2559` (`0x4c` on `i2c5`) + `wcd9340` + ADSP (not Dipper's `tas2557`); not ported yet. |
| **Cellular / Cameras / GPS** | ❌ | `modem=0`, cameras and GNSS not enabled yet. |

---

## Repositories & Branches

- **Kernel & Drivers**: [`napca/hakios-xnu-kernel`](https://github.com/napca/hakios-xnu-kernel) (fork of `oosexgang/hakios-xnu-kernel`)
- **Boot Image Packer & Tools**: [`napca/xnu-opencore`](https://github.com/napca/xnu-opencore) (fork of `oosexgang/xnu-opencore`)
- **POCO F1 Docs & Evidence**: [`napca/hakios-beryllium`](https://github.com/napca/hakios-beryllium)

---

## Build & Installation Guide

### Prerequisites (Linux x86_64)
- `git`, `python3`, `7z` (7-Zip 23+ for APFS extraction), `gcc`/`clang`, `meson`, `ninja`, `bison`, `flex`, `adb`, `fastboot`
- Cross-toolchain & SDK: `theos` (`cctools`) and `iPhoneOS16.5.sdk` (placed in `theos/` and `sdks/iPhoneOS16.5.sdk`)
- Unlocked POCO F1 (`beryllium`) with `darwin` partition (`sda22`, 20 GiB) if booting from UFS (`root_apfs=ufs_darwin`)

### 1. Build the Kernel (`WIFI_BACKEND=ath10k`)
```bash
cd hakios-xnu-kernel
THEOS=/path/to/theos \
DARWIN_SDK=/path/to/sdks/iPhoneOS16.5.sdk \
TOOLCHAIN=cctools \
WIFI_BACKEND=ath10k \
JOBS=9 \
kernel/build.sh -j9
```
Output: `../xnu-12377-hakios/BUILD/obj/mach.development.bcm2837`.

### 2. Build `loader.efi`
```bash
cd hakios-xnu-kernel
LOADER_CFLAGS="-DHAKIOS_LOADER_NO_RAW_LOG=1" arch/arm64/boot/build.sh
```
*(Compiling out raw loader logging prevents `loader.efi` from touching `logdump` during `oops` runs.)*

### 3. Build Userland / Rootfs (No Apple Files Shipped)
- **iOS 27**: Download your own iOS 26/27 IPSW, unpack with `hakios-xnu-kernel/darwin/tools/unpack.sh`, build injected dylibs with `hakios-xnu-kernel/darwin/userland/inj26.sh`, and build `flashboot.apfs` / `root26-darwin.apfs`.
- **iOS 16.5**: Download `iPhone10,3,iPhone10,6_16.5_20F66_Restore.ipsw` from Apple's CDN, unpack with `sysimage/unpack.sh`, and build with:
  ```bash
  GL=1 REST=1 MODEM=1 SYSTEM=1 hakios-xnu-kernel/userland/userland/build.sh
  ```

### 4. Stage & RAM-Boot (`fastboot boot`, No Flashing)
1. Stage `EFI/` (`BOOT/BOOTAA64.EFI` from `loader.efi`, `OC/Kernel/kernel`, `OC/Darwin/{boot.apfs,root.apfs,identity.bin}`, `OC/DeviceTree/{board.dts,soc.dtsi}`, and `OC/config.plist` with `ufs_oops_log=1 loader_return_after=300`).
2. Pack `boot.img`:
   ```bash
   python3 xnu-opencore/opencore pack EFI -o boot.img
   ```
3. Reboot POCO F1 (`8b4b2f9a`) into bootloader and RAM-boot:
   ```bash
   adb -s 8b4b2f9a reboot bootloader
   fastboot -s 8b4b2f9a boot boot.img
   ```
   After `loader_return_after=300` seconds, the device returns to Android/bootloader and kernel logs can be read back from the `oops` partition via `device-evidence/poco-f1/read_oops_verified.py`.

---

## Safety Rules
- Never flash, erase, or format `boot`, `dtbo`, `vbmeta`, `super`, `userdata`, or `persist`.
- Always qualify `adb -s <serial>` and `fastboot -s <serial>`.
- Never commit or push Apple IPSW contents, `sdks/`, `*.apfs`, `boot.img`, `oops*.bin`, or vendor firmware binaries.

---

## Credits & Note
- **Note**: This port and documentation were **fully vibecoded**.
- **HakiOS** (`oosexgang/hakios-xnu-kernel`, `oosexgang/xnu-opencore`): Upstream XNU port, EFI loader (`loader.efi`), UFS/Adreno/WLED/haptic/BT/Wi-Fi drivers, and userland tooling.
- **hakios-fajita / OPiOS** (`kiwiiiii-eth/hakios-fajita`, `kiwiiiii-eth/hakios-xnu-kernel`): SDM845 reference drivers (`bt3990`, `haptic8998`, `mpss845`, `adsp845`) and iOS 16.5 / 26 bring-up notes.
- **dipper-xnu**: Xiaomi Mi 8 (SDM845) peripheral bring-up reference used by the `mi8_*` drivers.

