---
doc: checks
rev: 1
updated: 2026-12-06
applies_to: [G-25, G-26, K-48, M-04]
lang: zh
---
# 自检目录（可查表）

维护本库时读；日常会话不读。每项检查 = 一个「检查窗口」，机制没有窗口不算落地（`G-26`）。

| 检查 | 覆盖 | 触发 | 阈值 / 说明 | 实现 |
| --- | --- | --- | --- | --- |
| CK-01 | 文档完整性 / 哈希 / 引用 | 每次改库后 | 定义与引用一致 | `verify.py` |
| CK-02 | INDEX 覆盖 | 每次改库后 | 文档必须出现在 INDEX | `tidy.py` `check_coverage` |
| CK-03 | ID 重复定义 | 每次改库后 | 一个 ID 只能定义一次 | `check_duplicates` |
| CK-04 | 规则判据 | 整理时 | 每条规则有判据列 | `check_criteria` |
| CK-05 | 孤立规则 | 整理时 | 无引用、无被引 | `check_orphans` |
| CK-06 | 间歇机制 | 整理时 | 预测 >7 天 / 复盘 30 条 / 淘汰 40 条 | `check_stale` |
| CK-07 | 机制试用期 | 整理时 | 到期未复核即提醒 | `check_probation` |
| CK-08 | 自省 | 整理时 | 最近 15 条无自省 | `check_selfcheck` |
| CK-09 | 做梦 | 整理时 | 会话 3–6 / 整理 30 条 | `check_dreams` |
| CK-10 | 基础健康 | 整理时 | 心跳 >2 天 / 快照 >14 天 / 空间缺失 | `check_health` |
| CK-11 | 过程记录 | 整理时 | 温习 / 生长 / 开花 / 复习 超 30 天无记录 | `check_processes` |
| CK-12 | 密钥泄漏 | 公库 CI / 发布前 | 疑似 token / key / 私钥 / 口令 | `scan_secrets.py` |
| CK-13 | 发布一致性 | 发布点（本质改变） | 发布点的版本 = tag；Release 页与 tag 一致；非发布点允许版本领先、无 tag（`G-28`） | 清单 3.5 / 人工确认 |

## 相关文件

| 文件 | 作用 |
| --- | --- |
| `local/mechanisms.jsonl` | 机制试用登记（到期复核） |
| `local/processes.json` | 过程 → 关键词 + 超期天数 |
| `local/audit_kb.py` | 一次性体检报告 |
| `local/audit/` | 历次体检输出 |

## 维护规则

- 新增机制时：先写检查（或登记试用），再写规则；否则视为未落地（`G-26`）。
- 检查可以分文件、分子目录；本表只是索引，不是唯一实现。
