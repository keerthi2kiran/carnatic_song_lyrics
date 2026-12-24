"""The editor for checking the songs: the review pages, with buttons to mark a
point as right and to correct a line. Everything is saved at once, into
code/shataka/data/<n>.json; review/ is brought up to date too.

    python -B code/shataka/editor.py [port] [--no-browser]     (default 8002)

then http://localhost:8002/ . Works offline; Ctrl+C stops it.
"""
import datetime
import html
import json
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import review  # noqa: E402
import shataka  # noqa: E402

REVIEW = HERE / "review"
LOCK = threading.Lock()
ASSETS = {"/editor.js": "text/javascript; charset=utf-8", "/editor.css": "text/css; charset=utf-8"}
STALE = "ಪುಟವನ್ನು ಮತ್ತೆ ತೆರೆಯಿರಿ, ಇದು ಬೇರೆ ಕಡೆ ಬದಲಾಗಿದೆ / changed elsewhere, reload the page"


def numbers():
    return sorted(int(p.stem) for p in shataka.DATA.glob("*.json"))


def songs():
    return [shataka.load(n) for n in numbers()]


def with_editor(page, bar, data=None):
    """A review page with the bar at the top and the editor's script."""
    given = ""
    if data:
        given = "<script>const SONG = " + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + ";</script>"
    page = page.replace("</head>", '<link rel="stylesheet" href="/editor.css"></head>', 1)
    page = page.replace("<body>", f'<body><header class="top">{bar}</header>', 1)
    return page.replace("</body>", f'{given}<script src="/editor.js"></script></body>')


def song_page(n):
    data = shataka.load(n)
    crops = review.crop_names(data)
    if not all((REVIEW / c).exists() for c in crops):
        review.make_crops(data, REVIEW)
    left = len(shataka.check(data)[0])
    every = songs()
    order = [d["number"] for d in every]
    waiting = [d["number"] for d in every if d["number"] != n and shataka.check(d)[0]]
    after = next((m for m in waiting if m > n), waiting[0] if waiting else None)
    k = order.index(n)
    bar = ['<a href="/">☰ ಎಲ್ಲ ಹಾಡುಗಳು</a>']
    if k:
        bar.append(f'<a href="/{order[k - 1]}.html">← {order[k - 1]}</a>')
    bar.append(f"<b>{n}. {html.escape(data['title'])}</b>")
    if k + 1 < len(order):
        bar.append(f'<a href="/{order[k + 1]}.html">{order[k + 1]} →</a>')
    if left:
        bar.append(review.button("next-open", f"⚠ {left}: ಮುಂದಿನದು ↓"))
    elif data.get("checked"):
        bar.append('<span class="ok">✓ ಹಾಡು ನೋಡಿ ಆಗಿದೆ / song checked</span>'
                   + review.button("song-uncheck", "ರದ್ದು / undo", "undo"))
    else:
        bar.append(review.button("song-check", "✓ ಇಡೀ ಹಾಡು ಸರಿ / whole song checked", "yes"))
    if after:
        bar.append(f'<a href="/{after}.html">⚠ ಇರುವ ಮುಂದಿನ ಹಾಡು: {after} →</a>')
    bar.append('<span id="status" aria-live="polite"></span>')
    blocks = {}
    for i, b in enumerate(data["blocks"]):
        if "line" in b:
            blocks[i] = {"line": b["line"], "text": shataka.tokens(b["line"]), "cue": b.get("cue", ""),
                         "was": shataka.parse(b["was"]) if b.get("was") else None}
    mine = {"number": n, "blocks": blocks, "lyrics": data["lyrics"],
            "scales": {k: {"line": data[k], "text": shataka.tokens(data[k])} for k in ("arohana", "avarohana")}}
    return with_editor(review.page(data, crops, edit=True), "".join(bar), mine)


def index_page():
    every = songs()
    done = sum(bool(d.get("checked")) for d in every)
    bar = (f"<b>{done} / {len(every)} ಹಾಡುಗಳು ಪೂರ್ತಿ ನೋಡಿ ಆಗಿದೆ / fully checked</b>"
           '<label><input type="checkbox" id="only-open"> ⚠ ಇರುವುದು ಮಾತ್ರ / only songs with points</label>')
    return with_editor(review.index(REVIEW, every), bar)


def clean(items):
    """What the page sent, as the data keeps it; an error if it is not notation."""
    if not items:
        raise ValueError("ಸಾಲು ಖಾಲಿ ಇದೆ / the line is empty")
    return shataka.parse(shataka.tokens(items))


def preview(body):
    items = clean(body["items"])
    return {"html": review.scale(items) if body.get("scale") else review.notation(items, body.get("cue"))}


def change(data, body, today):
    """One change asked for by the page, made in data."""
    do, accepted = body["do"], data.setdefault("accepted", {})
    if do in ("check", "uncheck", "edit"):
        block = data["blocks"][int(body["block"])]
        if "line" not in block or shataka.tokens(block["line"]) != body["old"]:
            raise ValueError(STALE)
        if do == "uncheck":
            block.pop("checked", None)
            return
        if do == "edit":
            line = clean(body["items"])
            first = block.pop("was", body["old"])
            if shataka.tokens(line) != first:
                block["was"] = first
            block["line"] = line
            block.pop("cue", None)
            if body.get("cue", "").strip():
                block["cue"] = body["cue"].strip()
        block["checked"] = today
    elif do == "scale":
        which = body["which"]
        if which not in ("arohana", "avarohana") or shataka.tokens(data[which]) != body["old"]:
            raise ValueError(STALE)
        data.setdefault("was", {}).setdefault(which, body["old"])
        data[which] = clean(body["items"])
        # the scale has been looked at: its question, and that it is not the site's
        for p in shataka.points(data)[0]:
            if p["kind"] in ("scale", "song"):
                accepted[shataka.point_key(p)] = today
    elif do == "lyric":
        verses = [[x.strip() for x in v.splitlines() if x.strip()] for v in re.split(r"\n\s*\n", body["text"])]
        verses = [v for v in verses if v]
        if body["heading"] not in data["lyrics"] or not verses:
            raise ValueError("ಸಾಹಿತ್ಯ ಖಾಲಿ ಇದೆ / the lyric is empty")
        data["lyrics"][body["heading"]] = verses
    elif do == "accept":
        if body["key"] not in map(shataka.point_key, shataka.points(data)[0]):
            raise ValueError(STALE)
        accepted[body["key"]] = today
    elif do == "unaccept":
        accepted.pop(body["key"], None)
    elif do == "song-check":
        if shataka.check(data)[0]:
            raise ValueError("ಇನ್ನೂ ನೋಡಬೇಕಾದ ಅಂಶಗಳಿವೆ / there are still points to look at")
        data["checked"] = True
    elif do == "song-uncheck":
        data["checked"] = False
    else:
        raise ValueError("unknown request")


def save(body):
    n = int(body["song"])
    with LOCK:
        data = shataka.load(n)
        change(data, body, {"on": datetime.date.today().isoformat()})
        if not data["accepted"]:
            data.pop("accepted")
        left = len(shataka.check(data)[0])
        if left:
            data["checked"] = False
        data["edited"] = True
        # written beside it first, so that a file is never left half written
        path = shataka.DATA / f"{n}.json"
        fresh = path.with_suffix(".new")
        shataka.write(fresh, data)
        fresh.replace(path)
        REVIEW.mkdir(exist_ok=True)
        (REVIEW / f"{n}.html").write_text(review.page(data, review.crop_names(data)), encoding="utf-8")
        (REVIEW / "index.html").write_text(review.index(REVIEW, songs()), encoding="utf-8")
    return {"saved": True, "left": left}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, kind="application/json; charset=utf-8", status=200):
        if isinstance(body, dict):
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
        path = unquote(urlsplit(self.path).path)
        try:
            if path in ("/", "/index.html"):
                return self.send(index_page(), "text/html; charset=utf-8")
            if path in ASSETS:
                return self.send((HERE / path[1:]).read_bytes(), ASSETS[path])
            m = re.fullmatch(r"/(\d+)\.html", path)
            if m and int(m[1]) in numbers():
                return self.send(song_page(int(m[1])), "text/html; charset=utf-8")
            if re.fullmatch(r"/img/\d+_\d+\.png", path) and (REVIEW / path[1:]).exists():
                return self.send((REVIEW / path[1:]).read_bytes(), "image/png")
            return self.send("Not found", "text/plain", 404)
        except Exception as error:
            return self.send(f"{type(error).__name__}: {error}", "text/plain; charset=utf-8", 500)

    def do_POST(self):
        try:
            # another web site open in the browser cannot send this kind of request
            if self.headers.get("Content-Type") != "application/json":
                return self.send({"error": "not allowed"}, status=403)
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
            if self.path == "/preview":
                return self.send(preview(body))
            if self.path == "/save":
                return self.send(save(body))
            return self.send({"error": "unknown request"}, status=404)
        except Exception as error:
            return self.send({"error": str(error) or type(error).__name__}, status=400)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    given = [a for a in sys.argv[1:] if a.isdigit()]
    port = int(given[0]) if given else 8002
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Editor: http://localhost:{port}/   (Ctrl+C to stop)", flush=True)
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://localhost:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
