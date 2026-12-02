# Linux / macOS source installation

This repository is source-first. The Windows x64 portable node is a separate Release asset.

## Requirements

- Python 3.12
- `numpy`, `PyJWT`, `cryptography`, `z3-solver` (for the ten cases), `psutil` (for node demos)

## Run the ten cases

```bash
python -m venv .venv
. .venv/bin/activate
pip install numpy pyjwt cryptography z3-solver
python repro/cases/verify.py
```

Expected: `passed == total` (10/10).

## Run the minimal node

```bash
python -m venv .venv
. .venv/bin/activate
pip install numpy pyjwt cryptography
python 03_node/minimal_node.py --port 18738 --state /tmp/a9-node
```

The node binds `127.0.0.1` only. On macOS/Linux use a temp path for `--state`; do not use a
production/private path.

## Not included

- Read-only HTTP endpoint source (`a9_viz_data.py`) is not in this repository.
- The v4 Indra bridge is not released; it awaits independent Work acceptance.
- Resident start-checkpoint/state assets are not published.

## Limits

`repro/cases/verify.py` verifies the ten mathematical cases, not the full nonlinear dynamics.
