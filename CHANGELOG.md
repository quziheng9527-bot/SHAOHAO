## v1.1.4 — 2026-12-02

- Fixed residual README endpoint-source claim; corrected Linux/macOS paths and Release-based node install.
- Corrected onboarding: wheel is a Release asset, not PyPI; updated GitHub/registry status.
- Repaired CAPABILITIES.yaml parsing: 10 primary + unique supplemental claims, all with verify/golden/limit.
- Added latest-Release asset guide and canonical checksums.
- v4 Indra bridge remains local pending independent Work acceptance.

# Changelog



All notable changes to this repository are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).



## [Unreleased]



- Nothing yet.



## [1.1.2] — 2026-12-01



### Added



- Final bilingual whitepaper (opening declaration: “与其预测下一个 Token，不如把答案算出来” /

  “Why predict the next token when you can compute the answer?”).

- Four-class platform status: public-runnable, partial-interface, historical-research,

  not-public/limited.



### Changed



- Replaced public CN/EN whitepaper HTML and generated PDFs from the final handoff.

  No body/diagram/declaration edits.

- README, capabilities and release links synchronized to v1.1.2.



## [1.1.1] — 2026-12-01



### Added



- `A9_PUBLIC_PLATFORM_20261201.zip`: packaged existing public subsystems (repro, minimal core,

  node source, hetero benchmark, MCP wheel, Studio source) with an explicit status matrix.

- MCP wheel `a9_mcp_readonly-1.0.0-py3-none-any.whl` as a release asset.

- Large-file resume/hash instructions and corrected spec hash.



### Fixed



- `repro/verify.py` → `repro/cases/verify.py`; stale R150/v1.0.0 links; checkpoint-size context;

  research/portal checksum manifest; platform status text.

- Missing/restricted subsystems are explicitly marked instead of being presented as runnable.





## [1.1.0] — 2026-12-01



### Added



- R151 Windows x64 portable standalone node (Release asset; core SHA256

  `d7bea02090e9c6b3f284797f618da58d40f9d83c00a16bd2032254b620a01772`).

- Public research portal and ten research assets (with Guanxiang supplement).

- Final bilingual whitepaper HTML/PDF, including the Guanxiang section.

- Public research package with corrected reproduction instructions and evidence boundaries.

- `THIRD_PARTY_LICENSES_R151.txt`: CPython PSF / NumPy / Z3 complete license texts.

- GitHub Pages deployment from the Work-reviewed `public_whitelist`.



### Changed



- `README.md`: R151 public-release status, portal/release/download/AI entry points, and the

  corrected `repro/cases/verify.py` command.

- `capabilities.json`: product version `1.1` and public links.

- Reproduction docs now distinguish executable checks (10/10 cases, R151 run/calc/save/restore)

  from evidence-only assets (G1/ARC raw data, mother state, remote Gateway runtime).



### Verification



- `python repro/cases/verify.py` → `{"passed": 10, "total": 10}` in a clean directory.

- R151 clean run: `:run 2000` 81→9 nodes, depth 3→2; `:calc` sat/x=7/y=4; save 36,392 B;

  restore step 2000 / 9 nodes / depth 2.



## [1.0.1] — 2026-11-30



### Added



- `docs/EXTERNAL_AI_ONBOARDING.md`: three-step onboarding for external AI agents (discover → install → verify).

- `CITATION.cff`, `SECURITY.md`, `CONTRIBUTING.md`, `docs/CONTACT.md`.

- `CHANGELOG.md` (this file).



### Changed



- `README.md`: canonical positioning line and an AI-agent entry point.

- `ai_spec/A9_AI_SPEC_v1.0.md` → v1.0.1: three editorial clarifications only

  (inbox interaction requires a runnable distribution; the verification package's viz page is

  static with sample data; step 8 note). No interface, whitelist, or semantic changes.

  New SHA256 `DAE9E6B3E207BBD55341EBF993ED67AEE82EEC26E8364E7DAB876CE84DBED074` (12,964 B).



## [1.0.0] — 2026-11-28



### Added



- Initial verification package: ten self-checking cases (`repro/`), machine-readable claims

  (`repro/CAPABILITIES.yaml`, 10 entries with `golden` and `limit`), expected results

  (`repro/EXPECTED.json`), operation spec, and third-party licence notices.

- Read-only MCP server published separately as PyPI package `a9-mcp-readonly` version **1.0.0**

  (four tools; stdio JSON-RPC 2.0).



### Notes



- The release self-test covers package integrity, not capability.

- Running the resident loop requires state assets that are **not** included in this repository.

