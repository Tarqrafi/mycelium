---
doc: tool-portability
rev: 1
updated: 2026-12-12
applies_to: [E-14, E-25, G-29]
lang: zh
---
# 工具跨平台（Windows 实测）

来源：`share/win-tool-portability-001.md`（Windows 开发机，2026-12-12，commit `8aaf36b`）。
适用范围：`tools/` 的实现方式；不约束规则内容与文档结构。

## S1 子进程显式 UTF-8

`subprocess` 带 `text=True` 时，必须同时给：

```python
encoding="utf-8", errors="replace"
```

反例：只写 `text=True`。macOS 可能过，Windows 会按 GBK 解码中文 `git log`，直接 `UnicodeDecodeError`。

## S2 不依赖 POSIX 管道

- 不在工具里用 `grep` / `python3` / `node` / `2>/dev/null` 串联；
- 统计/解析用 Python；
- 外部命令用 argv 列表，不用 `shell=True`；
- 确需平台命令时先 `shutil.which` 检测，缺失则降级并提示。

## S3 平台能力缺失时降级

依赖平台工具（macOS `textutil`、Linux 通知等）时：

- 缺失就跳过该产物并提示；
- 不抛未处理异常；
- 例：`md_to_notes.py` 在 Windows 只写 `.enex`，跳过 `.rtf` 并说明。

## 边界

- 平台事实看 `environment.md`；工具写法看本文件；
- 新增工具按三条自检；不要求旧工具立即全改。
