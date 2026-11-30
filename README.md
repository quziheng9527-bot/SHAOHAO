# A9 — Dynamical System on Recursive Topologies

作者：屈登飞

Exact spatial reasoning, integer constraints, geometry, and verifiable computation.

**This repository is a verification package (spec v1.0.1), not a runnable distribution.**
It ships the spec, documents, ten self-checking cases and the read-only endpoint source.
The resident runner requires additional state assets that are not published; see "What does not run".

A 9-node recursive-topology dynamical system with a fixed mathematical structure, a
replaceable computation layer, and read-only verification endpoints.

**Not a language model.** No GPU, no external model, no API key is required to verify it.

---

**For AI agents:** see [`docs/EXTERNAL_AI_ONBOARDING.md`](docs/EXTERNAL_AI_ONBOARDING.md) — install the
read-only MCP server, call four tools, and re-run the ten cases yourself.

## What is verifiable right now

| Entry | What it shows | Time |
|---|---|---|
| `repro/cases/case1_contraction.py` | Spectrum of the 9-node operator; exact contraction bound `0.600625 = 0.775²` | <0.1 s |
| `repro/cases/case2_moments.py` | Squared/quartic distance moment identities, exact over integers | <1 s |
| `repro/cases/case3_verdicts.py` | Four-state verdicts: ENTAILED / REFUTED / INCONSISTENT / UNDERDETERMINED | <0.1 s |
| `repro/cases/case4_directed_spectrum.py` | When a directed operator admits a real spectrum | <0.1 s |
| `repro/cases/case5_finite_time_consensus.py` | Finite-time consensus, exact rational check | <1 s |
| `repro/cases/case6_cosine_rank2.py` | Cosine-kernel rank-2 identity; exact `−1` for equally spaced phases | <0.1 s |
| `repro/cases/case7_quantized_phase.py` | Deviation of `−1` under 24-slot quantization; minimal-rank criterion | ~2 s |
| `repro/cases/case8_feedback_checks.py` | Three independent checks (Z=0 condition, Φ₂₄ exact test, spectral rank) | ~2 s |
| `repro/cases/case9_vanishing_counts.py` | Closed-form counts for vanishing sums of roots of unity | ~3 s |
| `repro/cases/case10_vanishing_predicate.py` | O(n) vanishing predicate for prime-power m | ~1 s |

```bash
python repro/cases/verify.py     # expect: {"passed": 10, "total": 10}
```

Every case prints JSON with a `pass` field and carries its own boundary note.
`repro/CAPABILITIES.yaml` lists each claim with its **limit** — read the limits before citing numbers.

## Structure

```text
ai_spec/      machine-readable operation spec (single version, with SHA256)
docs/         (reserved)
en/, zh/      unified product statements
philosophy/   background only; not proof of capability
repro/        ten self-checking cases + capability manifest
AGENTS.md     instructions for coding agents
```

## What does not run here

The resident runner (`a9_resident_runner.py`) needs a start checkpoint and three state assets that
are deliberately not published. Running the full loop therefore requires the internal engineering
tree; this repository supports verification and the read-only endpoints only.

## What this repository is not

- Not a faster solver. Proof search is done by Z3; what A9 adds is verdict classification and
  refusal semantics.
- Not a general reasoning engine. The service entry refuses externally injected facts.
- Not a claim of AGI, consciousness, or autonomy.

## License

Apache License 2.0 — **candidate, pending owner confirmation**.
Third-party components and their licenses are listed in `NOTICE`.

## Status

Pre-release. No tagged release yet; retrieval baseline (20 brandless queries) recorded as not-found.
