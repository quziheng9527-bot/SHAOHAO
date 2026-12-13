# A9 — Dynamical System on Recursive Topologies

**Latest public release: v1.1.4** — https://github.com/quziheng9527-bot/SHAOHAO/releases/tag/v1.1.4

**Public baseline (2026-12-13):** v1.1.4 remains the latest independently released package. No post-v1.1.4 capability is claimed here until its evidence, reproducibility, and publication scope have been reviewed. Internal runtime state, private research records, credentials, and collaborator traces are excluded from public releases.



作者：屈登飞



Exact spatial reasoning, integer constraints, geometry, and verifiable computation.



**R151 v1.1.2 — public research release.**  

Portal: https://quziheng9527-bot.github.io/SHAOHAO/  

Release: https://github.com/quziheng9527-bot/SHAOHAO/releases/tag/v1.1.2



This repository ships the verification package, the ten self-checking cases, and links to the independently runnable R151 Windows x64 node. The resident

runner still requires start-checkpoint and state assets that are deliberately not published;

see “What does not run here”.



A 9-node recursive-topology dynamical system with a fixed mathematical structure, a replaceable

computation layer. **Not a language model.** No GPU,

external model, or API key is required to verify it.



## Start here



| Need | Entry |

|---|---|

| Human overview | https://quziheng9527-bot.github.io/SHAOHAO/user-entry.html |

| Full system / three permission layers | https://quziheng9527-bot.github.io/SHAOHAO/system.html |

| Ten research assets | https://quziheng9527-bot.github.io/SHAOHAO/library.html |

| Bilingual whitepapers | https://quziheng9527-bot.github.io/SHAOHAO/whitepapers/cn.html · `/whitepapers/en.html` |

| Download + SHA256 | https://quziheng9527-bot.github.io/SHAOHAO/verify.html |

| R151 portable node | https://github.com/quziheng9527-bot/SHAOHAO/releases/download/v1.1.2/SHAOHAO-Lite-Win64-portable-R151-20261201.zip |

| AI agents | `llms.txt` → `capabilities.json` → `AGENTS.md` → `ai_spec/A9_AI_SPEC_v1.0.md` → `docs/EXTERNAL_AI_ONBOARDING.md` |



## What is verifiable right now



```bash

python repro/cases/verify.py     # expect: {"passed": 10, "total": 10}

```



Cases cover spectrum/contraction, moments, four-state verdicts, directed-spectrum boundary,

finite-time consensus, cosine rank-2, quantized phase, feedback checks, vanishing counts, and

the vanishing predicate. Every case emits JSON with a `pass` field and its own boundary note.

`repro/CAPABILITIES.yaml` carries the per-claim limit.



## R151 standalone node



Download the Release ZIP, extract to a writable directory, run `启动少昊.bat` (or

`runtime\python.exe -B -X utf8 core\a9_launch.py`). Tested commands:



- `:run 2000` — 81 nodes/depth 3 → 9 nodes/depth 2; measured 247.7 steps/s in the clean run;

- `:calc x*x+y*y==65, x+y==11, x>y` — `sat`, `x=7`, `y=4`;

- `:save` / `:restore` — checkpoint 36,392 B; restored step 2000, 9 nodes, depth 2;

- offline core: no registration, no network, no remote computation, no mother data/key.




## Measured parallel throughput (single-machine loopback, 2026-12-03)

Nine independent R151-style units (separate processes, separate state, separate DID, loopback ports 19301–19309 only) ran 9D tasks through the native `step(P)` on CPU. This is a **single-machine loopback measurement, not a multi-host or public-network result**; all ports were closed after the run.

| Mode | Tasks | Wall | Throughput | Result |
|---|---:|---:|---:|---|
| Sequential | 27 | 4.167 s | 6.48 tasks/s | 27/27 HTTP 200 |
| 9-way concurrent | 27 | 0.478 s | 56.45 tasks/s | 27/27 HTTP 200 |
| Speedup | — | — | **8.71x** | — |

- **CPU only**, no GPU and no external model/API key; ~45 MB RSS per process, 404.9 MB total for 9 processes (includes Python + NumPy).
- **Reproducible**: full evidence in the public research branch (`observation/data/observation_metrics.json` → `nine_node_concurrency_measurement`) and `research/phase2/A9_NINE_NODE_VALIDATION_20261203.md` in the observation worktree; cold restart from `node1_state` recovers the same DID at step 1051.
- **Boundaries**: one native step per task; wall time includes background loop (sps=50) and HTTP/JSON overhead, so throughput is not pure step-rate acceleration; `depth` auto-adjusts during tasks; origin is `engineering_validation`, `autonomous=false`. Z3 heterogeneous check in the same run: `x+y==10, x-y==4` → `sat x=7, y=3` in 0.279 s.


## Volunteer nodes — first batch (up to 9)

SHAOHAO accepts **volunteer** external nodes. The first batch is capped at **nine**; there is no
auto-scaling, no scanning, and no deployment to any device without its owner's explicit
authorization. As of 2026-12-03 there are **0 externally authorized nodes** — nothing is deployed
from this invitation.

- **CPU / hardware**: ordinary CPU is enough (Python ≥ 3.10, NumPy, PyJWT, cryptography). No GPU,
  no model weights, no API key. Low-compute CPU and heterogeneous hardware are welcome.
- **Resource use**: a measured local instance ran ~30 steps/s on one CPU core at ~775 MB RSS
  (Ryzen 7 5800H, Python 3.12); a 9-unit single-machine loopback test used ~45 MB RSS per process.
  These are measurements, not promises for other hardware.
- **Identity / state / experience**: each node generates its own DID keypair in its own environment;
  no private key is copied. State and task experience stay local and independent — not normalized.
- **Capability sharing**: nodes share declared capabilities and signed task results under the
  unchanged V1 protocol; raw private state is never shared.
- **Verified results**: see the cross-node task evidence (signed result, DID chain verified,
  original command SHA256 preserved) and the 9-node loopback benchmark (8.71x) in
  `capabilities.json` / the observation branch.
- **How to join / exit**: open a GitHub issue stating your hardware, CPU-only or heterogeneous
  environment, and an explicit authorization scope. Withdrawal is at any time: stop your process
  and close the issue; we do not keep your state.
- **Gate**: deployment begins only after owner authorization + migration acceptance for the scope;
  fission stays closed. Candidates are not counted as nodes until then.

Full instructions: `docs/EXTERNAL_AI_ONBOARDING.md` §11 and `capabilities.json`.

## What does not run here



The resident runner (`a9_resident_runner.py`) needs a start checkpoint and three state assets that

are deliberately not published. Running the full residential loop therefore requires the internal

engineering tree; this repository and the R151 portable node support verification, the independent

node only.



## What this repository is not



- Not a faster solver. Proof search is done by Z3; A9 adds verdict classification and refusal semantics.

- Not a general reasoning engine. The service entry refuses externally injected facts.

- Not a claim of AGI, consciousness, or autonomy.

- Not a replacement for independent replication or acceptance testing.



## Structure



```text

ai_spec/      machine-readable operation spec (with SHA256)

docs/         onboarding and platform notes

en/, zh/      unified product statements

philosophy/   background only; not proof of capability

repro/        ten self-checking cases + capability manifest

AGENTS.md     instructions for coding agents

```



## Status



- Latest release-layer version: **v1.1.4** (2026-12-02); R151 remains the v1.1.2 research-node baseline.

- R151 core SHA256: `d7bea02090e9c6b3f284797f618da58d40f9d83c00a16bd2032254b620a01772`.

- Clean-run results: 10/10 repro cases; R151 run/calc/save/restore passed.

- Known limits: ARC score 0/7; 27-cell spatial scale has no external advantage; long-run numbers

  are snapshots, not intelligence growth; G1/ARC raw data and mother state are not public.



## License



Apache License 2.0 — see `LICENSE`. Third-party components and licenses are in `NOTICE`; the

R151 portable package additionally ships `THIRD_PARTY_LICENSES_R151.txt` (CPython PSF / NumPy / Z3).



## v1.1.4 release-layer note

This release corrects the source/asset layout: the read-only HTTP endpoint source is **not** included in this tree. The latest Release attaches the public platform, research package, portal, portable node and checksums, with a single asset guide. v4 Indra bridge remains local pending independent Work acceptance.
