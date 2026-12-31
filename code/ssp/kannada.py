"""IAST, as printed in the SSP English edition, to Kannada letter for letter.

    python -B code/ssp/kannada.py "vā tā pi ga ṇa"    (to try a spelling)
"""
import re
import sys
import unicodedata

CONSONANTS = {
    "zh": "ಳ",     # Tamil
    "kh": "ಖ", "gh": "ಘ", "ch": "ಛ", "jh": "ಝ", "ṭh": "ಠ", "ḍh": "ಢ", "th": "ಥ", "dh": "ಧ", "ph": "ಫ", "bh": "ಭ",
    "k": "ಕ", "g": "ಗ", "ṅ": "ಙ", "c": "ಚ", "j": "ಜ", "ñ": "ಞ", "ṭ": "ಟ", "ḍ": "ಡ", "ṇ": "ಣ", "t": "ತ", "d": "ದ",
    "n": "ನ", "p": "ಪ", "b": "ಬ", "m": "ಮ", "y": "ಯ", "r": "ರ", "l": "ಲ", "v": "ವ", "ś": "ಶ", "ṣ": "ಷ", "s": "ಸ",
    "h": "ಹ", "ḷ": "ಳ", "ḻ": "ೞ", "ṟ": "ಱ", "ṉ": "ನ", "f": "ಫ", "z": "ಜ", "w": "ವ", "x": "ಕ್ಸ", "q": "ಕ",
}
# (independent letter, sign after a consonant)
VOWELS = {
    "ai": ("ಐ", "ೈ"), "au": ("ಔ", "ೌ"), "a": ("ಅ", ""), "ā": ("ಆ", "ಾ"), "i": ("ಇ", "ಿ"), "ī": ("ಈ", "ೀ"),
    "u": ("ಉ", "ು"), "ū": ("ಊ", "ೂ"), "ṛ": ("ಋ", "ೃ"), "ṝ": ("ೠ", "ೄ"), "e": ("ಎ", "ೆ"), "ē": ("ಏ", "ೇ"),
    "o": ("ಒ", "ೊ"), "ō": ("ಓ", "ೋ"), "ĕ": ("ಎ", "ೆ"), "ŏ": ("ಒ", "ೊ"),
}
SIGNS = {"ṁ": "ಂ", "ṃ": "ಂ", "ḥ": "ಃ", "'": "ಽ", "’": "ಽ"}
VIRAMA = "್"
DIGITS = str.maketrans("0123456789", "೦೧೨೩೪೫೬೭೮೯")

SWARAS = {"s": "ಸ", "r": "ರಿ", "g": "ಗ", "m": "ಮ", "p": "ಪ", "d": "ದ", "n": "ನಿ",
          "S": "ಸಾ", "R": "ರೀ", "G": "ಗಾ", "M": "ಮಾ", "P": "ಪಾ", "D": "ದಾ", "N": "ನೀ"}

# A nasal before a stop, or before ś ṣ s h, is written as an anusvara, as
# Kannada writes it: śaṅkara ಶಂಕರ, kāmbhōji ಕಾಂಭೋಜಿ, pañca ಪಂಚ, haṁsa ಹಂಸ.
# Before another nasal, or y r l v, it stays a letter: anna ಅನ್ನ, amma ಅಮ್ಮ,
# anya ಅನ್ಯ. Only after a
# vowel, which ಂ sits on: at the start of a word, or after a consonant
# (śārṅga ಶಾರ್ಙ್ಗ), it stays.
NASALS = "nmṅñṇ"
STOPS = "kgcjṭḍtdpb"
NASAL_BEFORE_STOP = re.compile(f"(?<=[aāiīuūṛṝeēoōĕŏ])[{NASALS}](?=[{STOPS}śṣsh])")

unknown = set()                     # letters met that the scheme lacks
KEYS = sorted(list(CONSONANTS) + list(VOWELS) + list(SIGNS), key=len, reverse=True)


# After r the edition doubles a consonant, as old books do (puruṣārttha,
# garttatī, arccana, durggā); Kannada writes it once: ಪುರುಷಾರ್ಥ, ಗರ್ತತೀ.
AFTER_R = re.compile("(?<=r)([kgcjṭḍtdpbmnṇvyl])(?=\\1)")


def single_after_r(text):
    return AFTER_R.sub("", text)


def units(text):
    i = 0
    while i < len(text):
        for key in KEYS:
            if text.startswith(key, i):
                yield key
                i += len(key)
                break
        else:
            yield text[i]
            i += 1


def word(text):
    """One word or syllable."""
    # The edition sometimes prints a dot above r for the vowel ṛ (dhṙ tē, kṙ ṣṇa).
    text = unicodedata.normalize("NFC", text).lower().replace("ṙ", "ṛ").replace("ṡ", "ṣ")
    # In six syllables the dot of ṛ stands before it (b.r ha dī, dhām.rta).
    text = text.replace(".r", "ṛ")
    # and one above h for the visarga (aṁtaḣ karaṇa, duḣkha); in braḣma it is h.
    text = re.sub("ḣ(?![mnṇy])", "ḥ", text).replace("ḣ", "h")
    # A nasal held on its own ("haṁ ṁ ṁ") or starting a syllable ("ṁma"):
    # ಂ with no letter before it shows as a broken letter, so write ಮ್.
    if text[:1] in ("ṁ", "ṃ"):
        text = "m" + text[1:]
    text = NASAL_BEFORE_STOP.sub("ṁ", text)
    # (rkk may be Tamil, "avarkku": render.py knows the song.)
    text = re.sub("(?<=r)(?!kk)([kgcjṭḍtdpbmnṇvyl])(?=\\1)", "", text)
    out, pending = [], False        # pending: a consonant still waiting for its vowel
    for u in units(text):
        if u in CONSONANTS:
            if pending:
                out.append(VIRAMA)
            out.append(CONSONANTS[u])
            pending = True
        elif u in VOWELS:
            out.append(VOWELS[u][1] if pending else VOWELS[u][0])
            pending = False
        else:
            base = unicodedata.normalize("NFD", u)[0]
            if u not in SIGNS and base != u and (base in CONSONANTS or base in VOWELS):
                # An accent the scheme does not have (ḣ): the plain letter.
                unknown.add(u)
                if base in CONSONANTS:
                    if pending:
                        out.append(VIRAMA)
                    out.append(CONSONANTS[base])
                    pending = True
                else:
                    out.append(VOWELS[base][1] if pending else VOWELS[base][0])
                    pending = False
                continue
            if pending:
                out.append(VIRAMA)
                pending = False
            out.append(SIGNS.get(u, u))
    if pending:
        out.append(VIRAMA)
    return "".join(out)


# Whole words written as Kannada writes them, not letter for letter: English
# plurals in the edition's headings ("svarams"), its misprints ("caraṇanm"),
# and names chosen by hand.
WORDS = {
    # A ṁ before n or m that is the doubled consonant (approved by hand).
    "ēmaṁmā": "ಏಮಮ್ಮಾ", "niṁnē": "ನಿನ್ನೇ", "niṁnnē": "ನಿನ್ನೇ", "naṁnnē": "ನನ್ನೇ", "yuṁnnaṭi": "ಯುನ್ನಟಿ",
    "laṁni": "ಲನ್ನಿ", "saṁnnu": "ಸನ್ನು", "ṇaṁm": "ಣಂ", "lakṁīkāṁta": "ಲಕ್ಷ್ಮೀಕಾಂತ", "lakṃīkānta": "ಲಕ್ಷ್ಮೀಕಾಂತ", "lakṁīkānta": "ಲಕ್ಷ್ಮೀಕಾಂತ", "nnaṁm": "ನ್ನಂ", "mukhasaṁnnuti": "ಮುಖಸನ್ನುತಿ",
    "jatisvaram": "ಜತಿಸ್ವರ", "jatīsvaram": "ಜತಿಸ್ವರ", "kālas": "ಕಾಲಗಳು", "svarams": "ಸ್ವರಗಳು", "sāhityas": "ಸಾಹಿತ್ಯಗಳು",
    "sāhiytams": "ಸಾಹಿತ್ಯಗಳು", "caraṇams": "ಚರಣಗಳು", "caraṇanm": "ಚರಣಮ್",
    "tumhī": "ತುಮ್ಹೀ",                  # Marathi mh is no nasal before h
    "nōṭṭusvaram": "ನೋಟ್ಟುಸ್ವರ", "caturaśram": "ಚತುರಶ್ರ", "tiśram": "ತಿಶ್ರ",
}


def text(value):
    """A line of words; the spaces stay where they are."""
    out = []
    for w in value.split(" "):
        core = unicodedata.normalize("NFC", w).rstrip(".,;:")
        given = WORDS.get(core.lower())
        out.append(given + w[len(core):] if given else word(w))
    return " ".join(out)


# Names of kinds of piece, talas and ragas end in -am in the edition (gītam,
# rūpakam, śaṅkarābharaṇam); Kannada writes them without the m (ಗೀತ, ರೂಪಕ,
# ಶಂಕರಾಭರಣ). A Tamil word keeps its m: list it here.
KEEP_M = set()
FINAL_M = re.compile(r"(?<=a)[mṁ](?=$|[\s)—–,])")


def name(value):
    """A kind of piece, a tala or a raga, in Kannada."""
    words = [w if unicodedata.normalize("NFC", w).lower().strip("(),") in KEEP_M else FINAL_M.sub("", w)
             for w in unicodedata.normalize("NFC", value or "").split(" ")]
    return text(" ".join(words))


def numbers(value):
    return value.translate(DIGITS)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(text(" ".join(sys.argv[1:])))
