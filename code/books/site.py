"""The books typed from scans (code/<book>/, see code/sudhasagara/build.py) on
the site: the notation section and the book's own lyrics on a song page, pages
for the songs the collection does not have, and a list page for each book.

Used by static.py. Draws the notation as shataka/site.py does. names.py has the
books and the site's names for ragas, talas and composers; matches.json says
which page a song belongs to.
"""
import json
import re
import unicodedata
from pathlib import Path

from shataka import site as sh

from .names import BOOKS, LESSONS, TAB_NAMES, COMPOSERS, KINDS, LANGUAGE, LANGUAGES, RAGAS, TALAS, TYPE, WORDS

HERE = Path(__file__).resolve().parent
SOURCES = {**BOOKS, **LESSONS}
INDEXES = {b["index"] for b in BOOKS.values()}
KN_DIGITS = str.maketrans("0123456789", "೦೧೨೩೪೫೬೭೮೯")
COLUMNS = {"ಪಲ್ಲವಿ": "Pallavi", "ಅನುಪಲ್ಲವಿ": "Anupallavi"}
esc, capital, iast = sh.esc, sh.capital, sh.iast


def swara_da(text):
    """ದ, never ಧ, where a remark names the swara."""
    return re.sub(r"(?<![\u0c80-\u0cff])ಧ(?=[0-9₀-₉]|[\s,·/|]|$)", "ದ", text)


def heading_en(text):
    """'೨. ಮಠ್ಯ' -> '2. Mathya', 'ಚಿಟ್ಟೆಸ್ವರ (ಬಿಲಹರಿ)' -> 'Chittaswara (Bilahari)'."""
    if m := re.fullmatch(r"(.*?)\s*\((.*)\)", text):
        return f"{heading_en(m[1])} ({heading_en(m[2])})"
    if m := re.fullmatch(r"([೦-೯0-9]+)(\.\s*(.*))?", text):
        return iast(m[1]) + (f". {heading_en(m[3])}" if m[2] else "")
    if m := re.fullmatch(r"(.*\D)\s+([೦-೯0-9]+)", text):
        return f"{heading_en(m[1])} {iast(m[2])}"
    if text.endswith("?"):
        return heading_en(text[:-1]) + "?"
    return WORDS.get(text) or RAGAS.get(text) or WORDS.get(re.sub("ತಾಳ$", "", text)) or capital(iast(text))


# ---- songs -----------------------------------------------------------------

def load():
    """{"kovur/1": data}, in the order of the books."""
    out = {}
    for name in SOURCES:
        for path in sorted((HERE.parent / name / "data").glob("*.json"), key=lambda p: int(p.stem)):
            data = json.loads(path.read_text(encoding="utf-8"))
            data["book_name"], data["key"] = name, f"{name}/{data['number']}"
            out[data["key"]] = data
    return out


def matches():
    return json.loads((HERE / "matches.json").read_text(encoding="utf-8"))["matches"]


def raga(data):
    return RAGAS[data["raga"]], data["raga"]


def ragas(song):
    return [raga(d) for d in song.get("books", []) if RAGAS[d["raga"]]]


def bracket(data):
    """What the bracket after the title says last: "... (ಶ್ರೀ ಕೃಷ್ಣನ ಬಾಲಲೀಲೆ, ಸೂಳಾದಿ)" -> "ಸೂಳಾದಿ"."""
    m = re.search(r"\(([^)]*)\)$", data["title"])
    return m[1].split(", ")[-1] if m else ""


def kind(data):
    word = bracket(data)
    return (TYPE.get(data["key"]) or KINDS.get(word) or KINDS.get(word.split(" ")[-1])
            or SOURCES[data["book_name"]]["type"])


def title(data):
    """Without the bracket, where it only says the kind."""
    return re.sub(r"\s*\([^)]*\)$", "", data["title"]) if bracket(data) in KINDS else data["title"]


def tala(data):
    """(English, Kannada). A suladi goes through several talas: one name for them."""
    if kind(data) == "Suladis":
        return "Talamalika", "ತಾಳಮಾಲಿಕೆ"
    return TALAS[data["tala"]], data["tala"]


def page_name(data):
    plain = unicodedata.normalize("NFD", iast(title(data)))
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    plain = re.sub(r"[^A-Za-z0-9]+", "_", capital(plain)).strip("_")[:40].strip("_")
    return f"{SOURCES[data['book_name']]['code']}_{data['number']}_{plain}.html"


def lyrics(data):
    """The book's lyrics in the columns of the database, in both scripts. What is
    neither pallavi nor anupallavi goes with the charanam, under its own heading."""
    given = {h: v for h, v in data["lyrics"].items() if v}
    out = {}
    for suffix, digits in (("_kannada", "೦೧೨೩೪೫೬೭೮೯"), ("", "0123456789")):
        columns = {}
        for heading, verses in given.items():
            parts = []
            for n, verse in enumerate(verses, 1):
                rows = verse if suffix else [iast(row) for row in verse]
                mark = " ||" + str(n).translate(str.maketrans("0123456789", digits)) + "||" if len(verses) > 1 and not re.search(r"[|।॥]\s*[0-9೦-೯]+\s*[|।॥]+\s*$", verse[-1]) else ""
                parts.append("<br>".join(map(esc, rows)) + mark)
            text = "<br><br>".join(parts)
            if heading not in COLUMNS and heading != "ಚರಣ" and len(given) > 1:
                text = f"{esc(heading if suffix else heading_en(heading))}:<br>{text}"
            columns.setdefault(COLUMNS.get(heading, "Charanam"), []).append(text)
        for column, texts in columns.items():
            out[column + suffix] = "<br><br>".join(texts)
    return out


def letters(columns):
    """The Kannada lyrics without spaces and signs, to see whether two are the same."""
    text = " ".join(columns.get(c + "_kannada") or "" for c in ("Pallavi", "Anupallavi", "Charanam"))
    return re.sub(r"<[^>]+>|[^\u0c80-\u0ce5]", "", text)


def songs(template):
    """Song records for the songs no page has."""
    taken, out = matches(), []
    for key, data in load().items():
        if key in taken:
            continue
        name = title(data)
        english = capital(iast(name))
        composer, composer_kn = COMPOSERS[data["composer"]]
        language = LANGUAGE.get(key, SOURCES[data["book_name"]]["language"])
        song = dict.fromkeys(template)
        song.update(Name=english, Namekey=english, Name_kannada=name, Composer=composer, Composer_kannada=composer_kn,
                    Raga=raga(data)[0], Raga_kannada=raga(data)[1], Tala=tala(data)[0], Lang=language,
                    Lang_kannada=LANGUAGES[language],
                    added={"file": page_name(data), "type": kind(data)}, books=[data], **lyrics(data))
        out.append(song)
    return out


def attach(by_file):
    """Put each matched song on its page, with the book's lyrics beside the page's own where they differ."""
    given = load()
    for key, name in matches().items():
        if name in given:
            name = page_name(given[name])
        if name not in by_file or "redirect" in by_file[name]:
            raise SystemExit(f"books/matches.json: there is no page called {name}")
        song, data = by_file[name], given[key]
        song.setdefault("books", []).append(data)
        song["tala"] = song["tala"] or tala(data)[0]
        own, book = lyrics(data), SOURCES[data["book_name"]]
        shown = {letters(song), *(letters(a) for a in song.get("alternates", []))}
        if own and letters(own) not in shown:
            columns = dict.fromkeys(f"{c}{s}" for c in ("Pallavi", "Anupallavi", "Charanam") for s in ("", "_kannada"))
            song.setdefault("alternates", []).append(
                {**columns, **own, "file": "", "book": data["book_name"], "headings": ("ಸಾಹಿತ್ಯ", "Lyrics") if data["book_name"] in LESSONS
                 else (f"ಸಾಹಿತ್ಯ: {book['kn']}", f"Lyrics: {book['en']}")})


# ---- the notation ----------------------------------------------------------

def sections(data):
    """[(heading block, [line block, ...])] in order."""
    out = []
    for b in data["blocks"]:
        if "heading" in b:
            out.append((b, []))
        elif "line" in b:
            out[-1][1].append(b)
    return out


def notation(data, kn):
    out = []
    for heading, lines in sections(data):
        name, own_tala = heading["heading"], heading.get("tala", "")
        shown = esc(name if kn else heading_en(name))
        if own_tala:
            shown += f' <small>{esc(own_tala + " ತಾಳ" if kn else TALAS[own_tala])}</small>'
        out.append(f"<h4>{shown}</h4>")
        remark = heading.get("remark", "")
        if kn and remark.startswith("ಆ: "):     # the scale of this section's raga
            out.append(f'<p class="ssp-note">{esc(swara_da(remark))}</p>')
        several, before = len({b.get("sangati", 1) for b in lines if not b.get("cue")}) > 1, None
        for b in lines:
            number = b.get("sangati", 1)
            if several and number != before and (data["book_name"] in LESSONS or not b.get("cue")):
                out.append(f'<p class="sangati">{"ಸಂಗತಿ" if kn else "Sangati"} '
                           f'{str(number).translate(KN_DIGITS) if kn else number}</p>')
            before = number
            out.append(sh.line(b["line"], kn, b.get("cue", "")))
    return "\n".join(out)


def notes(data):
    """The book's own remarks and how the rest is sung; then, folded, how the print was read."""
    given = data.get("note", [])
    said = data.get("book", []) + [n for n in given if re.search("ಚರಣಗಳು|ಚರಣಗಳೂ|ಹಾಡನ್ನು|ಹಾಡಬೇಕು|ಹಾಡಿಕೊಳ್ಳು|ಅಂಕಿತ", n)]
    rest = [n for n in given if n not in said and n not in ("ಮಂಗಳ", "ತಾಳಮಾಲಿಕೆ", "ತಾಳಮಾಲಿಕೆ, ರಾಗಮಾಲಿಕೆ")]
    out = "".join(f'<p class="ssp-note" lang="kn">{esc(swara_da(n))}</p>\n' for n in said)
    if rest:
        out += ('<details class="printed" lang="kn"><summary>ಮುದ್ರಣದ ಬಗ್ಗೆ ಟಿಪ್ಪಣಿ</summary>'
                + "".join(f'<p class="ssp-note">{esc(swara_da(n))}</p>' for n in rest) + "</details>")
    return out


def anchor(data):
    return data["key"].replace("/", "-")


def part(song, book_name, kannada):
    """One book's sections of a song page, in one script: its tab."""
    out = []
    for data in song.get("books", []):
        if data["book_name"] != book_name:
            continue
        book = SOURCES[book_name]
        name, name_kn = raga(data)
        tala_en, tala_kn = tala(data)
        composer, composer_kn = COMPOSERS[data["composer"]]
        first, last = data["source"]["book_pages"]
        pages = f"page {first}" if first == last else f"pages {first}–{last}"
        scales = "".join(f'<div class="book-scale"><span class="lbl" lang="kn">{label}</span>'
                         f'<div class="sl ns">{sh.scale(data[key], kannada)}</div></div>'
                         for label, key in (("ಆರೋಹಣ", "arohana"), ("ಅವರೋಹಣ", "avarohana")) if data[key])
        malika = name == "Ragamalika"
        written = "" if not sections(data) else (f'<div class="written" lang="{"kn" if kannada else "en"}">\n'
                                                 f'{notation(data, kannada)}\n</div>')
        if kannada:
            title_line = f'<h2>{esc(book["kn"])}</h2>'
            facts = (f'<p class="ssp-facts" lang="kn">{"" if malika else "ರಾಗ "}{esc(name_kn)} · {esc(tala_kn)}'
                     f'{"" if tala_en == "Talamalika" else " ತಾಳ"} · {esc(composer_kn)}</p>')
        else:
            title_line = f'<h2>{esc(book["en"])}</h2>'
            facts = (f'<p class="ssp-facts">{"" if book_name in LESSONS else str(data["number"]) + " · "}'
                     + " · ".join(esc(x) for x in (name if malika or not name else "rāga " + name, tala_en, composer) if x) + "</p>")
        if book_name in LESSONS:
            hint = (f'The pathantara is by {esc(book["by"])}; the sahitya is by {esc(composer)}. Typed from handwritten notes. '
                    f'<a href="{next(iter(BOOKS.values()))["index"]}.html#key">Symbols</a>')
        else:
            hint = (f'From <i>{esc(book["en"])}</i> by {esc(book["by"])} ({book["year"]}), {pages}, number {data["number"]}.\n'
                    f'Obvious slips of the print are corrected. <a href="{book["index"]}.html#key">Symbols</a> · '
                    f'<a href="{book["index"]}.html">All the songs of this book</a>')
        out.append(f"""<section class="notation ssp shataka" id="{anchor(data)}{"" if kannada else "-en"}">
{title_line}
{facts}
{scales}
{written}
{notes(data) if kannada else ""}
<p class="hint">{hint}</p>
</section>""")
    return "\n".join(out)


# ---- the list pages --------------------------------------------------------

def key_html():
    more = [("ಕೆಳಗೆ ಎರಡು ಗೆರೆ", "two lines below", "ಕಾಲು ಕಾಲ", "a quarter of the time"),
            ("ರಿ₁ ರಿ₂ ಗ₃", "r₁ r₂ g₃", "ಸ್ವರದ ಯಾವ ಸ್ಥಾನ", "which variety of the swara it is")]
    rows = "".join(f'<tr><td lang="kn">{a}</td><td>{esc(b)}</td><td lang="kn">{c}</td><td>{esc(d)}</td></tr>'
                   for a, b, c, d in more)
    return sh.key_html().replace("</tbody>", rows + "</tbody>")


def index_body(name, places, titles):
    """The list of one book, in the order it is printed. places: {"kovur/1": page file}; titles: {"kovur/1": title}."""
    book, rows = BOOKS[name], []
    for key, data in load().items():
        if data["book_name"] != name:
            continue
        data["title"] = titles[key]
        about = [data["raga"], tala(data)[1]]
        if name in ("sudhasagara", "sukriti", "bhaktisudha"):      # several composers
            about.insert(0, COMPOSERS[data["composer"]][1])
        rows.append(f'<li><a href="{places[key]}#{anchor(data)}"><span lang="kn">{data["number"]}. {esc(data["title"])}</span> '
                    f'<span class="en">{esc(capital(iast(title(data))))}</span>'
                    f'<small lang="kn">{esc(" · ".join(about))}</small></a></li>')
    return f"""<section><h2>{esc(book["kn"])} <span class="en">{esc(book["en"])}</span></h2>
<p lang="kn">{esc(book["by_kn"])}, «{esc(book["kn"])}» ({book["year"]}): ಪುಸ್ತಕದ {len(rows)} ರಚನೆಗಳ ಸಾಹಿತ್ಯ ಮತ್ತು ಸ್ವರಲಿಪಿ.</p>
<p class="hint">{len(rows)} {esc(book["about"])}, from <i>{esc(book["en"])}</i> by {esc(book["by"])} ({book["year"]}), with lyrics and
notation. Read from a scan and checked by hand; obvious slips of the print are corrected.</p>
</section>
<section id="key"><h2>ಚಿಹ್ನೆಗಳು <span class="en">Symbols</span></h2>
{key_html()}
</section>
<section><h2>ಹಾಡುಗಳು <span class="en">Songs</span></h2>
<ul class="notated">{"".join(rows)}</ul>
</section>"""


def list_html():
    """The books, for notation.html."""
    rows = []
    for name, book in BOOKS.items():
        count = len(list((HERE.parent / name / "data").glob("*.json")))
        rows.append(f'<li><a href="{book["index"]}.html"><span lang="kn">{esc(book["kn"])}</span> <span class="en">{esc(book["en"])}</span>'
                    f'<small>{count} {esc(book["about"])} · {esc(book["by"])}, {book["year"]}</small></a></li>')
    return f'<section id="books"><h2>ಪುಸ್ತಕಗಳು <span class="en">Books</span></h2>\n<ul class="exercises">{"".join(rows)}</ul></section>'
