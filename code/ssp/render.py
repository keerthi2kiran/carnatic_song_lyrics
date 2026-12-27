"""HTML for an SSP notation, in Kannada or as printed (IAST).

Kaala is shown as written: each kaala line of the book is drawn under the
same swaras, nested for second and third speed. Gamaka symbols stay as they
are, above the swara; the tara dot sits above, the mandra dot below.
"""
import copy
import html
import json
import re
import unicodedata
from pathlib import Path

import sys

try:
    from . import kannada
except ImportError:
    import kannada
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import checking  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"

# Names in the key on page 19 of volume I, in Kannada letter for letter.
GAMAKA_NAMES = [
    ("∼", "kaṁpitam"), ("∴", "sphuritam"), ("∵", "pratyāhatam"), ("w", "nokku"), ("∧", "ravai"),
    ("✓", "kaṇḍippu"), ("⌢", "vaḷi"), ("/", "ētrajāru"), ("\\", "iṟakkajāru"), ("×", "odukkal"),
    ("⋎", "orikai"),
]

FERMATA = ('<svg class="icon" viewBox="0 0 12 8" aria-label="fermata"><path d="M1 7.5a5 5 0 0 1 10 0" '
           'fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="6" cy="6" r="1.2" fill="currentColor"/></svg>')
SEGNO = ('<svg class="icon segno" viewBox="0 0 12 14" role="img" aria-label="segno"><path d="M8.6 3.2C8 1.6 6.8 1 5.6 1 '
         '4 1 3 2.1 3 3.3c0 3 6 2.6 6 6.4 0 1.6-1.4 3.2-3.4 3.2-1.4 0-2.6-.8-3-2" fill="none" stroke="currentColor" '
         'stroke-width="1.3"/><path d="M1.5 12.5 10.5 1.5" stroke="currentColor" stroke-width="1"/>'
         '<circle cx="2.4" cy="6.4" r="1" fill="currentColor"/><circle cx="9.6" cy="7.6" r="1" fill="currentColor"/></svg>')


# The two drawn signs of the key's "additional symbols" (an upright with a hook).
HOOK_UP = ('<svg class="icon hook" viewBox="0 0 8 16" aria-hidden="true"><path d="M1.5 1v14" stroke="currentColor"/>'
           '<path d="M1.5 1.6c2.5-1 5 0 5 1.8" fill="none" stroke="currentColor"/><circle cx="5.4" cy="3.3" r="1.2" '
           'fill="currentColor"/></svg>')
HOOK_DOWN = ('<svg class="icon hook" viewBox="0 0 8 16" aria-hidden="true"><path d="M6.5 1v14" stroke="currentColor"/>'
             '<path d="M6.5 14.4c-2.5 1-5 0-5-1.8" fill="none" stroke="currentColor"/><circle cx="2.6" cy="12.7" r="1.2" '
             'fill="currentColor"/></svg>')
MARKS = {"segno": SEGNO, "hook-up": HOOK_UP, "hook-down": HOOK_DOWN}
# Pieces whose held ṁ is joined to the syllable before (see join_nasals).
# None means every piece; a set of ids limits it to those.
JOIN_NASALS = None
NASAL = ("ṁ", "ṃ")
VOWEL_ENDS = set("aāiīuūeēoōṛṝĕŏ")
HELD = ("-", "–", "·")


# Words among the swaras, in brackets or not: "(caraṇa)", "ṇa ni".
CUE = re.compile(r"\(\s*[^\W\d_].*\)|(?!eye$)(?=.*[aāiīuūēō])[^\W\d_]{2,}(\s[^\W\d_]+)*")


def ends_in_vowel(word):
    last = word[-1:].lower()
    # Also the accented vowels the scheme lacks and reads as plain ones (ụ, ȧ).
    return last in VOWEL_ENDS or unicodedata.normalize("NFD", last)[:1] in set("aiueo")


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def esc(value):
    return html.escape(value, quote=False)


def gamaka(symbols):
    out = []
    for s in symbols:
        # The book prints kampitam as ∼∼∼; one ∼ marks it without seeming to
        # reach the letters beside it.
        out.append(f"<span>{FERMATA}</span>" if s == "fermata" else f"<span>{esc(re.sub('∼+', '∼', s))}</span>")
    return f'<span class="gk">{"".join(out)}</span>'


def nasals_before_stops(sung):
    """sung: the syllables of one line of sahitya in order, as [cell, index]
    pairs (cell: that swara's list of words). A nasal that closes a syllable,
    or stands alone, before a syllable starting with a stop is an anusvara
    ("raṅ ga" ರಂ ಗ, "kā n ti" ಕಾಂತಿ, "ra ṇga" ರಂ ಗ); kannada.word does the same
    inside a syllable. Before a nasal it stays: "an na" ಅನ್ ನ. A lone m stays ಮ್."""
    nasals, stops = kannada.NASALS, kannada.STOPS
    for (cell, i), (nxt, j) in zip(sung, sung[1:]):
        word, after = cell[i].lower(), nxt[j].lower()
        if not word or not after:
            continue
        if len(after) > 1 and after[0] in nasals and after[1] in stops and ends_in_vowel(word):
            nxt[j] = "ṁ" + nxt[j][1:]          # "ra ṇga": the ṁ joins ra below
        elif after[0] in stops and word[-1] in nasals and word != "m":
            before = word[-2:-1]
            if before in NASAL:
                cell[i] = cell[i][:-1]          # "kaṁn ja": the ṁ is already there
            elif not before or ends_in_vowel(before):
                cell[i] = cell[i][:-1] + "ṁ"    # "raṅ ga", "kā n ti"
            # after a consonant ("zhn") the nasal stays a letter

# The book draws a syllable out by printing its vowel again, under the next
# swara ("ta a a") or inside one cell ("muuu"). Kannada shows a dot for each.
LENGTH = {"a": "a", "ā": "a", "i": "i", "ī": "i", "u": "u", "ū": "u", "e": "e", "ē": "e", "o": "o", "ō": "o"}
# The same vowel again, short or long, or a repeated ṁ.
AGAIN = re.compile("([aā])([aā]+)|([iī])([iī]+)|([uū])([uū]+)|([eē])([eē]+)|([oō])([oō]+)|(ṁ)(ṁ+)")


def held_vowels(word, last):
    """(word with a dot for each vowel that only goes on, the vowel now sounding).
    last is the vowel sounding before this syllable. A single vowel that opens a
    syllable with a consonant after it stays: it may start a word ("a kṣi")."""
    text = unicodedata.normalize("NFC", word)
    low = text.lower()
    lead = 0
    while last and lead < len(low) and LENGTH.get(low[lead]) == last and low[lead:lead + 2] not in ("ai", "au"):
        lead += 1
    if lead and (lead > 1 or all(c in NASAL for c in low[lead:])):
        dots, text = "·" * lead, text[lead:]
    else:
        dots = ""

    def again(match):
        first, rest = [g for g in match.groups() if g]
        return first + "·" * len(rest)

    text = dots + AGAIN.sub(again, text)
    sounding = [LENGTH[c] for c in low if c in LENGTH]
    return text, sounding[-1] if sounding else last


AKSHARA = re.compile("(?:[ಕ-ಹೞಱ]಼?್)*(?:[ಕ-ಹೞಱ]಼?(?:[ಾ-ೌ]|್)?|[ಅ-ಔ])[ಂಃ]?")
LENGTH = str.maketrans({"ಆ": "ಅ", "ಈ": "ಇ", "ಊ": "ಉ", "ಏ": "ಎ", "ಓ": "ಒ",
                        "ೀ": "ಿ", "ೂ": "ು", "ೇ": "ೆ", "ೋ": "ೊ", "ಾ": None, "ಂ": None})


def sung_aksharas(text):
    """The aksharas of a word or line, without the vowels that only draw one out."""
    return [a for a in AKSHARA.findall(text) if not re.fullmatch("[ಅ-ಔ]ಂ?", a)]


def follow_lyrics(data, words, key):
    """A syllable closed with ṁ, then a syllable that is only a nasal (printed m or
    ṁ, shown blank or ಮ್). The lyrics (data["_lyrics"], set by ssp.site.attach)
    say how the word ends: in ಮ್, or running into the next as ಮ, the syllable
    before is left open and ಮ್ is shown (ಕರ ಮ್); in ಂ it keeps the ṁ and a dot
    follows (ಕರಂ ·). Where the place is not found in the lyrics nothing changes."""
    lyric = sung_aksharas(data.get("_lyrics", ""))
    if not lyric:
        return
    plain = [a.translate(LENGTH) for a in lyric]
    sung, before = [], None                 # aksharas so far; the last syllable
    for block in data["blocks"]:
        if "line" not in block:
            sung, before = [], None
            continue
        for item in block["line"]:
            if id(item) not in words:
                continue
            cell = words[id(item)][1]
            printed = unicodedata.normalize("NFC", item[key]).split()
            for i, word in enumerate(cell):
                bare = printed[i].strip("·.").lower() if i < len(printed) else ""
                nasal = bare in ("m", "ṁ", "mṁ") and word.strip("·") in ("", "m")
                if nasal and before and before[0][before[1]].rstrip("·").endswith("ṁ"):
                    found = {}              # "ಂ" or "ಮ್" -> longest match before it
                    for n, a in enumerate(lyric):
                        if a.endswith("ಂ"):
                            kind, end = "ಂ", n + 1
                        elif a == "ಮ್" or a.startswith("ಮ") and not a.startswith("ಮ್"):
                            kind, end = "ಮ್", n
                        else:
                            continue
                        k = 0
                        while k < min(end, len(sung)) and plain[end - 1 - k] == sung[-1 - k]:
                            k += 1
                        found[kind] = max(k, found.get(kind, 0))
                    m, dot = found.get("ಮ್", 0), found.get("ಂ", 0)
                    if max(m, dot) >= 2 and m != dot:
                        if m > dot:
                            target, j = before
                            target[j] = re.sub("ṁ(?=·*$)", "", target[j])
                            cell[i] = "m"
                        elif "m" in bare:
                            cell[i] = "·"
                    continue
                if word.strip("·"):
                    sung += [a.translate(LENGTH) for a in sung_aksharas(kannada.text(word))]
                    before = (cell, i)


# Songs in Tamil, where a doubled consonant after r is a sound of its own
# (avarkku, pārttu).
TAMIL = {"15.30.3", "29.6.3"}


def single_after_r(data, words):
    """One consonant after r, also where the two stand under different swaras
    ("rt ti", "mūr ttē")."""
    for block in data["blocks"]:
        sung = [(words[id(it)][1], i) for it in block.get("line", []) if id(it) in words
                for i, w in enumerate(words[id(it)][1]) if w.strip("·")]
        for cell, i in sung:
            cell[i] = kannada.single_after_r(cell[i].lower())
        for (cell, i), (after, j) in zip(sung, sung[1:]):
            a, b = cell[i], after[j]
            if a.endswith("r") and len(b) > 1 and b[0] == b[1] and b[0] in kannada.CONSONANTS:
                after[j] = b[1:]
            elif len(a) > 1 and a[-2] == "r" and a[-1] == b[0] and b[0] in kannada.CONSONANTS:
                cell[i] = a[:-1]


def join_nasals(data):
    """The book often prints a held anusvara as its own syllable: "li ṁ ga ṁ ṁ".
    In Kannada the first ṁ joins the syllable before it if that ends in a vowel
    (ಲಿಂ, ಗಂ); a ṁ with nothing to join (the syllable already has its ṁ, or
    another ṁ came first) becomes a dot. A lone m stays ಮ್.
    "ṁma" gives its ṁ to the syllable before, and a syllable that is only a
    consonant takes the vowel printed after it ("b ṙṁ" ಬೃಂ). The Kannada goes in "_kw", "_kw2"...; the IAST stays as printed."""
    if JOIN_NASALS is not None and data["id"] not in JOIN_NASALS:
        return
    keys = sorted({k for b in data["blocks"] for it in b.get("line", []) for k in it
                   if k[:1] == "w" and k[1:].isdigit() or k == "w"})
    for key in keys:
        words = {}                  # id(item) -> (item, [word, ...])
        last = None                 # (word list, index) of the syllable a ṁ may join
        consonant = None            # a syllable that is only consonants, waiting for its vowel
        for block in data["blocks"]:
            if "line" in block:
                for item in block["line"]:
                    if item.get(key):
                        text = unicodedata.normalize("NFC", item[key]).replace("ṙ", "ṛ")
                        words[id(item)] = (item, text.split())
                sung = [(cell, i) for item in block["line"] if id(item) in words
                        for cell in [words[id(item)][1]] for i, w in enumerate(cell) if w.lower() not in HELD]
                nasals_before_stops(sung)
        for block in data["blocks"]:
            if "line" not in block:
                last = consonant = None     # a new section starts afresh
                continue
            for item in block["line"]:
                if not item.get(key):
                    continue
                cell = words[id(item)][1]
                for i, word in enumerate(cell):
                    bare = word.lower()
                    if bare in HELD:
                        continue        # the vowel before is held: a ṁ after it still joins it
                    if bare and all(c in NASAL for c in bare):
                        if last:
                            target, j = last
                            target[j] += "ṁ"
                            cell[i] = ""
                        else:
                            cell[i] = "·"
                        last = consonant = None
                        continue
                    if bare[:1] in NASAL and last:
                        target, j = last
                        target[j] += "ṁ"
                        cell[i] = word = word[1:]
                    parts = list(kannada.units(word.lower()))
                    if consonant and parts and parts[0] in kannada.VOWELS:
                        # "b ṙṁ": the consonant printed under the swara before.
                        target, j = consonant
                        target[j] += word
                        cell[i] = ""
                        cell, i, word = target, j, target[j]
                    # (A lone m is the final m of a word: it stays ಮ್.)
                    consonant = (cell, i) if bare != "m" and parts and \
                        all(u in kannada.CONSONANTS for u in parts) else None
                    last = (cell, i) if ends_in_vowel(word) else None
        last = before = None        # the vowel sounding, and the syllable it began in
        for block in data["blocks"]:
            if "line" not in block:
                last = before = None
                continue
            for item in block["line"]:
                if id(item) not in words:
                    continue
                cell = words[id(item)][1]
                for i, word in enumerate(cell):
                    if not word or word in HELD:
                        continue
                    held, last = held_vowels(word, last)
                    # "a ṁ": the ṁ of a held vowel closes the syllable that began it.
                    if before and held.lstrip("·") in NASAL and held.startswith("·"):
                        target, j = before
                        if not target[j].rstrip("·").endswith(NASAL):
                            target[j] += "ṁ"
                        held = held[:-1]
                    cell[i] = held
                    if held.strip("·"):
                        before = (cell, i)
        # A held ṁ after a syllable that already ends in the nasal is that nasal,
        # not a second one: ರಮ್ + ಂ is ರಂ, a lone ಮ್ + ಂ closes the syllable before,
        # and ṁ before a doubled n or m is dropped (ಯು·ನ್ನ).
        before = None
        for block in data["blocks"]:
            if "line" not in block:
                before = None
                continue
            for item in block["line"]:
                if id(item) not in words:
                    continue
                cell = words[id(item)][1]
                for i, word in enumerate(cell):
                    if word in ("mṁ", "nṁ"):
                        if before:
                            target, j = before
                            if target[j][-1:] in VOWEL_ENDS:
                                target[j] += "ṁ"
                        cell[i] = "·"
                        continue
                    word = re.sub(r"(?<=[aāiīuūeēoō])[mn]ṁ(?=·*$)", "ṁ", word)
                    cell[i] = re.sub(r"ṁ(?=nn|mm)", "", word)
                    if cell[i].strip("·"):
                        before = (cell, i)
        if data["id"] not in TAMIL:
            single_after_r(data, words)
        follow_lyrics(data, words, key)
        for item, cell in words.values():
            item["_k" + key] = " ".join(w if w and not w.strip("·") else kannada.text(w) for w in cell if w)


def by_capitals(data):
    """A copy of a notation whose kaala is in its letters ("kaala": "capital", the
    72 mela ragamalika), as Kannada shows it: a capital is the first kaala (no line
    under it), a small letter the second (one line), a small letter under a line the
    third (two). A capital under a line is a long letter there (ಪಾ). Where a part of
    the tala adds up (8 | 4 | 4 counts), the lines break at each beat, every two counts.
    Consonants printed on their own join the syllable after them ("t nā" ತ್ನಾ)."""
    data = copy.deepcopy(data)
    for block in data["blocks"]:
        # "as_written": a line corrected by hand, already in the usual notation (S = ಸಾ, u = lines).
        if "heading" in block or block.get("as_written"):
            continue
        part, number = [], 0
        for item in block.get("line", []) + [{"bar": "|"}]:
            if "bar" in item:
                join_consonants(part)
                break_at_beats(part, 8 if number == 0 else 4)
                part, number = [], number + 1
                continue
            part.append(item)
            level = item.get("u", 0)
            if "s" in item:
                item["_len"] = (2 if item["s"].isupper() else 1) / 2 / 2 ** level
                if item["s"].islower() or level:
                    item["u"] = level + 1
                else:
                    item["s"] = item["s"].lower()
            elif "dot" in item:
                item["_len"] = (2 if item["dot"] == ";" else 1) / 2 / 2 ** level
                item["u"] = level + (item["dot"] != ";" or level > 0)
            for key in [k for k in item if re.fullmatch(r"w\d*", k)]:
                item[key] = item[key].replace("ḣ", "ḥ")
    return data


def break_at_beats(part, counts):
    if sum(it.get("_len", 0) for it in part) != counts:
        return
    at = 0
    for it in part:
        if "_len" in it:
            if at % 2 == 0:
                it["sp"] = 1
            at += it["_len"]


def join_consonants(part):
    waiting = None                  # the item whose syllable is only consonants
    for it in part:
        word = it.get("w", "")
        if not word or word in HELD:
            continue
        units = list(kannada.units(unicodedata.normalize("NFC", word.lower()).replace("ṙ", "ṛ")))
        if waiting and (units[0] in kannada.CONSONANTS or units[0] in kannada.VOWELS):
            before = waiting["w"]
            if not (before[-1] in kannada.NASALS and units[0][0] in kannada.STOPS + "śṣsh"):
                it["w"] = before + word
                del waiting["w"]
        waiting = it if all(u in kannada.CONSONANTS for u in units) and word not in ("m", "ṁ") else None


def syllables(item, kn, verses):
    out = []
    for n in range(verses):
        suffix = "" if n == 0 else str(n + 1)
        sung = item.get("w" + suffix, "")
        if sung and kn:
            # "kn": the Kannada as corrected by hand, where letter for letter is wrong.
            sung = item.get("kn" + suffix) or item.get("_kw" + suffix, kannada.text(sung))
        out.append(f'<i class="mudra">{esc(sung)}</i>' if item.get("b" + suffix) else f"<i>{esc(sung)}</i>")
    return "".join(out)


def cell(item, kn, verses=1):
    """One column: gamaka, swara (or dot, tie...), syllable."""
    classes = ["sc"]
    if "s" in item:
        o = item.get("o", 0)
        if o:
            classes.append(f"o{o}" if o > 0 else f"m{-o}")
        if item.get("podi"):
            classes.append("podi")
        letter = kannada.SWARAS[item["s"]] if kn else item["s"]
        pre = f'<span class="pre">{esc(item["pre"])}</span>' if item.get("pre") else ""
        if item.get("acc"):
            pre += f'<span class="pre acc">{esc(item["acc"])}</span>'
        jh = item.get("jh")
        if jh:
            pre += f"<sub>{kannada.SWARAS[jh] if kn else jh}</sub>"
        body = pre + letter
    elif "dot" in item:
        body = item["dot"] if isinstance(item["dot"], str) else "·"     # ";" and "," in the mela ragamalika
    elif "tie" in item:
        body, classes = "⁐", classes + ["tie"]
    elif "brace" in item:
        body = {"open": "↗", "close": "↖"}.get(item["brace"], item["brace"])
        classes.append("brace" if item["brace"] in "{}" else "arrow")
    elif "label" in item:
        body = item["label"]
        classes.append("lbl")
    elif "fix" in item:
        body = f"✍{item['fix']}"
        classes.append("x")
    elif "mark" in item:
        body, classes = MARKS[item["mark"]], classes + ["mk"]
        return f'<span class="{" ".join(classes)}"><b>{body}</b>{"<i></i>" * verses}</span>'
    else:
        # "xk": the Kannada of a text (the raga that begins there).
        body = item.get("xk", item.get("x", "")) if kn else item.get("x", "")
        if kn and "xk" not in item and CUE.fullmatch(body):
            body = kannada.text(body)           # words that show where to resume
        classes += ["x", "raga"] if "xk" in item else ["x"]
    if item.get("beat"):
        classes.append("beat")          # a beat of the tala begins (the Bahattara Melakarta)
    syllable = syllables(item, kn, verses)
    above = gamaka(item["g"]) if item.get("g") else ""
    if body is not SEGNO and "s" not in item:
        body = esc(body)
    return f'<span class="{" ".join(classes)}">{above}<b>{body}</b>{syllable}</span>'


def timed(item):
    return "s" in item or "dot" in item


def runs(items, kn, verses, level=1):
    """Swaras under one kaala line are wrapped together; deeper lines nest."""
    out, i = [], 0
    while i < len(items):
        it = items[i]
        if timed(it) and it.get("u", 0) >= level:
            j = i + 1
            while j < len(items) and timed(items[j]) and items[j].get("u", 0) >= level \
                    and not (0 < items[j].get("sp", 99) <= level) and not items[j].get("beat"):
                j += 1
            out.append(f'<span class="k">{runs(items[i:j], kn, verses, level + 1)}</span>')
            i = j
        else:
            out.append(bar(it) if "bar" in it else cell(it, kn, verses))
            i += 1
    return "".join(out)


def bar(item):
    mark = "‖" if item["bar"] == "||" else "|"
    if item.get("repeat"):
        mark += "⁞"
    return f'<span class="sb">{mark}</span>'


def line(block, kn):
    items = block.get("line") or block.get("fix")
    labels = block.get("verses", [])
    verses = max(1, len(labels))
    sung = any(k.startswith("w") for it in items for k in it)
    head = ""
    if any(labels):
        head = '<span class="sc vn"><b></b>' + "".join(f"<i>{esc(l)}</i>" for l in labels) + "</span>"
    style = f' style="--nv:{verses}"' if verses > 1 else ""
    return f'<div class="sl{"" if sung else " ns"}"{style}>{head}{runs(items, kn, verses)}</div>'


def notation(data, kn):
    return "\n".join(html for html in blocks(data, kn) if html)


def blocks(data, kn):
    """The HTML of each block ("" for none), with a tick beside each section
    checked by hand."""
    if kn:
        if data.get("kaala") == "capital":
            data = by_capitals(data)
        join_nasals(data)
    ticks = checking.section_ticks(data["blocks"], data.get("checks"))
    out = []
    for n, block in enumerate(data["blocks"]):
        tick = ticks.get(n, "")
        if "heading" in block:
            text = block["heading"]
            # "lang": "en": an English line of the book (a dedication), shown as printed.
            # "mela": a raga of the mela ragamalika; its number is the link to it.
            if block.get("mela"):
                out.append(f'<h4 class="mela" id="mela-{block["mela"]}{"" if kn else "-en"}">'
                           f'{esc(kannada.name(text) if kn else text)}{tick}</h4>')
            elif block.get("lang") == "en":
                out.append(f'<h4 lang="en">{esc(text)}{tick}</h4>')
            else:
                out.append(f"<h4>{esc(kannada.text(text) if kn else text)}{tick}</h4>")
        elif "note" in block:
            # A note of the book: in Kannada, and in English as printed.
            note = block["note"] if kn else block.get("note_en", block["note"])
            lang = "" if kn else ' lang="en"'
            out.append(f'<p class="ssp-note"{lang}>{esc(note)}</p>')
        elif "errata" in block:
            out.append(f'<h4 class="errata">✍ {esc(kannada.text(block["errata"]) if kn else block["errata"])} SSP (1904)</h4>')
        elif "line" in block or "fix" in block:
            # A section with no heading has its tick above its first line.
            out.append((f'<p class="hint">{tick}</p>\n' if tick else "") + line(block, kn))
        else:
            out.append("")
    return out


def key_table():
    """The gamaka symbols and their names."""
    rows = "".join(f'<tr><td class="sym">{esc(s)}</td><td lang="kn">{kannada.text(n)}</td><td>{esc(n)}</td></tr>'
                   for s, n in GAMAKA_NAMES)
    return f'<table class="gkey"><tbody>{rows}</tbody></table>'
