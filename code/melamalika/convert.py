"""Convert the notation of Maha Vaidyanatha Iyer's 72 mēḷarāgamālikā.

    python -B code/melamalika/convert.py [book.pdf]

Reads section 5.1 (book pages 94-139, PDF pages 103-148: the notation of the
Adyar Library edition of 1937) of P. P. Narayanaswami's LaTeX book and writes
code/ssp/data/M0.json (pallavi and jati) and M1.json ... M6.json (12 melas
each: that many are sung at a time, and the pallavi comes back after them).
They have the format of the SSP pieces (code/ssp), so the site and the offline
editor treat them alike. What differs is in "kaala": "capital":

    capital = first kaala, small = second, small under a line = third;
    ";" holds as long as a capital and "," as long as a small letter.

Everything is kept as printed, misprints too; report.txt lists what does not
add up. A file corrected or checked by hand (see ssp/store.py) is left alone.
"""
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ssp"))
import convert as ssp  # noqa: E402
import kannada  # noqa: E402
import pdfpage  # noqa: E402
from store import protected, write  # noqa: E402

BOOK = Path(r"G:\Keerthi\carnatic_song_lyrics\books"
            r"\BkE-NarayanaswamiPP-ed-mELarAgamAlikA-and-bAhattara-mELakartA-0688.pdf")
DATA = HERE.parent / "ssp" / "data"
FIRST, LAST = 103, 148
COLUMNS = (195, 342.5, 517)         # where the bars after each part of the tala stand
VOWEL = re.compile("[aāiīuūeēoōṛṝṙ]")
HOLDS = {";", ",", "·"}
GROUP = 12


def syllables(word):
    """'takaṇaka' -> ta ka ṇa ka: each vowel closes one; what is left joins the last."""
    parts = re.findall(r"[^aāiīuūeēoōṛṝṙ]*(?:ai|au|[aāiīuūeēoōṛṝṙ])[ṁṃḣḥ]?", word)
    rest = word[len("".join(parts)):]
    if parts:
        parts[-1] += rest
    return parts or [word]


class Row:
    """One printed row: its words, without the bars."""
    def __init__(self, row, page):
        self.page, self.oy = page, row.oy
        self.glyphs = [g for g in row.glyphs if g.x0 > -90]      # not the page number
        self.bars = [g for g in self.glyphs if g.c in "|∥"]
        body = [g for g in self.glyphs if g.c not in "|∥"]
        self.joined = None              # (the raga's name, the row in that raga)
        self.label = ""
        if len(body) > 1 and body[0].bold and body[0].c.isdigit() and body[1].c == ".":
            self.label, body = body[0].c + ".", body[2:]
        self.title = bool(body) and body[0].bold and body[0].size > 10.5
        # "(2. RATNĀṄGI)", in small capitals: the raga changes here.
        self.raga = [g for g in body if g.text_font and g.size < 9.5 and g.c != "-"]
        self.body = [g for g in body if g not in self.raga]
        self.words = ssp.words(self.body)
        # (ṙ alone is no sign of words: it is also the high ri.)
        self.sung = any(re.search("[aāiīuūeēoō]", t.lower()) for t, _ in self.words)
        self.swaras = any(g.c in ssp.SWARA_LETTERS or g.c in ";," for g in self.body) and not self.sung

    @property
    def raga_text(self):
        return " ".join(t for t, _ in ssp.words(self.raga)).lower()


def read_rows(doc):
    out = []
    for n in range(FIRST, LAST + 1):
        page = pdfpage.read(doc[n - 1])
        kampitam = [g for g in page.glyphs if g.c == "∼"]
        page.glyphs = [g for g in page.glyphs if g.c != "∼"]
        page.hlines = [l for l in page.hlines if l[0] > -80 and l[1] - l[0] < 300]
        page.kampitam = kampitam
        rows, _ = ssp.make_rows(page)
        label = ""
        for r in rows:
            row = Row(r, page)
            if row.label and not row.body:
                # A verse number stands a little below the swaras it belongs to.
                if out and out[-1].page is page and row.oy - out[-1].oy < 10:
                    out[-1].label = row.label
                else:
                    label = row.label
                continue
            if row.body or row.raga:
                row.label = row.label or label
                label = ""
                out.append(row)
    return out


def column(x):
    return sum(x > c for c in COLUMNS)


def slot(glyph, page):
    """A swara or a hold."""
    if glyph.c in HOLDS:
        return {"dot": 1 if glyph.c == "·" else glyph.c, "_g": glyph}
    note = {"s": glyph.c, "_g": glyph}
    octave = glyph.marks.get("dot", 0) - glyph.marks.get("below", 0)
    if octave:
        note["o"] = octave
    if page and any(k.x0 - 2 < glyph.cx < k.x1 + 2 and 4 < glyph.oy - k.oy < 14 for k in page.kampitam):
        note["g"] = ["∼"]
    return note


def swara_items(row):
    """The row's swaras, holds, bars and signs, from left to right."""
    items, pre = [], ""
    for g in row.body:
        if g.c in ssp.SWARA_LETTERS or g.c in HOLDS:
            it = slot(g, row.page)
            if pre and "s" in it:
                it["pre"], pre = pre, ""
            items.append(it)
        elif g.c == "/":
            pre = "/"
        elif g.c == ":":                    # misprint for ";" (it stands for one count)
            items.append({"dot": ";", "_g": g})
        elif g.c in "=-()":
            items.append({"x": g.c, "_g": g})
        elif g.c == ".":                    # "=.s", once (mela 4)
            continue
        else:
            raise SystemExit(f"page {row.page.number}: {g.c!r} among the swaras")
    if pre:
        items.append({"x": pre, "_g": row.body[-1]})
    ssp.add_underlines(row, row.page, items)
    return items


def sharing(before, after):
    """What it costs to sing two printed syllables on one swara: little for a
    consonant or a dash after a syllable, much for two full syllables. (One
    printed under "=" thus goes to the swara after it.)"""
    if not VOWEL.search(after):
        return 5 if after not in ("-", "·") else 8
    return 200 if VOWEL.search(before) else 35


def add_words(items, words):
    """Each word goes under the swara it is printed under. The columns of the
    book are centred, so the nearest one, keeping the order, is the right one."""
    for col in range(4):
        slots = [it for it in items if ("s" in it or "dot" in it) and column(it["_g"].cx) == col]
        tokens = []
        for text, glyphs in words:
            x0, x1 = glyphs[0].x0, glyphs[-1].x1
            if column((x0 + x1) / 2) != col or text in ("=", ";", ","):
                continue
            text = text.strip("-,") or "-"
            under = [it for it in slots if x0 - 1.5 <= it["_g"].cx <= x1 + 1.5 and "s" in it]
            parts = syllables(text) if VOWEL.search(text) else [text]
            if len(parts) > 1 and len(parts) == len(under):
                tokens += [(p, it["_g"].cx) for p, it in zip(parts, under)]
            elif len(parts) > 1 and len(under) > 1:
                tokens.append((text, under[0]["_g"].cx))
            else:
                tokens.append((text, (x0 + x1) / 2))
        if not tokens:
            continue
        if not slots:                       # words with no swaras over them ("as before")
            at = sum(1 for it in items if column(it["_g"].cx) <= col and "bar" not in it
                     or "bar" in it and column(it["_g"].cx - 4) < col)
            new = [{"x": "", "w": t, "_g": pdfpage.Glyph("", "", 0, x, 0, x, 0, 0)} for t, x in tokens]
            items[at:at] = new
            continue
        # What comes after "=" is a new round: its syllables stay after it,
        # also one printed under the ";" just before it.
        start = next((it["_g"] for it in items if it.get("x") == "=" and column(it["_g"].cx) == col), None)
        # Best order-keeping fit: cost[i][j], token i under slot j.
        best = [[None] * len(slots) for _ in tokens]
        for i, (text, x) in enumerate(tokens):
            for j, it in enumerate(slots):
                here = abs(it["_g"].cx - x) + (3 if "dot" in it and VOWEL.search(text) else 0)
                if start and VOWEL.search(text) and it["_g"].cx < start.cx and \
                        (start.cx <= x + 7 or slots[0].get("dot") == ";" and slots[1]["_g"].cx > start.cx):
                    here += 500
                if i == 0:
                    best[i][j] = (here, None)
                    continue
                options = [(best[i - 1][k][0] + (sharing(tokens[i - 1][0], text) if k == j else 0), k) for k in range(j + 1)]
                cost, k = min(options)
                best[i][j] = (cost + here, k)
        j = min(range(len(slots)), key=lambda j: best[-1][j][0])
        for i in range(len(tokens) - 1, -1, -1):
            slots[j].setdefault("_t", []).insert(0, tokens[i][0])
            j = best[i][j][1]
        for it in slots:
            sung = [t for t in it.get("_t", []) if t not in ("-", "·")] or it.get("_t", [])[:1]
            if sung:
                it["w"] = " ".join(sung)
            if sum(bool(VOWEL.search(t)) for t in sung) > 1:
                it["clash"] = 1


def add_bars(items, rows):
    """The bars as printed; one that stands between the rows is put back."""
    items.sort(key=lambda it: it["_g"].cx)
    found = []
    for row in rows:
        for g in row.bars:
            if not any(abs(g.cx - other.cx) < 10 for other in found):
                found.append(g)
    jati = any(abs(g.cx - 210.5) < 3 for g in found)       # page 95: bars elsewhere
    content = [it["_g"].cx for it in items]
    if not jati:
        for c in COLUMNS:
            if not any(abs(g.cx - c) < 8 for g in found) and content and max(content) > c - (0 if c < 500 else 200):
                found.append(pdfpage.Glyph("|" if c < 500 else "∥", "", 10, c - 1, 0, c + 1, 0, 0))
    if content:
        found = [g for g in found if g.cx > min(content)]
    out = items + [{"bar": "||" if g.c == "∥" else "|", "_g": g} for g in found]
    out.sort(key=lambda it: it["_g"].cx)
    return [it for n, it in enumerate(out) if not ("bar" in it and n and "bar" in out[n - 1])]


def length(item):
    """In first-kaala counts: a capital is 1."""
    if "s" in item:
        return Fraction(1 if item["s"].isupper() else Fraction(1, 2)) / 2 ** item.get("u", 0)
    if "dot" in item:
        return Fraction(1 if item["dot"] == ";" else Fraction(1, 2)) / 2 ** item.get("u", 0)
    return Fraction(0)


def parts(items):
    out, total = [], Fraction(0)
    for it in items:
        if "bar" in it:
            out.append(total)
            total = Fraction(0)
            if it["bar"] == "||":
                break
        else:
            total += length(it)
    return out


def raga_item(row, names):
    text = row.raga_text
    m = re.match(r"\((\d+)\. ", text)
    name = names[int(m.group(1))] if m else "śrī"
    kn = f"({m.group(1)}. {kannada.name(name)})" if m else f"({kannada.text(name)})"
    g = row.raga[0]
    return {"x": text, "xk": kn, "_g": pdfpage.Glyph("", "", 0, g.x0 - 6, 0, g.x0 - 6, 0, 0)}


def scale(n):
    """'S R1 G1 M1 P D1 N1' for mela n: what its number means."""
    rg = ["R1 G1", "R1 G2", "R1 G3", "R2 G2", "R2 G3", "R3 G3"][(n - 1) % 36 // 6]
    dn = ["D1 N1", "D1 N2", "D1 N3", "D2 N2", "D2 N3", "D3 N3"][(n - 1) % 6]
    return f"S {rg} M{1 if n <= 36 else 2} P {dn}"


def printed_scales(doc):
    """The scale section 5.2 prints beside each mela's name."""
    out = {}
    for n in range(149, 170):
        for r in ssp.make_rows(pdfpage.read(doc[n - 1]))[0]:
            text = " ".join(t for t, _ in ssp.words(r.glyphs))
            m = re.match(r"mēḷam ?(\d+) ?\D*?(S R.*)$", text)
            if m:
                out[int(m.group(1))] = m.group(2)
    return out


def second_reading(doc):
    """The chitta svarams as section 5.2 prints them: {mela: ["s r | g m | p d", ...]}."""
    out, mela, on = {}, 0, False
    for n in range(149, 170):
        for r in ssp.make_rows(pdfpage.read(doc[n - 1]))[0]:
            row = Row(r, None)
            text = " ".join(t for t, _ in row.words)
            m = re.match(r"mēḷam ?(\d+)", text)
            if m:
                mela, on = int(m.group(1)), False
            elif text == "svaram":
                on = True
            elif on and row.swaras and not r.oy > 700:
                items = [slot(g, None) for g in row.body if g.c in ssp.SWARA_LETTERS or g.c in HOLDS]
                items += [{"bar": g.c, "_g": g} for g in row.bars]
                items.sort(key=lambda it: it["_g"].cx)
                lines = out.setdefault(mela, [])
                if lines and len(parts(lines[-1] + [{"bar": "|"}])) == 2 and "bar" in lines[-1][-1]:
                    lines[-1] += items          # the half in the next raga
                else:
                    lines.append(items)
    return out


def shown(items):
    marks = {1: "\u0307", -1: "\u0323"}
    out = "".join((it.get("pre", "") + it["s"] + marks.get(it.get("o"), "") + " ") if "s" in it else
                  "| " if "bar" in it else ("·" if it["dot"] == 1 else it["dot"]) + " " if "dot" in it else
                  it["x"] + " " if it.get("x") else "" for it in items)
    return unicodedata.normalize("NFC", out).strip()


def counts(items):
    return "|".join(f"{float(v):g}" for v in parts(items))


def scale_kn(value):
    letters = {k.upper(): v for k, v in kannada.SWARAS.items() if k.islower()}
    digits = str.maketrans("123", "₁₂₃")
    return " ".join(letters[p[0]] + p[1:].translate(digits) for p in value.split())


def build(rows, scales):
    pieces = {0: []}
    pages = {0: []}
    group, mela, section = 0, 0, ""
    i = 0
    while i < len(rows):
        row = rows[i]
        i += 1
        if row.title:
            text = " ".join(t for t, _ in row.words)
            m = re.match(r"mēḷam ?(\d+) ?— ?(\S+) \((.+?) ?\) \((.+?)\)$", text)
            if m:
                mela = int(m.group(1))
                group = (mela - 1) // GROUP + 1
                blocks = pieces.setdefault(group, [])
                blocks.append({"heading": f"mēḷam {mela} — {m.group(2)}", "mela": mela})
                blocks.append({"note": f"{scale_kn(scales[mela])}  ({kannada.text(spaced(m.group(3)))}; "
                                       f"{kannada.text(spaced(m.group(4)))})",
                               "note_en": f"{scales[mela]}  ({spaced(m.group(3))}; {spaced(m.group(4))})"})
                section = "sahitya"
            elif text in ("pallavi", "svaram", "svaram/jati"):
                section = text
                pieces[group].append({"heading": text})
            elif not re.match(r"śrī ?rāgam|caraṇam", text):
                raise SystemExit(f"heading not understood: {text}")
            pages.setdefault(group, []).append(row.page.number)
            continue
        if "raṇat" in "".join(t for t, _ in row.words):
            continue                        # "(praṇatārtihara)": the site says it itself
        used = [row]
        if row.swaras:
            items = swara_items(row)
            # The words: the next row or two, close under it.
            below = []
            while i < len(rows) and rows[i].page is row.page and rows[i].oy - row.oy <= 19 \
                    and not rows[i].title and not rows[i].raga and not rows[i].swaras:
                below.append(rows[i])
                i += 1
            words = [w for b in below for w in b.words]
            used += below
            add_words(items, words)
            if row.joined:
                name, under = row.joined
                items += [name] + swara_items(under)
                used.append(under)
            label = row.label or next((b.label for b in below if b.label), "")
            # A stray "(s r) g m" far to the right belongs to the line above it.
            if min(g.cx for g in row.body) > 500:
                previous = pieces[group][-1]["line"]
                previous += [clean(it) for it in items]
                continue
        else:
            items = []
            for text, glyphs in row.words:
                g = glyphs[0]
                if len(glyphs) == 1 and (g.c in ssp.SWARA_LETTERS or g.c in HOLDS):
                    items.append(slot(g, row.page))
                elif text != "=":
                    items.append({"x": "", "w": text, "_g": pdfpage.Glyph("", "", 0, g.x0, 0, glyphs[-1].x1, 0, 0)})
            label = row.label
        items = add_bars(items, used)
        if label:
            items.insert(0, {"label": label, "_g": row.body[0]})
        line = [clean(it) for it in items]
        if row.page.number not in pages.setdefault(group, []):
            pages[group].append(row.page.number)
        blocks = pieces[group]
        blocks.append({"line": line, "page": row.page.number})
        blocks[-1]["_mela"], blocks[-1]["_section"] = mela, section
    return pieces, pages


def spaced(text):
    """'indupā' as the book spaces it: the text layer loses thin spaces."""
    m = re.match(r"(indu|nētra|agni|vēda|bāṇa|ṙtu|ṙṣi|vasu|brahma|diśi|rudra|āditya|diśu)(.+)$", text)
    if m:
        return " ".join(m.groups()).replace("diśu", "diśi")
    return " ".join(syllables(text))


def clean(item):
    return {k: v for k, v in item.items() if not k.startswith("_")}


def join_raga_rows(rows, names):
    """'N s r s | (2. ratnāṅgi)' and the row under it are one avartana."""
    out, i = [], 0
    while i < len(rows):
        row = rows[i]
        if row.raga and row.body and i + 1 < len(rows):
            under = rows[i + 1]
            shift = under.oy - row.oy
            row.joined = (raga_item(row, names), under)
            if shift > 20 or not under.swaras:
                raise SystemExit(f"page {row.page.number}: nothing under {row.raga_text}")
            i += 1
        out.append(row)
        i += 1
    return out


def main(argv):
    doc = fitz.open(argv[0] if argv else BOOK)
    rows = read_rows(doc)
    names = {}
    for row in rows:
        m = re.match(r"mēḷam ?(\d+) ?— ?(\S+) ", " ".join(t for t, _ in row.words)) if row.title else None
        if m:
            names[int(m.group(1))] = m.group(2)
    if sorted(names) != list(range(1, 73)):
        raise SystemExit(f"melas found: {sorted(names)}")
    report = []
    printed = printed_scales(doc)
    scales = {n: scale(n) for n in range(1, 73)}
    for n in range(1, 73):
        if printed.get(n) != scales[n]:
            report.append(f"mela {n} {names[n]}: section 5.2 prints the scale {printed.get(n)}; its number means {scales[n]}")
    rows = join_raga_rows(rows, names)
    second = second_reading(doc)
    pieces, pages = build(rows, scales)
    lines = 0
    for group, blocks in pieces.items():
        for n, block in enumerate(blocks):
            if "line" not in block:
                continue
            lines += 1
            got = parts(block["line"])
            where = f"mela {block['_mela']} {block['_section']}, PDF page {block['page']}"
            if any("w" in it and not it.get("x", "x") for it in block["line"]):
                continue                    # words only: nothing to count
            if got != [8, 4, 4]:
                report.append(f"{where}: {counts(block['line'])} counts, not 8|4|4: {shown(block['line'])}")
                if block["_section"] == "svaram":
                    number = [b for b in blocks if "line" in b and b["_mela"] == block["_mela"]
                              and b["_section"] == "svaram"].index(block)
                    other = second.get(block["_mela"], [])
                    if number < len(other):
                        report.append(f"    section 5.2 has {counts(other[number] + [{'bar': '||'}])}: {shown(other[number])}")
            for it in block["line"]:
                if it.pop("clash", None):
                    report.append(f"{where}: two syllables under one swara: {it['w']}")
        for block in blocks:
            block.pop("_mela", None)
            block.pop("_section", None)
        first, last = (group - 1) * GROUP + 1, group * GROUP
        data = {
            "id": f"M{group}", "checked": False,
            "source": {"book": "MRM", "pdf": BOOK.name, "pages": sorted(set(pages[group]))},
            "kaala": "capital", "type": "rāgamālikā", "tala": "ādi tāḷam (2 kaḷai)",
            "composer": "mahā vaidyanātha ayyar", "raga": "śrī" if not group else "rāgamālikā",
            "melas": [[n, names[n]] for n in range(first, last + 1)] if group else [],
            "title": "praṇatārtihara", "mela": None, "janya": None, "blocks": blocks,
        }
        path = DATA / f"M{group}.json"
        if protected(path):
            print(f"{path.name}: corrected by hand, left alone")
            continue
        write(path, data)
    with open(HERE / "report.txt", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(report) + "\n")
    print(f"{lines} lines in {len(pieces)} files; {len(report)} remarks in report.txt")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
