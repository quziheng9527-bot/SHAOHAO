# Contributing

Thanks for looking. This repository is a **verification package**, not the resident system.

## What you can contribute

- A failing case or a correction to a claim's `golden` value or `limit` (open an issue with the
  exact command and output).
- A new self-checking case that uses only the published whitelist (no internal assets, no traces).
- Documentation fixes (typos, unclear boundaries, translation).

## What is out of scope

- Changes to the mathematical core (`W`, the aggregation operator `M`, the update rule, the
  structural reference). These are frozen.
- Patches that add write endpoints, background jobs, or network calls to the read-only server.
- Any contribution containing internal paths, credentials, traces, checkpoints, or research records.

## Process

1. Open an issue first describing the change and its evidence.
2. Fork, branch, and keep the change minimal.
3. Run the verification before opening a pull request:

   ```bash
   cd repro && python cases/verify.py     # expect {"passed": 10, "total": 10}
   ```

4. In the pull request, state: what changed, why, which command reproduces it, and the exact output.

## Review

**External contributions never enter the private engineering tree directly.**
Every accepted change to the public assets is reviewed independently and, if it is ever to affect
the resident system, it must be re-implemented and re-verified on the private side first. Public
acceptance is not an endorsement for the private system.

## Licensing of contributions

By submitting a pull request you agree that your contribution is licensed under the repository's
licence (see `LICENSE`), and that you have the right to submit it.

## Conduct

Be precise and civil. Claims need evidence; disagreement is fine, unsupported assertions are not.
