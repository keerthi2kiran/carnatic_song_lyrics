"""Convert the notation of the Bāhattara Mēḷakartā, Lāvaṇi Veṅkaṭa Rao's
Marathi rāgamālikā in the 72 melas.

    python -B code/melamalika/convert_bahattara.py [book.pdf]

Reads chapter 7 (book pages 174-199, PDF pages 183-208) of the book that
convert.py reads too, and writes code/ssp/data/B0.json (the dhrupada) and
B1.json ... B6.json (12 melas each). The notation is another one than in the
first piece:

    ri Ri R'i, g,a ga Ga ...    capital or small tells the variety of the swara
                                (ri1 ri2 ri3), not the kaala
    -                           the swara goes on for one more unit
    ,                           a beat (four units) ends
    ' ... '                     twice as fast
    slanted / bold              tara sthayi / mandra sthayi

A swara and its "-" become the long letter ("Ri -" = R), each further "-" a
dot, as on the rest of the site. The variety must be that of the mela: where
it is not, and where the units do not add up, report_bahattara.txt says so;
nothing is corrected but the plain slips of the keys in SLIPS.
"""
import difflib
import importlib.util
import json
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
# This folder's convert.py (the first piece), under another name: ssp has one too.
spec = importlib.util.spec_from_file_location("mela_convert", HERE / "convert.py")
mrm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mrm)
from devanagari import iast  # noqa: E402
from store import protected, write  # noqa: E402

LYRICS = HERE / "lyrics_bahattara.txt"
REPORT = HERE / "report_bahattara.txt"
FIRST, LAST = 183, 208

# ---- Devanagari ----------------------------------------------------------

# The conjunct forms of the font, which the text layer gives as private codes.
FORMS = {
    0xe302: "्र", 0xe303: "\u0001", 0xe332: "क्", 0xe333: "ख्", 0xe336: "ङ्", 0xe337: "च्", 0xe339: "ज्",
    0xe33b: "ञ्", 0xe33c: "ट्", 0xe33e: "ड्", 0xe340: "ण्", 0xe341: "त्", 0xe342: "थ्", 0xe343: "द्", 0xe344: "ध्",
    0xe345: "न्", 0xe348: "ब्", 0xe34a: "म्", 0xe34d: "ल्", 0xe34f: "व्", 0xe350: "श्", 0xe351: "ष्", 0xe352: "स्",
    0xe353: "ह्", 0xe354: "क्ष्", 0xe380: "छ्र", 0xe384: "ट्र", 0xe389: "त्र", 0xe38b: "द्र", 0xe45a: "े",
}

def logical(text):
    """Devanagari as the text layer gives it (left to right as drawn: ि before
    its consonants, the r above after them) in the order it is spoken."""
    text = "".join(FORMS.get(ord(c), c) for c in text)
    cluster = "(?:[क-हळ]्)*[क-हळ]"
    text = re.sub(f"ि(\u0001?)(ं?)(\u0001?{cluster})", r"\1\3ि\2", text)
    text = re.sub("(?<=[क-हळा-ौं])र्$", "\u0001", text)
    text = re.sub(f"({cluster}[ा-ौ]*)\u0001", "र्\\1", text)
    return text.replace("\u0001", "र्")


# ---- reading a page ------------------------------------------------------

SWARA = re.compile(r"\(g\)|[RD]’h?[ias]+o?|S’ha|[gmn],[ai]|(?:Dh|dh|[SsRrGgMmPpNn])[aAiI]*o?|D|[-–,.‘’*]")
SLIPS = {"R’s": "R’i", "R’io": "R’i", "R’ii": "R’i", "S’ha": "D’ha", "Nio": "Ni", "NI": "Ni", "nii": "ni", "rii": "ri",
         "PaA": "Pa", "dh": "dha", "pa": "Pa", "sa": "Sa", "Ra": "Ri", "P": "Pa", "M": "Ma", "g": "ga"}
VARIETY = {"Sa": "S", "ri": "R1", "Ri": "R2", "R’i": "R3", "g,a": "G1", "ga": "G2", "Ga": "G3", "ma": "M1", "Ma": "M2",
           "Pa": "P", "dha": "D1", "Dha": "D2", "D’ha": "D3", "n,i": "N1", "ni": "N2", "Ni": "N3"}


def slanted(page):
    """(row, from, to) of what is drawn slanted; positions as in the page's own drawing."""
    out, start = [], None
    for m in re.finditer(r"1 0 (0|\.167) 1 ([-\d.]+) ([-\d.]+) Tm|\bET\b", page.read_contents().decode("latin1")):
        if start:
            end = float(m.group(2)) if m.group(2) and m.group(3) == start[0] else 10000
            out.append((float(start[0]), start[1], end))
            start = None
        if m.group(1) == ".167":
            start = (m.group(3), float(m.group(2)))
    return out


class Row:
    def __init__(self, page, y):
        self.page, self.y = page, y
        self.swaras, self.cells, self.bars, self.label = [], [], [], ""


def read_rows(doc, notes):
    rows = []
    for n in range(FIRST, LAST + 1):
        page, found = doc[n - 1], {}
        slants = slanted(page)
        labels = []
        for block in page.get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    chars = [c for c in span["chars"] if c["c"] != " "]
                    if not chars or tuple(round(v) for v in line["dir"]) != (0, -1):
                        continue
                    y, x = chars[0]["origin"][0], 792 - chars[0]["origin"][1]
                    text = "".join(c["c"] for c in chars)
                    if n == FIRST and y < 260:
                        continue                    # the titles
                    if "Bold" in span["font"] and re.fullmatch(r"\d+\.", text):
                        labels.append((y, text[:-1]))
                        continue
                    row = next((r for k, r in found.items() if abs(k - y) < 4), None)
                    if row is None:
                        row = found[y] = Row(n, y)
                    if "Sanskrit" in span["font"]:
                        part = []
                        for c in span["chars"] + [{"c": " "}]:
                            if c["c"] != " ":
                                part.append(c)
                            elif part:
                                row.cells.append((792 - part[0]["origin"][1], "".join(p["c"] for p in part)))
                                part = []
                    elif "Math" in span["font"]:
                        row.bars += [(792 - c["origin"][1], "||" if c["c"] == "∥" else "|") for c in chars]
                    else:
                        for c in chars:
                            at = 792 - c["origin"][1]
                            tara = any(abs(-r - 72 - y) < 1 and a - 361 <= at + .6 and at < b - 361 - .6 for r, a, b in slants)
                            row.swaras.append((at, c["c"], -1 if "Bold" in span["font"] else 1 if tara else 0))
        for r in found.values():
            if r.cells and "".join(c for _, c, _ in r.swaras) in ("i", "."):
                r.swaras = []                       # a stray mark among the words (mela 39)
        ordered = [found[k] for k in sorted(found)]
        lines = []
        for r in [r for r in ordered if r.swaras]:
            if lines and min(r.swaras)[0] > 470 and r.y - lines[-1].y < 12:
                lines[-1].swaras += r.swaras        # the right half, printed lower (mela 61)
                r.swaras, r.merged = [], True
            else:
                lines.append(r)
        for r in ordered:
            if not r.swaras:
                if any(re.fullmatch("[०-९]", c) for _, c in r.cells):
                    continue                        # "1 śrī": twelve melas end here
                above = [l for l in lines if 0 <= r.y - l.y < 26]
                if above:
                    above[-1].cells += r.cells
                elif r.cells:
                    raise SystemExit(f"page {n}: words with no swaras: {r.cells}")
        for y, text in labels:
            min(lines, key=lambda l: abs(l.y + 5 - y)).label = text
        rows += lines
    return rows


def tokens(row):
    """[(x, text, octave)]"""
    chars = sorted(row.swaras)
    text = "".join(c for _, c, _ in chars)
    out, at = [], 0
    while at < len(text):
        m = SWARA.match(text, at)
        if not m:
            raise SystemExit(f"page {row.page}: not understood at {text[at:]!r} in {text!r}")
        out.append((chars[at][0], m.group(), chars[at][2]))
        at = m.end()
    return out, text


def items_of(row, notes, where):
    """The swaras, holds and bars of a printed row; "_b": how many beats ended before."""
    items, fast, beat, grace = [], 0, 0, ""
    toks, text = tokens(row)
    closing = sum(t == "’" for _, t, _ in toks)
    opening = sum(t == "‘" for _, t, _ in toks)
    if opening != closing:
        notes.append(f"{where}: a ‘ with no ’ (or the other way round): {text}")
    for n, (x, t, octave) in enumerate(toks):
        if fast and closing < opening and any(abs(x - at) < 1 for at, _ in row.cells):
            fast = 0                    # no closing mark: up to the next syllable
        if t == "‘":
            fast = 1
        elif t == "’":
            fast = 0
        elif t == "(g)":
            grace, grace_x = "g", x
        elif t == ",":
            beat += 1
        elif t == ".":
            notes.append(f"{where}: a full stop in {text}")
        elif t == "*":
            notes.append(f"{where}: * in {text}")
        elif t in "-–":
            for _ in range(2 if t == "–" else 1):
                items.append({"dot": 1, "_x": x, "_f": fast, "_b": beat})
        else:
            kind = SLIPS.get(t, t)
            if kind != t and t not in ("dh",):
                notes.append(f"{where}: {t!r} read as {kind}: {text}")
            if kind == "m,a":
                kind = "ma"
                notes.append(f"{where}: 'm,a' read as ma: {text}")
            if kind not in VARIETY:
                raise SystemExit(f"{where}: swara {t!r} in {text}")
            item = {"s": VARIETY[kind][0].lower(), "_v": VARIETY[kind], "_x": x, "_f": fast, "_b": beat}
            if octave:
                item["o"] = octave
            if grace:
                item["jh"], item["_x"], grace = grace, grace_x, ""
            items.append(item)
    for x, text in sorted(row.cells):
        if "(?)" in text or "?" in text:
            notes.append(f"{where}: the book doubts {text}")
            text = re.sub(r"\(.*?\)", "", text)
        if not text:
            continue
        w = iast(logical(text))
        near = min(items, key=lambda it: abs(it["_x"] - x))
        if abs(near["_x"] - x) > 5:
            before = [it for it in items if it["_x"] <= x + 3]
            near = before[-1] if before else items[0]
            notes.append(f"{where}: {w!r} has no swara above it")
        near["w"] = f"{near['w']} {w}" if "w" in near else w
        if w == "mān":                  # śrīmān, jō: two words, so no anusvara
            near["kn"] = "ಮಾನ್"
    for x, kind in sorted(set((round(x), k) for x, k in row.bars)):
        items.append({"bar": kind, "_x": x})
    items.sort(key=lambda it: it["_x"])
    return items


def joined(items):
    """"Ri -" is the long letter; a further "-" stays a dot."""
    out = []
    for it in items:
        last = out[-1] if out else {}
        if "dot" in it and "w" not in it and "s" in last and last["s"].islower() \
                and (last["_b"], last["_f"]) == (it["_b"], it["_f"]) and not last.get("_done"):
            last["s"] = last["s"].upper()
            last["_done"] = 1
        else:
            out.append(it)
    return out


def length(it):
    return Fraction((2 if it.get("s", "a").isupper() else 1), 1 + it["_f"]) if "s" in it or "dot" in it else 0


def parts(items):
    """What stands between the bars: [[item, ...], ...]"""
    out = [[]]
    for it in items:
        if "bar" in it:
            out.append([])
        else:
            out[-1].append(it)
    return [p for p in out if p]


def set_beats(part, units):
    """Where the part adds up, its beats are four units each, whatever became of a comma."""
    if sum(map(length, part)) != units:
        return False
    at, places = Fraction(0), []
    for it in part:
        places.append(at)
        at += length(it)
    if all(b in places for b in range(0, units, 4)):
        for it, at in zip(part, places):
            it["_b"] = int(at // 4)
    return True


def drop_stray_r(mela, sung, verse, notes):
    """The book's typesetting put an r before many syllables ("rpu" in ripu
    paśu). It goes where the verse, printed right in chapter 6, has none."""
    def match(words):
        # (letters in common; the matcher must see all of them, so no autojunk)
        return sum(b.size for b in difflib.SequenceMatcher(None, "".join(words), verse, False).get_matching_blocks())

    words = [it["w"] for it in sung]
    for n, it in enumerate(sung):
        m = re.match(r"r(?=[^aāiīuūṛēō])", words[n])
        if m:
            shorter = words[:n] + [words[n][1:]] + words[n + 1:]
            if match(shorter) == match(words):
                notes.append(f"mela {mela}: {words[n]} read as {words[n][1:]}, as in the verse")
                words, it["w"] = shorter, words[n][1:]


def main(argv):
    doc = fitz.open(argv[0] if argv else mrm.BOOK)
    notes = []
    # The names of the melas as the first piece has them (run convert.py first).
    names = {n: name for g in range(1, 7)
             for n, name in json.loads((mrm.DATA / f"M{g}.json").read_text(encoding="utf-8"))["melas"]}
    text = [l.strip() for l in LYRICS.read_text(encoding="utf-8").splitlines() if l.strip() and l[0] not in "#["]
    verses = {0: " ".join(text[:2]), **{n: l for n, l in enumerate(text[2:], 1)}}

    pieces, pages, sung = {0: [{"heading": "dhrupada"}]}, {0: []}, {}
    mela, part, every = 0, [], []
    for row in read_rows(doc, notes):
        if row.label:
            if int(row.label) != mela + 1 or part:
                raise SystemExit(f"page {row.page}: mela {row.label} after {mela}, {len(part)} rows waiting")
            mela += 1
            group = (mela - 1) // mrm.GROUP + 1
            pieces.setdefault(group, []).append({"heading": f"mēḷam {mela} — {names[mela]}", "mela": mela})
            scale = mrm.scale(mela)
            pieces[group].append({"note": mrm.scale_kn(scale), "note_en": scale})
        group = (mela - 1) // mrm.GROUP + 1 if mela else 0
        where = f"mela {mela}, PDF page {row.page}" if mela else f"dhrupada, PDF page {row.page}"
        items = items_of(row, notes, where)
        shown = tokens(row)[1]
        allowed = set(mrm.scale(mela or 22).split())
        wrong = sorted({it["_v"] for it in items if "_v" in it} - allowed)
        if wrong:
            notes.append(f"{where}: {', '.join(wrong)} not in the scale {mrm.scale(mela or 22)}: {shown}")
        want = [8, 8] if part else [16]
        found = parts(items)
        good = [set_beats(p, units) for p, units in zip(found, want)]
        if len(found) != len(want) or not all(good):
            notes.append(f"{where}: {' | '.join(f'{float(sum(map(length, p))):g}' for p in found)} units, not "
                         f"{' | '.join(map(str, want))}: {shown}")
        items = joined(items)
        for it in items:
            it["_mela"] = mela
        every += items
        last = None
        for it in items:
            if "_b" in it and last is not None and it["_b"] != last:
                it["beat"] = 1
            last = it.get("_b")
            if it.get("_f"):
                it["u"] = 1
        part += items
        if group not in pages:
            pages[group] = []
        pages[group].append(row.page)
        if part[-1].get("bar") == "||":
            pieces[group].append({"line": part, "page": row.page})
            part = []
    if mela != 72 or part:
        raise SystemExit(f"stopped at mela {mela}, {len(part)} items left")

    for n, verse in verses.items():
        drop_stray_r(n, [it for it in every if it["_mela"] == n and "w" in it], iast(verse).replace(" ", ""), notes)
        sung[n] = "".join(it["w"].replace(" ", "") for it in every if it["_mela"] == n and "w" in it)
    pieces = {g: [dict(b, line=[mrm.clean(it) for it in b["line"]]) if "line" in b else b for b in blocks]
              for g, blocks in pieces.items()}

    plain = lambda t: re.sub("[ṅñṇnmṃ](?=[kgcjṭḍtdpb])", "ṃ", unicodedata.normalize("NFC", t))
    for n, verse in verses.items():
        a, b = plain(sung[n]), plain(iast(verse).replace(" ", ""))
        if a != b:
            notes.append(f"{'mela ' + str(n) if n else 'dhrupada'}: under the swaras {sung[n]}, in the text {iast(verse)}")

    lines = 0
    for group, blocks in pieces.items():
        lines += sum("line" in b for b in blocks)
        first, last = (group - 1) * mrm.GROUP + 1, group * mrm.GROUP
        data = {
            "id": f"B{group}", "checked": False,
            "source": {"book": "BMK", "pdf": mrm.BOOK.name, "pages": sorted(set(pages[group]))},
            "type": "rāgamālikā", "tala": "ādi tāḷam", "composer": "lāvaṇi veṅkaṭa rāv",
            "raga": "madhyamāvatī" if not group else "rāgamālikā",
            "melas": [[n, names[n]] for n in range(first, last + 1)] if group else [],
            "title": "bāhattara mēḷakartā", "mela": None, "janya": None, "blocks": blocks,
        }
        path = mrm.DATA / f"B{group}.json"
        if protected(path):
            print(f"{path.name}: corrected by hand, left alone")
            continue
        write(path, data)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(notes) + "\n")
    print(f"{lines} lines in {len(pieces)} files; {len(notes)} remarks in {REPORT.name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
