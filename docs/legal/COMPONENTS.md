# Component provenance review

Reviewed from local source on 2026-12-16, with offline build-input
qualification updated on 2026-12-22. This inventory records evidence and
remaining gaps; it is not a new license grant or a completed distribution audit.
The [source-only and license boundary](LEGAL.md) still applies.

| Component | Source/version evidence | Observed license/notices | Qualification boundary |
| --- | --- | --- | --- |
| HakiOS kernel integration | Kernel upstream/revision in [upstream.lock.json](../../upstream.lock.json); resulting source hashes in [source-manifest.json](../../source-manifest.json) | Exported `NOTICE.md` describes APSL-2.0 kernel/loader work and separately licensed files; source notices remain authoritative | Integration snapshot; per-file imported-driver attribution review remains open |
| Apple XNU | Exported `kernel/UPSTREAM`: `xnu-12377.121.6`, `ac9718fb1af618d5ce8678d0dc6e8a58f252216f` | APSL-2.0 and per-file notices | Fresh kernel build used this baseline; not a full-system license determination |
| OpenCore/OpenDuet integration | Independent repository/revision in upstream lock; five replay-verified source records | Upstream and per-file terms | Reviewed source replay; prebuilt firmware and packaged images are excluded |
| Arcturus | Exported `graphics/arcturus/` source and its retained `LICENSE` | MIT, copyright 2025–2026 HakiOS authors | Not a blanket license for shader inputs, Mesa or vendor firmware |
| Mesa compiler | Exported `graphics/arcturus/tools/mk-mesa.sh`: 25.0.7, archive SHA256 `592272df3cf01e85e7db300c449df5061092574d099da275d19e97ef0510f8a6` | Component manifest says MIT; Mesa's individual files/notices must also be retained | Fetch pin matches script; current audit did not rebuild the graphics stack or inventory every linked Mesa source |
| Optional ath11k | Exported `kernel/lx/build.sh`: Linux 7.0.14, archive SHA256 `de9999b784d2293f00d39c62d8f92a08ab8a54bc4e80ffd250a0c09cb07a0f98` | Manifest says BSD-3-Clause-Clear; inspect selected source notices too | Separate optional backend, not selected by the public kernel build |
| Optional ath10k | Exported `kernel/lx/ath10k-inputs.json` and `stage-ath10k.py`: Linux 7.0.14, archive SHA256 `de9999b784d2293f00d39c62d8f92a08ab8a54bc4e80ffd250a0c09cb07a0f98`; every original driver and shared regulatory input has its own SHA256 pin | Manifest records 64 `ath10k/*` source files with SPDX ISC identifiers and 6 shared regulatory files with Atheros/Qualcomm Atheros/Neratec ISC-form permission notices | Source pin and clean host component build with cctools verified offline; the staging tool rejects corrupted, extra, symlinked, and nonregular inputs without overwriting existing stages. Exported SNOC adaptations remain in `kernel/lx/ath10k-patches/`; hardware bring-up and complete system build remain unqualified |
| FreeBSD LinuxKPI | Exported build scripts select 15.1 source archive SHA256 `cf5762da53fd52e1eaf0f9ceee9bf58cbe314c821031d0d9ffa76823185a89e1` | Manifest identifies BSD-2-Clause; extracted tree includes `COPYRIGHT` and individual notices | Clean disposable stage checked the archive SHA256 on 2026-12-22; inventory selected files and patch notices separately for release |
| libdeflate/libzbitmap | Exported `NOTICE.md`, `fs/apfs/` and component pin for libdeflate | MIT for libdeflate; GPL-2.0+ OR MIT for libzbitmap, taken under MIT according to retained notice | Preserve original file notices; verify against exact source for a release |
| SDKs, Apple userland and firmware | Locally supplied inputs; [input inventory requirements](../build/INPUTS.md) | Applicable Apple/vendor terms, independently of this project's source license | Excluded from source export; local availability is not redistribution authorization |

## Remaining work

- Keep the exact ath10k input manifest, staging script, and adaptation patches
  bound when Linux inputs change. Hardware Wi-Fi bring-up remains a separate
  qualification task.
- Review imported SDM845/Mi 8 modules and modifications individually. Descriptive
  references to Linux or a copyright line alone do not establish their origin.
- Inventory the actual linked Mesa, LinuxKPI and APFS objects for the selected
  full-system build, preserving their own notices and applicable source terms.
- Resolve the outer repository's original-content licensing choice with its
  owner. Do not replace dependency licenses with a blanket project license.

No proprietary source, SDK headers, firmware, private identity or raw hardware
capture is included in this inventory.
