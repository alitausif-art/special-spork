"""Render every ayah of the widget as white-on-clear PNGs (3x) from quran.com's 16-line Indo-Pak mushaf text.

usage: gen.py FONT.ttf ayat.json qdc7.json OUTDIR
Writes OUTDIR/ayat/<class><size>/<surah>-<ayah>.png, OUTDIR/manifest.json and review sheets in OUTDIR/sheets/.
"""
import json, os, sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import qrender as Q

font_path, meta_path, qdc_path, out = sys.argv[1:5]
PITCH = 1.7
CLASSES = [("m", 302, [28, 24, 21, 18], 356), ("s", 122, [20, 18], 62)]   # name, width pt, sizes pt, tallest useful height pt
S = Q.SCALE

meta = json.load(open(meta_path, encoding="utf-8"))
qdc = json.load(open(qdc_path, encoding="utf-8"))
cmap = TTFont(font_path).getBestCmap()

texts = {}
for d in meta:
    k = d["k"]
    words = qdc[k]["words"]
    ayah = int(k.split(":")[1])
    end = words[-1]
    assert end["type"] == "end", k
    assert ord(end["t"][-1]) == 0xF500 + ayah - 1, ("end sign does not carry this ayah's number", k)
    assert all(w["type"] == "word" for w in words[:-1]), k
    text = " ".join(w["t"] for w in words)
    missing = {c for c in text if ord(c) not in cmap}
    assert not missing, (k, ["%04X" % ord(c) for c in missing])
    texts[k] = text

manifest = {}
tiles = {}
total_bytes = 0
for d in meta:
    k = d["k"]
    name = k.replace(":", "-")
    manifest[k] = {}
    for cname, width, sizes, hmax in CLASSES:
        for size in sizes:
            mask, n = Q.render(font_path, texts[k], None, width, size, PITCH)
            w_px, h_px = mask.size
            tag = "%s%d" % (cname, size)
            if h_px > hmax * S:
                manifest[k][tag] = None
                continue
            # fixed width: the picture is as wide as its class, text at the right edge
            W = width * S
            full = Image.new("L", (W, h_px), 0)
            full.paste(mask, (W - w_px, 0))
            path = os.path.join(out, "ayat", tag, name + ".png")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            Q.to_rgba(full).save(path)
            total_bytes += os.path.getsize(path)
            manifest[k][tag] = {"w": W, "h": h_px, "lines": n}
            tiles[(k, tag)] = full
json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), indent=0)
print("pictures", sum(1 for v in manifest.values() for x in v.values() if x), "bytes", total_bytes)
for cname, width, sizes, hmax in CLASSES:
    for size in sizes:
        tag = "%s%d" % (cname, size)
        hs = [v[tag]["h"] for v in manifest.values() if v[tag]]
        print(tag, "count", len(hs), "max h pt", round(max(hs) / S, 1) if hs else None)

# review sheets: two columns, half size, with the ayah key
def sheets(tag, scale, cols, max_h):
    items = [(k, tiles[(k, tag)]) for k in manifest if (k, tag) in tiles]
    lab = ImageFont.load_default(18)
    col_w = int(items[0][1].size[0] * scale) + 30
    pages, cur, y, col = [], [], 30, 0
    for k, m in items:
        h = int(m.size[1] * scale) + 44
        if y + h > max_h:
            col += 1
            y = 30
            if col == cols:
                pages.append(cur)
                cur, col = [], 0
        cur.append((k, m, col, y))
        y += h
    if cur:
        pages.append(cur)
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    for i, page in enumerate(pages):
        sheet = Image.new("RGB", (col_w * cols + 30, max_h), (15, 61, 46))
        dr = ImageDraw.Draw(sheet)
        for k, m, col, y in page:
            small = m.resize((int(m.size[0] * scale), int(m.size[1] * scale)), Image.LANCZOS)
            x = 30 + col * col_w
            dr.text((x, y), "%s  %s  %dx%d" % (k, tag, m.size[0], m.size[1]), fill=(168, 213, 186), font=lab)
            sheet.paste((255, 255, 255), (x, y + 24), small)
        p = os.path.join(out, "sheets", "%s-%02d.png" % (tag, i + 1))
        sheet.save(p)
        print("sheet", p, sheet.size, len(page))

sheets("m28", 0.5, 2, 1900)
sheets("m24", 0.5, 2, 1900)
sheets("m18", 0.5, 2, 1900)
sheets("s18", 1.0, 3, 700)
