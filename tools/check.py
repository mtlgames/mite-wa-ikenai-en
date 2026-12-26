"""check.py: the one-command check (the pre-commit hook runs it). Every test in tests/ (one process per file, side by
side), the text lint (batches.py lint), the built ROM's allowed writes and leftover Japanese (romcheck.py) and the box
widths (boxcheck.py --no-emu). Exit 1 on any failure."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def run(args):
    done = subprocess.run([*PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL)  # a harness may give no valid stdin handle
    return args, done.returncode, (done.stdout + done.stderr).strip()


def main():
    jobs = [["-m", "pytest", "-q", f"tests/{path.name}"] for path in sorted((ROOT / "tests").glob("test_*.py"))]
    jobs += [["tools/batches.py", "lint"], ["tools/romcheck.py"], ["tools/boxcheck.py", "--no-emu"]]
    failed = []
    with ThreadPoolExecutor(4) as pool:
        for args, code, text in pool.map(run, jobs):
            print("$", *args)
            print(text if code else text.splitlines()[-1] if text else "", flush=True)
            if code:
                failed.append(" ".join(args))
    if failed:
        sys.exit("check failed: " + ", ".join(failed))
    print("check ok")


if __name__ == "__main__":
    main()
