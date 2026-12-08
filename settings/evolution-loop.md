---
doc: evolution-loop
rev: 0
updated: 2026-12-07
applies_to: [M-05, M-80, M-81, G-35, G-37, P-16]
lang: zh
---
# 进化环（草案）

定位：把“学习 → 自优化 → 验证 → 保留/淘汰”串成可重复的环；**不是自动执行器**，只是让进化有形状。

## 环

```
经验（notes / 失败 / 指标 / 用户反馈）
  → 选择（一个瓶颈）
  → 变异（候选改法）
  → 实施（最小可逆一步）
  → 验证（适应度）
  → 保留 / 淘汰（commit / tag / revert）
  → 元更新（改环本身）
  → 冷却（下次再看）
```

## 与现有部件

| 环节 | 由谁提供 |
| --- | --- |
| 经验 | `notes.md`、`CK`、`churn_check`、用户报告 |
| 选择 | `M-80` 自优化总纲 |
| 变异 | 规则 / 文档 / 结构 / 加载档位 |
| 实施 | 小步提交；结构改动前 tag |
| 验证 | `verify` / `tidy` / `gate` / 人工对照 |
| 保留 | git commit / tag（`G-37`） |
| 淘汰 | revert（`P-16`） |
| 元更新 | 改本文件或 `M-80` 的步骤 |

## 规则

1. **安全闸门**：先处理不可逆操作（备份 / tag / `.trash/`）；
2. **一轮一个瓶颈**：不同时开多个进化环；
3. **先有适应度**：没有“怎么算更好”就不开始；
4. **最小可逆**：能草稿不实施，能分支不主干；
5. **失败留记录**：revert 但保留教训，不删历史；
6. **元更新限一层**：改环本身后，下一轮验证；
7. **冷却**：关闭后不立刻开下一轮，按 `M-80` 触发条件再评估。

## 状态

- `local/evolution/state.json`：generation / open / backlog；
- `local/logs/evolution/log.jsonl`：每轮 start / close；
- 工具：`python3 tools/evolution.py --status|--start|--close`。

## 空负载测试（EVO-0001，2026-12-07）

| 项 | 结果 |
| --- | --- |
| 启动 | 成功（generation 0，open=EVO-0001） |
| 关闭 | 成功（generation 1，result=pass） |
| 留痕 | `local/logs/evolution/log.jsonl` 有 start / close |
| 校验 | verify / tidy 通过 |

**发现的问题**：

1. 工具不强制验证：`--close --result pass` 可绕过 verify；
2. 没有 `changes` / `evidence` 字段，事后难查“改了什么”；
3. 只测了成功路径，未测失败/回退路径；
4. 状态只在 `local/`，跨机不同步（设计如此，但需知道）。

下一轮可补：`--check`（自动跑 verify/tidy）、`--changes`、失败路径测试。

## 停止条件

- 连续 2 轮无适应度改善 → 停，换瓶颈；
- 元更新后仍无改善 → 回退环的改动；
- 负担（文档 / 规则 / 读取面）净增且无理由 → 淘汰该轮。

## 边界

- 进化环不直接执行具体优化；具体仍由库 / 结构 / 上下文 / 学习各自处理；
- 环只保证“可迭代、可验证、可回退”，不保证每轮都成功。
