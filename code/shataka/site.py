"""Purandara Dasara Kriti Shataka on the site: the notation section and the
book's own lyrics on a song page, pages for the songs the collection does not
have, and shataka.html, the list of all 100.

Used by static.py. Reads data/<n>.json and matches.json (song number -> the
page it belongs to; the songs not named there get a page of their own).
"""
import html
import json
import re
import unicodedata
from pathlib import Path

from . import shataka as book

HERE = Path(__file__).resolve().parent
INDEX = "shataka.html"
BOOK_KN = "ಪುರಂದರದಾಸರ ಕೃತಿ ಶತಕ"
BOOK_EN = "Purandara Dasara Kriti Shataka"
AUTHOR_KN, AUTHOR_EN = "ಬಿ. ವೆಂಕಟೇಶಾಚಾರ್ಯ", "B. Venkateshacharya"

TALAS = {"ಆದಿ": "Adi", "ಮಿಶ್ರ ಛಾಪು": "Misra Chapu", "ಖಂಡ ಛಾಪು": "Khanda Chapu", "ರೂಪಕ": "Rupakam",
         "ಮಿಶ್ರ ಏಕ": "Misra Ekam", "ಖಂಡ ಏಕ": "Khanda Ekam"}
# The site's spelling, where songs.json has another; the full name of a raga the book shortens.
RAGAS = {"Dvijavanti": "Dwijavanti", "Atana": "Athana", "Bauli": "Bhauli"}
RAGAS_KN = {"ಯ. ಕಾಂಭೋಜಿ": "ಯದುಕುಲ ಕಾಂಭೋಜಿ"}
BY = {"ಬಿ.ಕೆ.ಪ.": "B. K. Padmanabha Rao", "ಟಿ.ಕ.ರಾ.": "T. Karigiri Rao", "ಎ.ಚ.": "A. Channakeshavaiah",
      "ಎಂ.ಎಲ್.ವಿ.": "M. L. Vasanthakumari", "ಎಲ್.ರಾ.ರಾ.": "L. Raja Rao",
      "ಬೆ.ವ.ಐ.": "Belakavadi Varadaraja Iyengar", "ರಾಜಶ್ರೀ": "K. Srinivasa Iyengar (Rajashri)"}

SWARAS = {"s": "ಸ", "r": "ರಿ", "g": "ಗ", "m": "ಮ", "p": "ಪ", "d": "ದ", "n": "ನಿ",
          "S": "ಸಾ", "R": "ರೀ", "G": "ಗಾ", "M": "ಮಾ", "P": "ಪಾ", "D": "ದಾ", "N": "ನೀ"}
SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
COLUMNS = {"ಪಲ್ಲವಿ": "Pallavi", "ಅನುಪಲ್ಲವಿ": "Anupallavi", "ಚರಣ": "Charanam", "ಸಾಹಿತ್ಯ": "Charanam"}
HEADINGS_EN = {"ಪಲ್ಲವಿ": "Pallavi", "ಅನುಪಲ್ಲವಿ": "Anupallavi", "ಚರಣ": "Charanam", "ಸಾಹಿತ್ಯ": "Sahitya",
               "ಚರಣ ೩": "Charanam 3"}
NOTES_EN = {"ಇದರಂತೆ ಇತರ ಚರಣಗಳು": "The other charanams are sung like this.",
            "ಇದರಂತೆ ಎಲ್ಲಾ ಚರಣಗಳು": "All the charanams are sung like this.",
            "ಈ ಕೀರ್ತನೆಯನ್ನು ಭೈರವಿ ರಾಗದಲ್ಲಿ ‘ವಾಸುದೇವನ ನೆನೆದು’ ಎಂಬುದನ್ನು ಪಲ್ಲವಿಯಾಗಿ ಹಾಡುವುದೂ ಕಂಡುಬರುತ್ತದೆ.":
            "This keerthana is also sung in Bhairavi, with ‘vāsudēvana nenedu’ as its pallavi."}


def esc(value):
    return html.escape(str(value), quote=False)


# ---- Kannada to IAST, letter for letter -----------------------------------

CONSONANTS = dict(zip(
    "ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳ",
    "k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ".split()))
VOWELS = dict(zip("ಅಆಇಈಉಊಋಎಏಐಒಓಔ", "a ā i ī u ū ṛ e ē ai o ō au".split()))
SIGNS = dict(zip("ಾಿೀುೂೃೆೇೈೊೋೌ", "ā i ī u ū ṛ e ē ai o ō au".split()))
NASALS = [("ಕಖಗಘ", "ṅ"), ("ಚಛಜಝ", "ñ"), ("ಟಠಡಢ", "ṇ"), ("ತಥದಧ", "n"), ("ಪಫಬಭ", "m")]


def iast(text, following=""):
    """'ಗಜವದನ ಬೇಡುವೆ' -> 'gajavadana bēḍuve'. following: what comes after the
    text, which decides how a final ಂ is written."""
    text = unicodedata.normalize("NFC", text).replace("\u200c", "").replace("\u200d", "")
    out = []
    for i, c in enumerate(text):
        after = text[i + 1:i + 2]
        if c in CONSONANTS:
            out.append(CONSONANTS[c] + ("" if after in SIGNS or after == "್" else "a") if after else CONSONANTS[c] + "a")
        elif c in VOWELS or c in SIGNS:
            out.append(VOWELS.get(c) or SIGNS[c])
        elif c == "ಂ":
            near = after or following[:1]
            out.append(next((n for group, n in NASALS if near and near in group), "ṁ"))
        elif c == "ಃ":
            out.append("ḥ")
        elif "೦" <= c <= "೯":
            out.append(str(ord(c) - ord("೦")))
        elif c == "ಽ":
            out.append("’")
        elif c != "್":
            out.append(c)
    return "".join(out)


def capital(text):
    return text[:1].upper() + text[1:]


# ---- the notation ----------------------------------------------------------

def cell(it, kn):
    if "s" in it:
        body = SWARAS[it["s"]] if kn else it["s"]
        if it.get("n"):
            body += str(it["n"]).translate(SUBSCRIPTS)
        if it.get("from"):      # the small swara printed above, from which it comes
            body = f'<small>{SWARAS[it["from"][0]] if kn else it["from"][0]}</small>{body}'
    elif "dot" in it:
        body = "."
    else:
        body = "×"
    o = it.get("o", 0)
    cls = "sc" + (" o1" if o > 0 else " m1" if o < 0 else "") + ("" if "s" in it else " hold" if "dot" in it else " rest")
    cls += " stress" if it.get("stress") else ""
    marks = "".join(it.get("g", [])).replace("ˇ", "∨").replace("⌒", "")
    above = f'<span class="gk">{marks}</span>' if marks else ""
    # ". ." under the swaras: no syllable there, as printed
    word = it.get("w", "")
    word = word if kn or word == "." else iast(word, it.get("_next", ""))
    return f'<span class="{cls}">{above}<b>{body}</b><i>{esc(word)}</i></span>'


def line(items, kn, cue=""):
    """A line, as review.py draws it: an underline runs over the items that
    carry "u" (a bar inside it too; 2: a second line under it), a new one starts at "sp"
    ("sp": 2, all its lines anew); an arc runs from
    the note with "arc" to the one book.joined marks "_close"."""
    shown = book.joined(items)
    sung = [it for it in shown if it.get("w") and it["w"] != "."]
    for it, after in zip(sung, sung[1:]):
        it["_next"] = after["w"]
    # an arc past the last note goes on in the next line; "⌒" marks its other end
    timed = [it for it in items if "bar" not in it]
    going_on = any(it.get("arc") and i + it["arc"] > len(timed) for i, it in enumerate(timed))
    out, under, arcs = [], 0, 0

    def cut_arcs():
        """An arc that runs on over the end of an underline: closed here, and
        opened again after it, its two ends left without a curve."""
        for k in range(len(out) - 1, -1, -1):
            if arcs and out[k].startswith('<span class="arc'):
                out[k] = out[k].replace('">', ' on">')
                break
        out.append("</span>" * arcs)

    for i, it in enumerate(shown):
        has = it.get("u", 0)
        kept = 0 if it.get("sp") == 2 else max(has - 1, 0) if it.get("sp") and has <= under else min(has, under)
        if kept < under or kept < has:
            cut_arcs()
            out.append("</span>" * (under - kept) + '<span class="k">' * (has - kept))
            out.append('<span class="arc from">' * arcs)
            under = has
        incoming = "⌒" in it.get("g", [])
        if incoming:
            out.append('<span class="arc from">')
            arcs += 1
        if "bar" in it:
            out.append(f'<span class="sb">{"॥" if it["bar"] == "||" else "।"}</span>')
            continue
        if it.get("arc"):
            out.append('<span class="arc">')
            arcs += 1
        out.append(cell(it, kn))
        closing = min(it.get("_close", 0) + incoming, arcs)
        if going_on and all("bar" in x for x in shown[i + 1:]):
            cut_arcs()
            arcs = closing = 0
        out.append("</span>" * closing)
        arcs -= closing
    out.append("</span>" * (arcs + under))
    if cue:
        out.append(f'<span class="sc cue"><b>\u00a0</b><i>{esc(cue if kn else iast(cue))}</i></span>')
    return f'<div class="sl{"" if sung or cue else " ns"}">{"".join(out)}</div>'


def notation(data, kn):
    out, before = [], None
    for i, block in enumerate(data["blocks"]):
        if "heading" in block:
            name = block["heading"]
            out.append(f'<h4>{esc(name if kn else HEADINGS_EN.get(name, iast(name)))}</h4>')
            before = None
            rest = data["blocks"][i + 1:]
            own = rest[:next((k for k, b in enumerate(rest) if "heading" in b), len(rest))]
            several = len({b.get("sangati", 1) for b in own if "line" in b and not b.get("cue")}) > 1
        elif "line" in block:
            # the sangatis are numbered where a part has more than one
            number = block.get("sangati", 1)
            if several and number != before and not block.get("cue"):
                shown = str(number).translate(str.maketrans("0123456789", "೦೧೨೩೪೫೬೭೮೯")) if kn else number
                out.append(f'<p class="sangati">{"ಸಂಗತಿ" if kn else "Sangati"} {shown}</p>')
            before = number
            out.append(line(block["line"], kn, block.get("cue", "")))
        elif "note" in block:
            out.append(f'<p class="ssp-note">{esc(block["note"] if kn else NOTES_EN.get(block["note"], block["note"]))}</p>')
    return "\n".join(out)


# ---- songs -----------------------------------------------------------------

def load():
    paths = sorted((HERE / "data").glob("*.json"), key=lambda p: int(p.stem))
    return [json.loads(p.read_text(encoding="utf-8")) for p in paths]


def matches():
    given = json.loads((HERE / "matches.json").read_text(encoding="utf-8"))["matches"]
    return {int(n): page for n, page in given.items()}


def raga(data):
    return RAGAS.get(data["raga_en"], data["raga_en"]), RAGAS_KN.get(data["raga"], data["raga"])


def page_name(data):
    plain = unicodedata.normalize("NFD", iast(data["title"]))
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return f"KS_{data['number']}_{re.sub(r'[^A-Za-z0-9]+', '_', capital(plain)).strip('_')[:40]}.html"


def lyrics(data):
    """The book's lyrics in the columns of the database, in both scripts."""
    out = {}
    for heading, verses in data["lyrics"].items():
        numbered = len(verses) > 1
        for suffix, digits in (("_kannada", "೦೧೨೩೪೫೬೭೮೯"), ("", "0123456789")):
            parts = []
            for n, verse in enumerate(verses, 1):
                rows = verse if suffix else [iast(row) for row in verse]
                mark = " ||" + str(n).translate(str.maketrans("0123456789", digits)) + "||" if numbered else ""
                parts.append("<br>".join(rows) + mark)
            out[COLUMNS[heading] + suffix] = "<br><br>".join(parts)
    return out


def songs(template):
    """Song records for the songs no page has."""
    taken, out = matches(), []
    for data in load():
        if data["number"] in taken:
            continue
        title = capital(iast(data["title"]))
        name, name_kn = raga(data)
        song = dict.fromkeys(template)
        song.update(Name=title, Namekey=title, Name_kannada=data["title"], Composer="Purandara Dasa",
                    Composer_kannada="ಪುರಂದರ ದಾಸರು", Raga=name, Raga_kannada=name_kn, Tala=TALAS[data["tala"]],
                    Lang="Kannada", Lang_kannada="ಕನ್ನಡ",
                    added={"file": page_name(data), "type": "Keerthanas"}, shataka=[data], **lyrics(data))
        out.append(song)
    return out


def attach(by_file):
    """Put each matched song on its page, with the book's lyrics beside the page's own."""
    given = {d["number"]: d for d in load()}
    for number, name in matches().items():
        if name not in by_file or "redirect" in by_file[name]:
            raise SystemExit(f"shataka/matches.json: there is no page called {name}")
        song, data = by_file[name], given[number]
        song.setdefault("shataka", []).append(data)
        song["tala"] = song["tala"] or TALAS[data["tala"]]
        columns = dict.fromkeys(f"{c}{s}" for c in ("Pallavi", "Anupallavi", "Charanam") for s in ("", "_kannada"))
        song.setdefault("alternates", []).append(
            {**columns, **lyrics(data), "file": "", "headings": (f"ಸಾಹಿತ್ಯ: {BOOK_KN}", f"Lyrics: {BOOK_EN}"), "shataka": True})


def pages_text(data):
    pages = sorted(set(data["source"]["book_pages"]))
    return "–".join(map(str, pages)), len(pages) > 1


def scale(notes, kn):
    return "".join(cell(n, kn) for n in notes)


def section(data, kannada_script):
    """One song of the book in one script."""
    name, name_kn = raga(data)
    short, by_kn = data["notation_by"]
    pages, several = pages_text(data)
    scales = "".join(f'<div class="book-scale"><span class="lbl">{label}</span>'
                     f'<div class="sl ns">{scale(data[key], kannada_script)}</div></div>'
                     for label, key in ((("ಆರೋಹಣ", "arohana"), ("ಅವರೋಹಣ", "avarohana")) if kannada_script
                                        else (("Ascent", "arohana"), ("Descent", "avarohana"))) if data[key])
    if kannada_script:
        head = (f'<h2>{BOOK_KN}</h2>\n<p class="ssp-facts" lang="kn">ರಾಗ {esc(name_kn)} · {esc(data["tala"])} ತಾಳ · '
                f'ಸ್ವರಲಿಪಿ: {esc(by_kn)}</p>')
    else:
        head = (f'<h2>{BOOK_EN}</h2>\n<p class="ssp-facts" lang="en">{data["number"]} · rāga {esc(name)} · '
                f'{esc(TALAS[data["tala"]])} · notation: {esc(BY.get(short, ""))}</p>')
    anchor = f"shataka-{data['number']}" + ("" if kannada_script else "-en")
    return f"""<section class="notation ssp shataka" id="{anchor}">
{head}
{scales}
<div class="written" lang="{"kn" if kannada_script else "en"}">
{notation(data, kannada_script)}
</div>
<p class="hint">From <i>{BOOK_EN}</i> by {AUTHOR_EN} (1964), page{"s" if several else ""} {pages}, number {data['number']}.
Obvious slips of the print are corrected. <a href="{INDEX}#key">Symbols</a> · <a href="{INDEX}">All 100 songs</a></p>
</section>"""


def part(song, kannada_script):
    """The book's notation on a song page, or ""."""
    return "\n".join(section(data, kannada_script) for data in song.get("shataka", []))


# ---- shataka.html ----------------------------------------------------------

def key_html():
    rows = [
        ("ಸ ರಿ ಗ ಮ ಪ ದ ನಿ", "s r g m p d n", "ಒಂದು ಮಾತ್ರೆ", "one unit"),
        ("ಸಾ ರೀ ಗಾ ಮಾ ಪಾ ದಾ ನೀ", "S R G M P D N", "ಎರಡು ಮಾತ್ರೆ", "two units"),
        (".", ".", "ಹಿಂದಿನ ಸ್ವರ ಇನ್ನೊಂದು ಮಾತ್ರೆ", "the swara before it held one more unit"),
        ("×", "×", "ಒಂದು ಮಾತ್ರೆ ವಿರಾಮ", "a rest of one unit"),
        ("ಕೆಳಗೆ ಗೆರೆ", "line below", "ಅರ್ಧ ಕಾಲ", "half the time"),
        ("ಮೇಲೆ ಚುಕ್ಕೆ / ಕೆಳಗೆ ಚುಕ್ಕೆ", "dot above / below", "ತಾರ / ಮಂದ್ರ ಸ್ಥಾಯಿ", "tara / mandra sthayi"),
        ("∼", "∼", "ಕಂಪಿತ", "kampita"),
        ("ಕಮಾನು ⌒", "arc ⌒", "ಅದರ ಕೆಳಗಿನ ಸ್ವರಗಳನ್ನು ಸೇರಿಸಿ ಹಾಡುವುದು", "the swaras under it are joined"),
        ("∨", "∨", "ಪುಸ್ತಕದಲ್ಲಿ ಇರುವಂತೆ ಉಳಿಸಿದ ಗುರುತು", "a sign kept as printed"),
        ("। ॥", "। ॥", "ತಾಳದ ಭಾಗ / ಆವರ್ತ", "the parts of the tala / the avartana"),
    ]
    cells = "".join(f'<tr><td lang="kn">{a}</td><td>{esc(b)}</td><td lang="kn">{c}</td><td>{esc(d)}</td></tr>'
                    for a, b, c, d in rows)
    return f'<table class="gkey"><tbody>{cells}</tbody></table>'


def index_body(places, titles):
    """places: {song number: page file}; titles: {song number: title}."""
    rows = []
    for data in load():
        data["title"] = titles[data["number"]]
        about = [raga(data)[1], data["tala"], data["notation_by"][1]]
        rows.append(f'<li><a href="{places[data["number"]]}#shataka-{data["number"]}">'
                    f'<span lang="kn">{data["number"]}. {esc(data["title"])}</span> '
                    f'<span class="en">{esc(capital(iast(data["title"])))}</span>'
                    f'<small lang="kn">{esc(" · ".join(about))}</small></a></li>')
    names = ", ".join(BY.values())
    return f"""<section><h2>{BOOK_KN} <span class="en">{BOOK_EN}</span></h2>
<p lang="kn">{AUTHOR_KN} ಅವರ «{BOOK_KN}» (1964) ಪುಸ್ತಕದ {len(rows)} ದೇವರನಾಮಗಳ ಸಾಹಿತ್ಯ ಮತ್ತು ಸ್ವರಲಿಪಿ.
ದಾಸರ ಪದಗಳನ್ನು ಬೇರೆ ಬೇರೆ ರಾಗಗಳಲ್ಲಿ ಹಾಡುವ ರೂಢಿಯಿದೆ; ಇಲ್ಲಿರುವುದು ಈ ಪುಸ್ತಕದಲ್ಲಿ ಕೊಟ್ಟ ರಾಗ.</p>
<p class="hint">The lyrics and notation of {len(rows)} songs of Purandara Dasa from <i>{BOOK_EN}</i> by {AUTHOR_EN} (1964).
Notation by {names}. Dasara padas are sung in many ragas; the raga here is the one this book gives. Read from a
scan and checked by hand; obvious slips of the print are corrected.</p>
</section>
<section id="key"><h2>ಚಿಹ್ನೆಗಳು <span class="en">Symbols</span></h2>
{key_html()}
</section>
<section><h2>ಹಾಡುಗಳು <span class="en">Songs</span></h2>
<ul class="notated">{"".join(rows)}</ul>
</section>"""
