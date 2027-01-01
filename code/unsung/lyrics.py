"""Lyrics put together from the notation (lyrics*.txt), for songs that have none.

static.py puts them on the pages. Run as a program, it compares every line with
what is under the swaras and shows whatever was added, lost or altered:
    python code/unsung/lyrics.py [lyrics-3.txt ...]
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from shataka.site import iast  # noqa: E402

EDITED = HERE / "edited.json"     # {page: {column: text}}, corrected in the editor
COLUMNS = {"P": "Pallavi", "A": "Anupallavi", "C": "Charanam"}
NOTE = {"note_kn": "ಈ ಸಾಹಿತ್ಯವನ್ನು ಸ್ವರಲಿಪಿಯಿಂದ ಜೋಡಿಸಲಾಗಿದೆ; ಪದಗಳ ವಿಂಗಡಣೆಯನ್ನು ಇನ್ನೂ ಪರಿಶೀಲಿಸಬೇಕು.",
        "note": "These lyrics were put together from the notation; the word divisions are still to be checked."}



def load(files=None):
    """{page: {"columns": {"Pallavi": text, ...}, "spelling": bool}}"""
    out, song, column = {}, None, None
    paths = [HERE / f for f in files] if files else sorted(HERE.glob("lyrics*.txt"))
    for line in "\n".join(p.read_text(encoding="utf-8") for p in paths).splitlines():
        if line.startswith("#"):
            continue
        if line.startswith("= "):
            name, *flags = line[2:].split()
            if name in out:
                raise SystemExit(f"unsung/lyrics*.txt: {name} is there twice")
            song = out[name] = {"columns": {}, "spelling": "spelling" in flags, "book": "book" in flags}
        elif re.fullmatch(r"\[[PAC]\]", line):
            column = COLUMNS[line[1]]
            song["columns"][column] = ""
        elif song and (line or song["columns"]):
            song["columns"][column] += line + "\n"
    for song in out.values():
        song["columns"] = {c: t.strip() for c, t in song["columns"].items()}
    return out


def edited():
    return json.loads(EDITED.read_text(encoding="utf-8")) if EDITED.exists() else {}


def save_edited(song, stored):
    """Keep a song corrected in the editor; returns its new columns."""
    columns = {}
    for c in COLUMNS.values():
        kn = stored.get(c + "_kannada", song.get(c + "_kannada") or "")
        columns[c + "_kannada"] = kn
        # The transliteration follows the Kannada unless it was corrected too.
        columns[c] = stored.get(c) or ("<br>".join(iast(kn.replace("<br>", "\n")).split("\n"))
                                       if c + "_kannada" in stored else song.get(c) or "")
    every = edited()
    every[song["file"][:-5]] = columns
    EDITED.write_bytes((json.dumps(every, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    return columns


def attach(by_file):
    corrected = edited()
    for name, entry in load().items():
        song = by_file.get(name + ".html")
        if not song:
            raise SystemExit(f"unsung/lyrics*.txt: there is no page called {name}")
        if any(song.get(c + s) for c in COLUMNS.values() for s in ("", "_kannada")):
            continue                      # lyrics typed since then come first
        song["from_notation"] = {"note_kn": "", "note": ""} if entry["book"] else NOTE
        if name in corrected:
            song.update(corrected[name])
            continue
        for column, text in entry["columns"].items():
            song[column + "_kannada"] = text.replace("\n", "<br>")
            song[column] = iast(text).replace("\n", "<br>")


def check(files=None):
    from difflib import SequenceMatcher
    from sung import HELD, NOT_SUNG, bare
    from unsung.draft import DOCS, parts
    units = lambda text: re.findall("[ಅ-ಔಕ-ಹೞಱ](?:್[ಕ-ಹೞಱ])*[ಾ-ೌ]?್?[ಂಃ]?", text)
    for name, entry in load(files).items():
        page = (DOCS / (name + ".html")).read_text(encoding="utf-8")
        there = "".join("".join(c for r in rows for c in r) + " " for _, p in parts(page) for _, rows in sorted(p.items()))
        have = units(bare(HELD.sub("", NOT_SUNG.sub("", there))))
        text = re.sub(r"\([^)]*\)", "", "\n".join(entry["columns"].values()))
        mine = units(bare(HELD.sub("", NOT_SUNG.sub("", text))))
        notes, repeats = [], 0
        for op, a, b, c, d in SequenceMatcher(None, mine, have, False).get_opcodes():
            ours, theirs = "".join(mine[a:b]), "".join(have[c:d])
            if op == "insert" and theirs in "".join(mine) + " " + "".join(mine):
                repeats += d - c          # a sangati or the return to the pallavi
            elif op != "equal":
                notes.append(f"{ours or '–'} : {theirs or '–'}")
        if not entry["spelling"]:         # the vowels as long as they are sung
            plain = HELD.sub("", NOT_SUNG.sub("", there))
            words = [HELD.sub("", NOT_SUNG.sub("", w)) for w in text.split()]
            notes += [f"{w} is not there letter for letter" for w in words if w not in plain and HELD.sub("", w[-1:] + w) not in plain]
        print(f"{name}: {len(mine)} syllables, {repeats} repeated ones left out"
              + (", spelt as usual" if entry["spelling"] else "") + (f"; differs (lyrics : notation): {', '.join(notes)}" if notes else "; same"))


if __name__ == "__main__":
    check(sys.argv[1:])
