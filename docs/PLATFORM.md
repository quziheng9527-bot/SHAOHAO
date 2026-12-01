# SHAOHAO 开放平台 — 可实际运行的子系统与完整系统入口

> 版本：2026-12-01 ｜ 状态：交付 DeepSeek 统一发布候选 ｜ 本文件数据来自 2026-12-01 真实运行，非概念描述。
> 边界：不含母系统、V1 私钥、检查点、私有端点、B9 商业资产；不发送邮件、不上传平台。

## 0. 阅读原则

- **verified** = 本轮实际执行，有命令与输出；**research** = 真实实验、有范围与证据，非产品能力；**not open** = 已定位但故意不公开。
- 所有公开能力本轮逐一实跑；未接通/未开放/未验证的能力明确标注，不以概念替代实现。
- 子系统可单独使用；完整系统入口见第 12 节。无强制安装无关依赖。

---

## 1. 数学复现十案例

| 项 | 内容 |
|---|---|
| 功能/场景 | 收缩、矩、四态判定、有向谱、有限时间共识、秩、量化相位、反馈、消失计数/谓词；独立复核论文数字、最小可复现对照 |
| 独立入口 | 公开包 `repro/cases/verify.py`（十案例在 `cases/`，辅助在 `lib/`）。入口在 `cases/` 下，不是 `repro/cases/verify.py` |
| 源码/资产 | 随 R151 ZIP 分发（`downloads/`）；Python 源码 |
| 依赖/硬件 | Python 3.12、numpy 2.5.4、z3 5.4.1（仅 case3）；CPU 即可，无 GPU/网络 |
| 最小示例 | `cd repro/cases && python verify.py`；单条 `python case1_contraction.py` |
| 真实数据 | 本轮 **10/10 pass、退出码 0**。收缩平稳误差 2.22e-16、细致平衡 0、非单位特征值 0.775、收缩界 0.600625；矩 200 组/3170 点、不一致 0。黄金值 `EXPECTED.json` |
| 复现 | 装 numpy+z3 后跑 `verify.py`，比对 `passed/total` 与退出码 |
| API | CLI，stdout JSON：`cases[].case`/`cases[].pass`、顶层 `passed/total`；退出码为最终判据 |
| 已验证 | 十条全过、断言固定、失败非零退出 |
| 限制 | 不是新数学算法；外部独立采用与更大规模数值稳定性未验证 |

## 2. 最小动力学核心

| 项 | 内容 |
|---|---|
| 功能/场景 | 纯 numpy 动力学内核（9 模块约 73 KB），9 节点稳态与 81 节点弹性伸缩；资源受限环境、嵌入式对照、教学 |
| 独立入口 | `min_run.py` + `a9_runtime/dynamics/` |
| 源码/资产 | 研究 staging；公开交付需 DeepSeek 统一整理后随研究资产发布（不虚构公开链接） |
| 依赖/硬件 | 仅 numpy；可选 PyJWT+cryptography（V1 身份可关）；不加载 MuJoCo/spaCy/Gradio/语言模型/GUI；CPU、约 40 MB |
| 最小示例 | `python min_run.py --steps 2000 --checkpoint-every 1000 --depth 3 --seed 7 --out OUT` |
| 真实数据 | 本轮 2000 步：**206.7 步/s、RSS 39.8 MB、checkpoint 36,393 B、保存 0.02 s、wall 9.676 s**；expand→shrink→shrink；depth 3。历史：Windows 600–1200 步/s、Linux 约 1144 步/s |
| 复现 | 隔离 venv 装 numpy 后按上命令运行，读 `metrics.json` |
| API | CLI + 可选 `--http` 只读状态；输出 `metrics.json` 与 `experience.jsonl` |
| 已验证 | 2000 步实跑、checkpoint 恢复一致性断言通过、导入检查确认无大型依赖 |
| 限制 | 原生 ARM 性能未验证（QEMU 功能通过）；长时间高负载热稳定性未验证 |

## 3. 独立动力学节点

| 项 | 内容 |
|---|---|
| 功能/场景 | 自持 ElasticA9 节点、独立 DID、本地 HTTP、环形 checkpoint；节点部署/状态恢复/授权模型研究。**不是母系统** |
| 独立入口 | `minimal_node.py` + `a9_runtime/` + `shaohao_v1.py`；R151 包 `A9_R151_MIN_NODE.zip`（manifest/SHA256/ARM wheels） |
| 源码/资产 | 研究 staging + R151 交接包 |
| 依赖/硬件 | numpy + 标准库 `http.server`；可选 V1 身份依赖；CPU 单核、约 40 MB；默认 127.0.0.1 |
| 最小示例 | `python minimal_node.py --port 18738` → `curl http://127.0.0.1:18738/health` |
| 真实数据 | 本轮实读：**step 476000、depth 3、nodes 81、did:key:z6Mkh…、loopback_only true、candidate true、identity_attested false** |
| 复现 | 启动后读 /health 与 /state；勿暴露公网 |
| API | `GET /health`、`GET /state`（step/depth/nodes/center）、`GET /experience`、`POST /task`（含 input/action/result/feedback 或 9D P） |
| 已验证 | health/state 实读、连续步进、独立身份 |
| 限制 | 候选未授权、身份未签发、不参与 V1 协作；**不公开私钥**；母体接入已定位未执行 |

## 4. 异构计算基准

| 项 | 内容 |
|---|---|
| 功能/场景 | 真实 9D 轨迹两两距离矩阵，CPU/GPU 同数据同数学；测加速比、验一致性、理解"外部算力≠自身计算" |
| 独立入口 | `hetero_bench.py` + `CAPABILITY_CARD.md` |
| 源码/资产 | 研究 staging；轨迹只读引用、不随包分发（避免私人数据泄露） |
| 依赖/硬件 | numpy、psutil；GPU 路径需 torch+CUDA（可选）；CPU 路径无 GPU 也能跑 |
| 最小示例 | `python hetero_bench.py --rows 200 --repeats 1 --data <your.jsonl.gz>`（数据含 `state_after[9]`） |
| 真实数据 | 本轮 rows=200：**40,000 矩阵项，max_abs_diff 0.0、mean_abs_diff 0.0、allclose(1e-4) true**；CPU 中位 0.0036 s；GPU RTX 3070 Laptop。历史 10k：CPU 1.974 s vs GPU 0.0496 s |
| 复现 | 用自有 9D 轨迹或历史脱敏数据运行，读 `consistency` |
| API | CLI stdout JSON：`cpu`/`gpu`（runs/median_wall_s/rss_mb）、`consistency`（max_abs_diff/allclose）、`completed` |
| 已验证 | CPU/GPU 同结果、基准可复现 |
| 限制 | 加速比依赖硬件；**GPU 只是外部加速器，不证明 A9 自身计算**；历史轨迹不公开 |

## 5. MCP 只读服务

| 项 | 内容 |
|---|---|
| 功能/场景 | stdio JSON-RPC 四只读工具，供外部 AI/客户端标准 MCP 集成；全 GET、无写、无 POST、不连私有端点 |
| 独立入口 | [`a9_mcp_readonly-1.0.0-py3-none-any.whl`](downloads/A9_PUBLIC_PLATFORM_20261201.zip)（`04_mcp_packages/`）；`python -m a9_mcp_readonly` |
| 源码/资产 | 公开 whl + tar.gz |
| 依赖/硬件 | 纯 Python 标准库；需只读 HTTP 端点；`A9_ENDPOINT`（默认 127.0.0.1:8791）、`A9_MCP_TIMEOUT` |
| 最小示例 | `pip install a9_mcp_readonly-1.0.0-py3-none-any.whl` → `python -m a9_mcp_readonly`（stdio：initialize → tools/list） |
| 真实数据 | 本轮：whl 离线安装成功、import OK；initialize 协议 **2024-11-05**；tools/list 返回 **a9_health, a9_computation_objects, a9_structured_latest, a9_events_tail** |
| 复现 | 隔离 venv 安装后 stdio 握手；tools/call 需端点在线 |
| API | 四工具映射 GET `/health`、`/computation_objects`、`/structured/latest`、`/events/tail?limit=N`（1–50） |
| 已验证 | 可安装、协议握手、四工具声明 |
| 限制 | **本轮四工具实时调用未复现：本地只读端点未部署（本地只读端点未部署）**。端点由授权方提供；不以声明冒充调用成功 |

## 6. Studio 只读演示

| 项 | 内容 |
|---|---|
| 功能/场景 | Gradio 只读 Web 演示；快速可视化了解。**不是母系统**，无写/POST/检查点/轨迹/密钥/GPU/外部模型 |
| 独立入口 | `a9_studio_app/app.py` + `requirements.txt`（gradio>=4.44）+ Dockerfile；可部署 HF Space / ModelScope Studio |
| 依赖/硬件 | Python 3.12 + gradio（本环境 6.29.1）；CPU；部署固定 SDK 5.49.1 |
| 最小示例 | `pip install -r requirements.txt && python app.py` → `http://127.0.0.1:7860` |
| 真实数据 | 历史证据：py_compile OK、HTTP 200、13 组件/1 依赖、四只读路由。**本轮复现受阻：gradio 6.29.1 import 即静默阻塞**，未取得本轮 HTTP 200，如实记录 |
| API | 四标签对应 health / computation_objects / structured/latest / events/tail，只读 |
| 已验证 | py_compile、配置与组件核对 |
| 限制 | 本轮运行阻塞、公开端点未部署（链接待授权回填） |

## 7. 网络状态观察

| 项 | 内容 |
|---|---|
| 功能/场景 | 只读汇总节点发现、授权、动力学实例、计算协作；不重启、不注入 |
| 独立入口 | `a9_netstatus.py`（只读聚合，源码在研究 staging） |
| 依赖/硬件 | Python 标准库 + 本地状态文件；CPU |
| 最小示例 | `python a9_netstatus.py` → stdout JSON |
| 真实数据 | 本轮：online_nodes 1、real_dynamics 1、**mother_step 18,099,790、candidate_step 483,346**、candidate_authorized 0、**cloud_http false**（隧道关闭，如实反映） |
| API | CLI stdout JSON：online_nodes / real_dynamics_instances / dynamics / candidate_* / valid_connections |
| 已验证 | 真实运行、字段可核 |
| 限制 | 候选节点不参与协作；云端离线时字段为 null/false，不伪造在线 |

## 8. 中文指代承接演示

| 项 | 内容 |
|---|---|
| 功能/场景 | 纯标准库演示："它/其"唯一候选承接、多/零候选拒绝，数值只取当前观察。教学与边界测试，**非生产实现** |
| 独立入口 | `zh_coref_demo.py`（另有 `zh_conditional_product_example.py`），DeepSeek 共享研究目录 |
| 依赖/硬件 | 仅标准库；任意 CPU，无网络/3rd-party |
| 最小示例 | `python zh_coref_demo.py` |
| 真实数据 | 本轮三条规则全部正确：唯一候选承接 True（球）、多候选/零候选拒绝（ambiguous/no_antecedent） |
| API | CLI 打印判定与承接文本；可作为库导入规则函数 |
| 已验证 | 实跑通过 |
| 限制 | 演示词表非生产词库；广泛自然语言与长程动作未验证；**不是意图分类器** |

## 9. 图像几何事实

| 项 | 内容 |
|---|---|
| 功能/场景 | 从单张 PNG 确定性提取整数空间事实：点/线/坐标/距离/方向/轮廓/面积/对称/邻接/包含/变换。**不含大型视觉模型** |
| 独立入口 | `vision_geometry.py`（库：`load_image`/`extract_geometry`/`spatial_signature`） |
| 依赖/硬件 | numpy + Pillow；不用 OpenCV（本机缺原生 .pyd 已验证）；CPU |
| 最小示例 | `g = extract_geometry(load_image("frame.png"))` → `g["facts"]` |
| 真实数据 | 本轮真实 ARC PNG（64×64）：**背景 4、4 对象、54 条整数事实**，签名含 area/cx/cy/row_span/col_span/fill_ratio，确定性 |
| 复现 | 对任意 64×64 离散栅格运行，结果确定 |
| API | `extract_geometry(img, prev_img=None, prefix="v")` → `{background,objects,facts,changes}`；`spatial_signature(geom)` |
| 已验证 | 真实图像提取、离散精确、确定性 |
| 限制 | 历史链"图像→几何整数事实→Z3，P=0 不进动力学"；图像→9D P→观察见观象页；不是通用视觉识别 |

## 10. 观象观察通道

| 项 | 内容 |
|---|---|
| 功能/场景 | 真实 LLM 隐藏态/图片空间分布/视频帧差/G1 身体按八分体→V1 投影为 9D 扰动送动力学，观察真实变化是否进入 |
| 独立入口 | 方法与证据公开（`topics/11_guanxiang.html`）；**源码不直接分发**（含内部路径与本地模型哈希），统一整理后决定公开范围 |
| 依赖/硬件 | 隐藏态需 llama.cpp + 本地 GGUF；图像需 numpy+PIL；需独立节点 `POST /task`；无 GPU 也可 |
| 最小示例 | 逐 token `eval([t])`→`get_embeddings_ith(0)`→9D P→`POST /task`；图像 `frame_diff_projection(prev,img)`→9D P |
| 真实数据 | 反事实（同 checkpoint/种子、仅 P 不同）：LLM **13/13**（末态差 0.05145）、视频 **7/7**（0.1214）、图片 **8/8**（0.0704），SHA256 不同；8/8 任务 accepted |
| API | 复用 `POST /task → ElasticA9.step(P)`，无新接口 |
| 已验证 | 独立实例已验证、反事实发散 |
| 限制 | **母体接入已定位但未执行**；未见结构自主行为变化；不宣称理解/意识/通用视觉。图片空间 P 8 帧同一模式（布局稳定），帧差 P 能区分变化位置——如实记录 |

---

## 11. 明确未开放（not open）

- **母系统 / V1 身份**：母体运行时、私钥、签发资产不公开、不连接；独立节点 DID 新生成，不复制现有私钥。
- **检查点与轨迹原始数据**：母系统 checkpoint、100k 轨迹原始文件不随包分发；公开的是 schema/统计/复现方法。397B 历史隐藏态缓存经回查**不存在**，不复用、不重算。
- **云端与授权连接**：隧道、网关、私有端点不公开；只读端点当前未部署；节点参与需单独授权，候选不计入 V1。
- **B9 商业资产**：不在开放范围。敏感审计中 STL 的 "b9" 为浮点顶点误报、白皮书 "b9" 为 base64 偶然字符，边界仍严格保持。

## 12. 完整系统运行入口

1. **最快路径**：R151 Windows 便携包，解压双击启动；`:run 2000`、`:calc`；无需 Python/联网/GPU。
2. **源码路径**：`git clone https://github.com/quziheng9527-bot/SHAOHAO` → `README.md` → `repro/cases/verify.py`。
3. **研究路径**：研究 ZIP（十主题+观象，已脱敏）。
4. **AI 路径**：`llms.txt → capabilities.json → AGENTS.md → A9_AI_SPEC.md → EXTERNAL_AI_ONBOARDING.md`。

### 独立节点部署
- Python 3.12 + numpy，标准库 http.server；CPU 单核约 40 MB；默认 127.0.0.1；ARM64 有轮子清单（QEMU 功能通过）。
- `python minimal_node.py --port 18738`；`curl http://127.0.0.1:18738/health`。
- 任务须含 input/action/result/feedback；私钥本地、不上传、不进公开包。

### 状态保存恢复
- `elastic_checkpoint.capture()/restore()` 环形覆盖；最小 checkpoint 约 36 KB、0.02 s。
- `python min_run.py --steps 20000 --checkpoint-every 5000 --out OUT`；本轮 restore 后 count_a9 一致断言通过。
- 母系统恢复为历史记录（一次停机恢复），checkpoint 不公开。

### 授权连接
- 三层权限：只读展示/可调用（公开）≠ 独立动力学节点（本地、需授权）≠ 母/V1 授权实例（不公开）。三者不得互指。
- 外部经本地 `POST /task` 与只读 `GET` 连接独立节点；MCP 经 stdio + `A9_ENDPOINT` 连只读端点（未部署）。
- 本轮候选 `candidate_authorized 0`、`identity_attested false`；授权需单独签发。
- 不公开凭据/代币/私钥；不提供公网写入端点；不发送邮件、不擅自连云端。

### A9 / B9 边界
- A9 开放：公开包、研究主题、脱敏证据、可复现子系统、只读 MCP/Studio、独立节点方法。
- B9 商业资产不开放；隐私审计确认敏感项 0、疑似标识已脱敏。
- 发布由 DeepSeek 统一执行；本步不上传、不发邮件、不改 GitHub 发布文件。

---

## 13. 机器可读索引（给外部 AI）

- 发现：`llms.txt`；声明：`capabilities.json`（每条含 `status`/`boundary`）。
- 规则：`AGENTS.md`；规范：`ai_spec/A9_AI_SPEC_v1.0.md`（附录 E 观象、附录 F 开放平台）。
- 接入：`docs/EXTERNAL_AI_ONBOARDING.md`（第 13/14 节）。
- 判断：`verified` 有可跑命令；`research` 有范围与证据但非产品能力；空工具结果 = "本实例无此历史"，不是"无能力"。
- 包自检 18/18 = 完整性；复现 10/10 = 数学；均非"能力分数"。外部求解器速度不是 A9 的计算。
