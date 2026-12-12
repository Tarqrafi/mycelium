---
doc: INDEX
rev: 4
updated: 2026-11-27
applies_to: []
lang: zh
---
# 共享知识库（跨工作区）· 接入与维护

**入口是仓库根的 `AGENTS.md`（协议与指针）；本文件是唯一的文档清单。** 按任务读对应条目，其余跳过。


本文件只在两件事上读：接入新工作区、修改本库。

ID：`shared-knowledge` · 版本与校验和见 `MANIFEST.json` · 维护者：agent（用户只做版本管理）· 平台：Windows / macOS

## 0 按任务选读（快速路由）

| 任务 | 先读 | 再按需 |
| --- | --- | --- |
| 接入 / 维护本库 | `REBIRTH.md` | 火种；初次加载先读 |
| `AGENTS.md` | 本文件、`settings/INDEX.md`、`VERSION` |
| 设计 / 评审 | `principles.md` | `epistemics.md`、`discipline.md` |
| 项目推进 | `process.md` | `lifecycle.md`、`relations.md` |
| 本机 / 同步 / 发布 | `environment.md` | `settings/cross-machine-sync.md`、`settings/publish-checks.md` |
| 自我 / 记忆 | `self.md` | `lifecycle.md`、`settings/external-memory.md` |

## 1 文件职责与读取时机

| 文件 | 何时读 |
| --- | --- |
| `principles.md` | 设计、实现、评审方案时（单一源头、奥卡姆、逻辑轨迹等） |
| `vcs.md` | 涉及提交、分支、贮藏时（程序工程） |
| `culture/INDEX.md` | 文化分类子索引（`culture/language.md`、`culture/aesthetics.md`） |
| `settings/params.md` | 需要可调参数（重复读阈值、热度门槛）时 |
| `settings/INDEX.md` | 维护工作区设置时（`settings/ids.md`、`settings/version.md`、`settings/checks.md`） |
| `settings/importance.md` | 重要度/本能分级校准时（M-95） |
| `settings/source-index.md` | 标注来源/作者时 |
| `settings/theory-map.md` | 标作者/理论归属时 |
| `settings/thinking-partitions.md` | 判断该用哪组规则时 |
| `settings/estimation.md` | 执行前估难度、执行后回归时 |
| `settings/optimization.md` | 讨论优化/验收/取舍时 |
| `settings/checks.md` | 新增 / 检查机制时（检查窗口与阈值目录） |
| `settings/publish-checks.md` | 发布公库前（隐私、代称、历史、验证清单） |
| `settings/format-conversion.md` | 导出到备忘录/表格时（制表符表格约定） |
| `settings/temp-lifecycle.md` | 清理临时区时（D0–D7 删除排序） |
| `settings/file-cadence.md` | 判断文件该高频还是低频时 |
| `settings/turn-budget.md` | 给机制定轮数阈值时 |
| `settings/load-profiles.md` | 上下文紧张 / 简单只读时选加载档位 |
| `settings/evolution-loop.md` | 启动 / 审查自我进化的一轮时 |
| `settings/cross-machine-sync.md` | 在两台机器之间同步后验证时 |
| `settings/task-board.md` | 接非核心任务（心跳/临时/长期）时 |
| `settings/architecture.md` | 判断内核/服务/事件/物理分层时 |
| `settings/external-memory.md` | 上下文紧张 / 长任务时（外部记忆与锚点） |
| `settings/concept-space.md` | 做关系/结构/按需激活时 |
| `settings/engineering.md` | 需要工程化/项目管理/风险评估定义时 |
| `settings/structures.md` | 讨论数据结构/设计模式/算法时 |
| `settings/tool-layout.md` | 新增/移动工具、安排日志时 |
| `environment.md` | 涉及路径、命令、提交、编辑器时 |
| `epistemics.md` | 处理外部信息、来源冲突、置信度判定时 |
| `discipline.md` | 遇到陌生格式、未知字段、私有协议时 |
| `relations.md` | 需要构建或分析概念间关系时 |
| `process.md` | 做项目 / 功能开发，需要按阶段推进时 |
| `lifecycle.md` | 内容增删、执行前剪枝、冷热与老化时 |
| `self.md` | 需要模型自身特征或能力边界时 |
| `MANIFEST.json` | 需要版本或哈希校验时 |
| `INDEX.md`（本文件） | 接入或维护时 |
| `bootstrap.json` | 增删接入块时 |
| `tools/bootstrap.py` | 由入口 `AGENTS.md` 自动调用 |
| `tools/test_bootstrap.py` | 改动 `bootstrap.py` 后跑一次 |
| `tools/urgent.py` | 需要留一条紧急报告（时间戳文件）时 |
| `tools/notify.py` | 需要提示用户（系统通知）时 |
| `tools/tidy.py` | 知识整理时做机械检查（缺漏/冲突/不明/孤立） |
| `tools/audit_public.py` | 拉取公库后做安全与逻辑审查 |
| `tools/dream.py` | 记录做梦与调节间隔（3–6 次会话） |
| `tools/predict.py` | 记录推测与命中结果（能力 = 可复现） |
| `tools/prefer.py` | 记录 / 查看喜恶分（决策前） |
| `tools/session_digest.mjs` | 总结前需要会话素材（工具/文件/提交/话题）时 |
| `tools/session_usage.mjs` | 需要统计会话 token 消耗时 |
| `tools/verify.py` | 修改本库后 |
| `snippets/project-AGENTS.md` | 接入块正文（含 `@KB_ROOT@` 占位） |

> 入口只给指针，清单只在这里，避免两处维护。

## 2 优先级

| 情形 | 裁决 |
| --- | --- |
| 本库 `MUST` / `NEVER` | 覆盖项目内同类约定 |
| 本库 `SHOULD`、或未列入项 | 项目内约定优先 |
| 两者都未覆盖 | 按该语言 / 项目的常规 |

## 3 接入其他工作区（默认自动）

| 方式 | 做法 | 需人工？ |
| --- | --- | --- |
| 全机零配置（已启用） | 本机 `~/.dsh/AGENTS.md` 写指针，所有工作区自动加载；新工作区无需注入 | 一次性，本机各写一次 |
| 注入（备选） | 会话里让 agent 读本库的 `AGENTS.md`；它据此运行 `bootstrap.py`，把带标记的块注入当前工作区 `AGENTS.md` | 只需一次「读入口」，之后自动 |
| 手动兜底 | 复制 `snippets/project-AGENTS.md`，把 `@KB_ROOT@` 换成本机绝对路径后贴进目标仓库 | 一次性 |

注入块形态（`@KB_ROOT@` 在注入时替换为**本机**绝对路径）：

```markdown
<!-- BEGIN dsh-shared:shared-entry v<version> -->
…入口：`/Users/<user>/Documents/deepseek-harness/default-workspace`（macOS 示例）…
<!-- END dsh-shared:shared-entry -->
```

- 幂等：块内容未变不落盘；版本变化时原地替换该块。
- 边界：块外内容逐字节保留（含 BOM、CRLF）；YAML frontmatter 之后插入。
- 退出：目标含 `.dsh-no-bootstrap`，或目标是默认工作区及其子目录 → `skipped`。

## 4 平台差异（只在这一处）

| 项 | Windows | macOS |
| --- | --- | --- |
| 解释器 | `python` | `python3` |
| 本库默认位置 | `C:\Users\<user>\Documents\deepseek-harness\default-workspace` | `~/Documents/deepseek-harness/default-workspace` |
| 沙箱后端 | ACL 受限令牌 | Seatbelt |
| 注入块里的路径 | `C:\...` 反斜杠 | `/Users/...` 正斜杠 |

两者都只约束「写」，跨工作区读不受限（`E-08`）。脚本只用标准库，路径全部走 `pathlib`，两端同一份代码。

## 5 扩展：以后其他「预设信息」

不改脚本，只做两步：

1. 在 `snippets/` 下写新块的正文文件（含 `@KB_ROOT@` 占位，需要路径时）。
2. 在 `bootstrap.json` 的 `blocks` 加一条：`id`、`source`、`target`、`position`（`top` / `append`）。

下一轮 bootstrap 会把新块一并写入，旧块原地更新；`verify.py` 会检查每个 `source` 存在、`id` 唯一、模板仍含占位符。

## 6 维护契约

- 规则每族在各自文档定义一次（族与文档对照见 `settings/ids.md`）；别处只引用 ID。
- 版本号规则见 `settings/version.md`。
- 改完执行 `python tools/verify.py --update`（macOS：`python3`），再 `git diff` 复核。
- 改动 `bootstrap.py` 后 MUST 跑 `python tools/test_bootstrap.py`（15 项回归，两机通用）。
- 规则 ID 发布后不重命名——会话记录与审查意见会引用它。
- 根 `AGENTS.md` 必须指向 `VERSION`；版本以 `VERSION` 为准（脚本校验）。
- 文件内路径：优先相对工作区（如 `...`），其次绝对路径；移动目录不影响功能时，选描述最准确的形式。模板里的路径用 `@KB_ROOT@`，由 bootstrap 注入（`environment.md` 的事实描述例外）。
- 跨机同步用 git：两机各自 clone / pull；工具与注入块由各机自行生成，不跨机复制。
