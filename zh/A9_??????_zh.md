# 少昊（A9）递归拓扑动力学系统

**A9 — Dynamical System on Recursive Topologies**

版本 v1.0（预发布稿）｜ 2026-12-01 发布 ｜ 中文主档
事实底本：`A9_AI_SPEC.md` v1.0（SHA256 `FA42E630…`）、公式总账 F01–F21、V1 结构标尺数学附录、`A9_中文指代承接_能力说明.md`

---

## 1. 一句话

A9 是一个**结构固定、计算方法可替换**的递归拓扑动力学系统。它用 9 节点拓扑上的连续状态演化承载计算，在低算力条件下处理空间与约束问题，并以可复现的验证入口交付结果。

它不是大语言模型，不以参数规模或 GPU 算力为发展方向。

## 2. 边界声明（先划线，再介绍）

| 是 | 不是 |
|---|---|
| 一个 9 节点的递归拓扑动力学主体 | 一个参数量更大的语言模型 |
| 结构固定（V1 标尺 SHA256 冻结）、计算方法可替换 | 一个靠堆叠算力扩展的系统 |
| 可与本地语言模型配合：模型只提供输入文本 | 一个内建语言理解层的系统 |
| 外部求解器（Z3 等）作为独立通道接入 | 把外部求解器的能力算作 A9 自身的计算能力 |
| 有一个可连续恢复的运行主体与事件账本 | 一个已证明具备自主决策或通用智能的系统 |

**四条不可混淆**：外部求解器能力 ≠ A9 动力学自身计算能力；已实现的工程功能 ≠ 尚未验证的自主能力；数学推演成立 ≠ 真实应用能力成立；持续运行时间 ≠ 智能增长。

**与哲学材料的关系**：本系统的思想与实践原则另有独立文档（《少昊（A9）思想与实践指南》，凡例见 `public/philosophy/`），与技术栏目**并列呈现、不并入本文**。哲学表述不构成能力证明；本文的能力陈述一律附验证入口。关于"成长""选择""理解"的说法，在工程语境中一律还原为状态演化、引用记录与判定结果。

## 3. 数学结构（可验证）

结构与参数不以文档叙述为准，而以冻结的 V1 标尺与可复算脚本为准。

**拓扑**：9 节点。`center = 4`；外围环 `0-1-2-5-8-7-6-3-0`；对宫连接 (0,8)(1,7)(2,6)(3,5)；中心与全部 8 个外围相连。

**邻接与聚合**：`W` 为 9×9 行归一化邻接，**非对称**（max\|W−Wᵀ\| = 0.125）；聚合算符 `M = 0.7·I + 0.3·W`，`propagation_ratio = 0.3`，同样非对称。

**状态更新**：`X_{t+1} = tanh(α·X_t + β·influence + γ + P + noise)`，`influence_i = dot(W[i], X) / sum(W[i])`。一次事件＝一次更新，**没有 dt 参数**。

**可复算结论**（详见公式总账 F09/F10/F11 及 V1 数学附录）：

- 外围非零空间模式特征值 `λW(m) = [2cos(2πm/8) + (−1)^m] / 4`
- 带权不变量 `Q[j] = 2·X[4,j] + Σ_{i≠4} X[i,j]`，在纯线性聚合下守恒（实测误差 2.22e-16）
- 空间差异平方 `E` 在纯线性聚合与定义域内满足 `E(t+1) ≤ 0.600625·E(t)`
- 平稳权重：中心 0.2 / 外围 0.1

## 4. 已实现的工程能力（可复现）

以下均有发布件与自检记录支撑，不是设想：

1. **可连续恢复的运行主体**：从检查点恢复，不重置；主线链 `inbox → runner → response_from_state → express_dynamic → compose_tokens → outbox/input_events`；关键不变量 `mj_step_calls == e_step_calls`。
2. **文件型主接口（唯一写入通道）**：`a9_resident/inbox/input_<uuid>.json`，最小字段 `{"kind","text","capability"}`；输出写回 `outbox/` 与事件账本。**不开放 HTTP 写入端点。**
3. **六个只读数据端点**：`/health`、`/status`、`/computation_objects`、`/structured/latest`、`/events/tail`、`/archive/manifest`。全部 `GET`，默认绑定 `127.0.0.1`。
4. **四类类型化计算对象**：`existing_knowledge`、`physical_law`、`real_quantity`、`spatial_experience`，每类保留来源、变量与单位、适用条件、验证依据与 `fact_sha`；声明 `unit_preserving=true`、`no_reward_no_priority=true`、`selection="model_consumer_selects; no selection prescribed"`。
5. **发布自检 18 项**：干净 venv 实测 `passed=18, failed=0, ok=true`（2026-11-26 22:09:38），含保护检查点哈希 `9b41ccf0…ca065` 校验。
6. **公开资产白名单与禁发清单**：研究证据、轨迹、内部审计报告明确排除在发布件之外。

## 5. 一个可独立验证的能力样例：中文指代与省略承接

这是目前唯一按公开发布口径写成、并附零依赖复现脚本的能力说明。

**能力**：在受控中文问答中，理解"它／其"与省略主语，把当前问句与上一轮已确认的指代对象衔接。**只有在指代对象唯一时才承接**；存在多个候选或没有候选时明确拒绝，绝不猜测。

**判定规则**：

| 情形 | 处理 |
|---|---|
| 上一轮只有一个可指代对象 | 承接：代词回填为该对象及其属性 |
| 上一轮有多个候选 | 拒绝：返回"指代不明确"，不做选择 |
| 上一轮没有可指代对象 | 拒绝：返回"无先行词"，不做猜测 |

**与事实计算的边界**：上下文只用于识别"指的是哪个对象"；比较与计算所用数值**一律取自当前这一轮的观察**，不沿用历史数值。该环节不改变计算本身的数学结构，也不产生新的事实。

**输出契约字段**：`original_text`、`resolved_text`、`applied`、`reason`（`unique_antecedent` / `ambiguous_antecedent` / `no_antecedent` / `no_pronoun`）、`candidates`、`antecedent`。

设计取舍是**宁可明确拒绝，不可错误承接**——错误承接会用错对象，导致对物理事实的错误陈述。

## 6. 复现：三步验证它存在

```text
1. 只复制公开白名单资产到独立目录（禁止复制 traces / events / 内部报告）
2. 建立干净 venv 并安装 release_requirements.txt
3. 运行 a9_release_selftest.py --root <目录>   →   要求 18/18
4. 启动 a9_viz_data.py，逐一 GET 六个端点确认 200
```

无需外部模型、无需 API Key、无需 GPU。**用户已有的本地语言模型可以直接使用**：只要能按 inbox 格式产出文本，即可参与交互；系统不校验模型身份、不绑定供应商。

验收清单（干净环境）：

- [ ] 依赖安装成功
- [ ] `install_a9.ps1 -VerifyOnly` 通过且保护哈希一致
- [ ] 自检 `passed=18, failed=0`
- [ ] 六个端点全部返回 200
- [ ] 静态页面 `/` 返回 HTML 并可读取真实九宫状态
- [ ] 未产生任何对研究主线的写入

## 7. 公开边界（明确未验证）

以下**不作为**本版本的产品能力对外陈述：

- 未证明 A9 具备自主推理层。受控语言与 Z3 判定属**外部通道**；其判定可经类型化对象消费通道反馈进扰动项 `P`，但对象的选择与组合不由 A9 决定（`selection="model_consumer_selects; no selection prescribed"`），且不设奖励与优先级。`sat` 只表示受控数值关系成立，不表示结论为真。
- 未证明 A9 能自主选择方法或改变行动策略；历史推荐目前没有执行权。
- 未证明长期运行等同于能力增长。
- 27 格与 9 节点之间的完整映射、以及跨层"全链路贯通"，在不同日期的审计中结论不一致，**不作为对外事实**。
- 物理身体的稳定是在扶持与限幅条件下的稳定，不等同于自主站立。
- 空间 Fourier 相位**不是** A9 的内部 phase 变量；线性聚合下的谱与半衰期结论不外推到完整非线性动力学。
- 不以 AGI 或任何未经验证的智能标签描述本系统。

## 8. 机器可读要点

```yaml
name_zh: 少昊（A9）递归拓扑动力学系统
name_en: A9 — Dynamical System on Recursive Topologies
version: 1.0
release_date: 2026-12-01T00:00:00+08:00
kind: dynamical_system
topology: {nodes: 9, center: 4, outer_ring: [0,1,2,5,8,7,6,3,0], opposite_pairs: [[0,8],[1,7],[2,6],[3,5]]}
state: {shape: [9,9], update: "tanh(alpha*X + beta*influence + gamma + P + noise)", dt: null}
aggregation: {M: "0.7*I + 0.3*W", propagation_ratio: 0.3, symmetric: false}
compute: {gpu_required: false, external_model_required: false, api_key_required: false}
interface: {write_channel: "file-inbox", http_endpoints: 6, http_methods: [GET], bind: 127.0.0.1}
verify: {selftest_items: 18, expected: "passed=18, failed=0"}
not_a: [large_language_model, parameter_scaling_project, agi]
```

## 9. 本版本不列出的内容

本档**只写已通过验收、且批准公开的内容**。以下类别不设条目、不预留空位、不使用"即将上线""正在验证中"一类表述：

- 未经 Work 验收的能力；
- 尚无独立复现路径的性能数字；
- 尚未进入决策路径的外部通道结果；
- 路线图式的未来能力。

未列出不等于否定其存在，只是尚未达到可公开陈述的标准。

---

*本档不包含内部治理机制、研究证据、检查点、轨迹与审计报告。哲学与文化材料按 `A9_PHILOSOPHY_AND_CREATIVE_NOTES.md` 的规定单独放置，不作为能力证明。*
