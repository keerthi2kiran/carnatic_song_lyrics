"""Letter combinations (ಒತ್ತಕ್ಷರ) under the swaras that no written lyrics have.

    python code/clusters.py          (after static.py)
A combination listed here is not always wrong: jathis (ಜ್ಗ, ಡ್ಗು) and Tamil have
their own. But ಬ್ಫ್ತೋ and swaras read as sahitya (ಗ್ಮ್ಪ್) show up at once.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from unsung.lyrics import load

DOCS = Path(__file__).resolve().parent.parent / "docs"
CLUSTER = re.compile("[ಕ-ಹೞಱ](?:್[ಕ-ಹೞಱ])+")
CELL = re.compile(r"(?<=[bin]>)<i(?: [^>]*)?>([^<]*)</i>")


def find():
    """{combination: {(page, syllable), ...}}, the ones no lyrics have."""
    songs = json.loads((DOCS / "static" / "songs.json").read_text(encoding="utf-8"))
    lyrics = json.loads((DOCS / "static" / "lyrics.json").read_text(encoding="utf-8"))
    from_notation = {name + ".html" for name in load()}
    known, sung = Counter(), defaultdict(set)
    for song, texts in zip(songs, lyrics):
        if song["f"] not in from_notation:
            known.update(CLUSTER.findall(texts[1]))
        if song.get("n"):
            for word in CELL.findall((DOCS / song["f"]).read_text(encoding="utf-8")):
                for cluster in CLUSTER.findall(word):
                    sung[cluster].add((song["f"][:-5], word))
    return {c: where for c, where in sung.items() if c not in known}


if __name__ == "__main__":
    found = find()
    for cluster, where in sorted(found.items(), key=lambda x: (-len(x[0]), x[0])):
        print(cluster, "; ".join(f"{page}: {word}" for page, word in sorted(where)))
    print(len(found), "combinations in", len({page for where in found.values() for page, _ in where}), "songs")
