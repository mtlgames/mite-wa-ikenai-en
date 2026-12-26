"""Text coverage tour (phase 8): play every text scene of a build and shoot every page of every string.

    python -X utf8 tools/cover.py ROM --out work/qa/cover [SCENE ..]     default: every scene below, then the viewer
    python -X utf8 tools/cover.py ROM --out DIR --field jp               the original ROM

Scenes: ev<N> for each event with real text, photo<N> (title, map screen, story), solved<N>, whisper<N>, the menus
and endings, one choice<N>x<M> per choice an event offers. Each is a cold boot with tools/debug/warp.lua and
read.lua. Strings no scene showed then go through the string viewer (view<K>: the game's own message box).

OUT/strings.tsv numbers the strings; each run's log gets "TEXT <number>" lines for textcover.py, and OUT/pages.tsv lists
every shot: scene, shot, string id, page. A run is skipped while its strings, the code, fonts and pictures of the ROM and
the Lua are unchanged (--force). All of it takes 6 minutes on 10 emulators; after a text fix, seconds.
Exit 1 when a run failed, a page went by before its shot, or a string was not shown.
"""
import argparse
import hashlib
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

import ndspy.rom

import edt
import packfile
import textfmt
from extract import MAINLIST
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
WARP, READ = ROOT / 'tools/debug/warp.lua', ROOT / 'tools/debug/read.lua'
EMU = Path(SKILL) / 'scripts/emu.py'
WAIVED = ROOT / 'docs/text_unshown.tsv'  # id<TAB>reason, for textcover.py --waive too
DUMMY = ('ダミーデータです'.encode('cp932'), b'This is dummy data.')
EVENT = 'tap={128,30}, poke=60, idle=300'
VIEW = 'tap={128,30}, idle=600'
PHOTO = 'tap={225,172}, poke=60, idle=1500, upto=0x200a0ac'  # up to the daub screen
PLAIN = 'tap={225,172}, idle=300'
OTHERS = {'tutorial': PLAIN + ', poke=120', 'story_intro': PLAIN + ', poke=120', 'photo_congrats': 'tap={225,172}, idle=1500',
          'photo_tutorial': PLAIN + ', poke=120', 'photo_end': PLAIN}
FRAMES = 40000
TIMEOUT = 400


class Text:
    """The ROM's strings: id -> bytes, and which ids a string read from RAM can be."""

    def __init__(self, path):
        rom = ndspy.rom.NintendoDSRom.fromFile(path)
        archive = {n: packfile.read_packfile(rom.getFileByName(f'packfile/{n}.dat')) for n in ('evt_eventlist', 'mainlist')}
        self.event_data = [bytes(e) for e in archive['evt_eventlist']]
        fonts = [rom.getFileByName(f'font/{n}.NFTR') for n in ('font_tate', 'font_yoko', 'sjisCode')]
        pictures = [bytes(e) for i, e in enumerate(archive['mainlist']) if i not in MAINLIST]
        self.base = hashlib.sha1(b''.join([rom.arm9, *fonts, *pictures, WARP.read_bytes(), READ.read_bytes()])).digest()
        self.strings, self.choices, self.events = {}, {}, []
        for i, data in enumerate(archive['evt_eventlist']):
            data = bytes(data)
            if edt.is_edt(data):
                labels = edt.labels(data)
                for k, group in enumerate(edt.choices(data)):
                    self.choices[f'choice{i}x{k}'] = [(f'ch{i:04d}.{at:02d}', labels[at]) for at in group]
            elif textfmt.offsets(data) is not None:
                found = {f'ev{i:04d}.{n:02d}': s for n, s in enumerate(textfmt.strings(data))}
                self.strings.update(found)
                if any(not s.startswith(DUMMY) and self.ink(s) for s in found.values()):
                    self.events.append(i - 1)
        self.count = {}
        for i in MAINLIST:
            block = textfmt.strings(bytes(archive['mainlist'][i]))
            self.count[i] = len(block)
            self.strings.update({f'm{i}.{n:03d}': s for n, s in enumerate(block)})
        self.by_end = defaultdict(list)
        for ident, s in self.strings.items():
            self.by_end[self.body(s)[-6:]].append(ident)

    @staticmethod
    def body(s):
        """Up to and with the end code, as read.lua logs it."""
        at = 0
        for kind, code, *arg in textfmt.tokens(s):
            size = 2 + len(arg[0]) if kind == 'code' else len(code)
            at += size
            if kind == 'code' and code == 0:
                break
        return s[:at]

    @staticmethod
    def ink(s):
        return any(kind == 'char' or kind == 'byte' and data > b' ' for kind, data, *_ in textfmt.tokens(s))

    def find(self, seen):
        """Ids of the strings a logged one can be: the log may miss the first few characters."""
        return [i for i in self.by_end[seen[-6:]]
                if self.body(self.strings[i]).endswith(seen) and len(self.body(self.strings[i])) - len(seen) <= 40]


def lua(data):
    return '"' + ''.join(f'\\{b:03d}' for b in data) + '"'


def view_scenes(text, ids):
    """{scene: [ids]}: strings for the message box viewer, about 40 pages a run, equal ones once."""
    unique = {}
    for i in ids:
        unique.setdefault(text.body(text.strings[i]), i)
    out, size = {}, 0
    for i in unique.values():
        pages = 1 + text.strings[i].count(b'\x0f\x05')
        if not out or size + pages > 40:
            out[f'view{len(out)}'], size = [], 0
        out[f'view{len(out) - 1}'].append(i)
        size += pages
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rom')
    ap.add_argument('scenes', nargs='*')
    ap.add_argument('--out', required=True)
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    sys.path.append(str(Path(SKILL) / 'scripts'))  # here, so that tests/ run without the skill
    from pool import run_cmd, run_pool
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    text = Text(args.rom)
    bodies = defaultdict(list)  # equal strings: one shown stands for all
    for i, s in text.strings.items():
        if text.ink(s):
            bodies[text.body(s)].append(i)
    number = {i: n for n, i in enumerate([*(i for same in bodies.values() for i in same),
                                          *dict.fromkeys(i for c in text.choices.values() for i, _ in c)], 1)}
    (out / 'strings.tsv').write_text(''.join(f'{i}\t{n:x}\n' for i, n in number.items()), encoding='utf-8', newline='\n')
    views = {}

    def command(scene):
        warp, read, extra = scene, '', []
        if scene in views:
            warp = 'ev8'
            strings = [text.body(text.strings[i]).removesuffix(b'\x0f\x00') for i in views[scene]]
            read = VIEW + ', view={' + ', '.join(lua(s) for s in strings) + '}'
        elif scene.startswith('ev'):
            read = EVENT
        elif scene.startswith('photo') and scene[5:].isdigit():
            read = PHOTO
        elif scene in text.choices:
            warp = 'choice58'
            extra = ['--debugger', '--var', 'CHOICE={' + ', '.join(lua(s) for _, s in text.choices[scene]) + '}']
        else:
            read = OTHERS.get(scene, PLAIN)
        cmd = [sys.executable, '-X', 'utf8', str(EMU), args.rom, '--out', str(out / scene), '--script', str(WARP),
               '--var', f"SCENE='{warp}'", *extra, '--frames', '900' if extra else str(FRAMES)]
        # no --smoke: a run may end on a fade; job() wants a page shot instead
        path = out / f'{scene}.lua'  # a long viewer block does not fit a command line
        path.write_text(f'READ = {{ {read} }}\n', encoding='ascii')
        if read:
            cmd[cmd.index('--script'):cmd.index('--script')] = ['--script', str(path)]
            cmd += ['--script', str(READ)]
        return cmd

    def job(scene):
        shutil.rmtree(out / scene, ignore_errors=True)
        code = run_cmd(command(scene), out / f'{scene}.log', TIMEOUT)
        log = out / scene / 'log.txt'
        if code or not log.exists():
            return code or 1
        lines = log.read_text(errors='replace').splitlines()
        if not any(line.startswith('REACHED ') for line in lines):
            return 1
        if scene in text.choices:
            return 0 if any(line.startswith('CHOICE ') for line in lines) else 1
        # text that was set must have been shot (some events show none before a touch)
        return 1 if any(line.startswith('STR ') for line in lines) and not any(line.startswith('PAGE ') for line in lines) else 0

    def digest(scene):
        """Name the strings of a finished run: its pages.tsv, and the TEXT lines of its log."""
        log = out / scene / 'log.txt'
        lines = [line for line in log.read_text(errors='replace').splitlines() if not line.startswith('TEXT ')]
        pages, ids, page = [], [], 0
        shown = []
        viewed = None
        for line in lines:
            word, *rest = line.split(' ')
            if word == 'VIEW':
                viewed = views[scene][int(rest[0]) - 1]
            elif word == 'STR':
                seen = bytes.fromhex(rest[2])
                ids, page = [viewed] if viewed else text.find(seen), 0
                if photo := re.fullmatch(r'(?:photo|solved)(\d+)', scene):
                    # a title is drawn in one go: the log can start in its middle, and many end alike
                    title, after = f'm44.{int(photo[1]):03d}', f'm47.{int(photo[1]):03d}'
                    ids = [i for i in (title, after) if text.body(text.strings[i]).endswith(seen)] or ids
                shown += ids
                if not ids:
                    pages.append(('', 'unknown string ' + rest[2][:80], 0))
            elif word == 'PAGE':
                page += 1
                pages.append((rest[0], ids[0] if ids else '?', page))
        if scene in text.choices:
            shown = [i for i, _ in text.choices[scene]]
            pages.append(('final', shown[0], 1))
        if scene not in text.choices:
            shown = [same for i in shown for same in bodies.get(text.body(text.strings[i]), ())]
        log.write_text('\n'.join([*lines, *(f'TEXT {number[i]:x}' for i in dict.fromkeys(shown))]) + '\n', encoding='utf-8')
        (out / scene / 'pages.tsv').write_text(''.join(f'{s}\t{i}\t{n}\n' for s, i, n in pages), encoding='utf-8')

    def key(scene):
        """Changes with what the scene draws from: code, fonts, pictures and the Lua, its own strings, its command."""
        if match := re.fullmatch(r'ev(\d+)', scene):
            own = b''.join(text.event_data[int(match[1]):int(match[1]) + 2])
        elif scene in views:
            own = b''.join(text.strings[i] for i in views[scene])
        elif match := re.fullmatch(r'(photo|solved|whisper)(\d+)', scene):
            blocks = {'photo': (44, 45), 'solved': (47,), 'whisper': (46,)}[match[1]]
            own = b''.join(s for i, s in text.strings.items()
                           if i.startswith('m48') or i in {f'm{b}.{int(match[2]):03d}' for b in blocks})
        else:
            own = b''.join(s for i, s in text.strings.items() if i.startswith('m'))
        how = repr(command(scene)[4:]).encode() + (out / f'{scene}.lua').read_bytes()
        return hashlib.sha1(text.base + own + how).hexdigest()

    def run(scenes):
        if args.force:
            for s in scenes:
                (out / s / 'done').unlink(missing_ok=True)
        results = run_pool(scenes, job, key=key, marker=lambda s: out / s / 'done')
        bad = [s for s in scenes if results[s].startswith('FAIL')]
        for s in scenes:
            if s not in bad:
                digest(s)
        return bad

    scenes = args.scenes or [*(f'ev{i}' for i in text.events), *(f'photo{n}' for n in range(text.count[44])),
                             *(f'solved{n}' for n in range(text.count[47])), *(f'whisper{n}' for n in range(text.count[46])),
                             *OTHERS, *text.choices]
    failed = run(scenes)

    def seen(names):
        numbers = {v: k for k, v in number.items()}
        return {numbers[int(line[5:], 16)] for s in names if (out / s / 'log.txt').exists()
                for line in (out / s / 'log.txt').read_text(encoding='utf-8').splitlines() if line.startswith('TEXT ')}

    if not args.scenes:
        shown = seen(scenes)
        views.update(view_scenes(text, [i for i in number if i.startswith('ev') and i not in shown]))
        failed += run(list(views))
        scenes += views
    shown = seen(scenes)
    missed = 0
    with open(out / 'pages.tsv', 'w', encoding='utf-8', newline='\n') as f:
        for s in scenes:
            if s in failed:
                continue
            for line in (out / s / 'pages.tsv').read_text(encoding='utf-8').splitlines():
                f.write(f'{s}\t{line}\n')
            lost = sum(line.startswith('MISSED') for line in (out / s / 'log.txt').read_text(encoding='utf-8').splitlines())
            if lost:
                print(f'{s}: {lost} pages went by without a shot')
            missed += lost
    for s in failed:
        print(f'FAIL {s}: {out / s}.log')
    waived = {line.split('\t')[0] for line in WAIVED.read_text(encoding='utf-8').splitlines() if '\t' in line}
    absent = [] if args.scenes else [i for i in number if i not in shown and i not in waived]
    print('\n'.join(f'not shown: {i}' for i in absent))
    print(f'{len(scenes)} scenes, {len(failed)} failed, {missed} pages missed, {len(absent)} strings not shown')
    sys.exit(bool(failed or missed or absent))


if __name__ == '__main__':
    main()
