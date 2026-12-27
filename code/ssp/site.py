"""Sangita Sampradaya Pradarshini on the site: the notation section of a song
page, pages for the compositions the collection does not have, and ssp.html.
Prathamabhyasa Pustakamu (ids "P2.1.1", book "PAP") is shown the same way,
with its own index, pap.html.

Used by static.py. Reads code/ssp/data (see convert.py) and matches.json.
"""
import html
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    from . import kannada, melamalika, render
    from .match import skeleton
except ImportError:
    import kannada
    import melamalika
    import render
    from match import skeleton

HERE = Path(__file__).resolve().parent

# SSP's names for kinds of composition, and the site's.
TYPES = [("varṇam", "Varnams"), ("svarajati", "Swarajathis"), ("jatisvaram", "Jathiswarams"),
         ("jatīsvaram", "Jathiswarams"), ("gītam", "Geethams"), ("nōṭṭusvaram", "Nottuswaras"),
         ("padam", "Padams"), ("pada", "Padams"), ("daru", "Darus"), ("prabandham", "Prabandhas"),
         ("ūḷādi", "Suladis"), ("kīrtana", "Krithis"), ("taraṅgam", "Tarangas")]
# The same composer spelled several ways in the book, and names the site already uses.
COMPOSERS = [
    ("muttukkum", "Muttukkumara Pulavar"),      # before "kumāra"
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
    # Prathamabhyasa Pustakamu's spellings.
    ("tyāgarāja", "Tyagaraja"), ("śyāma śāstri", "Shyama Shastri"), ("purandardāsa", "Purandara Dasa"),
    ("rāmadāsa", "Bhadrachala Ramadasu"), ("vīṇa kuppayyar", "Venai Kuppaiyer"),
    ("violin ponnusvāmi", "Violin Ponnuswamy"), ("rāmnād śrīnivāsa", "Ramanathapuram Srinivasa Iyengar"),
    ("śēṣayyaṅgār", "Margadarshi Seshayyangar"), ("eṭṭayapuram", "Ettayapuram Maharaja"),
    ("kulaśēkhara", "Swati Tirunal"),
    # The appendix's spellings.
    ("mātṙbhūtayy", "Kavi Matrbhutayya"), ("māṙbhūtayy", "Kavi Matrbhutayya"), ("kuppusām", "Kuppusvami Ayya"),
    ("goplayyar", "Pallavi Gopala Iyer"), ("śrīnivāsayy", "Srinivasayya"), ("dorasām", "Dorasamayya"),
    ("nārāyaṇatīrtha", "Narayana Tertha"), ("kṣētray", "Kshetrayya"),
    ("cinnayy", "Tallapakam Cinnayya"), ("ghanam", "Ghanam Sinayya"), ("meraṭṭūr", "Merattur Venkatarama Sastri"),
    ("girirāja", "Giriraja Kavi"), ("akkuḷ", "Akkul Swami"), ("pañcāpakēśa", "Panchapakesa Bhagavatar"),
    ("vēṅku", "Tirunelveli Vengu Bhagavatar"), ("veṅku", "Tirunelveli Vengu Bhagavatar"),
    ("prācīn", "Traditional"), ("ayyāsām", "Tiruvarur Ayyasami Nattuvanar"),
    ("gōvondasām", "Govindasami"), ("gōvindasām", "Govindasami"), ("kūvaṇa", "Kuvanasami Ayya"),
    ("vaikuṇṭha", "Vaikuntha Sastri"), ("svayaṁprakāśa", "Svayamprakasa Yatindra"),
]
BOOKS = {
    "SSP": {"kn": "ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ", "en": "Sangita Sampradaya Pradarshini", "index": "ssp.html",
            "credit": "From Subbarama Dikshitar's <i>Sangita Sampradaya Pradarshini</i> (1904), English web "
                      "edition by Swami and Vidya Jayaraman"},
    "PAP": {"kn": "ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು", "en": "Prathamabhyasa Pustakamu", "index": "pap.html",
            "credit": "From Subbarama Dikshitar's <i>Prathamabhyasa Pustakamu</i> (1905), English web edition "
                      "by P. P. Narayanaswami (June 2010)"},
}


def book_of(data):
    """"PAP" for Prathamabhyasa Pustakamu, "MRM" and "BMK" for the two mela ragamalikas, else "SSP"."""
    return data["source"]["book"] if data["source"]["book"] in ("PAP", *melamalika.WORKS) else "SSP"


# Prathamabhyasa Pustakamu's sections, as they are named on pap.html.
PAP_SECTIONS = [("2.1", "ಗೀತೆಗಳು", "Gitams"), ("2.3", "ನೋಟ್ಟುಸ್ವರಗಳು — ಮುತ್ತುಸ್ವಾಮಿ ದೀಕ್ಷಿತರು",
                 "Nottuswarams — Muttuswami Dikshitar"), ("2.5", "ಜತಿಸ್ವರಗಳು", "Jatiswarams"),
                ("3.1", "ಕೀರ್ತನೆಗಳು", "Kirtanams"), ("3.2", "ವರ್ಣಗಳು", "Varnams"),
                ("3.3", "ತಾನ ವರ್ಣಗಳು", "Tana varnams"), ("3.4", "ಆರಂಭಿಕರಿಗೆ ಕೀರ್ತನೆಗಳು",
                 "Kirtanams useful for beginners"), ("3.5", "ಪದಗಳು", "Padams"), ("3.6", "ದರು", "Daruvu"),
                ("3.7", "ಕೀರ್ತನೆಗಳು", "Kirtanams")]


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


def in_appendix(data):
    """A piece of the appendix (anubandha), "A.1" or "B.2": it stands under no mela."""
    return data["source"]["book"] == "A"


def raga_of(data):
    """(IAST name, mela number)."""
    if book_of(data) != "SSP" or in_appendix(data):
        return data["raga"], 0
    mela = data.get("mela") or [0, ""]
    if data.get("janya") and data["id"].split(".")[1] != "0":
        return data["janya"][1].split("—")[-1].strip(), mela[0]
    return mela[1], mela[0]


def tala_of(data):
    tala = re.sub(r"\s*tāḷ(am|a)?\s*$", "", data["tala"]).strip()
    # The ragatalamalika names no tala in its heading.
    return ascii_name(tala) or "Talamalika"


def ready(data):
    """A piece as read from its file, with what the pages need worked out."""
    data["raga_iast"], data["mela_number"] = raga_of(data)
    data["order"] = [["SSP", "PAP", *melamalika.WORKS].index(book_of(data))] + [int(x) for x in re.findall(r"\d+", data["id"])]
    if in_appendix(data):       # after the melas: the ragamalikas (A), then the other composers (B)
        data["order"].insert(1, 100 + "AB".index(data["id"][0]))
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
    if book_of(data) == "PAP":
        return f"PAP_{data['id'][1:].replace('.', '-')}_{slug}.html"
    return f"SSP_{data['id'].replace('.', '-')}_{slug}.html"


def songs(template, known_ragas, composer_types=None):
    """Song records for the pieces no song page has. known_ragas: the site's
    raga names, so that 'haṁsadhvani' joins 'Hamsadhwani'. composer_types: the
    site's kind of piece for some composers (Purandara Dasa's are Keerthanas);
    used for Prathamabhyasa Pustakamu's kīrtanams."""
    by_skeleton = {}
    for name, n in Counter(known_ragas).most_common():
        by_skeleton.setdefault(skeleton(name), name)
    taken = matches()
    out = []
    for data in load():
        if data["id"] in taken or book_of(data) in melamalika.WORKS:
            continue
        # Prathamabhyasa Pustakamu often leaves off the final m ("mōhana" is Mohanam).
        raga = (by_skeleton.get(skeleton(data["raga_iast"])) or by_skeleton.get(skeleton(data["raga_iast"] + "m"))
                or ascii_name(data["raga_iast"]))
        raga = " ".join(w[:1].upper() + w[1:] for w in raga.split())
        title = ascii_name(data["title"]) if data["title"] else f"{ascii_name(data['type'])} ({raga})"
        title_kn = kannada.text(data["title"]) if data["title"] else \
            f"{kannada.name(data['type'])} ({kannada.name(data['raga_iast'])})"
        kind = kind_of(data)
        if book_of(data) == "PAP" and kind == "Krithis":
            kind = (composer_types or {}).get(composer_of(data), kind)
        song = dict.fromkeys(template)
        song.update(Name=title, Namekey=title, Name_kannada=title_kn, Composer=composer_of(data),
                    Composer_kannada=kannada.text(re.sub(r"\(.*?\)", "", data["composer"]).strip()),
                    Raga=raga, Raga_kannada=kannada.name(data["raga_iast"]), Tala=tala_of(data),
                    Tala_kannada=kannada.name(data["tala"]), Lang="", Lang_kannada="",
                    added={"file": page_name(data), "type": kind}, ssp=[data])
        out.append(song)
    for book in melamalika.WORKS:
        out.append(melamalika.song(template, [d for d in load() if book_of(d) == book]))
    return out


def attach(by_file):
    """Put each matched piece on its song's page."""
    pieces = {d["id"]: d for d in load()}
    for ssp_id, name in matches().items():
        if name not in by_file:
            raise SystemExit(f"ssp/matches.json: there is no page called {name}")
        # join_nasals reads the lyrics to tell which of two nasals is right.
        pieces[ssp_id]["_lyrics"] = re.sub(r"<[^>]+>", " ", " ".join(
            by_file[name].get(part + "_kannada") or "" for part in ("Pallavi", "Anupallavi", "Charanam")))
        by_file[name].setdefault("ssp", []).append(pieces[ssp_id])


def esc(value):
    return html.escape(value, quote=False)


def facts(data):
    raga = data["raga_iast"]
    # The nottuswarams name no raga: then no "ರಾಗ" either.
    one = bool(raga) and raga != "rāgamālikā"      # a ragamalika has no one raga to name
    parts_kn = [kannada.name(data["type"]), kannada.name(data["tala"]), kannada.text(data["composer"]),
                f"ರಾಗ {kannada.name(raga)}" if one else ""]
    parts_en = [data["type"], data["tala"], data["composer"], f"rāga {raga}" if one else ""]
    kn = " · ".join(esc(p) for p in parts_kn if p.strip())
    en = " · ".join(esc(p) for p in parts_en if p.strip())
    return kn, en


def pages_text(data):
    pages = data["source"]["pages"]
    span = str(pages[0]) if len(pages) == 1 else f"{pages[0]}–{pages[-1]}"
    if book_of(data) == "PAP":
        return f'{data["source"]["pdf"]}, PDF page{"s" if len(pages) > 1 else ""} {span}'
    if in_appendix(data):
        return f'the appendix ({data["source"]["pdf"]}), PDF page{"s" if len(pages) > 1 else ""} {span}'
    return f'volume {data["source"]["book"]} ({data["source"]["pdf"]}), PDF page{"s" if len(pages) > 1 else ""} {span}'


MURCCHANA = json.loads((HERE / "murcchana.json").read_text(encoding="utf-8"))["ragas"]
BOOK_PDF = {"I": "ssp_cakram1-4.pdf", "II": "ssp_cakram5-6.pdf", "III": "ssp_7to12.pdf"}


def raga_key(data):
    """"29.9" for a janya raga, "29" for a mela raga: the keys of murcchana.json
    (None for Prathamabhyasa Pustakamu, which gives no mūrcchana)."""
    if book_of(data) != "SSP":
        return None
    if in_appendix(data):       # by the raga's name
        wanted = skeleton(data["raga"])
        return next((k for k, v in MURCCHANA.items() if skeleton(v["raga"]) == wanted), None)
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
    keys = [k for k in keys if k and k in MURCCHANA]
    parts = []
    for key in keys:
        entry = MURCCHANA[key]
        name = (f'<div class="mn"><span lang="kn">{esc(kannada.name(entry["raga"]))}</span> '
                f'<span class="en">{esc(entry["raga"])}</span></div>') if len(keys) > 1 else ""
        rows = "".join(
            f'<div class="ml" lang="kn">{label}</div><div class="mv">{render.line({"line": entry[side]}, True)}'
            f'<span class="en">{esc(printed(entry[side]))}</span></div>'
            for label, side in (("ಆರೋಹಣ", "a"), ("ಅವರೋಹಣ", "av")))
        parts.append(f'{name}<div class="mh" lang="kn">ಮೂರ್ಛನ <span aria-hidden="true">⇒</span></div>{rows}'
                     f'<p class="hint">Sangita Sampradaya Pradarshini, {BOOK_PDF[entry["book"]]} p. {entry["page"]}</p>')
    return f'<div class="scale-ssp">{"".join(parts)}</div>' if parts else ""


def block(song):
    """The 72-mēla ragamalika, which has its own layout; other pieces go into the page's tabs (parts)."""
    mela = [d for d in song.get("ssp", []) if book_of(d) in melamalika.WORKS]
    return melamalika.block(mela) if mela else ""


def section(data, kannada_script):
    """One piece in one script."""
    kn, en = facts(data)
    book = BOOKS[book_of(data)]
    checked = data.get("checked")
    if kannada_script:
        head = f'<h2>{book["kn"]}</h2>\n<p class="ssp-facts" lang="kn">{kn}</p>'
        if not checked:
            head += ('\n<p class="hint" lang="kn">ಈ ಸ್ವರಲಿಪಿಯನ್ನು PDF ಇಂದ ಯಂತ್ರದ ಮೂಲಕ ಓದಲಾಗಿದೆ; '
                     'ಇನ್ನೂ ಕೈಯಿಂದ ಪರಿಶೀಲಿಸಿಲ್ಲ.</p>')
    else:
        head = f'<h2>{book["en"]}</h2>\n<p class="ssp-facts" lang="en">{data["id"]} · {en}</p>'
    note_en = "" if checked else ' Read from the PDF by program; not yet checked by hand.'
    anchor = f"ssp-{data['id']}" + ("" if kannada_script else "-en")
    return f"""<section class="notation ssp" id="{anchor}">
{head}
<div class="written" lang="{"kn" if kannada_script else "en"}">
{render.notation(data, kannada_script)}
</div>
<p class="hint">{book["credit"]}, {pages_text(data)}.{note_en} <a href="ssp.html#key">Symbols</a> ·
<a href="{book["index"]}">All {"SSP" if book_of(data) == "SSP" else book["en"]} compositions</a></p>
</section>"""


def parts(song):
    """[(book, Kannada notation, English notation)] for the books this song is in."""
    books = {}
    for data in song.get("ssp", []):
        if book_of(data) not in melamalika.WORKS:
            books.setdefault(book_of(data), []).append(data)
    return [(book, "\n".join(section(d, True) for d in found), "\n".join(section(d, False) for d in found))
            for book, found in books.items()]


def index_body(pieces_pages):
    """ssp.html: every piece by mela, the key to the symbols, and the source.
    pieces_pages: {ssp id: (page file, Kannada title, English title)}."""
    by_mela = defaultdict(list)
    mela_names = {}
    for data in load():
        if book_of(data) != "SSP" or in_appendix(data):
            continue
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
            about = [kannada.name(data["type"]), kannada.name(data["raga_iast"]), kannada.text(data["composer"]), data["id"]]
            rows.append(f'<li><a href="{page}#ssp-{data["id"]}"><span lang="kn">{esc(title_kn)}</span> '
                        f'<span class="en">{esc(title_en)}</span>'
                        f'<small lang="kn">{esc(" · ".join(p for p in about if p.strip()))}</small></a></li>')
        name = mela_names.get(n, "")
        sections.append(f'<h3 id="mela-{n}">{n}. <span lang="kn">{esc(kannada.name(name))}</span> '
                        f'<span class="en">{esc(name)}</span></h3><ul class="notated">{"".join(rows)}</ul>')
    for letter, name_kn, name in (("A", "ಅನುಬಂಧ: ರಾಗಮಾಲಿಕೆಗಳು", "Appendix: ragamalikas"),
                                  ("B", "ಅನುಬಂಧ: ಇತರ ವಾಗ್ಗೇಯಕಾರರ ರಚನೆಗಳು", "Appendix: compositions of various composers")):
        rows = []
        for data in load():
            if not (data["id"].startswith(letter + ".") and in_appendix(data) and data["id"] in pieces_pages):
                continue
            page, title_kn, title_en = pieces_pages[data["id"]]
            about = [kannada.name(data["type"]), kannada.name(data["raga_iast"]), kannada.text(data["composer"]), data["id"]]
            rows.append(f'<li><a href="{page}#ssp-{data["id"]}"><span lang="kn">{esc(title_kn)}</span> '
                        f'<span class="en">{esc(title_en)}</span>'
                        f'<small lang="kn">{esc(" · ".join(dict.fromkeys(p for p in about if p.strip())))}</small></a></li>')
        if rows:
            sections.append(f'<h3 id="appendix-{letter}"><span lang="kn">{name_kn}</span> <span class="en">{name}</span></h3>'
                            f'<ul class="notated">{"".join(rows)}</ul>')
    count = sum(1 for k in pieces_pages if not k.startswith(("P", "MRM", "BMK")))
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


def pap_index_body(pieces_pages):
    """pap.html: Prathamabhyasa Pustakamu's pieces, section by section."""
    by_section = defaultdict(list)
    for data in load():
        if book_of(data) == "PAP" and data["id"] in pieces_pages:
            by_section[data["section"]].append(data)
    sections = []
    for key, kn, en in PAP_SECTIONS:
        rows = []
        for data in by_section.get(key, []):
            page, title_kn, title_en = pieces_pages[data["id"]]
            about = [kannada.name(data["raga_iast"]), kannada.name(data["tala"]), kannada.text(data["composer"]),
                     data["id"][1:]]
            rows.append(f'<li><a href="{page}#ssp-{data["id"]}"><span lang="kn">{esc(title_kn)}</span> '
                        f'<span class="en">{esc(title_en)}</span>'
                        f'<small lang="kn">{esc(" · ".join(p for p in about if p.strip()))}</small></a></li>')
        if rows:
            sections.append(f'<h3 id="s{key}">{key} <span lang="kn">{kn}</span> <span class="en">{en}</span></h3>'
                            f'<ul class="notated">{"".join(rows)}</ul>')
    count = sum(1 for k in pieces_pages if k.startswith("P"))
    return f"""<section><h2>ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು <span class="en">Prathamabhyasa Pustakamu</span></h2>
<p lang="kn">ಸುಬ್ಬರಾಮ ದೀಕ್ಷಿತರ ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು (1905) – ಆರಂಭಿಕರಿಗಾಗಿ ಬರೆದ ಪುಸ್ತಕ – ಇದರ {count} ರಚನೆಗಳ ಸ್ವರಲಿಪಿ,
ಗಮಕ ಚಿಹ್ನೆಗಳ ಸಹಿತ, ಕನ್ನಡ ಲಿಪಿಯಲ್ಲಿ. ಕಾಲ (ವೇಗ) ಪುಸ್ತಕದಲ್ಲಿ ಇರುವಂತೆಯೇ ಇದೆ. ತಾನ, ಮಂಗಳಗಳು ಸೇರಿಲ್ಲ.</p>
<p class="hint">{count} compositions from Subbarama Dikshitar's <i>Prathamabhyasa Pustakamu</i> (1905), his book
for beginners, in Kannada script with the gamaka symbols, from the English web edition by P. P. Narayanaswami
(June 2010). Swaras and sahitya are transliterated letter for letter; the kaala is as printed. The tanams and
mangalams are not included. The pages are read from the PDF by program and have not been checked by hand.
The symbols are those of <a href="ssp.html#key">Sangita Sampradaya Pradarshini</a>.</p>
</section>
<section><h2>ವಿಭಾಗಗಳು <span class="en">Sections</span></h2>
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
