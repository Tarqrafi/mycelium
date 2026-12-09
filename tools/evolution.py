"""进化环状态管理（M-81）。

用法：
  python3 tools/evolution.py --status
  python3 tools/evolution.py --start --domain structure --hypothesis "..." --metric "..."
  python3 tools/evolution.py --close --result pass --lesson "..."
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "local" / "evolution" / "state.json"
LOG = ROOT / "local" / "logs" / "evolution" / "log.jsonl"


def caps():
    try:
        import json
        d = json.loads((ROOT / "local" / "params.json").read_text(encoding="utf-8"))
        days = int(d.get("evo_cap_days", {}).get("value", 3))
        tpd = int(d.get("evo_turns_per_day", {}).get("value", 70))
        return max(1, days * tpd), days
    except Exception:
        return 210, 3


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"generation": 0, "open": None, "last_closed": None, "backlog": []}


def save(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def append(rec):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--status-line", action="store_true")
    ap.add_argument("--tick", action="store_true")
    ap.add_argument("--issue", default="")
    ap.add_argument("--trigger", action="store_true")
    ap.add_argument("--start", action="store_true")
    ap.add_argument("--close", action="store_true")
    ap.add_argument("--domain", default="")
    ap.add_argument("--hypothesis", default="")
    ap.add_argument("--metric", default="")
    ap.add_argument("--strategy", choices=["try", "choose"], default="choose")
    ap.add_argument("--result", choices=["pass", "fail"], default=None)
    ap.add_argument("--lesson", default="")
    a = ap.parse_args()

    s = load()
    if a.status:
        print(json.dumps(s, ensure_ascii=False, indent=2))
        return 0
    if a.status_line:
        d = s.get("display", {"since_turns": 0, "silent": False})
        cap_turns, cap_days = caps()
        days = "?"
        try:
            last = datetime.datetime.fromisoformat(s.get("last_eval_at") or d.get("last_eval_at", ""))
            days = (datetime.datetime.now().astimezone() - last).days
        except Exception:
            pass
        oid = s.get("open", {}).get("id") if s.get("open") else None
        if oid:
            state = f"进行中 {oid}"
        elif d.get("silent"):
            state = "静默"
        else:
            state = "空闲"
        line = (f"自我进化：距上次 {days}天/{d.get('since_turns', 0)}轮"
                f"（上限 {cap_turns}轮/{cap_days}天） · 迭代 {s.get('generation', 0)} · {state}")
        print("" if (d.get("silent") and not oid) else line)
        return 0
    if a.tick:
        d = s.setdefault("display", {"since_turns": 0, "silent": False})
        cap_turns, _ = caps()
        if s.get("open"):
            print("有打开的 EVO，不计间隔")
            return 1
        d["since_turns"] = int(d.get("since_turns", 0)) + 1
        d["silent"] = d["since_turns"] >= cap_turns
        save(s)
        print(f"距上次 {d['since_turns']}/{cap_turns} 轮" + ("（静默）" if d["silent"] else ""))
        return 0
    if a.issue or a.trigger:
        d = s.setdefault("display", {"since_turns": 0, "target_turns": 10, "silent": False, "last_issue": ""})
        d["since_turns"] = 0
        d["silent"] = False
        d["last_issue"] = a.issue or "trigger"
        s["last_eval_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        save(s)
        print("已重置间隔，记录触发")
        return 0
    if a.start:
        if s.get("open"):
            print("已有打开的进化环，先关闭再开新的")
            return 1
        if not a.hypothesis or not a.metric:
            print("需要 --hypothesis 与 --metric（适应度标准）")
            return 1
        n = int(s.get("generation", 0)) + 1
        rec = {
            "id": f"EVO-{n:04d}",
            "started": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "domain": a.domain or "unspecified",
            "hypothesis": a.hypothesis,
            "metric": a.metric,
            "strategy": a.strategy,
            "status": "open",
            "result": None,
            "lesson": "",
        }
        s["open"] = rec
        s["last_eval_at"] = rec["started"]
        s.setdefault("display", {})["since_turns"] = 0
        save(s)
        append({"event": "start", **rec})
        print(f"已开始 {rec['id']}")
        return 0
    if a.close:
        rec = s.get("open")
        if not rec:
            print("没有打开的进化环")
            return 1
        if not a.result:
            print("需要 --result pass|fail")
            return 1
        rec["status"] = "closed"
        rec["result"] = a.result
        rec["lesson"] = a.lesson
        rec["closed"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        s["generation"] = int(rec["id"].split("-")[-1])
        s["last_closed"] = rec
        s["last_eval_at"] = rec["closed"]
        s.setdefault("display", {})["since_turns"] = 0
        s["open"] = None
        save(s)
        append({"event": "close", **rec})
        print(f"已关闭 {rec['id']}：{a.result}")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
