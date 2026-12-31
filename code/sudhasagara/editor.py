"""The editor for checking the songs of Haridasa Kirtana Sudhasagara: the page
of the book beside the notation, a button to mark a line as right, and a box
to correct it. A correction is written into typed/<n>.txt and data/<n>.json is
made again; what has been looked at is kept in seen.json.

    python -B code/sudhasagara/editor.py [port] [--no-browser] [--book navaratnamale]     (default 8003)

then http://localhost:8003/ . Works offline; Ctrl+C stops it.
"""
import datetime
import functools
import html
import importlib
import json
import re
import sys
import threading
import types
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

import fitz

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402  (takes --book out of the arguments)
import shataka  # noqa: E402
# code/shataka as a package under another name, "shataka" being the module above
sys.modules["shataka_folder"] = types.ModuleType("shataka_folder")
sys.modules["shataka_folder"].__path__ = [str(HERE.parent / "shataka")]
iast = importlib.import_module("shataka_folder.site").iast

PDF = HERE.parent.parent / "books" / build.BOOK["pdf"]
LOCK = threading.Lock()
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
STALE = "ಪುಟವನ್ನು ಮತ್ತೆ ತೆರೆಯಿರಿ, ಸಾಲು ಬೇರೆ ಕಡೆ ಬದಲಾಗಿದೆ / the line has changed, reload the page"
HEADS = {"title": "ಹೆಸರು", "by": "ರಚನೆ", "raga": "ರಾಗ", "tala": "ತಾಳ", "aro": "ಆ.", "ava": "ಅ.",
         "note": "ಸೂಚನೆ", "book": "ಪುಸ್ತಕದ ಸೂಚನೆ"}


def esc(value):
    return html.escape(str(value))


def typed_path(n):
    return build.HERE / "typed" / f"{n}.txt"


def numbers():
    return sorted(int(p.stem) for p in (build.HERE / "typed").glob("*.txt"))


# ---- the notation ----------------------------------------------------------

def cell(it, english=False):
    level = it.get("u", 0)
    cls = "c" + (f" u{min(level, 2)}" if level else "") + (" sp" if it.get("sp") else "")
    if "bar" in it:
        return f'<span class="{cls} bar"><span class="gk"></span><b>{"॥" if it["bar"] == "||" else "।"}</b><i></i></span>'
    if "s" in it:
        o = it.get("o", 0)
        dot = f' class="{"o" if o > 0 else "m"}1"' if o else ""
        letter = (lambda x: x) if english else shataka.SWARA_KN.get
        small = f"<small>{letter(it['from'][0])}</small>" if it.get("from") else ""
        body = f"<b{dot}>{small}{letter(it['s'])}{str(it.get('n', '')).translate(SUB)}</b>"
    else:
        body = "<b>.</b>" if "dot" in it else "<b>×</b>"
    if it.get("stress"):
        cls += " stress"
    return (f'<span class="{cls}"><span class="gk">{"".join(it.get("g", []))}</span>{body}'
            f"<i>{esc(iast(it.get('w', '')) if english else it.get('w', ''))}</i></span>")


def notation(items, cue="", english=False):
    """Underlines are drawn by each note, so that arcs may cross them freely.
    cue: the words after ";", with which the pallavi is taken up again.
    "english": true in book.json shows every line in English letters as well."""
    out, arcs = [], 0
    for it in shataka.joined(items):
        if it.get("arc"):
            out.append('<span class="arc">')
            arcs += 1
        out.append(cell(it, english))
        closing = min(it.get("_close", 0), arcs)
        out.append("</span>" * closing)
        arcs -= closing
    after = f'<span class="cue">({esc(iast(cue) if english else cue)})</span>' if cue else ""
    both = notation(items, cue, True) if build.BOOK.get("english") and not english else ""
    return f'<div class="nl{" en" if english else ""}">{"".join(out)}{"</span>" * arcs}{after}</div>{both}'


def sums(items):
    """The units in each part: 4 | 2 | 2 ||"""
    out, now = [], 0
    for it in items:
        if "bar" in it:
            if now:
                out.append(shataka.fmt(now))
            now = 0
        else:
            now = now + shataka.units(it)
    return " | ".join(out + ([shataka.fmt(now)] if now else []))


# ---- what there is to look at ----------------------------------------------

def song(n):
    """The song with its file lines, and the points to look at:
    [(text, number of the file line or None, settled)]."""
    text = typed_path(n).read_text(encoding="utf-8")
    head, lyrics, blocks = build.load(n, text)
    rows, done = text.splitlines(), build.seen().get(str(n), {})
    data = {"tala": head["tala"], "lyrics": lyrics, "blocks": blocks,
            "arohana": build.typed.scale(head.get("aro", "")), "avarohana": build.typed.scale(head.get("ava", ""))}
    for b in blocks:
        if "line" in b:
            b["src"] = rows[b["no"] - 1].strip()
            b["seen"] = done.get("lines", {}).get(b["src"])
    points = []
    heading, count, at = "", 0, {}
    for b in blocks:
        if "heading" in b:
            heading, count = b["heading"], 0
        else:
            count += 1
            at[heading, count] = b
        if b.get("doubt"):
            points.append((b["doubt"], b.get("no"), bool(b.get("seen"))))
    for where, line, message in build.time_problems(data):
        b = at.get((where, line), {})
        points.append((f"ತಾಳ / tala: {where} {line}: {message}", b.get("no"), bool(b.get("seen"))))
    strange = build.raga_problems(data)
    if strange:
        points.append((f"ಆರೋಹಣ ಅವರೋಹಣದಲ್ಲಿ ಇಲ್ಲದ ಸ್ವರ / not in the scale: {strange}", None, bool(done.get("song"))))
    return {"n": n, "head": head, "rows": rows, "data": data, "points": points, "song": done.get("song")}


def left(s):
    return sum(not settled for _, _, settled in s["points"])


CSS = """
body{font-family:"Noto Sans Kannada","Nirmala UI","Tunga",sans-serif;margin:0;color:#222}
.top{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:.4rem 1.1rem;align-items:center;background:#fff;border-bottom:1px solid #ccc;padding:.5rem 1rem}
main{padding:0 1rem 3rem} .two{display:grid;grid-template-columns:minmax(0,45fr) minmax(0,55fr);gap:1rem}
.scan{position:sticky;top:3.4rem;height:calc(100vh - 4rem);overflow:auto;border:1px solid #ddd;margin-top:.6rem}
.scan img{width:100%;display:block} .scan .bar2{position:sticky;top:0;background:#fffd;padding:.3rem;display:flex;gap:.6rem;align-items:center}
.nl{display:flex;flex-wrap:wrap;align-items:flex-end;font-size:1.25rem;line-height:1;row-gap:.5rem}
.c{display:inline-flex;flex-direction:column;align-items:center;min-width:1.5em}
.c .gk{height:.8em;font-size:.8em;line-height:.8em} .c b{font-weight:normal;position:relative;padding:.25em .15em .35em;align-self:stretch;text-align:center;border-bottom:4px solid transparent}
.c i{font-style:normal;font-size:.88em;min-height:1.3em;padding:.35em .1em 0;color:#1b4f8a;white-space:nowrap}
.nl.en{margin-top:.5rem;color:#444} .c.u1 b{border-bottom:1.5px solid;margin-bottom:2.5px} .c.u2 b{border-bottom:4px double} .c.sp{margin-left:.4em}
.cue{color:#1b4f8a;font-size:.88em;margin-left:.6em;align-self:center} .c.bar{min-width:.9em;color:#777} .c.stress b{font-weight:bold} small{font-size:.6em;vertical-align:super}
b.o1::before,b.m1::after{content:"";position:absolute;left:50%;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%;background:currentColor}
b.o1::before{top:-.08em} b.m1::after{bottom:.02em}
.arc{display:inline-flex;align-items:flex-end;position:relative}
.arc::before{content:"";position:absolute;left:.4em;right:.4em;top:0;height:.45em;border-top:1.5px solid;border-radius:50% 50% 0 0}
.line{border-top:1px solid #ddd;padding:.6rem .5rem;scroll-margin-top:4rem} .line.open{background:#fff4d6} .line.seen{background:#eef7ee}
.point{color:#8a5a00;font-size:.88rem;margin-top:.3rem} .remark{color:#555;font-size:.88rem;margin-top:.3rem} .ok{color:#256b2b;font-size:.88rem}
button{font:inherit;font-size:.88rem;padding:.25rem .6rem;border:1px solid #999;border-radius:6px;background:#fff;cursor:pointer} button:hover{background:#eee}
button.yes{background:#256b2b;border-color:#256b2b;color:#fff} button.yes:hover{background:#1b5220} button.small{border-color:transparent;color:#555;padding:.1rem .3rem}
.do{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.4rem;align-items:center} .do span{color:#888;font-size:.8rem}
.ed{border:1px solid #1b4f8a;border-radius:8px;padding:.6rem;background:#f8fafd;margin-top:.5rem}
.ed textarea{width:100%;box-sizing:border-box;font:1rem/1.6 Consolas,"Noto Sans Kannada",monospace} .ed .keys{display:flex;flex-wrap:wrap;gap:.3rem;margin:.4rem 0}
.ed details{font-size:.85rem;color:#555;margin-top:.4rem} .err{color:#a40000;font-size:.88rem} #status{color:#256b2b} #status.bad{color:#a40000;font-weight:bold}
.f{margin:.15rem 0} .list{border-collapse:collapse;margin-top:.6rem} .list td{border-top:1px solid #ddd;padding:.3rem .6rem;vertical-align:top} tr.open{background:#fff4d6} tr.seen{background:#eef7ee}
@media(max-width:900px){.two{grid-template-columns:1fr}.scan{position:static;height:60vh}}
"""

HELP = """s r g m p d n = ಸ ರಿ ಗ ಮ ಪ ದ ನಿ; S R G … = ಸಾ ರೀ ಗಾ (2 ಮಾತ್ರೆ / units) · n' ತಾರ, n, ಮಂದ್ರ · . = ೀ · x = * ·
{ } = ಒಂದು ಗೆರೆ / one underline, {{ }} = ಎರಡು / two · (3m p m = 3 ಸ್ವರಗಳ ಮೇಲೆ ಕಮಾನು / arc over 3 · ~m = ಕಂಪಿತ · m=ಹ = ಸ್ವರದ ಕೆಳಗೆ ಹ ·
; ಪದ = ಸಾಲಿನ ಕೊನೆಯಲ್ಲಿ, ಮತ್ತೆ ಎತ್ತಿಕೊಳ್ಳುವ ಪದ / at the end of a line, the word to take up again"""


def button(do, label, cls="", **data):
    extra = "".join(f' data-{k}="{esc(v)}"' for k, v in data.items())
    return f'<button type="button" class="{cls}" data-do="{do}"{extra}>{esc(label)}</button>'


def shell(title, bar, body):
    return (f'<!DOCTYPE html><html lang="kn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f"<title>{esc(title)}</title><style>{CSS}</style></head><body><header class=\"top\">{bar}"
            f'<span id="status" aria-live="polite"></span></header><main>{body}</main><script src="/editor.js"></script></body></html>')


def field(s, no, label=None):
    """A line of the file that is not notation, with its button."""
    row = s["rows"][no - 1]
    shown = row.partition(":")[2].strip() if label else row
    if label in ("ಆ.", "ಅ."):
        shown = notation(build.typed.scale(shown))
    else:
        shown = esc(shown)
    return (f'<div class="f" data-no="{no}" data-src="{esc(row)}">{f"<b>{label}</b> " if label else ""}{shown} '
            + button("edit", "✎", "small") + "</div>")


def song_page(n):
    s, order = song(n), numbers()
    k, open_points = order.index(n), left(s)
    waiting = [m for m in order if m != n and left(song(m))]
    after = next((m for m in waiting if m > n), waiting[0] if waiting else None)
    bar = ['<a href="/">☰ ಎಲ್ಲ ಹಾಡುಗಳು</a>']
    if k:
        bar.append(f'<a href="/{order[k - 1]}.html">← {order[k - 1]}</a>')
    bar.append(f"<b>{n}. {esc(s['head']['title'])}</b>")
    if k + 1 < len(order):
        bar.append(f'<a href="/{order[k + 1]}.html">{order[k + 1]} →</a>')
    if s["song"]:
        bar.append(f'<span class="ok">✓ ಹಾಡು ನೋಡಿ ಆಗಿದೆ / song checked {s["song"]}</span>' + button("song-uncheck", "ರದ್ದು / undo", "small"))
    elif open_points:
        bar.append(button("next-open", f"⚠ {open_points}: ಮುಂದಿನದು / next ↓"))
    if not s["song"]:
        bar.append(button("song-check", "✓ ಇಡೀ ಹಾಡು ಸರಿ / whole song right", "yes"))
    if after:
        bar.append(f'<a href="/{after}.html">⚠ {after} →</a>')
    span = build.pages_of(s["head"])
    scan = ('<div class="scan"><div class="bar2">' + "".join(
        button("page", str(build.label(p)), "small", page=p) for p in span)
        + button("turn", "⟳", "small") + f'</div><img data-page="{span[0]}" src="/page/{span[0]}.png" alt=""></div>')
    out = []
    section = None
    for no, row in enumerate(s["rows"], 1):
        row = row.strip()
        if row.startswith(("# ", "%page")):
            break
        if row.startswith("= "):
            section = row[2:]
            out.append(f"<h3>{esc(section)}</h3>")
        elif section and row:
            out.append(field(s, no))
        elif row:
            key = row.split(":", 1)[0]
            if key in HEADS:
                out.append(field(s, no, HEADS[key]))
    points = {}
    for text, no, settled in s["points"]:
        points.setdefault(no, []).append((text, settled))
    for text, settled in points.get(None, []):
        out.append(f'<p class="point">⚠ {esc(text)}</p>')
    for b in s["data"]["blocks"]:
        if "heading" in b:
            out.append(f"<h3>{esc(b['heading'])}</h3>"
                       + (f'<div class="remark">ಸೂಚನೆ: {esc(b["remark"])}</div>' if b.get("remark") else ""))
            continue
        mine = points.get(b["no"], [])
        is_open = any(not settled for _, settled in mine)
        extra = "".join(f'<div class="{"ok" if settled else "point"}">{"✓" if settled else "⚠"} {esc(t)}</div>' for t, settled in mine)
        if b.get("remark"):
            extra += f'<div class="remark">ಸೂಚನೆ: {esc(b["remark"])}</div>'
        mark = (f'<span class="ok">✓ {b["seen"]}</span>' + button("uncheck", "ರದ್ದು / undo", "small") if b["seen"]
                else button("check", "✓ ಸರಿ ಇದೆ", "yes"))
        out.append(f'<div class="line{" open" if is_open else " seen" if b["seen"] else ""}" data-no="{b["no"]}" data-page="{b["page"]}" '
                   f'data-notes="1" data-src="{esc(b["src"])}">{notation(b["line"], b.get("cue", ""))}{extra}<div class="do">{mark}'
                   + button("edit", "✎ ತಿದ್ದಿ") + f'<span>ಪುಟ {build.label(b["page"])} · {sums(b["line"])}</span></div></div>')
    return shell(f"{n}. {s['head']['title']}", "".join(bar),
                 f'<div class="two" data-song="{n}" data-help="{esc(HELP)}">{scan}<div>{"".join(out)}</div></div>')


def index_page():
    every = [song(n) for n in numbers()]
    rows = []
    for s in every:
        h, todo = s["head"], [t for t, _, settled in s["points"] if not settled]
        rows.append(f'<tr class="{"open" if todo else "seen" if s["song"] else ""}"><td>{s["n"]}</td><td><a href="/{s["n"]}.html">{esc(h["title"])}</a></td>'
                    f'<td>{esc(h["by"])}</td><td>{esc(h["raga"])}</td><td>{esc(h["tala"])}</td><td>{build.label(build.pages_of(h)[0])}</td>'
                    f'<td>{"✓" if s["song"] else ""}</td><td class="point">{"<br>".join("⚠ " + esc(t) for t in todo)}</td></tr>')
    checked = sum(bool(s["song"]) for s in every)
    bar = (f"<b>{esc(build.BOOK['book'])}: {checked} / {len(every)} ಹಾಡು ನೋಡಿ ಆಗಿದೆ / checked</b>"
           '<label><input type="checkbox" id="only-open"> ⚠ ಇರುವುದು ಮಾತ್ರ / only songs with doubts</label>')
    return shell(build.BOOK["book"] + ": ಪರಿಶೀಲನೆ", bar, f'<table class="list">{"".join(rows)}</table>')


@functools.lru_cache(40)
def page_image(number):
    page = fitz.open(PDF)[number - 1]
    turn = build.PAGES["turns"].get(str(number), build.PAGES["turn"])
    zoom = 1400 / (page.rect.height if turn % 180 else page.rect.width)
    return page.get_pixmap(matrix=fitz.Matrix(zoom, zoom).prerotate(turn), colorspace=fitz.csGRAY).tobytes("png")


# ---- changes ----------------------------------------------------------------

def save(body):
    n, do = int(body["song"]), body["do"]
    if n not in numbers():
        raise ValueError("no such song")
    today = datetime.date.today().isoformat()
    with LOCK:
        seen = build.seen()
        mine = seen.setdefault(str(n), {})
        lines = mine.setdefault("lines", {})
        rows = typed_path(n).read_text(encoding="utf-8").splitlines()
        if "no" in body:
            at = int(body["no"]) - 1
            if not 0 <= at < len(rows) or rows[at].strip() != body["old"].strip():
                raise ValueError(STALE)
        if do == "check":
            lines[rows[at].strip()] = today
        elif do == "uncheck":
            lines.pop(rows[at].strip(), None)
            mine.pop("song", None)
        elif do == "edit":
            new = " ".join(body["text"].split())
            if not new:
                raise ValueError("ಸಾಲು ಖಾಲಿ ಇದೆ / the line is empty")
            if body.get("notes"):
                build.items(new.partition(";")[0])
                lines[new] = today
            elif re.match(r"[=#%!*]", new) or (":" in rows[at] and rows[at].split(":")[0] in HEADS
                                               and new.split(":")[0] != rows[at].split(":")[0]):
                raise ValueError("ಸಾಲಿನ ಆರಂಭ ಬದಲಾಗಬಾರದು / the start of the line must stay")
            rows[at] = new
            text = "\n".join(rows) + "\n"
            try:
                head = build.load(n, text)[0]
                build.typed.scale(head.get("aro", "")), build.typed.scale(head.get("ava", ""))
                if head["tala"] not in build.TALAS:
                    raise ValueError("ಈ ತಾಳ ಗೊತ್ತಿಲ್ಲ / unknown tala: " + head["tala"])
            except SystemExit as e:
                raise ValueError(str(e))
            write(typed_path(n), text)
        elif do == "song-check":
            mine["song"] = today
        elif do == "song-uncheck":
            mine.pop("song", None)
        else:
            raise ValueError("unknown request")
        write(build.SEEN, json.dumps(seen, ensure_ascii=False, indent=1) + "\n")
        build.build(n)
    return {"saved": True}


def write(path, text):
    """Written beside it first, so that a file is never left half written."""
    fresh = path.with_suffix(".new")
    with open(fresh, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    fresh.replace(path)


def preview(body):
    line, _, cue = body["text"].partition(";")
    items = build.items(line)
    return {"html": notation(items, cue.strip()), "sums": sums(items)}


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
        self.send_header("Cache-Control", "max-age=3600" if kind == "image/png" else "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        try:
            if path in ("/", "/index.html"):
                return self.send(index_page(), "text/html; charset=utf-8")
            if path == "/editor.js":
                return self.send((HERE / "editor.js").read_bytes(), "text/javascript; charset=utf-8")
            m = re.fullmatch(r"/(\d+)\.html", path)
            if m and int(m[1]) in numbers():
                return self.send(song_page(int(m[1])), "text/html; charset=utf-8")
            m = re.fullmatch(r"/page/(\d+)\.png", path)
            if m:
                with LOCK:
                    return self.send(page_image(int(m[1])), "image/png")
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
    port = int(given[0]) if given else 8003
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Editor: http://localhost:{port}/   (Ctrl+C to stop)", flush=True)
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://localhost:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
