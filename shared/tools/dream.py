"""做梦记录与间隔调节（M-37 / G-18）。

间隔以「天」为主，约 1 天 1 次，范围 0.5–2 天：有收获缩短；连续两次无收获延长。轮数参考 30–60/天。
会话总数取自 ~/.dsh/sessions/<workspace-slug>/ 的会话目录数。
用法：
  python3 shared/tools/dream.py --record --harvest yes --candidates 3 --note "..."
  python3 shared/tools/dream.py --status
"""
import argparse
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LOG = ROOT / "local" / "dream-log.jsonl"
MIN_TIMES, MAX_TIMES = 1, 2


def session_root() -> Path:
    # DSH 的会话目录名把盘符冒号去掉再按分隔符替换（Windows: C:\a\b → --C-a-b--）
    slug = "--" + str(ROOT).replace(":", "").lstrip(os.sep).replace(os.sep, "-") + "--"
    return Path.home() / ".dsh" / "sessions" / slug


def session_total() -> int:
    d = session_root()
    if not d.exists():
        return 0
    return sum(1 for p in d.iterdir() if p.is_dir() and p.name.startswith("session-"))


def notes_count() -> int:
    n = ROOT / "shared" / "notes.md"
    if not n.exists():
        return 0
    return len(re.findall(r"^### ", n.read_text(encoding="utf-8"), re.M))


def load():
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def save(rows):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def interval_of(rows) -> int:
    return int(rows[-1].get("interval", MIN_TIMES)) if rows else MIN_TIMES


def next_interval(rows) -> int:
    if not rows:
        return MIN_TIMES
    interval = interval_of(rows)
    tail = rows[-2:]
    if tail[-1].get("harvest"):
        return max(MIN_TIMES, interval - 1)
    if len(tail) == 2 and not tail[0].get("harvest") and not tail[1].get("harvest"):
        return min(MAX_TIMES, interval + 1)
    return interval


def status(rows, total=None):
    total = session_total() if total is None else total
    if not rows:
        print(json.dumps({"sessions_total": total, "next_interval": MIN_TIMES,
                          "since_last_dream": None, "due_in": MIN_TIMES}, ensure_ascii=False, indent=2))
        return
    last = rows[-1]
    since_sessions = None if "session_total" not in last else total - int(last["session_total"])
    current_notes = notes_count()
    since_notes = None if "notes_count" not in last else current_notes - int(last["notes_count"])
    nxt = next_interval(rows)
    # 会话目录被删时会出现负值：按 0 计，并标记（K-44 类：目标消失）
    deleted = since_sessions is not None and since_sessions < 0
    s0 = max(0, since_sessions) if since_sessions is not None else None
    n0 = max(0, since_notes) if since_notes is not None else None
    due_in = None
    notes_need = 30
    if s0 is not None and n0 is not None:
        due_in = min(max(0, nxt - s0), max(0, notes_need - n0))
    print(json.dumps({
        "last_dream": last.get("date"), "harvest": last.get("harvest"),
        "sessions_total": total, "since_last_dream_sessions": s0,
        "notes_entries": current_notes, "since_last_dream_notes": n0,
        "session_dirs_deleted": deleted,
        "next_interval": nxt, "notes_threshold": notes_need, "due_in": due_in, "records": len(rows),
    }, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--harvest", choices=["yes", "no"])
    ap.add_argument("--candidates", type=int, default=0)
    ap.add_argument("--note", default="")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    rows = load()
    if a.status:
        status(rows)
        return
    if a.record:
        harvest = a.harvest == "yes"
        rows.append({
            "date": __import__("datetime").date.today().isoformat(),
            "harvest": harvest, "candidates": a.candidates, "note": a.note,
            "session_total": session_total(), "notes_count": notes_count(),
            "interval": next_interval(rows),
        })
        save(rows)
        status(rows)
        return
    print("需要 --record 或 --status")


if __name__ == "__main__":
    main()
