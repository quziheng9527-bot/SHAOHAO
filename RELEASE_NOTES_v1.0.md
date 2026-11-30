# Release Notes — v1.0 (candidate)

**Status: pre-release candidate. Not tagged, not pushed, not published.**
**Date: 2026-11-29**

---

## What this release is

A **verification package**: documents, a machine-readable operation spec, ten self-checking
reproduction cases, and the source of the read-only HTTP endpoints.

It is **not** a runnable distribution of the resident loop. See "What does not run" below.

## What works from this package

| Check | Command | Expected |
|---|---|---|
| Package self-test (18 items) | `python a9_release_selftest.py --root <dir>` | `passed=18, failed=0` |
| Read-only endpoints (6) | `python a9_viz_data.py --port 8791` | all six return 200 |
| Reproduction cases (10) | `python repro/cases/verify.py` | `{"passed": 10, "total": 10}` |

Verified in a **fresh venv** (Python 3.12, 11 packages installed from `release_requirements.txt`):
self-test 18/18 in 8.5 s.

## What does not run from this package

**The resident runner cannot be started from the whitelist release.**

```text
FileNotFoundError:
  _unified/history/dual/a9_action_mapping_candidate_20261122/mapping_candidate_analysis.json
```

That asset is research evidence and is deliberately excluded from the publishable whitelist.
Running the resident loop requires the full engineering tree, which is **not** part of this release.
If you need a runnable system, this package is the wrong artifact.

## Requirements

- Windows or Linux, Python 3.12
- `pip install -r release_requirements.txt`
  - the requirements file starts with `# -*- coding: utf-8 -*-`; without that header pip fails on
    GBK-locale systems (found during fresh-venv testing)
- No GPU, no external model, no API key

## Known limitations (read before citing anything)

- Spectral and contraction results hold for **linear aggregation near the fixed point** only.
- Z3 performs the proof search; A9 adds verdict classification and refusal semantics, not solving speed.
- The four-state verdict taxonomy includes `INCONSISTENT` and `UNDERDETERMINED`; it does not make
  the solver stronger.
- Distance-moment identities are exact over integers, but are **not faster** than mature libraries at
  n ≤ 32 (measured crossover around n ≈ 64–128).
- No AGI, consciousness, autonomy, or "emergent" claims are made or implied.

## Licence

Apache License 2.0 — **candidate, pending owner confirmation**.
Third-party licences are bundled under `THIRD_PARTY_LICENSES/`; attribution in `NOTICE`.
No copyleft components.

## Integrity

- `SHA256SUMS.txt` — 221 entries, verified 221/221 at build time.
- `MANIFEST.json` — file count, byte size, self-test result, exclusions.

## Exclusions

The following are never part of this release: traces, full event logs, inbox/outbox, checkpoints,
ARC raw records, research reports, and any credential or machine-specific path.
