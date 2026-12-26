"""Do the narrated photo stories stay with the voice? Compare how long each takes in English and in Japanese.

    python -X utf8 tools/voicecheck.py EN_COVER JP_COVER [N ..]

Both are tools/cover.py folders with photo<N> runs. Text and voice wait for each other at every [y] (docs/re/engine.md), so
the voice sets the length of a story: English that types too slowly holds the voice back, and its story takes longer.
Prints the photos whose English story takes over 10 % and 60 frames (a second) longer. Exit 1 if there are any.
"""
import re
import sys
from pathlib import Path


def length(log):
    """Frames from the story's first character to its last page, less the wait for a tap on each page before it."""
    start = end = None
    for line in log.read_text(encoding='utf-8', errors='replace').splitlines():
        if match := re.match(r'STR top (\d+) ', line):
            start = int(match[1])
        elif match := re.match(r'PAGE \S+ (\d+)', line):
            end = int(match[1])
    return end - start


def main():
    en, jp = map(Path, sys.argv[1:3])
    numbers = sorted(map(int, sys.argv[3:])) or sorted(
        int(p.parent.name[5:]) for p in jp.glob('photo*/log.txt') if p.parent.name[5:].isdigit())
    slow, ratios = [], []
    for n in numbers:
        a, b = (length(d / f'photo{n}/log.txt') for d in (en, jp))
        ratios.append(a / b)
        if a > b * 1.1 and a > b + 60:
            slow.append(f'photo{n}: {a} frames in English, {b} in Japanese')
    print('\n'.join(slow))
    print(f'{len(numbers)} stories, English / Japanese length {min(ratios):.2f}-{max(ratios):.2f}, {len(slow)} too slow')
    sys.exit(bool(slow))


if __name__ == '__main__':
    main()
