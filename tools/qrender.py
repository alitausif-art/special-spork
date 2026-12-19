"""Draw Quran ayat (quran.com Indo-Pak text) with the AlQuran IndoPak font, shaped by HarfBuzz through Pillow/raqm."""
import unicodedata
from PIL import Image, ImageDraw, ImageFont

SCALE = 3            # pixels per point (iPhone @3x)
RAQM = ImageFont.Layout.RAQM
_fonts = {}


def font_at(path, px):
    key = (path, px)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, px, layout_engine=RAQM)
    return _fonts[key]


def clean(s):
    return s.replace("\ufeff", "").replace("\u200f", "").strip()


def roundel(n):
    """End-of-ayah sign with the ayah number, as a glyph of the font (U+F500 is ayah 1)."""
    return chr(0xF500 + n - 1)


def is_sign(ch):
    o = ord(ch)
    return unicodedata.category(ch) in ("Mn", "Me") or 0xE000 <= o <= 0xF8FF or o in (0x2002, 0x2003, 0x200B)


def units(text, ayah=None):
    """Break the ayah into unbreakable units. A pause sign that stands after a space stays with the word before it,
    and so does the end-of-ayah sign."""
    out = []  # [text, sep_to_next]
    for tok in clean(text).split(" "):
        if tok == "":
            continue
        i = 0
        while i < len(tok) and is_sign(tok[i]):
            i += 1
        lead, rest = tok[:i], tok[i:]
        if lead and out:
            out[-1][0] += " " + lead
            if rest:
                out[-1][1] = ""
                out.append([rest, " "])
        else:
            out.append([tok, " "])
    if ayah:
        out[-1][0] += " " + roundel(ayah)
    return out


def join(us):
    s = ""
    for k, (t, sep) in enumerate(us):
        s += t
        if k < len(us) - 1:
            s += sep
    return s


def rtl(s):
    """Force strict right-to-left order: the font's sign glyphs are private-use characters, which would otherwise
    be laid out as left-to-right text and swap places with each other."""
    return "\u202e" + s + "\u202c"


def length(font, s):
    return font.getlength(rtl(s), direction="rtl", language="ar")


def wrap(font, us, maxw):
    lines, cur = [], []
    for u in us:
        trial = cur + [u]
        if cur and length(font, join(trial)) > maxw:
            lines.append(cur)
            cur = [u]
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def layout(font, text, maxw, ayah=None):
    us = units(text, ayah)
    lines = wrap(font, us, maxw)
    # no lonely short last line: the lines above stay full, and the last two share their words
    if len(lines) >= 2:
        prev, last = lines[-2], lines[-1]
        while length(font, join(last)) < 0.40 * maxw and len(prev) > 1:
            cand_prev, cand_last = prev[:-1], [prev[-1]] + last
            if length(font, join(cand_last)) > maxw or length(font, join(cand_prev)) < length(font, join(cand_last)):
                break
            prev, last = cand_prev, cand_last
        lines[-2], lines[-1] = prev, last
    return [join(l) for l in lines]


def metrics(font, lines):
    """Ink extents of the lines relative to their right/baseline anchor."""
    top = bot = 0
    left = right = 0
    for s in lines:
        x0, y0, x1, y1 = font.getbbox(rtl(s), direction="rtl", language="ar", anchor="rs")
        top, bot = min(top, y0), max(bot, y1)
        left, right = min(left, x0), max(right, x1)
    return left, top, right, bot


def draw_mask(font, lines, width_px, pad_px, asc_px, desc_px, pitch_px):
    """Greyscale mask: white ink on black. Returns (image, ink_bbox)."""
    h = int(round(asc_px + (len(lines) - 1) * pitch_px + desc_px))
    im = Image.new("L", (width_px, h), 0)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        d.text((width_px - pad_px, asc_px + i * pitch_px), rtl(s), font=font, fill=255, direction="rtl", language="ar", anchor="rs")
    return im, im.getbbox()


def render(font_path, text, ayah, width_pt, size_pt, pitch_em, margin_px=3):
    """One ayah as a tight greyscale mask at 3x. Returns (mask, number_of_lines)."""
    px = int(round(size_pt * SCALE))
    font = font_at(font_path, px)
    W = int(round(width_pt * SCALE))
    pad = int(round(0.5 * px))                      # working room at the sides; trimmed away below
    room = W - 2 * margin_px
    measure = room - 0.06 * px
    canvas_w = W + 2 * pad
    for _ in range(12):                               # ink can overhang the advance a little: narrow until it fits
        lines = layout(font, text, measure, ayah)
        l, t, r, b = metrics(font, lines)
        mask, ink = draw_mask(font, lines, canvas_w, pad, -t + 12, b + 12, pitch_em * px)
        x0, y0, x1, y1 = ink
        if x1 - x0 <= room:
            break
        measure -= 0.05 * px
    else:
        raise SystemExit("ink wider than the room: %s %s" % (ayah, x1 - x0))
    mask = mask.crop((x0 - margin_px, y0 - margin_px, x1 + margin_px, y1 + margin_px))
    return mask, len(lines)


def to_rgba(mask, rgb=(255, 255, 255)):
    im = Image.new("RGBA", mask.size, rgb + (0,))
    im.putalpha(mask)
    return im
