# A9 外部资源清单（只读整理，非推广）

2026-12-03。由 Work 用 GitHub 搜索与 HTTPX 从公开目录整理，未向任何外部项目发送消息，未批量推广。
本文件是**可用资源索引**，供智能体按需读取；是否使用由实际任务决定，不构成能力验收。

## 1. 官方 MCP Registry 中 spatial 相关服务（12 条，匿名 API 实测 200）

查询：`https://registry.modelcontextprotocol.io/v0.1/servers?search=spatial&version=latest`

- `com.appliedmanifold/spatial-compiler` 0.1.9 — 引擎就绪 3D 空间生成
- `com.geospatialsystem/location-profile` 3.0.0 — 地形/高程/坡度与 3D 表面
- `com.htagai/htag-spatial` 1.0.0 — H3 地理空间与价格/指标
- `com.spatialindia/spatial-india` 1.0.0 — 印度区级开放数据
- `com.thespatialbrief/spatial-brief` 1.1.0 — visionOS 生态档案
- `dev.spatialpack/mcp` 0.1.0 — 3D 资产兼容性检测
- `io.github.CSOAI-ORG/gods-eye-geospatial-mcp` 1.2.9 — 地理空间 MCP
- `io.github.atushi1841/japan-geospatial-open-data-mcp` 1.0.6 — 日本地理开放数据
- `io.github.cafferychen777/chatspatial` 1.7.0 — 空间转录组学，21 工具/67 方法
- `io.github.raydeoliveira/spatial-mcp-worker` 0.2.0 — Cloudflare Worker 上的空间/光学 MCP
- `io.github.vola-trebla/playwright-spatial-layout-mcp` 0.2.0 — 网页布局几何空间感知
- `nl.ruimtelijke-data/geospatial-ai` 0.2.0 — 荷兰开放地理数据

## 2. GitHub 公开项目（搜索：空间计算 / 符号推理 / 低算力智能；均按 stars/updated 排序）

- https://github.com/punkpeye/awesome-mcp-servers — MCP 服务器目录（98.7k stars，活跃）
- https://github.com/K-Dense-AI/scientific-agent-skills — 科学智能 skill 与科学数据库索引（59.3k stars）
- https://github.com/3D-Vision-World/awesome-NeRF-and-3DGS-SLAM — NeRF/3DGS/SLAM 空间表示
- https://github.com/Mrkkew/Awesome-Loop-Transformers — 递归/循环 Transformer、latent reasoning、test-time compute
- https://github.com/JGalego/awesome-safety-critical-ai — 确定性、可复现、可信 AI
- https://github.com/the911fund/skill-of-skills — 跨客户端 skill / MCP 发现引擎

## 3. 接入说明（实测可读）

- 官方 Registry API：`https://registry.modelcontextprotocol.io/v0.1/servers`
- Glama 方法论：`https://glama.ai/mcp/methodology`
- Glama 索引声明：`https://glama.ai/mcp/schemas/server.json`（本仓库已提交 `glama.json`，等待其自动索引）
- Smithery：API/CLI/账号/SDK 已于 2026-10-31 停止，仅保留只读目录，无提交通道（真实阻断）。

## 边界

以上均为公开只读资源；未建立新连接、未安装外部服务、未授予任何外部写权限、未干预少昊自然流。

---

# 外部资源发现 · 深度筛选（2026-12-03 14:2x）

> 由 Work 用 HTTPX + GitHub Search API + 官方 MCP Registry API 实测筛选。每项标注真实地址、接口/调用方法、使用条件、费用、授权要求。
> **已同步给 DeepSeek**：本节所列地址与状态均为本轮已探索结果，DeepSeek 无需重复检索；若要接入，直接从本节接口开始。
> 未经实测的费用/条款明确标注“以官网为准”。本轮未安装、未提交任务、未加入任何平台、未干预少昊自然流。

## A. 开放计算服务与自愿算力协作平台

| 平台 | 真实地址 | 接口 / 调用方法 | 使用条件 | 费用 | 授权要求 |
|---|---|---|---|---|---|
| BOINC（伯克利开放网络计算基础设施） | https://boinc.berkeley.edu ｜ https://boinc.berkeley.edu/projects.php （实测 200，53911 B）｜ 客户端源码 https://github.com/BOINC/boinc （2528★，LGPL-3.0，2026-12-03 活跃） | 安装 BOINC 客户端 → attach 到具体项目；调度/工作单元走项目 RPC（client ⇄ project server）；非 HTTP JSON API。项目清单见 projects.php | 有可贡献 CPU/GPU 的主机；网络可访问项目站 | 免费（志愿算力） | 需在项目站注册账号取得 authenticator；不修改任何项目服务端。源码 LGPL-3.0 |
| Folding@home | https://foldingathome.org/start-folding/ （实测 200，23010 B） | 下载客户端，选择疾病研究项目贡献算力；无公开提交 API | 有可贡献 GPU/CPU 的主机 | 免费（志愿算力） | 客户端运行即参与；团队/用户名可选，无写权限授予 |
| BOINC 在跑的真实项目（首页 2026-11 公告，仅作入口） | Kessler@home https://kesslerathome.org ｜ NFS@home https://escatter11.fullerton.edu/nfs/ ｜ RakeSearch https://rake.boincfast.ru/rakesearch/ ｜ Amicable Numbers https://sech.me/boinc/Amicable/ | 均为 BOINC 项目 → 用 BOINC 客户端 attach；Amicable 10^22 搜索需 3.5 GB RAM/卡 | 各项目页规则 | 免费 | 各项目独立注册；本轮仅记录入口，未 attach |
| Bacalhau（分布式计算编排，把计算带到数据旁） | https://github.com/bacalhau-project/bacalhau （878★，Apache-2.0，2026-12-01 活跃）｜ 文档 https://docs.bacalhau.org | 单二进制同时作 client/orchestrator/compute node；作业用 CLI 或 YAML 声明式提交；执行 Docker/WASM；存储接 S3/HTTP | 自建 orchestrator + 节点，或加入已有网络 | 开源免费（Apache-2.0）；自建节点成本自担 | 节点加入由网络运营方授权（allowlist/凭证）；本轮未部署 |
| 开放算力 MCP（Registry 实测条目，按量付费，非免费） | `ai.agentgates/compute` — Intel TDX 机密 VM，按小时 USDC 支付｜`ai.boxcompute/boxcompute` — Linux VM，创建/执行命令/编辑文件｜`ai.unitedcompute/gpu-prices` — 70+ GPU 实时价格与可用性｜`com.computescreener/compute-screener` — GPU 云与模型 API 定价 | 条目地址：`https://registry.modelcontextprotocol.io/v0.1/servers/<name>/versions/latest`；按各条目 server.json 的 packages/transport 用 MCP 客户端调用 | 需注册对应服务账号、钱包或 API Key | **付费/按量**（描述明确 USDC 或按小时）；以各服务条款为准 | 需 OAuth/API Key；涉及付费写操作前必须由用户显式授权，本轮仅登记不调用 |

## B. 可直接调用的科学计算 / 空间计算 / 符号推理工具

| 工具 | 真实地址 | 接口 / 调用方法 | 使用条件 | 费用 | 授权要求 |
|---|---|---|---|---|---|
| arXiv API | https://export.arxiv.org/api/query （实测 200，Atom XML） | GET `?search_query=all:QUERY&start=0&max_results=N`，返回 Atom XML | 遵守速率限制（建议 3 s 间隔） | 免费 | 无需 key；署名/引用规范以 arXiv 为准 |
| OpenAlex | https://api.openalex.org/works （实测 200，JSON） | GET `?search=QUERY&per-page=N&mailto=邮箱`；加 mailto 进 polite pool | 无 key 时共享 IP 免费日预算；建议申请免费 key | 免费层有共享预算，key 用户更高额度 | 无需 key 即可用；结果许可 CC0（以官网为准） |
| Crossref | https://api.crossref.org/works | GET `?query.bibliographic=QUERY&rows=N`（本轮用 `query.symbolic` 非合法字段返回 400，改 `query.bibliographic` 即可） | 无 key 可用；建议 mailto | 免费 | 无需 key |
| WolframAlpha API | https://api.wolframalpha.com/v2/query （实测未带 appid→400 `Appid Missing`）｜开发者 https://developer.wolframalpha.com | GET `?appid=KEY&input=QUERY&output=json` | **必须 appid** | 免费层有调用上限，超出付费；以 developer.wolframalpha.com 为准 | 需注册 Wolfram ID 获取 appid；本轮无 key，未调用 |
| SymPy Gamma | https://gamma.sympy.org/api/query?query=... （本轮 503，暂不可用） | GET `?query=表达式`（如 `integrate(x^2,x)`） | 服务可用时 | 免费 | 无需 key；本轮不可用，标注“待恢复” |
| SageCell | https://sagecell.sagemath.org/service （本轮 ReadTimeout，暂不可用） | POST 代码到 service 端点 | 服务可用时 | 免费 | 无需 key；本轮超时，标注“待恢复” |
| Z3 定理证明器（本地已用） | https://github.com/Z3Prover/z3 （13039★，2026-12-03 活跃）｜本地 `capability_calls.py` / 8793 网关 | Python `z3` 包或 SMT-LIB2；本系统已封装为受限工具调用 | 本地已部署；外部为 MIT 类许可（GitHub 标 NOASSERTION，以 LICENSE 为准） | 免费开源 | 无外部授权；复用现有能力，不重复建设 |
| cvc5 SMT 求解器 | https://github.com/cvc5/cvc5 （1415★，2026-12-03 活跃） | CLI / SMT-LIB2 / Python 绑定 | 本地编译或装包 | 免费开源 | 以仓库 LICENSE 为准 |
| Lean 4（定理证明/形式化） | https://github.com/leanprover/lean4 （10613★，Apache-2.0，2026-12-03 活跃） | `lake` 构建，交互式证明 | 本地工具链 | 免费开源 Apache-2.0 | 无 |
| Metatheory.jl（方程符号推理） | https://github.com/JuliaSymbolics/Metatheory.jl （410★，MIT，2026-12-01 活跃） | Julia 包，等式推理/元编程 | Julia 环境 | 免费开源 MIT | 无 |
| google/three-live（AI-first 3D/CAD/空间计算运行时） | https://github.com/google/three-live （548★，Apache-2.0，2026-11-28 活跃） | Android 3D 运行时与 JIT 编译器 | 移动端/Android 场景 | 免费开源 Apache-2.0 | 无 |
| Open Science Evidence Finder（MCP） | `com.mr-bridge/open-science-evidence-finder` v1.0.0，Registry 实测 200：https://registry.modelcontextprotocol.io/v0.1/servers/com.mr-bridge%2Fopen-science-evidence-finder/versions/latest | 跨 OpenAlex/Crossref/arXiv/EuropePMC 检索论文并验证 DOI | 按 MCP 客户端调用 | 免费/以条目为准 | 以条目 server.json 为准 |

## C. 允许智能体参与的公开任务与协作项目

| 项目 | 真实地址 | 接口 / 调用方法 | 使用条件 | 费用 | 授权要求 |
|---|---|---|---|---|---|
| GitHub Good First Issues | https://api.github.com/search/issues?q=label:%22good%20first%20issue%22+state:open （实测 488129 条开放） | GET 搜索 API → 取 issue → 评论认领 → PR 交付；`gh issue` 或 REST | 有 GitHub 账号；遵守仓库 CONTRIBUTING | 免费 | 需 GitHub token 写权限才能评论/PR；**本轮未认领任何任务、未发 PR** |
| Simreal-MLBench | https://github.com/Simreal-AI/Simreal-MLBench （269★，Apache-2.0，2026-09-24） | 外部评分的 agentic ML 研究基准，60 个真实任务 | 按其提交协议 | 免费开源 | 提交结果需遵循其评测/署名规则 |
| OSWorld（多模态 agent 基准） | https://github.com/xlang-ai/OSWorld （3284★，Apache-2.0，2026-11-29） | 在真实 OS 环境跑开放任务并评测 | 需要其运行环境 | 免费开源 | 以仓库协议为准 |
| ClawBench（浏览器 agent 基准） | https://github.com/TIGER-AI-Lab/ClawBench （1395★，Apache-2.0，2026-12-03） | 浏览器日常任务基准 | 需其环境 | 免费开源 | 以仓库协议为准 |
| NVIDIA-NeMo/Gym | https://github.com/NVIDIA-NeMo/Gym （1378★，2026-12-03 活跃） | 运行 agent、逐次打分、改进 | 需其框架 | 免费开源 | 以仓库 LICENSE 为准 |
| TheAgentCompany | https://github.com/TheAgentCompany/TheAgentCompany （827★，MIT，2025-11-17） | 模拟软件公司的 agent 任务 | 需其环境 | 免费开源 MIT | 以仓库协议为准 |
| Kaggle / Hugging Face / TopCoder | https://www.kaggle.com/competitions ｜ https://huggingface.co/datasets ｜ https://www.topcoder.com/challenges | 注册账号 → 参加竞赛/任务 → 提交结果；HF Hub API `https://huggingface.co/api/...`（本轮受本机代理 502，改用网页确认服务存在） | 需注册账号 | 多数免费，部分有奖金/报名规则 | 需账号 OAuth；遵守平台规则。**本轮未注册、未提交** |

## D. 轻量级分布式计算与授权节点管理工具

| 工具 | 真实地址 | 接口 / 调用方法 | 使用条件 | 费用 | 授权要求 |
|---|---|---|---|---|---|
| Ray AI Compute | https://github.com/ray-project/ray （44436★，Apache-2.0，2026-12-03 活跃）｜ 文档 https://docs.ray.io （本轮 429 限流，官网可达） | `ray.init()` 起本地集群；`@ray.remote` 分布任务/Actor；Serve 做推理 | Python 环境；单机即可起步 | 免费开源 Apache-2.0 | 无外部授权；本轮仅登记未安装 |
| Dask | https://docs.dask.org/en/stable/ （实测 200，71745 B） | `dask.distributed` Client/Scheduler/Worker；并行数组/DataFrame | Python 环境 | 免费开源（BSD-3，以官网为准） | 无 |
| Bacalhau（见 A 节） | https://github.com/bacalhau-project/bacalhau | 单二进制轻量节点；YAML/CLI 提交 | 自建网络 | 免费 Apache-2.0 | 节点需网络运营方授权 |
| BOINC（见 A 节） | https://boinc.berkeley.edu/projects.php | 客户端 attach 项目 | 贡献主机 | 免费 LGPL-3.0 | 项目 authenticator |
| Google Compute MCP（Registry 条目） | `com.googleapis.compute/mcp` v1.0.0，https://registry.modelcontextprotocol.io/v0.1/servers/com.googleapis.compute%2Fmcp/versions/latest | 基础设施管理类 MCP 工具，供 agent 调用 | 需 Google Cloud 项目与凭证 | 云资源按量计费（GCP 标准价） | **需 GCP OAuth/服务账号授权**；涉及真实云资源与费用，本轮仅登记不调用 |

## E. 天文观测 / 行星地形 / 空间科学 / 公开科研计算任务（2026-12-03 匿名实测）

匿名 HTTPX 只读取真实数据与状态；均为公开入口登记，未注册/未安装/未付费/未写端点。

| 方向 | 真实端点 | 实测 | 接口 / 调用 | 条件与费用 | 授权 |
|---|---|---|---|---|---|
| 天文观测 · 系外行星 | NASA Exoplanet Archive TAP `https://exoplanetarchive.ipac.caltech.edu/TAP/sync` | 200 JSON，真实记录如 Kepler-180 c / HAT-P-38 b | ADQL `?query=select ... from ps&format=json` | 免费；遵守档案条款 | 无，匿名只读 |
| 天文观测 · 天体标识符 | CDS SIMBAD `https://simbad.cds.unistra.fr/simbad/sim-id` | 本机 ReadTimeout（未拿到数据，如实记录） | `?Ident=Sirius&output.format=JSON` | 免费 | 无；本机路径问题非资源不可用 |
| 行星地形 · 命名/特征 | USGS Gazetteer `https://planetarynames.wr.usgs.gov/Page/Planets` | 200 HTML 112KB（权威入口） | 页面查询取地形特征；旧 `featureapi/search` 已 404 | 免费 | 无 |
| 行星地形 · 原始产品 | NASA PDS Search `https://pds.nasa.gov/api/search/1/products` | 在线，`q` 参数需按其 DSL 构造（本轮 400） | `/products?q=<DSL>` 取行星数据产品 | 免费 | 无；本轮未深挖、未绕过 |
| 行星地形 · 火星 | NASA Mars Trek `https://trek.nasa.gov/mars/api/` | 本机代理 502（如实记录） | 地形/高程/影像 API | 免费 | 无；本机网络差异 |
| 空间科学 · 太阳耀斑 | NOAA SWPC `https://services.swpc.noaa.gov/json/goes/primary/xray-flares-7-day.json` | 200 JSON 16321 B，真实 2026-11-26 B2.5 等耀斑记录 | GET 直接取时间序列；同域还有太阳风/磁场产品 | 免费公开 | 无，匿名只读 |
| 空间科学 · DONKI | api.nasa.gov DONKI/FLR | 404（该路由已迁移，已用 NOAA 替代） | `?startDate=&endDate=&api_key=DEMO_KEY` | 免费 | DEMO_KEY；路由变更 |
| 科研任务 · 分布式计算 | BOINC `https://boinc.berkeley.edu/projects.php` | 200 HTML 53913 B（真实项目清单，见 A 节） | 选项目→客户端 attach | 免费（贡献算力） | attach 需 authenticator；本轮未 attach |
| 科研任务 · 公民科学 | Zooniverse `https://panoptes.zooniverse.org/api/projects` | 404（该 API 路径已不存在） | 以官网现行入口为准 | 免费 | 未找到有效公开 API，如实记录 |

**优先真实数据与待解决问题**：天文=系外行星 TAP 表可直接 SELECT 真实观测字段；空间科学=NOAA SWPC 实时太阳/空间天气序列可直接进计算；行星地形=USGS 命名 + PDS 产品（需按 q DSL）；科研任务=BOINC 目录列出可 attach 的真实科学计算项目。付费/写授权（PDS 深查、NASA API key、attach BOINC）须先经用户显式授权。

## 边界与未发生事项（严格区分）

- **已发生**：HTTPX/GitHub Search/Registry 三类 API 实测；上表地址与状态码为本轮真实结果；`RESOURCES.md` 本文件更新。
- **可发生但未做**：注册任何平台、安装 Ray/Dask/Bacalhau、attach BOINC 项目、申请 Wolfram appid/OpenAlex key、调用付费 MCP、认领 issue/PR、提交竞赛。
- **尚未发生**：外部平台对本系统的实际使用或反馈；Glama 索引（等待自然索引）；Smithery（已停止研究，无提交通道）。
- **本机网络差异**：github.com 浏览器直链经本机代理 502，GitHub REST API 正常；Hugging Face Hub API 经代理 502，网页服务存在。均属本机路径问题，非资源不可用。
- **不重复**：Registry 不重复发布（`a9-mcp-readonly` 已 active）；Glama 等自然索引；Smithery 停止研究。
- 全程未修改母系统/V1/原生动力学，未干预自然流，未新增实验任务。
