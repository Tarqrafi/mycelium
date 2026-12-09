#!/usr/bin/env python3
"""先验证再推送：prepush 失败则拒绝 push。

用法：python3 tools/push_gate.py [git push 参数]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if subprocess.run([sys.executable, str(ROOT / "tools" / "prepush.py")], cwd=ROOT).returncode:
    print("PREPUSH FAILED：拒绝 push")
    raise SystemExit(1)
raise SystemExit(subprocess.run(["git", "push", *sys.argv[1:]], cwd=ROOT).returncode)
