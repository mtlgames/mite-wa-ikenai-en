"""The Japanese script as plain reading copies in story order, without control codes: work/re/read_*.txt.

    python -X utf8 tools/readable.py
"""
import re

import batches

OUT = batches.ROOT / 'work/re'
LAYOUT = re.compile(r'\[(?:sp10|nop|x00|sp|w=..|spd=..|spd1|col=..|wait|wc2?|clr|y|x=..)\]|\u3000')


def main():
    copies = {'read_story.txt': [], 'read_photos.txt': []}
    for e in batches.ordered():
        if batches.JAPANESE.search(batches.TOKEN.sub('', e['jp'])):
            story = batches.order(e)[0] == 0
            text = re.sub(r'(\[n\])+', '' if story else '/', LAYOUT.sub('', e['jp']))
            copies['read_story.txt' if story else 'read_photos.txt'].append(f'{e["id"]} ({batches.place(e)}) {text}')
    for name, lines in copies.items():
        (OUT / name).write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
        print(f'{len(lines)} lines to {OUT / name}')


if __name__ == '__main__':
    main()
