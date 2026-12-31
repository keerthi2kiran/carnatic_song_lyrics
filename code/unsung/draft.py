"""Lyrics for the songs that have only a notation: a first draft.

The syllables under the swaras are joined part by part, each numbered verse on
its own; a held vowel is written once, a sangati (the same words again) once.
The words are then parted (words.py). The drafts are read and corrected by hand; see lyrics.py.
"""
import html
import json
import re
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CODE))
from sung import CELL, HELD, NOTATION, NOT_SUNG, bare  # noqa: E402
from unsung.words import Splitter, syllables  # noqa: E402

DOCS = CODE.parent / "docs"
TOKEN = re.compile(r'<h[34][^>]*>(.*?)</h[34]>|(<div class="(?:sl|swaras)\b)|<span class="sc lbl"><b>(.*?)</b>|<p class="sangati">(.*?)</p>'
                   r'|(<span class="sc vn">.*?</span>)|(<b>)|(?<=[bin]>)<i(?: [^>]*)?>([^<]*)</i>', re.S)
NASAL = re.compile("ಂ(?=([ನಮಣ])್\\1)")       # the SSP writes ನಂನ್ನು for ನನ್ನು


def parts(page):
    """[(heading, {verse: [line, ...]})]; a line is a list of syllables. A verse
    with a word here and there only is no verse: those words follow the first."""
    out = []
    for section in NOTATION.findall(page):
        out.append(("", []))
        for m in TOKEN.finditer(section):
            if m[1] is not None:
                out.append((" ".join(re.sub("<[^>]*>", "", m[1]).split()), []))
            elif m[6]:
                out[-1][1].append([])
            elif m[7] is not None:
                if not out[-1][1]:
                    out[-1][1].append([])
                out[-1][1][-1].append(NOT_SUNG.sub(" ", html.unescape(m[7])).split())
    return [(heading, verses(notes)) for heading, notes in out]


def verses(notes):
    count = [sum(len(n[v]) for n in notes if v < len(n)) for v in range(max(map(len, notes), default=0))]
    real = [v for v, n in enumerate(count) if v == 0 or 5 * n > max(count)]
    out = {}
    for note in notes:
        for v, words in enumerate(note):
            cells = out.setdefault(max(r for r in real if r <= v), [])
            for word in words:
                before = cells[-1] if cells else ""
                joined = HELD.sub("", before + word)[len(before):]
                if joined and before and (joined[0] in "ಂಃ್" or "ಾ" <= joined[0] <= "ೌ"):
                    cells[-1] += joined
                elif joined:
                    cells.append(joined)
    return {v: [cells] for v, cells in out.items() if cells}


def once(cells):
    """X X Y -> X Y, for an X of at least four syllables; shortest first."""
    cells = list(cells)
    keys = [bare(c) for c in cells]
    size = 4
    while size <= len(cells) // 2:
        i = 0
        while i + 2 * size <= len(cells):
            if keys[i] == keys[i + size] and keys[i:i + size] == keys[i + size:i + 2 * size]:
                del cells[i:i + size], keys[i:i + size]
            else:
                i += 1
        size += 1
    return cells


def drafts(phrases=()):
    """(song, [(heading, verse, [word, ...])]) for the songs that have no lyrics
    but those made here, and none written by hand."""
    from unsung.lyrics import HERE, load
    songs = json.loads((DOCS / "static" / "songs.json").read_text(encoding="utf-8"))
    lyrics = json.loads((DOCS / "static" / "lyrics.json").read_text(encoding="utf-8"))
    by_hand = load([p.name for p in HERE.glob("lyrics*.txt") if p.name != "lyrics-made.txt"])
    made = load(["lyrics-made.txt"]) if (HERE / "lyrics-made.txt").exists() else {}
    splitter = Splitter([x[1] for song, x in zip(songs, lyrics) if x[1].strip() and song["f"][:-5] not in made] + 3 * list(phrases))
    for song, texts in zip(songs, lyrics):
        name = song["f"][:-5]
        if not song.get("n") or name in by_hand or texts[1].strip() and name not in made:
            continue
        page = (DOCS / song["f"]).read_text(encoding="utf-8")
        out = []
        for heading, verses in parts(page):
            for verse, rows in sorted(verses.items()):
                cells = syllables(NASAL.sub("", "".join(once([c for r in rows for c in r]))))
                out.append((heading, verse + 1 if len(verses) > 1 else 0, splitter.split(cells)))
        yield song, out


if __name__ == "__main__":
    for song, made in drafts():
        print(f"= {song['f'][:-5]}\n# {song['k']} | {song['c']} | {song['r']} | {song['l']}")
        for heading, verse, words in made:
            print(f"[{heading}{' ' + str(verse) if verse else ''}] {' '.join(words)}")
