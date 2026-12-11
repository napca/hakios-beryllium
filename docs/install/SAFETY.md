# Device and storage safety

**No generic installer or partitioning procedure is supported. Back up your device before research work.** These are safety boundaries, not authorization for an agent or script to operate a phone.

## RAM boot is not a no-write guarantee

`fastboot boot` temporarily loads a boot image instead of flashing the Android boot partition. Once running, the kernel and loader may still write persistent APFS data or diagnostics. Existing experiments use a custom UFS layout; partition labels, sizes, indices, GUIDs, and ranges must be verified on the actual phone. Do not copy another device's layout or infer it from an old README.

## Required boundaries

- Device operations are owner-controlled and require task-specific authorization. Host documentation checks never contact a phone.
- Every `adb` and `fastboot` invocation must use `-s <POCO_SERIAL>` with the owner's actual serial. Verify product `beryllium` and identity before changing state. Never rely on whichever device happens to be connected.
- Never flash, erase, format, repartition, or overwrite Android `boot`, `recovery`, `dtbo`, `vbmeta`, `super`, `userdata`, `persist`, or metadata as part of this documentation workflow.
- **`logdump` is live Android `/metadata` on the tested device.** Never use generic `opencore log`, enable its legacy raw logger, or treat that partition as spare diagnostic storage. Keep `HAKIOS_LOADER_NO_RAW_LOG=1`.
- Diagnostic and persistent-data writes require verified identity, exact bounds, backups/rollback, protected-region checks, and readback. Stop on any mismatch.
- Preserve existing APFS data. An inconclusive probe is not permission to reinitialize, reseed, repair, or format it.
- Preserve active EFI, archived evidence, and previous artifacts. Use a new staging/run directory per test.

## Owner-operated boot, only after qualification

For an already prepared and verified device, the boot command has this form:

```sh
fastboot -s <POCO_SERIAL> boot /path/to/qualified/boot.img
```

Replace placeholders before use. Do not run this while another test is active. Successful transfer only proves the bootloader accepted bytes—not that XNU booted or the UI worked.

The existing diagnostic workflow uses `ufs_oops_log=1`, a 2246-pixel framebuffer height, and a single `loader_return_after=300`. These are experiment settings, not universal safe defaults. Retrieve, authenticate, and decode the logs after each run before the next test. Missing native panic records cannot exclude a late teardown panic. See [validation](../validation/VALIDATION.md).
