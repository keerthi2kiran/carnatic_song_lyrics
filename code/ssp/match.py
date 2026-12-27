"""Find the song pages that SSP compositions belong to.

    python -B code/ssp/match.py > report.txt

Compares each composition's name and opening sahitya with the songs of the
same composer, and its raga. Prints the best candidates; the ones accepted
by hand are kept in code/ssp/matches.json, which static.py reads.
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

# Words in the SSP composer's name, and the composer's name in the database.
COMPOSERS = [("muttusvāmi", "Muthuswami Dikshitar"), ("tyāgayya", "Tyagaraja"), ("śyāmā", "Shyama Shastri"),
             ("purandara", "Purandara Dasa"), ("rāmadāsar", "Bhadrachala Ramadasu"),
             ("svātittirunāḷ", "Swati Tirunal"), ("pallavi gōpālayyar", "Pallavi Gopala Iyer"),
             ("ponnay", "Ponnaiah Pillai"), ("ponnai", "Ponnaiah Pillai"),
             # Prathamabhyasa Pustakamu's spellings.
             ("tyāgarāja", "Tyagaraja"), ("śyāma śāstri", "Shyama Shastri"), ("purandardāsa", "Purandara Dasa"),
             ("rāmadāsa", "Bhadrachala Ramadasu"), ("kṣētrajña", "Kshetrayya"),
             ("kṣētray", "Kshetrayya"), ("vīṇa kuppayyar", "Venai Kuppaiyer"),
             ("subbarāma", "Subbarama Dikshitar")]


def composer_of(name):
    name = name.lower()
    return next((db for key, db in COMPOSERS if key in name), None)


def skeleton(text):
    """Letters only, with the differences of spelling schemes folded away."""
    text = unicodedata.normalize("NFD", text or "")
    text = "".join(c for c in text if c.isalpha()).lower().replace("ı", "i")
    for a, b in [("sh", "s"), ("ch", "c"), ("w", "v"), ("ee", "i"), ("oo", "u"), ("aa", "a"), ("ii", "i"),
                 ("uu", "u"), ("x", "ks"), ("z", "l"), ("q", "k")]:
        text = text.replace(a, b)
    text = re.sub(r"[mnṅñ]", "n", text)
    text = text.replace("h", "")
    return re.sub(r"(.)\1+", r"\1", text)


def first_words(value, n=40):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return skeleton(value)[:n]


def score(a, b):
    if not a or not b:
        return 0
    return difflib.SequenceMatcher(None, a, b).ratio()


def candidates(ssp, songs):
    composer = composer_of(ssp["composer"])
    pool = [s for s in songs if s["composer"] == composer] if composer else songs
    title = skeleton(ssp["title"])
    raga = skeleton(ssp["raga"])
    out = []
    for s in pool:
        name = skeleton(s["Name"]) or skeleton(s["title"])
        opening = first_words(s["Pallavi"], len(title) + 2)
        t = max(score(title, name[:len(title) + 3]), score(title, opening))
        r = score(raga, skeleton(s["raga"]))
        out.append((round(t + 0.25 * r, 3), round(t, 2), round(r, 2), s))
    out.sort(key=lambda x: -x[0])
    return out[:3]


def accepted(best, known_composer):
    if not best:
        return False
    total, t, r, _ = best[0]
    if known_composer:
        return (t >= 0.9 and r >= 0.5) or t >= 0.97
    return t >= 0.95 and r >= 0.7


def raga_of(d):
    if d["id"].startswith("P") or d["source"]["book"] == "A":
        return d["raga"]
    if d.get("janya") and d["id"].split(".")[1] != "0":
        return d["janya"][1].split("—")[-1].strip()
    return (d.get("mela") or [0, ""])[1]


def main():
    import static
    sys.stdout.reconfigure(encoding="utf-8")
    songs = [s for s in static.load_songs() if "added" not in s]
    keep = json.loads((HERE / "matches.json").read_text(encoding="utf-8")) if (HERE / "matches.json").exists() else {}
    fixed = keep.get("by_hand", {})
    found = {}
    paths = [p for p in (HERE / "data").glob("*.json") if not p.stem.startswith(("MRM", "BMK"))]
    for path in sorted(paths, key=lambda p: [p.stem[0] == "P"] + [int(x) for x in re.findall(r"\d+", p.stem)]):
        d = json.loads(path.read_text(encoding="utf-8"))
        d["raga"] = raga_of(d)
        best = candidates(d, songs) if d["title"] else []
        ok = accepted(best, composer_of(d["composer"]))
        if ok:
            found[d["id"]] = best[0][3]["file"]
        mark = "OK " if ok else ("?  " if best and best[0][1] >= 0.75 else "   ")
        line = " | ".join(f'{c[1]}/{c[2]} {c[3]["file"]} ({c[3]["raga"]})' for c in best[:2])
        print(f'{mark}{d["id"]:9} {d["title"][:28]:28} {d["raga"][:16]:16} {d["composer"][:16]:16} {line}')
    found.update({k: v for k, v in fixed.items() if v})
    for k, v in fixed.items():
        if not v:
            found.pop(k, None)
    out = {"_help": "SSP composition id -> song page it is shown on. 'by_hand' overrides the automatic "
                    "matches (null: no page). Made by match.py.", "by_hand": fixed,
           "matches": dict(sorted(found.items(), key=lambda kv: [kv[0][0] == "P"] + [int(x) for x in re.findall(r"\d+", kv[0])]))}
    (HERE / "matches.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(found), "matched")


if __name__ == "__main__":
    main()
