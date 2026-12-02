# Linux / macOS source installation and Release assets

## 1. Download source

```bash
git clone https://github.com/quziheng9527-bot/SHAOHAO.git
cd SHAOHAO
```

Or download the auto-generated source archive from the latest Release:
`https://github.com/quziheng9527-bot/SHAOHAO/archive/refs/tags/v1.1.4.tar.gz`

## 2. Run the ten cases (source repo)

```bash
python -m venv .venv
. .venv/bin/activate
pip install numpy pyjwt cryptography z3-solver
python repro/cases/verify.py
```

Expected: `passed == total` (10/10). The source repo does **not** include the read-only HTTP endpoint source.

## 3. Run the minimal node (Release asset)

The node is distributed in `A9_PUBLIC_PLATFORM_20261201.zip`, not in the source repo.

```bash
# download A9_PUBLIC_PLATFORM_20261201.zip from the latest Release
unzip A9_PUBLIC_PLATFORM_20261201.zip -d a9-platform
cd a9-platform/A9_PUBLIC_PLATFORM
# actual path layout may be 03_node/; use:
ls
cd 03_node
python -m venv .venv
. .venv/bin/activate
pip install numpy pyjwt cryptography
python minimal_node.py --port 18738 --state /tmp/a9-node
```

The node binds `127.0.0.1` only. On macOS/Linux use a temp path for `--state`.

## 4. Run the MCP client

Download `a9_mcp_readonly-1.0.0-py3-none-any.whl` from the latest Release:

```bash
pip install ./a9_mcp_readonly-1.0.0-py3-none-any.whl
A9_ENDPOINT=http://127.0.0.1:8791 a9-mcp-readonly
```

The wheel does not include the A9 runtime or endpoint source.

## 5. Not included

- `a9_viz_data.py` / read-only HTTP endpoint source
- v4 Indra bridge (local candidate; pending independent Work acceptance)
- resident start-checkpoint/state assets, credentials, private data

## 6. Limits

`repro/cases/verify.py` verifies the ten mathematical cases, not the full nonlinear dynamics.
