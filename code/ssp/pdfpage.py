"""What is on one page of the SSP PDFs, in reading direction.

The English web edition was typeset with LaTeX, so the text layer holds every
swara, octave dot, gamaka symbol and syllable with its position. Accents are
separate characters (a macron before its vowel, a dot under the letter it
follows); they are put back on their letters here. Kaala lines and a few
marks (fermata, braces) are drawings; the segno is a small picture.
"""
from dataclasses import dataclass, field

import fitz

ABOVE_ACCENTS = {"˙": "dot", "¨": "dots", "¯": "macron", "´": "acute", "˜": "tilde"}
SYMBOL_FONTS = ("MSAM", "CMSY", "CMSS", "CMMI", "CMMIB", "CMR", "LCIRCLE", "bbding", "CMBSY")


@dataclass
class Glyph:
    """A letter, digit or symbol, with the accents that belong to it."""
    c: str
    font: str
    size: float
    x0: float
    y0: float
    x1: float
    y1: float
    oy: float                       # baseline
    marks: dict = field(default_factory=dict)

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2

    @property
    def bold(self):
        return "Bold" in self.font

    @property
    def italic(self):
        return "Ital" in self.font

    @property
    def text_font(self):
        return not self.font.startswith(SYMBOL_FONTS)


@dataclass
class Page:
    number: int                     # 1-based page of the PDF
    width: float
    height: float
    glyphs: list
    hlines: list                    # (x0, x1, y)
    curves: list                    # fitz.Rect of small curved drawings
    tall: list                      # fitz.Rect of tall curved drawings (braces)
    images: list                    # fitz.Rect
    vlines: list                    # (x, y0, y1): short upright strokes
    rotated: bool
    used_lines: set = field(default_factory=set)


def frame(page):
    """The text direction most characters use, and a function that turns a
    page point into reading coordinates (x to the right, y down)."""
    counts = {}
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            d = tuple(round(v) for v in line["dir"])
            counts[d] = counts.get(d, 0) + sum(len(s["text"]) for s in line["spans"])
    main = max(counts, key=counts.get) if counts else (1, 0)
    w, h = page.rect.width, page.rect.height
    if main == (0, -1):
        return main, (lambda x, y: (h - y, x)), h, w
    if main == (0, 1):
        return main, (lambda x, y: (y, w - x)), h, w
    return (1, 0), (lambda x, y: (x, y)), w, h


def box(points, turn):
    pts = [turn(*p) for p in points]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return fitz.Rect(min(xs), min(ys), max(xs), max(ys))


def read(page):
    direction, turn, width, height = frame(page)
    raw = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            if tuple(round(v) for v in line["dir"]) != direction:
                continue            # running heads on a turned page
            for span in line["spans"]:
                for ch in span["chars"]:
                    if ch["c"] == " ":
                        continue
                    b = box([(ch["bbox"][0], ch["bbox"][1]), (ch["bbox"][2], ch["bbox"][3])], turn)
                    oy = turn(*ch["origin"])[1]
                    raw.append(Glyph(ch["c"], span["font"], span["size"], b.x0, b.y0, b.x1, b.y1, oy))
    glyphs = attach_accents(raw)

    hlines, curves, tall, vlines = [], [], [], []
    for path in page.get_drawings():
        has_curve = any(item[0] == "c" for item in path["items"])
        for item in path["items"]:
            if item[0] == "l":
                r = box([item[1], item[2]], turn)
                if r.height < 0.4 and r.width > 1.5:
                    hlines.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
                elif r.width < 0.4 and 6 < r.height < 24:
                    vlines.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
            elif item[0] == "re" and not has_curve:
                r = box([item[1].tl, item[1].br], turn)
                if r.height < 1.3 and r.width > 1.5:
                    hlines.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
        if has_curve:
            r = box([path["rect"].tl, path["rect"].br], turn)
            (tall if r.height > 14 else curves).append(r)
    images = [box([fitz.Point(i["bbox"][0], i["bbox"][1]), fitz.Point(i["bbox"][2], i["bbox"][3])], turn)
              for i in page.get_image_info()]
    return Page(page.number + 1, width, height, glyphs, hlines, curves, tall, images, vlines, direction != (1, 0))


def attach_accents(raw):
    """Put each accent on the letter it sits over or under."""
    letters = [g for g in raw if g.c not in ABOVE_ACCENTS and g.c != "."]
    out = list(letters)
    rows = {}                       # letters by height on the page, for speed
    for g in letters:
        if g.text_font and g.c.isalpha():
            rows.setdefault(int(g.oy // 2), []).append(g)

    def host(accent, below):
        best, score = None, 0
        key = int(accent.oy // 2)
        near = [g for k in range(key - 4, key + 3) for g in rows.get(k, ())
                if g.x0 - 1 <= accent.cx <= g.x1 + 1]
        for g in near:
            if abs(g.oy - accent.oy) > (7 if below else 4):
                continue
            overlap = min(g.x1, accent.x1) - max(g.x0, accent.x0)
            inside = g.x0 - 0.6 <= accent.cx <= g.x1 + 0.6
            if not inside:
                continue
            s = overlap - abs(g.oy - accent.oy) * 0.01
            if best is None or s > score:
                best, score = g, s
        return best

    for g in raw:
        if g.c in ABOVE_ACCENTS:
            h = host(g, False)
            if h is not None:
                key = ABOVE_ACCENTS[g.c]
                h.marks[key] = h.marks.get(key, 0) + 1
                continue
            out.append(g)           # a free accent: keep as text
        elif g.c == ".":
            h = host(g, True)
            # A full stop follows its letter; a dot below sits under it.
            if h is not None and (g.oy - h.oy > 1.2 or h.x0 + 0.3 <= g.cx <= h.x1 - 0.3):
                h.marks["below"] = h.marks.get("below", 0) + 1
                continue
            out.append(g)
    out.sort(key=lambda g: (round(g.oy), g.x0))
    return out
