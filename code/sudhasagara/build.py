"""Haridasa Kirtana Sudhasagara, vol. 3 (N. Chennakeshavaiah, 1974): the songs
typed from the scan, code/sudhasagara/typed/<n>.txt, made into data/<n>.json
(the format of code/shataka/shataka.py) and checked against the tala.

    python -B code/sudhasagara/build.py            all songs, problems only
    python -B code/sudhasagara/build.py 5 6        these songs
    python -B code/sudhasagara/build.py --book navaratnamale     another book

Typed as for the Shataka (see shataka/typed.py), with these added:
  header  raga, tala, by (composer), title, pages; "book: " a remark kept
  %page 25          the lines after it are on page 25 of the PDF
  # heading / tala  a section in a tala of its own (suladis)
  & before a swara  printed doubled (ಮ್ಮ): stressed
  <g before a swara a small swara printed above it with a ")": come from it
The book's list of corrections (PDF pages 226-229) has been applied; a line
changed beyond that to fit the tala says so in its "*" remark.
"""
import difflib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shataka"))
import shataka  # noqa: E402
import typed  # noqa: E402

# another book in the same way: --book <folder beside this one>, with its own
# typed/, talas.json and book.json ("offset": PDF page less printed page, and
# "labels" for the pages where that does not hold; "turn": degrees to turn the
# pages by to stand upright, "turns" for the pages that need another angle)
if "--book" in sys.argv:
    at = sys.argv.index("--book")
    HERE = HERE.parent / sys.argv[at + 1]
    del sys.argv[at:at + 2]
BOOK = json.loads((HERE / "book.json").read_text(encoding="utf-8"))
PAGES = {k: BOOK.pop(k, d) for k, d in (("offset", 0), ("labels", {}), ("turn", 0), ("turns", {}))}
TALAS = {"ಆದಿ": [2] * 8, "ಮಿಶ್ರ ಛಾಪು": [3, 4], "ಖಂಡ ಛಾಪು": [2, 3], "ಚತುರಶ್ರ ರೂಪಕ": [2, 4],
         "ಚತುರಶ್ರ ಏಕ": [4], "ದೇಶಾದಿ": [4, 4, 4, 4]}
# the same tala as some songs bar it: the one that fits best is used
OTHER = {"ಆದಿ": [[8, 4, 4], [4, 2, 2], [4] * 4, [4, 4, 4, 4, 8, 8], [1] * 16], "ಚತುರಶ್ರ ರೂಪಕ": [[2, 2, 2], [4, 8], [4, 4, 4]],
         "ಚತುರಶ್ರ ಏಕ": [[2, 2], [8], [1] * 4], "ದೇಶಾದಿ": [[2] * 8, [8, 4, 4]], "ಖಂಡ ಛಾಪು": [[4, 6], [5]],
         "ಮಿಶ್ರ ಛಾಪು": [[6, 8], [7]]}
SEEN = HERE / "seen.json"
TALAS_MORE = HERE / "talas.json"
if TALAS_MORE.exists():
    for tala, parts in json.loads(TALAS_MORE.read_text(encoding="utf-8")).items():
        if isinstance(parts[0], list):  # several ways of barring the same tala
            OTHER[tala] = parts[1:] + OTHER.get(tala, [])
            parts = parts[0]
        TALAS[tala] = parts


def label(page):
    """The number printed on a page of the PDF."""
    return PAGES["labels"].get(str(page), page - PAGES["offset"])


def pages_of(head):
    """"12-15" or "38,33,34" (in the order of the song)."""
    out = []
    for part in head["pages"].split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def item(tok):
    extra = {}
    m = re.search(r"<([srgmpdnSRGMPDN][',]?)", tok)
    if m:
        extra["from"] = m[1]
        tok = tok.replace(m[0], "")
    if "&" in tok:
        extra["stress"] = 1
        tok = tok.replace("&", "")
    it = shataka.parse(tok)[0]
    return it | extra


def items(text):
    """typed.items, with & and <; any depth of { }. With "akshara" in book.json
    {{M p} n} after another underline starts both its lines anew ("sp": 2)."""
    out, level, fresh, prev, opened = [], 0, False, 0, 0
    for tok in text.replace("{", " { ").replace("}", " } ").split():
        if tok == "{":
            opened = opened if fresh else level
            level, fresh = level + 1, True
        elif tok == "}":
            level -= 1
        else:
            it = item(tok)
            if level:
                it["u"] = 1 if "bar" in it else level
            if "bar" not in it:
                if level and fresh and prev:
                    it["sp"] = 2 if level > 1 and not opened and BOOK.get("akshara") else 1
                fresh, prev = False, level
            out.append(it)
    if level:
        raise ValueError("unclosed {")
    return out


def load(n, text=None):
    """text: the typed song, if not the file as it stands. Each line block
    keeps in "no" the line of the file it is on; build() takes it out."""
    if text is None:
        text = (HERE / "typed" / f"{n}.txt").read_text(encoding="utf-8")
    head, lyrics, blocks = {}, {}, []
    mode = section = page = None
    sangati = 1
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("%page"):
            page = int(line.split()[1])
        elif line.startswith("= "):
            mode, section = "lyrics", line[2:]
            lyrics[section] = [[]]
        elif line.startswith("# "):
            section, _, tala = (p.strip() for p in line[2:].partition(" / "))
            mode, sangati = "notes", 1
            blocks.append({"heading": section} | ({"tala": tala} if tala else {}))
        elif mode is None and line:
            key, value = line.split(":", 1)
            if key in ("book", "note"):
                head.setdefault(key, []).append(value.strip())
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
                line, _, cue = line.partition(";")
                try:
                    block = {"page": page or pages_of(head)[0], "sangati": sangati} | ({"cue": cue.strip()} if cue.strip() else {})
                    blocks.append(block | {"no": no, "line": items(line)})
                except (ValueError, IndexError) as e:
                    raise SystemExit(f"{n}.txt line {no}: {e}")
    return head, {k: [v for v in vs if v] for k, vs in lyrics.items()}, blocks


def bars(heading, spans, parts, cue=False):
    out = []
    if len(spans) > len(parts) and len(spans) % len(parts) == 2 \
            and spans[-1][0] < parts[1] and spans[-2][0] == parts[0]:
        spans = spans[:-2]      # a bar and a half that lead back to the pallavi
    for k, (t, line) in enumerate(spans):
        want = parts[k % len(parts)]
        # the last bar may only lead back to the pallavi
        if t != want and not (k == len(spans) - 1 and k % len(parts) == 0 and t < want):
            out.append((heading, line, f"part {k % len(parts) + 1}: {float(t):g}, not {want}"))
    left = len(spans) % len(parts)
    if left and not (left == 1 and spans[-1][0] <= parts[0]):
        out.append((heading, spans[-1][1], f"ends after {left} of {len(parts)} parts"))
    return out


def time_problems(data):
    """Bars that do not fill the tala, as (section, line of it, message)."""
    out, parts, name, heading, spans, count, cue = [], None, "", "", [], 0, False
    now = Fraction(0)

    def close():
        if now:
            spans.append((now, count))
        # "upbeat: yes": a section may begin in the middle of an avartana,
        # with only the last bars of it in its first line
        first = [t for t, line in spans if line == 1]
        if data.get("upbeat") and first and len(first) <= len(parts):
            want = parts[len(parts) - len(first):]
            if first[1:] == want[1:] and first[0] <= want[0]:
                del spans[:len(first)]
        elif data.get("upbeat") and spans and spans[0][0] < parts[-1]:
            del spans[0]
        # and the last bar of a section may leave room for the next one's beginning
        if data.get("upbeat") and spans and len(spans) % len(parts) == 0 and spans[-1][0] < parts[-1]:
            spans[-1] = (parts[-1], spans[-1][1])
        if spans:
            tries = [bars(heading, spans, p, cue) for p in [parts] + OTHER.get(name, [])]
            out.extend(min(tries, key=len))

    for b in data["blocks"]:
        if "heading" in b:
            close()
            now = Fraction(0)
            heading, spans, count = b["heading"], [], 0
            name = b.get("tala", data["tala"])
            parts = TALAS[name]
            now = Fraction(0)
        else:
            count += 1
            cue = "cue" in b
            start = len(spans)
            for it in b["line"]:
                if "bar" in it:
                    if now:
                        spans.append((now, count))
                    now = Fraction(0)
                else:
                    now += shataka.units(it)
            # with "upbeat: yes" a line that ends without a bar runs on in the next
            if now and not (data.get("upbeat") and "bar" not in b["line"][-1]):
                spans.append((now, count))
                now = Fraction(0)
            # a short bar on a line of its own that names where to go back to
            if cue and len(spans) == start + 1 and spans[-1][0] < parts[0]:
                spans.pop()
    close()
    return out


def word_problems(data):
    whole = "".join("".join(v) for vs in data["lyrics"].values() for v in vs)
    whole = re.sub(r"[\s\-–।॥,!?.'‘’()]", "", whole)
    out = []
    for heading, lines in shataka.sections(data):
        if shataka.sung(lines) in whole:
            continue
        # a line may start anywhere; a repeat of the pallavi is found by itself
        for k, b in enumerate(lines, 1):
            text = shataka.sung([b])
            if text and text not in whole:
                near = difflib.SequenceMatcher(None, text, whole, autojunk=False).find_longest_match(
                    0, len(text), 0, len(whole))
                start = max(near.b - near.a, 0)
                out.append((f"{heading} {k}", text, f"{text} / {whole[start:start + len(text)]}"))
    return out


def raga_problems(data):
    allowed = {shataka.LETTER_EN[i["s"].lower()] for i in data["arohana"] + data["avarohana"] if "s" in i}
    used = {}
    for b in data["blocks"]:
        for it in b.get("line", []):
            if "s" in it:
                used[shataka.LETTER_EN[it["s"].lower()]] = used.get(shataka.LETTER_EN[it["s"].lower()], 0) + 1
    return {k: v for k, v in used.items() if allowed and k not in allowed}


def jumps(data):
    """Leaps of more than an octave: usually an octave dot missed in the reading."""
    out = []
    for heading, lines in shataka.sections(data):
        prev = None
        for k, b in enumerate(lines, 1):
            for it in b["line"]:
                if "s" in it:
                    pitch = "srgmpdn".index(it["s"].lower()) + 7 * it.get("o", 0)
                    if prev is not None and abs(pitch - prev[0]) >= 6:
                        out.append(f"{heading} {k}: {prev[1]} {it['s']}{ {1: chr(39), -1: ','}.get(it.get('o'), '')}")
                    prev = pitch, it["s"] + {1: "'", -1: ","}.get(it.get("o"), "")
    return out


def seen():
    """What has been looked at in editor.py: {song: {"song": date, "lines": {typed line: date}}}."""
    return json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else {}


def build(n):
    head, lyrics, blocks = load(n)
    done, text = seen().get(str(n), {}), (HERE / "typed" / f"{n}.txt").read_text(encoding="utf-8").splitlines()
    for b in blocks:
        if "line" in b:
            on = done.get("lines", {}).get(text[b.pop("no") - 1].strip())
            if on:
                b["checked"] = {"on": on}
    pages = pages_of(head)
    data = {"id": str(n), "checked": bool(done.get("song")),
            "source": BOOK | {"pdf_pages": [pages[0], pages[-1]], "book_pages": [label(pages[0]), label(pages[-1])]},
            "number": n, "title": head["title"], "composer": head["by"], "raga": head["raga"], "tala": head["tala"],
            "arohana": typed.scale(head.get("aro", "")), "avarohana": typed.scale(head.get("ava", "")),
            "lyrics": lyrics}
    for k in ("book", "note", "upbeat"):
        if k in head:
            data[k] = head[k]
    data["blocks"] = blocks
    path = HERE / "data" / f"{n}.json"
    shataka.write(path, data)
    return data


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    which = [int(a) for a in sys.argv[1:]] or sorted(int(p.stem) for p in (HERE / "typed").glob("*.txt"))
    clean = 0
    for n in which:
        d = build(n)
        t, w, r, j = time_problems(d), word_problems(d), raga_problems(d), jumps(d)
        clean += not t
        print(f"{n} {d['title']} ({d['raga']}, {d['tala']})" + ("" if t or w or r or j else ": ok"))
        for h, k, m in t:
            print(f"   TALA  {h} line {k}: {m}")
        for h, text, diff in w:
            print(f"   words {h}: {diff}")
        if r:
            print(f"   raga  not in the scale: {r}")
        if j:
            print("   leaps " + "; ".join(j))
    print(f"{len(which)} songs, {clean} with every bar right")
