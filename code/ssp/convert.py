"""Convert the notation of Sangita Sampradaya Pradarshini into code/ssp/data.

    python -B code/ssp/convert.py [PDF folder] [composition id ...]
    python -B code/ssp/convert.py PAP           (only Prathamabhyasa Pustakamu)
    python -B code/ssp/convert.py APP           (only the appendix, ssp_append.pdf)

Subbarama Dikshitar's Prathamabhyasa Pustakamu, in the same edition and type,
is read the same way; its pieces have ids "P2.1.1" (see PAP_SECTIONS).

Reads the English web edition (Swami and Vidya Jayaraman, three LaTeX PDFs)
and writes one JSON file per composition, every swara with its octave, kaala
lines, gamaka symbols and the syllable sung on it, exactly as printed. The
Kannada is made from this when the site is built (see kannada.py). A file
whose first line says "checked": true or "edited": true has been checked or
corrected by hand and is left alone. Prints a report of anything it could not read.
"""
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdfpage  # noqa: E402
from store import protected, write  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PDFS = Path(r"G:\Keerthi\carnatic_song_lyrics\SSP")
BOOKS = [("ssp_cakram1-4.pdf", "I"), ("ssp_cakram5-6.pdf", "II"), ("ssp_7to12.pdf", "III"),
         ("prathamAbhyAsa_pustakamu.pdf", "PAP"),
         ("ssp_append.pdf", "A")]        # the appendix (anubandha): pieces "A.1", "B.2"
# Prathamabhyasa Pustakamu: the kind of piece in each section. Sections not
# listed (2.4 tānams, 3.8 maṅgaḷams) are left out, at the user's request
# (24 December 2026). A piece's heading there is "name — raga — tala — composer".
PAP_SECTIONS = {"2.1": "gītam", "2.3": "nōṭṭusvaram", "2.5": "jatīsvaram", "3.1": "kīrtana",
                "3.2": "varṇam", "3.3": "tāna varṇam", "3.4": "kīrtana", "3.5": "padam", "3.6": "daru",
                "3.7": "kīrtana"}

SWARA_LETTERS = set("srgmpdnSRGMPDN")
# Symbols printed above a swara (key on page 19 of volume I).
GAMAKAS = {"⋎": "orikai", "∴": "sphuritam", "∵": "pratyahatam", "✓": "kandippu", "∼": "kampitam",
           "×": "odukkal", "∧": "ravai", "w": "nokku", "⌢": "vali"}
FOOTNOTE_MARKS = set("∗†‡§¶*")
# Printed in a line of swaras and kept as they are.
KNOWN_TEXT = {"/", "\\", "=⇒", "⇒", "⇐", "—", "(", ")", "-", "–", "⋯", "⁞", ",", ";"}
# Left out for now, at the user's request (21 December 2026).
SKIP_TYPES = ("gīta", "gītam", "tāna", "tānam", "sañcāri")
INLINE_SYMBOLS = {"|", "∥", "·", "\\", "↗", "↖", ":", "⌢", "⌣", "⇒", "⇐", "=", "♭", "♮", "•", "#", "◦"}

MACRON = {"a": "ā", "i": "ī", "ı": "ī", "u": "ū", "e": "ē", "o": "ō", "A": "Ā", "I": "Ī", "U": "Ū", "E": "Ē",
          "O": "Ō", "r": "r̄", "l": "l̄"}
DOT = {"m": "ṁ", "n": "ṅ", "M": "Ṁ", "N": "Ṅ", "s": "ṡ", "r": "ṙ", "g": "ġ", "p": "ṗ", "d": "ḋ"}
ACUTE = {"s": "ś", "S": "Ś", "n": "ń", "e": "é", "a": "á", "i": "í", "u": "ú", "o": "ó"}
TILDE = {"n": "ñ", "N": "Ñ", "a": "ã"}
BELOW = {"t": "ṭ", "d": "ḍ", "n": "ṇ", "s": "ṣ", "r": "ṛ", "l": "ḷ", "h": "ḥ", "m": "ṃ", "T": "Ṭ", "D": "Ḍ",
         "N": "Ṇ", "S": "Ṣ", "R": "Ṛ", "L": "Ḷ", "H": "Ḥ", "M": "Ṃ", "z": "ẓ", "k": "ḳ"}
DIAERESIS = {"a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü"}

unknown = Counter()                 # characters met that have no reading


def iast(glyph):
    """The letter as it is printed: accents on, in Unicode."""
    c = "i" if glyph.c == "ı" else glyph.c
    m = glyph.marks
    if m.get("macron"):
        c = MACRON.get(glyph.c, c + "\u0304")
    if m.get("dot"):
        c = DOT.get(c, c + "\u0307")
    if m.get("acute"):
        c = ACUTE.get(c, c + "\u0301")
    if m.get("tilde"):
        c = TILDE.get(c, c + "\u0303")
    if m.get("dots"):
        c = DIAERESIS.get(c, c + "\u0308")
    if m.get("below"):
        base = c[0]
        c = BELOW.get(base, base + "\u0323") + c[1:]
        if m["below"] > 1:
            c += "\u0323"
    return unicodedata.normalize("NFC", c)


# ---------------------------------------------------------------- rows

class Row:
    def __init__(self, glyphs):
        self.glyphs = sorted(glyphs, key=lambda g: g.x0)
        self.oy = sorted(g.oy for g in glyphs)[len(glyphs) // 2]
        self.kind = None
        self.sahitya = None
        self.marks = []             # gamaka symbols above it

    @property
    def x0(self):
        return min(g.x0 for g in self.glyphs)

    @property
    def x1(self):
        return max(g.x1 for g in self.glyphs)

    @property
    def text(self):
        return " ".join(word for word, _ in words(self.glyphs))

    def letters(self):
        return [g for g in self.glyphs if g.text_font and g.c.isalpha()]


def words(glyphs, gap=1.3):
    """Split glyphs at spaces: (text, glyphs) for each word."""
    out, current = [], []
    for g in glyphs:
        if current and g.x0 - current[-1].x1 > gap:
            out.append(current)
            current = []
        current.append(g)
    if current:
        out.append(current)
    return [("".join(iast(g) for g in w), w) for w in out]


def is_gamaka(g):
    if g.c in FOOTNOTE_MARKS:
        return False
    if g.c == "w":
        return g.font.startswith("CMSS")
    if g.c == "⌢":
        return g.font.startswith("CMMI") and not g.font.startswith("CMMIB")
    return g.c in GAMAKAS and not g.text_font


def make_rows(page):
    """Rows of text from top to bottom, and the symbols printed above swaras."""
    main, marks = [], []
    for g in page.glyphs:
        if g.c in FOOTNOTE_MARKS and not g.text_font:
            continue
        if g.font.startswith("LCIRCLE"):
            continue
        if is_gamaka(g):
            marks.append(g)
        else:
            main.append(g)
    cells = []
    if getattr(page, "untangle", False):
        cells, main = table_rows(slides(main, marks))
    rows = [Row(grp) for grp in group_rows(main)]
    for y, k, grp in cells:
        row = Row(grp)
        row.oy = y
        if k == 0 and only_swaras(row):
            row.kind = "swara"
        elif k:
            # (lines of swaras without words may stand as close as this)
            letters = [g for g in grp if g.text_font and g.c.isalpha() and not g.bold]
            bare = len(letters) >= 6 and all(g.c in SWARA_LETTERS and not g.marks.get("macron") for g in letters)
            row.kind = "swara" if bare else "text"
        rows.append(row)
    rows.sort(key=lambda r: r.oy)
    return rows, marks


def group_rows(main):
    """Glyphs of one height are a row."""
    # Rows are found from the letters alone: bars and dots of two rows can sit
    # at heights between them. (LaTeX lowers a whole column a little when a
    # mark sits above it, so a row's letters need not share one baseline.)
    letters = sorted((g for g in main if g.text_font and g.c.isalnum()), key=lambda g: g.oy)
    groups, current = [], []
    for g in letters:
        if current and g.oy - current[-1].oy > 5:
            groups.append(current)
            current = []
        current.append(g)
    if current:
        groups.append(current)
    others = [g for g in main if not (g.text_font and g.c.isalnum())]
    for g in others:
        best = None
        for grp in groups:
            if grp[0].oy - 6 <= g.oy <= grp[-1].oy + 6 and (best is None or
                                                            abs(mid(grp) - g.oy) < abs(mid(best) - g.oy)):
                best = grp
        if best is None:
            groups.append([g])
        else:
            best.append(g)
    return groups


ROW = 12                            # from one row of a line to the next, in points


def clusters_of(glyphs, gap):
    out = []
    for g in sorted(glyphs, key=lambda g: g.oy):
        if out and g.oy - out[-1][-1].oy <= gap:
            out[-1].append(g)
        else:
            out.append([g])
    return out


def cue_end(glyphs, i):
    """Where the bracket opened at i closes, if it holds words and not swaras."""
    for j in range(i + 1, min(i + 40, len(glyphs))):
        if glyphs[j].c in "|\u2225":
            return None
        if glyphs[j].c == ")":
            inside = [g for g in glyphs[i + 1:j] if g.c.isalpha()]
            return j if any(g.c not in SWARA_LETTERS or g.marks.get("macron") for g in inside) else None
    return None


def only_swaras(row):
    """Is this a row of swaras, leaving out words in brackets that show where
    to resume, as in "S n D p (carana)"?"""
    letters, i = [], 0
    while i < len(row.glyphs):
        g = row.glyphs[i]
        end = cue_end(row.glyphs, i) if g.c == "(" else None
        if end:
            i = end
        elif g.text_font and g.c.isalpha():
            letters.append(g)
        i += 1
    other = sum(g.c not in SWARA_LETTERS or bool(g.marks.get("macron")) for g in letters)
    return len(letters) > 0 and other * 3 <= len(letters)


def slides(main, marks):
    """The PDF prints "bs" for a slide in a few places (the LaTeX command
    \\bs without its backslash): put the sign back. "ul" (underline) before a
    swara and "quad" (a space) are such commands too, and are left out;
    "nokku" before a swara is the sign over it, and "eye" is a tie."""
    row = sorted(main, key=lambda g: (round(g.oy), g.x0))
    drop = set()
    for i in range(len(row) - 2):
        run = row[i:i + 4]
        text = "".join(g.c for g in run)
        if any(y.x0 - x.x1 > 1.3 or abs(y.oy - x.oy) > 1 for x, y in zip(run[:3], run[1:3])):
            continue
        if text[:3] == "eye" and (len(run) < 4 or run[3].x0 - run[2].x1 > 1.3 or abs(run[3].oy - run[2].oy) > 1):
            run[0].c, run[0].font = "⌢", "CMMIB10"      # \\eye: the two halves of a tie
            drop.update(id(g) for g in run[1:3])
        elif text == "quad":
            drop.update(id(g) for g in run)
        elif text == "segn" and i + 4 < len(row) and row[i + 4].c == "o":
            row[i].c, row[i].font = "§", "segno"
            row[i].oy = min(row, key=lambda g: (abs(g.oy - row[i].oy) < 7 and g.c in SWARA_LETTERS and g.text_font
                                                and g not in row[i:i + 5]) and abs(g.x0 - row[i].x0) or 1e6).oy
            drop.update(id(g) for g in row[i + 1:i + 5])
        elif re.match("ul[SRGMPDN]", text) or re.match("ul[srgmpdn]", text) and (
                len(run) < 4 or run[3].x0 - run[2].x1 > 1.3 or abs(run[3].oy - run[2].oy) > 1):
            drop.update(id(g) for g in run[:2])
        elif text == "nokk" and i + 5 < len(row) and row[i + 4].c == "u" and row[i + 5].c in SWARA_LETTERS:
            under = row[i + 5]
            marks.append(pdfpage.Glyph("w", "CMSS8", 8, under.x0, under.y0 - 8, under.x1, under.y0, under.oy - 8))
            drop.update(id(g) for g in row[i:i + 5])
    for b, s, after in zip(row, row[1:], row[2:]):
        if (b.c == "b" and s.c == "s" and b.text_font and s.text_font and s.x0 - b.x1 < 1 and abs(s.oy - b.oy) < 1
                and after.c in SWARA_LETTERS and after.x0 - s.x1 > 1 and not s.marks):
            b.c, b.x1 = "\\", s.x1
            drop.add(id(s))
    return [g for g in main if id(g) not in drop]


def table_rows(main):
    """The lines of notation in the appendix, read column by column.

    A line there is a table: the bars divide it into columns, and each column
    holds its swaras over its sahitya, one row for each verse. LaTeX often sets
    one column several points lower than the next, so that its swaras stand
    level with the sahitya beside them. So a row is not found by height alone:
    the letters go by their distance from the swaras of their own column.

    Returns (height, row of the line, glyphs) for each row, and what is left over."""
    taken, result = set(), []
    for band in clusters_of([g for g in main if g.c in "|\u2225"], 14):
        top, bottom = band[0].oy, band[-1].oy
        inside = [g for g in main if id(g) not in taken and g.size < 11.5 and top - 8 <= g.oy <= bottom + 14]
        edges = []
        for x in sorted(g.cx for g in band):
            if not edges or x - edges[-1] > 4:
                edges.append(x)

        def column(g):
            return sum(1 for x in edges if x < g.cx - 2)

        columns = defaultdict(list)
        for g in inside:
            if g.text_font and g.c.isalpha() and g.size > 8.6:
                columns[column(g)].append(g)
        if not columns:
            continue
        columns = {number: clusters_of(glyphs, 4.5) for number, glyphs in columns.items()}
        start = min(clusters[0][0].oy for clusters in columns.values())
        place, anchors = {}, {}     # the row of each letter: 0 for the swaras
        bars = max(sum(abs(x.cx - g.cx) < 2 for x in band) for g in band)
        for number, clusters in columns.items():
            first, k = clusters[0], -1
            # (a column with words only is measured from the line itself)
            # Letters of swaras alone are swaras, however low, unless a dot or
            # a tie stands over them: then they are a syllable ("m").
            swaras = (all(g.c in SWARA_LETTERS for g in first)
                      and (len(clusters) > 1 or first[0].oy - start < 9.5 or not any(
                          g.c in "·⌢⌣" and not is_gamaka(g) and column(g) == number and first[0].oy - g.oy > 9
                          for g in inside)))
            anchor = first[0].oy if swaras or first[0].oy == start else start
            anchors[number] = anchor
            for n, cluster in enumerate(clusters):
                if n and cluster[0].oy - clusters[n - 1][0].oy < 9 and all(
                        g.c in SWARA_LETTERS for g in cluster + clusters[n - 1]):
                    pass                        # part of the swaras, set lower
                else:
                    far = round((cluster[0].oy - anchor) / ROW)
                    if 1 < bars <= far and n == len(clusters) - 1:
                        far = bars - 1          # words set well below: no more rows than bars
                    k = max(k + 1, far)
                place.update({id(g): k for g in cluster})
        depth = max(place.values()) + 1
        numbers = [g for g in inside if g.c.isdigit()]
        heights = [c[0].oy for c in clusters_of(numbers, 5)]
        bare = {k for k in range(depth) if all(x.c in SWARA_LETTERS or x.bold for x in inside if place.get(id(x)) == k)
                and sum(place.get(id(x)) == k for x in inside) >= 6}
        dots = defaultdict(list)
        for g in sorted(inside, key=lambda g: g.oy):
            if g.c not in "|∥" and column(g) not in anchors and not any(abs(h - g.oy) < 3 for h in dots[column(g)]):
                dots[column(g)].append(g.oy)
        for g in sorted(inside, key=lambda g: (round(g.oy), g.x0)):
            if id(g) in place:
                continue
            before = [x for x in numbers if g.c == "." and abs(x.oy - g.oy) < 0.5 and -1 < g.x0 - x.x1 < 3]
            if before and id(before[0]) in place:
                k = place[id(before[0])]        # the "." stays with its number
            elif g.c.isdigit():
                # The numbers of verses stand in a column of their own, which
                # may be set low too: they go by their order, first to first.
                # A number by itself goes on the swaras.
                k = 0
                if 1 < len(heights) < depth:
                    k = 1 + min(range(len(heights)), key=lambda i: abs(heights[i] - g.oy))
            elif g.c in "|∥":
                # Bars stand one over the other, one for each row, sometimes a
                # little to the side.
                stack = clusters_of([x for x in band if abs(x.cx - g.cx) < 10], 5)
                k = next(n for n, level in enumerate(stack) if any(x is g for x in level))
                if k >= depth:
                    taken.add(id(g))            # the bar of a row that is empty
                    continue
            else:
                number = column(g)
                if number in anchors:
                    k = round((g.oy - anchors[number]) / ROW)
                else:                           # no letters here: rows of dots
                    k = [abs(h - g.oy) < 3 for h in dots[number]].index(True)
                k = max(0, min(depth - 1, k))
                if k and k not in bare and g.c in "⌢⌣/\\§":
                    k = 0                       # signs of the swaras, set low
            place[id(g)] = k
        for k in range(depth):
            row = [g for g in inside if place.get(id(g)) == k]
            if row:
                result.append((start + ROW * k, k, row))
                taken.update(id(g) for g in row)
    return result, [g for g in main if id(g) not in taken]


def mid(group):
    return (group[0].oy + group[-1].oy) / 2


def classify(row):
    letters = row.letters()
    big = [g for g in row.glyphs if g.text_font and g.size >= 11.5]
    # (a row of the laghu signs that begin a line of the appendix is no title)
    if big and sum(g.c.isalpha() and g.text_font for g in big) >= 3 and sum(g.bold for g in big) >= len(big) * 0.6 and len(big) >= len(row.glyphs) * 0.5:
        return "title"
    if letters and all(g.size <= 8.6 for g in letters):
        return "small"
    swara = [g for g in letters if g.c in SWARA_LETTERS and not g.bold]
    others = [g for g in letters if g.c not in SWARA_LETTERS or g.bold]
    bars = [g for g in row.glyphs if g.c in "|∥"]
    if swara and len(others) <= max(0, len(swara) // 12) and not any(g.marks.get("macron") for g in letters):
        # A line of sahitya that happens to be only "m" with dots: they sit right
        # under a swara line and have no bars of their own.
        return "swara"
    if bars and swara and len(swara) >= 3 * len(others):
        return "swara"
    return "text"


# ---------------------------------------------------------------- compositions

HEADING = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
APPENDIX_HEADING = re.compile(r"^([AB])\.(\d+)$")   # "A.1", "B.2"
RAGA_HEADING = re.compile(r"^(\d+)\.(\d+)$")


def page_rows(page):
    rows, marks = make_rows(page)
    keep = []
    for row in rows:
        if not page.rotated and (row.oy < 64 or row.oy > 728):
            continue                # running heads and page numbers
        row.kind = row.kind or classify(row)
        if page.rotated and row.kind == "title" and re.fullmatch(r"page \d+", row.text):
            continue                # the page number of a page turned sideways
        keep.append(row)
    return keep, marks


def scan_book(path, book, pages=None):
    """Every composition in one PDF: its heading and its rows, in order."""
    prefix = "P" if book == "PAP" else ""
    doc = fitz.open(path)
    toc = [(level, title, page) for level, title, page in doc.get_toc()]
    compositions, current = [], None
    raga = {"mela": None, "janya": None}
    for index in (range(pages[0] - 1, pages[1]) if pages else range(doc.page_count)):
        page = pdfpage.read(doc[index])
        page.untangle = True
        rows, marks = page_rows(page)
        footer = mela_of(page)
        if footer:
            raga["mela_footer"] = footer
        just_titled = False
        for row in rows:
            if row.kind == "title":
                text = row.text
                tokens = text.split()
                heading = APPENDIX_HEADING if book == "A" else HEADING
                number = next((heading.match(t) for t in tokens if heading.match(t)), None)
                raga_number = next((RAGA_HEADING.match(t) for t in tokens[:1] if RAGA_HEADING.match(t)), None)
                if number:
                    current = {"id": prefix + ".".join(number.groups()), "book": book, "pdf": path.name,
                               "heading": " ".join(t for t in tokens if not heading.match(t)),
                               "pages": [page.number], "rows": [], "raga": dict(raga), "subtitle": []}
                    compositions.append(current)
                    just_titled = True
                    continue
                if current is not None and just_titled and not raga_number:
                    current["subtitle"].append(text)
                    continue
                if current is not None and plain(text) == plain(current["heading"]):
                    continue        # the heading again, on a page turned sideways
                if book == "A" and plain(text).startswith("laksana"):
                    continue        # an essay on the raga; the notation goes on after it
                if raga_number:
                    raga["janya"] = (".".join(raga_number.groups()), " ".join(tokens[1:]))
                elif re.match(r"^m[eē]ḷa \d+", text):
                    raga["mela"] = text
                current = None
                continue
            just_titled = False
            if current is not None:
                if page.number not in current["pages"]:
                    current["pages"].append(page.number)
                row.page, row.page_marks = page, marks
                current["rows"].append(row)
    return compositions, toc


def mela_of(page):
    """'29. dhīraśaṅkarābharaṇam' from the oval at the foot of the page."""
    low = [g for g in page.glyphs if g.oy > 735 and g.text_font and "Slant" in g.font]
    if not low or page.rotated:
        return None
    text = " ".join(w for w, _ in words(sorted(low, key=lambda g: g.x0)))
    m = re.match(r"^(\d+)\.\s*(.+)$", text)
    return (int(m.group(1)), m.group(2)) if m else None


# ---------------------------------------------------------------- one line of notation

def verse_label(row):
    """'1.' at the start of a row of sahitya, taken off the row."""
    g = row.glyphs
    if len(g) > 2 and g[0].c.isdigit() and g[1].c == "." and g[2].x0 - g[1].x1 > 1.3:
        row.glyphs = g[2:]
        return g[0].c + "."
    return None


def parse_swara_row(row, page, verses):
    """The items of one line: swaras, dots, bars and marks, with syllables."""
    items = []
    pending = {}                    # marks that go on the next swara
    glyphs = row.glyphs
    i = 0
    while i < len(glyphs):
        g = glyphs[i]
        c = g.c
        end = cue_end(glyphs, i) if c == "(" else word_end(glyphs, i)
        if end:
            items.append({"x": " ".join(w for w, _ in words(glyphs[i:end + 1])), "_g": glyphs[end]})
            i = end + 1
            continue
        if g.text_font and c in SWARA_LETTERS and not g.bold:
            if g.size <= 7.6:       # jhanta: the first swara, written small
                pending["jh"] = c
                i += 1
                continue
            note = {"s": c}
            octave = g.marks.get("dot", 0) + 2 * g.marks.get("dots", 0) - g.marks.get("below", 0)
            if octave:
                note["o"] = octave
            if g.italic or g.size < 9.6:
                note["podi"] = 1
            note.update(pending)
            pending = {}
            note["_g"] = g
            note["_cx"] = (note.pop("_x0", g.x0) + g.x1) / 2
            items.append(note)
        elif c == "·" or (c == "." and g.text_font and items and not items[-1].get("label")):
            items.append({"dot": 1, "_g": g})
        elif c == "|" and items and items[-1].get("bar") == "|" and 5 < g.x0 - items[-1]["_g"].x0 < 16:
            pass                                # one bar, set aside from its row
        elif c in "|∥":
            items.append({"bar": "||" if c == "∥" else "|", "_g": g})
        elif c == ":" and not g.text_font and any("bar" in it and g.x0 - it["_g"].x1 < 9 for it in items[-2:]):
            next(it for it in reversed(items) if "bar" in it)["repeat"] = 1
        elif c == ":" and not g.text_font:
            if not (items and items[-1].get("x") == "⁞" and g.x0 - items[-1]["_g"].x0 < 3):
                items.append({"x": "⁞", "_g": g})   # dotted line: a repeat
        elif c in "♮♭" and not g.text_font:
            pending["acc"] = pending.get("acc", "") + c
        elif c == "\\" or (c == "/" and g.text_font):
            pending["pre"] = c
            pending["_x0"] = g.x0
        elif c == "§":                          # the word "segno", for the sign
            items.append({"mark": "segno", "_g": g})
        elif c in "↗↖":
            items.append({"brace": "open" if c == "↗" else "close", "_g": g})
        elif c in "⌢⌣" and g.font.startswith("CMMIB"):
            if not (items and items[-1].get("tie") and abs(items[-1]["_g"].cx - g.cx) < 4):
                items.append({"tie": 1, "_g": g})
        elif c.isdigit() and number_end(glyphs, i) and (g.bold or not items):
            end = number_end(glyphs, i)           # first or second ending, a verse
            items.append({"label": "".join(x.c for x in glyphs[i:end]) + ".", "_g": g})
            i = end
        elif c == "·" and leader_length(glyphs, i) >= 6:
            i += leader_length(glyphs, i) - 1    # dotted leader: a passage left out
            items.append({"x": "⋯", "_g": glyphs[i]})
        elif c == "\x14" or c == "\x16":        # the pencil: see the corrections
            items.append({"fix": "", "_g": g})
        elif c.isdigit() and items and "fix" in items[-1] and g.x0 - items[-1]["_g"].x1 < 2:
            items[-1]["fix"] += c
            items[-1]["_g"] = g
        else:
            if items and "x" in items[-1] and g.x0 - items[-1]["_g"].x1 < 1.3:
                items[-1]["x"] += iast(g) if g.text_font else c
                items[-1]["_g"] = g
            else:
                items.append({"x": iast(g) if g.text_font else c, "_g": g})
            if not g.text_font and c not in INLINE_SYMBOLS:
                unknown[f"{g.font}:{c!r}"] += 1
        i += 1
    if pending:
        items.append({"x": pending.get("pre", "") + pending.get("jh", ""), "_g": glyphs[-1]})

    notes = [it for it in items if "s" in it]
    add_gamakas(row, [it for it in items if "s" in it or "dot" in it])
    add_drawn_marks(row, page, items, notes)
    add_underlines(row, page, items)
    for n, verse in enumerate(verses):
        add_sahitya(items, verse, "w" if n == 0 else f"w{n + 1}")
    for it in items:
        it.pop("_g", None)
        it.pop("_cx", None)
        it.pop("_x0", None)
    return items


def word_end(glyphs, i):
    """Where the word beginning at i ends, if it is a word and not swaras."""
    j = i
    while j < len(glyphs) and glyphs[j].text_font and glyphs[j].c.isalpha() and (j == i or glyphs[j].x0 - glyphs[j - 1].x1 < 1.3):
        j += 1
    word = glyphs[i:j]
    vowels = any(g.c in "aeiouıAEIOU" for g in word)
    return j - 1 if len(word) > 1 and vowels else None


def number_end(glyphs, i):
    """Where the "." of a number beginning at i is, or None."""
    j = i + 1
    while j < len(glyphs) and glyphs[j].c.isdigit() and glyphs[j].x0 - glyphs[j - 1].x1 < 1.5:
        j += 1
    return j if j < len(glyphs) and glyphs[j].c == "." and glyphs[j].x0 - glyphs[j - 1].x1 < 1.5 else None


def leader_length(glyphs, i):
    n = 1
    while i + n < len(glyphs) and glyphs[i + n].c == "·" and glyphs[i + n].x0 - glyphs[i + n - 1].x1 < 5:
        n += 1
    return n


def add_gamakas(row, notes):
    """Each symbol above the line goes on the swara under it."""
    if not notes:
        return
    stacks = defaultdict(list)
    for m in getattr(row, "page_marks", []):
        near = [n for n in notes if n["_g"].oy - 17 < m.oy < n["_g"].oy - 1.5]
        if not near:
            continue
        best = min(near, key=lambda n: abs(n["_g"].cx - m.cx))
        if abs(best["_g"].cx - m.cx) > 7:
            continue
        stacks[id(best)].append(m)
        m.used = True
    for note in notes:
        marks = stacks.get(id(note))
        if not marks:
            continue
        layers = []                 # top to bottom, each read left to right
        for m in sorted(marks, key=lambda m: (round(m.oy), m.x0)):
            if layers and abs(layers[-1][0] - m.oy) < 1.5:
                layers[-1][1].append(m)
            else:
                layers.append((m.oy, [m]))
        # The book's ∼∼∼ (kampitam) is kept as one ∼.
        note["g"] = [re.sub("∼+", "∼", "".join(m.c for m in sorted(ms, key=lambda m: m.x0))) for _, ms in layers]


def add_drawn_marks(row, page, items, notes):
    """Fermata (a drawn arc with a dot), segno (a picture) and the big braces."""
    top = min(g.y0 for g in row.glyphs)
    hooks, done = [], set()
    for r in page.curves:
        for v in page.vlines:
            x, y0, y1 = v
            if min(abs(x - r.x0), abs(x - r.x1)) < 3.5 and y0 - 3 < (r.y0 + r.y1) / 2 < y1 + 3:
                hooks.append(r)
                if v not in done and y0 - 4 < row.oy < y1 + 4:
                    done.add(v)
                    kind = "hook-up" if (r.y0 + r.y1) / 2 < (y0 + y1) / 2 else "hook-down"
                    at = sum(1 for it in items if it["_g"].cx < x)
                    items.insert(at, {"mark": kind, "_g": pdfpage.Glyph(kind, "", 0, x, y0, x, y1, row.oy)})
                break
    for r in page.curves:
        if r in hooks:
            continue
        if r.y1 <= row.oy - 4 and r.y1 > top - 12 and r.width < 14 and notes:
            best = min(notes, key=lambda n: abs(n["_g"].cx - (r.x0 + r.x1) / 2))
            if abs(best["_g"].cx - (r.x0 + r.x1) / 2) < 8 and "fermata" not in best.get("g", []):
                best.setdefault("g", []).insert(0, "fermata")
    for r in page.images:
        if r.width < 25 and r.height < 25 and top - 22 < (r.y0 + r.y1) / 2 < row.oy + 4:
            x = (r.x0 + r.x1) / 2
            first = next((it for it in items if "s" in it), None)
            at = 0 if first is not None and x < first["_g"].cx + 4 else sum(1 for it in items if it["_g"].cx < x)
            items.insert(at, {"mark": "segno", "_g": pdfpage.Glyph("segno", "", 0, r.x0, r.y0, r.x1, r.y1, row.oy)})
    for r in page.tall:
        if r.y0 - 4 < row.oy < r.y1 + 4 and r.width < 12:
            if r.x1 <= row.x0 + 2:
                items.insert(0, {"brace": "{", "_g": pdfpage.Glyph("{", "", 0, r.x0, r.y0, r.x1, r.y1, row.oy)})
            elif r.x0 >= row.x1 - 2:
                items.append({"brace": "}", "_g": pdfpage.Glyph("}", "", 0, r.x0, r.y0, r.x1, r.y1, row.oy)})


def add_underlines(row, page, items):
    """Kaala lines are drawn under the swaras, above the sahitya."""
    previous = ()
    for it in items:
        if "s" not in it and "dot" not in it:
            if "bar" in it:
                previous = ()
            continue
        g = it["_g"]
        cx = (g.x0 + g.x1) / 2
        covering = {}
        for x0, x1, y in page.hlines:
            if g.oy + 0.4 < y < g.oy + 7.5 and x0 - 0.6 <= cx <= x1 + 0.6:
                covering.setdefault(round(y, 1), round(x0, 1))
                page.used_lines.add((x0, x1, y))
        lines = tuple(covering[y] for y in sorted(covering))
        if lines:
            it["u"] = len(lines)
            # Two groups side by side, each with its own line: keep them apart.
            for level, (a, b) in enumerate(zip(lines, previous), 1):
                if a != b:
                    it["sp"] = level
                    break
        previous = lines


def add_sahitya(items, row, key="w"):
    """Each syllable is sung from the swara it starts under."""
    slots = [it for it in items if "s" in it or "dot" in it] or [it for it in items if "tie" in it]
    for it in slots:
        it.setdefault("_cx", it["_g"].cx)
    if not slots:
        return
    glyphs = [g for g in row.glyphs if g.c not in "|∥" and not (g.c == ":" and not g.text_font)]
    for text, ws in words(glyphs):
        if set(text) <= set("·.") and len(text) > 3:
            text = "⋯"
        # Syllables are centred under the swara they begin on.
        x = (ws[0].x0 + ws[-1].x1) / 2
        target = min(slots, key=lambda it: abs(it["_cx"] - x))
        # A word printed whole under several swaras starts on the first of them.
        under = [it for it in slots if ws[0].x0 - 1.5 <= it["_cx"] <= ws[-1].x1 + 1.5]
        if len(re.findall(r"[aāiīuūṛeēoō]+", text)) > 1 and len(under) > 1:
            target = under[0]
        bold = sum(g.bold for g in ws) * 2 > len(ws)
        if key in target:
            target[key] += " " + text
            target["clash"] = 1
        else:
            target[key] = text
        if bold:
            target["b" + key[1:]] = 1


# ---------------------------------------------------------------- timing

def duration(item):
    if "s" in item:
        base = Fraction(0) if item.get("podi") else Fraction(2 if item["s"].isupper() else 1)
    elif "dot" in item:
        base = Fraction(1)
    else:
        return Fraction(0)
    return base / (2 ** item.get("u", 0))


def segments(items):
    """Length of each stretch between bars, in units of a small swara."""
    out, total, seen = [], Fraction(0), False
    for it in items:
        if "bar" in it:
            if seen:
                out.append(total)
            total, seen = Fraction(0), False
        else:
            d = duration(it)
            total += d
            seen = seen or d > 0
    if seen:
        out.append(total)
    return out


# ---------------------------------------------------------------- whole composition

SECTION_WORDS = re.compile(r"^[a-zāīūṛṭḍṇśṣṅñḷṁ() 0-9\-–—.,:]+$")


def problems(comp, blocks):
    """What the reading may have missed: symbols over no swara, kaala lines
    under nothing, two syllables on one swara, characters not understood."""
    out = Counter()
    swara_rows = [r for r in comp["rows"] if r.kind == "swara"]
    for r in swara_rows:
        for m in r.page_marks:
            if not getattr(m, "used", False) and r.oy - 12 < m.oy < r.oy - 1.5 and r.x0 - 5 < m.cx < r.x1 + 5:
                out["gamaka not placed"] += 1
                m.used = True
        for line in r.page.hlines:
            x0, x1, y = line
            # A line may run on through a bar or a tie: that changes no swara.
            beside = any(g.x0 - 6 < x1 and x0 < g.x1 + 6 for g in r.glyphs if not g.c.isalpha())
            if line not in r.page.used_lines and r.oy + 0.4 < y < r.oy + 7 and x1 > r.x0 and x0 < r.x1 \
                    and x1 - x0 < 200 and not beside and x1 - x0 > 3:
                out["kaala line under no swara"] += 1
                r.page.used_lines.add(line)
    for b in blocks:
        for it in b.get("line", []):
            if it.get("clash"):
                out["two syllables on one swara"] += 1
            if "x" in it and it["x"] not in KNOWN_TEXT:
                out[f"unread: {it['x']}"] += 1
    return dict(out)


def build(comp):
    rows = comp["rows"]
    blocks, prose = [], []
    used = set()
    errata = False
    for k, row in enumerate(rows):
        if id(row) in used:
            continue
        if row.kind == "swara":
            # The sahitya below; a charanam may have a numbered row for each verse.
            verses, last = [], row.oy
            for later in rows[k + 1:k + 8]:
                if later.page is not row.page or later.kind != "text" or id(later) in used:
                    break
                if not 0 < later.oy - last <= (17.5 if not verses else 14):
                    break
                if verses and max(len(w) for w in later.text.split()) > 9:
                    break           # prose after the notation, not another verse
                verses.append(later)
                used.add(id(later))
                last = later.oy
            labels = [verse_label(v) for v in verses]
            items = parse_swara_row(row, row.page, verses)
            block = {"fix" if errata else "line": items, "page": row.page.number}
            if len(verses) > 1 or any(labels):
                block["verses"] = [l or "" for l in labels]
            blocks.append(block)
        elif row.kind == "text" and re.search(r"SSP ?\(1904\)", row.text):
            # The editors' list of misprints in the 1904 book, as notation.
            errata = True
            blocks.append({"errata": row.text.split("SSP")[0].strip()})
        elif row.kind == "text":
            text = row.text
            bold = sum(g.bold for g in row.glyphs if g.text_font) * 2 > len(row.glyphs)
            short = len(text.split()) <= 6
            if short and (bold or row.glyphs[0].italic) and SECTION_WORDS.match(text.lower()):
                blocks.append({"heading": text.strip(" :")})
            elif re.search(r"[A-Za-z]", text):
                prose.append(text)
    return blocks, prose


def pap_section(comp):
    """'2.1' for piece P2.1.4."""
    return ".".join(comp["id"][1:].split(".")[:2])


def pap_json(comp, blocks, prose):
    """A piece of Prathamabhyasa Pustakamu: what its heading and section say."""
    section = pap_section(comp)
    kind = PAP_SECTIONS[section]
    parts = [p.strip() for p in re.split(r"\s*[—–]\s*", comp["heading"]) if p.strip()]
    name, composer, raga, tala = "", "", "", ""
    if kind == "nōṭṭusvaram":         # "name — tiśram"; the composer is in the section's heading
        name, tala = parts[0], parts[1] if len(parts) > 1 else ""
        composer = re.split(r"[—–]", comp["raga"]["janya"][1])[-1].strip()
    elif kind == "jatīsvaram":        # "jatīsvaram — bilahari rāgam — ādi tāḷam"
        raga, tala = parts[1], parts[2]
    else:                             # "name — raga — tala [— composer]"
        name, raga, tala = parts[0], parts[1], parts[2]
        composer = parts[3] if len(parts) > 3 else ""
    # "sāmi ninē (cauka varṇam)", "taruṇi (tāna)": the kind, not the name.
    name = re.sub(r"\s*\(.*?\)", "", name).strip()
    raga = re.sub(r"\s*rāgam$", "", raga).strip()
    return {
        "id": comp["id"], "checked": False,
        "source": {"book": comp["book"], "pdf": comp["pdf"], "pages": comp["pages"]},
        "type": kind, "tala": tala, "composer": composer, "raga": raga, "section": section,
        "heading": comp["heading"], "subtitle": comp["subtitle"], "mela": None, "janya": None,
        "blocks": blocks, "prose": prose, "outline": "", "title": unicodedata.normalize("NFC", name),
    }


# the appendix's outline names the composer where the heading does not
APPENDIX_COMPOSERS = {"A.15": "Rāmasvāmi Dīkṣita", "B.8": "Muttukkumārappulavar",
                      "B.9": "Vēṅkaṭēśvara Eṭṭappa Mahārāja"}


def to_json(comp, blocks, prose):
    heading, subtitle = comp["heading"], comp["subtitle"]
    if comp["book"] == "A" and subtitle and subtitle[0] == "Dīkṣita":    # a heading on two lines
        heading, subtitle = f"{heading} {subtitle[0]}", subtitle[1:]
    parts = [p.strip() for p in re.split(r"\s*[—–]\s*", heading) if p.strip()]
    kind = parts[0].rstrip("*† ") if parts else ""
    tala = next((p for p in parts[1:] if "tāḷa" in p or "tāla" in p), "")
    composer = parts[-1].rstrip("*†, ") if len(parts) > 1 and parts[-1] != tala else ""
    extra = {}
    if comp["book"] == "A":
        raga = next((p for p in parts[1:] if re.search(r"rāga(m)?$", p)), "").split(",")[-1]
        raga = re.sub(r"\s*(dēśīya\s*)?rāgam?$", "", raga).strip()
        extra["raga"] = raga or ("rāgamālikā" if re.search(r"māli|Māli", kind) else "")
        composer = APPENDIX_COMPOSERS.get(comp["id"], composer)
        comp["raga"] = {}
    return {
        **extra,
        "id": comp["id"], "checked": False,
        "source": {"book": comp["book"], "pdf": comp["pdf"], "pages": comp["pages"]},
        "type": kind, "tala": tala, "composer": composer,
        "heading": heading, "subtitle": subtitle,
        "mela": comp["raga"].get("mela_footer"), "janya": comp["raga"].get("janya"),
        "blocks": blocks, "prose": prose,
    }


def plain(value):
    """Lower case, without accents, for comparing spellings."""
    value = value.replace("ı", "i").replace("ṁ", "m").replace("ṃ", "m")
    value = unicodedata.normalize("NFD", value)
    value = "".join(c for c in value if c.isalnum() or c == " ").lower()
    # The book writes an anusvara where the outline has n or m.
    return re.sub(r"[mnṅñ]", "n", value)


def outline_titles(comps, toc):
    """The outline names most pieces ("kırtana — vatapi ganapatim bhajeham — ...");
    take the name, in order, for each heading on the same page."""
    by_page = defaultdict(list)
    for level, title, page in toc:
        if level >= 3 or re.search(r"[—–]", title):
            by_page[page].append(title)
    for comp in comps:
        entries = by_page.get(comp["pages"][0], [])
        kind = plain(re.split(r"[—–]", comp["heading"])[0]).split()[:1]
        appendix = comp["book"] == "A"
        for n, title in enumerate(entries):
            parts = [p.strip() for p in re.split(r"[—–]", title)]
            if appendix or kind and plain(parts[0]).split()[:1] == kind:
                entries.pop(n)
                comp["outline"] = title
                middle = parts[1] if len(parts) > 2 or (len(parts) == 2 and parts[1][:1].islower()) else ""
                if middle and (appendix or "tala" not in plain(middle)):
                    comp["name"] = middle
                break


def sung_text(blocks):
    return " ".join(it["w"] for b in blocks if "line" in b for it in b["line"] if it.get("w"))


def spelled_title(name, blocks):
    """The outline's name, with the accents of the sahitya it begins: the two
    are lined up letter by letter, and the outline keeps its word breaks."""
    if not name:
        return "", True
    # Leave out held vowels and nasals ("kṙ i ṣṇaṁ ṁ" is kṙṣṇaṁ).
    kept = []
    for token in sung_text(blocks).replace("-", " ").split():
        key = plain(token)
        if kept and key and re.fullmatch(r"[aiueo]|n", key) and plain(kept[-1]).endswith(key):
            continue
        kept.append(token)
    letters = [(plain(c), c) for c in unicodedata.normalize("NFC", "".join(kept))]
    letters = [(p, c) for p, c in letters if len(p) == 1]
    flat = "".join(p for p, _ in letters)
    target = plain(name).replace(" ", "")
    at, length, sure = flat.find(target), len(target), True
    if at < 0:
        # Not letter for letter (a misprint, a held letter): the closest stretch.
        best = (0, None, None)
        for start in range(min(len(flat), 600)):
            if flat[start] != target[0]:
                continue
            for size in range(max(1, len(target) - 2), len(target) + 4):
                r = difflib.SequenceMatcher(None, flat[start:start + size], target).ratio()
                if r > best[0]:
                    best = (r, start, size)
        if best[0] < 0.8:
            return name.replace("ı", "ī"), False
        _, at, length = best
        sure = False
    window = letters[at:at + length]
    outline = [c for c in name.replace("ı", "ī") if c != " "]
    spelled = []
    matcher = difflib.SequenceMatcher(None, "".join(p for p, _ in window), target, autojunk=False)
    for op, a0, a1, b0, b1 in matcher.get_opcodes():
        if op == "equal":
            spelled += [c for _, c in window[a0:a1]]
        elif op in ("replace", "insert"):
            spelled += outline[b0:b1]
    result, i = [], 0
    for word in name.split():
        n = len(plain(word).replace(" ", ""))
        result.append("".join(spelled[i:i + n]))
        i += n
    return unicodedata.normalize("NFC", " ".join(result)), sure


def timing(blocks):
    """Length of every bar of every line, and the lines that stand out."""
    lengths = Counter()
    per_line = []
    for b in blocks:
        if "line" in b:
            segs = segments(b["line"])
            per_line.append(segs)
            lengths.update(segs)
    total = sum(lengths.values())
    usual = {v for v, n in lengths.items() if n >= max(2, total * 0.08)}
    odd = []
    n = 0
    for b in blocks:
        if "line" in b:
            segs = per_line[n]
            n += 1
            bad = [str(v) for v in segs if v not in usual]
            if bad:
                odd.append({"line": n, "bars": [str(v) for v in segs]})
    return {"usual": sorted(str(v) for v in usual), "odd": odd, "lines": n}


def skipped(heading):
    words = re.split(r"[—–*†]", heading)[0].split()
    return "varṇam" not in words and any(w.strip("()") in SKIP_TYPES for w in words)


def main(argv):
    folder = Path(argv[0]) if argv and Path(argv[0]).is_dir() else PDFS
    # "PAP" reads only Prathamabhyasa Pustakamu; without it, only SSP.
    pap = "PAP" in argv
    appendix = "APP" in argv
    argv = [a for a in argv if a not in ("PAP", "APP")]
    # "II:284-288" reads only those pages of the second book (for testing).
    ranges ={a.split(":")[0]: tuple(map(int, a.split(":")[1].split("-"))) for a in argv if re.match(r"^I+:\d+-\d+$", a)}
    wanted = set(a for a in argv if not Path(a).is_dir() and a.split(":")[0] not in ranges)
    DATA.mkdir(exist_ok=True)
    report = []
    for name, book in BOOKS:
        if ranges and book not in ranges:
            continue
        if pap != (book == "PAP"):
            continue
        if appendix != (book == "A"):
            continue
        comps, toc = scan_book(folder / name, book, ranges.get(book))
        outline_titles(comps, toc)
        for comp in comps:
            if wanted and comp["id"] not in wanted:
                continue
            if book == "PAP":
                if pap_section(comp) not in PAP_SECTIONS:
                    continue
                blocks, prose = build(comp)
                data = pap_json(comp, blocks, prose)
            else:
                blocks, prose = build(comp)
                if skipped(comp["heading"]):
                    continue
                data = to_json(comp, blocks, prose)
                data["outline"] = comp.get("outline", "")
                data["title"], sure = spelled_title(comp.get("name", ""), blocks)
                if not sure:
                    data["title_unsure"] = True
            data["check"] = timing(blocks)
            data["check"]["problems"] = problems(comp, blocks)
            out = DATA / f"{data['id']}.json"
            if protected(out):         # checked or corrected by hand
                continue
            write(out, data)
            report.append(data)
    for d in report:
        c = d["check"]
        print(f'{d["id"]:10} {len(c["odd"]):3}/{c["lines"]:<3} {d["type"][:18]:18} {d["title"][:30]:30} prose={len(d["prose"])}')
    print(len(report), "compositions")
    if unknown:
        print("Unread symbols:", unknown.most_common(40))


if __name__ == "__main__":
    main(sys.argv[1:])
