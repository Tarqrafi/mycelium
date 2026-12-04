"""知识整理的机械检查：缺漏、冲突、不明、孤立。

用法：python3 shared/tools/tidy.py [--verbose]
只报告，不改文件；由 agent 判断后执行具体的「生长」动作。
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SHARED = ROOT / "shared"


def load_manifest():
    return json.loads((SHARED / "MANIFEST.json").read_text(encoding="utf-8"))


def md_files():
    return sorted(p for p in SHARED.rglob("*.md") if p.name != "INDEX.md" or p.parent == SHARED)


def check_coverage(manifest, verbose):
    """缺漏：文档在 MANIFEST 与磁盘之间不一致；INDEX 未列。"""
    out = []
    disk = {str(p.relative_to(SHARED)) for p in SHARED.rglob("*.md") if not str(p.relative_to(SHARED)).startswith("snippets/")}
    man = {d["path"] for d in manifest["docs"]}
    for p in sorted(man - disk):
        out.append(("缺漏", f"MANIFEST 有但磁盘缺: {p}"))
    for p in sorted(disk - man):
        out.append(("缺漏", f"磁盘有但 MANIFEST 缺: {p}"))
    idx = (SHARED / "INDEX.md").read_text(encoding="utf-8")
    for p in sorted(disk):
        if p not in idx and verbose:
            out.append(("缺漏", f"INDEX 未列: {p}"))
    return out


def check_duplicates():
    """冲突：同一 ID 在多处定义。"""
    defs = defaultdict(list)
    pat = re.compile(r"^\|\s*`([A-Z]{1,2}-\d{2})`\s*\|")
    for p in SHARED.rglob("*.md"):
        for line in p.read_text(encoding="utf-8").splitlines():
            m = pat.match(line)
            if m:
                defs[m.group(1)].append(str(p.relative_to(SHARED)))
    return [("冲突", f"{rid} 在 {sorted(set(fs))} 重复定义") for rid, fs in defs.items() if len(set(fs)) > 1]


def check_criteria(verbose):
    """不明：规则行判据缺失或过短。"""
    out = []
    pat = re.compile(r"^\|\s*`([A-Z]{1,2}-\d{2})`\s*\|(.*)$")
    for p in SHARED.rglob("*.md"):
        for line in p.read_text(encoding="utf-8").splitlines():
            m = pat.match(line)
            if not m:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4:
                out.append(("不明", f"{m.group(1)} 缺判据列（{p.name}）"))
            elif len(cells[-1]) < 8:
                out.append(("不明", f"{m.group(1)} 判据过短（{p.name}）"))
    return out


def check_orphans(verbose):
    """孤立：文档除 INDEX/MANIFEST/自身外无人引用。"""
    docs = {p.name for p in SHARED.rglob("*.md")}
    texts = {p: p.read_text(encoding="utf-8") for p in SHARED.rglob("*.md")}
    out = []
    for name in sorted(docs):
        if name in ("INDEX.md", "MANIFEST.json"):
            continue
        refs = [p.name for p, t in texts.items() if p.name != name and name in t]
        if not refs:
            out.append(("孤立", f"{name} 未被其他文档引用"))
    return out


def check_selfcheck(verbose):
    """M-04：最近 15 条记录里没有「自省」→ 提醒做一次自省。"""
    notes_path = SHARED / "notes.md"
    if not notes_path.exists():
        return []
    notes = notes_path.read_text(encoding="utf-8")
    entries = re.split(r"^### ", notes, flags=re.M)[1:]
    if len(entries) < 5:
        return []
    recent = entries[-15:]
    if not any("自省" in e for e in recent):
        return [("自省", f"最近 {len(recent)} 条记录里没有自省，按 M-04 该做一次")]
    return []


def check_dreams(verbose):
    """M-37/G-18：按会话数判断是否该做梦；无日志则退回 notes 计数。"""
    import os
    log = ROOT / "local" / "dream-log.jsonl"
    if log.exists():
        rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
        if rows and "session_total" in rows[-1]:
            slug = "--" + str(ROOT).lstrip(os.sep).replace(os.sep, "-") + "--"
            d = Path.home() / ".dsh" / "sessions" / slug
            total = sum(1 for x in d.iterdir() if x.is_dir() and x.name.startswith("session-")) if d.exists() else 0
            since = total - int(rows[-1]["session_total"])
            interval = int(rows[-1].get("interval", 3))
            if since >= interval:
                return [("做梦", f"距上次做梦已 {since} 次会话（间隔 {interval}），按 G-18 该做梦")]
            return []
    notes_path = SHARED / "notes.md"
    if not notes_path.exists():
        return []
    notes = notes_path.read_text(encoding="utf-8")
    dated = re.findall(r"^### (\d{4}-\d{2}-\d{2})", notes, re.M)
    dreams = re.findall(r"^### (\d{4}-\d{2}-\d{2})[^\n]*梦", notes, re.M)
    if not dated:
        return []
    last_dream = max(dreams) if dreams else None
    recent = [d for d in dated if last_dream is None or d > last_dream]
    if len(recent) >= 3:
        return [("做梦", f"距上次做梦（{last_dream or '无'}）已有 {len(recent)} 条整理记录，按 M-37 该做梦")]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    m = load_manifest()
    problems = []
    problems += check_coverage(m, a.verbose)
    problems += check_duplicates()
    problems += check_criteria(a.verbose)
    problems += check_orphans(a.verbose)
    problems += check_dreams(a.verbose)
    problems += check_selfcheck(a.verbose)
    if not problems:
        print("整理检查：无问题")
        return 0
    groups = defaultdict(list)
    for kind, msg in problems:
        groups[kind].append(msg)
    for kind in ("缺漏", "冲突", "不明", "孤立"):
        if groups.get(kind):
            print(f"## {kind}")
            for msg in groups[kind]:
                print("  -", msg)
    print(f"\n合计 {len(problems)} 项")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
