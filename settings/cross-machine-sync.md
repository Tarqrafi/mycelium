---
doc: cross-machine-sync
rev: 1
updated: 2026-12-07
applies_to: [E-05, E-09, E-10, E-13, G-37]
lang: zh
---
# 跨机同步与验证（Windows / macOS）

目的：同步后确认两机 **HEAD、版本、校验** 一致；不是“拉下来就算”。

## 1 同步

```bash
git fetch --prune
git status --porcelain
git merge --ff-only '@{u}'
```

- PowerShell 中 `@{u}` 要加单引号，否则会被当成哈希表；
- 工作树必须干净；脏文件先处理，不硬合；
- 分叉 / 快进失败 → 停，报告，不 rebase、不 force。

## 2 验证（Windows 用 `python`，macOS 用 `python3`）

Windows（PowerShell）：

```powershell
python shared\tools\verify.py
python shared\tools\tidy.py
python shared\tools\test_bootstrap.py
python shared\tools\scan_secrets.py
type shared\VERSION
git rev-parse HEAD
```

macOS：

```bash
python3 tools/verify.py
python3 tools/tidy.py
python3 tools/test_bootstrap.py
python3 tools/scan_secrets.py
cat VERSION
git rev-parse HEAD
```

## 3 通过标准

| 项 | 期望 |
| --- | --- |
| `verify` | `校验通过` |
| `tidy` | `整理检查：无问题`（可能有做梦/学习建议，属提醒） |
| `test_bootstrap` | `FAILS: []` |
| `scan_secrets` | `未发现疑似密钥` |
| `VERSION` | 两机一致 |
| `HEAD` | 两机一致 |

## 4 Windows 注意

| 问题 | 处理 |
| --- | --- |
| 解释器 | 用 `python`，不是 `python3`（`E-09`） |
| 路径 | PowerShell 用 `\`；不要假设 `~`、`/tmp` |
| 换行 / BOM | 脚本保留原字节；`verify` 会查编码 |
| 认证 | 凭据助手在沙箱跑不通；按 `E-13` 提权或写回带凭据 URL |
| 输出 | 不打印 `git remote -v` 或带令牌 URL |
| 子进程编码 | `subprocess` 用 `text=True` 时必须同时给 `encoding="utf-8", errors="replace"`；否则 Windows 按 GBK 解码中文输出、直接抛 `UnicodeDecodeError`（2026-12-12 已修 17 处） |
| `node` 脚本 | 系统 PATH 通常无 `node`：用 `$env:DSH_NODE_EXECUTABLE` + `$env:ELECTRON_RUN_AS_NODE='1'`（实测 v24.21.0），或自装 node |
| POSIX 管道 | 工具内不要用 `grep` / `python3` / `2>/dev/null`；改用 Python 计算（`tools/state_snapshot.py` 已改写） |
| 本机日志布局 | `local/logs/<域>/log.jsonl`（dream、predict、params…）；旧的平铺 `local/dream-log.jsonl` 需迁移 |
| 仅 macOS 的能力 | `textutil`（RTF 转换）等缺失时应降级跳过并提示，不崩（`tools/md_to_notes.py` 已改） |

## 5 任务与回执（双向关联）

任务和回执都要有 **ID**，互相指向：

| 字段 | 说明 |
| --- | --- |
| `task` | `SYNC-YYYYMMDD-NN` |
| `receipt_id` | `RCPT-YYYYMMDD-NN` |
| `created_at` | 任务发起时间（带时区） |
| `executed_at` | 实际执行时间（带时区）——与 `created_at` 构成**双时间戳** |
| `request_session` | 申请会话 ID；留空 = 全部 / 未指定 |
| `exec_session` | 执行会话 ID；留空 = 全部 / 未指定 |
| `priority` | 高 / 中 / 低 |
| `urgency` | 紧急 / 常规 |

回执写 `task`，任务区写 `receipt_id`；两边必须能对上。

## 6 回执（写到 `sync/BOARD.md`）

验证完，把结果写进 `sync/BOARD.md` 的“最近回执”，再提交推送：

```powershell
git add sync\BOARD.md
git commit -m "sync(win): <HEAD> <VERSION>"
git push
```

回执只需一行：

```text
receipt: <short-head>|<version>|V/T/B/S
```

例：`receipt: <short-head>|<version>|pass/clean/0/clean`

- `V` = verify，`T` = tidy，`B` = bootstrap fails，`S` = secrets；
- 任一失败 → 状态写 `blocked`，不要写 pass；
- 推送失败 → 把 receipt 一行贴回会话，不贴 URL。

## 7 报告格式

```
HEAD: <sha>
VERSION: <x.y.z.w>
verify: <通过/失败>
tidy: <无问题/项>
bootstrap: <FAILS 数>
secrets: <结果>
```

不同步时只报退出码与分叉数，不贴敏感 URL。

## 8 失败处理

- 任何一步失败 → 停，不回滚别人的提交；
- 需要回退 → `git revert` 或 reset 到 tag（确认无未提交工作，`P-16`）；
- 差异原因不明 → 留报告，等下次处理。

## 9 信任分级同步（合并自 trust-sync）

# 信任分级同步（清单 + 计划工具）

拉库不必一次到最新。按来源信任度决定单批跨度；每批审查后重算信任，直到拉完。

## 1 信任级与单批跨度

| 信任级 | 判断 | 单批 |
| --- | --- | --- |
| **own** | 自己的私库 / 自己写的分支 | 一次到底 |
| **trusted** | 长期合作、历史干净 | 中批（默认 20 个提交） |
| **known** | 见过、有少量记录 | 小批（默认 5） |
| **stranger / unknown** | 陌生作者 / 新来源 | 单提交、单 PR 或单文件子集 |

批大小可用 `tools/sync_plan.py --batch N` 覆盖；信任级不因“拉过一次”自动升级。

## 2 每批流程

```
1 取一批（不直接并入主线）
2 看 diff：改了什么、为什么、涉及路径
3 跑 audit_public（公库）/ 常规检查
4 跑 verify / 测试
5 通过 → 继续；异常 → 停、隔离、回退
6 记录本批结果，重算信任
```

## 3 停止条件

- 出现未知二进制 / 混淆 / 危险模式；
- 提交者与声明不符；
- 测试失败且原因不明；
- 改动范围超出本批声明。

## 4 信任重算

| 本批结果 | 下一批 |
| --- | --- |
| 干净、可解释 | 可保持或升一级 |
| 有小问题但已修 | 保持 |
| 异常 / 不可解释 | 降级、缩小批量、隔离 |

## 5 工具

```bash
python3 tools/sync_plan.py --repo mirror/mycelium \
  --from v2.2.0.0 --to origin/main --trust stranger
```

只输出批次计划，不 fetch、不 merge；执行仍按 `E-28`。

## 拉取后

先看 `share/INDEX.md`：其中的 provisional 条目是另一台机器/会话留下的待裁决信息；按 `entry-format` 的 source/scope/taint/capability 处理，不自动合并成规则。
