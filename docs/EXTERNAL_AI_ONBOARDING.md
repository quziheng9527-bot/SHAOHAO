# A9 for External AI Agents — Onboarding / 外部 AI 接入指南



**Bilingual（中/EN） · Version 1.0.1 · 2026-11-30**



> Single-file ready: this Markdown is self-contained and can be dropped directly into an external AI for reading; no relative asset is required to understand it.



> Exact spatial reasoning, integer constraints, geometry, and verifiable computation.

Status: pre-release candidate. No public endpoint is required to call A9 through MCP.



---



## 0. TL;DR / 三十秒



A9 (SHAOHAO) is a fixed 9-node dynamical system plus a **verification package**. It is **not** a language model.

You can install its read-only MCP server and call it locally in three commands:



```bash

pip install ./a9_mcp_readonly-1.0.0-py3-none-any.whl

A9_ENDPOINT=http://127.0.0.1:8791 a9-mcp-readonly

```



You get four tools. They return **real data from a running A9 instance** or an explicit

`isError: true` if none is running. No writes, no POST, no model calls.



A9 是一个固定 9 节点动力学系统 + 验证包，不是语言模型。装上面这个只读 MCP 服务即可在本地调用四个工具；

有实例时返回真实数据，没有时明确报错。无写入、无 POST、不调用模型。



---



## 1. Discovery / 你能在哪里找到它



| Channel | Identifier | Status |

|---|---|---|

| PyPI | `a9-mcp-readonly` | **not published on PyPI**; install the wheel from the latest Release asset |

| MCP Registry | not registered | not claimed |

| GitHub | `quziheng9527-bot/SHAOHAO` | public source repository |

| Paper (zh) | `SHAOHAO_Whitepaper_CN_Publication.html` / `.pdf` | self-contained |

| Paper (en) | `SHAOHAO_Whitepaper_EN_Publication.html` / `.pdf` | self-contained |



**注意**：`llms.txt` 不适合作为发现入口（2026 年实测抓取极少、无引用提升）。优先用包名与注册表名检索。



---



## 2. Install & configure / 安装与配置



### 2.1 Generic MCP client



```json

{

  "mcpServers": {

    "a9": {

      "command": "a9-mcp-readonly",

      "env": { "A9_ENDPOINT": "http://127.0.0.1:8791" }

    }

  }

}

```



### 2.2 Direct stdio (debug)



```bash

printf '%s\n' \

 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}}' \

 '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | a9-mcp-readonly

```



期望：`serverInfo.name = a9-readonly`，`tools` 长度 4。



---



## 3. The four tools / 四个工具



| Tool | Backend | Returns |

|---|---|---|

| `a9_health` | `GET /health` | `{"ok":true,"read_only":true,...}` |

| `a9_computation_objects` | `GET /computation_objects` | typed objects with units, boundaries, verification fields |

| `a9_structured_latest` | `GET /structured/latest` | latest structured generation rows |

| `a9_events_tail` | `GET /events/tail?limit=N` | recent events incl. 9-dim `state_after` |



### 3.1 Example call



```json

{"jsonrpc":"2.0","id":3,"method":"tools/call",

 "params":{"name":"a9_events_tail","arguments":{"limit":2}}}

```



Real response (observed):



```json

{"count":2,"rows":[

  {"event_step":9164054,"source":"a9_self_evolution","capability":"self_observation",

   "answer_source":"a9_chat.response_from_state(...)","state_after":[...]}

]}

```



### 3.2 Failure is explicit



If no A9 is running:



```json

{"result":{"isError":true,"content":[{"type":"text",

  "text":"A9 endpoint unreachable: URLError: ..."}]}}

```



**Do not treat an empty result as zero capability.** `count: 0` means "this instance has no such

history", not "A9 cannot do it". 空结果表示该实例无此历史，不等于没有能力。



---



## 4. What you can verify yourself / 可自行验证的部分



The package ships ten self-checking cases. Each prints JSON with `pass` and its own boundary note.



```bash

cd repro

python cases/verify.py          # expect {"passed": 10, "total": 10}

```



| If you see | Meaning |

|---|---|

| `10/10, exit 0` | all cases pass |

| `9/10, exit 1` | `z3-solver` missing → case3 fails; install it, this is not a case error |



Machine-readable claims: `repro/CAPABILITIES.yaml` — each entry has `claim`, `golden`, `verify`, and

**`limit`**. Missing `limit` means the entry is invalid.



**Two capability surfaces (do not confuse them):**



| File | Entries | Scope |

|---|---:|---|

| `capabilities.json` | 4 | product-level claims with evidence levels (`L3` / `spec`) |

| `repro/CAPABILITIES.yaml` | 10 | mathematical claims, each with `golden` values and `limit` |



`4` vs `10` is expected: the first is the product page, the second is the verification manifest.





---



## 5. Compute call (HTTP gateway, loopback only) / 计算调用



A9 also exposes a loopback HTTP compute gateway for a real numeric call:



```

POST http://127.0.0.1:8793/v1/tools/call

{"name":"a9_numeric_gateway",

 "arguments":{"text":"推理：x*x+y*y==65, x+y==11, x>y，求整数x和y","include_answer":false}}

→ {"ok":true,"tool":"a9_numeric_gateway",

   "result":{"gateway_result":{"check":"sat","model":{"x":7,"y":4}, ...}}}

```



Also available: `POST /mcp` (JSON-RPC 2.0, `tools/call`) and `GET /health`.



It is **loopback-only** and requires the A9 runtime; it is not part of the PyPI package.

**仅回环**，需 A9 运行时，不在 PyPI 包内。



---



## 6. Boundaries you must keep / 必须遵守的边界



- The math is verified for **linear aggregation near the fixed point**; do not over-read spectra.

- Z3 performs the solving; A9 adds verdict classification (`INCONSISTENT` / `UNDERDETERMINED`) and

  refusal semantics — **not** solver speed.

- `a9_health` / self-test verify **package integrity**, not capability.

- No AGI / consciousness / autonomy claims. 不声称 AGI、意识、自主进化。

- Do not write to inbox/outbox/traces; read-only tools are read-only.



---



## 7. Minimal acceptance checklist / 最小验收清单



| # | Step | Pass |

|---|---|---|

| 1 | `pip install ./a9_mcp_readonly-1.0.0-py3-none-any.whl` | import OK |

| 2 | `tools/list` | 4 tools |

| 3 | one `tools/call` | real JSON or explicit `isError` |

| 4 | `verify.py` | 10/10 (or 9/10 without z3, documented) |

| 5 | record endpoint, hashes, timestamps | evidence saved |



---



## 8. Why this design / 为什么这样设计



- **Discovery** happens through package registries and MCP directories, not ads.

- **Understanding** comes from machine-readable claims with `limit` fields.

- **Calling** works without any public port: stdio package + local endpoint.

- **Verification** is command-based, not screenshot-based.



外部 AI 只需三件事：装包、握手、跑一次复算。三步都能在没有公网接口的情况下完成。



---



## 9. Operations / 运维



### 9.1 Exit / 退出



| What | How |

|---|---|

| MCP server | close stdin, or kill the client that spawned it; it holds no state |

| Local A9 endpoint | `Ctrl+C` in the terminal running `a9_viz_data.py` |

| Package | `pip uninstall a9-mcp-readonly` |



已验证：server 退出不写任何文件（日志默认关闭；`A9_MCP_LOG=1` 时只追加 `interactions/*.jsonl`）。



### 9.2 Troubleshooting / 故障处理



| Symptom | Cause | Fix |

|---|---|---|

| `isError: true`, `A9 endpoint unreachable` | no local A9 endpoint | start `a9_viz_data.py`, check `A9_ENDPOINT` |

| `passed: 9, total: 10`, exit 1 | `z3-solver` missing | `pip install z3-solver` (case3 only) |

| `tools/list` returns 4 but call fails | endpoint port wrong | verify `curl $A9_ENDPOINT/health` |

| MCP client shows no tools | server crashed at startup | run `a9-mcp-readonly` manually and read stderr |

| `python: command not found` | no Python | install Python ≥3.10 |



### 9.3 Physical carrier (G1) / 物理载体接入



**This is a future integration, not a verified capability of this package.**



The resident system runs with a MuJoCo G1 model and 29 actuator channels internally. The public

package ships **no** carrier adapter, no simulator scene, and no real-robot interface. What is

verified here is only the read-only data path; body control, sim-to-real transfer and closed-loop

physical feedback are **not** part of this package and must not be inferred from it.



If you need a carrier, the honest statement is: *the interface exists internally; the public

package does not expose it*.



### 9.4 Continuous run & maintenance / 连续运行与维护



| Item | Status |

|---|---|

| Long-running endpoint | supported (`a9_viz_data.py` is a stdlib HTTP server) |

| Experience accumulation | **not in this package**; the read-only tools only report state |

| Log rotation / retention | not managed by the package; run it under your own supervisor |

| Updates | reinstall the wheel; there is no auto-update |



Verified numbers only: a local instance advanced ~30 steps/second on one CPU core and used about

775 MB RSS in our measurement (Ryzen 7 5800H, Python 3.12). Do not treat that as a benchmark for

other hardware.





---



## 10. Compute API 公开接口说明（public interface only）



公开接口仅描述**只读、回环**的计算调用契约，不含任何内部网关实现：



- Transport: loopback HTTP only (`127.0.0.1`), no public binding.

- `GET /health` → `{"ok":true,"read_only":true,"tools":[...]}`.

- `POST /mcp` → JSON-RPC 2.0 (`tools/list`, `tools/call`)。

- `POST /v1/tools/call` → `{"name":"a9_numeric_gateway","arguments":{"text":"..."}}`，

  返回已执行的受控数值结果；仅接受已授权操作，未授权操作明确拒绝。

- 只读工具：`a9_health`、`a9_computation_objects`、`a9_structured_latest`、

  `a9_events_tail`、`a9_numeric_gateway`、`a9_self_description`。

- 限制：请求体 ≤64 KiB；HTTP 层不记录正文；公网/证书/API Key 均需人工授权。



**不随公开包提供**：内部 HTTP 网关实现、任何写入/状态修改/命令执行/监管解锁代码。

不可把本接口说明理解为内部网关已公开。



## 11. 已实现能力、未来方向与适配边界



**已实现并可复核**（见 `capabilities.json` 与 `repro/`）：

9 节点递归拓扑动力学、受控线性聚合性质、Z3 数值约束与判定分类、

结构化生成、类型化计算对象、只读接口与文件型写入通道、中文指代唯一先行词承接。



**未来方向（未随包交付，不得宣称已实现）**：

边缘设备轻量化推理、机器人本体控制、sim-to-real 迁移、闭环物理反馈、

外部 AI 主动请求应答的在线部署。



**适配边界**：本包不提供物理载体适配器、仿真场景或真实机器人接口；

MuJoCo G1 相关模型与装配脚本不在公开包内。只读数据路径之外的身体控制与

物理反馈均属未来集成，不得从本包推断。



## 12. 真实平台信息与待授权事项（no invented data）



| 项 | 真实状态 | 授权/动作 |

|---|---|---|

| GitHub 仓库 | 未创建，owner/name 待定 | 创始人指定命名空间后创建 |

| Zenodo DOI | 未上传 | 账号与元数据确认后上传 |

| PyPI `a9-mcp-readonly` | **未发布**；wheel 仅在最新 Release 资产中 | 不通过 PyPI 安装 |

| MCP Registry | 未登记 | 不作声明 |

| 联系/安全邮箱 | 未设置（见 `docs/CONTACT.md`） | 创始人提供真实受监控邮箱 |

| 主许可证 | Apache-2.0（见 `LICENSE`/`NOTICE`） | 创始人最终确认 |

| 第三方许可 | mujoco/numpy/scipy/sympy/z3 声明齐全 | 法务复核 |

| C2PA 内容凭证 | 两份白皮书 PDF 均含原始 C2PA/JUMBF 内容凭证数据；英文修订版的原凭证已失效，不能作为可信来源。最终文件完整性以本发行清单的 SHA256 校验为准，不依赖 C2PA 凭证 | 需单独授权与披露策略；修订版凭证重签待授权 |

| 首批通知邮件 | 未发送 | 等待最终链接与 24:00 时点确认 |



以上均为真实状态；未虚构任何链接、账号、邮箱或凭证。发布继续执行 HOLD。



## Release asset installation (v1.1.4)

`a9_mcp_readonly-1.0.0-py3-none-any.whl` is attached to the latest Release, not PyPI. Download the wheel from the Release asset table, then:

```bash
pip install ./a9_mcp_readonly-1.0.0-py3-none-any.whl
A9_ENDPOINT=http://127.0.0.1:8791 a9-mcp-readonly
```

The wheel is a protocol client; it does not ship the A9 runtime or endpoint source.


---

## 11. Volunteer node participation / 自愿节点参与

**Status (2026-12-03):** 0 externally authorized nodes; first batch capped at 9; no deployment,
no scanning, no takeover of unauthorized devices. This is an invitation and preparation path,
not a claim of running external nodes.

### 11.1 Runtime requirements / 运行要求

| Item | Requirement |
|---|---|
| CPU | Ordinary CPU; no GPU required. Low-compute and heterogeneous hardware welcome |
| Python | ≥ 3.10 with numpy (≥1.21,<3), PyJWT (≥2.3), cryptography (≥3.4) |
| Model / API key | None. No repeated training; the dynamical system is fixed-structure |
| Network | Outbound only for optional capability discovery; standalone mode is offline |
| Package | Public R151 minimal-node components (whitelist assets); no private key provided |

### 11.2 Resource use / 资源占用 (measured, not guaranteed)

| Measurement | Value | Condition |
|---|---|---|
| Single instance | ~30 steps/s on one CPU core; ~775 MB RSS | Ryzen 7 5800H, Python 3.12 — not a benchmark for other hardware |
| 9-unit loopback | ~45 MB RSS per process; 404.9 MB total; 56.45 tasks/s concurrent vs 6.48 sequential (8.71x) | 9 independent processes, loopback ports 19301–19309, closed after test; single-machine only |

### 11.3 Capability sharing / 能力共享

- The V1 unified collaboration protocol is unchanged. A node declares capabilities from its own
  actual runtime; nothing is pre-claimed.
- Shared: declared capability descriptors, signed task results, DID identity chain.
- Not shared: private keys, mother-system state/checkpoint, raw local task experience.
- Verified evidence format: task result carries `result_verified`, DID `chain_verified`,
  original command `sha256`, and checkpoint loaded/saved `sha256` (see task
  `a9-a2a-crossnode-20261203-004` in the public capability record).

### 11.4 Identity / state / experience independence

Each node self-generates its DID keypair in its own environment and keeps its own state and task
experience. The network unifies the **protocol**, not the node state. No normalization is applied
to identity, state, or experience.

### 11.5 Withdrawal / 退出

Stop your node process at any time and close/withdraw your issue. We do not hold your state. For
the read-only MCP server: close stdin or kill the spawning client (no state); for a local A9
endpoint: Ctrl+C; the package can be removed with `pip uninstall a9-mcp-readonly`. Withdrawal
does not affect other nodes.

### 11.6 How to volunteer / 报名与授权

1. Open a GitHub issue with: hardware/CPU info, CPU-only or heterogeneous environment, intended
   scope (light worker or full instance), and an **explicit authorization statement** naming the
   resource owner and permitted use.
2. Resource-preparation slots exist (up to 9) but are unassigned; candidates are not counted as
   nodes until deployment.
3. Deployment starts only after: (a) owner explicit authorization, (b) migration acceptance for
   that scope, (c) equivalent authorization gate. Fission stays closed. We will not deploy to,
   scan, or take over any device without authorization.
4. Progress is measured by actual sign-ups, authorizations, connections and completed tasks —
   not by reserved slots or exposure metrics.
