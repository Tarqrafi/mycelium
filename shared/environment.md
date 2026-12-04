---
doc: environment
rev: 2
updated: 2026-11-27
applies_to: []
lang: zh
---
# 环境事实与操作含义

> 本文件是**示例环境**：路径、机器数、网络设置请按你的实际情况替换；规则本身可保留。

每条是「事实 → 对产出的约束」。右列才是执行时要用的部分。

| ID | 事实 | 操作含义（约束） |
| --- | --- | --- |
| E-01 | 主机 A：macOS + Safari；DeepSeek 网页以「添加到程序坞」的独立 App 运行，关 Safari 不影响，长时间不活跃可能被服务端回收会话 | 长任务 MUST 分步落盘，不把关键状态只留在单次会话记忆里 |
| E-02 | 主机 B：Windows 11 + Edge | 在 Windows 主机上：命令给 PowerShell 语法、路径用 `C:\...`、NEVER 假设 bash 或 `~`、`/tmp` |
| E-03 | 主要开发工具：VS Code；本工作区不再维护 VS Code agent 文件（`.github/agents/` 已清空） | 若再生成这类文件，按根 `AGENTS.md` 的「目录」表落位：需共享 → `projects/<项目>/`，否则 `tmp/` |
| E-04 | 版本管理：Git | 提交由用户决定。例外（agent 可自行 commit / push 并报告）：① 非全局、非定义、对工程无实际影响的信息；② 冲突可明确判断处理方式时；③ **无危操作**——波及范围很小、不破坏文件、不影响外部工作区、无文件管理或表述歧义。commit message MUST 写清「改了什么、为什么」；NEVER 用纯编号、纯信息码或单字标题。历史交给 git，不另建 CHANGELOG |
| E-05 | 本库在两台机器各有一份 git 工作副本，都在 DSH 默认工作区里：默认工作区 = `<本机 Documents>/deepseek-harness/default-workspace`（安装后由 DSH 按本机 Documents 位置生成），即 Windows `%USERPROFILE%\Documents\deepseek-harness\default-workspace\shared`、macOS `~/Documents/deepseek-harness/default-workspace/shared` | 文件内 NEVER 硬编码绝对路径：模板用 `@KB_ROOT@`，由 bootstrap 注入时替换为**本机**绝对路径；跨机 NEVER 复制注入块 |
| E-06 | 用户平时只做版本管理，极少手改内容；内容维护由 agent 承担 | 手改后 MUST 跑 `verify.py --update`；规则只维护一份，禁止复制 |
| E-07 | 文本编码：UTF-8 无 BOM、LF 换行 | 写入 MUST 保持；NEVER 引入 BOM 或 CRLF（bootstrap 仅在目标文件本身是 CRLF 时随其保留） |
| E-08 | 沙箱只约束「写」：Windows 用 ACL 受限令牌，macOS 用 Seatbelt | 跨工作区**读**不受限（试验区例外，见 `G-10`）；写别的工作区需额外可写根，或直接在那个工作区开会话 |
| E-09 | Python 解释器：Windows 用 `python`，macOS 用 `python3` | 文档中的命令 MUST 同时给出两种；脚本 MUST 只用标准库，不要求 pip 安装 |
| E-10 | 跨机同步靠 git（两机各自 clone / pull） | 路径差异只允许出现在「注入块」里（按机器生成）；其余文件 MUST 保持机器无关 |
| E-11 | 默认工作区（本目录）即共享区：`.gitignore` 未列出的文件默认跨机共享；临时文件只放根 `tmp/`（已忽略） | 临时文件 MUST 落 `tmp/`；NEVER 在共享区根或 `shared/` 留临时文件；`tmp/` 不入 git，缺失时自行创建。试验区的临时物见 `G-06` / `G-10` |
| E-12 | 首选同步路径：remote URL 内嵌凭据（`https://<user>:<token>@gitee.com/...`），git 不调用凭据助手；Windows 沙箱内 `fetch` / `push` 直接可用（实测退出码 0） | 有令牌时 NEVER 提权；令牌明文在 `.git/config`：NEVER 打印 URL 或 `git remote -v`，只报退出码与分叉数 |
| E-13 | 备选同步路径（尚无令牌，或 URL 被改回无凭据）：认证走凭据助手，而 Windows 沙箱禁止管道，助手无法启动 | 静默 fetch 失败 → 提权一次（命令级审批）→ 仍失败/被拒 → 降级「新鲜度未验证」；修改 `shared/` 前仍失败 → 拒绝写。恢复首选：`git remote set-url` 写回带令牌的 URL |
| E-14 | 环境信息强相关于硬件：每台设备有且只有一份，源头是本工作区的 `shared/environment.md`；本机差异写 `local/environment.md`（忽略） | 其他工作区只写与本机源的差异；NEVER 复制整份环境信息到别处（`P-01`） |
| E-21 | 公库拉取后的安全检验：先做常规病毒 / 恶意代码扫描（不赘述），再跑 `tools/audit_public.py`——① 未知提交者标出并要求审查 diff；② 危险模式（`eval`、`exec`、`rm -rf /`、`curl|sh`、base64 载荷）命中的逐个确认；③ 逻辑审查按 `K-21`。不可信提交排除；必要时在 `mirror/` 内自维护分支，不直接并入主线 | 拉取后不检验就用 → 违反；把「能运行」当「可信」→ 违反 |公库克隆在管理工作区**内部**（如 `mirror/`）或**外部同级目录**，不把工作区本身当公库；采用公库后在其外建私库（含 `user.md`、`notes.md`、`decisions/` 等），公私分离；公库的拉取 / 提交 / 推送与私库同一套机制（fetch → ff-only → 提交 → 推送），若公库已在工作区内，就以该位置为管理位置 | 把工作区根当公库 → 违反；公私混放（个人资料进公库）→ 违反 |
| E-19 | 网络安全：**不访问不安全网站**（钓鱼、破解、可疑下载、来路不明的脚本站），不下载 / 运行未核实文件；需要引用时只读文本或用 API，不执行页面脚本；可疑链接先看域名与证书，再决定是否用 curl 取文本 | 打开可疑站点、下载并运行其文件 → 违反；把「只是看看」当无风险 → 违反 |
| E-18 | 定时任务依赖宿主：Schedule 是宿主级任务，DSH 进程退出后定时器停止，不后台执行；重新运行时只补最近一次错过的发生。关闭窗口 ≠ 退出（macOS ⌘Q 才退出） | 把「任务已建」当「一定会跑」→ 违反；关机期间期待补跑全部 → 违反 |
| E-17 | 本机工作区根 `~/Documents/deepseek-harness`：该目录及其子目录**可随时读取**（只读，不修改）；用户在这台机器上只会在此处创建工作区 | 修改该目录下非本工作区的内容 → 违反；把可读当可写 → 违反 |
| E-16 | 网络访问：非计费网络（有线 / WiFi）下可自行判断是否查网，不必先问；**搜索是默认允许的**，不是每次都要请示。Clash 代理按流量计费、用户通常不开；需要走代理或大流量抓取时先说明，失败按 `E-13` 降级 | 在计量网络下大量抓取 → 违反；有免费网络仍反复询问是否可查 → 违反 |

## 网络（两台机器一致）

- 有线 / WiFi：不按流量计费，agent 可自行查网。
- Clash 代理：按流量计费，用户一般不开；需要代理或大流量时先说明。
- 两台机器均为示例设置。
- `web_search` 工具可用但质量差：中文查询常无结果，英文查询易被拆词匹配（如 `Monty Hall` 命中词典里的 `Monty`）。需要引用时用 `curl` 抓原文；国际站点直连不通，需代理。
