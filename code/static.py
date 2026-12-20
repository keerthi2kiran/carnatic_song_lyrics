"""Build the whole static site in ../docs from songlyrics.db.

Run from anywhere:  python code/static.py
"""
import html
import json
import re
import shutil
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

CODE = Path(__file__).resolve().parent
DOCS = CODE.parent / "docs"
SITE_TITLE = "Karnataka Sangeetha Sahitya Maale"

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
    used = {key for key in groups} | {"index"}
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
        key = (song["composer"], text(song))
        # Prefer the fuller record; on a tie, the later one (plain filename).
        if key not in best or filled(song) >= filled(best[key]):
            best[key] = song
    kept = {id(song) for song in best.values()}
    for song in songs:
        if id(song) not in kept:
            song["redirect"] = best[(song["composer"], text(song))]["file"]
    return [song for song in songs if id(song) in kept]


def load_songs():
    con = sqlite3.connect(CODE / "songlyrics.db")
    con.row_factory = sqlite3.Row
    songs = [dict(row) for row in con.execute("SELECT * FROM songs ORDER BY rowid")]
    con.close()
    merge_spellings(songs, "Raga")
    merge_spellings(songs, "Tala")
    for song in songs:
        composer = clean(song["Composer"])
        plain = composer.lower()
        song["composer"] = COMPOSERS.get(plain) or tidy_label(composer)
        song["language"] = tidy_label(song["Lang"])
        song["title"] = clean(song["Namekey"]) or clean(song["Name"])
        song["title_kn"] = clean(song["Name_kannada"])
    assign_filenames(songs)
    return songs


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
    for entry in data.get("alternate", []):
        page_song, other = find(entry["page"]), find(entry["from"])
        page_song.setdefault("alternates", []).append(other)
        other["listed"] = False
        other["redirect"] = page_song["file"]
    for entry in data.get("highlight", []):
        song = find(entry["page"])
        for column in ("Charanam", "Charanam_kannada"):
            count = len(verses(song[column]))
            if count and not all(1 <= n <= count for n in entry["verses"]):
                raise SystemExit(f"curation.json: {entry['page']} has {count} verses in {column}")
        song["highlight"] = entry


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
    out = [f'<section class="lyrics {script}" lang="{"kn" if kannada else "en"}">',
           f"<h2>{heading}</h2>"]
    if mark:
        note = mark.get("note_kn" if kannada else "note", "")
        out.append(f'<p class="note">{html.escape(note)}</p>')
    for english, kannada_name, column, _ in present:
        if not whole_song:
            out.append(f"<h3>{kannada_name if kannada else english}</h3>")
        if mark and column == "Charanam":
            for number, verse in enumerate(verses(song[column + suffix]), 1):
                sung = " sung" if number in mark["verses"] else ""
                out.append(f'<p class="verse{sung}">{paragraph(verse)}</p>')
        else:
            out.append(f"<p>{paragraph(song[column + suffix])}</p>")
    out.append("</section>")
    return "\n".join(out)


def meaning_block(song):
    out = []
    for english, _, _, prefix in SECTIONS:
        meaning = paragraph(song[prefix + "Meaning"])
        words = pairs(song[prefix + "WMeaning"])
        if not (meaning or words):
            continue
        out.append(f"<h3>{english}</h3>")
        if meaning:
            out.append(f"<p>{meaning}</p>")
        if words:
            rows = "".join(f"<dt>{html.escape(w)}</dt><dd>{html.escape(m)}</dd>" for w, m in words)
            out.append(f"<details><summary>Word by word</summary><dl>{rows}</dl></details>")
    if not out:
        return ""
    return '<section class="meaning">\n<h2>Meaning</h2>\n' + "\n".join(out) + "\n</section>"


def recordings_block(song):
    items = []
    for artist, url in pairs(song["Links"]):
        if re.match(r"https?://", url):
            items.append(f'<li><a href="{html.escape(url, quote=True)}" rel="noopener" target="_blank">'
                         f"{html.escape(artist or 'Recording')}</a></li>")
    if not items:
        return ""
    return '<section class="recordings">\n<h2>Recordings</h2>\n<ul>' + "".join(items) + "</ul>\n</section>"


def page(title, body, scripts, body_class):
    tags = "".join(f'<script src="static/{name}" defer></script>\n' for name in scripts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="static/style.css">
<script src="static/prefs.js"></script>
{tags}</head>
<body class="{body_class}">
{body}
</body>
</html>
"""


def song_page(song):
    facts = []
    for label, key, filter_name in [("Composer", "composer", "composer"), ("Raga", "raga", "raga"),
                                    ("Tala", "tala", "tala"), ("Language", "language", "lang")]:
        if song[key]:
            facts.append(f'<div><dt>{label}</dt><dd><a href="index.html?{filter_name}='
                         f'{html.escape(quote(song[key], safe=""))}">{html.escape(song[key])}</a></dd></div>')
    kannada = lyrics_block(song, "kn")
    english = lyrics_block(song, "en")
    title_kn = f'<p class="title-kn" lang="kn">{html.escape(song["title_kn"])}</p>' if song["title_kn"] else ""
    content = "\n".join(b for b in [kannada, english] if b) or "<p>The lyrics for this song have not been added yet.</p>"
    alternates = []
    for other in song.get("alternates", []):
        blocks = [lyrics_block(other, "kn", "ಪರ್ಯಾಯ ಸಾಹಿತ್ಯ"), lyrics_block(other, "en", "Alternate lyrics")]
        alternates.append('<div class="columns alternate">\n' + "\n".join(b for b in blocks if b) + "\n</div>")
    alternates = "\n".join(alternates)
    body = f"""<header class="bar">
<a class="back" href="index.html">&larr; All songs</a>
<div class="tools">
<div class="scripts" role="group" aria-label="Script">
<button type="button" data-script="kn">ಕನ್ನಡ</button>
<button type="button" data-script="en">English</button>
<button type="button" data-script="both">Both</button>
</div>
<button type="button" data-size="-1" aria-label="Smaller text">A&minus;</button>
<button type="button" data-size="1" aria-label="Larger text">A+</button>
<button type="button" data-theme-toggle aria-label="Light or dark">&#9680;</button>
</div>
</header>
<main class="song">
<h1>{html.escape(song["title"])}</h1>
{title_kn}
<dl class="facts">{"".join(facts)}</dl>
<div class="columns">
{content}
</div>
{alternates}
{meaning_block(song)}
{recordings_block(song) if SHOW_RECORDINGS else ""}
</main>"""
    return page(f'{song["title"]} – {song["composer"]}', body, ["song.js"], "song-page")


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


def index_page(count):
    body = f"""<header class="bar">
<a class="brand" href="index.html">{SITE_TITLE}</a>
<div class="tools"><button type="button" data-theme-toggle aria-label="Light or dark">&#9680;</button></div>
</header>
<main class="home">
<div class="search">
<input id="q" type="search" placeholder="Search by title or a line of the song" aria-label="Search songs" autocomplete="off" enterkeyhint="search">
<p class="hint">Type in English (any spelling) or in ಕನ್ನಡ. {count:,} songs.</p>
</div>
<div class="filters">
<select id="composer" aria-label="Composer"></select>
<select id="raga" aria-label="Raga"></select>
<select id="tala" aria-label="Tala"></select>
<select id="lang" aria-label="Language"></select>
</div>
<div class="status"><span id="status" aria-live="polite">Loading songs…</span><button type="button" id="clear" hidden>Clear all</button></div>
<ul id="results"></ul>
<button type="button" id="more" hidden>Show more</button>
<noscript><p>Search needs JavaScript.</p></noscript>
</main>"""
    return page(SITE_TITLE, body, ["search.js", "app.js"], "home-page")


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_json(path, data):
    write(path, json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main():
    songs = load_songs()
    DOCS.mkdir(exist_ok=True)
    shutil.copytree(CODE / "site", DOCS / "static", dirs_exist_ok=True)

    load_curation(songs)
    listed = without_exact_duplicates([s for s in songs if s.get("listed", True)])
    for song in songs:
        make = redirect_page if "redirect" in song else song_page
        write(DOCS / song["file"], make(song))
        # Older English-only pages of a removed duplicate must not linger.
        old = DOCS / (song["file"][:-len(".html")] + "_.html")
        if "redirect" in song and old.exists():
            write(old, redirect_page(song))
    ordered = sorted(listed, key=lambda s: (s["title"].lower(), s["composer"]))
    # Short keys keep the download small on phones.
    write_json(DOCS / "static" / "songs.json", [
        {"f": s["file"], "t": s["title"], "k": s["title_kn"], "a": clean(s["Name"]),
         "c": s["composer"], "r": s["raga"], "tl": s["tala"], "l": s["language"]}
        for s in ordered])
    # Lyrics are a separate, larger file, fetched after the list is usable.
    write_json(DOCS / "static" / "lyrics.json", [
        [" ".join(l for v in [s] + s.get("alternates", [])
                  for c in ("Pallavi", "Anupallavi", "Charanam") for l in lines(v[c + suffix]))
         for suffix in ("", "_kannada")]
        for s in ordered])
    write(DOCS / "index.html", index_page(len(listed)))
    print(f"Built {len(songs)} song pages ({len(listed)} listed) and the home page in {DOCS}")


if __name__ == "__main__":
    main()
