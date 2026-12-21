"""Keep only the arohanam/avarohanam that two or more sources agree on.

    python -B code/raga_scales.py <download folder>     (calls confirm() here)

For each raga name on the site (as code/raga_scales.py reads it) it collects:
  1. karnatik.com, Wikipedia's List of Janya ragas and ragasurabhi.com (133
     well-known ragas), each looked up by the whole name and the other names
     the source gives;
  2. Wikipedia's article on the raga (fetched into the download folder).
A scale is shown only where at least two of these give exactly the same notes,
and no other scale has as many; the rest are held back until checked by hand.
The report (code/scale_check.txt) lists every raga, which
sources agree, which differ, and notes outside the parent mela.
"""
import difflib
import json
import re
import sys
import unicodedata
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from raga_scales import AGENT, CODE, fetch  # noqa: E402

CHECKED = CODE / "ragas_checked.json"

RG = [("R1", "G1"), ("R1", "G2"), ("R1", "G3"), ("R2", "G2"), ("R2", "G3"), ("R3", "G3")]
DN = [("D1", "N1"), ("D1", "N2"), ("D1", "N3"), ("D2", "N2"), ("D2", "N3"), ("D3", "N3")]


def mela_notes(n):
    """The seven notes of melakarta n (1-72)."""
    r, g = RG[(n - 1) % 36 // 6]
    d, ni = DN[(n - 1) % 6]
    return {"S", r, g, "M1" if n <= 36 else "M2", "P", d, ni}


def key(name):
    """The whole name, folded: no vowel is dropped."""
    s = unicodedata.normalize("NFD", name)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[^a-z]", "", s)
    for a, b in [("ow", "au"), ("ou", "au"), ("sh", "s"), ("zh", "l"), ("ch", "c"), ("w", "v"), ("ee", "i"),
                 ("oo", "u"), ("aa", "a"), ("th", "t"), ("dh", "d"), ("bh", "b"), ("kh", "k"), ("gh", "g"),
                 ("ph", "p"), ("jh", "j"), ("z", "s"), ("gaud", "gaul")]:
        s = s.replace(a, b)
    s = re.sub(r"(.)\1+", r"\1", s).replace("y", "")
    s = re.sub(r"ai$", "a", s)          # Tamil spellings: "gowlai", "nattai"
    return re.sub(r"(ragam|raga|am|m)$", "", s) or s


def notes(text):
    return [n.strip().rstrip("'").replace("’", "") for n in re.split(r"[\s|]+", text) if n.strip()]


def same(x, y):
    return [n.rstrip("'") for n in x] == [n.rstrip("'") for n in y]


def karnatik(folder):
    """{key: [entry]} with every name karnatik.com gives a raga, anchors included."""
    out = {}
    for path in sorted(folder.glob("ragas?.html")):
        page = path.read_text(encoding="utf-8", errors="replace")
        anchors = []
        for part in re.split(r'(?=<a name=")', page):
            m = re.match(r'<a name="([^"]+)">\s*([^<]*?)\s*(?:<p>|$)', part)
            if not m:
                continue
            anchors.append(m.group(1))
            if not m.group(2):
                continue                  # only an anchor: more names for the next entry
            title = m.group(2)
            body = part[:3000]
            a = re.search(r"\bAa?:\s*([^<]+)<br>", body)
            av = re.search(r"\bAv:\s*([^<]+)<br>", body)
            mela = re.search(r"<ul>\s*(\d+)\s[^<]*?(janya|m[eE]la)", body)
            aka = re.match(r"(.+?)\s*\((.*)\)$", title)
            main_name = aka.group(1) if aka else title
            # The anchors are spellings of the name; the names in brackets are
            # often Dikshitar's name for a whole mela, a different raga: left out.
            names = {main_name} | {n for n in anchors
                                   if difflib.SequenceMatcher(None, key(n), key(main_name)).ratio() >= 0.75}
            anchors = []
            entry = {"name": title, "a": notes(a.group(1)) if a else None, "av": notes(av.group(1)) if av else None,
                     "mela": int(mela.group(1)) if mela else None, "is_mela": bool(mela and mela.group(2) != "janya")}
            for n in names:
                out.setdefault(key(n), []).append(entry)
    return out


def wikipedia(folder):
    """{key: [entry]} from the List of Janya ragas, with the mela each sits under."""
    text = (folder / "List_of_Janya_ragas.wiki").read_text(encoding="utf-8")
    text = text.split("==Other janyas==")[0]
    out, mela = {}, None
    for row in text.split("\n|-"):
        cells = re.findall(r"\{\{svaraC([^}]*)\}\}", row)
        head = re.search(r"\|\s*'{2,3}(.+?)'{2,3}", row)
        if not head:
            continue
        name = head.group(1)
        number = re.match(r"\s*(\d+)\s", re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", name))
        if number:
            mela = int(number.group(1))
        link = re.search(r"\[\[([^|\]]+)", name)
        shown = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", name)
        shown = re.sub(r"^\d+\s+|\(.*?\)", "", shown).strip()
        swaras = lambda c: [s.strip().rstrip("'") for s in c.split("|")[1:] if s.strip() and not s.strip().startswith(("abbr", "foot"))]
        entry = {"name": shown, "article": link.group(1) if link else None, "mela": mela, "is_mela": bool(number),
                 "a": swaras(cells[0]) if len(cells) >= 2 else None, "av": swaras(cells[1]) if len(cells) >= 2 else None,
                 "more": len(cells) > 2}
        out.setdefault(key(shown), []).append(entry)
    return out


def surabhi(folder):
    """{key: [entry]} from ragasurabhi.com, one page per raga."""
    base = "https://www.ragasurabhi.com"
    index = fetch(base + "/carnatic-music/ragas.html", folder / "surabhi_index.html")
    out = {}
    for link in sorted(set(re.findall(r'href="(/carnatic-music/raga/raga--[^"]+\.html)"', index))):
        page = fetch(base + link, folder / ("surabhi_" + link.rsplit("/", 1)[1]))
        text = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).replace("&nbsp;", " ")
        name = re.search(r"\bRaga ([^|]+?) Janyam| Raga ([^|]+?) (?:\d+)\w* Melakartha", text)
        title = re.search(r"Raga (.+?) - Raga Surabhi", text)
        a = re.search(r"Arohanam:\s*([SRGMPDN123 ]+)", text)       # up to the next word
        av = re.search(r"Avarohanam:\s*([SRGMPDN123 ]+)", text)
        mela = re.search(r"Janyam of (\d+)", text) or re.search(r"\b(\d+)(?:st|nd|rd|th) Melakart", text)
        alias = re.search(r"Alias:\s*(.*?)\s*Posted:", text)
        if not (title and a and av):
            continue
        names = {title.group(1)} | ({n.strip() for n in re.split(r"[,/]", alias.group(1)) if n.strip()} if alias else set())
        entry = {"name": title.group(1), "a": notes(a.group(1)), "av": notes(av.group(1)),
                 "mela": int(mela.group(1)) if mela else None, "is_mela": "Janyam" not in text[:2000]}
        for n in names:
            out.setdefault(key(n), []).append(entry)
    return out


def article(folder, title):
    """Arohanam and avarohanam from the infobox of a Wikipedia article, or None."""
    safe = re.sub(r"[^\w]+", "_", title)
    url = "https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": title, "action": "raw", "redirect": "yes"})
    try:
        text = fetch(url, folder / f"article_{safe}.wiki")
    except Exception:
        return None
    redirect = re.match(r"#REDIRECT\s*\[\[([^\]|#]+)", text, re.I)
    if redirect:
        return article(folder, redirect.group(1))
    a = re.search(r"\|\s*arohanam\s*=\s*([^\n]*)", text)
    av = re.search(r"\|\s*avarohanam\s*=\s*([^\n]*)", text)
    if not (a and av):
        return None

    def swaras(cell):
        """{{svaraC|S|R2|...}} or plain "S R2 M1 P N2 S"."""
        m = re.search(r"\{\{svaraC([^}]*)\}\}", cell)
        found = ([s.strip().rstrip("'") for s in m.group(1).split("|")[1:] if s.strip() and "=" not in s] if m
                 else re.findall(r"\b[SRGMPDN][123]?\b", re.sub(r"<[^>]*>.*?</[^>]*>|<[^>]*>", " ", cell)))
        return found if len(found) >= 3 and all(re.fullmatch(r"[SRGMPDN][123]?", n) for n in found) else None
    if not (swaras(a.group(1)) and swaras(av.group(1))):
        return None
    return {"name": title, "a": swaras(a.group(1)), "av": swaras(av.group(1)), "mela": None}


def plain(scale):
    return tuple(n.strip("',.") for n in scale)


def confirm(found, folder):
    """found: {site raga: [{"raga": part, "as": name, ...}]} from raga_scales.py.
    Returns (confirmed, held, report): a scale is kept only where two or more
    sources give exactly the same notes, and then it is theirs, with the names
    of the sources that agree."""
    from raga_scales import with_octaves
    kt, wk, rs = karnatik(folder), wikipedia(folder), surabhi(folder)
    # Scales checked by hand win over the sources, for that exact site name only.
    by_hand = json.loads(CHECKED.read_text(encoding="utf-8"))["ragas"] if CHECKED.exists() else {}
    confirmed, held, report, done = {}, {}, [], {}
    for site_raga, entries in sorted(found.items()):
        for e in entries:
            part = e["raga"]
            # A scale checked by hand is for that raga name exactly as the site writes it,
            # and nothing else: not for the same raga inside a combined name ("Desakshi - Kanada").
            # "hold": parts of a combined name that are a different raga from the one
            # of the same name, so no scale is shown for them (checked by hand).
            if part in by_hand.get(site_raga, {}).get("hold", []):
                held.setdefault(site_raga, []).append(part)
                report.append(f"hand  {site_raga}: {part} held (a different raga)")
                continue
            # "one_raga": the parts of a combined name are spellings of one raga
            # ("Dhavalangam - Dhavalangi"), so its scale is for the whole name, once.
            whole = by_hand.get(site_raga, {}).get("one_raga")
            h = by_hand.get(site_raga) if len(entries) == 1 or whole else None
            if h and whole and site_raga in confirmed:
                continue
            if h and not h.get("hold"):
                given = ({"ssp": h["ssp"]} if h.get("ssp") else
                         {"a": with_octaves(notes(h["a"]), False), "av": with_octaves(notes(h["av"]), True)})
                confirmed.setdefault(site_raga, []).append(
                    {"raga": site_raga if whole else part, **given,
                     "sources": [f"checked by hand: {h['by']}, {h['on']}"]})
                report.append(f"hand  {site_raga}" + (f": SSP {h['ssp']}" if h.get("ssp") else ""))
                continue
            if part not in done:
                names = {key(part)} | ({key(e["as"])} if e.get("same_name", True) else set())
                votes = {}
                def vote(source, x):
                    if x and x.get("a") and x.get("av"):
                        votes.setdefault((plain(x["a"]), plain(x["av"])), {}).setdefault(source, x)
                for n in names:
                    for x in kt.get(n, []):
                        vote("karnatik.com", x)
                    for x in wk.get(n, []):
                        vote("Wikipedia (list of janya ragas)", x)
                    for x in rs.get(n, []):
                        vote("ragasurabhi.com", x)
                titles = [x["article"] for n in names for x in wk.get(n, []) if x.get("article")]
                for t in titles + [f"{part} (raga)", part, f"{e['as']} (raga)", e["as"]]:
                    art = article(folder, t)
                    if art and (key(art["name"]) in names or t in titles):
                        vote("Wikipedia (article " + art["name"] + ")", art)
                        break
                ranked = sorted(votes.items(), key=lambda kv: -len(kv[1]))
                best = ranked[0] if ranked else None
                ok = best and len(best[1]) >= 2 and (len(ranked) == 1 or len(ranked[1][1]) < len(best[1]))
                tie = ""
                if best and len(best[1]) >= 2 and not ok:
                    # Equal votes for versions that use the same notes and differ only in
                    # vakra phrasing: both are right, and the raga's Wikipedia article decides.
                    level = [kv for kv in ranked if len(kv[1]) == len(best[1])]
                    note_sets = {(frozenset(sc[0]), frozenset(sc[1])) for sc, _ in level}
                    with_article = [kv for kv in level if any(v.startswith("Wikipedia (article") for v in kv[1])]
                    if len(note_sets) == 1 and len(with_article) == 1:
                        best, ok, tie = with_article[0], True, "  (equal votes, same notes: the article's version)"
                lines = [f"   {len(v)}: {' '.join(sc[0])} / {' '.join(sc[1])}  <- {', '.join(sorted(v))}"
                         for sc, v in ranked]
                if ok:
                    (a, av), voters = best
                    melas = {x["mela"] for x in voters.values() if x.get("mela")}
                    outside = sorted({n for m in melas for n in set(a + av) - mela_notes(m)})
                    note = f"   notes outside mela {sorted(melas)}: {' '.join(outside)}" if outside else None
                    done[part] = {"a": with_octaves(list(a), False), "av": with_octaves(list(av), True),
                                  "sources": sorted(voters)}
                    report.append(f"ok    {part}" + (tie or ("" if len(ranked) == 1 else "  (some sources differ)")))
                    if len(ranked) > 1 or note:
                        report.extend(lines + ([note] if note else []))
                else:
                    done[part] = None
                    report.append(f"HELD  {part}: " + ("no two sources agree" if ranked else "no source has it"))
                    report.extend(lines)
            if done[part]:
                confirmed.setdefault(site_raga, []).append({"raga": part, **done[part]})
            else:
                held.setdefault(site_raga, []).append(part)
    return confirmed, held, report


def main(argv):
    """Run code/raga_scales.py, which uses confirm()."""
    import raga_scales
    sys.argv = [sys.argv[0]] + argv[1:]
    raga_scales.main()


if __name__ == "__main__":
    main(sys.argv)
