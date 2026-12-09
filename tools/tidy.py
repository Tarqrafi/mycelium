"""知识整理的机械检查：缺漏、冲突、不明、孤立。

用法：python3 tools/tidy.py [--verbose]
只报告，不改文件；由 agent 判断后执行具体的「生长」动作。
"""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT


def load_manifest():
    m = json.loads((SHARED / "MANIFEST.json").read_text(encoding="utf-8"))
    lock = json.loads((SHARED / "MANIFEST.lock.json").read_text(encoding="utf-8"))
    m["docs"] = lock.get("docs", [])
    return m


def md_files():
    out = []
    meta = {"AGENTS.md", "README.md", "README.en.md", "BASELINE.md",
            "CONTRIBUTING.md", "GOVERNANCE.md", "SECURITY.md", "LICENSE", "backlog.md"}
    for p in SHARED.glob("*.md"):
        if p.name not in meta:
            out.append(p)
    for d in ("settings", "culture", "decisions", "csharp", "snippets"):
        out += list((SHARED / d).rglob("*.md"))
    return sorted(out)


def rel_posix(p: Path) -> str:
    """清单与 INDEX 用 `/`；Windows 上 str(relative_to) 给 `\\`，必须统一（E-09）。"""
    return p.relative_to(SHARED).as_posix()


def check_coverage(manifest, verbose):
    """缺漏：文档在 MANIFEST 与磁盘之间不一致；INDEX 未列。"""
    out = []
    disk = {rel_posix(p) for p in md_files() if not rel_posix(p).startswith("snippets/")}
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
    for p in md_files():
        for line in p.read_text(encoding="utf-8").splitlines():
            m = pat.match(line)
            if m:
                defs[m.group(1)].append(rel_posix(p))
    return [("冲突", f"{rid} 在 {sorted(set(fs))} 重复定义") for rid, fs in defs.items() if len(set(fs)) > 1]


def check_criteria(verbose):
    """不明：规则行判据缺失或过短。"""
    out = []
    pat = re.compile(r"^\|\s*`([A-Z]{1,2}-\d{2})`\s*\|(.*)$")
    for p in md_files():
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
    docs = {p.name for p in md_files()}
    texts = {p: p.read_text(encoding="utf-8") for p in md_files()}
    out = []
    for name in sorted(docs):
        if name in ("INDEX.md", "MANIFEST.json", "MANIFEST.lock.json"):
            continue
        refs = [p.name for p, t in texts.items() if p.name != name and name in t]
        if not refs:
            out.append(("孤立", f"{name} 未被其他文档引用"))
    return out


def check_stale(verbose):
    """间歇机制：单次不触发可接受，连续过久无证据则提醒（K-48）。"""
    import datetime, json as _json
    out = []
    # 预测：7 天无新增
    pf = ROOT / "local" / "logs" / "predict" / "predictions.jsonl"
    if pf.exists():
        rows = [_json.loads(l) for l in pf.read_text(encoding="utf-8").splitlines() if l.strip()]
        if rows:
            last = datetime.date.fromisoformat(rows[-1]["time"][:10])
            if (datetime.date.today() - last).days > 7:
                out.append(("机制", f"预测已 {last} 起无新增（>7 天）"))
    # 复盘：最近 30 条记录无「复盘」
    notes_path = SHARED / "notes.md"
    if not notes_path.exists():
        return out
    notes = notes_path.read_text(encoding="utf-8")
    entries = re.split(r"^### ", notes, flags=re.M)[1:]
    if len(entries) >= 10 and not any("复盘" in e for e in entries[-30:]):
        out.append(("机制", "最近 30 条记录无复盘（M-49）"))
    # 淘汰：最近 40 条记录无「淘汰 / 并入 / 删除」
    if len(entries) >= 10 and not any(any(k in e for k in ("淘汰", "并入", "删除")) for e in entries[-40:]):
        out.append(("机制", "最近 40 条记录无淘汰 / 合并（G-02）"))
    return out


def check_processes(verbose):
    """过程自检：温习 / 生长 / 开花 等不稳定过程，超期无记录则提醒（G-25）。"""
    import datetime, json as _json
    f = ROOT / "local" / "processes.json"
    if not f.exists():
        return []
    procs = _json.loads(f.read_text(encoding="utf-8"))
    notes_path = SHARED / "notes.md"
    if not notes_path.exists():
        return []
    notes = notes_path.read_text(encoding="utf-8")
    entries = re.split(r"^### ", notes, flags=re.M)[1:]
    out = []
    today = datetime.date.today()
    for p in procs:
        last = None
        for e in entries:
            head = e.splitlines()[0] if e.splitlines() else ""
            m = re.match(r"(\d{4}-\d{2}-\d{2})", head)
            if not m:
                continue
            d = datetime.date.fromisoformat(m.group(1))
            if any(k in e for k in p["keywords"]):
                if last is None or d > last:
                    last = d
        if last is None:
            out.append(("过程", f"{p['name']} 从无记录（{p['status']}）"))
        elif (today - last).days > p["max_age_days"]:
            out.append(("过程", f"{p['name']} 已 {last} 起未记录（>{p['max_age_days']} 天）"))
    return out


def check_health(verbose):
    """基础健康：心跳新鲜度、快照新鲜度、关键空间存在（G-26）。公库无 local/ 时跳过。"""
    if not (ROOT / "local").exists():
        return []
    import datetime, json as _json
    out = []
    hb = ROOT / "local" / "heartbeat" / "state.json"
    if not hb.exists():
        out.append(("健康", "心跳状态文件缺失（local/heartbeat/state.json）"))
    else:
        d = _json.loads(hb.read_text(encoding="utf-8"))
        last = d.get("last_run")
        if last:
            dt = datetime.date.fromisoformat(str(last)[:10])
            if (datetime.date.today() - dt).days > 2:
                out.append(("健康", f"心跳已 {dt} 起未运行（>2 天），可能 DSH 未开或任务失效"))
    snaps = sorted((ROOT / "local" / "snapshots").glob("state-*.json"))
    if not snaps:
        out.append(("健康", "没有任何状态快照（local/snapshots/）"))
    else:
        m = re.match(r"state-(\d{4}-\d{2}-\d{2})", snaps[-1].name)
        dt = datetime.date.fromisoformat(m.group(1)) if m else None
        if dt and (datetime.date.today() - dt).days > 14:
            out.append(("健康", f"最近快照 {dt}（>14 天），建议重新冻结"))
    required = ["local/heartbeat/from-main.md", "local/logs/dream/log.jsonl",
                "local/logs/predict/predictions.jsonl", "local/mechanisms.jsonl",
                "local/environment.md", "local/cache/README.md"]
    for rel in required:
        if not (ROOT / rel).exists():
            out.append(("健康", f"关键空间缺失：{rel}"))
    return out


def check_probation(verbose):
    """新机制试用期：到期或超过复核条数则提醒评估（G-25）。"""
    import datetime, json as _json
    f = ROOT / "local" / "mechanisms.jsonl"
    if not f.exists():
        return []
    rows = [_json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for r in rows:
        if r.get("status") != "probation":
            continue
        due = r.get("review_due")
        if due and datetime.date.today() >= datetime.date.fromisoformat(due):
            out.append(("机制", f"{r['id']} 试用到期（{due}），需评估保留 / 调整 / 淘汰"))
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
    """M-37/G-18：约一天一次；无日志则按 notes 条目数。"""
    import datetime
    log = ROOT / "local" / "logs" / "dream" / "log.jsonl"
    if log.exists():
        rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
        if rows:
            last = rows[-1].get("date", "")
            try:
                last_d = datetime.date.fromisoformat(str(last)[:10])
                days = (datetime.date.today() - last_d).days
                if days >= 1:
                    return [("做梦", f"距上次做梦 {days} 天（约 1 天 1 次，G-18）")]
                return []
            except Exception:
                pass
    notes_path = SHARED / "notes.md"
    if not notes_path.exists():
        return []
    notes = notes_path.read_text(encoding="utf-8")
    n = len(re.findall(r"^### ", notes, re.M))
    if n >= 30:
        return [("做梦", f"笔记已 {n} 条，按 G-18 该做梦")]
    return []


def check_learning(verbose=False):
    """可选：跑学习进程检查（G-33）。公库无该工具时跳过。"""
    tool = ROOT / "tools" / "learning_check.py"
    if not tool.exists():
        return []
    r = subprocess.run([sys.executable, str(tool), "--strict"], capture_output=True, text=True)
    if r.returncode != 0:
        if verbose:
            print(r.stdout.strip())
        return [("学习", "学习进程有滞留；运行 tools/learning_check.py 查看")]
    return []


def check_tmp(verbose):
    """M-90/M-91：tmp 文件须有标记；≥3 天提示确认任务完成后再清理。"""
    import time
    tmp = ROOT / "tmp"
    if not tmp.exists():
        return []
    out = []
    now = time.time()
    for f in sorted(tmp.rglob("*")):
        if not f.is_file() or any(part.startswith(".") for part in f.parts):
            continue
        rel = f.relative_to(ROOT)
        try:
            head = f.read_text(encoding="utf-8", errors="ignore")[:4096]
        except Exception:
            head = ""
        has_task = bool(re.search(r"(?m)^task:\s*\S", head))
        age = (now - f.stat().st_mtime) / 86400
        if not has_task:
            out.append(("临时区", f"{rel} 无 task 标记；补标记或按 temp-lifecycle 处理"))
        elif age >= 3:
            out.append(("临时区", f"{rel} 已 {age:.1f} 天；确认任务完成后再清理（≥300 轮同查）"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--learning", action="store_true")
    a = ap.parse_args()
    m = load_manifest()
    problems = []
    problems += check_coverage(m, a.verbose)
    problems += check_duplicates()
    problems += check_criteria(a.verbose)
    problems += check_orphans(a.verbose)
    problems += check_dreams(a.verbose)
    problems += check_selfcheck(a.verbose)
    problems += check_probation(a.verbose)
    problems += check_health(a.verbose)
    problems += check_processes(a.verbose)
    problems += check_stale(a.verbose)
    if a.learning:
        problems += check_learning(a.verbose)
    problems += check_tmp(a.verbose)
    if not problems:
        print("整理检查：无问题")
        return 0
    groups = defaultdict(list)
    for kind, msg in problems:
        groups[kind].append(msg)
    order = ["缺漏", "冲突", "不明", "孤立", "做梦", "自省"]
    kinds = [k for k in order if groups.get(k)] + [k for k in groups if k not in order]
    for kind in kinds:
        print(f"## {kind}")
        for msg in groups[kind]:
            print("  -", msg)
    print(f"\n合计 {len(problems)} 项")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
