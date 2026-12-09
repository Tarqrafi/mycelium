"""学习进程检查：找“信息生长流程”里的滞留点。

五类：
1 计划/留空但未采集
2 采集未处理/分析
3 处理未存放
4 存放未使用
5 使用后未删除

用法：python3 tools/learning_check.py [--strict]
只报告，不删除。
"""
import argparse
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes.md"
MARKERS = re.compile(r"(待搜集|待收集|待处理|待分析|待落盘|TODO)")


def rel(p):
    try:
        return p.relative_to(ROOT).as_posix()
    except Exception:
        return p


def files(d):
    if not d.exists():
        return []
    skip = {".DS_Store", "INDEX.md"}
    return [p for p in d.rglob("*")
            if p.is_file() and ".git" not in p.parts and p.name not in skip]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    issues = []

    # 2 采集未处理：inbox 里有文件
    inbox = files(ROOT / "$inbox")
    if inbox:
        issues.append(("采集未处理", inbox))

    # 3/5 处理未存放、使用后未删除：tmp / lab / 项目 scratch
    temp = files(ROOT / "tmp") + files(ROOT / "lab")
    for p in (ROOT / "projects").glob("*/.scratch"):
        temp += files(p)
    old = [p for p in temp if time.time() - p.stat().st_mtime > 30 * 86400]
    if temp:
        issues.append(("处理未存放/未清理", temp))
    if old:
        issues.append(("使用后未删除(>30天)", old))

    # 1 计划未采集：notes 里的待办标记
    if NOTES.exists():
        hits = [ln.strip() for ln in NOTES.read_text(encoding="utf-8").splitlines() if MARKERS.search(ln)]
        if hits:
            issues.append(("计划/留空未采集", [Path("notes.md")], len(hits)))

    # 4 存放未使用：粗略看最近笔记是否引用新文档
    # 这里只做提示：文档数 vs 最近笔记提及数
    docs = list(ROOT.rglob("*.md"))
    recent = ""
    if NOTES.exists():
        recent = "\n".join(NOTES.read_text(encoding="utf-8").splitlines()[-300:])
    cutoff = time.time() - 30 * 86400
    unused = [d for d in docs
              if d.name not in recent and d.name not in ("INDEX.md", "notes.md")
              and d.stat().st_mtime > cutoff]
    if a.strict and len(unused) > 10:
        issues.append(("可能存放未使用", unused[:20]))

    if not issues:
        print("学习进程检查：无明显滞留")
        return 0
    for item in issues:
        name, paths = item[0], item[1]
        extra = f"（{item[2]} 处标记）" if len(item) > 2 else ""
        print(f"\n[{name}] {len(paths)} 个{extra}")
        for p in paths[:5]:
            print("  -", rel(p))
    print("\n提示：只报告，不删除；按 G-30 审查后再处理。")
    return 1 if a.strict else 0


if __name__ == "__main__":
    raise SystemExit(main())
