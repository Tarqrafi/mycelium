---
doc: PUBLICATION
rev: 1
updated: 2026-12-12
applies_to: []
lang: zh
---
# 公开与现有技术记录

本文件记录本仓库的公开时间线，用于**防御性公开/现有技术**参考；不是法律意见，也不构成专利许可。

## 基本信息

- 仓库：`Tarqrafi/mycelium`
- 维护者：`Tarqrafi`
- 首次公开：2026-12-02，commit `533697b`
- 当前公开版本：见 `VERSION`
- 许可：文档 CC BY-SA 4.0；代码 MIT（见 `LICENSE`）

## 公开范围

- 根目录规则、`settings/`、`culture/` 文档；
- `tools/` 下的公开工具；
- 本仓库的提交历史、tag、`MANIFEST.lock.json` 中的哈希。

## 防御性公开声明

本仓库内容在对应 commit/tag 日期起公开。公开的文档、结构、算法与代码可作为**现有技术/公开在先**的证据；具体法律效果由适用法域和主管机关判断。

- 公开不等于放弃著作权；
- 公开不等于授予专利许可；
- 不保证第三方不会申请改进型专利；
- 需要法律意见时请咨询专业律师。

## 核验方式

```bash
git log --reverse --format='%H %ad %s' --date=iso
git tag --list
git show <tag>:MANIFEST.lock.json
```

`MANIFEST.lock.json` 记录受管文档的 SHA-256；公开历史不可变 tag 用于固定发布点。
