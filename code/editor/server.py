"""The offline editor: correct lyrics and notation, and tick what has been
checked, section by section.

    python -B code/editor/server.py [port]        (default 8001)

then open http://localhost:8001/ . It shows the built site (docs/) with an
"edit" button on every song page. Saving writes to the files the site is
built from and rebuilds that one page:

    lyrics          code/songlyrics.db, or code/notations.json for a song
                    added with its notation; ticks in code/checks.json
    titles          code/curation.json (titles, titles_kn)
    more ragas      code/curation.json (ragas)
    YouTube videos  code/curation.json (videos)
    SSP notation    code/ssp/data/<id>.json
    Shivkumar's     code/kannada/<name>.json

A notation saved here is marked "edited", so the converters never redo it.
Run python -B code/static.py before committing: search and the lists are
only brought up to date by a full build.
"""
import copy
import datetime
import json
import mimetypes
import sqlite3
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
DOCS = CODE.parent / "docs"
sys.path.insert(0, str(CODE))

import checking  # noqa: E402
import static  # noqa: E402
from ssp import render as ssp_render  # noqa: E402
from ssp import site as ssp_site  # noqa: E402
from ssp import store as ssp_store  # noqa: E402

PDFS = Path(r"G:\Keerthi\carnatic_song_lyrics\SSP")
BOOK_PDFS = PDFS.parent / "books"          # the mela ragamalika's book
LYRIC_COLUMNS = [c + s for c in ("Pallavi", "Anupallavi", "Charanam") for s in ("_kannada", "")]
LOCK = threading.Lock()
PDF_LOCK = threading.Lock()      # PyMuPDF does not allow two threads at once

print("Reading the songs...", flush=True)
SONGS, LISTED = static.prepare()
BY_FILE = {song["file"]: song for song in SONGS}
PDF_CACHE = {}


def today():
    return datetime.date.today().isoformat()


# ---- reading -------------------------------------------------------------

def lyric_source(song):
    """Where this song's lyrics live: "db", "added" (notations.json),
    "notation" (put together from it: code/unsung) or None."""
    if song.get("from_notation"):
        return "notation"
    if song.get("_rowid"):
        return "db"
    # Songs added with a Shivkumar notation have an entry in notations.json;
    # pages added for an SSP piece have only the SSP sahitya.
    if "title" in (song.get("added") or {}):
        return "added"
    return None


def shivkumar_names(song):
    out = []
    for notation in song.get("notations", []):
        name = static.notation_name(notation)
        if name and (CODE / "kannada" / f"{name}.json").exists():
            out.append(name)
    return out


def raga_list():
    """Every raga of the site, [[English, Kannada]], for the raga box."""
    return sorted({tuple(r) for s in LISTED for r in s["ragas"]}, key=lambda r: (r[1] or r[0], r[0]))


def added_ragas(song):
    data = json.loads((CODE / "curation.json").read_text(encoding="utf-8"))
    return data.get("ragas", {}).get(song["file"], [])


def ragas_json(song):
    """The ragas of the page; "added" are those added by hand, which can be taken away."""
    added = {static.raga_key(r["name"]) for r in added_ragas(song)}
    fixed = {static.raga_key(r) for r in fixed_ragas(song)}
    return [{"name": name, "name_kn": kannada,
             "added": static.raga_key(name) in added and static.raga_key(name) not in fixed}
            for name, kannada in song["ragas"]]


def fixed_ragas(song):
    """Ragas that do not come from the raga box: the page's own, the Kriti Shataka's and the other books'."""
    out = [static.shataka.raga(d)[0] for d in song.get("shataka", [])] + [name for name, _ in static.books.ragas(song)]
    added = {static.raga_key(r["name"]) for r in added_ragas(song)}
    first = song["ragas"][:1]
    return out + [name for name, _ in first if static.raga_key(name) not in added]


def song_json(song):
    source = lyric_source(song)
    lyrics = None
    if source:
        lyrics = {"source": source,
                  "columns": {c: "\n".join(static.lines(song.get(c) or "")) for c in LYRIC_COLUMNS},
                  "checks": static.LYRICS_CHECKS.get(song["file"], {})}
    ssp = [json.loads((ssp_site.HERE / "data" / f"{d['id']}.json").read_text(encoding="utf-8"))
           for d in song.get("ssp", [])]
    shiv = [{"name": n, "data": json.loads((CODE / "kannada" / f"{n}.json").read_text(encoding="utf-8"))}
            for n in shivkumar_names(song)]
    return {"file": song["file"], "title": song["title"], "title_kn": song["title_kn"],
            "raga": song["raga"], "ragas": ragas_json(song), "videos": song.get("videos", []), "raga_names": raga_list(), "composer": song["composer"], "lyrics": lyrics, "ssp": ssp, "shiv": shiv,
            "gamakas": [s for s, _ in ssp_render.GAMAKA_NAMES]}


def preview(kind, data, name=""):
    """The HTML of each block, as the site will show it."""
    data = copy.deepcopy(data)
    if kind == "ssp":
        data["_lyrics"] = next((d.get("_lyrics", "") for s in SONGS for d in s.get("ssp", [])
                                if d["id"] == data["id"]), "")
        return {"kn": ssp_render.blocks(data, True)}
    return {"kn": static.written_blocks(data, True, name), "en": static.written_blocks(data, False, name)}


def pdf_page(piece_id, n):
    data = json.loads((ssp_site.HERE / "data" / f"{piece_id}.json").read_text(encoding="utf-8"))
    source = data["source"]
    key = (source["pdf"], source["pages"][n])
    with PDF_LOCK:
        if key not in PDF_CACHE:
            import fitz
            folder = PDFS if (PDFS / source["pdf"]).exists() else BOOK_PDFS
            doc = fitz.open(folder / source["pdf"])
            PDF_CACHE[key] = doc[source["pages"][n] - 1].get_pixmap(dpi=110).tobytes("png")
        return PDF_CACHE[key]


# ---- saving --------------------------------------------------------------

def mark_checked(data):
    data["checked"] = checking.all_checked(data["blocks"], data.get("checks"))


def save_ssp(song, data):
    path = ssp_site.HERE / "data" / f"{data['id']}.json"
    if not path.exists():
        raise ValueError(f"no SSP piece {data['id']}")
    data["edited"] = True
    mark_checked(data)
    ssp_store.write(path, data)
    fresh = ssp_site.ready(json.loads(path.read_text(encoding="utf-8")))
    song["ssp"] = [fresh if d["id"] == data["id"] else d for d in song["ssp"]]


def save_shivkumar(name, data):
    path = CODE / "kannada" / f"{name}.json"
    if not path.exists():
        raise ValueError(f"no notation {name}")
    # A notation marked "checked" before section checks existed stays so.
    if not (data.get("checked") and not data.get("checks")):
        mark_checked(data)
    rows = []
    for block in data["blocks"]:
        if "notes" in block:
            block = dict(block, notes=[{k: v for k, v in note.items() if v not in (0, "", None)}
                                       for note in block["notes"]])
        rows.append(json.dumps(block, ensure_ascii=False, separators=(",", ":")))
    head = {"checked": data["checked"], "edited": True}
    if data.get("checks"):
        head["checks"] = data["checks"]
    head = json.dumps(head, ensure_ascii=False, separators=(", ", ": "))[:-1]
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(head + ', "blocks": [\n' + ",\n".join(rows) + "\n]}\n")


def save_lyrics(song, columns, checks):
    source = lyric_source(song)
    # Only the columns that were changed: the rest keep their stored form.
    stored = {c: "<br>".join(columns[c].split("\n")) for c in LYRIC_COLUMNS
              if c in columns and columns[c] != "\n".join(static.lines(song.get(c) or ""))}
    if source == "db":
        con = sqlite3.connect(CODE / "songlyrics.db")
        with con:
            for c, value in stored.items():
                con.execute(f'UPDATE songs SET "{c}" = ? WHERE rowid = ?', (value, song["_rowid"]))
        con.close()
    elif source == "added":
        path = CODE / "notations.json"
        notations = json.loads(path.read_text(encoding="utf-8"))
        entry = next(e for e in notations["songs"] if e["file"] == song["file"])
        entry["lyrics"] = {c: v for c, v in {**entry.get("lyrics", {}), **stored}.items() if v}
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(notations, ensure_ascii=False, indent=1) + "\n")
    elif source == "notation":
        # The whole song goes in edited.json: make.py writes lyrics-made.txt anew.
        stored = static.unsung.save_edited(song, stored)
    else:
        raise ValueError("this page has no lyrics of its own")
    song.update(stored)
    all_checks = checking.lyrics_checks()
    if checks:
        all_checks[song["file"]] = checks
    else:
        all_checks.pop(song["file"], None)
    with open(checking.LYRICS_CHECKS, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(all_checks, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    static.LYRICS_CHECKS = all_checks


def save_title(song, title, title_kn):
    """A changed title goes in curation.json, which static.py applies."""
    title, title_kn = title.strip(), title_kn.strip()
    if not title:
        raise ValueError("the English title cannot be empty")
    path = CODE / "curation.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, field, value in (("titles", "title", title), ("titles_kn", "title_kn", title_kn)):
        if value != song[field]:
            data.setdefault(key, {})[song["file"]] = value
            song[field] = value
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def save_ragas(song, ragas):
    """The ragas added by hand, all of them, in curation.json. The page's own stay."""
    fixed = {static.raga_key(r) for r in fixed_ragas(song)}
    keep = [r for r in song["ragas"] if static.raga_key(r[0]) in fixed]
    names = static.common_ragas(LISTED)
    added, seen = [], set(fixed)
    for entry in ragas:
        name, kannada = " ".join(entry["name"].split()), " ".join(entry.get("name_kn", "").split())
        key = static.raga_key(name)
        if not key:
            raise ValueError("the raga needs its English name")
        if key not in names and not kannada:
            raise ValueError(f"{name} is new to the site: write its Kannada name too")
        if key not in seen:
            seen.add(key)
            added.append(names.get(key, (name, kannada)))
    path = CODE / "curation.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    given = data.setdefault("ragas", {})
    given.pop(song["file"], None)
    if added:
        given[song["file"]] = [{"name": name, "name_kn": kannada} for name, kannada in added]
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    song["ragas"] = keep + added
    song["raga"], song["raga_kn"] = song["ragas"][0] if song["ragas"] else ("", "")


def save_videos(song, videos):
    """The YouTube videos of the page, all of them, in curation.json."""
    kept = {}
    for video in videos:
        url = static.youtube_link(video["url"])
        kept.setdefault(url, {"url": url, "by": " ".join(video.get("by", "").split())})
    path = CODE / "curation.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    given = data.setdefault("videos", {})
    given.pop(song["file"], None)
    if kept:
        given[song["file"]] = list(kept.values())
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    song["videos"] = list(kept.values())


def save(body):
    song = BY_FILE.get(body.get("file"))
    if not song:
        raise ValueError("no such page")
    with LOCK:
        if body["kind"] == "title":
            save_title(song, body.get("title", ""), body.get("title_kn", ""))
        elif body["kind"] == "ragas":
            save_ragas(song, body["ragas"])
        elif body["kind"] == "videos":
            save_videos(song, body["videos"])
        elif body["kind"] == "ssp":
            save_ssp(song, body["data"])
        elif body["kind"] == "shiv":
            if body["name"] not in shivkumar_names(song):
                raise ValueError("that notation is not on this page")
            save_shivkumar(body["name"], body["data"])
        elif body["kind"] == "lyrics":
            save_lyrics(song, body["columns"], body.get("checks") or {})
        else:
            raise ValueError("unknown kind")
        static.write(DOCS / song["file"], static.song_page(song))
    return {"saved": True, "on": today(), "ragas": ragas_json(song), "videos": song.get("videos", [])}


# ---- the server ----------------------------------------------------------

EDIT_BUTTON = ('<a href="/_edit/{file}" style="position:fixed;right:16px;bottom:16px;z-index:99;'
               'padding:10px 16px;border-radius:24px;background:#8c2f1b;color:#fff;text-decoration:none;'
               'font:16px sans-serif;box-shadow:0 2px 8px #0004">✎ ಸಂಪಾದಿಸಿ</a>')


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOCS), **kwargs)

    def log_message(self, *args):
        pass

    def send(self, body, kind="application/json; charset=utf-8", status=200):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        path, query = unquote(url.path), parse_qs(url.query)
        try:
            if path.startswith("/_edit/"):
                name = path[len("/_edit/"):]
                if name not in BY_FILE:
                    return self.send("No such page", "text/plain; charset=utf-8", 404)
                page = (HERE / "editor.html").read_text(encoding="utf-8").replace("{{file}}", name)
                return self.send(page, "text/html; charset=utf-8")
            if path.startswith("/_editor/"):
                asset = HERE / path[len("/_editor/"):]
                if asset.parent != HERE or not asset.exists():
                    return self.send("Not found", "text/plain", 404)
                kind = mimetypes.guess_type(asset.name)[0] or "text/plain"
                return self.send(asset.read_bytes(), kind + "; charset=utf-8")
            if path == "/_api/song":
                return self.send(song_json(BY_FILE[query["f"][0]]))
            if path == "/_api/pdf":
                return self.send(pdf_page(query["id"][0], int(query["n"][0])), "image/png")
            name = path.lstrip("/")
            if name in BY_FILE and "redirect" not in BY_FILE[name] and (DOCS / name).exists():
                page = (DOCS / name).read_text(encoding="utf-8")
                page = page.replace("</body>", EDIT_BUTTON.format(file=name) + "</body>")
                return self.send(page, "text/html; charset=utf-8")
        except Exception as error:      # shown in the editor, not a crash
            return self.send({"error": f"{type(error).__name__}: {error}"}, status=500)
        return super().do_GET()

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
            if self.path == "/_api/preview":
                return self.send(preview(body["kind"], body["data"], body.get("name", "")))
            if self.path == "/_api/save":
                return self.send(save(body))
            return self.send({"error": "unknown request"}, status=404)
        except Exception as error:
            return self.send({"error": f"{type(error).__name__}: {error}"}, status=500)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8001
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Editor: http://localhost:{port}/   (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
