"""Independent translation reviews through the review agent (docs/decisions.md), several at a time.

    python -X utf8 tools/review.py batch b001 b002 ..      work/qa/review/<batch>.md, from the batch's pairs file
    python -X utf8 tools/review.py story NAME ..           work/qa/review/story/<name>.md, from
                                                           work/qa/story/chapters/<name>.txt (batches.py chapters)
    --agent SPEC   default antigravity:gemini-4-neon-high   --jobs N   default 5

A review is kept only when it ends with the number of entries it was given. Exit 1 if one failed.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'work/qa/review'
CHAPTERS = ROOT / 'work/qa/story/chapters'
AGENT = 'antigravity:gemini-4-neon-high'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def prompt(kind, name):
    if kind == 'batch':
        pairs = OUT / f'{name}.pairs.txt'
        subprocess.run([sys.executable, '-X', 'utf8', 'tools/batches.py', 'pairs', name, '--out', str(pairs)],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        brief, text = read('docs/reviewer-brief.md'), pairs.read_text(encoding='utf-8')
    else:
        brief, text = read('docs/story-reviewer-brief.md'), (CHAPTERS / f'{name}.txt').read_text(encoding='utf-8')
    count = int(re.search(r'## END - (\d+) entries', text)[1])
    parts = [brief, '# GLOSSARY\n' + read('glossary.md'), '# STYLE REFERENCE\n' + read('docs/style-reference.md'),
             '# SYNOPSIS\n' + read('docs/synopsis.md'), f'# TEXT TO REVIEW: {name}\n' + text,
             f'Everything you need is above; open no files. Write the report now. Its last line is `Read {count} entries`.']
    return '\n\n'.join(parts), count


def review(kind, name, agent):
    text, count = prompt(kind, name)
    out = (OUT if kind == 'batch' else OUT / 'story') / f'{name}.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        run = subprocess.run([sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/review_agent.py'), agent,
                              '--out', str(out)], input=text, text=True, encoding='utf-8', cwd=ROOT,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        done = out.read_text(encoding='utf-8') if out.exists() else ''
        if run.returncode == 0 and re.search(rf'Read {count} entries', done):
            break
    else:
        return f'{name}: FAILED ({(run.stdout or done)[-300:]!r})'
    parts = re.split(r'^#+ *(Critical|Important|Minor|Assessment)\b.*$', done, flags=re.M)
    found = {k: len(re.findall(r'^[ \t]*(?:[-*]|\d+\.)?[ \t]*[*`]*(?:ev|ch|m|a9)[\w.]*\d', v, re.M))
             for k, v in zip(parts[1::2], parts[2::2])}
    return f"{name}: critical {found.get('Critical')}, important {found.get('Important')}, minor {found.get('Minor')}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('kind', choices=('batch', 'story'))
    p.add_argument('names', nargs='+')
    p.add_argument('--agent', default=AGENT)
    p.add_argument('--jobs', type=int, default=5)
    a = p.parse_args()
    with ThreadPoolExecutor(a.jobs) as pool:
        lines = list(pool.map(lambda n: review(a.kind, n, a.agent), a.names))
    print('\n'.join(lines))
    sys.exit(any('FAILED' in line for line in lines))


if __name__ == '__main__':
    main()
