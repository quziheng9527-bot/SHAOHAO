# AGENTS.md

Instructions for coding agents working with this repository. Read this before running anything.

## What this repository is

A 9-node recursive-topology dynamical system with a fixed structure and read-only verification
endpoints. It is not a language model, and it does not require a GPU, an external model, or an
API key to verify.

## Ground rules

1. **Verify, don't infer.** Run the self-test before making any claim about this system.
   `python a9_release_selftest.py --root <dir>` must print `passed=18, failed=0`.
   This holds for the release pair shipped in this package. Other copies may fail 1-5 checks if
   their config or module versions differ; report which check failed instead of patching it.
   If it does not pass, stop and report the failure; do not work around it.
2. **Read-only by default.** The HTTP endpoints are `GET` only:
   `/health`, `/status`, `/computation_objects`, `/structured/latest`, `/events/tail`,
   `/archive/manifest`. Do not add write endpoints and do not POST to them.
3. **Writes go through the file inbox only.** To submit input, write
   `a9_resident/inbox/input_<uuid>.json` containing `{"kind": "...", "text": "...", "capability": "..."}`.
   Never write to `traces/`, `outbox/`, or checkpoint files directly.
4. **Copy the whitelist, not the directory.** When building a release or a clean environment,
   copy only assets allowed by `A9_AI_SPEC_v1.0.md` §1.1. Do not copy research evidence.
5. **Never publish internal material.** Audit reports, traces, full event logs, checkpoints,
   archive contents, and internal records must not be copied into a public repository or served
   by any endpoint.
6. **Do not modify the mathematical core.** `W`, the aggregation operator `M`, the update rule,
   and the structural reference are frozen. Changes there are out of scope for any task in this
   repository.
7. **Respect stated limits.** Config flags exist for a reason (for example
   `typed_consumption_enabled`). Do not leave experiment flags on in a released configuration.

## Environment

- Windows + Python 3.12.
- Dependencies: `numpy`, `mujoco`, `scipy`, `sympy`. Z3 is vendored under `_unified/vendor_py/z3`.
- Optional extras (reasoning bridge, ARC bridge) are separate virtual environments and are not
  required for the self-test or the read-only endpoints.

## Clean-room sequence

```text
1. Create a separate directory; copy whitelist assets only.
2. python -m venv <dir>\.venv ; install release_requirements.txt
3. install_a9.ps1 -Root <dir> -VerifyOnly   (checks the protected checkpoint SHA256)
4. python a9_release_selftest.py --root <dir>   → 18/18
5. python a9_viz_data.py --port 8791 --host 127.0.0.1
6. GET the six endpoints; expect 200 and read_only=true
```

## What to do when something fails

Report the exact failing check name and its `detail` field. Do not silently retry, do not relax a
check, and do not edit the self-test to make it pass.

## Claims you may repeat

- 9-node topology, fixed structure, replaceable computation methods.
- 18-item release self-test result, when you have just run it yourself.
- The listed endpoints and the file-inbox interface, as specified.

## Claims you must not make

- Any capability not listed in the product statement or AI spec.
- That the self-test result is a capability evaluation (it is package integrity).
- That external solver speed or capability is A9's own computation.
- That long runtime implies intelligence growth.
- AGI, consciousness, autonomy, or emotion, in any phrasing.
- Any performance number you have not reproduced yourself.

## Portal-specific additions (2026-12-01, non-core)

This portal is a **static research site**. The rules below concern published pages only;
they do not change the frozen mathematics, the R151 core package, or any runtime endpoint.

1. **Six user doors are an entry layer, not new capabilities.** `user-entry.html` restates existing
   verified capabilities in the language of six audiences. Do not turn any door's wording into a
   new product claim; each door links back to Workbench / Library / Verify / llms.txt.
2. **Guanxiang is research, not product.** `topics/11_guanxiang.html` and capability
   `RES-20261201-01` carry `status: research` / `evidence_level: independent-instance`.
   The mother path is located but **not executed**; only the independent instance was verified.
   Never report its counterfactual numbers as product capabilities or as AGI/consciousness evidence.
3. **Machine entry order**: `llms.txt` → `capabilities.json` → this file → `ai_spec/A9_AI_SPEC_v1.0.md`
   (appendix E) → `docs/EXTERNAL_AI_ONBOARDING.md`. Respect `status` and `boundary` on every entry;
   package self-test (18/18) and repro cases (10/10) are integrity and math checks, not ability scores.
4. **Language and device**: pages are static HTML with no framework or external scripts. Verify that
   Chinese/English labels and the responsive grid render on both desktop and mobile. Do not add
   dependencies, tracking, API keys, or public endpoints.
5. **Publishing**: final publication is handled by DeepSeek. No email is sent from this step.

## Open Platform additions (2026-12-01, non-core)

These rules concern the published documentation pages only; they do not change the
frozen mathematics, the R151 core package, or any runtime endpoint.

1. **Runnable != displayed.** `platform.html` and `docs/PLATFORM.md` list ten subsystems
   with a standalone entry, dependencies, a minimal example, real measured data, API and
   limits. Only repeat a claim if that entry carries a command and output. Never turn a
   research theme into a product capability.
2. **Three honest exceptions (do not smooth over):** MCP four tools are installable and
   declared but live calls are NOT verified (local read-only endpoint absent); the Studio
   demo passed py_compile but this session's launch was blocked; Guanxiang source is not
   distributed (internal paths / local model hashes). Say these explicitly when asked.
3. **Open boundary is absolute.** Mother system, V1 private identity, checkpoints, private
   endpoints and B9 commercial assets are NOT open. An independent node's DID is freshly
   generated, never copied from an existing key. Candidates are unauthorized and do not
   join V1 collaboration.
4. **Whole-system entry** is `system.html`; it distinguishes three permission layers
   (read-only display/call ≠ local independent node ≠ mother/V1 authorized instance).
   Do not merge or cross-reference these layers.
5. **Machine entry order:** `llms.txt` → `capabilities.json` → this file →
   `ai_spec/A9_AI_SPEC_v1.0.md` (appendices E and F) → `docs/EXTERNAL_AI_ONBOARDING.md`.
   Package self-test 18/18 = integrity; repro 10/10 = math; neither is an ability score.
6. **Publication** is handled by DeepSeek. No email is sent, no platform is uploaded, no
   GitHub release file is modified from this step.
