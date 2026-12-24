"""A song of the book read from its pages into code/shataka/data/<n>.json.

    python -B code/shataka/song.py 1            (writes data/1.json and a worksheet)
    python -B code/shataka/song.py 1 --lines    (only lists the notation lines found)

What a person has to read is given in code/shataka/input/<n>.json: the
heading, the scale lines, the lyrics as printed, the notator, and anything
the reading gets wrong ("fix"). The swaras, dots, underlines, arcs and the
place of every syllable are read from the scan (read.py); the syllables'
text comes from the lyrics, in order, starting a section's line again where
the book sings it again. A song already checked by hand is not rewritten.
"""
import json
import sys
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read  # noqa: E402
import shataka  # noqa: E402

INPUT = HERE / "input"
SWARAS = set("srgmpdnSRGMPDN")
LABELS = {"P.": "ಪಲ್ಲವಿ", "A.": "ಅನುಪಲ್ಲವಿ", "C.": "ಚರಣ"}


def songs():
    return {s["n"]: s for s in json.loads((HERE / "songs.json").read_text(encoding="utf-8"))}


def letter_bands(ink):
    """Rows of text on the page: (y0, y1) of each, with underlines taken out
    (an underline would join a swara row to its sahitya)."""
    _, clean = read.underlines(ink, 0, ink.shape[0])
    return read.bands(clean, 60, ink.shape[1] - 60)


def region(band, above):
    """The rows read for a swara row: up to the text row above (arcs and
    dots stand above the letters), and down past its underlines."""
    y0, y1 = band
    return max(y0 - 38, above + 2), y1 + 26


def find_lines(ink, templates):
    """The swara rows of a page: their band, where most glyphs are known
    swaras or bars; [(band, rows read)]."""
    found = []
    bands = letter_bands(ink)
    for k, (y0, y1) in enumerate(bands):
        if not 18 <= y1 - y0 <= 90:
            continue
        # the text row above; a thin row just above (a kampita, an arc) is this row's
        above = next((b[1] for b in reversed(bands[:k]) if b[1] - b[0] >= 15), 0)
        r0, r1 = region((y0, y1), above)
        row = read.swara_row(ink, r0, r1)
        glyphs = [g for g in row["glyphs"] if 60 < g.x0 < ink.shape[1] - 60]
        if len(glyphs) < 2:
            continue
        known = swaras = 0
        has_bar = False
        for g in glyphs:
            label, dist, margin = templates.classify(g, ink)
            if dist < 0.22:
                known += 1
            has_bar |= label in ("|", "||")
            swaras += dist < 0.22 and ((label.lower() in "srgmpdn" and len(label) == 1) or label in ("hold", "x"))
        # a heading such as ॥ ಶ್ರೀ ॥ has bars but hardly any swaras (or holds)
        if has_bar and swaras >= 3 and known >= 0.6 * len(glyphs):
            if found and y0 - found[-1][0][1] < 30:
                continue        # the same row again (its arcs or underline band)
            found.append(((y0, y1), (r0, r1)))
    return found


def syllable_boxes(ink, line_bottom, x_end):
    """The sahitya under a swara row: boxes of syllables, small dots (no
    syllable) and, after the last swara, the cue words."""
    bands = [b for b in read.bands(ink, 60, ink.shape[1] - 60)
             if line_bottom + 18 <= b[0] <= line_bottom + 60 and b[1] - b[0] >= 15]   # not an underline's trace
    if not bands:
        return [], None, None
    y0 = bands[0][0]
    y1 = bands[0][1]
    boxes = read.sahitya_row(ink, y0, y1, 60, ink.shape[1] - 60)
    out, cue = [], []
    for a, b in boxes:
        part = ink[y0:y1, a:b]
        small = part.sum() < 60 and b - a < 12
        if a > x_end + 15:
            cue.append((a, b))
        else:
            out.append((a, b, "dot" if small else "syl"))
    # cue words ("ಗಜವದನ ಬೇಡುವೆ") are wide; a mark at the page's edge is not one
    if sum(b - a for a, b in cue) < 120:
        cue = []
    return out, (y0, y1), cue


def read_line(ink, templates, found, page):
    """One notation line: the items as in the data, with "_x" (the glyph's
    left edge) and doubts."""
    (y0, y1), (r0, r1) = found
    row = read.swara_row(ink, r0, r1)
    glyphs = [g for g in row["glyphs"] if 60 < g.x0 < ink.shape[1] - 60]
    items, doubts, label = [], [], None
    first_bar = next((i for i, g in enumerate(glyphs)
                      if templates.classify(g, ink)[0] in ("|", "||")), 0)
    for g in glyphs[:first_bar]:
        lab, dist, margin = templates.classify(g, ink)
        label = lab if lab in LABELS else label
    for g in glyphs[first_bar:]:
        lab, dist, margin = templates.classify(g, ink, labels=False)
        it = {"_x": g.x0, "_x1": g.x1, "_cx": g.cx}
        if lab in ("|", "||"):
            it["bar"] = lab
        elif lab == "x":
            it["rest"] = 1
        elif lab == "hold":
            it["dot"] = 1
        elif lab in SWARAS:
            it["s"] = lab
            if g.octave:
                it["o"] = g.octave
        else:
            it["x"] = lab
        if dist > 0.12 or margin < 0.05:
            doubts.append(f"x{g.x0}: «{lab}»? (ದೂರ {dist:.2f})")
        for d in g.doubts:
            doubts.append(f"x{g.x0}: {d}")
        items.append(it)
    # underlines: a swara under a line is in second speed; a gap between
    # lines starts a new one
    # a thick underline is found twice, once a little lower: keep the longer
    found_lines = sorted(row["underlines"], key=lambda l: l[1] - l[2])
    kept = []
    for y, a, b in found_lines:
        if not any(abs(y - y2) <= 6 and a2 - 6 <= a and b <= b2 + 6 for y2, a2, b2 in kept):
            kept.append((y, a, b))
    for y, a, b in kept:
        level = 1
        group = [it for it in items if "bar" not in it and a - 8 <= it["_cx"] <= b + 8]
        for n, it in enumerate(group):
            it["u"] = max(it.get("u", 0), level)
            if n == 0:
                it["sp"] = 1
        bars = [it for it in items if "bar" in it and a <= it["_cx"] <= b]
        for it in bars:
            it["u"] = 1
    # an underline that just goes on from the swara before is not a new one
    prev = None
    for it in items:
        if "bar" in it:
            continue
        if it.get("sp") and not (prev and prev.get("u")):
            del it["sp"]
        prev = it
    # arcs and kampita
    timed = [it for it in items if "bar" not in it]
    for kind, blob, covered in row["marks"]:
        xs = {g.x0 for g in covered}
        under = [it for it in timed if it["_x"] in xs]
        if not under:
            continue
        if kind == "arc":
            # an arc joins two notes or more; one that ends short of its
            # last letter still reaches it
            span = len(under)
            if span == 1:
                k = timed.index(under[0])
                span = 2 if k + 1 < len(timed) else 1
            if span >= 2:
                under[0]["arc"] = span
        elif kind == "sign":
            target = min(under, key=lambda it: abs(it["_cx"] - (blob.x0 + blob.x1) / 2))
            target.setdefault("g", []).append("ˇ")
        elif kind == "kampita" or len(under) == 1:
            target = max(under, key=lambda it: min(it["_x1"], blob.x1) - max(it["_x"], blob.x0))
            target.setdefault("g", []).append("∼")
    x_end = max((it["_x1"] for it in items), default=0)
    sylls, sahitya_band, cue = syllable_boxes(ink, row["bottom"], x_end)
    # the ink of the sahitya row, column by column (for splitting boxes)
    cols = ink[sahitya_band[0]:sahitya_band[1]].sum(0) if sahitya_band else None
    return {"page": page, "band": [int(y0), int(y1)], "rows": [int(r0), int(r1)], "label": label, "items": items,
            "syllables": sylls, "cue": bool(cue), "doubts": doubts, "_cols": cols,
            "y": [int(y0) - 45, int(row["bottom"]) + 75]}


def akshara_split(text):
    """Kannada text into aksharas: a consonant cluster with its vowel sign,
    anusvara or visarga."""
    VIRAMA, SIGNS = "್", set("ಾಿೀುೂೃೄೆೇೈೊೋೌಂಃ಼")
    out = []
    for ch in text:
        if ch == " ":
            continue
        if out and (ch in SIGNS or ch == VIRAMA or out[-1].endswith(VIRAMA)):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def place_syllables(line, words):
    """Give each syllable box a word (from words, in order) and put it on the
    swara at or just to the right of where the box starts."""
    timed = [it for it in line["items"] if "s" in it]
    starts = [it["_x"] for it in timed]
    cols = line.get("_cols")
    k = 0
    boxes = list(line["syllables"])
    while boxes:
        a, b, kind = boxes.pop(0)
        # syllables printed close together come as one box: one that reaches
        # the next swara's place is two, unless its syllable is a conjunct
        # (ರ್ಯ is wide); cut where the ink is least
        word = words[k] if k < len(words) else ""
        nxt = [x for x in starts if a + 20 < x - 15 < b - 15]
        if kind == "syl" and nxt and cols is not None and not set("್ಂಃ") & set(word):
            lo, hi = nxt[0] - 30, min(nxt[0] + 5, b - 12)
            if hi > lo:
                # the widest clean gap there; the parts of one letter (ಯ, ಮ)
                # and its vowel sign stand 4 columns apart at most
                gaps = read.runs(cols[lo:hi] == 0)
                wide = max(gaps, key=lambda g: g[1] - g[0], default=None)
                cut = lo + (wide[0] + wide[1]) // 2 if wide else lo
                if wide and wide[1] - wide[0] + 1 >= 5 and cut - a >= 18 and b - cut >= 15:
                    boxes.insert(0, (cut, b, kind))
                    b = cut
        target = next((it for it in timed if it["_x"] >= a - 15 and "w" not in it), None)
        if kind == "dot" and (target is None or not target["_x"] - 15 <= a <= target["_x1"] + 5):
            continue                    # a speck between syllables, not under a swara
        if target is None:
            line["doubts"].append(f"x{a}: ಸಾಹಿತ್ಯಕ್ಕೆ ಸ್ವರವಿಲ್ಲ / no swara for the syllable")
            continue
        if kind == "dot":
            target["w"] = "."
        else:
            target["w"] = words[k] if k < len(words) else "?"
            k += 1
    return k


def build(n, show_lines=False):
    meta = songs()[n]
    doc = fitz.open(read.BOOK)
    templates = read.Templates()
    lines = []
    for page in range(meta["pdf_page"], meta["pdf_last"] + 1):
        ink = read.page_ink(doc, page)
        for found in find_lines(ink, templates):
            lines.append(read_line(ink, templates, found, page))
    if show_lines:
        for ln in lines:
            print(ln["page"], ln["band"], ln["label"], " ".join(
                it.get("bar") or ("x" if "rest" in it else "." if "dot" in it else it.get("s", "?") +
                                  ("'" if it.get("o") == 1 else "," if it.get("o") == -1 else ""))
                for it in ln["items"]), "|", len([s for s in ln["syllables"] if s[2] == "syl"]), "syl",
                "cue" if ln["cue"] else "")
        return lines
    given = json.loads((INPUT / f"{n}.json").read_text(encoding="utf-8"))
    data = assemble(n, meta, given, lines)
    out = shataka.DATA / f"{n}.json"
    if out.exists() and (shataka.load(n).get("checked") or shataka.load(n).get("edited")):
        print(f"song {n} is checked or corrected by hand: not rewritten")
        return data
    shataka.write(out, data)
    return data


def assemble(n, meta, given, lines):
    """The data of a song: sections from the line labels (or the input),
    syllables from the lyrics."""
    blocks, section = [], None
    lyrics = given["lyrics"]
    # the sections in the order they come, each line with its section
    order = given.get("sections")       # [[first line index, heading], ...] when the labels are not printed
    starts = {i: h for i, h in order} if order else {}
    pointer = {}                         # section -> index into its lyric's aksharas
    fixes = given.get("fix", {})
    for i, ln in enumerate(lines):
        heading = starts.get(i) or (LABELS.get(ln["label"]) if ln["label"] else None)
        if heading and heading != section:
            section = heading
            blocks.append({"heading": section})
        # the words as printed under the notation, where they differ from the lyric
        sung = given.get("sung", {}).get(section)
        text = sung if sung else "".join(sum(lyrics.get(section, [[]]), [])) if section else ""
        aks = akshara_split(text)
        first_line_aks = akshara_split("".join(lyrics.get(section, [[""]])[0][:1]))
        # syllables: go on in the lyric; start the section's text again when
        # a new avartana (a line opening with ॥) begins where the text began
        pos = pointer.get(section, 0)
        opens = ln["items"] and ln["items"][0].get("bar") == "||"
        nsyl = len([s for s in ln["syllables"] if s[2] == "syl"])
        if opens and pos >= len(first_line_aks) and pos > 0 and given.get("restart", {}).get(str(i), True):
            pos = 0 if pos >= len(aks) or str(i) in given.get("restart_at", {}) else pos
        # a line that sings other words than the next ones (a refrain coming
        # back) is given its text; the lyric goes on after it as before
        own = given.get("text", {}).get(str(i))
        if own is not None:
            place_syllables(ln, akshara_split(own))
        else:
            used = place_syllables(ln, aks[pos:])
            pointer[section] = pos + used
        items = [{k: v for k, v in it.items() if not k.startswith("_")} for it in ln["items"]]
        block = {"page": ln["page"], "y": ln["y"], "rows": ln["rows"], "line": items}
        if str(i) in given.get("sangati", {}):
            block["sangati"] = given["sangati"][str(i)]
        if ln["cue"]:
            block["cue"] = given.get("cue", "")
        if ln["doubts"]:
            block["doubt"] = "; ".join(ln["doubts"])
        # corrections, after looking at the scan: the line in short text
        # (shataka.parse), or "ok" when the reading was right
        fix = fixes.get(str(i))
        if fix:
            if fix != "ok":
                block["line"] = shataka.parse(fix) if isinstance(fix, str) else fix
            block.pop("doubt", None)
        # a question left for the person checking (as printed, but odd)
        if str(i) in given.get("doubt", {}):
            block["doubt"] = given["doubt"][str(i)]
        if str(i) in given.get("resolved", {}):
            block["resolved"] = given["resolved"][str(i)]
        blocks.append(block)
    for note in given.get("notes", []):
        blocks.append({"note": note})
    data = {"id": str(n), "checked": False,
            "source": {"book": "ಪುರಂದರ ದಾಸರ ಕೃತಿ ಶತಕ", "pdf": read.BOOK.name,
                       "pdf_pages": [meta["pdf_page"], meta["pdf_last"]],
                       "book_pages": [meta["book_page"], meta["pdf_last"] - 26]},
            "number": n, "heading": given.get("heading", ""), "title": given.get("title", meta["title"]),
            "raga": meta["raga"], "raga_en": meta["raga_en"], "tala": meta["tala"],
            "notation_by": given.get("notation_by", ["", ""]),
            "arohana": given.get("arohana", []), "avarohana": given.get("avarohana", []),
            "lyrics": lyrics, "blocks": blocks}
    if given.get("sung"):
        data["sung"] = given["sung"]
    return data





def worksheet(n, lines, folder, scale=0.75):
    """A page for checking the reading against the book: each scanned line,
    and under it what was read, every swara and syllable at the place of the
    letter it was read from (doubtful ones in red)."""
    doc = fitz.open(read.BOOK)
    folder = Path(folder)
    (folder / "img").mkdir(parents=True, exist_ok=True)
    from PIL import Image
    out = ['<!DOCTYPE html><html lang="kn"><head><meta charset="utf-8"><style>'
           'body{font-family:"Noto Sans Kannada","Tunga",sans-serif;margin:8px;width:1200px}'
           '.ln{position:relative;margin:0 0 14px;border-bottom:1px solid #ccc}'
           '.ln img{display:block} .rd{position:relative;height:58px}'
           '.rd span{position:absolute;font-size:19px;white-space:nowrap} .rd .w{top:30px;color:#1b4f8a;font-size:16px}'
           '.rd .bad{color:#c00;font-weight:bold} .u1{border-bottom:2px solid #000} .o1::before{content:"•";position:absolute;'
           'top:-4px;left:30%;font-size:10px;color:#c00} .m1::after{content:"•";position:absolute;bottom:-6px;left:30%;font-size:10px;color:#c00}'
           '.n{position:absolute;left:0;top:0;font-size:12px;color:#888}</style></head><body>']
    for i, ln in enumerate(lines):
        gray = read.page_gray(doc, ln["page"])
        y0, y1 = max(ln["y"][0], 0), ln["y"][1]
        x0 = 60
        img = Image.fromarray(gray[y0:y1, x0:gray.shape[1] - 60])
        img = img.resize((int(img.width * scale), int(img.height * scale)))
        name = f"img/w{n}_{i:02d}.png"
        img.save(folder / name)
        bad = {int(d.split(":")[0][1:]) for d in ln["doubts"] if d.startswith("x") and d.split(":")[0][1:].isdigit()}
        spans = []
        for it in ln["items"]:
            x = (it["_x"] - x0) * scale
            if "bar" in it:
                text = "॥" if it["bar"] == "||" else "।"
            elif "rest" in it:
                text = "×"
            elif "dot" in it:
                text = "ೀ"
            elif "s" in it:
                text = shataka.SWARA_KN[it["s"]]
            else:
                text = "?" + it.get("x", "")
            cls = []
            if it.get("u"):
                cls.append("u1")
            if it.get("o", 0) > 0:
                cls.append("o1")
            if it.get("o", 0) < 0:
                cls.append("m1")
            if it["_x"] in bad:
                cls.append("bad")
            extra = "".join(it.get("g", [])) + (f"⌒{it['arc']}" if it.get("arc") else "")
            spans.append(f'<span class="{" ".join(cls)}" style="left:{x:.0f}px">{text}{extra}</span>')
            if it.get("w"):
                spans.append(f'<span class="w" style="left:{x:.0f}px">{it["w"]}</span>')
        out.append(f'<div class="ln"><span class="n">{i}</span><img src="{name}"><div class="rd">{"".join(spans)}</div></div>')
    out.append("</body></html>")
    (folder / f"w{n}.html").write_text("\n".join(out), encoding="utf-8")
    return folder / f"w{n}.html"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    number = int(sys.argv[1])
    if "--sheet" in sys.argv:
        doc = fitz.open(read.BOOK)
        templates = read.Templates()
        meta = songs()[number]
        lines = []
        for page in range(meta["pdf_page"], meta["pdf_last"] + 1):
            ink = read.page_ink(doc, page)
            for f in find_lines(ink, templates):
                lines.append(read_line(ink, templates, f, page))
        if (INPUT / f"{number}.json").exists():
            given = json.loads((INPUT / f"{number}.json").read_text(encoding="utf-8"))
            data = assemble(number, meta, given, lines)
            k = 0
            for b in data["blocks"]:
                if "line" in b:
                    print(k, b["page"], "!" if b.get("doubt") else " ", shataka.tokens(b["line"]))
                    k += 1
        print(worksheet(number, lines, sys.argv[sys.argv.index("--sheet") + 1]))
    else:
        build(number, show_lines="--lines" in sys.argv)
