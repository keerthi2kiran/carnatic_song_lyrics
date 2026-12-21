"""Sangita Sampradaya Pradarshini on the site: the notation section of a song
page, pages for the compositions the collection does not have, and ssp.html.

Used by static.py. Reads code/ssp/data (see convert.py) and matches.json.
"""
import html
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    from . import kannada, render
    from .match import skeleton
except ImportError:
    import kannada
    import render
    from match import skeleton

HERE = Path(__file__).resolve().parent

# SSP's names for kinds of composition, and the site's.
TYPES = [("varṇam", "Varnams"), ("svarajati", "Swarajathis"), ("jatisvaram", "Jathiswarams"),
         ("padam", "Padams"), ("pada", "Padams"), ("daru", "Darus"), ("prabandham", "Prabandhas"),
         ("ūḷādi", "Suladis"), ("kīrtana", "Krithis")]
# The same composer spelled several ways in the book, and names the site already uses.
COMPOSERS = [
    ("muttusvāmi", "Muthuswami Dikshitar"), ("subbarāma", "Subbarama Dikshitar"),
    ("rāmasvāmi dīkṣita", "Ramaswami Dikshitar"), ("bālusvāmi", "Baluswami Dikshitar"),
    ("bālasvāmi", "Baluswami Dikshitar"), ("cinnasvāmi", "Chinnaswami Dikshitar"),
    ("kṙṣṇasvāmi", "Krishnaswami Ayya"), ("kṙṣnasvāmi", "Krishnaswami Ayya"), ("kriṣṇasvāmi", "Krishnaswami Ayya"),
    ("kumāra", "Kumara Ettendra Maharaja"), ("vēṅkaṭēśvara eṭṭ", "Venkatesvara Ettappa Maharaja"),
    ("eṭṭayāpura", "Ettayapuram Maharaja"), ("tyāgayya", "Tyagaraja"), ("śyāmā", "Shyama Shastri"),
    ("purandara", "Purandara Dasa"), ("rāmadāsar", "Bhadrachala Ramadasu"), ("svātittirunāḷ", "Swati Tirunal"),
    ("pallavi gōpālayyar", "Pallavi Gopala Iyer"), ("ponna", "Ponnaiah Pillai"), ("ādippayya", "Adiappayya"),
    ("vēṅkaṭamakhi", "Venkatamakhi"), ("soṇṭi", "Sonti Venkatasubbayya"), ("kṣētrajña", "Kshetrayya"),
    ("mūkkup", "Mukkup Pulavar"), ("mūkkuppulavar", "Mukkup Pulavar"), ("vīrabhadrayyā", "Virabhadrayya"),
    ("vīṇai kuppayyar", "Venai Kuppaiyer"), ("lakṃīkānta", "Lakshmikanta Maharaju"),
    ("pūrv", "Traditional"), ("prācīna", "Traditional"),
]


def ascii_name(value):
    """'śrī dakṣiṇāmūrtim' -> 'Sri Daksinamurtim'."""
    value = value.replace("ṙ", "r").replace("ṛ", "r")
    value = unicodedata.normalize("NFD", value)
    value = "".join(c for c in value if not unicodedata.combining(c)).replace("ı", "i")
    value = re.sub(r"[^A-Za-z0-9 ()-]", "", value)
    return " ".join(w[:1].upper() + w[1:] for w in value.split())


def kind_of(data):
    kind = data["type"].lower()
    return next((site for key, site in TYPES if key in kind), "Krithis")


def composer_of(data):
    name = data["composer"].lower()
    for key, site in COMPOSERS:
        if key in name:
            return site
    return ascii_name(re.sub(r"\(.*?\)", "", data["composer"])) or "Unknown"


def raga_of(data):
    """(IAST name, mela number)."""
    mela = data.get("mela") or [0, ""]
    if data.get("janya") and data["id"].split(".")[1] != "0":
        return data["janya"][1].split("—")[-1].strip(), mela[0]
    return mela[1], mela[0]


def tala_of(data):
    tala = re.sub(r"\s*tāḷa\s*$", "", data["tala"]).strip()
    return ascii_name(tala)


def ready(data):
    """A piece as read from its file, with what the pages need worked out."""
    data["raga_iast"], data["mela_number"] = raga_of(data)
    data["order"] = [int(x) for x in data["id"].split(".")]
    return data


def load():
    pieces = []
    for path in (HERE / "data").glob("*.json"):
        pieces.append(ready(json.loads(path.read_text(encoding="utf-8"))))
    pieces.sort(key=lambda d: d["order"])
    return pieces


def matches():
    return json.loads((HERE / "matches.json").read_text(encoding="utf-8"))["matches"]


def page_name(data):
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_name(data["title"] or data["type"]))[:40].strip("_")
    return f"SSP_{data['id'].replace('.', '-')}_{slug}.html"


def songs(template, known_ragas):
    """Song records for the pieces no song page has. known_ragas: the site's
    raga names, so that 'haṁsadhvani' joins 'Hamsadhwani'."""
    by_skeleton = {}
    for name, n in Counter(known_ragas).most_common():
        by_skeleton.setdefault(skeleton(name), name)
    taken = matches()
    out = []
    for data in load():
        if data["id"] in taken:
            continue
        raga = by_skeleton.get(skeleton(data["raga_iast"])) or ascii_name(data["raga_iast"])
        raga = " ".join(w[:1].upper() + w[1:] for w in raga.split())
        title = ascii_name(data["title"]) if data["title"] else f"{ascii_name(data['type'])} ({raga})"
        title_kn = kannada.text(data["title"]) if data["title"] else \
            f"{kannada.text(data['type'])} ({kannada.text(data['raga_iast'])})"
        song = dict.fromkeys(template)
        song.update(Name=title, Namekey=title, Name_kannada=title_kn, Composer=composer_of(data),
                    Composer_kannada=kannada.text(re.sub(r"\(.*?\)", "", data["composer"]).strip()),
                    Raga=raga, Raga_kannada=kannada.text(data["raga_iast"]), Tala=tala_of(data),
                    Tala_kannada=kannada.text(data["tala"]), Lang="", Lang_kannada="",
                    added={"file": page_name(data), "type": kind_of(data)}, ssp=[data])
        out.append(song)
    return out


def attach(by_file):
    """Put each matched piece on its song's page."""
    pieces = {d["id"]: d for d in load()}
    for ssp_id, name in matches().items():
        if name not in by_file:
            raise SystemExit(f"ssp/matches.json: there is no page called {name}")
        by_file[name].setdefault("ssp", []).append(pieces[ssp_id])


def esc(value):
    return html.escape(value, quote=False)


def facts(data):
    raga = data["raga_iast"]
    parts_kn = [kannada.text(data["type"]), kannada.text(data["tala"]), kannada.text(data["composer"]),
                f"ರಾಗ {kannada.text(raga)}"]
    parts_en = [data["type"], data["tala"], data["composer"], f"rāga {raga}"]
    kn = " · ".join(esc(p) for p in parts_kn if p.strip())
    en = " · ".join(esc(p) for p in parts_en if p.strip())
    return kn, en


def pages_text(data):
    pages = data["source"]["pages"]
    span = str(pages[0]) if len(pages) == 1 else f"{pages[0]}–{pages[-1]}"
    return f'volume {data["source"]["book"]} ({data["source"]["pdf"]}), PDF page{"s" if len(pages) > 1 else ""} {span}'


MURCCHANA = json.loads((HERE / "murcchana.json").read_text(encoding="utf-8"))["ragas"]
BOOK_PDF = {"I": "ssp_cakram1-4.pdf", "II": "ssp_cakram5-6.pdf", "III": "ssp_7to12.pdf"}


def raga_key(data):
    """"29.9" for a janya raga, "29" for a mela raga: the keys of murcchana.json."""
    return data["janya"][0] if data.get("janya") else str(data["mela"][0])


def printed(items):
    """The swaras as the English edition prints them: "s r g m p d n ṡ"."""
    out = []
    for it in items:
        if "s" in it:
            o = it.get("o", 0)
            mark = "\u0307" * o if o > 0 else "\u0323" * -o
            out.append(it.get("acc", "") + (it.get("pre") or "") + it.get("jh", "") + it["s"] + mark)
        elif "bar" in it:
            out.append("∥" if it["bar"] == "||" else "|")
        elif "x" in it:
            out.append(it["x"])
    return " ".join(out)


def murcchana_block(song):
    """The raga's mūrcchana as SSP gives it, in place of the scale from elsewhere."""
    return murcchana_html(list(dict.fromkeys(raga_key(d) for d in song.get("ssp", []))))


def murcchana_html(keys):
    """SSP's mūrcchana for these raga keys ("65.4"), or "" for none."""
    keys = [k for k in keys if k in MURCCHANA]
    parts = []
    for key in keys:
        entry = MURCCHANA[key]
        name = (f'<div class="mn"><span lang="kn">{esc(kannada.text(entry["raga"]))}</span> '
                f'<span class="en">{esc(entry["raga"])}</span></div>') if len(keys) > 1 else ""
        rows = "".join(
            f'<div class="ml" lang="kn">{label}</div><div class="mv">{render.line({"line": entry[side]}, True)}'
            f'<span class="en">{esc(printed(entry[side]))}</span></div>'
            for label, side in (("ಆರೋಹಣ", "a"), ("ಅವರೋಹಣ", "av")))
        parts.append(f'{name}<div class="mh" lang="kn">ಮೂರ್ಛನ <span aria-hidden="true">⇒</span></div>{rows}'
                     f'<p class="hint">Sangita Sampradaya Pradarshini, {BOOK_PDF[entry["book"]]} p. {entry["page"]}</p>')
    return f'<div class="scale-ssp">{"".join(parts)}</div>' if parts else ""


def block(song):
    """The SSP section of a song page."""
    out = []
    for data in song.get("ssp", []):
        kn, en = facts(data)
        checked = data.get("checked")
        note_kn = "" if checked else ('<p class="hint" lang="kn">ಈ ಸ್ವರಲಿಪಿಯನ್ನು PDF ಇಂದ ಯಂತ್ರದ ಮೂಲಕ ಓದಲಾಗಿದೆ; '
                                      'ಇನ್ನೂ ಕೈಯಿಂದ ಪರಿಶೀಲಿಸಿಲ್ಲ.</p>')
        note_en = "" if checked else ' Read from the PDF by program; not yet checked by hand.'
        out.append(f"""<section class="notation ssp" id="ssp-{data['id']}">
<h2>ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ <span class="en">Sangita Sampradaya Pradarshini</span></h2>
<p class="ssp-facts" lang="kn">{kn}</p>
<p class="ssp-facts en" lang="en">{data['id']} · {en}</p>
{note_kn}
<div class="written" lang="kn">
{render.notation(data, True)}
</div>
<details class="printed" lang="en"><summary>As printed in the English edition (IAST)</summary>
<div class="written">
{render.notation(data, False)}
</div></details>
<p class="hint">From Subbarama Dikshitar's <i>Sangita Sampradaya Pradarshini</i> (1904), English web edition by
Swami and Vidya Jayaraman, {pages_text(data)}.{note_en} <a href="ssp.html#key">Symbols</a> ·
<a href="ssp.html">All SSP compositions</a></p>
</section>""")
    return "\n".join(out)


def index_body(pieces_pages):
    """ssp.html: every piece by mela, the key to the symbols, and the source.
    pieces_pages: {ssp id: (page file, Kannada title, English title)}."""
    by_mela = defaultdict(list)
    mela_names = {}
    for data in load():
        n = data["mela_number"]
        by_mela[n].append(data)
        if data.get("mela"):
            mela_names[n] = data["mela"][1]
    sections = []
    for n in sorted(by_mela):
        rows = []
        for data in by_mela[n]:
            if data["id"] not in pieces_pages:
                continue
            page, title_kn, title_en = pieces_pages[data["id"]]
            about = [kannada.text(data["type"]), kannada.text(data["raga_iast"]), kannada.text(data["composer"]), data["id"]]
            rows.append(f'<li><a href="{page}#ssp-{data["id"]}"><span lang="kn">{esc(title_kn)}</span> '
                        f'<span class="en">{esc(title_en)}</span>'
                        f'<small lang="kn">{esc(" · ".join(p for p in about if p.strip()))}</small></a></li>')
        name = mela_names.get(n, "")
        sections.append(f'<h3 id="mela-{n}">{n}. <span lang="kn">{esc(kannada.text(name))}</span> '
                        f'<span class="en">{esc(name)}</span></h3><ul class="notated">{"".join(rows)}</ul>')
    count = len(pieces_pages)
    return f"""<section><h2>ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ <span class="en">Sangita Sampradaya Pradarshini</span></h2>
<p lang="kn">ಸುಬ್ಬರಾಮ ದೀಕ್ಷಿತರ ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿಯ (1904) {count} ರಚನೆಗಳ ಸ್ವರಲಿಪಿ, ಗಮಕ ಚಿಹ್ನೆಗಳ ಸಹಿತ, ಕನ್ನಡ ಲಿಪಿಯಲ್ಲಿ.
ಕಾಲ (ವೇಗ) ಪುಸ್ತಕದಲ್ಲಿ ಇರುವಂತೆಯೇ ಇದೆ. ಗೀತೆ, ತಾನ, ಸಂಚಾರಿಗಳು ಇನ್ನೂ ಸೇರಿಲ್ಲ.</p>
<p class="hint">{count} compositions from Subbarama Dikshitar's <i>Sangita Sampradaya Pradarshini</i> (1904), in
Kannada script with the gamaka symbols, from the English web edition by Swami and Vidya Jayaraman. Swaras and
sahitya are transliterated letter for letter; the kaala is as printed. Gitas, tanas and sancharis are not yet
included. The pages are read from the PDF by program and have not been checked by hand.</p>
<p><a href="ssp_songs.html">ರಚನೆಗಳನ್ನು ಹುಡುಕಿ <span class="en">Search the compositions</span> &rsaquo;</a></p>
</section>
<section id="key"><h2>ಚಿಹ್ನೆಗಳು <span class="en">Symbols</span></h2>
{key_html()}
</section>
<section><h2>ಮೇಳಗಳ ಪ್ರಕಾರ <span class="en">By mela</span></h2>
{"".join(sections)}
</section>"""


def key_html():
    gamakas = render.key_table()
    lines = [
        ("ಸ ರಿ ಗ ಮ ಪ ದ ನಿ", "s r g m p d n", "ಒಂದು ಅಕ್ಷರ ಕಾಲ", "one akshara"),
        ("ಸಾ ರೀ ಗಾ ಮಾ ಪಾ ದಾ ನೀ", "S R G M P D N", "ಎರಡು ಅಕ್ಷರ ಕಾಲ", "two aksharas"),
        ("·", "·", "ಒಂದು ಅಕ್ಷರ ಕಾಲದ ವಿಸ್ತಾರ", "one akshara held"),
        ("ಕೆಳಗೆ ಒಂದು, ಎರಡು, ಮೂರು ಗೆರೆ", "one, two, three lines below", "½, ¼, ⅛ ಕಾಲ", "½, ¼, ⅛ of the length"),
        ("ಮೇಲೆ ಚುಕ್ಕೆ / ಎರಡು ಚುಕ್ಕೆ", "dot / two dots above", "ತಾರ / ಅತಿತಾರ ಸ್ಥಾಯಿ", "tara / atitara sthayi"),
        ("ಕೆಳಗೆ ಚುಕ್ಕೆ / ಎರಡು ಚುಕ್ಕೆ", "dot / two dots below", "ಮಂದ್ರ / ಅನುಮಂದ್ರ ಸ್ಥಾಯಿ", "mandra / anumandra sthayi"),
        ("ಸಣ್ಣ ಓರೆ ಅಕ್ಷರ", "small italic", "ಪೊಡಿ ಸ್ವರ (ಎಣಿಕೆ ಇಲ್ಲ)", "podi swara (not counted)"),
        ("ಸಣ್ಣ ಕೆಳ ಅಕ್ಷರ + ಸ್ವರ", "subscript + swara", "ಝಂಟ ಸ್ವರ", "jhanta swara"),
        ("↗ … ↖", "↗ … ↖", "ತೆಲುಗು ಪುಸ್ತಕದ ಮೇಲ್ ಕಂಸ", "the Telugu book's over-brace"),
        ("ದಪ್ಪ ಸಾಹಿತ್ಯ", "bold sahitya", "ರಾಗ ಮುದ್ರೆ / ವಾಗ್ಗೇಯಕಾರ ಮುದ್ರೆ", "raga or composer mudra"),
        ("⁐", "⁐", "ಸಾಲಿನ ಆಚೆಗೂ ಮುಂದುವರಿಯುವ ಸ್ವರ", "a swara carried on"),
        ("♮ ♭", "♮ ♭", "ಅನ್ಯ ಸ್ವರ", "natural, flat: anya swara"),
        ("✍", "✍", "1904ರ ಮುದ್ರಣದ ತಿದ್ದುಪಡಿ", "a correction to the 1904 print"),
    ]
    rows = "".join(f'<tr><td lang="kn">{a}</td><td>{esc(b)}</td><td lang="kn">{c}</td><td>{esc(d)}</td></tr>'
                   for a, b, c, d in lines)
    return (f'<h3>ಗಮಕ <span class="en">Gamakas</span></h3>{gamakas}'
            f'<h3>ಸ್ವರ, ಕಾಲ, ಸ್ಥಾಯಿ <span class="en">Swaras, kaala, sthayi</span></h3>'
            f'<table class="gkey"><tbody>{rows}</tbody></table>'
            '<p class="hint">From the key on page 19 of volume I. The book also uses a segno '
            f'({render.SEGNO}), a fermata ({render.FERMATA}) and two hooked uprights '
            f'({render.HOOK_UP} {render.HOOK_DOWN}); they are drawn as printed.</p>')
