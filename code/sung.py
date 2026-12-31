"""The sahitya under the swaras of a finished song page, joined into words again,
so that a phrase is found also when the song has no separate lyrics.

Used by static.py, which puts it in lyrics.json. The query goes through the same
joining in site/search.js (joinedKey): keep the two alike.
"""
import html
import re

from shataka.site import iast

NOTATION = re.compile(r'<section class="notation.*?</section>', re.S)
VERSE_NUMBERS = re.compile(r'<span class="sc vn">.*?</span>')
PART = re.compile(r"<h[34][^>]*>")
LINE = re.compile(r'<div class="(?:sl|swaras)\b')
CELL = re.compile(r"(<b>)|(?<=[bin]>)<i(?: [^>]*)?>([^<]*)</i>")
NOT_SUNG = re.compile("[^ಁ-ೞ]+")
# A vowel sung on under the next swaras is written again: ಕೋ ಒ ಒ ರಿ is ಕೋರಿ.
SAME_VOWEL = [("[ಅಆಕ-ಹೞಱಾ]", "[ಅಆ]"), ("[ಇಈಐಿೀೈ]", "[ಇಈ]"), ("[ಉಊಔುೂೌ]", "[ಉಊ]"),
              ("[ಎಏೆೇ]", "[ಎಏ]"), ("[ಒಓೊೋ]", "[ಒಓ]"), ("[ಋೃ]", "ಋ"), ("[ಐೈ]", "ಐ"), ("[ಔೌ]", "ಔ")]
HELD = re.compile("|".join(f"(?<={before}){vowel}+" for before, vowel in SAME_VOWEL))


SHORT = str.maketrans("ಆಈಊಏಓೀೂೇೋ", "ಅಇಉಎಒಿುೆೊ", "ಾ")


def bare(text):
    return NOT_SUNG.sub("", text).translate(SHORT)


def verses(part):
    """The words of each verse under the swaras of one part, line after line."""
    lines = {}
    for line in LINE.split(part)[1:]:
        verse, words = 0, {}
        for cell in CELL.finditer(line):
            if cell[1]:
                verse = 0
            else:
                words[verse] = words.get(verse, "") + NOT_SUNG.sub("", html.unescape(cell[2]))
                verse += 1
        for verse, text in words.items():
            if text:
                lines.setdefault(verse, []).append(text)
    return lines.values()


def sung(page, lyrics):
    """What is sung on the page and not in its lyrics. A line repeated after the
    same line is left out."""
    out, seen, known = [], set(), bare(lyrics)
    for section in NOTATION.findall(page):
        for part in PART.split(VERSE_NUMBERS.sub("", section)):
            for lines in verses(part):
                before, text = "", ""
                for line in lines:
                    if (before, line) in seen or bare(HELD.sub("", before + line)) in known:
                        text += " "
                    else:
                        seen.add((before, line))
                        text += (before if text.endswith(" ") else "") + line
                    before = line
                out.append(HELD.sub("", text))
    return " ".join(" ".join(out).split())


def latin(text):
    return " ".join(iast(word.replace("ೞ", "ಳ").replace("ಱ", "ರ")) for word in text.split())
