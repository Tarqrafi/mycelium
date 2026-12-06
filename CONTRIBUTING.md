# 贡献指南

## 提交前

1. **版本递增**：按 `shared/settings/version.md` 的四段规则改 `AGENTS.md` 与 `shared/MANIFEST.json`；
2. **本地跑闸门**：

   ```bash
   python3 shared/tools/check_pr.py
   python3 shared/tools/verify.py
   python3 shared/tools/test_bootstrap.py
   python3 shared/tools/scan_secrets.py
   ```

3. **不要提交**：个人数据、绝对路径、令牌、私库内容（`user.md`、`notes.md`、`decisions/`、`local/`）。

## 提交信息

格式：

```
type: 一句话说明改了什么

为什么改；影响哪些规则 / 文件。
```

`type` 取值：

| type | 用于 |
| --- | --- |
| `feat` | 新增规则 / 工具能力 |
| `fix` | 修错、修冲突 |
| `docs` | 文档措辞、补充说明 |
| `refactor` | 结构调整，行为不变 |
| `test` | 测试 |
| `chore` | 杂项（版本号、模板） |

禁止：纯编号、纯信息码、单字标题（`E-04`）。

## 版本怎么加

| 改动 | 段 |
| --- | --- |
| 新增 / 删除文档、子目录 | **模块** +1，其后归零 |
| 规则增删、规则含义变化、工具行为变化 | **功能** +1，修改归零 |
| 措辞、注释、格式 | **修改** +1 |
| 混合提交 | 取最高一段 +1，其余归零 |

详见 `shared/settings/version.md`。**公开库与私有库各自独立编号**，不复制对方版本。

## 完整本地流程（自检清单）

在 fork / 克隆里跑通：

```bash
# 1. 同步
git fetch upstream && git checkout main && git merge upstream/main

# 2. 改内容

# 3. 版本递增（AGENTS.md 与 shared/MANIFEST.json）
#    新增/删除文档 → 模块段；规则增删/含义变化 → 功能段；措辞 → 修改段

# 4. 重算哈希并校验
python3 shared/tools/verify.py --update
python3 shared/tools/verify.py
python3 shared/tools/check_pr.py
python3 shared/tools/test_bootstrap.py
python3 shared/tools/scan_secrets.py

# 5. 提交
git add -A
git commit -m "docs: 说明改了什么、为什么"
git push origin <branch>
```

然后在 GitHub 开 PR → `gate` → 维护者合并。

### 角色边界

| 动作 | 谁 |
| --- | --- |
| 改内容、跑自检、推分支 | 任何人（fork） |
| 合并到上游 `main` | 有写权限者 / 维护者 |
| 打 tag、发 Release | 维护者（发布点） |

> 新增文档还要在 `MANIFEST.docs` 与 `INDEX.md` 登记；见 `shared/settings/INDEX.md`。

## 多拉少推

公库的更新节奏：**多拉、少推**。

| 做 | 不做 |
| --- | --- |
| 操作前 `git fetch upstream` + `merge` | 攒着不拉直接改 |
| 把改动合成一次有意义的提交 | 每个小改动都推一次 |
| 发布点才打 tag | 频繁打 tag |
| 安全 / 紧急修复可单独推 | 把公库当草稿本 |

理由：减少冲突、减少碎片提交与通知噪音。

## 定位：公库以表意为主

本库是**说明与意图**，不是强制脚本：

- 规则说明「为什么」与「边界」，具体步骤可按自己的项目调整；
- 示例与流程仅供参考，不必逐字照做（避免削足适履）；
- 私库 / 项目可以有自己的具体流程，只要不违背 `MUST` / `NEVER`。

## 无有效变更不发布

若一次同步后公库内容没有实际变化（空提交、纯空白、只改了私有文件）：

- 不升版本；
- 不打 tag；
- 不发 Release；
- 不推公库。

用 `publish_seed.py --dry-run` 先看变更列表；为空就停。

## Fork + PR（默认路径，无需权限）

不需要成为协作者，也不需要我们的 key：

```bash
# 1. 在 GitHub 点 Fork（得到自己的副本）
# 2. 克隆自己的 fork
git clone git@github.com:<your-name>/mycelium.git
cd mycelium

# 3. 建分支、改、提交
git checkout -b docs/fix-typo
git add .
git commit -m "docs: 修正某条规则措辞"
git push origin docs/fix-typo
```

4. 在 GitHub 开 PR：`<your-name>:docs/fix-typo` → `Tarqrafi/mycelium:main`；
5. CI `gate` 通过（`check_pr` / `verify` / `test_bootstrap` / `scan_secrets`）；
6. 维护者看 diff、合并（squash）。

## 同步上游（可选）

```bash
git remote add upstream https://github.com/Tarqrafi/mycelium.git
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```

## 版本与发布

### 版本号

四段：`架构.模块.功能.修改`，详见 `shared/settings/version.md`。

| 改动 | 段 |
| --- | --- |
| 新增 / 删除文档 | 模块 +1 |
| 规则增删 / 含义变化 | 功能 +1 |
| 措辞 / 格式 | 修改 +1 |

### 版本 / tag / Release

- **tag 每个版本都打**：版本号 = tag 名（`v<version>`）；
- **Release 只在本质改变时发**：① 自检或防御机制；② 更新 / 同步流程；③ 仓库整体结构；
- Release 的用途是「初次查看的入口」或「大版本升级」；普通内容增补只升版本、打 tag，不发 Release。

### 发布点

1. `AGENTS.md` 版本 = `shared/MANIFEST.json` 的 `version`；
2. 打 annotated tag：`git tag -a v<version> -m "..."`；
3. 推送：`git push origin v<version>`；
4. 确认远端：`git ls-remote --tags origin`；
5. 建 Release（可后补，但 tag 必须先有）；

公开库与私有库**各自独立编号**，不互相复制版本。

## 维护者路径

长期协作者可由维护者加为 Collaborator（Write）：可直接推 `contrib/*` 分支，但 `main` 仍受保护、仍走 PR。

分支保护：禁止直推、禁止强推、禁止删除；规则见 `GOVERNANCE.md`。

## 隐私与安全

- 不在 issue / PR / 提交里放个人数据或密钥；
- 发现密钥或漏洞：走 `SECURITY.md` 的私密渠道，不要公开细节；
- 提交前可用 `scan_secrets.py` 自检。
