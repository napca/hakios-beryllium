# Development layout and source provenance

## What this repository owns

The outer `hakios-beryllium` repository owns public documentation, pinned upstream revisions, exported source patches, board definitions, manifests, and offline preparation/check tooling. Drivers remain in their upstream-relative paths inside the kernel patch rather than being duplicated in a second editable source tree.

| Location | Role | Handling |
| --- | --- | --- |
| `docs/` | Public build, safety, status, validation, and legal guides | Reviewed, tracked text |
| `tools/tests/` | Offline repository checks | Must not contact hardware |
| `tools/prepare/` | Public source export/application tools | Disposable indices; fresh destinations only |
| `patches/` | Kernel/driver/userland and standalone OpenCore source changes | Exact baselines in lockfile |
| `configs/beryllium/` | Public board/SoC definitions | Private storage GUID removed |
| `upstream.lock.json`, `source-manifest.json` | Source pins and checksums | Verified before patch application |
| `sources.json` | Observed external source revisions and caveats | Not a reproducible lockfile |
| `hakios-xnu-kernel/` | Separate kernel/driver source checkout | Preserve dirty files and in-progress merge |
| `xnu-opencore/` | Separate boot tools checkout | Preserve local changes |
| `xnu-12377-hakios/` | Assembled XNU build tree | Update only through assembly/build workflow |
| `beryllium/` | Older local board-package initialization | Active kernel definitions exported to `configs/beryllium/`; initial notes are not current hardware status |
| `dipper-xnu/`, `fajita/`, Linux reference trees | Separate reference projects | Read-only references for this task |
| `device-evidence/`, integration build directories | Private runs, artifacts, and evidence | Keep local; never bulk-stage |
| `ios27/`, `ios165/`, `sdks/`, `theos/` | External inputs/toolchains | Not redistributed |
| `SKILL.md` | Existing local continuation handoff | Contains private operational details; not a public tutorial |

No existing source tree or artifact directory is moved for cosmetic cleanup. `SKILL.md` is local-only: it was removed from tracking and all five prior local commits at the owner's request. Its working copy was preserved. Remote history requires a separately authorized force-push to update.

## Source state at documentation review

The kernel checkout reports local HEAD `61c0ff3c878528333f812cd96d05c0fea8df4c57`. The handoff records integration of upstream `81aa0e7c76d9a6ff1242a58c4d3dc1709766fe8e`, with an uncommitted merge and additional local changes. HEAD alone is not the tested source state. The boot-tools checkout reports HEAD `c451497f6967582fabbbf5ceaa7508dcfa898be8`, also with local work outside this outer repository's tracked source.

See [sources.json](../../sources.json). Do not finish a merge, commit, switch branches, reset, clean, or publish as part of a documentation reorganization.

## Exported device layer and remaining work

The current export covers 292 changed/new source files against the pinned baselines and the active kernel's two board-definition inputs. See [patch details](../../patches/README.md). Both patches cleanly replay and match exported content checksums; full build reproducibility is not yet qualified.

To regenerate a review snapshot without changing the active source trees or their Git indices:

```sh
python3 -B tools/prepare/export-source.py \
  --kernel /path/to/hakios-xnu-kernel \
  --opencore /path/to/xnu-opencore \
  --output /path/to/new-review-directory
```

Output must not already exist. Review every file and sanitization change before promotion; the exporter is not a substitute for a privacy/license audit. Preserve the active trees, original local GUIDs, and seeded persistence data unchanged.

1. Inventory changed source files and board/config inputs without copying private notes or binary inputs.
2. Identify the correct upstream baseline for each component; preserve author and license notices.
3. Export changes into a fresh review directory, with a source manifest and privacy audit. Review before promoting them to tracked patches or source files.
4. Pin exact upstream revisions and external input identities, explicitly distinguishing redistributable source from owner-supplied inputs.
5. Implement source application and host build checks; prove clean replay in a disposable environment without touching the active trees.
6. Only after complete clean-build verification describe the result as a reproducible build and add automated build workflows with appropriate license/input boundaries.

## Handoff discipline

Preserve existing local handoff and evidence. Public [status](../STATUS.md) describes capabilities; [validation](../validation/VALIDATION.md) describes evidence limits. Keep private run paths, job IDs, identifiers, and raw logs out of both. Hardware claims require physical evidence; source inspection and host tests cannot substitute for it.
