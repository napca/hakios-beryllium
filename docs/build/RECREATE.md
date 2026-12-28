# Rebuilding the Poco F1 workspace (2026-12-29)

## Pick one source revision

For the December graphics, audio, WLED, wireless and OpenDuet changes, start in an empty directory. Use Bash, Git and Python 3.11+ on Linux. Keep at least 100 GiB free for a complete workspace and extra space for backups. Record the main repository revision with `git rev-parse HEAD` before changing directories.

```bash
set -eu
git clone -b beryllium-source --single-branch https://github.com/napca/hakios-xnu-kernel.git hakios-xnu-kernel
cd hakios-xnu-kernel
git checkout --detach 7567374eb89070756b3e24c4df53f552d6c9b269
test "$(git rev-parse HEAD^{tree})" = b46f61363d9a4f3906a6d6cb98c3bc5830532617
for suite in boards mkboot lx_irq lx_register_map lx_radio_memory lx_snoc_stop mi8_worker_drain bt_job_policy bt_retry_overlay; do
    python3 -B "workbench/${suite}_test.py"
done
```

Use this checkout's own `arch/arm64/boot/dts/beryllium`. The separate [patch replay](../../README.md#prepare-the-source-layer) reconstructs a different integration and standalone OpenCore from the lockfile. Keep it in a second directory. Its USB, modem and pin keys fail this kernel's board parser. Never apply the historical kernel patch on top of this checkout. Run `bash workbench/run.sh` for broader coverage; a complete pass on this export is unconfirmed. Keep logs and check exit status.

For a historical UEFI reference only, from the main repository root with the new kernel as a sibling:

```bash
git clone https://github.com/oosexgang/xnu-uefi.git ../uefi-reference
git -C ../uefi-reference checkout --detach 7fc79679883c8fe4e4859470c2fc30398da30692
board=arch/arm64/boot/dts/beryllium
cp ../hakios-xnu-kernel/$board/{board.dts,soc.dtsi} ../uefi-reference/$board/
cp docs/build/UEFI-board.md ../uefi-reference/$board/README.md
```

These two DTS files match the development UEFI files after replacing the unique storage GUID with zeros. Geometry is historical. No example authorizes storage access.

## Host build and private inputs

Follow [input collection](INPUTS.md) and [kernel, loader and EFI layout](BUILD.md). Use a clean private output directory, the 16.5 SDK, cctools ld64, Theos, ldid, clang, 7-Zip 23+, unzip and blacktop ipsw. Supply matching board firmware under `firmware/beryllium/fw/`. Export THEOS, DARWIN_SDK, TOOLCHAIN=cctools, HAKIOS_BOARD=beryllium and WIFI_BACKEND=none for the baseline kernel build. Run `kernel/build.sh -j9` before the userland scripts. Use the raw-log-disabled loader flags in BUILD.md. Never use an older resident image to validate new RMTFS reservations.

From the pinned kernel, set IPSW to the absolute path of your own iPhone12,1 iOS 27.2 (24B119) restore file. Check its BuildManifest. Use a new IOS directory; the tools regenerate trees. Keep the original cache and symbols for diagnostics.

```bash
export IOS="$PWD/../ios27-new" BOARD=beryllium BUILD=24B119
export OBJ="$IOS/obj"
test ! -e "$IOS"
bash darwin/tools/unpack.sh "$IPSW" "$IOS"
arch/arm64/tools/pacstrip cache "$IOS/dyld-strip" "$IOS"/dyld/dyld_shared_cache_arm64e{,.[0-9]*}
# Complete the build-specific cache preparation in darwin/README.md for 24B119 before continuing.
bash darwin/userland/inj26.sh
bash darwin/userland/metal.sh
SHARE=1 bash darwin/userland/root26-darwin.sh
LAUNCHDAEMONS="$IOS/jobs26" WORK="$IOS/image-tree-metal" python3 darwin/tools/mkimage26.py --prune --metal "$IOS/system27-metal.apfs"
sha256sum "$IOS"/*.apfs
```

Stop before any device commands in upstream instructions. For the historical private T5 workflow, retain `staging-t5-image-20261222/image-manifest.json`, its `ios/obj`, boards, diagnostic changes and the T8 evidence tools. Resolve old scratch paths to a new work tree: use this checkout's `tools/apfs/mkapfs.py`, the matching staged `obj/boards` and rebuilt arm64e libraries (`pacstrip macho` then `ldid -S`). Verify all manifest hashes before use. A missing private input or mismatch means a new build identity. The historical T5 system SHA-256 was `2462e13470acfcb7a5b452c611719bd3d90f688b1813edb1feabaca199e22ac0`. Public source cannot reconstruct private identities, logs, authorization, exact signed binaries or phone backups. No full clean image build or boot of this export is claimed.

## Validate and recover local files

From the main repository run `python3 -B tools/tests/check-docs.py`, `python3 -B tools/tests/test_export_source.py` and `python3 -B tools/tests/test_review_ui_run.py`. With retained private evidence, run `python3 -B tools/tests/analyze_t10_bt_lifecycle_13.py /path/to/T8-20261223`. It requires the outcome JSON, background wait JSON and hashed attempt 13 captures. Keep its output private. See [UI evidence](../validation/UI.md).

Legacy local APFS images may be stored alongside their old paths as `.zst` with a `.sha256` sidecar. For exact recovery, from the workspace root set `file` to the original relative path, for example `ios27/system27-ram.apfs`. Allow space for the full image. Keep archives private and back them up separately.

```bash
set -eu
test ! -e "$file"
zstd -d "$file.zst" -o "$file"
sha256sum -c "$file.sha256"
```

For any directory archived locally as `NAME.tar.zst`, check `sha256sum -c NAME.tar.zst.sha256` from the workspace root, then `tar --zstd -xpf NAME.tar.zst` into an empty workspace. Archive paths are relative to the workspace root. This restores local files only. Backups and test records must remain separate from disposable builds.
