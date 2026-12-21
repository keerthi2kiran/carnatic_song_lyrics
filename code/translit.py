# -*- coding: utf-8 -*-
"""Transliterate the ported notations into Kannada.

    python code/translit.py > report.txt

Reads the PDFs in docs/notation for where every character sits and the web
pages for the underlines, and writes code/kannada/<name>.json, which static.py
shows on the song's page. Files that say "checked": true (or "edited": true,
from the editor) are left alone; set
that after correcting one by hand.
Needs Calibre (for pdftohtml) and Pillow.
"""
import difflib
import html
import json
import os
import pickle
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import ImageFont

import lyrics_match

CODE = Path(__file__).resolve().parent
DOCS = CODE.parent / "docs"
PDFTOHTML = r"C:\Program Files\Calibre2\app\bin\pdftohtml.exe"
FONT = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 100)

SWARAS = {"s": "ಸ", "r": "ರಿ", "g": "ಗ", "m": "ಮ", "p": "ಪ", "d": "ದ", "n": "ನಿ",
          "S": "ಸ", "R": "ರಿ", "G": "ಗ", "M": "ಮ", "P": "ಪ", "D": "ದ", "N": "ನಿ"}
ABOVE = dict(zip("ṡṠṙṘġĠṁṀṗṖḋḊṅṄ", "sSrRgGmMpPdDnN"))
BELOW = dict(zip("ṣṢṛṚṃṂḍḌṇṆ", "sSrRmMdDnN"))
HOLDS = {",": ".", ";": "."}
# Underlines in Kannada: none for a capital or ";", one for a small letter or
# ",", and one more for each underline in the original.

# Sahitya romanisation -> Kannada. Longest spellings first.
CONSONANTS = [("kSh", "ಕ್ಷ"), ("shh", "ಷ"), ("kh", "ಖ"), ("gh", "ಘ"), ("ch", "ಚ"), ("Ch", "ಛ"), ("jh", "ಝ"),
              ("Th", "ಠ"), ("Dh", "ಢ"), ("th", "ಥ"), ("dh", "ಧ"), ("ph", "ಫ"), ("bh", "ಭ"), ("sh", "ಶ"), ("Sh", "ಷ"),
              ("jn", "ಜ್ಞ"), ("k", "ಕ"), ("g", "ಗ"), ("c", "ಚ"), ("j", "ಜ"), ("J", "ಜ"), ("T", "ಟ"), ("D", "ಡ"),
              ("N", "ಣ"), ("t", "ತ"), ("d", "ದ"), ("n", "ನ"), ("p", "ಪ"), ("b", "ಬ"), ("m", "ಮ"), ("y", "ಯ"),
              ("r", "ರ"), ("l", "ಲ"), ("L", "ಳ"), ("v", "ವ"), ("w", "ವ"), ("S", "ಶ"), ("s", "ಸ"), ("h", "ಹ"),
              ("f", "ಫ"), ("z", "ಜ")]
VOWELS = [("ai", "ಐ", "ೈ"), ("au", "ಔ", "ೌ"), ("aa", "ಆ", "ಾ"), ("ee", "ಈ", "ೀ"), ("oo", "ಊ", "ೂ"),
          ("R^", "ಋ", "ೃ"), ("a", "ಅ", ""), ("A", "ಆ", "ಾ"), ("i", "ಇ", "ಿ"), ("I", "ಈ", "ೀ"), ("u", "ಉ", "ು"),
          ("U", "ಊ", "ೂ"), ("e", "ಎ", "ೆ"), ("E", "ಏ", "ೇ"), ("o", "ಒ", "ೊ"), ("O", "ಓ", "ೋ")]
NASALS = ("m", "M", "n")
VOWEL_RE = "(?:" + "|".join(re.escape(v[0]) for v in VOWELS) + ")"


def kannada(text):
    """Transliterate romanised Telugu/Sanskrit words."""
    text = re.sub(r"\b(Nee|Sa)\b", lambda m: m.group(1).lower(), text)
    text = re.sub(r"[PBKVY]", lambda m: m.group(0).lower(), text)
    text = text.replace("kRSh", "kR^Sh").replace("shRI", "shrI")
    out, i, pending = [], 0, False      # pending: a consonant awaiting its vowel
    while i < len(text):
        vowel = next((v for v in VOWELS if text.startswith(v[0], i)), None)
        if vowel:
            out.append(vowel[2] if pending else vowel[1])
            pending, i = False, i + len(vowel[0])
            continue
        rest = text[i + 1:]
        # A nasal closing a syllable is written as an anusvara.
        if text[i] in NASALS and not pending and out and not re.match(VOWEL_RE, rest) \
                and not (text[i] == "n" and rest[:1] in ("n", "y")) and not (text[i] == "m" and rest[:1] == "m"):
            out.append("ಂ")
            i += 1
            continue
        consonant = next((c for c in CONSONANTS if text.startswith(c[0], i)), None)
        if pending:
            out.append("್")
        if consonant:
            out.append(consonant[1])
            pending, i = True, i + len(consonant[0])
        else:
            out.append(text[i])
            pending, i = False, i + 1
    if pending:
        out.append("್")
    return "".join(out)


def read_pdf(path):
    """Visual lines of the PDF, each a list of (x, character)."""
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([PDFTOHTML, "-xml", "-i", "-hidden", str(path), str(Path(folder) / "out")],
                       check=True, stdout=subprocess.DEVNULL, timeout=60)
        xml = (Path(folder) / "out.xml").read_text(encoding="utf-8")
    lines = []
    for page in xml.split("<page ")[1:]:
        runs = []
        for top, left, width, body in re.findall(
                r'<text top="(\d+)" left="(\d+)" width="(\d+)" height="\d+" font="\d+">(.*?)</text>', page):
            text = re.sub("[–—−]", "-", html.unescape(re.sub(r"<[^>]+>", "", body)))
            if int(width) and text:       # zero-width runs only repeat a dot
                runs.append((int(top), int(left), int(width), text))
        runs.sort()
        groups = []
        for run in runs:
            if groups and run[0] - groups[-1][0][0] <= 6:
                groups[-1].append(run)
            else:
                groups.append([run])
        for group in groups:
            chars = []
            for _, left, width, text in sorted(group, key=lambda r: r[1]):
                total = FONT.getlength(text) or 1
                for i, c in enumerate(text):
                    if c != "\u0323":
                        chars.append((left + width * FONT.getlength(text[:i]) / total, c))
            lines.append(chars)
    return lines


def plain(char):
    return ABOVE.get(char) or BELOW.get(char) or char


def read_underlines(path):
    """Every non-space character of the HTML with its underline depth (0-2)."""
    raw = path.read_bytes().decode("utf-8", "replace")
    raw = raw[raw.lower().find("<body"):]
    out, stack = [], []
    for token in re.split(r"(<[^>]*>)", re.sub(r"\r?\n", " ", raw)):
        if token.startswith("<"):
            match = re.match(r"<\s*(/?)\s*(\w+)", token)
            if not match:
                continue
            closing, tag = match.group(1), match.group(2).lower()
            if tag not in ("u", "span"):
                continue
            if closing:
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == tag:
                        del stack[i]
                        break
            else:
                double = "double" in token and "underline" in token
                depth = 2 if double else 1 if tag == "u" or re.search(r"text-decoration:\s*underline", token) else 0
                stack.append((tag, depth))
        else:
            depth = min(2, sum(d for _, d in stack))
            out += [(plain(c), depth) for c in html.unescape(token) if not c.isspace() and c != "\u0323"]
    return out


def underline_levels(lines, htm):
    """Carry the HTML's underlines over to the PDF's characters."""
    pdf = [(n, i, plain(c)) for n, line in enumerate(lines) for i, (_, c) in enumerate(line) if not c.isspace()]
    source = read_underlines(htm)
    match = difflib.SequenceMatcher(None, [c for c, _ in source], [c for _, _, c in pdf], autojunk=False)
    levels = {}
    for a, b, size in match.get_matching_blocks():
        for k in range(size):
            n, i, _ = pdf[b + k]
            levels[n, i] = source[a + k][1]
    return levels


LABEL = r"(\d+[.)]|[a-f]\)|[A-CEF](?=[\s.)])|D(?=[.)]))"


def is_swara_line(text):
    body = re.sub(r"^\s*" + LABEL, "", swara_text(text))
    body = re.sub(r"[\s|]", "", body)
    swaras = sum(plain(c) in SWARAS or c in HOLDS or c == "-" for c in body)
    if len(body) <= 3 or swaras / len(body) <= 0.9 or body.count("-") > len(body) / 2:
        return False             # mostly "-" is sahitya being held
    # Some varnams have neither bars nor ";", only widely spaced swaras.
    return "|" in text or ";" in text or (len(body) > 5 and len(re.findall(r"\S\s+(?=\S)", text)) >= 2)


def is_sahitya(text):
    """Whether the line below some swaras is sung, not an English explanation."""
    words = re.findall("[A-Za-z]+", text)
    if not words or re.search(r"[“”=]|https?:|\b(Sahit\w*|Meaning|Ragam|Talam) *:", text):
        return False
    if len(re.findall(r"-(?=\s|$)|\s-", text)) >= 3:
        return True
    english = re.findall(r"\b(you|of|is|this|your|who|with|and|are|for|which|that|finish|repeat|line|focus|on|note|notes|speed|same|times|here|final)\b", text.lower())
    return len(english) < 2 and sum(map(len, words)) / len(words) < 16


def swara_text(text):
    """A swara line without remarks such as "(repeat)" or "<alt: ...>"."""
    return re.split(r"[\[<]|\((?![SRGMPDNsrgmpdn,; ]+\))", text)[0]


LONG = {"ಸ": "ಸಾ", "ರಿ": "ರೀ", "ಗ": "ಗಾ", "ಮ": "ಮಾ", "ಪ": "ಪಾ", "ದ": "ದಾ", "ನಿ": "ನೀ"}


DEGREE = {"ಸ": 0, "ರಿ": 1, "ಗ": 2, "ಮ": 3, "ಪ": 4, "ದ": 5, "ನಿ": 6}
LEAP = [0, 0, .3, 1, 1.8, 2.6, 4, 5, 7, 9, 11, 13, 15, 17]


def guess_octaves(lines):
    """Propose octaves where the original has no dots: the smoothest path that
    stays between the lower and the upper panchama. To be checked by a singer."""
    short = {long: s for s, long in LONG.items()}
    notes, gap = [], 1
    for number, line in enumerate(lines):
        for token in line:
            s = short.get(token.get("s"), token.get("s"))
            if s in DEGREE:
                notes.append((token, DEGREE[s], gap))
                gap = 1
            elif s == "-" or "bar" in token:
                gap = min(gap, .75)
        gap = .5

    def rank(position):
        below, above = max(0, -3 - position), max(0, position - 11)
        return .04 * abs(position - 4) + 5 * (below + above)

    best = {0: (0, [])}
    for token, degree, gap in notes:
        options = {}
        for octave in (-1, 0, 1):
            here = degree + 7 * octave
            options[here] = min(((cost + gap * LEAP[min(abs(here - there), 13)] + rank(here), path + [octave])
                                 for there, (cost, path) in best.items()), key=lambda o: o[0])
        best = options
    for (token, _, _), octave in zip(notes, min(best.values(), key=lambda o: o[0])[1]):
        token["o"] = octave


def lengthen(notes):
    """Write a capital and the ";" after it as one long swara, two units long.
    Further ";" stay as dots, and so does one that carries its own syllable."""
    out = []
    for note in notes:
        last = out[-1] if out else {}
        if (note.get("s") == "." and note["u"] == 0 and note.get("w", "-") in FILLERS
                and last.get("s") in LONG and last["u"] == 0):
            last["s"] = LONG[last["s"]]
            last["e"] += " " + note["e"]
            if "w" in note:
                last.setdefault("w", note["w"])
            if "ew" in note:
                last["ew"] = (last.get("ew", "") + " " + note["ew"]).strip()
        else:
            out.append(note)
    return out


def speed(char, level):
    return level + (char.islower() or char == ",")


def swara_tokens(chars, levels, line):
    tokens = []
    i, gap = 0, False
    while i < len(chars):
        index, x, c = chars[i]
        if c.isspace():
            gap, i = True, i + 1
            continue
        count = len(tokens)
        base = plain(c)
        if base in SWARAS:
            tokens.append({"x": x, "s": SWARAS[base], "o": 1 if c in ABOVE else -1 if c in BELOW else 0,
                           "u": speed(base, levels.get((line, index), 0)),
                           "e": c, "eu": levels.get((line, index), 0)})
        elif c in HOLDS:
            tokens.append({"x": x, "s": HOLDS[c], "o": 0, "u": speed(c, levels.get((line, index), 0)),
                           "e": c, "eu": levels.get((line, index), 0)})
        elif c == "|":
            double = i + 1 < len(chars) and chars[i + 1][2] == "|"
            tokens.append({"x": x, "bar": "||" if double else "|"})
            i += double
        elif c == "-":
            tokens.append({"x": x, "s": c, "o": 0, "u": 0, "e": c, "eu": 0})
        if gap and len(tokens) > count:
            tokens[count]["g"] = 1
        gap = False
        i += 1
    return tokens


FILLERS = ("…", "-")
# Drum syllables sung in some chittaswaras.
JATI = {"dhi": "ಧಿ", "mi": "ಮಿ", "ta": "ತ", "tha": "ತ", "na": "ನ", "ku": "ಕು", "jham": "ಝಂ", "ki": "ಕಿ", "ja": "ಜ",
        "nu": "ನು", "ka": "ಕ", "nam": "ನಂ", "ri": "ರಿ", "kun": "ಕುಂ", "da": "ದ", "gi": "ಗಿ", "thom": "ತೋಂ"}


def sung_line(chars):
    """The syllables of a sahitya line; jatis come mixed with plain swaras."""
    chars = [(x, " " if c in "|!?:,;*" or c.isdigit() else c) for x, c in chars]
    text = "".join(c for _, c in chars)
    remark = re.search(r"\[? *finish", text)
    if remark:
        chars, text = chars[:remark.start()], text[:remark.start()]
    if not re.search(r"(?i)dhi +(mi|gi)|ki *ta +tha|kun *da +k|ta +ka +nam|mi +ta", text):
        return syllables([(x, " " if c in "[]" else c) for x, c in chars])
    text = re.sub(r"(?<![A-Za-z])[SRGMPNsrgmpn](?![A-Za-z])|[|;]", " ", text)
    return [(x, word if word in FILLERS else JATI.get(word.lower()) or kannada(word), word)
            for x, word, word in ((x, w, w) for x, _, w in syllables([(x, c) for (x, _), c in zip(chars, text)]))]


def syllables(chars):
    """Split a sahitya line into (x, syllable, original); dots become '…'."""
    text = "".join(c for _, c in chars)
    pattern = (r"[.…]+|-|(?:[^AEIOUaeiou\s.…()\-]*" + VOWEL_RE +
               r"(?:[^AEIOUaeiou\s.…()\-](?![AEIOUaeiou]|h[AEIOUaeiou]|[ry][AEIOUaeiou]))?)|[^\s.…()\-]+")
    out = []
    for match in re.finditer(pattern, text):
        word = match.group(0)
        filler = word[0] in ".…-"
        if word == ".":
            continue
        # A bare consonant closes the syllable before it.
        if not filler and not re.search(VOWEL_RE, word):
            sung = [i for i, (_, w, _) in enumerate(out) if w not in FILLERS]
            if sung:
                x, before, original = out[sung[-1]]
                out[sung[-1]] = (x, before + kannada(word), original + word)
                continue
        text_kn = "-" if word == "-" else "…" if filler else kannada(word)
        out.append((chars[match.start()][0], text_kn, text_kn if filler else word))
    return out


def place(tokens, sung):
    """Give each syllable the swara it starts nearest to, keeping their order.
    One that starts about a letter off the first swara of a group belongs there."""
    notes = [t for t in tokens if "bar" not in t and t["s"] != "-"]

    def distance(i, x):
        return abs(notes[i]["x"] - x) - (9 if notes[i].get("g") or i == 0 else 0) + (9 if notes[i]["s"] in HOLDS.values() else 0)

    if not notes:
        return
    words = [entry for entry in sung if entry[1] not in FILLERS]
    previous = -1
    for n, (x, text, original) in enumerate(words):
        # Leave enough swaras for the syllables still to come.
        last = max(previous + 1, len(notes) - (len(words) - n))
        free = range(min(previous + 1, len(notes) - 1), min(last + 1, len(notes)))
        previous = min(free, key=lambda i: distance(i, x))
        notes[previous]["w"] = notes[previous].get("w", "") + text
        notes[previous]["ew"] = notes[previous].get("ew", "") + original
    # Extension marks go to the nearest swara left without a syllable.
    for x, text, _ in sung:
        free = [i for i in range(len(notes)) if "w" not in notes[i]]
        if text in FILLERS and free:
            best = min(free, key=lambda i: abs(notes[i]["x"] - x))
            if abs(notes[best]["x"] - x) < 14:
                notes[best]["w"] = notes[best]["ew"] = text


HEADINGS = [(r"anupallavi", "ಅನುಪಲ್ಲವಿ"), (r"pallavi", "ಪಲ್ಲವಿ"), (r"(c|ch)h?aran[a-z]*", "ಚರಣ"), (r"mukt[a-z]* *(swara[a-z]*)?", "ಮುಕ್ತಾಯಿ ಸ್ವರ"),
            (r"ch?h?itt?h?a?i?s?e? *(swara[a-z]*|svara[a-z]*)", "ಚಿಟ್ಟೆ ಸ್ವರ"), (r"ett?ugada *swara[a-z]*", "ಎತ್ತುಗಡೆ ಸ್ವರ"),
            (r"ma?dh?ya?ma ?kala[a-z ]*", "ಮಧ್ಯಮ ಕಾಲ"), (r"geeth?am", "ಗೀತೆ"), (r"swara[a-z]*", "ಸ್ವರ")]


def heading(text):
    """The Kannada heading for a line such as "Charanam 2:", or None."""
    key = re.sub(r"[^a-z ]", "", text.lower()).strip()
    if len(text) < 34:
        for pattern, name in HEADINGS:
            if re.fullmatch(pattern + "( [ivx]+)?", key):
                number = re.search(r"\d+|\b[IVX]+\b", text)
                return name + (f" {number.group(0)}" if number else "")
    return None


def files_of(name):
    """The PDF and the web page of a notation: usually, but not always, alike in name."""
    for entry in json.loads((CODE / "notations.json").read_text(encoding="utf-8"))["notations"]:
        files = entry["files"]
        if (files.get("htm") or files.get("pdf") or files.get("doc") or "").rsplit(".", 1)[0] == name:
            return files.get("pdf"), files.get("htm")
    raise SystemExit(f"notations.json has no notation called {name}")


def read_source(name):
    """Lines and underlines, kept in the temporary folder as reading is slow."""
    pdf, htm = files_of(name)
    stamps = [int((DOCS / "notation" / f).stat().st_mtime) for f in (pdf, htm) if f]
    kept = Path(tempfile.gettempdir()) / "carnatic-notation" / ("-".join(map(str, [name] + stamps)) + ".pickle")
    if not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        kept.write_bytes(pickle.dumps(read_files(pdf, htm)))
    return pickle.loads(kept.read_bytes())


def read_files(pdf, htm):
    lines = read_pdf(DOCS / "notation" / pdf)
    return lines, underline_levels(lines, DOCS / "notation" / htm) if htm else {}


def convert(name, sahitya={}, source=None, spell=None):
    """Read one notation. "sahitya" may give the proper Kannada syllables of a
    line (by its number in the PDF), to replace the automatic ones in order;
    "spell" is a function that does so for all lines."""
    lines, levels = source or read_source(name)
    texts = ["".join(c for _, c in line).strip() for line in lines]
    swara = [is_swara_line(text) for text in texts]
    used = "".join(swara_text(text) for text, yes in zip(texts, swara) if yes)
    # Without ";" and small letters, "," is as long as a swara.
    full = ";" not in used and len(re.findall("[srgmpdn]", used)) < .04 * len(re.findall("[SRGMPDN]", used))
    blocks, n = [], 0
    while n < len(lines):
        text = texts[n]
        if heading(text):
            # The same headings also introduce the lyrics above the notation.
            blocks.append({"heading": heading(text), "heading_en": text.strip(" :")})
        elif swara[n]:
            chars = [(i, x, c) for i, (x, c) in enumerate(lines[n])]
            while chars and chars[0][2].isspace():
                chars.pop(0)
            chars = chars[:len(swara_text("".join(c for _, _, c in chars)))]
            label = re.match(LABEL, "".join(c for _, _, c in chars))
            if label:
                chars = chars[len(label.group(0)):]
            tokens = swara_tokens(chars, levels, n)
            if full:
                for token in tokens:
                    if token.get("e") == ",":
                        token["u"] -= 1
            below = n + 1
            while below < len(lines) and below < n + 3 and not re.search(r"[^\d\s]", texts[below]):
                below += 1
            if below < len(lines) and not swara[below] and not heading(texts[below]) and (below in sahitya or is_sahitya(texts[below])):
                sung = sung_line(lines[below])
                if below in sahitya:
                    proper = sahitya[below].split()
                    words = [i for i, entry in enumerate(sung) if entry[1] not in FILLERS]
                    if len(proper) != len(words):
                        raise SystemExit(f"{name} line {below}: {len(proper)} syllables given for "
                                         f"{len(words)}: {' '.join(sung[i][2] for i in words)}")
                    for i, syllable in zip(words, proper):
                        sung[i] = (sung[i][0], syllable, sung[i][2])
                elif spell:
                    sung = spell(sung)
                place(tokens, sung)
                n = below
            for token in tokens:
                token.pop("x")
            blocks.append({"label": label.group(0) if label else "", "notes": lengthen(tokens), "line": n})
        n += 1
    return [block for i, block in enumerate(blocks)
            if "notes" in block or (i + 1 < len(blocks) and "notes" in blocks[i + 1])]


def romanised(words, tamil, learned):
    """Spell syllables that have no lyrics to compare with."""
    coded = lyrics_match.is_coded(words)
    out = []
    for n, word in enumerate(words):
        known = learned.get(word if coded else word.lower())
        tail = re.search("[aeiouAIUEO]([^aeiouAIUEO]+)$", word)
        # A word ending in "n" stays so in Tamil: "andavan", but "ta nda".
        if tamil and tail and re.fullmatch("[nNl]+[gG]?", tail.group(1)) and "l" not in tail.group(1):
            following = words[n + 1][:1].lower() if n + 1 < len(words) else ""
            nasal = "ಂ" if following and following in "dtkgcj" or "g" in tail.group(1).lower() else "ಣ್" if "N" in tail.group(1) and coded else "ನ್"
            out.append(romanised([word[:tail.start(1)]], tamil, learned)[0] + nasal)
        elif known:
            # What closes the syllable went to the next one in the lyrics.
            closing = tail and re.sub("[nNmM]", "", tail.group(1))
            if closing and not known.endswith("್"):
                known += lyrics_match.loose(closing)
            out.append(known)
        elif coded:
            text = re.sub(r"^S(?=r|h?rI)", "sh", word).replace("S", "Sh").replace("gjn", "jn")
            text = re.sub("R(?=[aeiouAIUEO])", "r", text)
            text = re.sub(r"R(?!\^)", "R^", text).replace("M", "m").replace("G", "g").replace("zh", "L").replace("H", "h").replace("C", "c")
            text = text.replace("th", "t").replace("dh", "d") if tamil else text
            out.append(kannada(text))
        else:
            text = lyrics_match.loose(word)
            out.append(text.replace("ಧ", "ದ") if tamil else text)
        # "Nan nu" and "am ma" are doubled consonants, not an anusvara.
        if n and out[-2].endswith("ಂ"):
            for latin, letter in (("n", "ನ"), ("m", "ಮ")):
                if re.search("[aeiouAIUEO]" + latin + "$", words[n - 1]) and out[-1][:1] == letter and (latin == "n" or words[n - 1][0] in "aA"):
                    out[-2] = out[-2][:-1]
                    if out[-1][1:2] != "್":
                        out[-1] = letter + "್" + out[-1]
    return lyrics_match.move_codas(out, tamil)


def sung_words(sung):
    return [i for i, entry in enumerate(sung) if entry[1] not in FILLERS]


def study(job):
    """First pass over one notation: match its sahitya with the song's lyrics."""
    name, lyrics = job
    try:
        source = read_source(name)
        pieces, lines, known = lyrics_match.aksharas(lyrics), [], {}

        def spell(sung):
            words = tuple(sung[i][2] for i in sung_words(sung))
            lines.append(words)
            if pieces and words and words not in known:
                known[words] = lyrics_match.align(words, pieces)
            return sung

        convert(name, source=source, spell=spell)
        return name, source, lines, known, ""
    except Exception as error:
        return name, None, [], {}, f"{type(error).__name__}: {error}"


def accepted(match, strict=False):
    """The syllables of a line that agree with the lyrics, if enough do."""
    found = [cost if piece else .62 for piece, cost in match]
    if sum(found) / len(found) > (.12 if strict else .2 if len(match) < 5 else .32):
        return [None] * len(match)
    return [piece if piece and cost < (.2 if strict else .42) else None for piece, cost in match]


def agrees(known):
    """Whether these are the lyrics that were sung, or only a similar song's."""
    matches = [accepted(match) for match in known.values()]
    total = sum(map(len, matches))
    return total and sum(piece is not None for match in matches for piece in match) > .75 * total


def save(name, blocks, checked=False):
    """Zeros are left out; "checked" protects a notation from being redone."""
    rows = []
    for block in blocks:
        block = {k: v for k, v in block.items() if k != "line"}
        if "notes" in block:
            block["notes"] = [{k: v for k, v in note.items() if v != 0} for note in block["notes"]]
        rows.append(json.dumps(block, ensure_ascii=False, separators=(",", ":")))
    with open(CODE / "kannada" / f"{name}.json", "w", encoding="utf-8", newline="\n") as handle:
        handle.write('{"checked": %s, "blocks": [\n' % json.dumps(checked) + ",\n".join(rows) + "\n]}\n")


def is_checked(name):
    """Checked, or corrected in the editor: either way it is not redone."""
    path = CODE / "kannada" / f"{name}.json"
    if not path.exists():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("checked") or data.get("edited")


def convert_all():
    import static
    songs = {song["file"]: song for song in static.load_songs()}
    jobs, tamil = [], {}
    for entry in static.load_notations()["notations"]:
        files, song = entry["files"], songs.get(entry["song"])
        if "pdf" not in files:
            continue
        name = (files.get("htm") or files["pdf"]).rsplit(".", 1)[0]
        lyrics = "\n".join("\n".join(static.lines(song[c + "_kannada"])) for c in ("Pallavi", "Anupallavi", "Charanam")) if song else ""
        jobs.append((name, lyrics))
        tamil[name] = bool(song) and song["language"] in ("Tamizh", "Malayalam")
    (CODE / "kannada").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as pool:
        studied = list(pool.map(study, jobs, chunksize=4))
    counts = {True: {}, False: {}}
    for name, _, lines, known, _ in studied:
        coded = lyrics_match.is_coded([w for line in lines for w in line])
        if not agrees(known):
            continue
        for words, match in known.items():
            for word, piece, (_, cost) in zip(words, accepted(match), match):
                if piece and cost < .1 and word[0].lower() not in "aeiou":
                    counts[coded].setdefault(word if coded else word.lower(), Counter())[piece] += 1
    learned = {}
    for coded, table in counts.items():
        learned[coded] = {}
        for word, pieces in table.items():
            (piece, n), total = pieces.most_common(1)[0], sum(pieces.values())
            if total >= 4 and n > .5 * total:
                learned[coded][word] = piece
    report = []
    for (name, source, lines, known, error), (_, lyrics) in zip(studied, jobs):
        row = {"name": name, "error": error, "checked": bool(is_checked(name)), "lyrics": bool(lyrics.strip())}
        report.append(row)
        if error:
            continue
        every = [w for line in lines for w in line]
        coded = lyrics_match.is_coded(every)
        table, tally, strict = learned[coded], Counter(), not agrees(known)

        def spell(sung):
            at = sung_words(sung)
            words = tuple(sung[i][2] for i in at)
            if not words:
                return sung
            match = accepted(known[words], strict) if words in known else [None] * len(words)
            auto = romanised(words, tamil[name], table) if coded == lyrics_match.is_coded(words) else None
            auto = auto or romanised(words, tamil[name], {})
            sung = list(sung)
            pieces = [piece or guess for piece, guess in zip(match, auto)]
            # One syllable that he spells as two: "Thi a ga", "Go u ri".
            for i, word in enumerate(words[:-1]):
                if word.lower() in ("thi", "ti") and words[i + 1].lower() == "a" and words[i + 2:i + 3] and words[i + 2].lower().startswith("ga"):
                    pieces[i:i + 2] = ["ತ್ಯಾ", "-"]
                elif word[-1] == "o" and words[i + 1] == "u" and pieces[i].endswith("ೋ"):
                    pieces[i:i + 2] = [pieces[i][:-1] + "ೌ", "-"]
            for i, piece, word, found in zip(at, pieces, words, match):
                tally[bool(found)] += 1
                sung[i] = (sung[i][0], piece, word)
            return sung

        blocks = convert(name, source=source, spell=spell)
        notes = [block["notes"] for block in blocks if "notes" in block]
        marked = any(note.get("o") for line in notes for note in line)
        if notes and not marked:
            guess_octaves(notes)
        row.update(lines=len(notes), matched=tally[True], unmatched=tally[False], agrees=not strict)
        if notes and not row["checked"]:
            blocks.insert(0, {"note": AUTOMATIC + ("" if marked else " " + OCTAVES)})
            save(name, blocks)
    return report


AUTOMATIC = "ಈ ಲಿಪ್ಯಂತರವನ್ನು ಕಂಪ್ಯೂಟರ್ ಮಾಡಿದೆ; ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ."
OCTAVES = "ತಾರ ಮತ್ತು ಮಂದ್ರ ಸ್ಥಾಯಿಯ ಚುಕ್ಕೆಗಳು ಮೂಲ ಪ್ರತಿಯಲ್ಲಿಲ್ಲ; ಅವನ್ನು ಊಹಿಸಿ ಸೇರಿಸಲಾಗಿದೆ."


if __name__ == "__main__":
    for line in convert_all():
        print(json.dumps(line))
