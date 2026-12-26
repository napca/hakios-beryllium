#!/usr/bin/env python3
"""Review a local UI run offline. Never launches, unlocks, or modifies a run.

Reported final-log authentication is cross-checked, not independently recreated.
Observer messages and aggregate process snapshots cannot qualify UI continuity.
"""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def review(directory):
    directory = Path(directory)
    errors = []

    def load(name):
        path = directory / name
        if not path.exists():
            return None
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(value, dict):
                raise ValueError("expected object")
            return value
        except (OSError, ValueError):
            errors.append(f"unreadable or invalid {name}")
            return None

    names = ("one-boot.lock", "boot-command.json", "send-result.json",
             "boot-attempt.json", "fastboot-boot.log", "completed.json",
             "coordinator-closure.json")
    # Any existing latch, even malformed/empty, excludes an unused candidate.
    markers = {name: ((directory / name).exists() or (directory / name).is_symlink())
               for name in names}
    manifest = load("run-manifest.json")
    if manifest is None:
        errors.append("missing valid run-manifest.json")
    checks = {}
    for name, key in (("boot.img", "boot_sha256"), ("kernel", "kernel_sha256")):
        try:
            actual = digest(directory / name)
            checks[name] = bool(manifest and actual == manifest.get(key))
        except OSError:
            checks[name] = False
        if not checks[name]:
            errors.append(f"{name} missing or differs from manifest")

    command = load("boot-command.json")
    if markers["boot-command.json"]:
        if command is None or not manifest or command.get("boot_sha256") != manifest.get("boot_sha256"):
            errors.append("send-intent image binding missing or inconsistent")
    closure = load("coordinator-closure.json")
    completed = load("completed.json")
    if closure is not None and manifest:
        for key in ("boot_sha256", "kernel_sha256"):
            if closure.get(key) != manifest.get(key):
                errors.append(f"closure {key} differs from manifest")

    sent = any(markers[name] for name in ("boot-command.json", "send-result.json",
                                         "boot-attempt.json", "fastboot-boot.log"))
    closed = markers["coordinator-closure.json"] or markers["completed.json"]
    if closed:
        state = "closed"
    elif sent:
        state = "send-intent-or-send-recorded; outcome unresolved"
    elif markers["one-boot.lock"]:
        state = "attempt-latched; no send record found"
    else:
        state = "no attempt markers found; authorization and live preflight not assessed"

    auth = load("final-log-analysis.json")
    auth_matches = False
    if auth is not None:
        try:
            log = directory / "final-loader-log.txt"
            digest_ok = (digest(log) == auth.get("sha256") and
                         log.stat().st_size == auth.get("length"))
            if not digest_ok:
                errors.append("final log differs from reported final-log-analysis digest/length")
            if auth.get("authenticated_return") is False:
                if (auth.get("matches_cmdline") not in (True, False) or
                        auth.get("changed_from_preboot") not in (True, False) or
                        auth.get("reason") is not None or auth.get("code") is not None or
                        auth.get("loader_return_recorded") not in (False, None)):
                    errors.append("non-returning final log record contains inconsistent return fields")
            else:
                auth_matches = (digest_ok and
                                auth.get("matches_cmdline") is True and
                                auth.get("changed_from_preboot") is True and
                                auth.get("reason") == 0 and auth.get("code") == 0)
                if not auth_matches:
                    errors.append("final log does not match reported fresh successful return binding")
        except OSError:
            errors.append("final-loader-log.txt missing for final-log-analysis record")

    observations = []
    path = directory / "observer-events.jsonl"
    if path.exists():
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                event = json.loads(line)
                if not isinstance(event, dict):
                    raise ValueError("expected observer object")
                # Minimized private summary; observer-provided strings remain private.
                observations.append({key: event[key] for key in
                                     ("recorded_at", "screen", "settings_cycles", "ui_qualified",
                                      "smooth_responsiveness_qualified")
                                     if key in event})
        except (OSError, ValueError):
            errors.append("unreadable or invalid observer-events.jsonl")

    return {
        "state": state,
        "never_reuse": any(markers.values()),
        "launch_readiness": "not assessed; this tool cannot authorize a launch",
        "markers": markers,
        "artifact_hash_checks": checks,
        "reported_final_auth_binding_matches": auth_matches,
        "completion_record_present": completed is not None,
        "closure_record_present": closure is not None,
        "observer_reports": observations,
        "ui_qualification": "not established by this tool",
        "required_ui_evidence": [
            "timestamped repeated responsive Settings/Home cycles with an explicit count",
            "matched Preferences process lifecycle/continuity and distinct watchdog review",
            "authenticated return, persistent-data result and protected-region comparisons",
            "measured host/boot clock anchor for stack/action correlation",
        ],
        "errors": errors,
        "limits": "Host-only cross-check; no device access, signature verification, live protection or independent UI observation",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    result = review(args.directory)
    print(json.dumps(result, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
