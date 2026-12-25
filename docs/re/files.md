# Files, archives, code, free space

## ROM (verified: ndspy parse of the dump in rom.sha1)

- Game code CNLJ, publisher Dimple, developer studio trico. 15 files, no overlays, ARM9 290,552 bytes (289,664 in
  the main section at 0x2000000, plus ITCM 768 bytes at 0x1ff8000 and 96 bytes at 0x27e0000). ARM9 is **not**
  compressed.
- `sound_data.sdat` 19.5 MB (no movie files). `font/*.NFTR`, `packfile/*.dat`, `debug/dbgCode.NFTR`.
- The NDS banner (icon title) is Japanese: translate it in phase 7.

## packfile/*.dat (verified: all 9 archives unpack, `tools/packfile.py`, `tools/recon_check.py`)

Big-endian table of `(u32 offset, u32 stored size, u32 type)` at offset 0; the table length is the first offset
(entries = first_offset / 12). Type 2 = LZ10, type 0 = raw. Zero padding between entries. Unread bytes after the last
entry: 6 to 151, 23,822 in `testlist.dat` (unused test data; keep as is).

| Archive | Entries | Content |
|---|---|---|
| mainlist | 890 | menu graphics, photos and their sprites; text blocks 44-51 |
| evt_eventlist | 2026 | event scripts (EDT) and their text blocks, the haunted-house story |
| evt_imglist | 582 | story backgrounds, silhouettes, item icons, floor plan |
| kanlist | 11 | photo-story text blocks 7-9 and their graphics; **not loaded** (ARM9 has no `kanlist` string: unused) |
| evt_event_test_list | 10 | developer test events (not expected in game) |
| testlist, samplesList, ksTest, w_DataList | 54, 17, 1, 1 | unused test and SDK sample data (guess) |

## Free space (verified facts, plan is a guess)

- Text blocks live in packfiles with their own offset tables, and the ROM file table can move files, so longer
  English text needs no free space inside the ROM: rewrite the archive (`scripts/ndsrom.py` `save`).
- ARM9 code patches: no padding was checked for use. Plan: add an autoload block at the arena start and raise the
  arena-lo literal (platform-nds.md), decided in phase 5.
