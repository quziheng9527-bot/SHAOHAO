# A9 Resident 存储边界修复与使用说明

版本：1.0.0  
适用对象：带 `a9_resident_runner.py` 长驻写入的公开发布包/隔离副本。  
边界：仅修复存储与运行模式问题；不改 V1、原生动力学、9D 输入、P 映射、经验语义、身份或检查点 payload schema。

## 1. 修复的问题

历史发布包存在以下产品级缺陷：

- `prune()` 为空实现，trace 与 checkpoint 无界增长；
- 既有归档只在同盘压缩转存，归档目录本身继续吃满磁盘；
- 磁盘不足时写入失败、服务反复重启，并从错误/不完整 checkpoint 恢复；
- viz、compute、hardening 等子系统无必要跟随完整 resident 连续动力学。

本修复把“磁盘容量”变成默认运行条件：默认按需运行；长驻写入只有在显式允许且满足容量边界时才可启用。

## 2. 文件

- `repro/operations/a9_storage_guard.py`：容量预检、有效 checkpoint 识别、冷数据 gzip+SHA256 归档、总容量上限、外移与安全停止。
- `repro/operations/a9_storage_policy.json`：默认策略。默认 `on_demand`，默认禁止连续动力学，默认不允许同盘“外移”。
- `repro/operations/a9_resident_runner_prune_patch.py`：runner 的最小接入点示例；只替换空 `prune()` 并加预检/安全停止。
- `repro/operations/test_storage_guard.py`：隔离合成数据测试；不触碰真实 A9 状态。

## 3. 默认策略要点

| 项 | 默认值 | 含义 |
| --- | --- | --- |
| `default_run_mode` | `on_demand` | 子系统默认按需计算/执行，不启动常驻动力学 |
| `allow_continuous_dynamics` | `false` | 连续 resident 必须显式开启 |
| `min_free_bytes` | 5 GiB | 低于此值即安全停止，不继续写入 |
| `critical_free_bytes` | 2 GiB | 临界保留，禁止 ENOSPC 冒险写入 |
| `max_used_percent` | 90 | 磁盘使用率上限 |
| `max_managed_bytes` | 10 GiB | active + archive 的总上限 |
| `max_archive_bytes` | 3 GiB | 归档目录自身上限 |
| `keep_checkpoints` | 200 | 保留最新有效 checkpoint |
| `keep_traces` | 50 | 保留最新 trace，并保留热窗口内 trace |
| `offload.enabled` | `false` | 不配置外移时，超限只会安全停止，不会假装归档解决问题 |
| `offload.require_different_filesystem` | `true` | 外移必须落在不同文件系统，禁止同盘搬移伪装释放容量 |

策略可按部署调整，但默认值必须保证“有明确边界、失败时停止”。

## 4. 保留与删除边界

归档/清理时明确保护：

- 最新 N 个**有效** checkpoint；
- `a9_resident_config.json` 中的 `start_checkpoint`；
- status 中记录的当前 checkpoint；
- milestone 匹配项；
- 最新 N 个 trace 与热窗口内 trace；
- `*_ledger.jsonl`、`experience*.jsonl`、`task_experience*.jsonl`、`verified_*.json`；
- 配置、状态、inbox/outbox 等恢复与经验入口。

无效 checkpoint（0 字节、schema 不接受、step 非法、JSON 损坏）不会被当作恢复点。工具只报告 `latest_valid` 与 `configured_start` 是否一致，**不会自动改写** `start_checkpoint`，避免把有意回滚误判为错误分支。

归档只在 gzip 解压 SHA256 与原件一致后才允许删除源文件；外移只在目标副本大小与 SHA256 校验一致后才允许删除源归档。

## 5. 接入 runner（最小改动）

在私有 runner 副本中按 `a9_resident_runner_prune_patch.py` 做四处接入：

1. `HERE=...` 之后导入 `StorageGuardPruner` 并实例化 `GUARD`；
2. `write_status` 定义后调用 `storage_mode_gate()`；
3. 每轮循环写入前、最终 checkpoint 写入前调用 `storage_preflight_or_stop(write_status)`，返回 False 即返回；
4. 用 patch 文件中的 `prune()` 替换原来的 `def prune(): pass`。

接入后：

- 正常运行时每 1000 步继续调用 `prune()`，但 prune 变为有界保留；
- 预检失败时写 `storage_state=SAFE_STOPPED` 并停止 resident，不继续写 trace/checkpoint；
- 不会自动切换 checkpoint，也不会触发新的调度/队列/租约/信用系统。

服务层建议把 resident 设为人工恢复：`StartLimitBurst=1`、`Restart=on-failure`、`RestartSec=60`，并在 `ExecStartPre` 执行 `a9_storage_guard.py check`。不要把 ENOSPC 变成无限重启。

## 6. 常用命令

```bash
# 只检查，不写任何文件
python repro/operations/a9_storage_guard.py check --root /path/to/a9/root

# 查看有效恢复点与配置恢复点是否一致，不改动配置
python repro/operations/a9_storage_guard.py recovery --root /path/to/a9/root

# 默认 dry-run 预览归档/外移
python repro/operations/a9_storage_guard.py prune --root /path/to/a9/root --current-step 12345000

# 明确应用
python repro/operations/a9_storage_guard.py prune --root /path/to/a9/root --current-step 12345000 --apply

# 人工安全停止
python repro/operations/a9_storage_guard.py safe-stop --root /path/to/a9/root --reason maintenance
```

若启用了外移，`offload.dir` 必须是另一个文件系统上的路径；同盘目录默认被拒绝。若未启用外移而容量仍超限，工具返回 `SAFE_STOP_OFFLOAD_FAILED`，resident 应停止，等待人工扩容或确认外移目标。

## 7. 隔离验证

`test_storage_guard.py` 用临时目录和合成数据验证：

1. 最新有效 checkpoint、配置恢复点、ledger、热 trace 保留；
2. 冷 checkpoint/trace 归档后才删除源文件；
3. 无外移且超总容量时安全停止，不改写配置/恢复点；
4. 同盘外移默认被拒绝，显式测试开关才允许；
5. ENOSPC 风险时不写恢复指针，只写安全停止状态；
6. 默认模式为 `on_demand`，连续动力学必须显式开启。

## 8. 安全说明

公开包只含上述代码、配置、文档和测试。不得把私人历史、密钥、运行状态、真实 checkpoint、ledger、DID 私钥或母系统私有目录放入发布目录。该模块只操作显式传入的 `--root`，不会扫描或访问网络设备。
