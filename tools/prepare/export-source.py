#!/usr/bin/env python3
"""Export public text changes through disposable Git indices, never active indices."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
KERNEL_BASE = "81aa0e7c76d9a6ff1242a58c4d3dc1709766fe8e"
OPENCORE_BASE = "f6ce870d39b4f38bdafbb49fa5cf1804f4cf0afb"
# Source references and reviewed, public subsystem contracts travel with their
# code. Other Documentation entries may contain local device/run narratives.
PUBLIC_DOCUMENTATION = frozenset({
    "Documentation/boot-args.md",
    "Documentation/drivers.md",
    "Documentation/features.md",
    "Documentation/metal-glass.md",
    "Documentation/metal-plugin.md",
    "Documentation/whats-new.ru.md",
    "Documentation/poco-quarantine-audit.md",
    "Documentation/poco-wifi-stop-contract.md",
})
FINAL_EXPORT_NOTICE = "/* PUBLIC EXPORT: zero GPT identity; writer disabled unless privately configured. */\n"


def git(source, *args, **kwargs):
    return subprocess.check_output(["git", "-C", str(source), *args], **kwargs)


def sanitize(path, text):
    text = re.sub(r"poco-f1-[A-Za-z0-9]+-persistent", "poco-f1-PUBLIC00-persistent", text)
    text = text.replace("/tmp/opencode", "/tmp")
    text = re.sub(r"/home/[^\s\"']+", "/path/to/workspace", text)
    text = re.sub(r"device-evidence/poco-f1/[^\s\"')]+", "local/inputs/boot.img", text)
    if path == "board.dts":
        text = re.sub(r'(unique-guid\s*=\s*")[^"]+(";)', r'\g<1>00000000-0000-0000-0000-000000000000\2', text)
    if path == "drivers/board/ufs.c":
        # The native logger has a second, independent copy of the owner's GPT IDs.
        start = text.index("\n{", text.index("\nufs_poco_oops_identity(")) + 2
        end = text.index("\n}", start)
        text = text[:start] + """
	/* Public source has no qualified logging partition. */
	(void)lun; (void)blocks; (void)header; (void)e;
	return false;""" + text[end:]
    if path == "workbench/ufs_discovery_test.c" and 'getenv("POCO_GPT_PRIMARY")' in text:
        start = text.index('\tconst char *path = getenv("POCO_GPT_PRIMARY")')
        end = text.index('\tuint8_t *e = entry(u, 10);', start)
        text = text[:start] + '''\tle64(u->header + 32, u->blocks - 1);
	le64(u->header + 48, u->blocks - 3);
	memset(u->header + 56, 0x55, 16);
	part(u, 0, "boot", 1024, 2047);
	part(u, 10, "oops", 4096, 8191);
	memset(entry(u, 10), 0x66, 32);
	table_crc(u);
''' + text[end:]
        start = text.index('\tCHECK(windows == (which == 0)', start)
        end = text.index('\n}', start)
        text = text[:start] + '''\tCHECK(!windows && !thread_count && ufs_write_part == -1,
	    "unconfigured public POCO logger must refuse: %s", log_text);''' + text[end:]
    if path == 'workbench/poco_adsp_placement_test.py':
        text = re.sub(r"EVIDENCE = ROOT.parent .*?\nsys.dont_write_bytecode", "RUN = Path(os.environ['POCO_ADSP_RUN'])\nLIVE = Path(os.environ['POCO_ADSP_LIVE_DTB'])\nsys.dont_write_bytecode", text, flags=re.S)
    if path == 'workbench/adsp_memory_test.py':
        text = re.sub(r"assert hashlib.sha256\(blob\).hexdigest\(\) == '[0-9a-f]{64}'", "assert hashlib.sha256(blob).hexdigest() == os.environ['ADSP_DTBS_SHA256']", text)
    # Keep the final writer fail-closed without publishing the owner's GPT identity.
    if path in ("arch/arm64/boot/src/oops_final.c", "workbench/loader_oops_final_test.c"):
        text = re.sub(r"((?:efi_guid\s+(?:unique|disk|disk_guid)|\.unique_guid)\s*=\s*)\{[^{}]*\{[^}]*\}[^}]*\}", r"\g<1>{0}", text)
    if path == "arch/arm64/boot/src/oops_final.c":
        text = text.replace("#ifdef HAKIOS_LOADER_OOPS_FINAL", "#if defined(HAKIOS_LOADER_OOPS_FINAL) && defined(HAKIOS_OOPS_DEVICE_CONFIGURED)")
        # Keep the loader-part declaration first (the loader inventory checks it)
        # and make a second export of reviewed public source byte-identical.
        text = text.replace(FINAL_EXPORT_NOTICE, "")
        first, separator, rest = text.partition("\n")
        if first.startswith("/* Part of the loader (included by loader.c, not compiled alone): "):
            text = first + separator + FINAL_EXPORT_NOTICE + rest
        else:
            text = FINAL_EXPORT_NOTICE + text
    if path == "workbench/loader_oops_final_test.c":
        # Synthetic host fixture only; production writer stays disabled by default.
        fixture_flag = "#define HAKIOS_OOPS_DEVICE_CONFIGURED 1\n"
        text = fixture_flag + text.replace(fixture_flag, "")
    return text


def export(source, baseline, output, name):
    changed = git(source, "diff", "--name-only", "-z", baseline).decode().split("\0")
    new = git(source, "ls-files", "--others", "--exclude-standard", "-z").decode().split("\0")
    paths = sorted(set(changed + new) - {""})
    # Internal run narratives are not source inputs; ship explicit public source
    # references so MAINTAINERS and the generated bootargs remain reproducible.
    paths = [p for p in paths if (not p.startswith("Documentation/") or p in PUBLIC_DOCUMENTATION)
             and not p.startswith(("graphics/arcturus/validation/fixtures/", "arch/arm64/boot/dts/beryllium/"))
             and p not in (".gitignore", "SECURITY.md", "AGENTS.md", "TASKS.md", "PROGRESS.md", "BLOCKERS.md", "SKILL.md")]
    records = []
    with tempfile.TemporaryDirectory(prefix="beryllium-export-", dir="/tmp/opencode") as tmp:
        repo = Path(tmp)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        # A disposable index references baseline objects read from the source object store.
        objects = git(source, "rev-parse", "--git-path", "objects").decode().strip()
        objects = (source / objects).resolve()
        env = dict(os.environ, GIT_ALTERNATE_OBJECT_DIRECTORIES=str(objects))
        subprocess.run(["git", "-C", str(repo), "read-tree", baseline], env=env, check=True)
        for path in paths:
            if path == "apfs-work/fnvsum":  # Generated host executable
                continue
            current = source / path
            if current.is_symlink():
                raise ValueError(f"not a regular source file: {path}")
            try:
                old = git(source, "show", f"{baseline}:{path}", stderr=subprocess.DEVNULL)
            except subprocess.CalledProcessError:
                old = None
            if not current.exists():
                subprocess.run(["git", "-C", str(repo), "update-index", "--force-remove", "--", path], env=env, check=True)
                records.append({"path": path, "sha256": None, "baseline_sha256": hashlib.sha256(old).hexdigest() if old is not None else None})
                continue
            if current.is_symlink() or not current.is_file():
                raise ValueError(f"not a regular source file: {path}")
            raw = current.read_bytes()
            if b"\0" in raw:
                raise ValueError(f"binary input refused: {path}")
            public = sanitize(path, raw.decode("utf-8")).encode()
            if public == old:
                continue
            blob = subprocess.check_output(["git", "-C", str(repo), "hash-object", "-w", "--stdin"], input=public, env=env).decode().strip()
            mode = "100755" if current.stat().st_mode & 0o111 else "100644"
            subprocess.run(["git", "-C", str(repo), "update-index", "--add", "--cacheinfo", f"{mode},{blob},{path}"], env=env, check=True)
            records.append({"path": path, "sha256": hashlib.sha256(public).hexdigest(), "baseline_sha256": hashlib.sha256(old).hexdigest() if old is not None else None})
        patch = subprocess.check_output(["git", "-C", str(repo), "diff", "--cached", "--full-index", "--no-renames", baseline, "--"], env=env)
        destination = output / "patches" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(patch)
    return {"baseline": baseline, "patch": f"patches/{name}", "patch_sha256": hashlib.sha256(patch).hexdigest(), "files": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel", type=Path, required=True)
    parser.add_argument("--opencore", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New review directory, not the repository root")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output must not already exist")
    args.output.mkdir(parents=True)
    components = {
        "kernel": export(args.kernel.resolve(), KERNEL_BASE, args.output, "hakios-beryllium.patch"),
        "opencore": export(args.opencore.resolve(), OPENCORE_BASE, args.output, "opencore-beryllium.patch"),
    }
    board = args.kernel / "arch/arm64/boot/dts/beryllium"
    for name in ("board.dts", "soc.dtsi"):
        target = args.output / "configs/beryllium" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(sanitize(name, (board / name).read_text()))
    paths = [components[name]['patch'] for name in ('opencore', 'kernel')]
    paths.extend(['configs/beryllium/soc.dtsi', 'configs/beryllium/board.dts'])
    artifacts = [{'path': p, 'sha256': hashlib.sha256((args.output / p).read_bytes()).hexdigest()} for p in paths]
    (args.output / "source-manifest.json").write_text(json.dumps({"schema_version": 1, "components": components, "artifacts": artifacts}, indent=2) + "\n")
    print("Exported", sum(len(c["files"]) for c in components.values()), "source files into", args.output)


if __name__ == "__main__":
    main()
