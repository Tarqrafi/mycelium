"""拉取公库后的安全与逻辑审查（E-21 / K-21）。

用法：python3 tools/audit_public.py [--path mirror/mycelium] [--trusted <author>...]
只报告，不改文件；结论由 agent 判断。
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET_PATTERNS = [
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "疑似 GitHub token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "疑似 API key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "疑似 AWS key"),
    (re.compile(r"-----BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY-----"), "私钥"),
    (re.compile(r"(?i)password\s*[:=]\s*['\"][^'\"]{6,}"), "疑似硬编码口令"),
]

RISK_PATTERNS = [
    (re.compile(r"\beval\s*\("), "动态执行 eval"),
    (re.compile(r"\bexec\s*\("), "动态执行 exec"),
    (re.compile(r"rm\s+-rf\s+[/~]"), "危险删除"),
    (re.compile(r"curl[^\n]*\|\s*(sh|bash)"), "下载即执行"),
    (re.compile(r"base64\s+-d[^\n]*\|\s*(sh|bash)"), "编码载荷执行"),
    (re.compile(r"os\.system\s*\(\s*['\"]rm"), "系统删除"),
    (re.compile(r"child_process"), "子进程调用（需人工看）"),
]


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default=str(ROOT / "mirror" / "mycelium"))
    ap.add_argument("--trusted", nargs="*", default=["seed", "Tarqrafi"])
    a = ap.parse_args()
    pub = Path(a.path)
    if not pub.exists():
        print(json.dumps({"error": f"不存在: {pub}"}, ensure_ascii=False))
        return 1

    log = git(pub, "log", "-20", "--format=%h|%an|%ad|%s", "--date=short")
    commits = [dict(zip(["sha", "author", "date", "subject"], l.split("|", 3))) for l in log.splitlines() if l]
    unknown = [c for c in commits if c["author"] not in a.trusted]

    findings = []
    for f in pub.rglob("*"):
        if f.name == "audit_public.py":
            continue  # 本工具自身包含风险模式字符串，跳过以免自报
        if f.is_file() and f.suffix in (".py", ".mjs", ".js", ".yml", ".yaml", ".sh"):
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for pat, why in RISK_PATTERNS:
                if pat.search(text):
                    findings.append({"file": f.relative_to(pub).as_posix(), "risk": why})
            for pat, why in SECRET_PATTERNS:
                if pat.search(text):
                    findings.append({"file": f.relative_to(pub).as_posix(), "risk": why})

    result = {
        "path": str(pub),
        "recent_commits": len(commits),
        "untrusted_commits": unknown,
        "risk_findings": findings[:20],
        "note": "untrusted_commits 非空时应先审查 diff；risk_findings 命中需人工确认是否误报",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
