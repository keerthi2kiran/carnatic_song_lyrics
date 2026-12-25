"""Devanagari to IAST, letter for letter (e and o are long: ē, ō)."""

LETTERS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
                   "k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ".split()))
SIGNS = dict(zip("ािीुूृेैोौ", "ā i ī u ū ṛ ē ai ō au".split()))
FREE = dict(zip("अआइईउऊऋएऐओऔ", "a ā i ī u ū ṛ ē ai ō au".split()))


def iast(text):
    out = ""
    for i, c in enumerate(text):
        following = text[i + 1:i + 2]
        if c in LETTERS:
            out += LETTERS[c] + ("" if following and (following in SIGNS or following == "्") else "a")
        elif c in SIGNS or c in FREE:
            out += SIGNS.get(c) or FREE[c]
        elif c in "ंः्":
            out += {"ं": "ṃ", "ः": "ḥ", "्": ""}[c]
        elif c in " ()?":
            out += c
        else:
            raise SystemExit(f"Devanagari not understood: {text!r}: {c!r}")
    return out
