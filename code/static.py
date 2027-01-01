"""Build the whole static site in ../docs from songlyrics.db.

Run from anywhere:  python code/static.py
"""
import hashlib
import html
import json
import re
import shutil
import sqlite3
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import checking
from raga_scales import fold as raga_key
from books import site as books
from shataka import site as shataka
from ssp import melamalika
from ssp import site as ssp
from sung import latin, sung
from unsung import lyrics as unsung

CODE = Path(__file__).resolve().parent
DOCS = CODE.parent / "docs"
SITE_TITLE = "ಸ್ವರಸಾಹಿತ್ಯ"
MAIN_SITE = "https://rasarnava.org/"
SITE = "https://swarasahitya.rasarnava.org/"      # with the last slash

# The stored recording links no longer reach their recordings (checked
# December 2026). They stay in the database; set True once they are replaced.
SHOW_RECORDINGS = False

# Display names. Keys are the database spellings, lower-cased; two spellings
# that map to the same name are listed as one composer.
COMPOSERS = {
    "tyagaraja": "Tyagaraja",
    "annamacarya": "Annamacharya",
    "muthuswami dikshitar": "Muthuswami Dikshitar",
    "bhadrachala ramadasa": "Bhadrachala Ramadasu",
    "bhadrachala ramadasu": "Bhadrachala Ramadasu",
    "zyama zastri": "Shyama Shastri",
    "papanasam sivan": "Papanasam Sivan",
    "mysore vasudevacarya": "Mysore Vasudevacharya",
}


# Home page tiles: (composer, picture, Kannada name). Pictures are in site/img.
FEATURED = [
    ("Tyagaraja", "tyagaraja", "ತ್ಯಾಗರಾಜ"),
    ("Muthuswami Dikshitar", "dikshitar", "ಮುತ್ತುಸ್ವಾಮಿ ದೀಕ್ಷಿತರ್"),
    ("Shyama Shastri", "shyama", "ಶ್ಯಾಮಾ ಶಾಸ್ತ್ರಿ"),
    ("Purandara Dasa", "purandara", "ಪುರಂದರ ದಾಸರು"),
    ("Kanaka Dasa", "kanaka", "ಕನಕ ದಾಸರು"),
    ("Annamacharya", "annamacharya", "ಅನ್ನಮಾಚಾರ್ಯ"),
]
# Corrections to Kannada composer names as stored in the database.
KANNADA_SPELLINGS = {"Gopalakrishna Bharati": "ಗೋಪಾಲಕೃಷ್ಣ ಭಾರತಿ"}
# Kinds of composition, in the order shown. A song is a Krithi unless its
# composer is listed below or curation.json says otherwise.
TYPES = {"Krithis": "ಕೃತಿಗಳು", "Keerthanas": "ಕೀರ್ತನೆಗಳು", "Varnams": "ವರ್ಣಗಳು",
         "Nottuswaras": "ನೋಟ್ಟುಸ್ವರಗಳು", "Swarajathis": "ಸ್ವರಜತಿಗಳು", "Geethams": "ಗೀತೆಗಳು",
         "Pasurams": "ಪಾಶುರಗಳು", "Thillanas": "ತಿಲ್ಲಾನಗಳು", "Bhajans": "ಭಜನೆಗಳು", "Tarangas": "ತರಂಗಗಳು",
         "Jathiswarams": "ಜತಿಸ್ವರಗಳು", "Padams": "ಪದಗಳು", "Javalis": "ಜಾವಳಿಗಳು", "Vachanas": "ವಚನಗಳು",
         "Darus": "ದರುಗಳು", "Prabandhas": "ಪ್ರಬಂಧಗಳು", "Suladis": "ಸೂಳಾದಿಗಳು",
         "Ugabhogas": "ಉಗಾಭೋಗಗಳು"}
COMPOSER_TYPES = {
    "Purandara Dasa": "Keerthanas", "Kanaka Dasa": "Keerthanas", "Annamacharya": "Keerthanas",
    "Bhadrachala Ramadasu": "Keerthanas", "Mira Bai": "Bhajans", "Surdas": "Bhajans",
    "Narayana Tertha": "Tarangas",
}
LANGUAGE_TILES = {"Kannada": "ಕನ್ನಡ", "Sanskrit": "ಸಂಸ್ಕೃತ", "Telugu": "ತೆಲುಗು", "Tamizh": "ತಮಿಳ್",
                  "Hindi": "ಹಿಂದಿ"}
RAGA_TILES = 18
# (picture, author, licence, licence address, Commons file, change made)
CC = "https://creativecommons.org/licenses/"
GODL = "https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf"
CREDITS = [
    ("tyagaraja", "Unknown author", "Public domain", "", "Tyagaraja_(cropped).png", "cropped"),
    ("dikshitar", "India Post, Government of India", "GODL-India", GODL,
     "Muthuswami_Dikshitar_1976_stamp_of_India.jpg", "resized"),
    ("shyama", "India Post, Government of India", "GODL-India", GODL,
     "Shyama_Shastri_1985_stamp_of_India.jpg", "resized"),
    ("purandara", "Vijayanrajapuram", "CC BY-SA 4.0", CC + "by-sa/4.0/", "Purandara_Dasa.png", "cropped"),
    ("kanaka", "Creator unknown", "Free Art License", "https://artlibre.org/licence/lal/en/",
     "Kanakadasa_art.jpg", "cropped"),
    ("annamacharya", "Gautam Sanka", "CC BY-SA 3.0", CC + "by-sa/3.0/",
     "Tallapaka_Annamacharya_Anakapalle.jpg", "cropped"),
]


def clean(value):
    """One-line field value with whitespace collapsed; '?' means unknown."""
    text = " ".join((value or "").split())
    return "" if text == "?" else text


def lines(value):
    """Turn a stored lyric or meaning (with <br> and stray markup) into lines."""
    text = re.sub(r"<br\s*/?>", "\n", value or "", flags=re.I)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    out = [line.strip() for line in text.split("\n")]
    while out and not out[0]:
        out.pop(0)
    while out and not out[-1]:
        out.pop()
    return out


def paragraph(value):
    return "<br>\n".join(html.escape(line) for line in lines(value))


def pairs(value):
    """'word|meaning|word|meaning|' -> [(word, meaning), ...]."""
    parts = [html.unescape(p).strip() for p in (value or "").split("|")]
    if len(parts) % 2:
        parts.append("")
    return [(a, b) for a, b in zip(parts[::2], parts[1::2]) if a or b]


def sanitize_filename(name):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", name).strip("_")


def assign_filenames(songs):
    """Give every song its own page. Where several songs share a name, the last
    one keeps the plain filename (the page that existing links already open)."""
    groups = defaultdict(list)
    for song in songs:
        groups[sanitize_filename(song["Name"]).lower() or "song"].append(song)
    reserved = {"index", "credits", "composers", "compositions", "ragas", "languages", "notation", "ssp", "ssp_songs",
                "pap", "shataka"} | books.INDEXES
    if reserved & set(groups):
        raise SystemExit("A song name clashes with a site page")
    used = set(groups) | reserved
    for key, group in groups.items():
        base = sanitize_filename(group[-1]["Name"]) or "song"
        group[-1]["file"] = base + ".html"
        number = 2
        for song in group[:-1]:
            while f"{base}-{number}".lower() in used:
                number += 1
            used.add(f"{base}-{number}".lower())
            song["file"] = f"{base}-{number}.html"


def tidy_label(value):
    text = clean(value).lower()
    return " ".join(w[:1].upper() + w[1:] for w in text.split())


def merge_spellings(songs, column):
    """Treat 'khanda chApu' and 'Khanda Chapu' as one value, shown the way it
    is most often spelled."""
    def key(value):
        return re.sub(r"[^a-z]", "", value.lower()).replace("sh", "s")

    seen = defaultdict(Counter)
    for song in songs:
        label = tidy_label(song[column])
        if label:
            seen[key(label)][label] += 1
    for song in songs:
        label = tidy_label(song[column])
        song[column.lower()] = seen[key(label)].most_common(1)[0][0] if label else ""


def without_exact_duplicates(songs):
    """Leave one entry where the same composer has identical lyrics twice. The
    other copy's address redirects to the one that is kept."""
    def text(song):
        return tuple("".join(" ".join(lines(song[c])).split()).lower()
                     for c in ("Pallavi", "Anupallavi", "Charanam"))

    def filled(song):
        return sum(1 for value in song.values() if value)

    best = {}
    for song in songs:
        key = (song["composer"], text(song), song["file"] if "added" in song else "")
        # Prefer the fuller record; on a tie, the later one (plain filename).
        if key not in best or filled(song) >= filled(best[key]):
            best[key] = song
    kept = {id(song) for song in best.values()}
    for song in songs:
        if id(song) not in kept:
            song["redirect"] = best[(song["composer"], text(song), "")]["file"]
    return [song for song in songs if id(song) in kept]


def add_kannada_names(songs, field, column):
    """Give each composer or raga its most often used Kannada spelling."""
    seen = defaultdict(Counter)
    for song in songs:
        name = clean(song[column])
        if song[field] and name:
            seen[song[field]][name] += 1
    fixed = {name: kannada for name, _, kannada in FEATURED} if field == "composer" else {}
    if field == "composer":
        fixed.update(KANNADA_SPELLINGS)
    for song in songs:
        common = seen[song[field]].most_common(1)
        song[field + "_kn"] = fixed.get(song[field]) or (common[0][0] if common else "")


def count_songs(n):
    return f"{n:,} song" + ("" if n == 1 else "s")


def both_names(kannada, english):
    """Kannada first, then English, as escaped HTML."""
    first = f'<span lang="kn">{html.escape(kannada)}</span> ' if kannada else ""
    return f'{first}<span class="en">{html.escape(english)}</span>'


def load_songs():
    con = sqlite3.connect(CODE / "songlyrics.db")
    con.row_factory = sqlite3.Row
    # rowid: the editor saves corrected lyrics back to the right row.
    songs = [dict(row) for row in con.execute("SELECT rowid AS _rowid, * FROM songs ORDER BY rowid")]
    con.close()
    # Songs that came with a notation but are not in the database.
    extra = load_notations()["songs"]
    for entry in extra:
        song = dict.fromkeys(songs[0])
        song.update(Name=entry["title"], Namekey=entry["title"], Name_kannada=entry["title_kn"],
                    Composer=entry["composer"], Composer_kannada=entry["composer_kn"],
                    Raga=entry["raga"], Raga_kannada=entry["raga_kn"], Tala=entry["tala"],
                    Lang=entry["language"], Lang_kannada=entry["language_kn"], added=entry, **entry.get("lyrics", {}))
        songs.append(song)
    # Sangita Sampradaya Pradarshini pieces that no song page has.
    songs += ssp.songs(songs[0], [clean(s["Raga"]) for s in songs], COMPOSER_TYPES)
    # Purandara Dasara Kriti Shataka songs that no song page has.
    songs += shataka.songs(songs[0])
    # Songs of the other books typed from scans that no song page has.
    songs += books.songs(songs[0])
    merge_spellings(songs, "Raga")
    merge_spellings(songs, "Tala")
    for song in songs:
        composer = clean(song["Composer"])
        plain = composer.lower()
        song["composer"] = COMPOSERS.get(plain) or tidy_label(composer)
        song["language"] = tidy_label(song["Lang"])
        song["type"] = COMPOSER_TYPES.get(song["composer"], "Krithis")
        song["title"] = clean(song["Namekey"]) or clean(song["Name"])
        song["title_kn"] = clean(song["Name_kannada"])
    add_kannada_names(songs, "composer", "Composer_kannada")
    add_kannada_names(songs, "raga", "Raga_kannada")
    assign_filenames([s for s in songs if "added" not in s])
    used = {s["file"].lower() for s in songs if "file" in s}
    by_file = {}
    for song in songs:
        if "added" in song:
            song.update(file=song["added"]["file"], type=song["added"]["type"])
            if song["file"].lower() in used:
                raise SystemExit(f"notations.json, ssp, shataka or books: {song['file']} is already another song's page")
            used.add(song["file"].lower())
        by_file[song["file"]] = song
    for name in MEANINGS:
        if name not in by_file and name != "_help":
            raise SystemExit(f"meanings_kn.json: there is no page called {name}")
    for notation in load_notations()["notations"]:
        if notation["song"]:
            if notation["song"] not in by_file:
                raise SystemExit(f"notations.json: there is no page called {notation['song']}")
            by_file[notation["song"]].setdefault("notations", []).append(notation)
    ssp.attach(by_file)
    shataka.attach(by_file)
    books.attach(by_file)
    unsung.attach(by_file)
    return songs


# Crawlers that collect text to train AI models. Search engines are welcome.
AI_CRAWLERS = ["GPTBot", "ClaudeBot", "anthropic-ai", "Google-Extended", "Applebot-Extended", "CCBot",
               "meta-externalagent", "FacebookBot", "Bytespider", "Amazonbot", "cohere-ai",
               "cohere-training-data-crawler", "AI2Bot", "Diffbot", "Omgilibot", "ImagesiftBot"]


def robots():
    """Search engines may read everything, AI training crawlers nothing."""
    return ("User-agent: *\nAllow: /\n\n# No AI training\n"
            + "".join(f"User-agent: {name}\n" for name in AI_CRAWLERS)
            + f"Disallow: /\n\nSitemap: {SITE}sitemap.xml\n")


def common_ragas(songs):
    """The site's most used spelling of each raga: {raga_key: (name, Kannada name)}."""
    counts = Counter((s["raga"], s["raga_kn"]) for s in songs if s["raga"])
    known = {}
    for entry, _ in counts.most_common():
        known.setdefault(raga_key(entry[0]), entry)
    return known


def add_ragas(songs):
    """song["ragas"]: every raga the page gives, [(name, Kannada name)]. The page's
    own comes first, then the Kriti Shataka's and the other books', then those added by hand (curation.json,
    "ragas"): dasara padas are sung in many ragas, and the first one is not known."""
    given = json.loads((CODE / "curation.json").read_text(encoding="utf-8")).get("ragas", {})
    by_file = {song["file"]: song for song in songs}
    for name in given:
        if name not in by_file or "redirect" in by_file[name]:
            raise SystemExit(f"curation.json, ragas: there is no page called {name}")
    known = common_ragas(songs)
    for song in songs:
        ragas = [(song["raga"], song["raga_kn"])] if song["raga"] else []
        # "Pantuvarali - Kama Vardhani" is Pantuvarali too.
        own = {raga_key(part) for r, _ in ragas for part in r.split(" - ")}
        for name, kannada in ([r for r in books.ragas(song) if raga_key(r[0]) not in own]
                              + [shataka.raga(d) for d in song.get("shataka", [])]
                              + [(r["name"], r["name_kn"]) for r in given.get(song["file"], [])]):
            entry = known.setdefault(raga_key(name), (name, kannada))
            if raga_key(entry[0]) not in {raga_key(r) for r, _ in ragas}:
                ragas.append(entry)
        song["ragas"] = ragas
        if ragas:
            song["raga"], song["raga_kn"] = ragas[0]


def youtube_link(text):
    """The plain address of a YouTube video, from any form of its link (a share
    link, a short, a phone link); a start time is kept, the rest is dropped."""
    text = text.strip()
    url = urlsplit(text if "//" in text else "https://" + text)
    host, query = (url.hostname or "").lower(), parse_qs(url.query)
    parts = [p for p in url.path.split("/") if p]
    video = ""
    if host == "youtu.be" and parts:
        video = parts[0]
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        if parts == ["watch"]:
            video = query.get("v", [""])[0]
        elif len(parts) > 1 and parts[0] in ("shorts", "embed", "live"):
            video = parts[1]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
        raise ValueError(f"not a link to a YouTube video: {text}")
    start = (query.get("t") or query.get("start") or [""])[0]
    return f"https://www.youtube.com/watch?v={video}" + (f"&t={start}" if re.fullmatch(r"[0-9hms]+", start) else "")


def add_videos(songs):
    """song["videos"]: its YouTube videos, [{url, by}], from curation.json ("videos")."""
    given = json.loads((CODE / "curation.json").read_text(encoding="utf-8")).get("videos", {})
    by_file = {song["file"]: song for song in songs}
    for name, videos in given.items():
        if name not in by_file or "redirect" in by_file[name]:
            raise SystemExit(f"curation.json, videos: there is no page called {name}")
        try:
            by_file[name]["videos"] = [{"url": youtube_link(v["url"]), "by": clean(v.get("by"))} for v in videos]
        except ValueError as error:
            raise SystemExit(f"curation.json, videos: {name}: {error}")


def add_audio(songs):
    """song["audio"]: its page on sangeethapriya.org, from curation.json ("sangeethapriya")."""
    given = json.loads((CODE / "curation.json").read_text(encoding="utf-8")).get("sangeethapriya", {})
    by_file = {song["file"]: song for song in songs}
    for name, url in given.items():
        if name not in by_file or "redirect" in by_file[name]:
            raise SystemExit(f"curation.json, sangeethapriya: there is no page called {name}")
        if not re.fullmatch(r"https://www\.sangeethapriya\.org/kritis/\d+", url.strip()):
            raise SystemExit(f"curation.json, sangeethapriya: {name}: not a composition page: {url}")
        by_file[name]["audio"] = url.strip()


def raga_names(song):
    """'ಕಲ್ಯಾಣಿ / ಮೋಹನ', for the lists."""
    return " / ".join(kannada or name for name, kannada in song["ragas"])


def raga_counts(listed):
    """Songs in each raga, and each raga's Kannada name. A song with several counts in each."""
    ragas = [entry for s in listed for entry in s["ragas"]]
    return Counter(name for name, _ in ragas), dict(ragas)


SECTIONS = [
    # English heading, Kannada heading, lyric column, meaning prefix
    ("Pallavi", "ಪಲ್ಲವಿ", "Pallavi", "Pa"),
    ("Anupallavi", "ಅನುಪಲ್ಲವಿ", "Anupallavi", "An"),
    ("Charanam", "ಚರಣ", "Charanam", "Ch"),
]


def verses(value):
    """Split a Charanam into verses: at blank lines, else after ||1|| marks."""
    text = "\n".join(lines(value))
    if "\n\n" not in text:
        text = re.sub(r"(\|\|\s*[0-9\u0ce6-\u0cef]+\s*\|\|)\n", r"\1\n\n", text)
    return [v for v in re.split(r"\n\s*\n", text) if v.strip()]


def load_curation(songs):
    """Apply curation.json, failing loudly if it names something that is gone."""
    data = json.loads((CODE / "curation.json").read_text(encoding="utf-8"))
    by_file = {song["file"]: song for song in songs}

    def find(name):
        if name not in by_file:
            raise SystemExit(f"curation.json: there is no page called {name}")
        return by_file[name]

    for name, target in data.get("duplicates", {}).items():
        find(name).update(listed=False, redirect=find(target)["file"])
    for name, title in data.get("titles", {}).items():
        find(name)["title"] = title
    for name, title in data.get("titles_kn", {}).items():
        song = find(name)
        for piece in song.get("books", []) + song.get("shataka", []):  # for the book's own list of songs
            if piece["title"] == song["title_kn"]:
                piece["title"] = title
        song["title_kn"] = title
    for entry in data.get("alternate", []):
        page_song, other = find(entry["page"]), find(entry["from"])
        page_song.setdefault("alternates", []).append(other)
        other["listed"] = False
        other["redirect"] = page_song["file"]
    for entry in data.get("raga", []):
        for name in entry["pages"]:
            find(name).update(raga=entry["name"], raga_kn=entry["name_kn"])
    for kind, names in data.get("type", {}).items():
        if kind not in TYPES:
            raise SystemExit(f"curation.json: unknown type {kind}")
        for name in names:
            find(name)["type"] = kind
    for entry in data.get("highlight", []):
        song = find(entry["page"])
        for column in ("Charanam", "Charanam_kannada"):
            count = len(verses(song[column]))
            if count and not all(1 <= n <= count for n in entry["verses"]):
                raise SystemExit(f"curation.json: {entry['page']} has {count} verses in {column}")
        song["highlight"] = entry


# Lyrics checked by hand, by page and column (the editor adds to it).
LYRICS_CHECKS = checking.lyrics_checks()
MEANINGS = json.loads((CODE / "meanings_kn.json").read_text(encoding="utf-8"))


RAGA_SCALES = json.loads((CODE / "ragas.json").read_text(encoding="utf-8"))["ragas"]
SCALE_LETTERS = {"S": "ಸ", "R": "ರಿ", "G": "ಗ", "M": "ಮ", "P": "ಪ", "D": "ದ", "N": "ನಿ"}
SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def scale_notes(notes):
    """['S', 'R2', "S'", 'N3,'] -> Kannada swaras with the variant below and
    a dot above an upper note, below a lower one."""
    out = []
    for note in notes:
        octave = "t" if note.endswith("'") else "l" if note.endswith(",") else ""
        body = "/".join(SCALE_LETTERS[n[0]] + n[1:].translate(SUBSCRIPTS) for n in note.strip("',").split("/"))
        out.append(f'<span class="{octave}">{body}</span>' if octave else f"<span>{body}</span>")
    return " ".join(out)


def scale_below(song):
    """The scale is given only above the notation, not above the lyrics too."""
    return bool(song.get("shataka") or (song.get("books") and not song.get("ssp")))


def scale_block(song):
    """Arohanam and avarohanam under the facts (code/ragas.json); for a song
    with SSP notation, the mūrcchana SSP gives (code/ssp/murcchana.json)."""
    if song.get("ssp"):
        given = ssp.murcchana_block(song)
        if given:
            return given
    ragas = song["ragas"]
    if song.get("shataka") or song.get("books"):
        # The sections of the Kriti Shataka and the other books give the scale of their own raga; this is for the others.
        own = {raga_key(shataka.raga(d)[0]) for d in song.get("shataka", [])}
        own |= {raga_key(books.raga(d)[0]) for d in song.get("books", []) if d["arohana"]}
        ragas = [r for r in ragas if raga_key(r[0]) not in own]
    elif len(ragas) < 2:
        return raga_scale(song["raga"])
    # Several ragas: each scale under the name of its raga.
    scales = [(name, kannada, raga_scale(name)) for name, kannada in ragas]
    return "\n".join(f'<h2 class="scale-raga">{both_names(kannada, name)}</h2>\n{scale}'
                     for name, kannada, scale in scales if scale)


def raga_scale(raga):
    rows = []
    entries = RAGA_SCALES.get(raga, [])
    # Where SSP's mūrcchana was chosen by hand (code/ragas_checked.json), it is shown as on SSP pages.
    chosen = [e["ssp"] for e in entries if e.get("ssp")]
    if chosen:
        return ssp.murcchana_html(chosen)
    for entry in entries:
        # The name, where the page's raga is not simply this one ("Malavi - Saveri").
        name = (f'<span class="en">{html.escape(entry["raga"])}</span> '
                if len(entries) > 1 or raga_key(entry["raga"]) != raga_key(raga) else "")
        for label, key in (("ಆರೋಹಣ", "a"), ("ಅವರೋಹಣ", "av")):
            rows.append(f'<div><dt lang="kn">{name if key == "a" else ""}{label}</dt>'
                        f'<dd><span class="notes" lang="kn">{scale_notes(entry[key])}</span> '
                        f'<span class="en">{html.escape(" ".join(entry[key]))}</span></dd></div>')
        rows.append(f'<p class="hint">{html.escape(" · ".join(entry["sources"]))}</p>')
    return f'<dl class="scale">{"".join(rows)}</dl>' if rows else ""


def load_notations():
    return json.loads((CODE / "notations.json").read_text(encoding="utf-8"))


SHORT_SWARA = {"ಸಾ": "ಸ", "ರೀ": "ರಿ", "ಗಾ": "ಗ", "ಮಾ": "ಮ", "ಪಾ": "ಪ", "ದಾ": "ದ", "ನೀ": "ನಿ"}
LONG_SWARA = {short: long for long, short in SHORT_SWARA.items()}


# Geethams where Shivkumar's "-" is a held beat, not a space: each anga only
# adds up with it ("D D P | P - | P M" in Triputa). Elsewhere it only spaces
# the swaras, and his ";" and "," are the held beats.
DASH_IS_A_BEAT = {f"varnams__{name}-geetham" for name in (
    "padumanabha", "reresrirama-arabhi", "kundagoura", "kerayaneeranu", "kamalajathala-kalyani")}


def is_syllable(note):
    # Swaras in brackets are another way to sing the ones above, not sahitya.
    return note.get("w", "-") != "-" and not note.get("w", "").startswith("(")


def even_speed(notes, by_syllable, dash_beats=False):
    """The Kannada notation at one speed for each syllable of the sahitya, or from
    bar to bar in a line without one: every swara and dot of that part takes the
    same time, the fastest in it, so the beats can be counted. A swara
    held for two of those is written long (ಸಾ), and each one more is a dot. His "-"
    takes no time and only groups the swaras: it is shown, and the underline breaks
    there; with dash_beats it holds
    the swara before it one beat more (a dot where none comes before it in the
    part). The fastest speed so made
    is one underline: swaras under two lines are a quick phrase sung inside the beat,
    and stay as they are."""
    out, part = [], []

    def flush():
        lengths = [Fraction(0) if n["s"] == "-" else
                   Fraction(2 if n["s"] in SHORT_SWARA else 1, 2 ** n.get("u", 0)) for n in part]
        if dash_beats:
            held = None         # the swara a "-" holds on
            for i, note in enumerate(part):
                if note["s"] != "-":
                    held = i if note.get("u", 0) < 2 else None
                elif held is not None:
                    lengths[held] += Fraction(1, 2 ** note.get("u", 0))
                else:
                    part[i] = {**note, "s": "."}
                    lengths[i] = Fraction(1, 2 ** note.get("u", 0))
                    held = None
        timed, phrase = [], Fraction(0)     # a quick phrase counts as one length
        for note, length in zip(part, lengths):
            if note.get("u", 0) >= 2:
                phrase += length
            elif length:
                timed += [phrase, length]
                phrase = Fraction(0)
        timed.append(phrase)
        speed = 0
        while speed < 1 and any((length * 2 ** speed).denominator > 1 for length in timed):
            speed += 1
        spaced = False
        for note, length in zip(part, lengths):
            if note["s"] == "-" and not dash_beats:     # shown, with no line under it
                out.append({**note, "u": 0})
                spaced = False
                continue
            if note.get("u", 0) >= 2:
                out.append({**note, "g": note.get("g") or spaced})
                spaced = False
                continue
            slots = int(length * 2 ** speed)
            if not slots:
                spaced = spaced or note.get("g")
                continue
            first = {**note, "u": speed, "g": note.get("g") or spaced}
            spaced = False
            if note["s"] != ".":
                short = SHORT_SWARA.get(note["s"], note["s"])
                first["s"] = LONG_SWARA.get(short, short) if slots > 1 else short
                slots = max(slots - 2, 0) if slots > 1 else 0
            else:
                slots -= 1
            out.append(first)
            out.extend({"s": ".", "u": speed} for _ in range(slots))
        part.clear()

    for note in notes:
        if "bar" in note:
            flush()
            out.append(note)
        else:
            if by_syllable and is_syllable(note):
                flush()
            part.append(note)
    flush()
    return out


def written_notation(name, kannada):
    """A notation from code/kannada, every syllable under its swara: in Kannada,
    at one speed for each syllable and grouped by syllable, or as the original has it."""
    data = json.loads((CODE / "kannada" / f"{name}.json").read_text(encoding="utf-8"))
    return "\n".join(html for html in written_blocks(data, kannada, name) if html)


def written_blocks(data, kannada, name=""):
    """The HTML of each block of a code/kannada notation ("" for none), with a
    tick beside each section checked by hand."""
    ticks = checking.section_ticks(data["blocks"], data.get("checks"))
    swara, sung, speed = ("s", "w", "u") if kannada else ("e", "ew", "eu")

    def cell(note, below=True):
        classes = "c" + ({1: " hi", -1: " lo"}.get(note.get("o"), "") if kannada else "")
        classes += f" u{note[speed]}" if note.get(speed) else ""
        below = f'<i>{html.escape(note[sung])}</i>' if below and note.get(sung) else ""
        return f'<span class="{classes}"><b>{html.escape(note[swara])}</b>{below}</span>'

    out = []
    for n, block in enumerate(data["blocks"]):
        tick = ticks.get(n, "")
        if "heading" in block:
            out.append(f'<h4>{html.escape(block["heading" if kannada else "heading_en"])}{tick}</h4>')
        elif "note" in block:
            # "Not yet checked": not once every section is.
            checked = checking.all_checked(data["blocks"], data.get("checks"))
            out.append(f'<p class="hint">{html.escape(block["note"])}</p>' if kannada and not checked else "")
        else:
            # In Kannada the swaras of one syllable are underlined together, with the
            # syllable below them all; without sahitya, and in English, they keep the
            # original's spacing. A group stays whole on a narrow screen.
            # One syllable under a line of swaras is a stray, not sahitya.
            by_syllable = kannada and sum(map(is_syllable, block["notes"])) > 1
            notes = (even_speed(block["notes"], by_syllable, name in DASH_IS_A_BEAT)
                     if kannada else block["notes"])
            groups = []        # [swaras, syllable], or a bar line
            for note in notes:
                if "bar" in note:
                    groups.append(f'<span class="bar-line">{note["bar"]}</span>')
                else:
                    starts = is_syllable(note) if by_syllable else note.get("g")
                    if starts or not groups or isinstance(groups[-1], str):
                        groups.append(["", note.get("w", "") if by_syllable else ""])
                    groups[-1][0] += cell(note, not by_syllable)
            items = []         # a bar stays on the line of the group it closes
            for g in groups:
                if isinstance(g, str):
                    items.append(f'<span class="tie">{items.pop()}{g}</span>' if items else g)
                else:
                    items.append(f'<span class="group syl"><span class="sw">{g[0]}</span>'
                                 f'<i>{html.escape(g[1])}</i></span>' if by_syllable
                                 else f'<span class="group">{g[0]}</span>')
            line = "".join(items)
            only = "" if any(sung in note for note in block["notes"]) else " only"
            # A section with no heading has its tick above its first line.
            out.append((f'<p class="hint">{tick}</p>\n' if tick else "") +
                       f'<div class="swaras{only}"><span class="label">{block["label"]}</span>'
                       f'<div class="notes">{line}</div></div>')
    return out


FILE_LABELS = {"htm": "Web page", "pdf": "PDF", "doc": "Word"}


# Shivkumar's own files are linked where he keeps them; no copies are kept here.
SHIVKUMAR = "https://www.shivkumar.org/music/"
# Named in notations.json, but not on his site (checked December 2026).
NOT_ON_HIS_SITE = {"Nannukannathalli.htm", "varnams__ChaarukesiVarnam.htm", "varnams__ChaarukesiVarnam.pdf"}


def notation_links(notation):
    files = notation["files"]
    links = [f'<a href="{SHIVKUMAR}{quote(files[kind].replace("__", "/"))}" target="_blank" rel="noopener">{label}</a>'
             for kind, label in FILE_LABELS.items() if kind in files and files[kind] not in NOT_ON_HIS_SITE]
    return " · ".join(links)


def notation_name(notation):
    """The name of its file in code/kannada: that of the web page, else the PDF."""
    return (notation["files"].get("htm") or notation["files"].get("pdf") or "").rsplit(".", 1)[0]


def notation_block(song, kannada):
    """Shivkumar's notation in one script, or "" if the song has none."""
    if not song.get("notations"):
        return ""
    out = []
    for notation in song["notations"]:
        name = notation_name(notation)
        written = name and (CODE / "kannada" / f"{name}.json").exists()
        if written:
            out.append(f'<div class="written" lang="{"kn" if kannada else "en"}">\n{written_notation(name, kannada)}</div>')
        audio = "".join(f' · <a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">Audio</a>'
                        for url in notation["audio"][:1])
        if not notation["files"]:
            out.append("<p>The notation file on shivkumar.org is empty.</p>" + (f"<p>{audio[3:]}</p>" if audio else ""))
            continue
        out.append(f'<p>{"Original" if written else "English"}: {notation_links(notation)}{audio}</p>')
    out.append('<p class="hint">Notation by <a href="https://www.shivkumar.org/music/" target="_blank" '
               'rel="noopener">Shivkumar Kalyanaraman</a></p>')
    # Beside the SSP notation, Shivkumar's is a variant reading (ಪಾಠಾಂತರ).
    heading = (("ಪಾಠಾಂತರ" if kannada else "Variant notation") if song.get("ssp")
               else ("ಸ್ವರಲಿಪಿ" if kannada else "Notation"))
    return f'<section class="notation">\n<h2>{heading}</h2>\n' + "\n".join(out) + "\n</section>"


# Tab names for the sources of notation.
SOURCE_NAMES = {"SSP": ("ಪ್ರದರ್ಶಿನಿ", "SSP"), "PAP": ("ಪ್ರಥಮಾಭ್ಯಾಸ", "PAP"),
                "shataka": ("ಶತಕ", "Shataka")}


def version_tabs(song):
    """One tab for each language and source of notation: the lyrics, then the notation.
    All the Kannada tabs come first."""
    tabs = []
    for script, kannada in (("kn", True), ("en", False)):
        def lyrics(of, heading=None):
            return lyrics_block(of, script, heading)

        def headed(other):
            heading_kn, heading = other.get("headings", ("ಪರ್ಯಾಯ ಸಾಹಿತ್ಯ", "Alternate lyrics"))
            return lyrics(other, heading_kn if kannada else heading)

        others = [a for a in song.get("alternates", []) if not (a.get("shataka") or a.get("book"))]
        usual = "\n".join(b for b in [lyrics(song)] + [headed(a) for a in others] if b)
        book_lyrics = "\n".join(b for b in [headed(a) for a in song.get("alternates", []) if a.get("shataka")] if b)
        sources = [(book, kn_part if kannada else en_part, usual) for book, kn_part, en_part in ssp.parts(song)]
        if song.get("shataka"):
            sources.append(("shataka", shataka.part(song, kannada), book_lyrics or usual))
        for name in dict.fromkeys(d["book_name"] for d in song.get("books", [])):
            own = "\n".join(b for b in [headed(a) for a in song.get("alternates", []) if a.get("book") == name] if b)
            sources.append((name, books.part(song, name, kannada), own or usual))
        if song.get("notations"):
            sources.append(("shivkumar", notation_block(song, kannada), usual))
        for source, notes, words in sources or [("", "", usual)]:
            if not (notes or words):
                continue
            label = "ಕನ್ನಡ" if kannada else "English"
            if source and source != "shivkumar":   # that tab is named by language only
                label += " · " + {**SOURCE_NAMES, **books.TAB_NAMES}[source][0 if kannada else 1]
            tabs.append((f"{script}-{source.lower()}" if source else script, script, label,
                         "\n".join(b for b in [words, notes] if b)))
    if not tabs:
        return "" if song.get("ssp") else "<p>The lyrics for this song have not been added yet.</p>"
    buttons = "".join(f'<button type="button" role="tab" id="tab-{key}" aria-controls="v-{key}" data-lang="{script}" '
                      f'lang="{script}">{label}</button>' for key, script, label, _ in tabs)
    panels = "\n".join(f'<div class="version" role="tabpanel" id="v-{key}" aria-labelledby="tab-{key}" data-lang="{script}">\n'
                       f'{content}\n</div>' for key, script, _, content in tabs)
    return f'<div class="versions" role="tablist" aria-label="Language and source" hidden>{buttons}</div>\n{panels}'


def has_notation(song):
    """Shivkumar's notation, SSP's, the Kriti Shataka's or another book's."""
    return bool(song.get("notations") or song.get("ssp") or song.get("shataka") or song.get("books"))


def is_checked(song):
    """A song whose Kannada notation has been gone over by hand."""
    for notation in song.get("notations", []):
        path = CODE / "kannada" / f"{notation_name(notation)}.json"
        if notation_name(notation) and path.exists():
            with open(path, encoding="utf-8") as handle:
                if '"checked": true' in handle.readline():
                    return True
    return False


def notation_section(listed):
    """For the home page: the songs whose notation has been checked, and a way to the rest."""
    notated = [s for s in listed if has_notation(s)]
    checked = sorted((s for s in notated if is_checked(s)), key=lambda s: s["title"].lower())
    chips = "".join(
        f'<li><a href="{s["file"]}">{both_names(s["title_kn"], s["title"])}'
        f' <small>{html.escape(raga_names(s))}</small></a></li>' for s in checked)
    return f"""<section><h2>Notation</h2>
<p class="hint" lang="kn">ಕನ್ನಡ ಮತ್ತು ಇಂಗ್ಲಿಷ್ ಸ್ವರಲಿಪಿ, ಸಾಹಿತ್ಯದ ಅಕ್ಷರಗಳ ಕೆಳಗೆ.</p>
<ul class="chips">{chips}</ul>
<p class="hint"><a href="notation.html">{len(notated) - len(checked)} more songs with notation &rsaquo;</a></p>
<p class="hint"><a href="ssp_songs.html"><span lang="kn">ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿಯ {sum(1 for s in listed if from_book(s, "SSP"))} ರಚನೆಗಳು</span>, with gamakas: search &rsaquo;</a></p>
<p class="hint"><a href="pap.html"><span lang="kn">ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು: {pieces_from(listed, "PAP")} ರಚನೆಗಳು</span>: gitams, nottuswarams, kirtanams for beginners &rsaquo;</a></p>
<p class="hint"><a href="shataka.html"><span lang="kn">{shataka.BOOK_KN}: {pieces_from_shataka(listed)} ದೇವರನಾಮಗಳು</span>, lyrics and notation &rsaquo;</a></p>
<p class="hint"><a href="{melamalika.WORKS["MRM"]["file"]}"><span lang="kn">72 ಮೇಳ ರಾಗಮಾಲಿಕೆ – ಮಹಾ ವೈದ್ಯನಾಥ ಅಯ್ಯರ್</span>, notation of all 72 melas &rsaquo;</a></p>
<p class="hint"><a href="{melamalika.WORKS["BMK"]["file"]}"><span lang="kn">ಬಾಹತ್ತರ ಮೇಳಕರ್ತಾ – ಲಾವಣಿ ವೆಂಕಟ ರಾವ್ (ಮರಾಠಿ)</span>, notation of all 72 melas &rsaquo;</a></p>
<p class="hint"><a href="notation.html#books"><span lang="kn">ಇನ್ನೂ {len(books.BOOKS)} ಪುಸ್ತಕಗಳ {pieces_from_books(listed)} ರಚನೆಗಳು</span>, lyrics and notation &rsaquo;</a></p>
</section>"""


def notation_page(listed):
    """Every song with a notation, searchable, and the exercises that belong to no song."""
    rows = []
    for song in sorted(listed, key=lambda s: s["title"].lower()):
        if has_notation(song):
            details = " · ".join(v for v in (song["composer_kn"] or song["composer"], raga_names(song)) if v)
            rows.append(f'<li><a href="{song["file"]}">{both_names(song["title_kn"], song["title"])}'
                        f'<small>{html.escape(details)}</small></a></li>')
    exercises = "".join(
        f'<li>{html.escape(n["title"].title() if n["title"].isupper() else n["title"])}: {notation_links(n)}</li>'
        for n in load_notations()["notations"] if not n["song"])
    return f"""<section><h2>Notation</h2>
<p class="hint">{len(rows)} songs: {sum(1 for s in listed if s.get("notations"))} notated by <a href="https://www.shivkumar.org/music/">Shivkumar Kalyanaraman</a>,
{sum(1 for s in listed if from_book(s, "SSP"))} from <a href="ssp.html"><i>Sangita Sampradaya Pradarshini</i></a>,
{sum(1 for s in listed if from_book(s, "PAP"))} from <a href="pap.html"><i>Prathamabhyasa Pustakamu</i></a>,
{sum(1 for s in listed if s.get("shataka"))} from <a href="shataka.html"><i>{shataka.BOOK_EN}</i></a>,
{sum(1 for s in listed if any(d["book_name"] in books.BOOKS for d in s.get("books", [])))} from <a href="#books">other books</a>.</p>
<div class="search"><input id="nq" type="search" placeholder="Search title, raga or lyrics" aria-label="Search songs with notation" autocomplete="off" enterkeyhint="search"></div>
<p class="hint" id="nstatus" aria-live="polite"></p>
<ul class="notated">{"".join(rows)}</ul></section>
<section><h2>Exercises</h2><ul class="exercises">{exercises}</ul></section>
<section><h2 lang="kn">{shataka.BOOK_KN}</h2>
<p><a href="shataka.html">{pieces_from_shataka(listed)} songs of Purandara Dasa from {shataka.AUTHOR_EN}'s
<i>{shataka.BOOK_EN}</i> (1964), lyrics and notation &rsaquo;</a></p></section>
<section><h2 lang="kn">72 ಮೇಳ ರಾಗಮಾಲಿಕೆ</h2>
<p><a href="{melamalika.WORKS["MRM"]["file"]}">Maha Vaidyanatha Iyer's ragamalika in all 72 mela ragas, lyrics and notation &rsaquo;</a></p>
<p><a href="{melamalika.WORKS["BMK"]["file"]}">Lavani Venkata Rao's Bahattara Melakarta, the Marathi ragamalika before it &rsaquo;</a></p></section>
{books.list_html()}
<section><h2 lang="kn">ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ</h2>
<p><a href="ssp.html">{pieces_from(listed, "SSP")} compositions from Subbarama Dikshitar's
<i>Sangita Sampradaya Pradarshini</i> (1904), with gamakas &rsaquo;</a></p>
<p><a href="ssp_songs.html">ಹುಡುಕಿ <span class="en">Search the compositions with SSP notation</span> &rsaquo;</a></p></section>
<section><h2 lang="kn">ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು</h2>
<p><a href="pap.html">{pieces_from(listed, "PAP")} compositions from Subbarama Dikshitar's
<i>Prathamabhyasa Pustakamu</i> (1905), his book for beginners: gitams, nottuswarams, kirtanams, varnams and
padams, with gamakas &rsaquo;</a></p></section>"""


def lyrics_block(song, script, heading=None):
    kannada = script == "kn"
    suffix = "_kannada" if kannada else ""
    present = [s for s in SECTIONS if lines(song[s[2] + suffix])]
    if not present:
        return ""
    # Many songs keep the entire text in one column; "Charanam" would mislead.
    whole_song = [s[2] for s in present] == ["Charanam"] and not lines(song["Pallavi"])
    heading = heading or ("ಸಾಹಿತ್ಯ" if kannada else "Lyrics")
    mark = song.get("highlight")
    checks = LYRICS_CHECKS.get(song["file"], {})
    whole_tick = checking.tick(checks.get("Charanam" + suffix), kannada) if whole_song else ""
    out = [f'<section class="lyrics {script}" lang="{"kn" if kannada else "en"}">',
           f"<h2>{heading}{whole_tick}</h2>"]
    if mark:
        note = mark.get("note_kn" if kannada else "note", "")
        out.append(f'<p class="note">{html.escape(note)}</p>')
    if song.get("from_notation") and song["from_notation"]["note"]:
        out.append(f'<p class="hint">{song["from_notation"]["note_kn" if kannada else "note"]}</p>')
    for english, kannada_name, column, _ in present:
        if not whole_song:
            out.append(f"<h3>{kannada_name if kannada else english}"
                       f"{checking.tick(checks.get(column + suffix), kannada)}</h3>")
        if mark and column == "Charanam":
            for number, verse in enumerate(verses(song[column + suffix]), 1):
                sung = " sung" if number in mark["verses"] else ""
                out.append(f'<p class="verse{sung}">{paragraph(verse)}</p>')
        else:
            out.append(f"<p>{paragraph(song[column + suffix])}</p>")
    out.append("</section>")
    return "\n".join(out)


def meaning_block(song):
    """The Kannada meaning, then the English one below it."""
    added = MEANINGS.get(song["file"], {})
    given = added.get("en", {})

    def block(title, lang, summary, parts):
        out = []
        for heading, meaning, words in parts:
            if not (meaning or words):
                continue
            out.append(f"<h3>{heading}</h3>")
            if meaning:
                out.append(f"<p>{meaning}</p>")
            if words:
                rows = "".join(f"<dt>{html.escape(w)}</dt><dd>{html.escape(m)}</dd>" for w, m in words)
                out.append(f"<details><summary>{summary}</summary><dl>{rows}</dl></details>")
        if not out:
            return ""
        return f'<section class="meaning" lang="{lang}">\n<h2>{title}</h2>\n' + "\n".join(out)

    kannada = block("ಅರ್ಥ", "kn", "ಪದಗಳ ಅರ್ಥ",
                    [(name, paragraph(added.get("kn", {}).get(column)), added.get("words", {}).get(column))
                     for _, name, column, _ in SECTIONS])
    english = block("Meaning", "en", "Word by word",
                    [(name, paragraph(song[prefix + "Meaning"] or given.get(column)), pairs(song[prefix + "WMeaning"]))
                     for name, _, column, prefix in SECTIONS])
    if english and added.get("source"):
        english += f'\n<p class="hint">Meaning: {html.escape(added["source"])}</p>'
    return "\n".join(part + "\n</section>" for part in (kannada, english) if part)


def recordings_block(song):
    items = []
    for artist, url in pairs(song["Links"]):
        if re.match(r"https?://", url):
            items.append(f'<li><a href="{html.escape(url, quote=True)}" rel="noopener" target="_blank">'
                         f"{html.escape(artist or 'Recording')}</a></li>")
    if not items:
        return ""
    return '<section class="recordings">\n<h2>Recordings</h2>\n<ul>' + "".join(items) + "</ul>\n</section>"


YOUTUBE_ICON = ('<svg class="yt" viewBox="0 0 28 20" aria-hidden="true"><rect width="28" height="20" rx="5" fill="#f00"/>'
                '<path d="M11 5.5v9l8-4.5z" fill="#fff"/></svg>')


# Haridasa songs are sung in many tunes, so a video's raga is often not the one printed.
DASA_COMPOSERS = {"Purandara Dasa", "Kanaka Dasa", "Lalita Dasar"}
RAGA_NOTE = ('<p class="hint"><span lang="kn">ದಾಸರ ಪದಗಳನ್ನು ಬೇರೆ ಬೇರೆ ರಾಗಗಳಲ್ಲಿ ಹಾಡುವ ರೂಢಿಯಿದೆ: ವೀಡಿಯೊದ ರಾಗವು ಇಲ್ಲಿ ಕೊಟ್ಟಿರುವ ರಾಗಕ್ಕಿಂತ ಬೇರೆಯಾಗಿರಬಹುದು.</span><br>'
             'Dasara padagalu are sung in various ragas: the raga in the video may differ from the one given here.</p>')


def videos_block(song):
    """A YouTube icon for each video, with the singer's name where it is given."""
    links = []
    for video in song.get("videos", []):
        by = html.escape(video["by"], quote=True)
        label = f"<span>{by}</span>" if by else '<span lang="kn">ವೀಡಿಯೊ</span>'
        title = "Watch on YouTube" + (f": {by}" if by else "")
        links.append(f'<a href="{html.escape(video["url"], quote=True)}" target="_blank" rel="noopener" '
                     f'title="{title}">{YOUTUBE_ICON}{label}</a>')
    if song.get("audio"):
        links.append(f'<a href="{html.escape(song["audio"], quote=True)}" target="_blank" rel="noopener" '
                     'title="Listen on Sangeethapriya">&#9835;<span><span lang="kn">ಆಡಿಯೋ</span> · Sangeethapriya</span></a>')
    note = RAGA_NOTE if song.get("videos") and song["composer"] in DASA_COMPOSERS else ""
    return f'<p class="videos">{"".join(links)}</p>{note}' if links else ""


def versioned(name):
    """Address of a file in static/ that changes when its contents do, so that
    browsers never run a cached old copy against a new page."""
    text = (CODE / "site" / name).read_text(encoding="utf-8")
    return f"static/{name}?v={hashlib.md5(text.encode('utf-8')).hexdigest()[:8]}"


def print_brand():
    """Seen only on paper: logo and address at the top of the first page, and a
    faint watermark with the address on every page."""
    logo = "static/img/rasarnava.png"
    return f"""<div class="print-head"><img src="{logo}" alt="ರಸಾರ್ಣವ"><span lang="kn">{SITE_TITLE}</span><a href="{MAIN_SITE}">rasarnava.org</a></div>
<div class="print-mark" aria-hidden="true"><img src="{logo}" alt=""><span>rasarnava.org</span></div>"""


def found_as(song):
    """The title and description a search engine shows. People search for the
    name with "lyrics" or "notation", in Kannada or English."""
    written = any(lines(song.get(c + s)) for c in ("Pallavi", "Anupallavi", "Charanam") for s in ("", "_kannada"))
    has = [x for x, there in ((("ಸಾಹಿತ್ಯ", "lyrics"), written), (("ಸ್ವರಲಿಪಿ", "notation"), has_notation(song))) if there]
    kannada, english = " ಮತ್ತು ".join(k for k, _ in has), " and ".join(e for _, e in has)
    title = " | ".join(x for x in (f"{song['title_kn']} {kannada}".strip() if song["title_kn"] else "",
                                   f"{song['title']} {english}".strip()) if x)
    facts = ", ".join(x for x in (f"raga {song['raga']}" if song["raga"] else "",
                                  f"tala {song['tala']}" if song["tala"] else "") if x)
    first = " ".join(l for c in ("Pallavi", "Anupallavi") for l in lines(song.get(c + "_kannada")))
    if len(first) > 110:
        first = first[:110].rsplit(" ", 1)[0] + " …"
    by = "" if song["composer"] == "Unknown" else song["composer"]
    text = f"{song['title']}{by and f' by {by}'}" + (f", {facts}" if facts else "")
    text += f": {english} in Kannada and English." if english else "."
    return title + (by and f" – {by}"), f"{text} {first}".strip()


def page(title, body, scripts, body_class, address=None, description=""):
    """address: the page's own file, "" for the home page, None to leave it out."""
    scripts = ["search.js", "header.js"] + [name for name in scripts if name != "search.js"]
    tags = "".join(f'<script src="{versioned(name)}" defer></script>\n' for name in scripts)
    about = ""
    if address is not None:
        about = f'<link rel="canonical" href="{SITE}{quote(address)}">\n<meta property="og:url" content="{SITE}{quote(address)}">\n'
    about += f'<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:site_name" content="ಸ್ವರಸಾಹಿತ್ಯ Swara Sahitya">\n'
    if description:
        about += (f'<meta name="description" content="{html.escape(description)}">\n'
                  f'<meta property="og:description" content="{html.escape(description)}">\n')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{about}<link rel="stylesheet" href="{versioned("style.css")}">
<script src="{versioned("prefs.js")}"></script>
{tags}</head>
<body class="{body_class}">
{print_brand()}
{body}
{site_footer()}
</body>
</html>
"""


def song_page(song):
    facts = []
    for label, key, filter_name in [("Composer", "composer", "composer"), ("Type", "type", "type"), ("Raga", "raga", "raga"),
                                    ("Tala", "tala", "tala"), ("Language", "language", "lang")]:
        if key == "raga" and len(song["ragas"]) > 1:
            links = "".join(f'<a href="index.html?raga={html.escape(quote(name, safe=""))}">{both_names(kannada, name)}</a>'
                            for name, kannada in song["ragas"])
            facts.append(f'<div class="several"><dt>Ragas</dt><dd>{links}</dd></div>')
        elif song[key]:
            facts.append(f'<div><dt>{label}</dt><dd><a href="index.html?{filter_name}='
                         f'{html.escape(quote(song[key], safe=""))}">{both_names(song.get(key + "_kn", ""), song[key])}</a></dd></div>')
    title_kn = f'<p class="title-kn" lang="kn">{html.escape(song["title_kn"])}</p>' if song["title_kn"] else ""
    crumbs = [(browse_link("composer", song["composer"]), both_names(song.get("composer_kn", ""), song["composer"])),
              (None, html.escape(song["title_kn"] or song["title"]))]
    body = f"""{site_header("", crumbs, sizes=True)}
<main class="song">
<h1>{html.escape(song["title"])}</h1>
{title_kn}
{videos_block(song)}
<dl class="facts">{"".join(facts)}</dl>
{"" if scale_below(song) else scale_block(song)}
{version_tabs(song)}
{ssp.block(song)}
{scale_block(song) if scale_below(song) else ""}
{meaning_block(song)}
{recordings_block(song) if SHOW_RECORDINGS else ""}
</main>"""
    title, description = found_as(song)
    return page(title, body, ["song.js"], "song-page", song["file"], description)


def redirect_page(song):
    target = html.escape(song["redirect"], quote=True)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{target}">
<title>{html.escape(song["title"])}</title>
</head>
<body><p><a href="{target}">This song has moved.</a></p></body>
</html>
"""


def browse_link(name, value):
    return f"index.html?{name}={quote(value, safe='')}"


def browse_sections(listed):
    composers = Counter(s["composer"] for s in listed)
    ragas, kn_raga = raga_counts(listed)
    languages = Counter(s["language"] for s in listed if s["language"])

    about = load_composers()
    pictures = {name: image for name, image, _ in FEATURED}
    for name, info in about.items():
        if "image" in info:
            pictures.setdefault(name, info["image"]["file"])
    # The row: the featured composers, then everyone else with a picture.
    row = [name for name, _, _ in FEATURED if composers[name]]
    row += sorted(set(pictures) - set(row), key=lambda name: (-composers[name], name))
    kn_composer = {s["composer"]: s["composer_kn"] for s in listed}
    tiles = "".join(
        f'<li><a href="{browse_link("composer", name)}">'
        f'<img src="static/img/{pictures[name]}.jpg" alt="" width="300" height="360" loading="lazy">'
        f'<span class="tile-name" lang="kn">{html.escape(kn_composer[name] or name)}</span>'
        f'<span class="en">{html.escape(name)}</span>'
        f'<span class="count">{count_songs(composers[name])}</span></a></li>'
        for name in row)
    # Most songs first.
    others = "".join(
        f'<li><a href="{browse_link("composer", name)}">{both_names(kn_composer[name], name)} <small>{n}</small></a></li>'
        for name, n in sorted(composers.items(), key=lambda item: (-item[1], item[0]))
        if name not in row)
    raga_chips = "".join(
        f'<li><a href="{browse_link("raga", name)}">{both_names(kn_raga[name], name)} <small>{n}</small></a></li>'
        for name, n in ragas.most_common(RAGA_TILES))
    kn_language = {s["language"]: clean(s["Lang_kannada"]) for s in listed}
    big = "".join(
        f'<li><a href="{browse_link("lang", name)}"><span class="script" lang="kn">{kannada}</span>'
        f'<span class="tile-name">{name}</span><span class="count">{count_songs(languages[name])}</span></a></li>'
        for name, kannada in LANGUAGE_TILES.items() if languages[name])
    small = "".join(
        f'<li><a href="{browse_link("lang", name)}">{both_names(kn_language.get(name, ""), name)} <small>{n}</small></a></li>'
        for name, n in languages.most_common() if name not in LANGUAGE_TILES)

    types = Counter(s["type"] for s in listed)
    kinds = "".join(
        f'<li><a href="{browse_link("type", name)}"><span class="script" lang="kn">{kannada}</span>'
        f'<span class="tile-name">{name}</span><span class="count">{count_songs(types[name])}</span></a></li>'
        for name, kannada in TYPES.items() if types[name])

    compositions = f"""<section><h2>Compositions</h2>
<ul class="languages kinds">{kinds}</ul>
</section>"""
    tongues = f"""<section><h2>Languages</h2>
<ul class="languages">{big}</ul>
<ul class="chips">{small}</ul>
</section>"""

    return f"""<div id="browse">
<section><h2>Composers</h2>
<div class="row">
<button type="button" class="arrow prev" aria-label="Previous composers" hidden>&lsaquo;</button>
<ul class="composers scroller">{tiles}</ul>
<button type="button" class="arrow next" aria-label="More composers" hidden>&rsaquo;</button>
</div>
<details><summary>{len(composers) - len(row)} more composers</summary><ul class="chips">{others}</ul></details>
</section>
{compositions}
{notation_section(listed)}
<section><h2>Ragas</h2>
<ul class="chips">{raga_chips}</ul>
<p class="hint">These are the most common. All {len(ragas)} are in the raga menu after you pick anything.</p>
</section>
{tongues}
<p class="all"><a href="index.html?all=1">Browse all {len(listed):,} songs</a></p>
<p class="hint"><a href="credits.html">Picture credits</a></p>
</div>"""


# (page, label) for the menu.
MENU = [("index.html", "ಮುಖಪುಟ"), ("composers.html", "ವಾಗ್ಗೇಯಕಾರರು"), ("compositions.html", "ರಚನೆಗಳು"),
        ("ragas.html", "ರಾಗಗಳು"), ("languages.html", "ಭಾಷೆಗಳು"), ("notation.html", "ಸ್ವರಲಿಪಿ")]


def site_header(current, crumbs=(), sizes=False, search=True):
    """The same top of every page: Rasarnava logo, site name, search, menu and,
    below them, the path back up. crumbs: (address, or None for this page; html)."""
    links = "".join(
        f'<a href="{name}"' + (' aria-current="page"' if name == current else "") + f'>{label}</a>'
        for name, label in MENU)
    find = """<form class="find" action="index.html" role="search">
<input name="q" type="search" placeholder="ಹುಡುಕಿ / Search songs" aria-label="Search all songs" autocomplete="off" enterkeyhint="search">
<ul class="suggest" hidden></ul>
</form>""" if search else ""
    size = """<button type="button" data-size="-1" aria-label="Smaller text">A&minus;</button>
<button type="button" data-size="1" aria-label="Larger text">A+</button>
""" if sizes else ""
    path = ""
    if crumbs:
        steps = "".join(f'<li><a href="{address}">{text}</a></li>' if address else f'<li aria-current="page">{text}</li>'
                        for address, text in [("index.html", "ಮುಖಪುಟ")] + list(crumbs))
        path = f"""
<nav class="crumbs" aria-label="You are here"><ol>{steps}</ol><a class="back" href="index.html" hidden>&larr; ಫಲಿತಾಂಶ</a></nav>"""
    return f"""<header class="bar">
<a class="main-site" href="{MAIN_SITE}" title="rasarnava.org"><span class="logo" role="img" aria-label="ರಸಾರ್ಣವ, rasarnava.org"></span></a>
<a class="brand" href="index.html" lang="kn">{SITE_TITLE}</a>
{find}
<div class="tools">{size}<button type="button" data-theme-toggle aria-label="Light or dark">&#9680;</button></div>
</header>
<nav class="menu" lang="kn">{links}</nav>{path}"""


def site_footer():
    return f"""<footer class="foot">
<a href="index.html" lang="kn">{SITE_TITLE}</a>
<a href="{MAIN_SITE}">rasarnava.org</a>
<a href="https://www.youtube.com/@rasarnav">YouTube</a>
<a href="songs.html"><span lang="kn">ಎಲ್ಲ ಹಾಡುಗಳು</span> All songs</a>
<a href="credits.html">Picture credits</a>
</footer>"""


def menu_pages(listed):
    """One page each for composers, compositions, ragas and languages."""
    sections = browse_sections(listed)

    def section(heading):
        start = sections.index(f"<section><h2>{heading}</h2>")
        return sections[start:sections.index("</section>", start) + len("</section>")]

    about = load_composers()
    pictures = {name: image for name, image, _ in FEATURED}
    composers = Counter(s["composer"] for s in listed)
    kannada = {s["composer"]: s["composer_kn"] for s in listed}
    order = [name for name, _, _ in FEATURED if composers[name]]
    order += sorted(set(composers) - set(order), key=lambda name: (-composers[name], name))
    tiles = []
    for name in order:
        image = pictures.get(name) or about.get(name, {}).get("image", {}).get("file")
        picture = (f'<img src="static/img/{image}.jpg" alt="" loading="lazy">' if image
                   else f'<span class="no-picture" lang="kn">{html.escape((kannada[name] or name)[:1])}</span>')
        tiles.append(
            f'<li><a href="{browse_link("composer", name)}">{picture}'
            f'<span class="tile-name" lang="kn">{html.escape(kannada[name] or name)}</span>'
            f'<span class="en">{html.escape(name)}</span>'
            f'<span class="count">{count_songs(composers[name])}</span></a></li>')

    ragas, kn_raga = raga_counts(listed)
    chips = "".join(
        f'<li><a href="{browse_link("raga", name)}">{both_names(kn_raga[name], name)} <small>{n}</small></a></li>'
        for name, n in sorted(ragas.items(), key=lambda item: (-item[1], item[0])))

    bodies = {
        "composers.html": f'<section><h2>Composers</h2><ul class="composers">{"".join(tiles)}</ul></section>',
        "compositions.html": section("Compositions"),
        "ragas.html": f'<section><h2>Ragas</h2><ul class="chips">{chips}</ul></section>',
        "languages.html": section("Languages"),
        "notation.html": notation_page(listed),
    }
    labels = dict(MENU)
    scripts = {"notation.html": ["notation.js"]}
    for name, body in bodies.items():
        yield name, page(f"{labels[name]} – {SITE_TITLE}",
                         f'{site_header(name, [(None, labels[name])])}\n<main class="home browse">\n{body}\n</main>',
                         scripts.get(name, []), "menu-page")


def from_book(song, book):
    """Song has a piece from this book: "SSP" or "PAP" (Prathamabhyasa Pustakamu)."""
    return any(ssp.book_of(d) == book for d in song.get("ssp", []))


def pieces_from(songs, book):
    return sum(1 for s in songs for d in s.get("ssp", []) if ssp.book_of(d) == book)


def pieces_from_shataka(songs):
    return sum(len(s.get("shataka", [])) for s in songs)


def pieces_from_books(songs):
    return sum(d["book_name"] in books.BOOKS for s in songs for d in s.get("books", []))


def book_page(name, songs):
    places = {data["key"]: song["file"] for song in songs for data in song.get("books", [])}
    titles = {data["key"]: data["title"] for song in songs for data in song.get("books", [])}
    return page(f"{books.BOOKS[name]['kn']} – {SITE_TITLE}",
                f'{book_header(books.BOOKS[name]["kn"])}\n<main class="home browse ssp-index">\n{books.index_body(name, places, titles)}\n</main>',
                [], "menu-page")


def book_header(name):
    """Header of a book's own page, which sits under the notation page."""
    return site_header("notation.html", [("notation.html", "ಸ್ವರಲಿಪಿ"), (None, name)])


def shataka_page(songs):
    places = {data["number"]: song["file"] for song in songs for data in song.get("shataka", [])}
    titles = {data["number"]: data["title"] for song in songs for data in song.get("shataka", [])}
    return page(f"{shataka.BOOK_KN} – {SITE_TITLE}",
                f'{book_header(shataka.BOOK_KN)}\n<main class="home browse ssp-index">\n{shataka.index_body(places, titles)}\n</main>',
                [], "menu-page")


def pap_page(songs):
    pieces = {}
    for song in songs:
        for data in song.get("ssp", []):
            pieces[data["id"]] = (song["file"], song["title_kn"], song["title"])
    return page(f"ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು – {SITE_TITLE}",
                f'{book_header("ಪ್ರಥಮಾಭ್ಯಾಸ ಪುಸ್ತಕಮು")}\n<main class="home browse ssp-index">\n{ssp.pap_index_body(pieces)}\n</main>',
                [], "menu-page")


def ssp_page(songs):
    pieces = {}
    for song in songs:
        for data in song.get("ssp", []):
            pieces[data["id"]] = (song["file"], song["title_kn"], song["title"])
    body = ssp.index_body(pieces)
    return page(f"ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ – {SITE_TITLE}",
                f'{book_header("ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿ")}\n<main class="home browse ssp-index">\n{body}\n</main>', [], "menu-page")


def all_songs_page(listed):
    """Every song as a plain link: the home page's list is made by a script,
    which not every search engine runs."""
    groups = {}
    for song in listed:
        groups.setdefault(song["composer"], []).append(song)
    out = []
    for composer, songs in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        rows = "".join(f'<li><a href="{html.escape(quote(s["file"]))}">{both_names(s["title_kn"], s["title"])}</a></li>'
                       for s in sorted(songs, key=lambda s: s["title"].lower()))
        out.append(f'<details><summary>{both_names(songs[0]["composer_kn"], composer)} ({len(songs)})</summary><ul>{rows}</ul></details>')
    body = f"""{site_header("", [(None, "All songs")])}
<main><h1><span lang="kn">ಎಲ್ಲ ಹಾಡುಗಳು</span> All songs</h1>
<p class="hint">{len(listed):,} songs by composer</p>
{"".join(out)}</main>"""
    return page(f"ಎಲ್ಲ ಹಾಡುಗಳು All songs – {SITE_TITLE}", body, [], "all-songs", "songs.html",
                f"All {len(listed):,} Carnatic songs with lyrics or notation in Kannada and English, by composer.")


def sitemap(files):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{SITE}{quote(f)}</loc></url>\n" for f in files) + "</urlset>\n")


def ssp_songs_page(listed):
    """Only the compositions with SSP notation, searchable as on the notation page."""
    rows = []
    for song in sorted((s for s in listed if from_book(s, "SSP")), key=lambda s: s["title"].lower()):
        types = sorted({ssp.kannada.name(d["type"]) for d in song["ssp"] if ssp.book_of(d) == "SSP"})
        details = " · ".join(v for v in [song["composer_kn"] or song["composer"], song["raga_kn"] or song["raga"]] + types if v)
        rows.append(f'<li><a href="{song["file"]}">{both_names(song["title_kn"], song["title"])}'
                    f'<small>{html.escape(details)}</small></a></li>')
    body = f"""<section><h2>ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿಯ ರಚನೆಗಳು <span class="en">Compositions with SSP notation</span></h2>
<p class="hint" lang="kn">{len(rows)} ರಚನೆಗಳು, ಗಮಕ ಚಿಹ್ನೆಗಳ ಸಹಿತ ಸ್ವರಲಿಪಿ. ಹೆಸರು, ರಾಗ ಅಥವಾ ಸಾಹಿತ್ಯದಿಂದ ಹುಡುಕಿ.</p>
<div class="search"><input id="nq" type="search" placeholder="ಹುಡುಕಿ / Search title, raga or lyrics" aria-label="Search compositions with SSP notation" autocomplete="off" enterkeyhint="search"></div>
<p class="hint" id="nstatus" aria-live="polite"></p>
<ul class="notated" data-one="composition" data-many="compositions">{"".join(rows)}</ul>
<p class="hint"><a href="ssp.html">ಮೇಳಗಳ ಪ್ರಕಾರ ಪಟ್ಟಿ ಮತ್ತು ಚಿಹ್ನೆಗಳು <span class="en">By mela, and the key to the symbols</span> &rsaquo;</a></p></section>"""
    return page(f"ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿಯ ರಚನೆಗಳು – {SITE_TITLE}",
                f'{book_header("ಸಂಗೀತ ಸಂಪ್ರದಾಯ ಪ್ರದರ್ಶಿನಿಯ ರಚನೆಗಳು")}\n<main class="home browse">\n{body}\n</main>',
                ["search.js", "notation.js"], "menu-page")


def link_headings(sections):
    """On the home page each section heading opens that section's own page."""
    for heading in ("Composers", "Compositions", "Notation", "Ragas", "Languages"):
        sections = sections.replace(
            f"<h2>{heading}</h2>",
            f'<h2><a class="heading" href="{heading.lower()}.html">{heading} <span aria-hidden="true">&rsaquo;</span></a></h2>')
    return sections


def load_composers():
    return json.loads((CODE / "composers.json").read_text(encoding="utf-8"))


def composer_panels(listed):
    """One hidden panel per composer; app.js shows the one being filtered on."""
    about = load_composers()
    pictures = {name: image for name, image, _ in FEATURED}
    songs = defaultdict(list)
    for song in listed:
        songs[song["composer"]].append(song)
    unknown = set(about) - set(songs)
    if unknown:
        raise SystemExit(f"composers.json: no songs by {', '.join(sorted(unknown))}")

    panels = []
    for name, group in sorted(songs.items()):
        info = about.get(name, {})
        picture = pictures.get(name) or info.get("image", {}).get("file")
        image = f'<img src="static/img/{picture}.jpg" alt="" loading="lazy">' if picture else ""
        languages = Counter(s["language"] for s in group if s["language"])
        kannada = {s["language"]: clean(s["Lang_kannada"]) for s in group}
        facts = [("ಕಾಲ", info.get("years")), ("ಸ್ಥಳ", info.get("place")), ("ಅಂಕಿತ", info.get("signature")),
                 ("ಭಾಷೆ", ", ".join(kannada[l] or l for l, _ in languages.most_common()))]
        rows = "".join(f"<div><dt>{label}</dt><dd>{html.escape(value)}</dd></div>" for label, value in facts if value)
        more = ""
        if info.get("about"):
            more = (f'<details><summary>ಪರಿಚಯ</summary><p>{html.escape(info["about"])}</p>'
                    f'<p class="source"><a href="{html.escape(info["source"], quote=True)}" target="_blank" '
                    f'rel="noopener">ಆಧಾರ</a></p></details>')
        panels.append(
            f'<section class="composer-panel" data-composer="{html.escape(name, quote=True)}" lang="kn" hidden>'
            f'{image}<div class="who"><h2>{html.escape(group[0]["composer_kn"] or name)}</h2>'
            f'<p class="en" lang="en">{html.escape(name)}</p><dl>{rows}</dl></div>{more}</section>')
    return '<aside id="composer-panels">' + "".join(panels) + "</aside>"


def credits_page():
    names = {image: name for name, image, _ in FEATURED}
    rows = []
    for image, author, licence, address, filename, change in CREDITS:
        licence_html = f'<a href="{address}">{licence}</a>' if address else licence
        source = "https://commons.wikimedia.org/wiki/File:" + quote(filename, safe="_()")
        rows.append(f'<li><b>{names[image]}</b>: {html.escape(author)}, {licence_html}, {change}. '
                    f'<a href="{source}">Original on Wikimedia Commons</a>.</li>')
    for name, info in load_composers().items():
        image = info.get("image")
        if image:
            licence = html.escape(image["licence"])
            if image["address"]:
                licence = f'<a href="{html.escape(image["address"], quote=True)}">{licence}</a>'
            rows.append(f'<li><b>{html.escape(name)}</b>: {html.escape(image["author"])}, {licence}, '
                        f'{image["change"]}. <a href="{html.escape(image["source"], quote=True)}">'
                        'Source</a>.</li>')
    body = f"""{site_header("", [(None, "Picture credits")])}
<main><h1>Picture credits</h1><ul>{"".join(rows)}</ul></main>"""
    return page("Picture credits", body, [], "credits-page")


def index_page(listed):
    count = len(listed)
    body = f"""{site_header("index.html", search=False)}
<main class="home">
<div class="search">
<h1 lang="kn">ಕರ್ನಾಟಕ ಸಂಗೀತ ರಚನೆಗಳ ಸಾಹಿತ್ಯ</h1>
<input id="q" type="search" placeholder="Search title, raga or lyrics" aria-label="Search songs" autocomplete="off" enterkeyhint="search">
<p class="hint">{count:,} songs. Type in English or ಕನ್ನಡ. Try
<a href="index.html?q=%E0%B2%B0%E0%B2%BE%E0%B2%AE">ರಾಮ</a>, <a href="index.html?q=vatapi">vatapi</a> or
<a href="index.html?q=endaro">endaro</a>.</p>
</div>
{link_headings(browse_sections(listed))}
<div id="found" hidden>
{composer_panels(listed)}
<div class="listing">
<div class="filters">
<select id="composer" aria-label="Composer"></select>
<select id="type" aria-label="Composition type"></select>
<select id="raga" aria-label="Raga"></select>
<select id="tala" aria-label="Tala"></select>
<select id="lang" aria-label="Language"></select>
</div>
<div class="status"><span id="status" aria-live="polite">Loading songs…</span><button type="button" id="clear" hidden>Clear all</button></div>
<ul id="results"></ul>
<button type="button" id="more" hidden>Show more</button>
</div>
</div>
<noscript><p>Search needs JavaScript.</p></noscript>
</main>"""
    return page(f"{SITE_TITLE} Swara Sahitya – Carnatic song lyrics and notation in Kannada and English",
                body, ["search.js", "app.js"], "home-page", "",
                f"ಕರ್ನಾಟಕ ಸಂಗೀತ ರಚನೆಗಳ ಸಾಹಿತ್ಯ ಮತ್ತು ಸ್ವರಲಿಪಿ. Lyrics of {len(listed):,} Carnatic songs in Kannada and English, "
                "many with swara notation. Search by name, raga, composer or a line of the lyrics.")


# A nasal letter before a stop of its own class, or ಮ್ before any stop or
# sibilant, is written ಂ. Not ನ್ನ or ಮ್ಮ, not ಕಣ್ಗಳು or ತುಮ್ಹೀ.
NASAL = ("(?:(?<!್)ಙ್(?=[ಕ-ಘ])|(?<!್)ಞ್(?=[ಚ-ಝ])|(?<!್)ಣ್(?=[ಟ-ಢ])|(?<!್)ನ್(?=[ತ-ಧ])"
         "|(?<!್)ಮ್(?=[ಕ-ಘಚ-ಝಟ-ಢತ-ಧಪ-ಭಶಷಸ]))")
# In a notation the two letters may lie under different swaras: the ಂ then closes
# the syllable before, also when that is still held (ಶಾ · ನ್ತಿ: ಶಾಂ · ತಿ). A syllable
# never begins with ಂ or ಃ. Each verse under a swara is followed on its own.
CELL = re.compile(r"(<b>)|(<h\d|</?section)|(</p>|</div>)|(?<=[bin]>)(<i(?: [^>]*)?>)([^<]*)(?=</i>)")
OPENS = re.compile("ಂ|ಃ|" + NASAL.replace("(?<!್)", ""))
CLOSES = re.compile("[ಙಞಣನಮ]್$")
CLASS_NASAL = {c: n for n, row in (("ಙ", "ಕಖಗಘ"), ("ಞ", "ಚಛಜಝ"), ("ಣ", "ಟಠಡಢ"), ("ನ", "ತಥದಧ")) for c in row}
HELD = "·.-– "


def nasals_in_cells(text):
    cells, before, verse, line = [], {}, 0, 0      # before: the last sung cell of each verse
    for m in CELL.finditer(text):
        if m[1]:
            verse = 0
        elif m[2]:
            before, line = {}, line + 1
        elif m[3]:
            line += 1
        else:
            cell = {"at": m.span(5), "text": m[5], "old": m[5], "line": line}
            cells.append(cell)
            last, near = before.get(verse, (None, None))
            cell["last"] = last
            word = cell["text"]
            nasal = OPENS.match(word)
            if nasal:
                rest = word[nasal.end():]
                sung = last["text"].rstrip(HELD) if last else ""
                if re.search("[ಅ-ಹೞಱಾ-ೌ]$", sung):        # an open syllable: it takes the sign
                    last["text"] = sung + ("ಃ" if nasal[0] == "ಃ" else "ಂ") + last["text"][len(sung):]
                    word = rest or "·"
                elif nasal[0] != "ಃ" and sung.endswith("ಂ"):
                    word = rest or "·"
                elif nasal[0] == "ಂ":
                    word = CLASS_NASAL.get(rest[:1], "ಮ") + "್" + rest
                cell["text"] = word
            if near and near["line"] == line and CLOSES.search(near["text"]) \
                    and re.match(NASAL.replace("(?<!್)", ""), near["text"][-2:] + word) and near["text"][-3:-2] != "್":
                sung = near["last"]["text"].rstrip(HELD) if near["last"] else ""
                if len(near["text"]) > 2:
                    near["text"] = near["text"][:-2] + "ಂ"
                elif sung.endswith("ಂ"):                    # a nasal with a swara of its own
                    near["text"] = "·"
                elif re.search("[ಅ-ಹೞಱಾ-ೌ]$", sung):
                    near["last"]["text"] = sung + "ಂ" + near["last"]["text"][len(sung):]
                    near["text"] = "·"
            before[verse] = (cell if word.strip(HELD) else last, cell)
            verse += 1
    out, done = [], 0
    for cell in cells:
        if cell["text"] != cell["old"]:
            out += [text[done:cell["at"][0]], cell["text"]]
            done = cell["at"][1]
    return "".join(out) + text[done:]


def anusvaras(text):
    if "<i" in text:
        text = nasals_in_cells(text)
    return re.sub("(?<!>)" + NASAL, "ಂ", text)


def write(path, text):
    text = anusvaras(text)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return text


def write_json(path, data):
    write(path, json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def prepare():
    """Every song, ready for song_page(), and those listed in search."""
    songs = load_songs()
    load_curation(songs)
    listed = without_exact_duplicates([s for s in songs if s.get("listed", True)])
    by_file = {song["file"]: song for song in songs}
    for song in songs:
        if song.get("ssp") and "redirect" in song:
            target = by_file[song["redirect"]]
            if "redirect" in target:
                raise SystemExit(f"{song['file']}: its SSP notation would go to a redirect")
            target.setdefault("ssp", []).extend(song.pop("ssp"))
        if (song.get("shataka") or song.get("books")) and "redirect" in song:
            raise SystemExit(f"shataka or books/matches.json: {song['file']} is a redirect")
    add_ragas(songs)
    add_videos(songs)
    add_audio(songs)
    for song in songs:
        song["type_kn"] = TYPES[song["type"]]
    return songs, listed


def all_lyrics(song, suffix):
    """The lyrics of a song and its other versions; suffix: "" or "_kannada"."""
    return " ".join(l for v in [song] + song.get("alternates", [])
                    for c in ("Pallavi", "Anupallavi", "Charanam") for l in lines(v[c + suffix]))


def main():
    songs, listed = prepare()
    DOCS.mkdir(exist_ok=True)
    shutil.copytree(CODE / "site", DOCS / "static", dirs_exist_ok=True)
    for song in songs:
        make = redirect_page if "redirect" in song else song_page
        text = write(DOCS / song["file"], make(song))
        if has_notation(song) and "redirect" not in song:
            song["sung"] = sung(text, anusvaras(all_lyrics(song, "_kannada")))
        # Older English-only pages of a removed duplicate must not linger.
        old = DOCS / (song["file"][:-len(".html")] + "_.html")
        if "redirect" in song and old.exists():
            write(old, redirect_page(song))
    ordered = sorted(listed, key=lambda s: (s["title"].lower(), s["composer"]))
    # Short keys keep the download small on phones.
    write_json(DOCS / "static" / "songs.json", [
        {"f": s["file"], "t": s["title"], "k": s["title_kn"], "a": clean(s["Name"]),
         "c": s["composer"], "ck": s["composer_kn"], "ty": s["type"], "tk": s["type_kn"], "r": s["raga"], "rk": s["raga_kn"], "tl": s["tala"], "l": s["language"],
         **({"rs": s["ragas"]} if len(s["ragas"]) > 1 else {}), **({"n": 1} if has_notation(s) else {}),
         **({"v": 1} if s.get("videos") else {})}
        for s in ordered])
    # Lyrics are a separate, larger file, fetched after the list is usable.
    # Then come the words under the swaras that the lyrics do not have.
    write_json(DOCS / "static" / "lyrics.json", [
        [all_lyrics(s, ""), all_lyrics(s, "_kannada"), *([latin(s["sung"]), s["sung"]] if s.get("sung") else [])]
        for s in ordered])
    write(DOCS / "index.html", index_page(listed))
    write(DOCS / "credits.html", credits_page())
    write(DOCS / "robots.txt", robots())
    write(DOCS / "songs.html", all_songs_page(listed))
    menus = list(menu_pages(listed))
    for name, text in menus:
        write(DOCS / name, text)
    write(DOCS / "ssp.html", ssp_page(songs))
    write(DOCS / "ssp_songs.html", ssp_songs_page(listed))
    write(DOCS / "pap.html", pap_page(songs))
    write(DOCS / "shataka.html", shataka_page(songs))
    for name, book in books.BOOKS.items():
        write(DOCS / f"{book['index']}.html", book_page(name, songs))
    others = ["songs.html", *(name for name, _ in menus), "ssp.html", "ssp_songs.html", "pap.html", "shataka.html",
              *(f"{book['index']}.html" for book in books.BOOKS.values())]
    write(DOCS / "sitemap.xml", sitemap(["", *others, *(s["file"] for s in songs if "redirect" not in s)]))
    print(f"Built {len(songs)} song pages ({len(listed)} listed) and the home page in {DOCS}")


if __name__ == "__main__":
    main()
