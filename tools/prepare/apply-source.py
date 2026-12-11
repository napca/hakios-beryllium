#!/usr/bin/env python3
"""Verify or apply the exported source layer. Never builds or contacts devices."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def run(tree, *args):
    return subprocess.check_output(["git", "-C", str(tree), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=("kernel", "opencore"))
    parser.add_argument("tree", type=Path)
    parser.add_argument("--check", action="store_true", help="Check only; leave destination untouched")
    args = parser.parse_args()
    lock = json.loads((ROOT / "upstream.lock.json").read_text())["components"][args.component]
    manifest = json.loads((ROOT / "source-manifest.json").read_text())["components"][args.component]
    tree = args.tree.resolve()
    if run(tree, "rev-parse", "HEAD").decode().strip() != lock["revision"]:
        parser.error("destination HEAD does not match pinned upstream")
    if run(tree, "status", "--porcelain", "--untracked-files=all").strip():
        parser.error("destination must have no tracked changes or untracked files")
    patch = ROOT / manifest["patch"]
    if hashlib.sha256(patch.read_bytes()).hexdigest() != manifest["patch_sha256"]:
        parser.error("patch checksum mismatch")
    for item in manifest["files"]:
        path = tree / item["path"]
        if not path.resolve().is_relative_to(tree):
            parser.error("source path escapes destination")
        expected = item["baseline_sha256"]
        if path.is_symlink() or (expected is None and path.exists()):
            parser.error(f"unexpected existing path: {item['path']}")
        if expected is not None and (not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected):
            parser.error(f"baseline content mismatch: {item['path']}")
    board = tree / "arch/arm64/boot/dts/beryllium"
    if args.component == "kernel" and board.exists():
        parser.error("board destination already exists (including ignored local content)")
    # Verify every artifact, including board files, before touching the destination.
    for artifact in json.loads((ROOT / "source-manifest.json").read_text())["artifacts"]:
        if hashlib.sha256((ROOT / artifact["path"]).read_bytes()).hexdigest() != artifact["sha256"]:
            parser.error(f"artifact checksum mismatch: {artifact['path']}")
    run(tree, "apply", "--check", str(patch))
    if args.check:
        print("PASS: baseline, checksums, destination safety, and patch applicability")
        return
    run(tree, "apply", str(patch))
    if args.component == "kernel":
        board.mkdir(parents=True)
        for name in ("board.dts", "soc.dtsi"):
            (board / name).write_bytes((ROOT / "configs/beryllium" / name).read_bytes())
    for item in manifest["files"]:
        path = tree / item["path"]
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
        if actual != item["sha256"]:
            raise SystemExit(f"FAIL: replay content mismatch: {item['path']}")
    print(f"PASS: applied and verified {len(manifest['files'])} source files; no build or device operations")


if __name__ == "__main__":
    main()
