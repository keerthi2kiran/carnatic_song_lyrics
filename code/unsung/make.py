"""Writes lyrics-made.txt: the lyrics of the songs that have only a notation and
are not in the lyrics*.txt files written by hand.

The program parts the words (words.py); breaks.txt has the phrases it parts wrongly:
    = page
    phrase | phrase        parted as written here, wherever it is sung in the song
    -heading               a part that is no lyrics (swaras, jathis, an exercise)
A phrase is found by its sound, and changes only the breaks, never the letters.
Its words also help to part the other songs.

    python code/unsung/make.py
"""
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from unsung.draft import drafts  # noqa: E402
from unsung.words import fold, syllables  # noqa: E402

MADE = HERE / "lyrics-made.txt"


def breaks():
    out, page = {}, None
    for line in (HERE / "breaks.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("= "):
            page = out.setdefault(line[2:].strip(), ([], []))
        elif line.startswith("-"):
            page[1].append(line[1:].strip())
        elif line.strip() and not line.startswith("#"):
            page[0].extend(p.split() for p in line.split("|") if p.strip())
    return out


def part(words, phrases, used):
    """The words, with each phrase parted as it is written. The breaks are places in the text."""
    text = "".join(words)
    cells = syllables(text)
    starts = [0]
    for c in cells:
        starts.append(starts[-1] + len(c))
    keys = [fold(c) for c in cells]
    ends, n = set(), 0
    for w in words:
        n += len(w)
        ends.add(n)

    def places(phrase):
        found = [(m.start(), [len(w) for w in phrase]) for m in re.finditer(re.escape("".join(phrase)), text)]
        if found:
            return found
        sizes = [len(syllables(w)) for w in phrase]
        want = [fold(s) for w in phrase for s in syllables(w)]
        for i in range(len(keys) - len(want) + 1):
            if keys[i:i + len(want)] == want:
                at = [starts[i + sum(sizes[:j])] for j in range(len(sizes) + 1)]
                found.append((at[0], [y - x for x, y in zip(at, at[1:])]))
        return found

    def pieces(phrase):
        """The phrase, or the longest runs of its words that are sung in this part."""
        if not phrase:                    # nothing left: it would be found before every letter
            return []
        if places(phrase):
            return [phrase]
        for n in range(len(phrase) - 1, 1, -1):
            for i in range(len(phrase) - n + 1):
                if places(phrase[i:i + n]):
                    return pieces(phrase[:i]) + [phrase[i:i + n]] + pieces(phrase[i + n:])
        return []

    todo = []
    for k, phrase in enumerate(phrases):
        runs = pieces(phrase)
        # a phrase of another part of the song has a stray pair of its words here
        if runs and sum(map(len, runs)) >= 0.6 * len(phrase):
            used.add(k)
            todo += runs
    for phrase in todo:
        for start, sizes in places(phrase):
            ends -= set(range(start + 1, start + sum(sizes)))
            ends |= {start + sum(sizes[:j]) for j in range(len(sizes) + 1)}
    out, start = [], 0
    for end in sorted(ends - {0}):
        out.append(text[start:end])
        start = end
    return out


def alike(sung, earlier):
    """The part is an earlier one over again (a second version of the notation)."""
    if sung in earlier:
        return len(sung) > 8 or sung == earlier
    small, large = sorted((len(sung), len(earlier)))
    return small > 20 and small > 0.8 * large and SequenceMatcher(None, sung, earlier, False).ratio() > 0.85


def column(heading):
    if re.match("ಅನುಪಲ್ಲವಿ|ಸಮಷ್ಟಿ", heading):
        return "A"
    return "P" if heading.startswith("ಪಲ್ಲವಿ") else "C"


SIGNS = dict(zip("ಅಆಇಈಉಊಋಎಏಐಒಓಔ", ["", *"ಾಿೀುೂೃೆೇೈೊೋೌ"]))


def joined(text):
    """ಪ್ಒರೆ, a consonant and its vowel under two swaras, is ಪೊರೆ. A word is never begun by a sign:
    ವಿನ ಂಬ is ವಿನ ಅಂಬ (its ಅ was taken for the held vowel before it), and ಇಯ ೈ is ಇಯೈ."""
    text = re.sub("(?<!\\S)ಂ ?", "ಅಂ", text)
    text = re.sub(" (?=[ಃಾ-್])", "", text)
    return re.sub("(?<=[ಕ-ಹೞಱ])್([ಅ-ಔ])", lambda m: SIGNS[m[1]], text)


def made():
    fixes = breaks()
    for song, parts in drafts([" ".join(p) for f in fixes.values() for p in f[0]]):
        name = song["f"][:-5]
        phrases, dropped = fixes.pop(name, ([], []))
        text, used = {"P": [], "A": [], "C": []}, set()
        earlier = []
        for heading, verse, words in parts:
            title = heading + (f" {verse}" if verse else "")
            sung = "".join(map(fold, syllables("".join(words))))
            if title in dropped or not re.sub("[ಸರಗಮಪದನಿ]", "", sung) or any(alike(sung, e) for e in earlier):
                continue
            earlier.append(sung)
            words = joined(" ".join(part(words, phrases, used)))
            where = column(heading) if not text["C"] else "C"
            plain = re.fullmatch("(ಪಲ್ಲವಿ|ಅನುಪಲ್ಲವಿ|ಚರಣ|ಚರಣಮ್)?( [0-9]+)?", title) and (where != "C" or not re.search("ಪಲ್ಲವಿ", title))
            number = re.fullmatch("(?:ಚರಣಮ್|ಚರಣಗಳು|ಚರಣ)? ?([0-9]+)[.]?", title)
            plain = plain or re.match("(?!.*ಸಾಹಿತ್ಯ).*(ಸ್ವರ|ಲಘು)|ಚಿಟ್ಟೆ", title)
            text[where].append(f"{number[1]}. {words}" if number else words if plain else f"({title})\n{words}")
        for k, p in enumerate(phrases):
            if k not in used:
                print(f"{name}: not found: {' '.join(p)}")
        yield name, {c: t for c, t in text.items() if t}
    for name in fixes:
        print("not a song without lyrics:", name)


if __name__ == "__main__":
    out = ["# Written by make.py; do not edit. Wrong word breaks go into breaks.txt."]
    for name, text in made():
        if text:
            out.append(f"\n= {name}")
            out += [f"[{c}]\n" + "\n\n".join(t) for c, t in text.items()]
    MADE.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
    print(sum(line.startswith("\n= ") for line in out), "songs")
