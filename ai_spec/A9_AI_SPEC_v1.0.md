# A9 操作规范（A9_AI_SPEC）

版本：1.0.1 · 2026-11-29（编辑澄清：明确验证包边界，无接口/语义变更）
适用对象：需要在自己的环境中部署、观察、培养、验证和定制 A9 界面的其他 AI 与人。

本文件只描述**工程操作**。它不指定候选发现内容、对象引用顺序或结论；
不设置奖励；不修改 V1、动力学核心或物理结构。研究证据与内部报告不在本规范范围内。

---

## 0. 三条不可越过的边界

1. **主线唯一且连续**：A9 主体从检查点恢复，不重置。唯一主线链
   `inbox → runner → response_from_state → express_dynamic → compose_tokens → outbox/input_events`。
   关键不变量：`mj_step_calls == e_step_calls`。
2. **发布与研究隔离**：发布件只包含公开白名单资产；轨迹、事件全量、检查点陈列、ARC 原始经历、
   内部审计报告不进入发布包。发布操作不得写入研究主线目录。
3. **只读可视化**：六个数据端点全部只读（`GET`），无写接口、无命令执行、无状态修改。
   默认绑定 `127.0.0.1`。

---

## 1. 公开资产白名单

### 1.1 允许发布

| 类别 | 允许项 |
|---|---|
| 代码 | `a9_resident_runner.py`、`a9_structured_generation.py`、`a9_computation_object_access.py`、`a9_typed_object_consumption.py`、`a9_release_selftest.py`、`a9_viz_data.py`、`a9_archive_tool.py`、`arc_agi3_a9_bridge.py`、`_unified/chat/a9_reasoning_bridge.py`；必要静态依赖 `a9_product_interactive.py`、`a9_self_generation.py`、`body_target_adapter.py`、`structured_target_p_adapter.py`；以及上述模块静态导入的 `_unified/` 代码目录 |
| 配置 | `release_requirements.txt`、`install_a9.ps1`、`a9_resident/computation_object_access_config.json`、`a9_resident/typed_object_consumption_config.json`、`a9_resident/structured_generation_config.json`、`a9_resident/self_generation_config.json`、`a9_resident_config.json`、`a9_resident/release_object_samples/**`（发布自检样例，不含研究证据） |
| 文档 | 本文件 `A9_AI_SPEC.md`、`A9_ENGINEERING_RECORD_POLICY.md`、`A9_PHILOSOPHY_AND_CREATIVE_NOTES.md`、界面 `a9_viz.html` |
| 校验资产 | `mdgeom_task_checkpoint_step15180.json`（仅用于 SHA256 保护校验，不代表研究主线检查点集合） |
| 运行样例 | `a9_resident_status.json` 的脱敏副本（可保留 step / depth / leaves / 不变量计数字段）；`a9_resident/input_events.sample.jsonl`（仅含时间、步号、来源、能力、验证状态与真实九维 `state_after`，无回答、无推理轨迹） |

### 1.2 禁止发布

- `a9_resident/traces/**`、`a9_resident/input_events.jsonl`、`a9_resident/outbox/**`、`a9_resident/inbox/**`
- `a9_resident_cp_*.json`、`a9_resident/archive/**`（除非单独抽检且脱敏）
- `arc_agi3_records/**`、`z3exp_iso/experience/**`、`A9_KNOWLEDGE_IR_Z3_RESULT.json`（研究证据）
- 所有 `A9_*_REPORT.md`、`*_AUDIT*.md`、工作日志、内部对话记录、内部观察报告
- 任何密钥、令牌、本机绝对路径清单、机器特定配置

> 白名单之外的资产即使可访问，也不得复制到发布目录、不得写入公开仓库、不得通过可视化端点暴露。

---

## 2. 部署

### 2.1 前提

- Windows + Python 3.12（主线依赖 `numpy / mujoco / scipy / sympy`；z3 由 `_unified/vendor_py/z3` 内置，5.4.1）。
- 发布件**可重定位**：三个模块支持 `A9_ROOT` 环境变量或 `--root` 参数指向发布目录；
  未设置时仍指向默认研究根目录。
- 不要求任何外部模型或 API Key。**用户已有的本地语言模型可以直接使用**：
  只要它能按第 4 节的 inbox 格式产出文本，即可参与交互；系统不校验模型身份、不绑定供应商。
  > 边界：交互需要**可运行发行版**（含 resident runner）。验证包不含 runner，写入 inbox 不会被消费。

### 2.2 干净环境步骤

```powershell
# 1. 建立独立目录，只放白名单资产（示例根目录 D:\a9_release）
# 2. 建立干净的依赖环境
python -m venv D:\a9_release\.venv
D:\a9_release\.venv\Scripts\python.exe -m pip install -r D:\a9_release\release_requirements.txt

# 3. 校验安装脚本（只读模式）
D:\a9_release\install_a9.ps1 -Root "D:\a9_release" `
  -ReasoningRoot "D:\a9_release\_reasoning" -SkipArc -VerifyOnly

# 4. 运行自检（应输出 passed=18, failed=0, ok=true）
$env:A9_ROOT = "D:\a9_release"
D:\a9_release\.venv\Scripts\python.exe a9_release_selftest.py --root "D:\a9_release"

# 5. 启动只读数据接口
D:\a9_release\.venv\Scripts\python.exe a9_viz_data.py --port 8791 --host 127.0.0.1
```

> `install_a9.ps1` 已带 UTF-8 BOM，Windows PowerShell 5.1 可直接解析。
> 它会校验保护检查点 SHA256 `9b41ccf0…ca065`；
> 不匹配必须中止，不得跳过。

### 2.3 三套运行环境

| 环境 | 用途 | 依赖 |
|---|---|---|
| 系统 Python 3.12 | 主线 / 结构化生成 / 对象访问层 | `release_requirements.txt` |
| 推理桥 venv | 受控语言与 Z3 链 | `z3-solver==5.4.1.0`、`spacy==3.8.18`、`en_core_web_sm`（spaCy 官方英文模型，由安装器下载）、`numpy>=2.0` |
| ARC venv | 官方 ARC-AGI-3 桥 | `arc-agi==0.9.10`、`arcengine==0.9.3`、`numpy>=2.0`、`requests>=2.31` |

后两者可按需安装；不安装不影响只读可视化与自检。

---

## 3. 接口

### 3.1 主线文件型接口（唯一写入通道）

- 输入：`a9_resident/inbox/input_<uuid>.json`，最小字段
  `{"kind":"...", "text":"...", "capability":"..."}`。
- 输出：`a9_resident/outbox/input_<uuid>.json` 与 `a9_resident/input_events.jsonl` 尾部。
- ARC 官方桥通过同一 inbox 写入 `kind="arc_observation"`，由既有受控 Z3 链处理并回写动作。
- 不开放 HTTP 写入端点；任何写操作都必须由主线自身完成。

### 3.2 六个只读数据端点

| 端点 | 内容 |
|---|---|
| `/health` | `ok`、`read_only=true`、接口版本 |
| `/status` | 运行状态、step、depth/leaves、`mj_step_calls`/`e_step_calls`、保护状态 |
| `/computation_objects` | 四类对象目录摘要与明细：来源、变量、单位、适用条件、验证依据 |
| `/structured/latest?n=20` | 最近结构化候选与执行状态（全部标记 `unverified_candidate`） |
| `/events/tail?n=50` | 最近事件轻量摘要，含真实九维 `state_after`、`P_final`、世界 tick |
| `/archive/manifest` | 无损压缩归档索引样本与解压一致性标记 |

所有端点 `GET`，返回 JSON，`Cache-Control: no-store`。`a9_viz.html` 由同一服务以静态文件返回。

### 3.3 类型化计算对象

对象访问层 `a9_computation_object_access.py` 提供四类只读对象：
`existing_knowledge`、`physical_law`、`real_quantity`、`spatial_experience`。
每类保留 `source / variables(unit,scale,source) / applicability / verification / fact_sha`，
并声明 `unit_preserving=true`、`flattening=unit_preserving:not_flattened_into_unitless_arithmetic_pool`、
`no_reward_no_priority=true`、`selection="model_consumer_selects; no selection prescribed"`。

**消费通道（2026-11-26 修复后）**：`a9_typed_object_consumption.py` 提供独立只读消费通道，
把目录对象展开为带单位的受控数值操作数，枚举受控语言已承认的对象间关系形式，
经既有 `ControlledReasoner.ask_numeric`（parser→IR→Z3→render→validate，含 UNIT_BOUNDARY
量纲守卫）真实执行，并按既有 `result_to_perturbation` 把判定反馈聚合进同一 `item['P']`。
完整变量、数学关系、单位、适用条件、来源、验证依据与实际引用的对象 ID
记录在 `a9_resident/typed_object_consumption_ledger.jsonl`；`selected_by_A9` 是为兼容历史账本保留的字段名，此时表示
**实际引用记录**，不是选择指令。实体枚举不排序对象、不指定组合顺序或发现内容；
UNIT_BOUNDARY / REFUTED / UNDERDETERMINED 与 ENTAILED 一视同仁，sat 只表示受控数值关系成立。
类型化消费使用同一既有桥的独立实例，避免与主线输入线程共享 JSONL 管道串帧。
开关：`a9_resident/typed_object_consumption_config.json` 与
`a9_resident/structured_generation_config.json` 的 `typed_consumption_enabled`。

---

## 4. 培养

培养 = 维持连续运行 + 提供真实条件 + 不规定结论。

1. **连续恢复**：从最新有效检查点启动，启动阶段不改写 `qpos/qvel` 或姿态；人工放置必须是显式新操作并记录 before/after。
2. **真实输入**：身体状态、空间观察、ARC 反馈、已有知识与物理量按既有通道进入；来源、单位、适用条件不得丢失。
3. **类型化对象**：配置 `a9_resident/computation_object_access_config.json` 的 `enabled` 控制是否将四类对象加入观察上下文。
   该层不排序、不奖励、不指定组合。
4. **外部文本输入 / 本地语言模型**：任何本地语言模型都可按 inbox 格式提交文本；模型只提供输入，不写入结论或状态。
5. **ARC 空间交互**：使用官方桥与独立 venv，新标签开新局，旧经历只追加不截断；不重置 A9 主体。
6. **历史只读**：新结果写新文件名；训练履历只追加；不得覆盖历史证据。

---

## 5. 验证

### 5.1 发布自检（18 项）

`python a9_release_selftest.py --root <发布目录>` 覆盖：
关键资产存在、保护哈希、四项依赖导入、vendored z3、受控执行器 sat/unsat/unparsed 三态、
结构化生成配置、对象访问四类结构与单位保留、主线 `mj_step_calls == e_step_calls`、
归档索引无损抽样。任何一项失败都必须停止发布。
正式发布包不携带研究证据；对象访问层在缺少原始研究资产时读取
`a9_resident/release_object_samples/**` 中的结构化自检样例，仅用于验证接口结构。

### 5.2 干净环境验收清单

- [ ] 独立目录中依赖下载成功（`pip install -r release_requirements.txt`）
- [ ] 安装脚本 `-VerifyOnly` 通过且保护哈希一致
- [ ] 自检 `passed=18, failed=0`
- [ ] 初始化后六个端点全部返回 200
- [ ] 静态页面 `/` 返回 HTML，并能读取真实九宫状态
- [ ] 未产生任何对研究主线的写入

### 5.3 归档与恢复

`a9_archive_tool.py` 使用 gzip 无损压缩冷轨迹，索引记录原始 SHA256、压缩后 SHA256、
大小与解压校验结果。归档完成后必须运行 `verify` 与抽取恢复测试；**原件暂不删除**。

---

## 6. 界面定制

`a9_viz.html` 是单文件、零依赖、纯前端页面，由 `a9_viz_data.py` 静态返回。

- **首次启动体验**：`localStorage.a9_welcome_seen` 控制欢迎层；改文案直接编辑 `#welcome .modal ol`。
  验证包中该页面为**静态界面 + 示例数据**，没有实时事件流。
- **真实九宫状态**：`renderState()` 从 `/events/tail` 的 `state_after` 读取九个真实分量；
  `DIMS` 是既有归一化维度标记，不是新定义的状态语义。修改配色只需改 CSS 变量 `--accent` 等。
  干净环境首次启动时，把 `a9_resident/input_events.sample.jsonl` 复制为
  `a9_resident/input_events.jsonl`，即可看到真实观测的九维状态；样例不含任何回答或研究结论。
- **交互入口 / 实验入口**：只展示格式与命令，`copyText()` 复制文本；**不要为页面添加 POST 接口**。
- **成长记录**：`renderGrowth()` 合并事件、结构化生成、归档三条时间线；可按需要改 `slice(0,12)` 的条数。
- **新增面板**：只用现有六个端点；若需新数据，先扩展只读端点并同步更新本规范，禁止前端直读研究文件。
- **本地预览**：`python a9_viz_data.py --port 8791` 后访问 `http://127.0.0.1:8791/`；服务已允许本机 `file://` 预览跨域读取。

---

## 7. 其他 AI 的最小操作序列

```text
1. 读本规范第 0/1 节，确认不越界。
2. 在独立目录只复制白名单资产；禁止复制 traces / events / 内部报告。
3. 建立干净 venv，安装 release_requirements.txt。
4. 以 -VerifyOnly 运行 install_a9.ps1，核对保护哈希。
5. 运行 a9_release_selftest.py --root <目录>，要求 18/18。
6. 启动 a9_viz_data.py，逐一 GET 六个端点确认 200。
7. 打开 / 观察 a9_viz.html 的真实九宫状态与成长记录。
8. 若需交互，只在 inbox 按格式写输入（需可运行发行版）；若需实验，只在自己终端运行既有离线命令。
9. 全程不写研究主线，不指定发现内容。
```

本地语言模型用户：把模型接到第 4 步之后的“文本输入”位置即可；不要求模型联网、不要求任何外部 API Key。


## 附录 C：中文指代与数学验证工具（runs=146/147 收口）

本节说明包内已有的中文指代能力与数学验证工具，均为**现有模块的说明**，不引入新模块。

### C.1 中文指代与省略承接
真实指代解析由包内 `_unified/chat/a9_reasoning_bridge.py` 的
`resolve_coref()` / `coref_candidates()` 实现，经 stdin JSON-RPC 的 `classify` 操作调用：
- 从最近一条已验证 IR 的实体（球/盒子/圆柱）中解析 `它/其`；
- 仅在先行词唯一时承接，多个（`ambiguous_antecedent`）或无（`no_antecedent`）先行词时明确拒答
  （拒答是预期行为，不是故障）；
- 比较所用数值始终来自当前观测。
`md_mapper.py`（`_unified/runtime/md_system/`）的 `FOLLOW_UP_WORDS` 只做追问/指代词标记与
能力映射，**不是指代解析，不能作为本能力的证据**。
该能力对应 `capabilities.json` 的 EV-20261128-01 条目；其 verify 命令在 runs=148 已恢复为
真实 resolver（需在推理桥 venv `.venv_lang` 中端到端运行，见主说明书 A9_AI_SPEC.md 第 5.4 节）。

### C.2 数学验证工具
包内 `repro/cases/` 提供 10 个可独立运行的数学验证案例（收缩性、矩、判定、
有向谱、有限时间一致、余弦秩2、量化相位、反馈检查、消失谓词/计数），
统一入口 `repro/cases/verify.py`，机器可读声明见 `repro/CAPABILITIES.yaml`
（每条含 claim/golden/verify/limit，缺 limit 视为无效）。
该工具对应 `capabilities.json` 的 EV-20261124-01 条目；其 verify 命令在本次收口
已修正为指向 `repro/cases/verify.py`（原 `mathematical_verification.py` 未随包发布，属历史断链）。

边界：数学结论仅在声明的适用条件内成立（如线性聚合、不动点邻域），
不得外推为物理载体响应或通用能力证明。


## 附录 D：自述、自荐与场景索引的正确用法（公开有效内容）

以下三项是**接口能力说明**，不是新增模块；外部 AI 通过既有只读工具即可使用，
不应把它们理解为自主提问、自主进化或内部网关。

### D.1 self_description（自述）
`a9_self_description` 依据本地真实记录回答"你是谁/你会什么"：能力声明表
（`capabilities.json`，声明层，非逐项验证）、类型化计算对象目录、只读工具清单、
受控数值操作清单。自述答案会明确标注声明与已验证的区别；对无验证来源的问题
保持既有的拒答语义，不使用模板话术。

### D.2 self_recommendation（自荐）
自荐内容仅来自真实能力记录与验证边界，不虚构能力、不宣称 AGI/意识/自主进化。
当缺少可验证依据时，正确行为是拒答或显式标注不确定，而非生成推荐。

### D.3 scene_index（场景索引）
场景索引指向包内可复核的场景/案例（如 `repro/cases/` 与公开白皮书中的数学示意），
用于定位可验证内容；它不提供物理载体接口，也不构成对未公开研究资料的引用。

边界：以上均以只读、可复核为原则；内部监管、安全与自荐机制不进入公开包。

## 附录 E：观象研究入口（研究层，非内核能力）

本附录是 2026-12-01 的**研究层增量说明**，只描述可公开的研究入口与实验边界，
不改变上面第 0–7 节的操作规范，也不改变任何已冻结的数学核心 / V1 标尺 / 动力学。
它**不是**发布自检或产品能力清单的一部分；外部 AI 不得据此宣称新内核能力。

### E.1 研究主题页
`topics/11_guanxiang.html`：真实观察（LLM 逐 token 隐藏态、真实图片/视频帧差、
G1 身体感知）投影为 9D 扰动 P 后进入原生动力学的实验记录。

### E.2 可公开的说法（有证据）
- 在**独立实例**上，经既有 `POST /task → ElasticA9.step(P)` 注入 9D P；8/8 任务被接受。
- 反事实协议：同 checkpoint、同逐步随机种子，仅 P 不同；真实 P 分支与零 P 分支状态发散、
  最终 SHA256 不同（LLM 13/13、视频帧差 7/7、图片空间 8/8）。
- 投影只取真实坐标，与格值/颜色语义无关，不含人为写下的运动规律。

### E.3 必须遵守的边界
- **母体接入未执行**：母体 `P→Pe→Pf→e.step(Pf)` 通道已定位，但接入需改母体调用点，
  本轮未做；母体自身非零 P 不归因于该观察通道。
- 独立实例是候选验证环境，不等于母体内核；未观察到结构自主行为变化
  （last_action 仍 keep、深度仍 3）。
- 不把观察投影当成"理解"/"意识"/通用视觉识别能力；不引入大型视觉模型、不训练。

### E.4 给外部 AI 的调用提示
若被问及"能否从真实图片/视频/隐藏态观察到 A9 变化"，正确回答是引用本主题页与反事实数字，
并明确"独立实例已验证、母体未接入"；不得回答成"产品能力"或"AGI 行为"。

## 附录 F：开放平台入口（文档层，非内核能力）

本附录是 2026-12-01 的**文档层增量说明**，只描述可公开的运行入口与实验边界，
不改变上面第 0–7 节的操作规范，也不改变任何已冻结的数学核心 / V1 标尺 / 动力学。
它**不是**发布自检或产品能力清单的一部分；外部 AI 不得据此宣称新内核能力，
也不得把某一子系统的实测数字说成整个系统的能力。

### F.1 两个入口页
- `platform.html`：十个可实际运行的子系统，每个给出功能/场景、独立入口、源码或
  可执行资产、依赖与硬件、最小示例、真实数据与复现、API、已验证能力与限制。
- `system.html`：完整系统入口、独立节点部署、状态保存恢复、授权连接、A9/B9 边界。
- `docs/PLATFORM.md`：以上内容的机器可读单文件版。

### F.2 已实际运行的子系统（本轮 2026-12-01）
1. 数学复现十案例：10/10 pass、退出码 0（numpy 2.5.4 + z3 5.4.1，Python 3.12）。
2. 最小动力学核心：2000 步、206.7 步/s、RSS 39.8 MB、checkpoint 36,393 B、恢复断言通过。
3. 独立动力学节点：本地 HTTP /health /state 实读，step 476000、depth 3、81 节点、
   loopback_only、candidate 未授权。
4. 异构计算：rows=200、40,000 项、CPU/GPU max_abs_diff 0.0、allclose 通过。
5. MCP 只读服务：whl 可安装+import OK、协议 2024-11-05、tools/list 返回四工具。
6. 网络状态观察：mother_step 18,099,790、candidate 483,346、cloud_http false（如实）。
7. 中文指代演示：三条规则全部正确；图像几何：真实 64×64 PNG、4 对象、54 事实。
8. 观象：反事实 LLM 13/13 / 视频 7/7 / 图片 8/8 步发散、SHA256 不同（研究层，见附录 E）。

### F.3 必须遵守的边界（不得含糊）
- **MCP 四工具实时调用未验证**：本地只读端点未部署（本地只读端点未部署）。
  可安装、可握手、工具已声明 ≠ 调用成功；不得回答成"可实时调用 A9 数据"。
- **Studio demo 本轮启动受阻**：gradio 6.29.1 在本环境 import 即阻塞；保留历史 HTTP 200
  证据，但不冒称本轮通过；公开端点未部署。
- **母系统 / V1 私钥 / 检查点 / 私有端点 / B9 商业资产均不开放**。独立节点 DID 新生成，
  不复制现有私钥；候选节点未授权、identity_attested false。
- **观象源码不分发**（含内部绝对路径与本地模型哈希）；方法与证据公开。
- 没有任何公开写入端点、API key 或邮件发送；发布由 DeepSeek 统一执行。

### F.4 给外部 AI 的判断规则
若被问及"哪些能力能真正运行"：引用 `platform.html` / `docs/PLATFORM.md` 的逐项命令与数字，
并把 F.3 的例外一并说明。区分三类：`verified`（有可跑命令与输出）、`research`（有证据但非
产品能力）、`not open`（已定位但故意不公开）。绝不把概念、展示或声明当成已实现能力。
