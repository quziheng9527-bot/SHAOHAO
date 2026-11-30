# Changelog

All notable changes to this repository are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

- Nothing yet.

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
