# SHAOHAO v1.1.3 — release-layer fixes

**Date**: 2026-12-02

This release fixes public claims and hash consistency. It does **not** add a new networking
capability.

## Fixed

- README no longer claims that the read-only endpoint source is shipped in this repository.
- `capabilities.json` version/spec SHA256 updated to the actual `ai_spec/A9_AI_SPEC_v1.0.md`.
- Linux/macOS source installation added in `docs/LINUX_MACOS.md`.
- Release-layer status documented in `llms.txt` and `CHANGELOG.md`.

## Not included

- **v4 Indra bridge**: remains a local candidate; not published pending independent Work acceptance.
- **v3/v4 B2/B4/B5**: not claimed as public capability.
- **Read-only endpoint source**: not present in this source tree; endpoint commands must not be
  presented as runnable from the repository alone.
- **Resident state/checkpoints/credentials**: not published.

## Still HOLD (from independent public acceptance)

- Portal `downloads/SHA256SUMS_FINAL.txt` 404; Release `SHA256SUMS.txt` missing portal entry.
- R151 large download reliability.
- Dynamic center/knowledge sharing/observation publicization.
- Mail drafts: 6/28 link mismatches; authentication statements conflict; mail remains HOLD.

## Boundary

No mother/internal state/credentials. No formal research emails. No native-dynamics or V1 change.
