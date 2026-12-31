# -*- coding: utf-8 -*-
"""A page to approve the doubtful readings listed in findings.txt.

    python -X utf8 -B code/unsung/review.py [port]      (default 8028)
    python -X utf8 -B code/unsung/review.py check       (are all readings really in their songs?)

then open http://localhost:8028/ . Every click is saved in decisions.json here.
Nothing else is changed; approved corrections are applied separately.
The page itself is the one of code/lyrics_check/review.py.
"""
import html
import json
import re
import sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
DOCS = CODE.parent / "docs"
sys.path.insert(0, str(CODE))
from lyrics_check import review     # noqa: E402
from sung import CELL               # noqa: E402

GROUPS = ["Reading proposed", "No reading proposed: type yours", "Jathis with ಜ್ಗ, ಗ್ಡು and the like",
          "Only under the swaras"]
NOTE = "The notation prints it so; the lyrics were put together from the notation."


def songs_of(path):
    """{page: [text lines]} of a lyrics file."""
    out, page = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("="):
            page = line[1:].strip()
            out[page] = []
        elif page and line.strip() and not re.match(r"\[|#", line):
            out[page].append(line.strip())
    return out


def find(lines, found):
    """The line with the reading, and the reading as that line parts it into words."""
    loose = re.compile(r"\s*".join(map(re.escape, found.replace(" ", ""))))
    for line in lines:
        m = loose.search(line)
        if m:
            return line, m[0]
    return "", ""


def build(missing=None):
    made = songs_of(HERE / "lyrics-made.txt")
    made.update(songs_of(HERE / "lyrics.txt"))
    listed = {s["f"]: s for s in json.loads((DOCS / "static" / "songs.json").read_text(encoding="utf-8"))}
    items, group = {}, 0
    page = None
    for line in (HERE / "findings.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("= "):
            start = line[2:].strip()
            page = next((p for p in made if p == start), None) or next(
                (p for p in made if p.startswith(start + "_")), None)
            if page is None and (DOCS / (start + ".html")).exists():
                page = start
            if page is None and missing is not None:
                missing.append((start, "no such page"))
        elif line.startswith("* ") and page:            # a jathi: only to be looked at
            found, where = line[2:].strip(), page
            add(items, listed, where, 2, found, "", *find(made[where], found), missing)
        elif line.strip() and not line.startswith("#") and page:
            swaras = line.startswith("~ ")
            lines = made.get(page, [])
            if swaras:          # the syllables of the whole notation, joined
                cells = CELL.findall((DOCS / (page + ".html")).read_text(encoding="utf-8"))
                lines = ["".join(html.unescape(x[1]) for x in cells)]
            for entry in line.lstrip("~ ").split(" | "):
                m = re.match(r"(.+?) > ([^\[]+?)(?: \[(.+)\])?$", entry.strip())
                assert m, entry
                proposed = "" if m[2] == "?" else m[2]
                text, shown = find(lines, m[1])
                if swaras and shown:
                    at = text.index(shown)
                    text = text[max(0, at - 40):at + len(shown) + 40]
                add(items, listed, page, 3 if swaras else 0 if proposed else 1, m[1], proposed,
                    text, shown, missing, m[3] or "")
    return sorted(items.values(), key=lambda i: (i["group"], i["title"]))


def add(items, listed, page, group, found, proposed, line, shown, missing, note=""):
    if not line or found == proposed:
        if missing is not None:
            missing.append((page, found))
        return
    song = listed.get(page + ".html", {})
    key = page + "|" + found
    items[key] = {"key": key, "group": group, "file": page + ".html",
                  "title": song.get("k") or song.get("t") or page.replace("_", " "),
                  "composer": song.get("c") or "", "places": [" ".join(page.split("_")[:2])],
                  "found": shown, "against": "", "proposed": proposed, "note": note, "line": line}


if __name__ == "__main__":
    gone = []
    items = build(gone)
    print(len(items), "to review:", {g: sum(i["group"] == n for i in items) for n, g in enumerate(GROUPS)})
    for page, found in gone:
        print("not in the lyrics:", page, found)
    if sys.argv[1:] != ["check"]:
        port = int(sys.argv[1]) if len(sys.argv) > 1 else 8028
        review.GROUPS, review.DECISIONS = GROUPS, HERE / "decisions.json"
        review.Handler.items = items
        print(f"http://localhost:{port}/", flush=True)
        ThreadingHTTPServer(("127.0.0.1", port), partial(review.Handler, directory=str(DOCS))).serve_forever()
