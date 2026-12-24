"""Reading the notation lines of a scanned page: where each swara, octave
dot, underline, arc, kampita, bar and syllable is, and which swara each
letter is, by likeness to letters already checked (templates.npz, made from
checked songs by `python -B code/shataka/read.py learn`).

The book is printed in one typeface, so a letter looks the same throughout.
What is not sure is said so ("doubt"): a letter unlike any known one, a
dot that may be a speck. The tala, scale and lyric checks in shataka.py then
catch what this gets wrong.
"""
import io
import json
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates.npz"
BOOK = Path(r"G:\Keerthi\carnatic_song_lyrics\books\BkKn-B-Venkateshacharya-Purandara-Dāsara-Kṛti-Śataka-0162.Pdf")
INK = 140
SIZE = (20, 26)                 # a letter's picture (columns, rows), scaled, for comparing


SKEW = HERE / "skew.json"         # page -> degrees it is turned back by
_skew = None


def skew_of(gray):
    """How far a page is tilted: the turn that makes its rows of text sharpest."""
    small = (gray[::2, ::2] < INK).astype(np.float32)
    best = None
    for a in np.arange(-3, 3.01, 0.1):
        prof = ndimage.rotate(small, a, reshape=False, order=1).sum(1)
        s = float((np.diff(prof) ** 2).sum())
        if best is None or s > best[0]:
            best = (s, round(float(a), 1))
    return best[1]


def page_gray(doc, pdf_page):
    """The page picture (from 1), grey, turned straight if it was scanned
    tilted by 0.7 degrees or more (less does not disturb the reading)."""
    global _skew
    page = doc[pdf_page - 1]
    data = doc.extract_image(page.get_images()[0][0])
    gray = np.array(Image.open(io.BytesIO(data["image"])).convert("L"))
    if _skew is None:
        _skew = json.loads(SKEW.read_text(encoding="utf-8")) if SKEW.exists() else {}
    key = str(pdf_page)
    if key not in _skew:
        _skew[key] = skew_of(gray)
        SKEW.write_text(json.dumps(_skew, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    angle = _skew[key]
    if abs(angle) >= 0.7:
        gray = ndimage.rotate(gray, angle, reshape=False, order=1, cval=255)
    return gray


def page_ink(doc, pdf_page):
    """The page picture (from 1) as True where there is ink."""
    return page_gray(doc, pdf_page) < INK


def runs(mask, gap=0, minlen=1):
    out, start, last = [], None, None
    for x, v in enumerate(mask):
        if v:
            if start is None:
                start = x
            elif x - last > gap + 1:
                if last - start + 1 >= minlen:
                    out.append((start, last))
                start = x
            last = x
    if start is not None and last - start + 1 >= minlen:
        out.append((start, last))
    return out


def bands(ink, x0=0, x1=None):
    """Rows of text: (y0, y1), from where the page has ink."""
    rows = ink[:, x0:x1].sum(1) > 2
    return [(a, b + 1) for a, b in runs(rows, gap=3) if b - a >= 4]


def underlines(ink, y0, y1, below=None):
    """Kaala lines in rows below..y1 (they run under the letters; ಸಾ's flat
    top is as long and thin as one): [(y, x0, x1)], and the ink without them."""
    found = []
    clean = ink.copy()
    y1 = min(y1, ink.shape[0])
    for y in range(below if below is not None else y0, y1):
        for a, b in runs(ink[y], gap=1, minlen=40):
            # a line is thin: little ink just above and below along it
            near = ink[max(0, y - 6):y + 7, a:b + 1].sum(0).mean()
            if near < 9:
                found.append((y, a, b))
    lines = []
    for y, a, b in sorted(found):
        for ln in lines:
            if abs(ln[0] - y) <= 3 and a <= ln[2] + 3 and b >= ln[1] - 3:
                ln[1], ln[2] = min(ln[1], a), max(ln[2], b)
                ln[3].append(y)
                break
        else:
            lines.append([y, a, b, [y]])
    out = []
    for y, a, b, ys in lines:
        for yy in range(max(min(ys) - 2, 0), min(max(ys) + 3, ink.shape[0])):
            clean[yy, a:b + 1] = False
        out.append((int(np.median(ys)), a, b))
    return out, clean


class Blob:
    def __init__(self, x0, y0, x1, y1, mask):
        self.x0, self.y0, self.x1, self.y1, self.mask = x0, y0, x1, y1, mask

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def h(self):
        return self.y1 - self.y0

    @property
    def area(self):
        return int(self.mask.sum())

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2

    @property
    def cy(self):
        return (self.y0 + self.y1) / 2


def blobs(ink, y0, y1):
    lab, n = ndimage.label(ink[y0:y1])
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = lab[sl] == i
        out.append(Blob(sl[1].start, y0 + sl[0].start, sl[1].stop, y0 + sl[0].stop, m))
    return out


def is_dot(b):
    return 4 <= b.w <= 10 and 4 <= b.h <= 10 and abs(b.w - b.h) <= 3 and b.area >= 12


class Glyph:
    """A letter or sign of the swara row: its parts and what is above or below."""

    def __init__(self, parts):
        self.parts = parts
        self.x0 = min(p.x0 for p in parts)
        self.x1 = max(p.x1 for p in parts)
        self.y0 = min(p.y0 for p in parts)
        self.y1 = max(p.y1 for p in parts)
        self.octave = 0
        self.label = None
        self.score = None
        self.kampita = False
        self.doubts = []

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2

    def picture(self, ink):
        return ink[self.y0:self.y1, self.x0:self.x1]


LETTER_H = 31                   # a swara letter's height, ascender to foot


def core_band(ink, y0, y1):
    """Where the letters of a swara row are. Arcs above can carry as much ink
    as the letters, so the foot of the letters is found and the band is a
    letter's height above it."""
    prof = ink[y0:y1].sum(1)
    if not prof.max():
        return y0, y1
    rows = np.where(prof > 0.25 * prof.max())[0]
    bottom = y0 + rows.max() + 1
    return bottom - LETTER_H, bottom


def swara_row(ink, y0, y1, x0=0, x1=None):
    """The glyphs of one swara row (y0..y1 holds its arcs and underlines),
    with octave dots, arcs and kampita lines worked out."""
    lines, clean = underlines(ink, y0, y1, below=y0 + (y1 - y0) * 3 // 5)
    sub = clean[:, x0:x1] if x1 else clean[:, x0:]
    parts = [Blob(b.x0 + x0, b.y0, b.x1 + x0, b.y1, b.mask) for b in blobs(sub, y0, y1)]
    parts = [p for p in parts if p.area >= 6]
    # the letters' band: the median top and foot of letter-sized shapes
    tall = [p for p in parts if not is_dot(p) and 18 <= p.h <= 40]
    if tall:
        top = int(np.median([p.y0 for p in tall]))
        bottom = int(np.median([p.y1 for p in tall]))
    else:
        top, bottom = core_band(clean, y0, y1)
    above, dots, body = [], [], []
    cut_at = top - 7                    # a letter's hook (ಧ) reaches a few rows above
    for p in parts:
        if p.y0 >= bottom + 6 and not is_dot(p):
            continue                    # what is left of an underline
        if is_dot(p):
            dots.append(p)
        elif p.y1 <= top - 1 and p.area >= 15:
            above.append(p)             # arc, kampita or a small sign (ˇ), on its own
        elif p.y1 <= top + 3 and p.area < 15:
            continue                    # a sliver off a letter's top
        elif p.y0 < cut_at and p.mask[:max(cut_at - p.y0, 1)].sum() >= 8:
            # an arc (or a piece of one) that touches a letter: cut it off above the letters
            cut = cut_at - p.y0
            upper, lower = p.mask[:max(cut, 1)], p.mask[max(cut, 1):]
            cols = np.where(upper.any(0))[0]
            if cols[-1] - cols[0] < 12 or upper.sum() < 25:
                body.append(p)          # only a letter's hook reaching up
                continue
            upper = upper[:, cols[0]:cols[-1] + 1]
            above.append(Blob(p.x0 + cols[0], p.y0, p.x0 + cols[-1] + 1, p.y0 + upper.shape[0], upper))
            if not lower.any():
                continue
            lab, n = ndimage.label(lower)
            for i, sl in enumerate(ndimage.find_objects(lab), 1):
                m = lab[sl] == i
                if m.sum() >= 6:
                    body.append(Blob(p.x0 + sl[1].start, p.y0 + cut + sl[0].start,
                                     p.x0 + sl[1].stop, p.y0 + cut + sl[0].stop, m))
        else:
            body.append(p)
    # letters: body parts that overlap or nearly touch side by side
    body.sort(key=lambda b: b.x0)
    groups = []
    for b in body:
        if groups and b.x0 <= max(g.x1 for g in groups[-1]) + 9:
            groups[-1].append(b)
        else:
            groups.append([b])
    glyphs = [Glyph(g) for g in groups]
    # specks of dust are not letters (a bar is thin but tall)
    glyphs = [g for g in glyphs if sum(p.area for p in g.parts) >= 40 or g.y1 - g.y0 >= 20]
    for g in glyphs:
        g.top, g.bottom = top, bottom
    # dots: above a letter tara, below it mandra, inside it part of it
    for d in dots:
        if any(abs(d.cy - y) <= 5 for y, a, b in lines) or d.cy > bottom + 12:
            continue                    # the end of an underline, or a speck below
        under = [g for g in glyphs if g.x0 - 3 <= d.cx <= g.x1 + 3]
        if not under:
            continue
        g = min(under, key=lambda g: abs(g.cx - d.cx))
        body_top = min(p.y0 for p in g.parts)
        body_bottom = max(p.y1 for p in g.parts)
        # a tara dot is centred from 7 rows above the row's letter band to 3
        # below its top; ಪ's curl printed apart, and ಸಾ's, sit 5 or more below
        rel = d.cy - top
        if 2.5 < rel < 6:
            g.doubts.append("ಬಿಂದು ತಾರ ಸ್ಥಾಯಿಯದೋ ಅಕ್ಷರದ ಭಾಗವೋ? / dot: tara, or part of the letter?")
        if rel <= 3.5:
            g.octave = 1
        elif d.y0 >= body_bottom - 2:
            g.octave = -1
        else:
            g.parts.append(d)
    # arcs and kampita; an arc is often printed broken: pieces side by side
    # at about the same height are one mark
    above.sort(key=lambda b: b.x0)
    joined = []
    for a in above:
        last = joined[-1] if joined else None
        if last and a.x0 <= last.x1 + 10 and abs(a.y0 - last.y0) <= 12:
            x0, y0n = min(last.x0, a.x0), min(last.y0, a.y0)
            x1, y1n = max(last.x1, a.x1), max(last.y1, a.y1)
            m = np.zeros((y1n - y0n, x1 - x0), bool)
            for b in (last, a):
                m[b.y0 - y0n:b.y1 - y0n, b.x0 - x0:b.x1 - x0] |= b.mask
            joined[-1] = Blob(x0, y0n, x1, y1n, m)
        else:
            joined.append(a)
    marks = []
    for a in joined:
        if a.w < 24 and a.h >= 10:
            kind = "sign"               # a small mark above one letter (ˇ)
        else:
            kind = "kampita" if a.h <= 9 else "arc"
        if kind == "arc":
            # an arc ends over its last letter, sometimes just short of its middle
            covered = [g for g in glyphs if a.x0 - 6 <= g.cx and g.x0 <= a.x1 - 4]
        else:
            covered = [g for g in glyphs if a.x0 - 6 <= g.cx <= a.x1 + 6]
        if covered:
            marks.append((kind, a, covered))
    return {"glyphs": glyphs, "underlines": lines, "marks": marks, "top": top, "bottom": bottom}


def picture_vector(pic):
    img = Image.fromarray((pic * 255).astype(np.uint8)).resize(SIZE, Image.BILINEAR)
    v = np.asarray(img, dtype=np.float32) / 255
    return v.ravel()


def features(g, ink):
    """The letter in a frame set by its row, not by its own size: a hook above
    (ಧ) or a tail below the foot (ಧ) stays where it is, so ಪ and ಧ differ."""
    pic = ink[g.top - 9:g.bottom + 13, g.x0:g.x1]
    return picture_vector(pic), np.array([g.x1 - g.x0], dtype=np.float32)


class Templates:
    def __init__(self, path=TEMPLATES):
        data = np.load(path, allow_pickle=True)
        self.vecs, self.sizes, self.labels = data["vecs"], data["sizes"], list(data["labels"])

    def classify(self, g, ink, labels=True):
        """(label, distance, margin to the next other label). labels=False:
        not a section label ("P." ...), which only stand before a line's first bar."""
        v, size = features(g, ink)
        d_pic = np.abs(self.vecs - v).mean(1)
        d_size = np.abs(self.sizes - size).sum(1) / 60
        d = d_pic + d_size
        if not labels:
            d = d + np.array([9.0 if l.endswith(".") else 0.0 for l in self.labels])
        order = np.argsort(d)
        best = order[0]
        second = next((i for i in order[1:] if self.labels[i] != self.labels[best]), None)
        margin = (d[second] - d[best]) if second is not None else 1.0
        return self.labels[best], float(d[best]), float(margin)


def sahitya_row(ink, y0, y1, x0=0, x1=None, gap=10):
    """Syllables under the swaras: [(x0, x1)] of each, in order."""
    sub = ink[y0:y1, x0:x1] if x1 else ink[y0:y1, x0:]
    cols = sub.sum(0) > 0
    return [(a + x0, b + x0 + 1) for a, b in runs(cols, gap=gap)]


def item_label(it):
    """The template label of a data item."""
    if "bar" in it:
        return "||" if it["bar"] == "||" else "|"
    if "rest" in it:
        return "x"
    if "dot" in it:
        return "hold"
    return it["s"]


def clean(vecs, sizes, labels, rounds=4):
    """Drop samples learned under a wrong label (a line whose glyphs slipped
    by one against its items): those whose nearest neighbours say otherwise."""
    labels = np.array(labels)
    for _ in range(rounds):
        keep = np.ones(len(labels), bool)
        for i in range(len(labels)):
            d = np.abs(vecs - vecs[i]).mean(1) + np.abs(sizes - sizes[i]).sum(1) / 60
            d[i] = 9
            near = labels[np.argsort(d)[:5]]
            same = (labels == labels[i]).sum()
            if same > 5 and (near == labels[i]).sum() < 3:
                keep[i] = False
            elif same <= 5 and d.min() < 0.06 and (near == labels[i]).sum() == 0:
                keep[i] = False
        if keep.all():
            break
        print(f"  dropped {(~keep).sum()} samples with a doubtful label")
        vecs, sizes, labels = vecs[keep], sizes[keep], labels[keep]
    return vecs, sizes, list(map(str, labels))


def learn(numbers, out=TEMPLATES):
    """Templates from checked songs: each line's glyphs, matched in order to
    its items. A line whose glyph count differs is left out (and said so)."""
    sys.path.insert(0, str(HERE))
    import shataka
    doc = fitz.open(BOOK)
    vecs, sizes, labels = [], [], []
    heads = {"ಪಲ್ಲವಿ": "P.", "ಅನುಪಲ್ಲವಿ": "A.", "ಚರಣ": "C."}
    for number in numbers:
        data = shataka.load(number)
        section = None
        for b in data["blocks"]:
            if "heading" in b:
                section, first = heads.get(b["heading"]), True
            if "line" not in b or "page" not in b:
                continue
            ink = page_ink(doc, b["page"])
            if "rows" in b:             # the rows the reader read
                row = swara_row(ink, *b["rows"])
            else:                       # typed by hand: from the underline
                u = b["y"][0] + 105
                row = swara_row(ink, u - 78, u + 6)
            wanted = [item_label(it) for it in b["line"]]
            glyphs = row["glyphs"]
            # a section label ("ಪ." "ಅ." "ಚ.") comes before the first bar of its first line
            extra = glyphs[:len(glyphs) - len(wanted)] if len(glyphs) > len(wanted) else []
            if extra and first and section and len(extra) == 1:
                v, size = features(extra[0], ink)
                vecs.append(v)
                sizes.append(size)
                labels.append(section)
            first = False
            glyphs = glyphs[len(extra):]
            if len(glyphs) != len(wanted):
                print(f"  song {number} page {b['page']} y{b['y'][0]}: {len(glyphs)} glyphs, {len(wanted)} items")
                continue
            for g, lab in zip(glyphs, wanted):
                v, size = features(g, ink)
                vecs.append(v)
                sizes.append(size)
                labels.append(lab)
    vecs, sizes, labels = clean(np.array(vecs), np.array(sizes), labels)
    np.savez(out, vecs=np.array(vecs), sizes=np.array(sizes), labels=np.array(labels))
    print(f"{len(labels)} templates: " + ", ".join(f"{l} {labels.count(l)}" for l in sorted(set(labels))))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["learn"]:
        learn(sys.argv[2:] or ["2"])
