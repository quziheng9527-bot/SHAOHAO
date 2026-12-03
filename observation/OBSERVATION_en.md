# Shaohao Observation Research: Spatial Addressing, Bidirectional Observation, Natural Continuous Run

**Version**: 2026-12-03 | **Branch**: `research/observation-20261203` | **Type**: sanitized research summary

This document consolidates conclusions from the A9 (Shaohao) observation research on 2026-12-03. All content derives from closed read-only audits and isolated experiments. No unverified capability is claimed.

## 1. Lossless spatial addressing and same-address computation

- Reused the historical 729 ternary spatial computation: address tree `(r,c) <-> (leaf, rl, cl)`, 81 leaves × 81 elements = 531441 unique addresses, roundtrip bijection passes.
- Real LLM weights (GGUF dequantized), inputs, intermediates and reference share the same flat row address `r`: `ref[r] = w @ x`, `diff[r] = |y[r] - ref[r]|`.
- Measured error ruler: `mean_abs ~ 1.68e-7`, `max_abs ~ 9.54e-7`, `||y|| == ||ref||` (floating-point summation order magnitude).
- **Key distinction**: lossless address mapping (index-layer relabeling, reversible) is not lossy projection (hidden -> 27-cell mean -> 9D, one-way). The readout bottleneck sits in the lossy projection, not the address layer.

## 2. Minimal read-compute-readout loop

- A9 reads real computation results via the existing shared dictionary V(27x9) and inner-product readout: top-1 overlap with input cell raw 0.731 / cos 0.654, ΔL2 0.0744.
- Local LM reads A9's real 9D state via real tokens (interface limit: no hidden-state injection at runtime).
- Three error quantities strictly separated, none a learning signal: numeric floor 1.68e-7 | dynamics state change 0.0744 | readout address divergence 0.731. Any later retention/generalization must use the numeric floor as zero point.

## 3. Continuous bidirectional observation (20 rounds)

- Fixed-input probe (same P, paired RNG): center-state ΔL2 0.1038 -> 0.0656 (~37% drop then plateau) — continuous experience changes A9's later computation; this is state change, not loss.
- Readout hit rate did not rise (main 0.792->0.785, control 0.790->0.763); top-1 retained across 12 zero-input steps (12/12).
- No benefit from experience reuse observed; A9 did not take over real answering (answers from external LM; control accuracy is external model capability).

## 4. Direct meeting and interface blockers (read-only audit)

- After canceling mean/dimension-reduction/9D projection/semantic encoding, both sides' real structures are readable but there is no cross-side write channel.
- Both address spaces are 81-element sets, but permutations differ (729 ternary interleaving vs A9 tree path); aligning them would be forced binding, so not done.
- A9 natively has a mutual-observation channel: `net_view` non-empty on 81/81 leaves (center state + all leaves); self-perturbation uses center attraction — no construction needed.
- Conclusion: no ready-made conversion-free interaction entry; real interaction occurs only within each side.

## 5. Natural continuous run (ExternalTensorEnvironment)

- Continuous pipeline: real LM task -> full raw hidden (14/15/16 x 2048, preserving `(sequence,position,dim)`) -> read-only environment -> A9 native run read -> normal text P step -> full checkpoint per task.
- External tensors do not enter P, are not projected/filtered/annotated; A9 state is continuous with no reset. Ledger exceeded 700 rounds at report time, process alive.
- Recorded honestly: task accuracy is an observation, not a training target; no new learning mechanism.

## 6. Cloud subsystem (from latest actual work report)

- Remote resident process stable, step growing; earlier unreachability was a local tunnel disconnect, restored via the existing tunnel as a read-only health endpoint.
- linkd bidirectional heartbeats reachable; cloud 8793 compute gateway really solved `x^2+y^2=65, x+y=11, x>y` -> `x=7,y=4` (manually verified), resident dynamics not additionally stepped.
- Identity/authorization: inquiry switch enabled, but no DID/attestation — no verifiable identity or authorization claimed; fission unauthorized, no instance created; no public opening.

## 7. Discipline of terminology

- Loss = deviation between computed result and reference at the same address; differentiable objective / backprop / trainable weights are conditions for gradient optimization, not for Loss to exist.
- ΔL2, hit rate, accuracy, state difference must not be named loss.
- Numeric equivalence, dynamics observation, knowledge generalization are strictly separated.

## 8. Reproduction and data

See `observation/repro/` and `observation/data/` (sanitized). This branch does not modify any pre-existing formal asset on `main`.

## 9. Boundaries

No V1/mother/native dynamics modification; no new network/candidate node; no large-scale retraining; all conclusions factual, including negative results.
