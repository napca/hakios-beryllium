# POCO F1 source patch sets

Apply with [the source preparation tool](../tools/prepare/apply-source.py), not against arbitrary HEADs. Exact baselines are in [upstream.lock.json](../upstream.lock.json), affected file checksums in [source-manifest.json](../source-manifest.json).

- `hakios-beryllium.patch`: kernel, SDM845 drivers, graphics/runtime changes, init/persistence helpers, loader diagnostics, build integration, and host tests against the upstream HakiOS baseline.
- `opencore-beryllium.patch`: standalone OpenCore changes against upstream 0.7.0, including serial-qualified discovery, boot-image support, and software USB ownership signaling. The patch retains the local removal of the blanket `ufs_write` rejection; **it is not a safe-device-runner authorization policy**.

The kernel patch includes modifications to its own `kernel/patches/` series. Those inner patches target assembled XNU; do not apply them directly to the HakiOS repository.

## Public export differences

Active source checkouts are unchanged. Public copies replace private serials and paths, zero the owner's storage partition GUID, and zero the optional final-oops writer's disk/partition GUIDs. The final writer additionally requires `HAKIOS_OOPS_DEVICE_CONFIGURED`, absent by default. **Do not define that flag without privately configuring and qualifying exact identity and bounds.** Its host test explicitly opts in with synthetic zero-identity fixtures, not a real disk identity.

The persistence probe uses a public token rather than the original serial-bound token. It is therefore not compatible with the existing device's private seeded marker. Do not reseed or overwrite existing data to accommodate this export.

Internal `Documentation/` narratives, local `.gitignore` changes, and local `SECURITY.md` notes are omitted. An explicit allowlist retains generated boot-argument/feature references, driver inventory, graphics migration documentation, and reviewed Poco Wi-Fi quarantine/stop contracts. Board definitions are sanitized and shipped separately under `configs/beryllium/`, rather than duplicated in the kernel patch. Shader compiler test fixtures already present in upstream are changed as source arrays; no extracted Apple userland or vendor firmware is included.

No phone dumps, Android DTBs, partition images, calibration data, or generated Apple identity are shipped. See [obtaining your own inputs](../docs/build/INPUTS.md). Some optional image-correspondence tests still encode assumptions about the original local image; they do not supply that image and are not general-purpose acceptance tests for other owners' inputs.

These are broad integration snapshots, not a claim that every change is POCO-specific or independently qualified. Imported Mi 8 audio/reference modules do not mean POCO audio works. Licensing and provenance review remains necessary before distributing built artifacts.
