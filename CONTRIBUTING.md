# Contributing

This port is experimental. Start with [status](docs/STATUS.md), [development boundaries](docs/development/DEVELOPMENT.md), and [device safety](docs/install/SAFETY.md).

- Keep changes focused and match the existing directory layout.
- Preserve unrelated edits, local source trees, in-progress merges, and archived evidence. Do not move build inputs simply to tidy the repository.
- Do not operate a phone automatically from build, test, or documentation tooling.
- Report exact source/config versions, observed behavior, and validation limits. Separate physical tests from host checks and hypotheses.
- Never submit Apple files, firmware, SDKs, images, private device configuration, identifiers, or raw personal logs. Sanitize reports before sharing.
- Source contributions must retain upstream notices and identify their baseline and license. A patch against the wrong baseline is not reproducible.
- Review files explicitly before staging. Never use `git add .` in this mixed workspace.
- Do not commit, push, publish, or create releases without owner authorization.

For documentation changes:

```sh
python3 -B tools/tests/check-docs.py
git diff --check
```

These checks run offline and do not qualify hardware or kernel builds. See [validation](docs/validation/VALIDATION.md) for reporting requirements.
