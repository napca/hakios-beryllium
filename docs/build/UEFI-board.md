> Historical board notes only. Earlier observations do not qualify T10–T17 or authorize storage operations.

# Xiaomi POCO F1 (`beryllium`)

| | |
| --- | --- |
| Device | Xiaomi POCO F1 (`beryllium`) |
| SoC | Qualcomm Snapdragon 845 (`sdm845`); `soc.dtsi` |
| State | Physical iOS 27 RAM boots completed; display, touch, brightness and haptics have evidence. Not daily-driver ready. |

The boot image is loaded with a temporary RAM boot, not flashed. Authorized native
oops logging and compact settings persistence do write their bounded storage
regions; do not describe these tests as entirely storage-read-only. Every physical
test requires fresh preboot capture and postboot oops retrieval/decoding.

## State

| What | Feature / boot argument | State |
| --- | --- | --- |
| Boot / display | OpenDuet, 1080×2246 | iOS 27 boots; laggy UI, no attributable boot-speed improvement established |
| Touch | Novatek NT36672A (`tianma`) | Working in earlier physical qualification; EBBG/FocalTech variant not qualified |
| Buttons | `buttons-pmic` / `buttons=1` | Ready (`pon = 0x008`, `volume-up = 0x0c5`) |
| CPU frequency | `cpufreq-epss` / `cpufreq=1` | Ready (`osm` layout, 2 domains `4 4`) |
| DDR bandwidth | `ddr-rpmh` / `ddr=1` | Ready (`rpmh { }` configured; verify `cmd-db` on live `fdt`) |
| Brightness / haptics | PMI8998 WLED / buffered LRA | User confirms manual/automatic brightness and vibration; settings recall unqualified |
| Temperature | `thermal { }` / `thermal=` | `tsens` configured (`tsens0`, `tsens1`) |
| RTC | `rtc { }` / `rtc=0` disables | Ready (`PM8998 RTC` at `0x060`) |
| GPU | Adreno 630 / Arcturus | Rendering, but UI still laggy and dropped swaps retained |
| Wi-Fi / Bluetooth | WCN3990 | Not working; MPSS/WLFW and Bluetooth GETVER startup incomplete |
| Audio | WCD9340 / TAS2559 / TAS2560 | Shared ADSP host work present, board routes and physical startup incomplete |
| USB | DWC3 / QUSB2 | Software ownership and DMA gates host-tested; physical PHY/routing/networking unqualified |
| Storage | `darwin` at LBA 24795136..30038010 | Verified GPT reclaim, 21,474,816,000 bytes; retained old payload is not new app-data storage |

Run `tools/boards.py status beryllium` in `hakios-xnu-kernel` to inspect readiness.

## Where the values come from

Initial `soc.dtsi` and `board.dts` addresses were sourced from mainline Linux:
- `arch/arm64/boot/dts/qcom/sdm845.dtsi`
- `arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium-common.dtsi`
- `arch/arm64/boot/dts/qcom/pm8998.dtsi`
- `drivers/clk/qcom/gcc-sdm845.c` and `drivers/clk/qcom/dispcc-sdm845.c`

All addresses (especially `rpmh { cmd-db }` and panel variant `tianma` vs `ebbg`) must be verified
against `/sys/firmware/fdt` from the target POCO F1.

## Notes & Blockers

1. **Boot artifacts:** Preserve the existing qualified EFI and archived boot images.
   Upstream's new in-tree OpenDuet and packaging flow are not automatically a
   qualified replacement. The original checkout has the real iPhone identity;
   a newly combined loader/kernel/bootstrap still needs a controlled RAM test.
2. **Board wiring:** SDM845 TLMM has East/North/South tiles; keep board-specific
   mappings and the already implemented Novatek path, not generic linear offsets.
3. **Touchscreen variants:** POCO F1 ships with either Tianma (`novatek,nt36672a-ts` on I2C14 `0x01`) or
   EBBG (`focaltech,ft8719` on I2C14 `0x38`). Neither is handled out-of-the-box by `board/ft5x06.c`
   (FT8719 requires firmware upload).
4. **SDK & IPSW:** Kernel compilation requires `iPhoneOS16.5.sdk` (e.g., via `theos/sdks` or `~/theos`), and
    Darwin boot requires your own IPSW (`build.config.darwin27` / `darwin/userland/`).
