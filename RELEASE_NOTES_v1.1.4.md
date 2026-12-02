# SHAOHAO v1.1.4 — release-layer closure

**Date**: 2026-12-02

This release fixes the public delivery layer. It does **not** add networking capability.

## Fixed

- README no longer claims the read-only endpoint source is in the source tree.
- Linux/macOS guide now gives the actual source clone/archive path, ten-case command, and the
  Release platform path for the minimal node.
- External AI onboarding no longer tells users to install `a9-mcp-readonly` from PyPI; the wheel
  is a Release asset.
- CAPABILITIES.yaml is valid YAML; primary + supplemental claims have unique IDs, verify paths,
  golden values and limits.
- A single latest-Release asset guide and canonical checksum file are attached.

## Not included

- **v4 Indra bridge**: local candidate only; not in source or Release pending independent
  Work acceptance.
- Read-only HTTP endpoint source (`a9_viz_data.py`): not in this source tree.
- Resident state/checkpoints/credentials/research email data.

## Still HOLD

- Portal/Release/download checksum unification is only partially addressed; the Release canonical
  file is authoritative, but the website copy must be regenerated after deployment.
- R151 large-download reliability.
- Dynamic center/knowledge sharing/observation publicization.
- Mail remains HOLD; no formal emails sent.

## Boundary

No mother/internal state/credentials; no V1 or native-dynamics change.
