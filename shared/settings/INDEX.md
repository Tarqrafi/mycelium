---
doc: INDEX
rev: 1
updated: 2026-12-01
applies_to: []
lang: zh
---
# 工作区设置（索引）

维护性设置：ID 族表、版本号规则、文档类型定义。日常会话不读；维护本库时读。

| 文件 | 用途 |
| --- | --- |
| `ids.md` | ID 族前缀与所属文档 |
| `version.md` | 版本号规则（架构.模块.功能.修改） |
| `checks.md` | 自检目录（检查窗口、阈值、实现） |
| `publish-checks.md` | 公库发布前检查清单（私有，不发布） |
| `format-conversion.md` | Markdown → 备忘录/表格的导出约定（私有） |
| `temp-lifecycle.md` | 临时信息删除排序 D0–D7 与清理流程（私有） |
| `file-cadence.md` | 高/中/低频文件分层与拆分候选（私有） |

- 同名文件在各自路径下承担**相同职责**：`INDEX.md` 一律是索引、`AGENTS.md` 一律是入口。

`MANIFEST.lock.json` 的 `docs[].kind` 取值：`index`（索引）、`facts`（事实）、`rules`（规则）、`template`（样板）、`profile`（用户档案）、`notes`（笔记）、`reference`（参考/设置）。

## 新增文档的步骤

1. 写文件：frontmatter 的 `doc` 必须等于文件名（不含 `.md`）。
2. `shared/MANIFEST.lock.json` 的 `docs` 加一条：`path`、`kind`、`sha256`（先用 0 占位）。
3. `shared/INDEX.md` 的表里加一行（校验要求路径出现在清单中）。
4. 跑 `python3 shared/tools/verify.py --update`，再跑一次确认通过。
5. 按 `version.md` 递增 `shared/VERSION`；根 `AGENTS.md` 不写版本行，只保留指针。

