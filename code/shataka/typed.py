"""Songs typed from the scan, compared with the machine's reading.

  python -B code/shataka/typed.py pages 4 <folder>   page pictures to read from
  python -B code/shataka/typed.py 4                  build data/4.json, list disagreements

code/shataka/typed/<n>.txt: header lines "key: value" (heading, title, by, aro,
ava, note, words-ok, doubt), then lyrics, one line of the book a line, under
"= ಪಲ್ಲವಿ" (a blank line starts a new verse), then the notation under
"# ಪಲ್ಲವಿ", one line of the book a line, in the short text of shataka.parse with
{ } round an underlined group ({{ }} twice underlined); "--" starts a new
sangati; "; words" at the end is the cue; "! text" on the next line is a
question about the line, "* text" a note on it.  A line the reader does not
find is typed with "@page,y0,y1 " in front.
"""
import difflib
import json
import re
import sys
from pathlib import Path

import fitz
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read  # noqa: E402
import shataka  # noqa: E402
import song  # noqa: E402

BY = {"ಬಿ.ಕೆ.ಪ.": "ಶ್ರೀ ಬಿ. ಕೆ. ಪದ್ಮನಾಭರಾಯರು", "ಟಿ.ಕ.ರಾ.": "ಶ್ರೀ ಟಿ. ಕರಿಗಿರಿರಾಯರು",
      "ಎ.ಚ.": "ಶ್ರೀ ಎ. ಚನ್ನಕೇಶವಯ್ಯನವರು", "ಎಂ.ಎಲ್.ವಿ.": "ಶ್ರೀಮತಿ ಎಂ. ಎಲ್. ವಸಂತಕುಮಾರಿ",
      "ಎಲ್.ರಾ.ರಾ.": "ಶ್ರೀ ಎಲ್. ರಾಜಾರಾಯರು", "ಬೆ.ವ.ಐ.": "ಶ್ರೀ ಬೆಳಕವಾಡಿ ವರದರಾಜಯ್ಯಂಗಾರ್ಯರು",
      "ರಾಜಶ್ರೀ": "ಶ್ರೀ ಕೆ. ಶ್ರೀನಿವಾಸ ಅಯ್ಯಂಗಾರ್ಯರು"}


def items(text):
    """shataka.parse, with { } for underlined groups."""
    out, level, fresh, prev_u = [], 0, False, 0
    for tok in text.replace("{", " { ").replace("}", " } ").split():
        if tok == "{":
            level, fresh = level + 1, True
        elif tok == "}":
            level -= 1
        else:
            it = shataka.parse(tok)[0]
            if level:
                it["u"] = 1 if "bar" in it else level
            if "bar" not in it:
                if level and fresh and prev_u:
                    it["sp"] = 1
                fresh, prev_u = False, level
            out.append(it)
    if level:
        raise ValueError("unclosed { in " + text)
    return out


def scale(text):
    out = []
    for tok in text.split():
        m = re.match(r"^(.*?[a-zA-Z.][',]?)(\d?)$", tok)
        it = shataka.parse(m[1])[0]
        if m[2]:
            it = {"s": it.pop("s"), "n": int(m[2]), **it}
        out.append(it)
    return out


def load(n):
    head, lyrics, blocks = {"note": []}, {}, []
    mode = section = None
    sangati = 1
    for no, raw in enumerate((HERE / "typed" / f"{n}.txt").read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if line.startswith("= "):
            mode, section = "lyrics", line[2:]
            lyrics[section] = [[]]
        elif line.startswith("# "):
            mode, section, sangati = "notes", line[2:], 1
            blocks.append({"heading": section})
        elif mode is None and line:
            key, value = line.split(":", 1)
            if key == "note":
                head["note"].append(value.strip())
            else:
                head[key] = value.strip()
        elif mode == "lyrics":
            if line:
                lyrics[section][-1].append(line)
            elif lyrics[section][-1]:
                lyrics[section].append([])
        elif mode == "notes" and line:
            if line == "--":
                sangati += 1
            elif line[0] in "!*":
                blocks[-1]["doubt" if line[0] == "!" else "remark"] = line[1:].strip()
            else:
                block = {"sangati": sangati}
                m = re.match(r"@(\d+),(\d+),(\d+)\s+(.*)", line)
                if m:
                    block |= {"page": int(m[1]), "y": [int(m[2]), int(m[3])]}
                    line = m[4]
                line, _, cue = line.partition(";")
                if cue.strip():
                    block["cue"] = cue.strip()
                try:
                    block["line"] = items(line)
                except (ValueError, IndexError) as e:
                    raise SystemExit(f"{n}.txt line {no}: {e}")
                blocks.append(block)
    for k in lyrics:
        lyrics[k] = [v for v in lyrics[k] if v]
    return head, lyrics, blocks


def key(it):
    if "bar" in it:
        return it["bar"]
    base = it["s"] if "s" in it else "x" if "rest" in it else "." if "dot" in it else "?"
    return str(base) + {1: "'", -1: ","}.get(it.get("o"), "")


def full(it):
    return (key(it), bool(it.get("u")), it.get("arc", 0), "".join(it.get("g", [])))


def similar(a, b):
    return difflib.SequenceMatcher(None, [key(i).lower() for i in a], [key(i).lower() for i in b]).ratio()


def align(typed, lines):
    """Pair typed lines with read lines, in order, for the most alike."""
    n, m = len(typed), len(lines)
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    sim = [[similar(t, l) for l in lines] for t in typed]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            best[i][j] = max(best[i + 1][j], best[i][j + 1], best[i + 1][j + 1] + sim[i][j])
    i = j = 0
    pairs = {}
    while i < n and j < m:
        if best[i][j] == best[i + 1][j + 1] + sim[i][j] and sim[i][j] > 0.3:
            pairs[i] = j
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return pairs


def compare(no, block, ln):
    """What the typed line and the read line disagree on."""
    out = []
    a, b = block["line"], ln["items"]
    ka, kb = [key(i) for i in a], [key(i) for i in b]
    at = {}
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if op == "equal":
            at.update({a0 + k: b0 + k for k in range(a1 - a0)})
        else:
            if a1 - a0 == b1 - b0:
                at.update({a0 + k: b0 + k for k in range(a1 - a0)})
            if [k.rstrip(",") for k in ka[a0:a1]] == kb[b0:b1]:
                out.append(f"#{a0 + 1} {' '.join(ka[a0:a1])} mandra?")
                continue
            out.append(f"#{a0 + 1} typed {' '.join(ka[a0:a1]) or '-'} / read {' '.join(kb[b0:b1]) or '-'}")
    for i, j in at.items():
        if "bar" in a[i]:
            continue
        fa, fb = full(a[i]), full(b[j])
        for what, x, y in (("line", fa[1], fb[1]), ("arc", fa[2], fb[2]), ("mark", fa[3], fb[3])):
            if x != y:
                out.append(f"#{i + 1} {ka[i]} {what} {x}/{y}")
    # each syllable of the scan stands on a swara that has one, and the other way
    # (which swaras carry a syllable; the words themselves are typed)
    for i, j in at.items():
        b[j].pop("w", None)
    song.place_syllables(ln, [i["w"] for i in a if i.get("w") and i["w"] != "."])
    moved = []
    for i, j in at.items():
        wa, wb = a[i].get("w", ".") != ".", b[j].get("w", ".") != "."
        if wa != wb:
            moved.append(f"#{i + 1} {ka[i]} {'typed ' + a[i]['w'] if wa else 'read'}")
    if moved:
        out.append("words at " + ", ".join(moved))
    return out


def build(n):
    head, lyrics, blocks = load(n)
    meta = song.songs()[n]
    doc = fitz.open(read.BOOK)
    templates = read.Templates()
    lines = []
    for page in range(meta["pdf_page"], meta["pdf_last"] + 1):
        ink = read.page_ink(doc, page)
        for found in song.find_lines(ink, templates):
            lines.append(song.read_line(ink, templates, found, page))
    typed = [b for b in blocks if "line" in b and "page" not in b]
    read_lines = len(lines)
    pairs = align([b["line"] for b in typed], [l["items"] for l in lines])
    report = []
    for i, b in enumerate(typed):
        if i not in pairs and len(b["line"]) <= 5:
            # a short lead-in: too few letters for the reader to be sure of
            # it, but a row just like it stands between its neighbours
            before = [lines[pairs[k]] for k in pairs if k < i]
            after = [lines[pairs[k]] for k in pairs if k > i]
            lo = (before[-1]["page"], before[-1]["band"][1]) if before else (0, 0)
            hi = (after[0]["page"], after[0]["band"][0]) if after else (999, 0)
            for page in range(max(lo[0], meta["pdf_page"]), min(hi[0], meta["pdf_last"]) + 1):
                ink = read.page_ink(doc, page)
                bands = song.letter_bands(ink)
                for k, band in enumerate(bands):
                    if not (18 <= band[1] - band[0] <= 90 and lo < (page, band[0]) < hi):
                        continue
                    above = next((x[1] for x in reversed(bands[:k]) if x[1] - x[0] >= 15), 0)
                    ln = song.read_line(ink, templates, (band, song.region(band, above)), page)
                    if ln["items"] and i not in pairs and similar(b["line"], ln["items"]) >= 0.66:
                        pairs[i] = len(lines)
                        lines.append(ln)
        if i not in pairs:
            report.append(f"L{i + 1} NOT FOUND on the scan: {shataka.tokens(b['line'])}")
            continue
        ln = lines[pairs[i]]
        b |= {"page": ln["page"], "y": ln["y"], "rows": ln["rows"]}
        diffs = compare(i, b, ln)
        if diffs:
            report.append(f"L{i + 1} p{ln['page']} y{ln['band'][0]}: " + " | ".join(diffs))
    for j, ln in enumerate(lines):
        if j < read_lines and j not in pairs.values():
            report.append(f"read but not typed: p{ln['page']} y{ln['band'][0]}: " +
                          " ".join(key(it) for it in ln["items"]))
    for note in head["note"]:
        blocks.append({"note": note})
    by = head.get("by", "")
    order = ("page", "y", "rows", "sangati", "cue", "line", "doubt", "remark")
    blocks = [{k: b[k] for k in order if k in b} if "line" in b else b for b in blocks]
    data = {"id": str(n), "checked": False,
            "source": {"book": "ಪುರಂದರ ದಾಸರ ಕೃತಿ ಶತಕ", "pdf": read.BOOK.name,
                       "pdf_pages": [meta["pdf_page"], meta["pdf_last"]],
                       "book_pages": [meta["book_page"], meta["pdf_last"] - 26]},
            "number": n, "heading": head.get("heading", ""), "title": head.get("title", meta["title"]),
            "raga": meta["raga"], "raga_en": meta["raga_en"], "tala": meta["tala"],
            "notation_by": [by, BY.get(by, "")],
            "arohana": scale(head.get("aro", "")), "avarohana": scale(head.get("ava", "")),
            "lyrics": lyrics, "blocks": blocks}
    if head.get("doubt"):
        data["doubt"] = head["doubt"]
    if head.get("words-ok"):
        data["words_ok"] = True
    out = shataka.DATA / f"{n}.json"
    if out.exists() and (shataka.load(n).get("checked") or shataka.load(n).get("edited")):
        raise SystemExit(f"song {n} is checked or corrected by hand: not rewritten")
    shataka.write(out, data)
    print("\n".join(report) or "no disagreement")
    print(f"-- {len(typed)} lines")
    problems, _ = shataka.check(data)
    for where, text in problems:
        print("  !!", where, text)


def pages(n, folder):
    meta = song.songs()[n]
    doc = fitz.open(read.BOOK)
    for page in range(meta["pdf_page"], meta["pdf_last"] + 1):
        g = read.page_gray(doc, page)
        ink = read.page_ink(doc, page)[60:-60, 60:-60]
        rows = [i for i, v in enumerate(ink.sum(1)) if v > 8]
        g = g[60 + rows[0] - 15:60 + rows[-1] + 15, 60:1560]
        im = Image.fromarray(g)
        im.resize((int(im.width * 0.68), int(im.height * 0.68)), Image.LANCZOS).save(Path(folder) / f"t{page}.png")
        print(f"t{page}.png")


def zoom(page, y0, y1, out):
    """A strip of a page, at full size."""
    g = read.page_gray(fitz.open(read.BOOK), page)
    Image.fromarray(g[y0:y1, 130:1480]).save(out)


def strips(wanted, out):
    """Several strips "page:y" (y as the comparison gives it) under one another."""
    doc, parts = fitz.open(read.BOOK), []
    for w in wanted:
        page, y = map(int, w.split(":"))
        g = read.page_gray(doc, page)
        parts.append(Image.fromarray(g[max(y - 48, 0):y + 125, 90:1540]))
    sheet = Image.new("L", (1450, sum(p.height + 6 for p in parts)), 128)
    y = 0
    for p in parts:
        sheet.paste(p, (0, y))
        y += p.height + 6
    sheet.save(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "zoom":
        zoom(*map(int, sys.argv[2:5]), sys.argv[5])
    elif sys.argv[1] == "strips":
        strips(sys.argv[2:-1], sys.argv[-1])
    elif sys.argv[1] == "pages":
        for a in sys.argv[2:-1]:
            pages(int(a), sys.argv[-1])
    else:
        for a in sys.argv[1:]:
            print(f"== {a}")
            build(int(a))
