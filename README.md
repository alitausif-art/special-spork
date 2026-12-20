# special-spork

Pictures of Quran ayat in the Indo-Pak mushaf script, for a personal iPhone Home Screen widget
("Quran Consolation"). The widget shows these pictures instead of live text, so the phone cannot
redraw the Arabic in another script.

## What is here

- `ayat/<class><size>/<surah>-<ayah>.png` — one ayah per file, white on a clear ground, at 3x pixels.
  - `m28`, `m24`, `m21`, `m18`: 302 pt wide (906 px), type size 28, 24, 21 and 18 pt.
  - `s20`, `s18`: 122 pt wide (366 px), for the small widget; only the shortest ayat.
  - `s13`: 122 pt wide (366 px), type size 13 pt, every ayah, so the small widget (and CarPlay) can show more ayat.
- `ayat/manifest.json` — pixel size and line count of every picture.
- `tools/` — the Python scripts that fetched the text and drew the pictures.

The widget loads the files from commit `1c917e5` of the `quran-ayat` branch. Please keep that branch as
it is (no delete, squash, rebase or force-push) and keep the file names; changed pictures should go out
in a new commit, with the widget pointed at it.

## How the pictures were made

- **Text:** quran.com's 16-line Indo-Pak mushaf text (site API `api.qurancdn.com`, mushaf 7), fetched by
  script and drawn unchanged, with its vowel marks, pause signs and end-of-ayah signs.
- **Font:** "AlQuran IndoPak by QuranWBW" (version 4.2.1-WL), as served by quran.com. The font file is
  not in this repository: its makers ask that it not be redistributed.
- **Drawing:** Pillow with HarfBuzz shaping (raqm), lines 1.7 em apart, right-aligned.

The 55 ayat are those of "What Al-Quran Says About Consolation of Psychological Hurts"
(Muhammad Shaikh, IIPC Canada, 2012).

## Drawing them again

```bash
python3 tools/qdc_fetch.py keys.json 7 qdc7.json      # keys.json: [{"k": "2:155"}, ...]
python3 tools/gen.py FONT.ttf keys.json qdc7.json out  # writes out/ayat and out/manifest.json
```
