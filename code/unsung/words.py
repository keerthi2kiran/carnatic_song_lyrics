"""Parts a run of syllables into words.

A word the site's lyrics have costs what its frequency says; any other word is
judged by its syllables (which ones begin, follow each other and end words).
Spelling differences between the notations and the lyrics (vowel length,
aspirates, doubled letters, nasals) are not looked at.

    python code/unsung/words.py      measures it on lyrics it has not seen
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent.parent / "docs"
KANNADA = re.compile(r"[^\u0c80-\u0cff]+")
SYLLABLE = re.compile(r"(?:[ಕ-ಹೞ]್)*[ಕ-ಹೞ]್?[ಾ-ೌ]?[ಂಃ]*|[ಅ-ಔ][ಂಃ]*|.")
SAME = str.maketrans("ಖಘಛಝಠಢಥಧಫಭಶಷಳೞಾೀೂೇೋಆಈಊಏಓ", "ಕಗಚಜಟಡತದಪಬಸಸಲಲ\0ಿುೆೊಅಇಉಎಒ")
LONGEST = 11
CLINGS = re.compile("(.)್\\1|[ಂಃ್ಾ-ೌ]")     # never begins a word


def fold(syllable):
    """The syllable without what the notations spell differently."""
    s = syllable.replace("ೃ", "್ರು").replace("ಋ", "ರು").replace("ಐ", "ಅಯಿ").replace("ೈ", "ಯಿ").replace("ಔ", "ಅವು").replace("ೌ", "ವು")
    s = s.translate(SAME).replace("\0", "")
    s = re.sub("(.)್(?=\\1)", "", s)
    return re.sub("[ಂಃ]|[ಙಞಣನಮ]್(?=[ಕ-ಹ])|[ಙಞಣನಮ]್$", "", s).replace("ಣ", "ನ").replace("ಙ", "ನ")


def syllables(word):
    return [s for s in SYLLABLE.findall(word) if s.strip()]


class Splitter:
    def __init__(self, texts):
        self.words, self.next = Counter(), [defaultdict(Counter) for _ in range(3)]
        for text in texts:
            for word in KANNADA.split(text):
                if word:
                    self.words[tuple(map(fold, syllables(word)))] += 1
        self.total = sum(self.words.values())
        self.kinds = len({s for w in self.words for s in w}) + 1
        for word in self.words:
            full = ("<", "<") + word + (">",)
            for i in range(2, len(full)):
                for n in range(3):
                    self.next[n][full[i - n:i]][full[i]] += 1
        self.seen = {}

    def chance(self, before, syllable):
        key = (before, syllable)
        if key not in self.seen:
            p = 1 / self.kinds
            for n in range(3):
                after = self.next[n].get(before[2 - n:])
                if after:
                    p = (after[syllable] + 3 * p) / (sum(after.values()) + 3)
            self.seen[key] = math.log(p)
        return self.seen[key]

    def cost(self, word):
        full, shape = ("<", "<") + word + (">",), 0
        for i in range(2, len(full)):
            shape -= self.chance(full[i - 2:i], full[i])
        n = self.words.get(word, 0)
        if n > (30 if len(word) == 1 else 0):
            return min(-math.log(n / self.total), shape + 2.5)
        return shape + 2.5 + (6 if len(word) == 1 else 0)

    def split(self, cells):
        keys = [fold(c) for c in cells]
        if not cells:
            return []
        starts = [i for i, c in enumerate(cells) if i == 0 or not CLINGS.match(c)]
        best = [(0, 0)]
        for end in range(1, len(cells) + 1):
            best.append(min(((best[start][0] + self.cost(tuple(keys[start:end])), start)
                             for start in starts if end - LONGEST <= start < end), default=(1e9, max(s for s in starts if s < end))))
        out, end = [], len(cells)
        while end:
            start = best[end][1]
            out.append("".join(cells[start:end]))
            end = start
        return out[::-1]


def site_lyrics():
    return [x[1] for x in json.loads((DOCS / "static" / "lyrics.json").read_text(encoding="utf-8")) if x[1].strip()]


def measure():
    texts = site_lyrics()
    splitter = Splitter(t for i, t in enumerate(texts) if i % 15)
    right = found = true = 0
    shown = 0
    for i, text in enumerate(texts):
        if i % 15:
            continue
        for line in text.split("\n"):
            words = [w for w in KANNADA.split(line) if w]
            if len(words) < 3:
                continue
            cells = [syllables(w) for w in words]
            ends = {sum(map(len, cells[:k])) for k in range(1, len(cells))}
            made = splitter.split([c for w in cells for c in w])
            sizes = [len(syllables(w)) for w in made]
            got = {sum(sizes[:k]) for k in range(1, len(sizes))}
            right, found, true = right + len(ends & got), found + len(got), true + len(ends)
            shown += 1
            if shown % 150 == 0:
                print(" ".join(made))
    print(f"of the word breaks it made {100 * right / found:.0f}% are right; it found {100 * right / true:.0f}% of the real ones")


if __name__ == "__main__":
    measure()
