# mycelium — 共享规则库（公开种子）

> 名字取「菌丝体」：没有中心、可以蔓延、断点能再长——规则被分叉、合并、继续生长的方式，和它很像。

一套按主题分层、可被 agent 读取并执行的规则库。它不是文档集合，而是**可被继承的行为约定**。

## 这是什么

- 入口：`AGENTS.md`（协议 + 指针）
- 清单：`shared/INDEX.md`
- 规则族：`E` 环境、`P` 设计、`K` 认知、`D` 调查、`G` 生命周期、`M` 自知、`L` 语言
- 工具：`shared/tools/verify.py`（一致性校验）、`bootstrap.py`（接入新工作区）

## 怎么用

1. 把本仓库放在任意位置；
2. 在你的项目 `AGENTS.md` 里指向本仓库的 `AGENTS.md`，或运行 `bootstrap.py`；
3. 你的 agent 会按 `shared/INDEX.md` 选择读取，不需要每轮读完全部。

## 怎么参与

- **Fork**：得到一份可独立演化的副本；
- **改**：遵守 `shared/settings/version.md` 的版本规则；
- **校验**：`python3 shared/tools/verify.py`；
- **合并回来**：提 PR / 把 diff 给我。

## 约定

- 文本（规则、文档）：CC BY-SA 4.0；
- 代码（`shared/tools/`）：MIT；
- 派生版本请注明来源与版本号，不要冒充本库的「官方版本」。

## 未包含

个人资料、本机环境、试验记录与决策日志不在本仓库；它们属于私有库。
