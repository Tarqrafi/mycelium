"""扫描仓库中的疑似密钥（公开库闸门用）。

用法：python3 tools/scan_secrets.py [路径]（默认仓库根）
退出码：0 干净；1 发现疑似密钥。
"""
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = [
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"gho_[A-Za-z0-9]{20,}"), "GitHub OAuth"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "API key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS key"),
    (re.compile(r"-----BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"(?i)password\s*[:=]\s*['\"][^'\"]{8,}"), "hardcoded password"),
]


def files(root: Path):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
        return [root / p for p in out.splitlines() if p]
    except Exception:
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    hits = []
    for f in files(root):
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for pat, why in PATTERNS:
            if pat.search(text):
                hits.append(f"{f.relative_to(root).as_posix()}: {why}")
    if hits:
        print("发现疑似密钥：")
        for h in hits:
            print("  -", h)
        return 1
    print("未发现疑似密钥")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
