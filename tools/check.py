"""check.py: the one-command check (the pre-commit hook runs it). Every test in tests/, then the text lint once
tools/batches.py exists. Exit 1 on any failure."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def run(*args):
    print("$", *args, flush=True)
    return subprocess.run([*PY, *args], cwd=ROOT).returncode


def main():
    failed = []
    if any((ROOT / "tests").glob("test_*.py")):
        if run("-m", "pytest", "-q", "tests"):
            failed.append("tests")
    if (ROOT / "tools/batches.py").exists():
        if run("tools/batches.py", "check"):
            failed.append("batches check")
    if failed:
        sys.exit("check failed: " + ", ".join(failed))
    print("check ok")


if __name__ == "__main__":
    main()
