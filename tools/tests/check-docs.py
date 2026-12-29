#!/usr/bin/env python3
"""Check public Markdown file links and source metadata offline; no device I/O."""

import json
import hashlib
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]


def check(root):
    errors = []
    documents = sorted(root.glob("*.md"))
    for directory in ("docs", "patches", "configs"):
        documents += sorted((root / directory).rglob("*.md"))
    documents = [path for path in documents if path.name != "SKILL.md"]
    for document in documents:
        text = document.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]*\]\(([^\s)]+)\)", text):
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            destination = (document.parent / unquote(url.path)).resolve()
            if not destination.is_relative_to(root.resolve()):
                errors.append(f"{document.relative_to(root)}: link escapes repository: {target}")
            elif not destination.exists():
                errors.append(f"{document.relative_to(root)}: missing link: {target}")

    try:
        sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
        assert sources["schema_version"] == 1, "unexpected schema version"
        assert sources["kind"] == "observed-workspace-sources", "unexpected metadata kind"
        assert sources["reproducible"] is False, "source export must precede a reproducibility claim"
        assert sources["reason"], "missing reproducibility caveat"
        assert sources["components"], "missing components"
        for component in sources["components"]:
            assert component["name"], "missing component name"
            assert component["repository"].startswith("https://github.com/"), "invalid source URL"
            assert re.fullmatch(r"[0-9a-f]{40}", component["observed_head"]), "invalid revision"
            assert component["local_changes_required"] is True, "missing local-change caveat"
            if "integrating_upstream" in component:
                assert re.fullmatch(r"[0-9a-f]{40}", component["integrating_upstream"]), "invalid upstream revision"
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as error:
        errors.append(f"sources.json: {error}")
    try:
        manifest = json.loads((root / "source-manifest.json").read_text())
        lock = json.loads((root / "upstream.lock.json").read_text())
        exported = manifest["components"]
        pinned = lock["components"]
        if not isinstance(exported, dict) or not isinstance(pinned, dict):
            raise ValueError("components must be objects")
        missing = pinned.keys() - exported.keys()
        unpinned = exported.keys() - pinned.keys()
        if missing:
            raise ValueError("missing from source-manifest.json: " + ", ".join(sorted(missing)))
        if unpinned:
            raise ValueError("missing from upstream.lock.json: " + ", ".join(sorted(unpinned)))
        if not exported:
            raise ValueError("no components")
        for name, component in exported.items():
            assert component["baseline"] == pinned[name]["revision"], "baseline/lock mismatch"
            patch = root / component["patch"]
            assert hashlib.sha256(patch.read_bytes()).hexdigest() == component["patch_sha256"], "patch hash mismatch"
            for item in component["files"]:
                assert not Path(item["path"]).is_absolute() and ".." not in Path(item["path"]).parts, "unsafe source path"
        for artifact in manifest["artifacts"]:
            artifact_path = Path(artifact["path"])
            assert not artifact_path.is_absolute() and ".." not in artifact_path.parts, "unsafe artifact path"
            assert artifact_path.suffix in (".patch", ".dts", ".dtsi"), "non-source artifact in public export"
            data = (root / artifact_path).read_bytes()
            assert hashlib.sha256(data).hexdigest() == artifact["sha256"], "artifact hash mismatch"
            assert b"\0" not in data and b"GIT binary patch" not in data, "binary data in public source artifact"
            data.decode("utf-8")
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as error:
        errors.append(f"source export: {error}")
    return documents, errors


if __name__ == "__main__":
    documents, errors = check(ROOT)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    print(f"PASS: {len(documents)} public Markdown files and source metadata (offline only)")
