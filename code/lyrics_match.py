# -*- coding: utf-8 -*-
"""Find the proper Kannada spelling of loosely romanised sahitya syllables.

The notations spell sahitya loosely ("tham", "Nee", "Pa thi tha"). Where the
collection has the song's Kannada lyrics, each syllable is matched with them;
the pairs found that way also teach the spelling of the other songs.
"""
import re

SIGNS = {"ಾ": "a", "ಿ": "i", "ೀ": "i", "ು": "u", "ೂ": "u", "ೃ": "ru", "ೄ": "ru", "ೆ": "e", "ೇ": "e", "ೈ": "ai",
         "ೊ": "o", "ೋ": "o", "ೌ": "au"}
LETTERS = {"ಅ": "a", "ಆ": "a", "ಇ": "i", "ಈ": "i", "ಉ": "u", "ಊ": "u", "ಋ": "ru", "ಎ": "e", "ಏ": "e", "ಐ": "ai",
           "ಒ": "o", "ಓ": "o", "ಔ": "au"}
SOUNDS = {}
for letters, sound in [("ಕಖ", "k"), ("ಗಘ", "g"), ("ಚಛ", "c"), ("ಜಝ", "j"), ("ಟಠತಥ", "t"), ("ಡಢದಧ", "d"),
                       ("ಣನಙಞ", "n"), ("ಪಫ", "p"), ("ಬಭ", "b"), ("ಮ", "m"), ("ಯ", "y"), ("ರಱ", "r"), ("ಲಳೞ", "l"),
                       ("ವ", "v"), ("ಶಷಸ", "s"), ("ಹ", "h")]:
    for letter in letters:
        SOUNDS[letter] = sound
NEAR = {frozenset(p) for p in ("kg", "cj", "td", "pb", "cs", "nm", "bv", "js", "ky", "lr", "yj", "yn", "yv", "kh", "gh", "pv", "dr")}
AKSHARA = re.compile("(?:[ಕ-ಹೞಱ]಼?್)*(?:[ಕ-ಹೞಱ]಼?(?:[ಾ-ೌ]|್)?|[ಅ-ಔ])[ಂಃ]?")


def aksharas(text):
    """Kannada text in singable pieces; a bare final consonant joins the piece before it."""
    text = re.sub(r"\([^)]*(?:ಮಧ್ಯಮ|ಚಿಟ್ಟ|ಸಾಹಿತ್ಯ)[^)]*\)", " ", text)
    out = []
    for word in re.split(r"\s+", re.sub("[()\\-\u200c\u200d']", "", text)):
        for piece in AKSHARA.findall(word):
            if piece.rstrip("ಂಃ").endswith("್") and out:
                out[-1] += piece
            else:
                out.append(piece)
    return out


def sound_kn(piece):
    onset, vowel, tail = "", None, ""
    for i, c in enumerate(piece):
        if c in SOUNDS:
            if vowel and piece[i + 1:i + 2] == "್":
                tail += SOUNDS[c]
                continue
            onset += SOUNDS[c]
            if piece[i + 1:i + 2] != "್":
                vowel = SIGNS.get(piece[i + 1:i + 2], "a")
        elif c in LETTERS:
            vowel = LETTERS[c]
        elif c == "ಂ":
            tail += "n"
        elif c == "ಃ":
            tail += "h"
    return onset, vowel or "", tail


def sound_en(word):
    text = word.lower().replace("ksh", "ks").replace("chch", "c").replace("cch", "c").replace("jn", "gn").replace("gy", "gn")
    text = text.replace("z", "l").replace("w", "v").replace("f", "p").replace("x", "ks").replace("r^", "ru")
    text = re.sub("([kgcjtdpbs])h", r"\1", text)
    match = re.match("([^aeiou]*)([aeiou]*)(.*)", re.sub("[^a-z]", "", text))
    onset, vowel, tail = match.groups()
    vowel = {"aa": "a", "ee": "i", "ii": "i", "oo": "u", "uu": "u", "ou": "au", "ow": "au", "ei": "e", "ea": "e",
             "ae": "e", "oa": "o", "ay": "ai"}.get(vowel, vowel[:2] if vowel[:2] in ("ai", "au") else vowel[:1])
    if onset.endswith("r") and not vowel:
        vowel = "ru"
    return onset, vowel, tail


def letter_cost(a, b):
    return 0 if a == b else .4 if frozenset((a, b)) in NEAR else 1


def onset_cost(a, b):
    a, b = re.sub(r"(.)\1", r"\1", a), re.sub(r"(.)\1", r"\1", b)
    if not a or not b:
        return 0 if a == b else .35 if (a or b) in "yvh" else .8
    if a == b:
        return 0
    best = letter_cost(a[-1], b[-1])
    if len(a) != len(b) or a[:-1] != b[:-1]:
        best = min(1, best + .12)          # "var na" and "va rNa" both occur
        if a[0] == b[0]:
            best = min(best, .45)
    return best


def vowel_cost(a, b):
    if a == b:
        return 0
    if {a, b} in ({"i", "e"}, {"u", "o"}, {"a", "e"}, {"ru", "i"}, {"ru", "u"}, {"ai", "a"}, {"ai", "i"}, {"ai", "e"}, {"au", "o"}, {"au", "a"}, {"au", "u"}):
        return .45
    return 1


def cost(word, piece):
    (o1, v1, _), (o2, v2, _) = sound_en(word), sound_kn(piece)
    return .6 * onset_cost(o1, o2) + .4 * vowel_cost(v1, v2)


SKIP_WORD, SKIP_PIECE, JUMP, MERGE = .62, .55, 1.6, .25


def align(words, pieces):
    """Match sung syllables with the lyrics: for each word (its pieces, cost).
    A line may start, jump to and stop anywhere in the lyrics."""
    if not words or not pieces:
        return [(None, 1)] * len(words)
    count = len(pieces)
    table = {}

    def price(i, j):
        if (words[i], j) not in table:
            table[words[i], j] = cost(words[i], pieces[j])
        return table[words[i], j]

    rows, back = [[0.0] * (count + 1)], []
    for i in range(len(words)):
        before = rows[-1]
        low = min(range(count + 1), key=before.__getitem__)
        row, how = [], []
        for j in range(count + 1):
            options = [(before[j] + SKIP_WORD, "skip", j)]
            if j:
                for source, extra in ((j - 1, 0), (low, JUMP)):
                    options.append((before[source] + extra + price(i, j - 1), "one", source))
                if j > 1:
                    both = min(price(i, j - 2), 1) * .5 + .5 * (.2 if sound_en(words[i])[2][:1] == sound_kn(pieces[j - 1])[0][:1] else 1) + MERGE
                    options.append((before[j - 2] + both, "two", j - 2))
            best = min(options, key=lambda o: o[0])
            if j and row[j - 1] + SKIP_PIECE < best[0]:
                best = (row[j - 1] + SKIP_PIECE, "pass", j - 1)
            row.append(best[0])
            how.append(best[1:])
        rows.append(row)
        back.append(how)
    j = min(range(count + 1), key=rows[-1].__getitem__)
    out = []
    for i in range(len(words) - 1, -1, -1):
        while back[i][j][0] == "pass":
            j = back[i][j][1]
        kind, source = back[i][j]
        if kind == "skip":
            out.append((None, 1))
        elif kind == "one":
            out.append((pieces[j - 1], price(i, j - 1)))
        else:
            out.append((pieces[j - 2] + pieces[j - 1], .3))
        j = source
    return out[::-1]


VOWELS = [("aa", "ಾ"), ("ee", "ೀ"), ("oo", "ೂ"), ("ii", "ೀ"), ("uu", "ೂ"), ("ai", "ೈ"), ("au", "ೌ"), ("ou", "ೌ"), ("ow", "ೌ"),
          ("a", ""), ("i", "ಿ"), ("u", "ು"), ("e", "ೇ"), ("o", "ೋ")]
FULL = {"": "ಅ", "ಾ": "ಆ", "ಿ": "ಇ", "ೀ": "ಈ", "ು": "ಉ", "ೂ": "ಊ", "ೇ": "ಏ", "ೋ": "ಓ", "ೈ": "ಐ", "ೌ": "ಔ"}
CONSONANTS = [("ksh", "ಕ್ಷ"), ("chch", "ಚ್ಚ"), ("cch", "ಚ್ಚ"), ("tth", "ತ್ತ"), ("ddh", "ದ್ಧ"), ("nj", "ಂಜ"), ("jn", "ಜ್ಞ"), ("gn", "ಜ್ಞ"),
              ("zh", "ಳ"), ("kh", "ಖ"), ("gh", "ಘ"), ("ch", "ಚ"), ("th", "ತ"), ("dh", "ಧ"), ("ph", "ಫ"), ("bh", "ಭ"), ("sh", "ಶ"),
              ("k", "ಕ"), ("g", "ಗ"), ("c", "ಚ"), ("j", "ಜ"), ("tt", "ಟ್ಟ"), ("t", "ತ"), ("d", "ದ"), ("n", "ನ"), ("p", "ಪ"), ("b", "ಬ"), ("m", "ಮ"),
              ("y", "ಯ"), ("r", "ರ"), ("l", "ಲ"), ("v", "ವ"), ("w", "ವ"), ("s", "ಸ"), ("h", "ಹ"), ("f", "ಫ"), ("z", "ಳ"), ("q", "ಕ"), ("x", "ಕ್ಸ")]


def loose(word):
    """Transliterate one loosely spelled syllable, where capitals mean nothing."""
    text, out, pending = re.sub("[^a-z]", "", word.lower()), "", False
    while text:
        vowel = next((v for v in VOWELS if text.startswith(v[0])), None)
        if vowel:
            out += vowel[1] if pending else FULL[vowel[1]]
            pending, text = False, text[len(vowel[0]):]
            continue
        if text[0] in "nm" and not pending and out and not re.match("[nm][aeiouyh]", text):
            out, text = out + "ಂ", text[1:]
            continue
        sign = next((c for c in CONSONANTS if text.startswith(c[0])), None)
        if sign is None:
            text = text[1:]
            continue
        out += ("್" if pending else "") + sign[1].lstrip("" if out else "ಂ")
        pending, text = True, text[len(sign[0]):]
    return out + ("್" if pending else "")


def is_coded(words):
    """Whether capitals inside words mean long vowels (rAma), not just new words (Raama)."""
    long_vowels = sum(bool(re.search("[a-z][AIUEO]", w)) for w in words)
    return long_vowels > .08 * len(words)


def move_codas(pieces, tamil):
    """"ವರ್ ಣ" is sung and written "ವ ರ್ಣ". In Tamil only doubled consonants move."""
    out = list(pieces)
    for i in range(len(out) - 1):
        match = re.search("([ಕ-ಹ])್$", out[i] or "")
        following = out[i + 1] or ""
        if match and len(out[i]) > 2 and re.match("[ಕ-ಹ]", following):
            same = SOUNDS.get(match.group(1)) == SOUNDS.get(following[0])
            if same or not tamil:
                out[i] = out[i][:-2]
                if not (same and following[1:2] == "್"):
                    out[i + 1] = (following[0] if same else match.group(1)) + "್" + following
    return out
