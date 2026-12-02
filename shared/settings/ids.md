---
doc: ids
rev: 1
updated: 2026-12-01
applies_to: []
lang: zh
---
# ID 族

| 前缀 | 含义 | 定义处 |
| --- | --- | --- |
| `R` | 依赖 | `csharp/rules.md` |
| `N` | 命名（含魔术值） | `csharp/rules.md` |
| `X` | 撞车裁决 | `csharp/rules.md` |
| `S` | 语法 | `csharp/rules.md` |
| `C` | 注释 | `csharp/rules.md` |
| `T` | 样板 | `csharp/boilerplate.md` |
| `E` | 环境事实 | `environment.md` |
| `D` | 调查纪律 | `discipline.md` |
| `P` | 设计原则（程序） | `principles.md` |
| `V` | 版本控制 | `vcs.md` |
| `K` | 认知与置信 | `epistemics.md` |
| `L` | 语言与修辞 | `culture/language.md` |
| `G` | 生命周期（生长/枯萎/剪枝/热度/衰老） | `lifecycle.md` |
| `M` | 自知（模型行为、能力边界） | `self.md` |

- 新增族：先在此登记，再改 `shared/tools/verify.py` 的前缀表，再写规则。
- 规则废弃：直接删除（git 保留历史），ID 不复用。
