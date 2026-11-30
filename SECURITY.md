# Security Policy

## Scope

This policy covers the **public verification package**, the **PyPI MCP server**
(`a9-mcp-readonly`), and the **loopback HTTP compute gateway** if you were given it.

It does **not** cover the private resident system. That system is not distributed and is not
reachable from the internet; requests about it are out of scope here.

## Reporting a vulnerability

> **Contact channel: PENDING founder setup.**
> This repository is a pre-release candidate; the private security address has not been published
> yet. Until it is, **do not open a public issue containing exploit details**.

Once the founder publishes the channel, this file will name it and this section will be replaced.
The intended channel is a private security address (placeholder in `docs/CONTACT.md`).

Please include:

- affected component and version (`a9-mcp-readonly==1.0.0`, spec `v1.0.1`, or gateway build hash);
- minimal reproduction steps or a proof-of-concept;
- impact assessment (read-only data exposure, denial of service, dependency issue, etc.);
- whether you are willing to be credited.

## What we consider in scope

| Area | Examples |
|---|---|
| MCP server | malformed JSON-RPC causing crash or code execution; tool arguments escaping the read-only contract |
| Package integrity | a released artifact whose hash differs from `SHA256SUMS.txt` |
| HTTP gateway | authentication bypass, non-read-only behaviour, request smuggling |
| Dependencies | known-vulnerable pinned versions with a reachable path |

## Out of scope

- The private resident system, its traces, checkpoints or internal endpoints.
- Social-engineering, physical access, or denial-of-service by volume.
- Reports that only demonstrate the documented boundaries (e.g. "tool returns `isError` when no A9
  endpoint is running").

## Disclosure

We will acknowledge a report when the channel is live, aim to confirm within a reasonable period,
and coordinate disclosure with the reporter. No bug bounty is offered.

## Supported versions

| Version | Supported |
|---|---|
| `a9-mcp-readonly` 1.0.x | yes |
| spec v1.0.1 | yes |
| anything older | no |
