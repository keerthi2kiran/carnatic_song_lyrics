"""Purandara Dasara Kriti Shataka (B. Venkateshacharya, 1964 centenary book):
its notation read from the scanned PDF, one song to code/shataka/data/<n>.json.

The book's notation, as printed (see the song pages, e.g. book pages 4-5):
  ಸ ರಿ ಗ ...       one unit; a long letter (ಸಾ ಪಾ) two units
  ೀ                 (a dirgha sign on its own) the swara before is held one
                    more unit. Shown (see joined): after a short swara the
                    two make the long letter (ರಿ ೀ ರೀ); else "." (ಪಾ ೀ ಪಾ .)
  ×                 a rest of one unit (where the song starts after the beat)
  underline         the swaras under it take half their time
  arc ⌒             over the notes it joins; wavy line ∼ above: kampita
  dot above/below   tara / mandra
  । ॥               bars of the tala; ". ." under swaras: no syllable
Adi tala is 16 units: laghu 8, drutam 4, drutam 4.

Data items are like code/ssp/data: {"s": "p"} short, {"s": "P"} long, "o": 1
tara / -1 mandra, "u": 1 underlined, "sp": 1 starts a new underline, "arc": n
an arc over n notes from this one, "g": ["∼"], "w" the syllable; {"dot": 1}
for ೀ, {"rest": 1} for ×, {"bar": "|"} or "||" ("u": 1: inside an underline).
A line block has "page" (of the PDF, from 1), "y" (its rows in the page
image, for the review crops), "sangati", "doubt" where the reading is unsure,
and "resolved": {"note", "on"} once the user has settled one. editor.py adds:
"checked": {"on"} on a line looked at (its doubt is then closed), "was" the
line as first typed if it was corrected, "accepted" on the song: the points
(point_key) that are right as they stand, and "edited", so that typed.py and
song.py do not write over the song.

    python -B code/shataka/shataka.py 2        (checks a song)
"""
import difflib
import functools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CODE = HERE.parent

TALAS = {"ಆದಿ": [8, 4, 4], "ಖಂಡ ಛಾಪು": [2, 3], "ಮಿಶ್ರ ಛಾಪು": [3, 4], "ರೂಪಕ": [2, 4],
         "ಮಿಶ್ರ ಏಕ": [3.5], "ಖಂಡ ಏಕ": [5]}
SWARA_KN = {"s": "ಸ", "r": "ರಿ", "g": "ಗ", "m": "ಮ", "p": "ಪ", "d": "ಧ", "n": "ನಿ",
            "S": "ಸಾ", "R": "ರೀ", "G": "ಗಾ", "M": "ಮಾ", "P": "ಪಾ", "D": "ಧಾ", "N": "ನೀ"}
LETTER_EN = {"s": "S", "r": "R", "g": "G", "m": "M", "p": "P", "d": "D", "n": "N"}


def load(number):
    return json.loads((DATA / f"{number}.json").read_text(encoding="utf-8"))


def write(path, data):
    """As code/ssp/store.py writes: one item to a line, every block key kept."""
    head = f'"id": {json.dumps(data["id"])}, "checked": {json.dumps(bool(data.get("checked")))}'
    lines = ["{" + head + ","]
    for k, v in data.items():
        if k not in ("id", "checked", "blocks"):
            lines.append(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},")
    lines.append(' "blocks": [')
    for n, block in enumerate(data["blocks"]):
        comma = "," if n < len(data["blocks"]) - 1 else ""
        if "line" in block:
            rest = ", ".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}"
                             for k, v in block.items() if k != "line")
            inner = ",\n   ".join(json.dumps(it, ensure_ascii=False) for it in block["line"])
            lines.append(f'  {{{rest}, "line": [\n   {inner}]}}{comma}')
        else:
            lines.append("  " + json.dumps(block, ensure_ascii=False) + comma)
    lines.append(" ]")
    lines.append("}")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def units(item):
    """Time of one item, in units (a short swara is 1)."""
    if "s" in item:
        t = Fraction(2 if item["s"].isupper() else 1)
    elif "dot" in item or "rest" in item:
        t = Fraction(1)
    else:
        return Fraction(0)
    return t / 2 ** item.get("u", 0)


def joined(items):
    """The line as it is shown: the book's ೀ after a short swara makes it long
    (ರಿ ೀ ರೀ, the same two units); anywhere else, on its own or after a long
    swara (ಪಾ ೀ), it is a "." ({"dot": 1}). Only at the same speed: after a
    swara under another underline, or across a bar, it stays a dot. Arcs are
    turned into "_close" counts on the note each one ends on, so they keep
    the notes they covered. The items are copies; the data is unchanged."""
    out = [dict(it) for it in items]
    timed = [it for it in out if "bar" not in it]
    for i, it in enumerate(timed):
        if it.get("arc"):
            last = timed[min(i + it["arc"], len(timed)) - 1]
            last["_close"] = last.get("_close", 0) + 1
    shown = []
    for it in out:
        prev = shown[-1] if shown else None
        if ("dot" in it and prev and "s" in prev and prev["s"].islower()
                and prev.get("u", 0) == it.get("u", 0) and not it.get("sp")):
            prev["s"] = prev["s"].upper()
            if it.get("w") and it["w"] != "." and not prev.get("w"):
                prev["w"] = it["w"]
            prev["_close"] = prev.get("_close", 0) + it.get("_close", 0)
            continue
        shown.append(it)
    return shown


def sections(data):
    """[(heading, [line block, ...])] in order."""
    out = []
    for block in data["blocks"]:
        if "heading" in block:
            out.append((block["heading"], []))
        elif "line" in block and out:
            out[-1][1].append(block)
    return out


def sung(lines):
    return "".join(it.get("w", "") for b in lines for it in b["line"]).replace(".", "")


def word_differences(text, lyric):
    """Where the words under the notation differ from the lyric: «ಡ» (ಡೆ)."""
    out = []
    blocks = difflib.SequenceMatcher(None, lyric, text, autojunk=False).get_matching_blocks()
    blocks = [b for b in blocks if b.size]
    for x, y in zip(blocks, blocks[1:]):
        a, b = lyric[x.a + x.size:y.a], text[x.b + x.size:y.b]
        if a or b:
            out.append(f"«{text[max(x.b + x.size - 4, 0):y.b + 3]}» ({lyric[max(x.a + x.size - 4, 0):y.a + 3]})"
                       if len(a) < 12 else f"«{text[max(x.b + x.size - 4, 0):y.b + 3]}»")
    return ", ".join(out) or "ಆರಂಭ ಅಥವಾ ಕೊನೆ"


def fmt(t):
    return str(t) if t.denominator == 1 else f"{float(t):g}"


def point_key(p):
    return f"{p['kind']}|{p['where']}|{p['text']}"


def closed(data, p):
    """Settled by the user: accepted as it is, or its lines are checked (one
    line of each group in "lines" is enough: a part of the tala may lie on two)."""
    return (point_key(p) in data.get("accepted", {})
            or bool(p["lines"]) and all(any(data["blocks"][i].get("checked") for i in group) for group in p["lines"]))


def check(data):
    """Problems still open, as (where, message) pairs; and notes that are not problems."""
    found, notes = points(data)
    return ([(p["where"], p["text"]) for p in found if not closed(data, p)],
            notes + [(p["where"], "ನೋಡಿ ಆಗಿದೆ / looked at: " + p["text"]) for p in found if closed(data, p)])


def points(data):
    """Everything to look at, settled or not: {"kind", "where", "text", "lines"},
    "lines" the groups of blocks (their numbers) it is about; and the notes."""
    problems, notes = [], []
    number = {id(b): i for i, b in enumerate(data["blocks"])}

    def bad(kind, where, text, lines=()):
        problems.append({"kind": kind, "where": where, "text": text, "lines": [sorted(g) for g in lines]})

    parts = TALAS.get(data["tala"])
    for heading, lines in sections(data):
        # 1. Time: the bars of each sangati follow the tala; a closing lead-in
        # (back to the pallavi) must fill what the pallavi starts with.
        by_sangati = {}
        for b in lines:
            by_sangati.setdefault(b.get("sangati", 1), []).append(b)
        for sangati, group in by_sangati.items():
            spans, on = [Fraction(0)], [set()]
            for b in group:
                for it in b["line"]:
                    if "bar" in it:
                        spans.append(Fraction(0))
                        on.append(set())
                    else:
                        spans[-1] += units(it)
                        on[-1].add(number[id(b)])
            on = [o for s, o in zip(spans, on) if s]
            spans = [s for s in spans if s]
            where = f"{heading} {sangati}"
            if parts and sum(spans) % sum(parts) == 0:
                # an avartana over two lines has a bar in the middle of a part too
                ends = {sum(spans[:k + 1]) for k in range(len(spans))}
                cycles = int(sum(spans) // sum(parts))
                want = parts * cycles
                if len(spans) > len(want) and {sum(want[:k + 1]) for k in range(len(want))} <= ends:
                    notes.append((where, f"ತಾಳ ಸರಿ: {cycles} ಆವರ್ತ ({' + '.join(map(fmt, spans[:len(spans) // cycles]))})"))
                    continue
            if parts and len(spans) % len(parts) == 0:
                want = parts * (len(spans) // len(parts))
                if spans == [2 * w for w in want]:
                    # the same tala written at half the speed (song 90: 16 + 8 + 8)
                    notes.append((where, f"ತಾಳ ಸರಿ: {len(spans) // len(parts)} ಆವರ್ತ, ಎರಡು ಕಳೆ / two units to each usual one: " +
                                  " + ".join(fmt(s) for s in spans[:len(parts)])))
                elif spans != want:
                    wrong = [f"ಆವರ್ತ {k // len(parts) + 1}, ಭಾಗ {k % len(parts) + 1}: {fmt(s)} (ಬೇಕು {w})"
                             for k, (s, w) in enumerate(zip(spans, want)) if s != w]
                    bad("tala", where, "ತಾಳ / units do not add up, avartana and part: " + "; ".join(wrong)
                        if len(wrong) <= 6 else "ತಾಳ: " + " + ".join(map(fmt, spans)) +
                        f" (ಬೇಕು {' + '.join(map(str, want))})",
                        [o for o, s, w in zip(on, spans, want) if s != w])
                else:
                    notes.append((where, f"ತಾಳ ಸರಿ: {len(spans) // len(parts)} ಆವರ್ತ, ಪ್ರತಿಯೊಂದೂ " +
                                  " + ".join(map(str, parts))))
            elif len(spans) == 1:
                notes.append((where, f"ಪಲ್ಲವಿಗೆ ಮರಳುವ ಮುನ್ನ {fmt(spans[0])} ಮಾತ್ರೆ / lead-in of {fmt(spans[0])} units"))
            else:
                bad("tala", where, "ತಾಳ: " + " + ".join(map(fmt, spans)))
        # 2. The sahitya under the notation is the lyric as printed above it.
        lyric = "".join(line.replace(" ", "") for verse in
                        # a section the lyric does not name apart: all its words
                        (data["lyrics"].get(heading) or sum(data["lyrics"].values(), [])) for line in verse)
        # words printed under the notation that differ from the lyric above
        printed = data.get("sung", {}).get(heading)
        if printed and printed.replace(" ", "") not in lyric:
            # kept as printed (the user, 2026-12-24): a note, not a problem
            if not any(w == heading and "ಮುದ್ರಿತ" in m for w, m in notes):
                notes.append((heading, f"ಸ್ವರದ ಕೆಳಗೆ «{printed}» ಎಂದು ಮುದ್ರಿತ; ಸಾಹಿತ್ಯದಲ್ಲಿ ಬೇರೆ, ಮುದ್ರಿತದಂತೆ ಇಟ್ಟಿದೆ / "
                                       "differs from the lyric, kept as printed"))
            lyric = printed.replace(" ", "")
        for sangati, group in by_sangati.items():
            text = sung(group)
            # a refrain sung again and again is its words over and over
            unit = next((text[:k] for k in range(1, len(text) // 2 + 1)
                         if len(text) % k == 0 and text[:k] * (len(text) // k) == text), text)
            if text and unit not in lyric and data.get("words_ok"):
                # looked at again on the scan: printed so (kept as printed, the user, 2026-12-24)
                notes.append((f"{heading} {sangati}", "ಸ್ವರದ ಕೆಳಗಿನ ಸಾಹಿತ್ಯ ಮೇಲಿನ ಪಾಠಕ್ಕಿಂತ ಬೇರೆ, ಮುದ್ರಿತದಂತೆ ಇಟ್ಟಿದೆ / "
                              "the words under the notation differ from the lyric, kept as printed: "
                              + word_differences(unit, lyric)))
            elif text and unit not in lyric:
                bad("words", f"{heading} {sangati}", f"ಸಾಹಿತ್ಯ «{text}» ಹಾಡಿನ ಪಾಠದಲ್ಲಿ ಇಲ್ಲ / not in the lyrics",
                    [{number[id(b)] for b in group}])
            elif text:
                notes.append((f"{heading} {sangati}", f"ಸಾಹಿತ್ಯ ಸರಿ: {text}"))
        # 3. Arcs and underlines are inside the line; a long kampita etc. is fine.
        for b in lines:
            items = [it for it in b["line"] if "bar" not in it]
            for i, it in enumerate(items):
                # one past the end is an arc carried on to the next line
                if it.get("arc") and i + it["arc"] > len(items) + 1:
                    bad("arc", heading, "arc runs past the line", [{number[id(b)]}])
    # 4. Swaras outside the raga, and the book's scale against the site's.
    scale = raga_scale(data.get("raga_en"))
    if scale:
        allowed = {n[0] for n in scale["a"] + scale["av"]}
        used = {LETTER_EN[it["s"].lower()] for b in data["blocks"] for it in b.get("line", []) if "s" in it}
        if used - allowed:
            bad("raga", "ರಾಗ", f"{data['raga_en']} ಸ್ವರಗಳಲ್ಲಿ ಇಲ್ಲದ್ದು: {sorted(used - allowed)}")
        book = (printed_scale(data["arohana"]), printed_scale(data["avarohana"]))
        site = (" ".join(n.rstrip("',") for n in scale["a"]), " ".join(n.rstrip("',") for n in scale["av"]))
        if book != site:
            bad("scale", "ರಾಗ", f"ಪುಸ್ತಕ {book} / ಸೈಟ್ {site}")
        else:
            notes.append(("ರಾಗ", f"ಆರೋಹಣ ಅವರೋಹಣ ಸೈಟಿನ {data['raga_en']} ಜೊತೆ ಸರಿ: {site[0]} / {site[1]}"))
    # 5. Sangatis printed the same: a check on the reading of each.
    for heading, lines in sections(data):
        seen = {}
        for b in lines:
            key = json.dumps([{k: v for k, v in it.items() if k not in ("g",)} for it in b["line"]], ensure_ascii=False)
            if key in seen:
                notes.append((heading, f"ಸಾಲು {seen[key]} ಮತ್ತು {lines.index(b) + 1} ಒಂದೇ (ಕಂಪಿತ ಬಿಟ್ಟು)"))
            seen.setdefault(key, lines.index(b) + 1)
    if data.get("doubt"):
        bad("song", "ಹಾಡು", "ಸಂಶಯ: " + data["doubt"])
    for b in data["blocks"]:
        if b.get("remark"):
            notes.append((f"ಪುಟ {b['page']}", b["remark"]))
        if b.get("doubt"):
            bad("line", f"ಪುಟ {b['page']}", "ಸಂಶಯ: " + b["doubt"], [{number[id(b)]}])
        if b.get("resolved"):
            notes.append((f"ಪುಟ {b['page']}", f"ತಿದ್ದಲಾಗಿದೆ {b['resolved']['on']}: {b['resolved']['note']}"))
    return problems, notes


def printed_scale(notes):
    return " ".join(LETTER_EN[n["s"].lower()] + str(n.get("n", "")) for n in notes if "s" in n)


@functools.lru_cache(None)
def raga_scale(name):
    if not name:
        return None
    ragas = json.loads((CODE / "ragas.json").read_text(encoding="utf-8"))["ragas"]
    checked = json.loads((CODE / "ragas_checked.json").read_text(encoding="utf-8"))["ragas"]
    if name in checked:
        return checked[name] | {"a": checked[name]["a"].split(), "av": checked[name]["av"].split()}
    found = ragas.get(name)
    return found[0] if found else None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    song = load(sys.argv[1] if len(sys.argv) > 1 else "2")
    problems, notes = check(song)
    for where, text in notes:
        print(f"  ok  {where}: {text}")
    for where, text in problems:
        print(f"  !!  {where}: {text}")
    print(f"{len(problems)} to look at")


# A line in short text, one token for each item, for typing corrections:
# a swara s r g m p d n (capital = printed long, ಸಾ); ' tara, , mandra;
# prefix _ underlined, + starts a new underline group, (N an arc over N notes
# from here, ~ kampita, ^ the sign ˇ above, % an arc coming in from the line before; =syllable after it.
# x rest (×), . held slot (ೀ), | || bars, |_ a bar inside an underline.
TOKEN = re.compile(r"^(?P<pre>[_+(\d~^%]*)(?P<body>[srgmpdnSRGMPDN]|x|\.|\|\|?)(?P<oct>['’,]?)(?P<n>\d)?(?:=(?P<w>.+))?$")


def parse(text):
    out = []
    for tok in text.split():
        if tok in ("|_", "||_"):
            out.append({"bar": tok[:-1], "u": 1})
            continue
        m = TOKEN.match(tok)
        if not m:
            raise ValueError(f"not a token: {tok}")
        pre, body = m["pre"], m["body"]
        if body in ("|", "||"):
            out.append({"bar": body})
            continue
        it = {"s": body} if body not in "x." else ({"rest": 1} if body == "x" else {"dot": 1})
        if m["oct"] in ("'", "’"):
            it["o"] = 1
        elif m["oct"] == ",":
            it["o"] = -1
        if m["n"]:
            it["n"] = int(m["n"])
        if "_" in pre or "+" in pre:
            it["u"] = 1
        if "+" in pre:
            it["sp"] = 1
        arc = re.search(r"\((\d+)", pre)
        if arc:
            it["arc"] = int(arc[1])
        g = ["∼"] * pre.count("~") + ["ˇ"] * pre.count("^") + ["⌒"] * pre.count("%")
        if g:
            it["g"] = g
        if m["w"]:
            it["w"] = m["w"]
        out.append(it)
    return out


def tokens(items):
    out = []
    for it in items:
        if "bar" in it:
            out.append(it["bar"] + ("_" if it.get("u") else ""))
            continue
        pre = "+" if it.get("sp") else "_" if it.get("u") else ""
        if it.get("arc"):
            pre += f"({it['arc']}"
        pre += "".join({"∼": "~", "⌒": "%"}.get(g, "^") for g in it.get("g", []))
        body = it["s"] if "s" in it else "x" if "rest" in it else "." if "dot" in it else "?"
        octv = {1: "'", -1: ","}.get(it.get("o"), "")
        out.append(pre + body + octv + str(it.get("n", "")) + (f"={it['w']}" if it.get("w") else ""))
    return " ".join(out)
