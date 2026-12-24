"""A page to check a song against the book: each line of the scan beside the
notation as read, with the checks and the doubtful places on top.

    python -B code/shataka/review.py 2 <output folder> [<book pdf>]
    python -B code/shataka/review.py all <output folder>    every song, and index.html
"""
import html
import sys
from pathlib import Path

import fitz
from PIL import Image

import read
import shataka

BOOK = Path(r"G:\Keerthi\carnatic_song_lyrics\books\BkKn-B-Venkateshacharya-Purandara-Dāsara-Kṛti-Śataka-0162.Pdf")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def esc(value):
    return html.escape(str(value), quote=False)


def cell(it):
    if "s" in it:
        letter = shataka.SWARA_KN[it["s"]] + (str(it["n"]).translate(SUB) if it.get("n") else "")
        o = it.get("o", 0)
        cls = f' class="{"o" if o > 0 else "m"}{abs(o)}"' if o else ""
        body = f"<b{cls}>{esc(letter)}</b>"
    elif "dot" in it:
        # The book's ೀ on its own or after a long swara (see shataka.joined).
        body = '<b class="hold">.</b>'
    elif "rest" in it:
        body = '<b class="rest">×</b>'
    else:
        return ""
    gk = f'<span class="gk">{"".join(it.get("g", [])).replace("ˇ", "∨").replace("⌒", "")}</span>'
    w = it.get("w", "")
    # ". ." under swaras: no syllable there, as printed
    syl = '<i class="none">.</i>' if w == "." else f"<i>{esc(w)}</i>"
    return f'<span class="c">{gk}{body}{syl}</span>'


def bar(it):
    return f'<span class="bar">{"॥" if it["bar"] == "||" else "।"}</span>'


def notation(items, cue=None):
    """Underlines and arcs as printed: an underline runs over the swaras that
    carry "u" (a bar with "u" inside it), a new one starts at "sp"; an arc
    runs from the note with "arc" to the one shataka.joined marks "_close".
    cue: the words printed after the swaras ("ಗಜವದನ ಬೇಡುವೆ"), in the sahitya row."""
    out, in_ul, arcs = [], False, 0
    shown = shataka.joined(items)
    # an arc past the last note goes on in the next line; "⌒" marks its other end
    timed = [it for it in items if "bar" not in it]
    going_on = any(it.get("arc") and i + it["arc"] > len(timed) for i, it in enumerate(timed))

    def cut_arcs():
        """An arc that runs on over the end of an underline: closed here, and
        opened again after it, its two ends left without a curve."""
        for k in range(len(out) - 1, -1, -1):
            if arcs and out[k].startswith('<span class="arc'):
                out[k] = out[k].replace('">', ' on">')
                break
        out.append("</span>" * arcs)

    for i, it in enumerate(shown):
        under = bool(it.get("u"))
        ends = in_ul and (not under or it.get("sp"))
        starts = under and (ends or not in_ul)
        if ends or starts:
            cut_arcs()
            if ends:
                out.append("</span>")
            if starts:
                out.append('<span class="ul">')
            out.append('<span class="arc from">' * arcs)
            in_ul = under
        if "⌒" in it.get("g", []):
            out.append('<span class="arc from">')
            arcs += 1
        if "bar" in it:
            out.append(bar(it))
            continue
        if it.get("arc"):
            out.append('<span class="arc">')
            arcs += 1
        out.append(cell(it))
        closing = min(it.get("_close", 0) + ("⌒" in it.get("g", [])), arcs)
        if going_on and all("bar" in x for x in shown[i + 1:]):
            cut_arcs()
            arcs = closing = 0
        out.append("</span>" * closing)
        arcs -= closing
    out.append("</span>" * arcs)
    if in_ul:
        out.append("</span>")
    if cue:
        out.append(f'<span class="c cue"><span class="gk"></span><b>\u00a0</b><i>{esc(cue)}</i></span>')
    return f'<div class="nl">{"".join(out)}</div>'


def scale(notes):
    return '<div class="nl scale">' + "".join(cell(n) for n in notes) + "</div>"


CSS = """
body{font-family:"Noto Sans Kannada","Tunga",sans-serif;margin:1.5rem;color:#222;max-width:1400px}
h1{font-size:1.5rem;margin:.2rem 0} .meta{color:#555}
table.rows{border-collapse:collapse;width:100%} .rows td{border-top:1px solid #ddd;padding:.6rem .4rem;vertical-align:middle}
.rows td.scan img{width:520px;display:block} .rows td.where{color:#888;font-size:.8rem;width:5rem}
tr.doubt td{background:#fff4d6} tr.looked td{background:#eef7ee} .doubt-text{font-size:.85rem;color:#8a5a00;margin-top:.3rem}
.nl{display:flex;flex-wrap:wrap;align-items:flex-end;font-size:1.35rem;line-height:1}
.c{display:inline-flex;flex-direction:column;align-items:center;min-width:1.5em;margin:0 .05em}
.c .gk{height:.9em;font-size:.8em;line-height:.7em} .c b{font-weight:normal;position:relative;padding:.25em 0 .4em}
.c i{font-style:normal;font-size:.9em;min-height:1.2em;padding-top:.35em;color:#1b4f8a}
b.o1::before{content:"";position:absolute;top:-.12em;left:50%;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%;background:currentColor}
b.m1::after{content:"";position:absolute;bottom:.24em;left:50%;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%;background:currentColor}
.ul{display:inline-flex;align-items:flex-end;background:linear-gradient(currentColor,currentColor) no-repeat;
    background-size:calc(100% - .3em) 1.5px;background-position:.15em calc(100% - 1.45em);margin:0 .25em}
.arc{display:inline-flex;align-items:flex-end;position:relative}
.arc::before{content:"";position:absolute;left:.25em;right:.25em;top:-.3em;height:.5em;border-top:1.5px solid currentColor;border-radius:50% 50% 0 0}
.arc.on::before{right:0;border-top-right-radius:0} .arc.from::before{left:0;border-top-left-radius:0}
b.rest{font-size:1.3em;line-height:.8} .bar{padding:0 .3em .25em;align-self:center}
.resolved-text{font-size:.85rem;color:#256b2b;margin-top:.3rem} .c i.none{font-weight:bold;font-size:1.1em} .c.cue{align-items:flex-start;margin-left:.6em} .note{color:#555} .checks li{margin:.15rem 0} .bad{color:#a40000} .ok{color:#256b2b}
.scale{font-size:1.2rem;margin:.3rem 0} .lyrics p{margin:.2rem 0}
"""


def button(do, label, cls="", **data):
    extra = "".join(f' data-{k}="{html.escape(str(v))}"' for k, v in data.items())
    return f'<button type="button" class="{cls}" data-do="{do}"{extra}>{esc(label)}</button>'


def page(data, crops, edit=False):
    """edit: with the buttons of editor.py."""
    problems, notes = shataka.check(data)
    found = [(p, shataka.closed(data, p)) for p in shataka.points(data)[0]]
    title = f"{data['number']}. {data['title']} — {data['heading']}".rstrip(" —")
    out = [f"<!DOCTYPE html><html lang=\"kn\"><head><meta charset=\"utf-8\"><title>{esc(title)} (ಪರಿಶೀಲನೆ)</title>"
           f"<style>{CSS}</style></head><body>",
           f"<h1>{esc(title)}</h1>",
           f"<p class=\"meta\">ರಾಗ: {esc(data['raga'])} · ತಾಳ: {esc(data['tala'])} · ಸ್ವರ: {esc(data['notation_by'][1])} "
           f"({esc(data['notation_by'][0])}) · {esc(data['source']['book'])}, ಪುಟ "
           f"{'–'.join(map(str, data['source']['book_pages']))} (PDF {'–'.join(map(str, data['source']['pdf_pages']))})</p>",
           *[f'<div class="scale-row">{label} {scale(data[k])}'
             + (button("edit-scale", "✎ ತಿದ್ದಿ", which=k) if edit else "") + "</div>"
             for k, label in (("arohana", "ಆ."), ("avarohana", "ಅ."))],
           "<h2>ಪರಿಶೀಲನೆ / Checks</h2><ul class=\"checks\">"]
    if edit:
        for p, done in found:
            lines = [i for group in p["lines"] for i in group]
            go = f' <a href="#b{lines[0]}">ಸಾಲು ನೋಡಿ ↓</a>' if lines else ""
            key = shataka.point_key(p)
            if not done:
                out.append(f'<li class="bad open"{"" if lines else " data-open"}>⚠ {esc(p["where"])}: {esc(p["text"])}{go} '
                           + button("accept", "✓ ಸರಿ ಇದೆ", "yes", key=key) + "</li>")
            elif key in data.get("accepted", {}):
                out.append(f'<li class="ok">✓ {esc(p["where"])}: {esc(p["text"])} '
                           + button("unaccept", "ರದ್ದು / undo", "undo", key=key) + "</li>")
        notes = [n for n in notes if not n[1].startswith("ನೋಡಿ ಆಗಿದೆ")]
    else:
        out += [f'<li class="bad">⚠ {esc(w)}: {esc(t)}</li>' for w, t in problems]
    out += [f'<li class="ok">✓ {esc(w)}: {esc(t)}</li>' for w, t in notes]
    out.append("</ul><h2>ಸಾಹಿತ್ಯ (ಪುಸ್ತಕದಲ್ಲಿ ಇದ್ದಂತೆ)</h2><div class=\"lyrics\">")
    for heading, verses in data["lyrics"].items():
        if edit:
            out.append(f'<div class="lyric" data-heading="{html.escape(heading)}">')
        for n, verse in enumerate(verses, 1):
            mark = f" ॥ {shataka_digits(n)} ॥" if len(verses) > 1 else ""
            out.append(f"<p><b>{esc(heading)}</b>: {esc(' / '.join(verse))}{mark}</p>")
        if edit:
            out.append(button("edit-lyric", "✎ ತಿದ್ದಿ") + "</div>")
    out.append("</div><h2>ಸ್ವರ ಸಾಹಿತ್ಯ: ಪುಸ್ತಕ | ಓದಿದ್ದು</h2><table class=\"rows\">")
    n = 0
    for number, block in enumerate(data["blocks"]):
        if "heading" in block:
            out.append(f'<tr><td colspan="3"><h3>{esc(block["heading"])}</h3></td></tr>')
        elif "line" in block:
            img = crops[n]
            n += 1
            doubt = block.get("doubt")
            looked = block.get("checked")
            here = [p["text"] for p, done in found if not done and any(number in g for g in p["lines"])]
            if edit:
                extra = "".join(f'<div class="doubt-text">⚠ {esc(t)}</div>' for t in here)
                if looked and doubt:
                    extra += f'<div class="resolved-text">{esc(doubt)}</div>'
            else:
                extra = f'<div class="doubt-text">⚠ {esc(doubt)}</div>' if doubt and not looked else ""
            if looked:
                extra += (f'<div class="resolved-text">✓ {"ತಿದ್ದಿ " if block.get("was") else ""}'
                          f'ನೋಡಿ ಆಗಿದೆ / checked {esc(looked["on"])}</div>')
            if block.get("resolved"):
                r = block["resolved"]
                extra += f'<div class="resolved-text">✓ {esc(r["on"])}: {esc(r["note"])}</div>'
            sangati = f'<br>ಸಂಗತಿ {block["sangati"]}' if block.get("sangati") else ""
            if edit:
                extra += ('<div class="do">' + (button("uncheck", "ರದ್ದು / undo", "undo", block=number) if looked else
                                                button("check", "✓ ಸರಿ ಇದೆ", "yes", block=number))
                          + button("edit", "✎ ತಿದ್ದಿ", block=number) + "</div>")
                doubt = here
            elif looked:
                doubt = None
            state = " class=doubt data-open" if doubt else " class=looked" if looked else ""
            out.append(f'<tr id="b{number}"{state}><td class="where">PDF {block["page"]}{sangati}</td><td class="scan"><img src="{img}" alt=""></td>'
                       f"<td class=\"read\">{notation(block['line'], block.get('cue'))}{extra}</td></tr>")
        elif "note" in block:
            out.append(f'<tr><td></td><td colspan="2" class="note">{esc(block["note"])}</td></tr>')
    out.append("</table></body></html>")
    return "\n".join(out)


def shataka_digits(n):
    return str(n).translate(str.maketrans("0123456789", "೦೧೨೩೪೫೬೭೮೯"))


def index(folder, songs):
    """All the songs in book order, with what is still open in each."""
    rows, open_songs = [], 0
    for data in songs:
        n = data["number"]
        problems, _ = shataka.check(data)
        checked = bool(data.get("checked"))
        points = [f"{w}: {t}" for w, t in problems]
        open_songs += bool(points)
        state = "✓ ನೋಡಿ ಆಗಿದೆ / checked" if checked else (f"⚠ {len(points)}" if points else "")
        rows.append(f'<tr class="{"doubt" if points else "looked" if checked else ""}"><td>{n}</td><td><a href="{n}.html">{esc(data["title"])}</a></td>'
                    f'<td>{esc(data["raga"])}</td><td>{esc(data["tala"])}</td><td>{data["source"]["book_pages"][0]}</td><td>{state}</td>'
                    f'<td class="points">{"<br>".join(map(esc, points))}</td></tr>')
    return "\n".join([f'<!DOCTYPE html><html lang="kn"><head><meta charset="utf-8"><title>ಕೃತಿ ಶತಕ: ಪರಿಶೀಲನೆ</title><style>{CSS}'
                      ".list{border-collapse:collapse} .list td,.list th{border-top:1px solid #ddd;padding:.35rem .6rem;text-align:left;vertical-align:top}"
                      " .points{font-size:.85rem;color:#8a5a00;max-width:44rem}</style></head><body>",
                      "<h1>ಪುರಂದರದಾಸರ ಕೃತಿ ಶತಕ: ಪರಿಶೀಲನೆ</h1>",
                      f"<p>{len(songs)} ಹಾಡುಗಳು; {open_songs} ಹಾಡುಗಳಲ್ಲಿ ನೋಡಬೇಕಾದ ಅಂಶಗಳಿವೆ / {len(songs)} songs, {open_songs} with points to look at</p>",
                      '<table class="list"><tr><th></th><th>ಹಾಡು</th><th>ರಾಗ</th><th>ತಾಳ</th><th>ಪುಟ</th><th></th><th>ನೋಡಬೇಕಾದ ಅಂಶಗಳು</th></tr>',
                      *rows, "</table></body></html>"])


def main(argv):
    if argv[0] == "all":
        songs = [shataka.load(p.stem) for p in sorted((Path(__file__).parent / "data").glob("*.json"), key=lambda p: int(p.stem))]
        for data in songs:
            main([str(data["number"])] + argv[1:])
        (Path(argv[1]) / "index.html").write_text(index(Path(argv[1]), songs), encoding="utf-8")
        return
    number, folder = argv[0], Path(argv[1])
    pdf = Path(argv[2]) if len(argv) > 2 else BOOK
    data = shataka.load(number)
    out = folder / f"{number}.html"
    crops = make_crops(data, folder, pdf)
    out.write_text(page(data, crops), encoding="utf-8")
    print("wrote", out)


def crop_names(data):
    return [f"img/{data['number']}_{i:02d}.png" for i, _ in enumerate(b for b in data["blocks"] if "line" in b)]


def make_crops(data, folder, pdf=BOOK):
    (folder / "img").mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    crops = crop_names(data)
    for name, block in zip(crops, (b for b in data["blocks"] if "line" in b)):
        # from the page as read (turned straight where it was tilted)
        gray = read.page_gray(doc, block["page"])
        y0, y1 = block["y"]
        w = gray.shape[1]
        img = Image.fromarray(gray[max(y0, 0):y1, int(w * 0.02):int(w * 0.98)])
        img.save(folder / name)
    return crops


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
