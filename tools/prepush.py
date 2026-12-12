"""推送前验证：任何一项失败都不应 push。

用法：python3 tools/prepush.py
私有库：verify / tidy / bootstrap / secret
公库：verify / check_pr / bootstrap / secret（tidy 不适用根目录 README）
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
PUBLIC = (ROOT / "tools" / "check_pr.py").exists()


def run(name, args, optional=False):
    r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or r.stderr).strip().splitlines()
    print(f"== {name} ==")
    print("\n".join(out[-4:]))
    if r.returncode and not optional:
        return False
    return True


def main():
    ok = True
    ok &= run("verify", ["tools/verify.py"])
    if not PUBLIC:
        ok &= run("tidy", ["tools/tidy.py"])
    else:
        ok &= run("check_pr", ["tools/check_pr.py"])
    ok &= run("bootstrap", ["tools/test_bootstrap.py"])
    ok &= run("secrets", ["tools/scan_secrets.py"])
    print("\nPREPUSH:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
