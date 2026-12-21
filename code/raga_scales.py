"""Arohanam and avarohanam for the site's ragas, written to code/ragas.json.

    python -B code/raga_scales.py <download-folder>

Downloads (once, into the folder) karnatik.com's raga lists and Wikipedia's
Melakarta and List_of_Janya_ragas pages, and looks up every raga the site
uses (docs/static/songs.json, so build the site first). karnatik.com is
used first, Wikipedia second. BY_HAND gives the lookup name where the
site's spelling is too far from both. Ragas found in neither are listed
at the end; ragamalikas have no scale.
"""
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

CODE = Path(__file__).resolve().parent
LETTERS = "abcdeghijklmnoprstuvwy"
AGENT = {"User-Agent": "carnatic-lyrics-site-builder/1.0"}
# Site spelling -> the name to look up (karnatik.com's or Wikipedia's).
BY_HAND = {
    "Bhauli": "bowLi", "Bouli": "bowLi", "Bauli": "bowLi", "Husani": "husEni", "Kuranji": "kurinji",
    "Erukalakambhoji": "yadukula kAmbhOji", "Gauri Velavali": "gowri manOhari", "Janjooti": "Jhunjhuti",
    "Senchuruti": "Senchurutti", "Kalgada": "Kalagada", "Gaulipantu - Gaudipantu": "gowLipantu",
    "Kannada-raga": "kAnaDA", "Nata": "nATTai", "Naata": "nATTai", "Nata Kuranji": "nATTai kurinji",
    "Janjooti": "jhinjoTi", "Desiya Thodi": "dEshyatODi", "Malavagaula": "mAyamALava gowLa",
    # Spellings checked by hand (21 December 2026), so these names are used to
    # find sources. Left out as not certain: Nada Ramakriya, Purikalyani, Tarangini.
    "Amrta Vahini": "amritavAhini", "Amrta Varshini": "amritavarshini", "Amrutavarshini": "amritavarshini",
    "Bhogacchaya Nata": "Bhogachāyā Nāttai", "Brndavani": "brindAvani", "Chaya Nata": "cAyanATTai",
    "Chenchu Kambhoji": "shencukAmbhOji", "Darubaru": "darbAr", "Devamrta Varshini": "dEvAmrutavarshani",
    "Gambhira Nata": "gambhIranATTai", "Gujjari": "gurjari", "Kadanakutuhalam": "katanakutUhalam",
    "Kasiramakriyai": "Kāshirāmakriyā", "Kedaramgaula": "kEdAra gowLa", "Madhayamavati": "madyamAvati",
    "Nata Narayani": "nATTai nArAyaNi", "Natakurinji": "nATTai kurinji", "Phenadyti": "Phenadhyuti",
    "Punnagara Varali": "punnAgavarALi", "Ragapanjaram": "rAgapanjaramu", "Saila Desakshi": "Shailadeshākshhi",
    "Salangabhairavi": "sAlagabhairavi", "Toyaveagavahini": "Toyavegavāhini",
    "Surati": "shuruTTi", "Surat": "shuruTTi", "Nagasvarali": "nAgaswarAvaLi",
}
# Loose matches that are wrong (checked by hand): leave these out.
NOT_THE_SAME = {"Vanali"}
# karnatik.com's other names for a raga are used only for these. The rest are
# mostly Dikshitar's names for a mela, whose own raga has a different scale.
SAME_RAGA = {"Kama Vardhani", "Kama Vardhini", "Kamavardhani"}


def fetch(url, path):
    if not path.exists():
        request = urllib.request.Request(url, headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
        time.sleep(1)
    return path.read_text(encoding="utf-8", errors="replace")


def fold(name, strip=True):
    """'Mayamalava Gaula', 'mAyamALava gowLa' -> one key. With strip, a long
    name also loses its last vowel (kalyANi / Kalyani); lookup() tries the
    whole name first, so Bhairavi is not taken for bhairavam."""
    s = unicodedata.normalize("NFD", name)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z]", "", s)
    for a, b in [("ow", "au"), ("ou", "au"), ("sh", "s"), ("zh", "l"), ("ch", "c"), ("w", "v"), ("ee", "i"),
                 ("oo", "u"), ("aa", "a"), ("th", "t"), ("dh", "d"), ("bh", "b"), ("kh", "k"), ("gh", "g"),
                 ("ph", "p"), ("jh", "j"), ("z", "s"), ("gaud", "gaul")]:
        s = s.replace(a, b)
    s = re.sub(r"(.)\1+", r"\1", s).replace("y", "")
    s = re.sub(r"(ragam|raga|am|m)$", "", s) or s
    if strip and len(s) >= 5:       # kalyANi / Kalyani, but not Sri
        s = re.sub(r"[aieu]$", "", s)
    return s


def karnatik(folder):
    """Two tables: by main name, and by the other names given in brackets
    (often Dikshitar's name for a mela, whose own scale may differ)."""
    out, aliases = {}, {}
    for letter in LETTERS:
        page = fetch(f"https://www.karnatik.com/ragas{letter}.shtml", folder / f"ragas{letter}.html")
        for part in page.split('<a name="')[1:]:
            m = re.match(r'[^"]+">\s*([^<]+?)\s*<p>', part)
            body = part[:3000]
            a = re.search(r"\bAa?:\s*([^<]+)<br>", body)
            av = re.search(r"\bAv:\s*([^<]+)<br>", body)
            if not (m and a and av):
                continue
            names = [m.group(1)]
            aka = re.match(r"(.+?)\s*\((.*)\)$", m.group(1))
            if aka:
                names = [aka.group(1)] + [n.strip() for n in aka.group(2).split(",")]
            entry = {"name": names[0], "a": a.group(1).split(), "av": av.group(1).split(), "source": "karnatik.com"}
            out.setdefault(fold(names[0]), entry)
            out.setdefault("=" + fold(names[0], False), entry)
            for n in names[1:]:
                aliases.setdefault(fold(n), entry)
                aliases.setdefault("=" + fold(n, False), entry)
    return out, aliases


def wikipedia(folder):
    out = {}
    swaras = lambda text: [s.strip().replace("'", "") for s in text.split("|")[1:] if not s.strip().startswith("abbr")]
    mela = fetch("https://en.wikipedia.org/w/index.php?title=Melakarta&action=raw", folder / "Melakarta.wiki")
    for name, scale in re.findall(r"\|\|?\d+\s*\|\|''\[\[(?:[^|\]]*\|)?([^\]]+)\]\]''\s*\n\|\{\{svaraC([^}]*)\}\}", mela):
        notes = swaras(scale)
        notes[-1] = "S"
        entry = {"name": name, "a": notes, "av": notes[::-1], "source": "Wikipedia"}
        out.setdefault(fold(name), entry)
        out.setdefault("=" + fold(name, False), entry)
    janya = fetch("https://en.wikipedia.org/w/index.php?title=List_of_Janya_ragas&action=raw",
                  folder / "List_of_Janya_ragas.wiki")
    for name, a, av in re.findall(r"\|'{2,3}(?:\[\[(?:[^|\]]*\|)?)?([^'\]]+)(?:\]\])?'{2,3}\s*\|\|\s*\{\{svaraC([^}]*)\}\}"
                                  r"\s*\|\|\s*\{\{svaraC([^}]*)\}\}", janya):
        entry = {"name": name, "a": swaras(a), "av": swaras(av), "source": "Wikipedia"}
        out.setdefault(fold(name), entry)
        out.setdefault("=" + fold(name, False), entry)
    return out


PITCH = {"S": 0, "R1": 1, "R2": 2, "G1": 2, "R3": 3, "G2": 3, "G3": 4, "M1": 5, "M2": 6, "P": 7,
         "D1": 8, "D2": 9, "N1": 9, "D3": 10, "N2": 10, "N3": 11, "R": 2, "G": 4, "M": 5, "D": 9, "N": 11}


def with_octaves(notes, descending):
    """The sources mark no octaves ("S N3 S R2..." for Kurinji). Each note
    takes the octave nearest the note before it; the first is placed from
    the scale's direction. Upper notes get ', lower ones ,."""
    notes = [n.strip(".'") for n in notes]
    notes = [n for n in notes if n.split("/")[0] in PITCH]
    if not notes:
        return []
    pitch = lambda n: PITCH[n.split("/")[0]]
    has_sa = "S" in notes[1:]
    first = pitch(notes[0])
    if descending:
        # An avarohanam that starts on sa starts on the upper sa, even where it
        # does not come back to sa (Begada's ends on R2).
        octave = 1 if notes[0] == "S" or (first <= 4 and has_sa) else 0
    else:
        octave = -1 if notes[0] != "S" and first >= 7 and has_sa else 0
    out, previous = [], first + 12 * octave
    for i, n in enumerate(notes):
        if i:
            here = min((pitch(n) + 12 * o for o in (octave - 1, octave, octave + 1)),
                       key=lambda v: (abs(v - previous), v != pitch(n) + 12 * octave))
            octave, previous = (here - pitch(n)) // 12, here
        out.append(n + ("'" * octave if octave > 0 else "," * -octave))
    return out


def lookup(name, tables, fuzzy, any_name=False):
    if name in NOT_THE_SAME:
        return None
    usable = tables if any_name or name in SAME_RAGA else tables[:2]
    for key in ("=" + fold(name, False), fold(name)):     # the whole name first
        for table in usable:
            if key in table:
                return table[key]
    key = fold(name)
    for table in tables[:2]:
        close = difflib.get_close_matches(key, [k for k in table if not k.startswith("=")], n=1, cutoff=0.88)
        if close:
            fuzzy.append(f"{name} -> {table[close[0]]['name']} ({table[close[0]]['source']})")
            return table[close[0]]
    return None


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    main_names, aliases = karnatik(folder)
    tables = [main_names, wikipedia(folder), aliases]
    songs = json.loads((CODE.parent / "docs" / "static" / "songs.json").read_text(encoding="utf-8"))
    ragas = Counter(s["r"] for s in songs if s["r"])
    found, missing, fuzzy, renamed = {}, [], [], []
    for raga, n in ragas.most_common():
        # "Malavi - Saveri": the raga named in the source, and the one it is sung in now.
        parts = [p.strip() for p in re.split(r"\s+-\s+|\s*/\s*|\(|\)", raga) if p.strip()]
        if raga in BY_HAND:
            parts = [BY_HAND[raga]]
        elif lookup(raga, tables, []) is not None and len(parts) > 1 and fold(raga) in [fold(p) for p in parts[:1]]:
            parts = [raga]
        entries = []
        for part in parts:
            if "ragamalika" in part.lower() or part.lower() in ("nottuswara",):
                continue
            before = len(fuzzy)
            hit = lookup(BY_HAND[part], tables, fuzzy, True) if part in BY_HAND else lookup(part, tables, fuzzy)
            # A loose (fuzzy) match may be another raga: its name is not used to find sources.
            entries.append({"raga": part, "as": hit["name"] if hit else part, "same_name": len(fuzzy) == before})
            if hit and difflib.SequenceMatcher(None, fold(part), fold(hit["name"])).ratio() < 0.75:
                renamed.append(f"{part} -> {hit['name']} ({hit['source']})")
        if entries:
            found[raga] = entries
    # The scale itself: only what two or more sources agree on (code/check_scales.py).
    from check_scales import confirm
    confirmed, held, report = confirm(found, folder)
    for raga, entries in confirmed.items():     # "Syamalam - Syamalangi": one scale, once
        confirmed[raga] = [e for i, e in enumerate(entries)
                           if all((e.get("a"), e.get("av"), e.get("ssp")) != (f.get("a"), f.get("av"), f.get("ssp"))
                                  for f in entries[:i])]
    data = {"_help": "Arohanam (a) and avarohanam (av) for each raga name used on the site, from "
                     "code/raga_scales.py and code/check_scales.py: only where two or more sources "
                     "(karnatik.com, Wikipedia's list and article, ragasurabhi.com) give the same notes; "
                     "'sources' names them. Where the site gives two ragas ('Malavi - Saveri') each has a "
                     "scale. S' is the upper sa, N2, a lower ni. 'held': names with no agreed scale yet.",
            "ragas": dict(sorted(confirmed.items())), "held": dict(sorted(held.items()))}
    (CODE / "ragas.json").write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    (CODE / "scale_check.txt").write_text(
        "What the sources give for each raga name on the site: made by code/raga_scales.py.\n"
        "ok: two or more agree (shown); hand: code/ragas_checked.json; HELD: not shown until checked.\n\n"
        + "\n".join(report) + "\n", encoding="utf-8")
    shown = sum(1 for r in ragas if r in confirmed)
    print(f"{len(ragas)} raga names on the site: {shown} with an agreed scale, "
          f"{sum(1 for r in ragas if r not in confirmed)} without "
          f"({sum(n for r, n in ragas.items() if r not in confirmed)} songs)")
    print(f"Report: {CODE / 'scale_check.txt'}")
    print("Matched loosely (their names not used):", *sorted(set(fuzzy)), sep="\n  ")
    print("Found under another name:", *sorted(set(renamed)), sep="\n  ")


if __name__ == "__main__":
    main()
