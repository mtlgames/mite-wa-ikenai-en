"""Phase 6's done-when in one command: exit 0 only when the translation is complete and reviewed.

    python -X utf8 tools/check_translation.py

- batches.py lint: every line translated, codes, width and glossary clean;
- every graphics-text row of docs/re/graphics.md is redrawn in English (tests/test_gfx.py, tests/test_staffroll.py);
- docs/reviews.tsv: every batch reviewed, its Critical and Important findings fixed;
- every chapter has a story-pass verdict on the text as it is now (written out again here: a line changed since the
  review makes its chapter fail until it is reviewed again).
"""
import subprocess
import sys
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / 'docs/reviews.tsv'
STORY = 'work/qa/story'


def run(*args):
    print('$', *args, flush=True)
    return subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode == 0


def reviews():
    """Every batch of work/tl settled in docs/reviews.tsv (batch, critical, important, verdict, note)."""
    rows = [line.split('\t') for line in REVIEWS.read_text(encoding='utf-8').splitlines()[1:] if line]
    settled = {r[0] for r in rows if r[3] in ('ok', 'fixed')}
    batches = {f'b{n:03d}' for n in range(1, 26)}
    open_ = sorted(batches - settled)
    print('batch reviews: ' + (f'open: {" ".join(open_)}' if open_ else f'{len(batches)} settled'))
    return not open_


def main():
    gate = str(Path(SKILL) / 'scripts/qa_gate.py')
    ok = [run('tools/batches.py', 'lint'),
          run('-m', 'pytest', '-q', 'tests/test_gfx.py', 'tests/test_staffroll.py'),
          reviews(),
          run('tools/batches.py', 'chapters')
          and run(gate, 'init', f'{STORY}/manifest.tsv', f'{STORY}/chapters', '--glob', '*.txt')
          and run(gate, 'check', f'{STORY}/manifest.tsv', f'{STORY}/verdicts')]
    print('translation ok' if all(ok) else 'translation: NOT done')
    sys.exit(not all(ok))


if __name__ == '__main__':
    main()
