"""Phase 7's done-when in one command: exit 0 only when the English is inserted, fits and is checked.

    python -X utf8 tools/check_insert.py

- check.py: every test (identity, extract, engine, graphics, staff roll), the text lint with its control codes, the
  box widths, and romcheck.py: the build changes nothing outside the allowed files, entries and ARM9 ranges,
  re-imports every redrawn sheet and leaves no Japanese;
- docs/polish.md fully ticked;
- check_translation.py: the story pass is on the text as it is now.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    print('$', *args, flush=True)
    return subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode == 0


def polished():
    open_ = [line for line in (ROOT / 'docs/polish.md').read_text(encoding='utf-8').splitlines()
             if line.startswith('- [ ]')]
    print(f'polish.md: {len(open_)} open')
    return not open_


def main():
    ok = [run('tools/check.py'), polished(), run('tools/check_translation.py')]
    print('insert ok' if all(ok) else 'insert: NOT done')
    sys.exit(not all(ok))


if __name__ == '__main__':
    main()
