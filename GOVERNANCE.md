# 治理：如何决定「能不能进」

原则：**外人不能直接推送到主干；一切改动以 PR 形式进入，由自动闸门判定，不依赖人工逐条审核。**

## 权限模型

| 角色 | 能做什么 |
| --- | --- |
| 维护者 | 直接推送（受分支保护约束） |
| 任何人 | fork → 提 PR / MR |
| CI | 对每个 PR 跑闸门，通过则允许合并，失败则拒绝 |

分支保护（平台侧设置，非本文件）：
- 禁止直接 push 到 `main`；
- 合并前必须通过 CI（`gate`）；
- 只允许 squash merge（垃圾历史不进主干）；
- 不允许 force push。

## 自动闸门（`shared/tools/check_pr.py`）

| 规则 | 阈值 |
| --- | --- |
| 允许的扩展名 | `.md .json .py .yml .yaml .txt .gitignore` + `LICENSE` |
| 单文件大小 | ≤ 256 KB |
| 仓库总量 | ≤ 5 MB |
| 文件数 | ≤ 200 |
| 允许的顶层路径 | `AGENTS.md README.md LICENSE GOVERNANCE.md shared/ .github/ .gitee/ .gitignore` |
| 规则一致性 | `verify.py` 必须通过 |
| 接入工具 | `test_bootstrap.py` 必须通过 |

## 两种公开程度

| 模式 | 说明 | 人工成本 |
| --- | --- | --- |
| A. 公开只读 + PR（推荐） | 外人只能 fork 提 PR；CI 自动判定；通过即合并 | 只定规则，不审内容 |
| B. 公开只读 + 无 PR | 只接受 issue/邮件提案，维护者 cherry-pick | 每次提案要人看 |
| C. 私有开发 + 定期发布 | 公开库只放 release 快照 | 只在发布时决定一次 |

## 残余风险

- 格式合法但内容无意义的「语义垃圾」：由维护者或 agent 在合并前看 diff 摘要；
- 大量小文件：由文件数与总量上限挡住；
- 恶意内容：由平台举报与许可证条款兜底。

## 合并回私有库

公开库接受的 PR 不自动进入私有库；私有库按需 cherry-pick，保持「公开 = 发布镜
像 + 贡献入口」的定位。

## 版本与标签

- 本库版本**独立**于任何私有库，按 `shared/settings/version.md` 的规则递增；
- 版本以 git tag（如 `v1.1.0.0`）标记，tag 名与 `MANIFEST.version` 一致；
- 引用其他库时注明「库名 + 版本」。

