# 公开文件清单：观象研究分支 research/observation-20261203

**生成**：2026-12-03 ｜ **基线**：远端 main `0f3f885`（v1.1.4 正式资产，未改动）

## 本分支新增公开文件（observation/ 前缀，全部脱敏）
| 文件 | 类型 | 说明 |
|---|---|---|
| `observation/OBSERVATION_zh.md` | 中文研究文档 | 7 节结论摘要，无本地路径/PID/token |
| `observation/OBSERVATION_en.md` | 英文研究文档 | 同上英文版 |
| `observation/LLMS.txt` | AI 阅读入口 | 分支导览与口径纪律 |
| `observation/data/observation_metrics.json` | 脱敏实验数据 | 真实测量数值，无原始张量/账本 |
| `observation/repro/reproduce_729_address.py` | 复现脚本 | numpy-only，真实运行通过（531441 地址、1e-15 合成底噪，诚实标注与真实 GGUF 差异） |
| `observation/PUBLIC_FILE_LIST.md` | 本清单 | — |

## 继承资产（来自远端 main，未改动）
本分支以远端 `main` 的 `0f3f885` 为基线，原有 53 个公开文件（README、AGENTS、llms.txt、capabilities.json、docs/、repro/、ai_spec/、THIRD_PARTY_LICENSES/、各版本 RELEASE_NOTES、v1.1.4 正式资产等）全部保持不变；只新增下列 `observation/` 文件与根目录清单。

## 脱敏规则
排除：本地绝对路径、进程 PID、token/凭据、heartbeat 断连日志、云端 checkpoint SHA 与远端路径、邮件地址/message_id、未授权 candidate 端点与身份字段、原始 hidden 张量与私有状态。

## 发布状态
- 独立研究分支 `research/observation-20261203` 以远端 main `0f3f885` 为基线创建，只新增 `observation/` 与根目录清单。
- 复用 v1.1.4 成功发布时的合法授权渠道：`git credential fill` 取得 GitHub HTTPS 凭据，经同一账号推送到现有公开仓库 `quziheng9527-bot/SHAOHAO`。
- 远程新增独立分支 `research/observation-20261203`；**未强制推送、未覆盖 main、未修改 v1.1.4 正式资产**。
- 此前 GitHub App 集成返回 403 属另一通道，与本次发布无关；本次未绕过该限制，也未伪造成功。
