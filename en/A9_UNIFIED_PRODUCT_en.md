# A9 — Dynamical System on Recursive Topologies

**Shaohao (A9) — Recursive Topology Dynamical System**

Version v1.0 (pre-release draft) | 2026-12-01 release | Chinese master document
Factual basis: `A9_AI_SPEC.md` v1.0 (SHA256 `FA42E630…`), formula ledger F01–F21, V1 structural-ruler mathematics appendix, `A9_中文指代承接_能力说明.md`

---

## 1. In one sentence

A9 is a recursive-topology dynamical system with a **fixed structure and replaceable computation methods**. It carries computation through continuous state evolution on a 9-node topology, handles spatial and constraint problems under low-compute conditions, and delivers results through a reproducible verification entry point.

It is not a large language model, and it does not develop in the direction of parameter scale or GPU compute.

## 2. Boundary statement (draw the line first, then introduce)

| Is | Is not |
|---|---|
| A 9-node recursive-topology dynamical subject | A language model with a larger parameter count |
| Fixed structure (V1 ruler SHA256 frozen), replaceable computation methods | A system that expands by stacking compute |
| Can work with a local language model: the model only supplies input text | A system with a built-in language understanding layer |
| External solvers (Z3 etc.) connected as an independent channel | Counting external-solver capability as A9's own computational capability |
| Has a continuously recoverable running subject and an event ledger | A system proven to possess autonomous decision-making or general intelligence |

**Four things that must not be conflated**: external-solver capability ≠ A9's own dynamical computational capability; implemented engineering functionality ≠ as-yet-unverified autonomous capability; a mathematical derivation holding ≠ real application capability holding; continuous runtime ≠ intelligence growth.

**Relation to the philosophy material**: the system's principles of thought and practice live in a separate document (*Shaohao (A9) — A Guide to Philosophy and Practice*, see `public/philosophy/`). It is presented **side by side with, not merged into,** the technical sections of this document. Philosophical statements do not constitute proof of capability; every capability statement here carries a verification entry point. Statements about "growth", "choice", or "understanding" are rendered in engineering contexts as state evolution, reference records, and decision results.

## 3. Mathematical structure (verifiable)

Structure and parameters are not to be taken from the document narrative, but from the frozen V1 ruler and the recomputable scripts.

**Topology**: 9 nodes. `center = 4`; outer ring `0-1-2-5-8-7-6-3-0`; opposite-pair links (0,8)(1,7)(2,6)(3,5); the center is connected to all 8 outer nodes.

**Adjacency and aggregation**: `W` is a 9×9 row-normalized adjacency, **asymmetric** (max\|W−Wᵀ\| = 0.125); aggregation operator `M = 0.7·I + 0.3·W`, `propagation_ratio = 0.3`, likewise asymmetric.

**State update**: `X_{t+1} = tanh(α·X_t + β·influence + γ + P + noise)`, `influence_i = dot(W[i], X) / sum(W[i])`. One event = one update, **with no dt parameter**.

**Recomputable conclusions** (see formula ledger F09/F10/F11 and the V1 mathematics appendix):

- Outer non-zero spatial mode eigenvalue `λW(m) = [2cos(2πm/8) + (−1)^m] / 4`
- Weighted invariant `Q[j] = 2·X[4,j] + Σ_{i≠4} X[i,j]`, conserved under pure linear aggregation (measured error 2.22e-16)
- The squared spatial difference `E` satisfies `E(t+1) ≤ 0.600625·E(t)` under pure linear aggregation and within the domain
- Stationary weights: center 0.2 / outer 0.1

## 4. Implemented engineering capabilities (reproducible)

All of the following are backed by release artifacts and self-test records; they are not suppositions:

1. **Continuously recoverable running subject**: recovers from a checkpoint without resetting; main chain `inbox → runner → response_from_state → express_dynamic → compose_tokens → outbox/input_events`; key invariant `mj_step_calls == e_step_calls`.
2. **File-based primary interface (the only write channel)**: `a9_resident/inbox/input_<uuid>.json`, minimum fields `{"kind","text","capability"}`; output is written back to `outbox/` and to the event ledger. **No HTTP write endpoint is exposed.**
3. **Six read-only data endpoints**: `/health`, `/status`, `/computation_objects`, `/structured/latest`, `/events/tail`, `/archive/manifest`. All `GET`, bound to `127.0.0.1` by default.
4. **Four classes of typed computation objects**: `existing_knowledge`, `physical_law`, `real_quantity`, `spatial_experience`; each class retains source, variables and units, applicability conditions, verification basis and `fact_sha`; declares `unit_preserving=true`, `no_reward_no_priority=true`, `selection="model_consumer_selects; no selection prescribed"`.
5. **Release self-test, 18 items**: measured in a clean venv as `passed=18, failed=0, ok=true` (2026-11-26 22:09:38), including verification of the protection checkpoint hash `9b41ccf0…ca065`.
6. **Public asset whitelist and do-not-publish list**: research evidence, traces, and internal audit reports are explicitly excluded from release artifacts.

## 5. One independently verifiable capability sample: Chinese reference and ellipsis resolution

This is currently the only capability description written to public-release standards and accompanied by a zero-dependency reproduction script.

**Capability**: In controlled Chinese question answering, understand "它／其" (it / its) and elided subjects, and link the current question to the referent object confirmed in the previous turn. **It resolves only when the referent object is unique**; when multiple candidates exist or no candidate exists, it explicitly refuses and never guesses.

**Judgment rules**:

| Case | Handling |
|---|---|
| The previous turn has exactly one referable object | Resolve: the pronoun is filled back with that object and its attributes |
| The previous turn has multiple candidates | Refuse: return "ambiguous reference", make no selection |
| The previous turn has no referable object | Refuse: return "no antecedent", make no guess |

**Boundary with factual computation**: context is used only to identify "which object is being referred to"; the numerical values used for comparison and computation **are always taken from the observation of the current turn**, and historical values are not carried over. This step does not change the mathematical structure of the computation itself, nor does it produce new facts.

**Output contract fields**: `original_text`, `resolved_text`, `applied`, `reason` (`unique_antecedent` / `ambiguous_antecedent` / `no_antecedent` / `no_pronoun`), `candidates`, `antecedent`.

The design trade-off is to **prefer an explicit refusal over an incorrect resolution** — an incorrect resolution would use the wrong object and lead to an incorrect statement about physical facts.

## 6. Reproduction: three steps to verify it exists

```text
1. Copy only the public whitelist assets to an independent directory (copying traces / events / internal reports is prohibited)
2. Create a clean venv and install release_requirements.txt
3. Run a9_release_selftest.py --root <directory>   →   requires 18/18
4. Start a9_viz_data.py, GET the six endpoints one by one and confirm 200
```

No external model, no API Key, no GPU required. **A user's existing local language model can be used directly**: as long as it can produce text in the inbox format, it can take part in the interaction; the system does not verify model identity and does not bind to a vendor.

Acceptance checklist (clean environment):

- [ ] Dependencies installed successfully
- [ ] `install_a9.ps1 -VerifyOnly` passes and the protection hash matches
- [ ] Self-test `passed=18, failed=0`
- [ ] All six endpoints return 200
- [ ] The static page `/` returns HTML and can read the real nine-palace state
- [ ] No write to the research mainline was produced

## 7. Public boundary (explicitly unverified)

The following **is not stated as a product capability of this version**:

- Not proven that A9 possesses an autonomous reasoning layer. The controlled-language and Z3 verdicts are **external channels**; a verdict can be fed back into the perturbation term `P` through the typed-object consumption channel, but which objects are used and how they are combined is not decided by A9 (`selection="model_consumer_selects; no selection prescribed"`), and no reward or priority is set. `sat` only means the controlled numeric relation holds; it does not mean the conclusion is true.
- Not proven that A9 can autonomously select methods or change action strategies; historical recommendations currently have no execution authority.
- Not proven that long-term operation is equivalent to capability growth.
- The complete mapping between the 27 cells and the 9 nodes, and cross-subsystem "full-chain end-to-end connectivity", have inconsistent conclusions across audits on different dates, and are **not asserted as an external fact**.
- The stability of the physical body is stability under support and amplitude limiting, and is not equivalent to autonomous standing.
- The spatial Fourier phase is **not** A9's internal phase variable; spectral and half-life conclusions under linear aggregation are not extrapolated to the full nonlinear dynamics.
- This system is not described with AGI or any unverified intelligence label.

## 8. Machine-readable key points

```yaml
name_zh: 少昊（A9）递归拓扑动力学系统
name_en: A9 — Dynamical System on Recursive Topologies
version: 1.0
release_date: 2026-12-01T00:00:00+08:00
kind: dynamical_system
topology: {nodes: 9, center: 4, outer_ring: [0,1,2,5,8,7,6,3,0], opposite_pairs: [[0,8],[1,7],[2,6],[3,5]]}
state: {shape: [9,9], update: "tanh(alpha*X + beta*influence + gamma + P + noise)", dt: null}
aggregation: {M: "0.7*I + 0.3*W", propagation_ratio: 0.3, symmetric: false}
compute: {gpu_required: false, external_model_required: false, api_key_required: false}
interface: {write_channel: "file-inbox", http_endpoints: 6, http_methods: [GET], bind: 127.0.0.1}
verify: {selftest_items: 18, expected: "passed=18, failed=0"}
not_a: [large_language_model, parameter_scaling_project, agi]
```

## 9. What this version does not list

This document records **only content that has passed acceptance and been approved for publication**. The following categories are given no entry, no reserved blank space, and no "coming soon" or "under validation" phrasing:

- capabilities not yet accepted by Work;
- performance figures with no independent reproduction path;
- results from external channels that do not yet enter the decision path;
- roadmap-style future capabilities.

What is absent is not thereby denied; it has simply not yet reached the standard for a public statement.

---

*This document does not contain internal governance mechanisms, research evidence, checkpoints, traces, or audit reports. Philosophical and cultural material is placed separately under the provisions of `A9_PHILOSOPHY_AND_CREATIVE_NOTES.md` and does not serve as proof of capability.*
