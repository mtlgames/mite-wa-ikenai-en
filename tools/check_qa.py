"""Phase 8 check: the build was played, every string shown, and every sheet of it judged. About a minute.

    python -X utf8 tools/check_qa.py

1. Rebuild; the sheets must be of this very build (qa_gate.py compares the hash).
2. Side by side: the smoke run; the edited saves load; textcover.py finds every string on screen in work/qa/cover (docs/text_unshown.tsv
   names the ones no scene can reach); qa_gate.py has a passing verdict for every sheet, and docs/polish.md is ticked.
To redo what a change made stale: tools/cover.py, tools/qa_sheets.py, tools/qa_tour.py, then qa_gate.py and vqa.py
(docs/qa.md).
"""
import subprocess
import sys
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
ROM = 'build/mitehaikenai_en.nds'
EMU = f'{SKILL}/scripts/emu.py'
SAVES = ('all_solved', 'last_photo', 'tutorial_seen')
CHECKS = {
    'smoke': [EMU, ROM, '--out', 'work/qa/smoke', '--route', 'tools/routes/boot.txt', '--smoke'],
    **{f'save {name}': [EMU, ROM, '--out', f'work/qa/save_{name}', '--sav', f'work/saves/{name}.dsv', '--route-str',
                        '700 -;6 t90,42;600 -', '--smoke'] for name in SAVES},
    'every string shown': [f'{SKILL}/scripts/textcover.py', 'work/qa/cover', 'work/qa/cover/strings.tsv', '--waive',
                           'docs/text_unshown.tsv'],
    'sheet verdicts': [f'{SKILL}/scripts/qa_gate.py', 'check', 'work/qa/manifest.tsv', 'work/qa/verdicts', '--polish',
                       'docs/polish.md'],
}


def start(command):
    return subprocess.Popen([sys.executable, '-X', 'utf8', *command], cwd=ROOT, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8',
                            errors='replace')


def main():
    build = start(['tools/build.py'])
    text = build.communicate()[0]
    if build.returncode:
        sys.exit(text)
    print(text.strip())
    jobs = {name: start(command) for name, command in CHECKS.items()}
    failed = False
    for name, job in jobs.items():
        text = job.communicate()[0]
        failed |= job.returncode != 0
        print(f'{"FAIL" if job.returncode else "ok"}  {name}' + (f'\n{text[-3000:]}' if job.returncode else ''))
    sys.exit(failed)


if __name__ == '__main__':
    main()
