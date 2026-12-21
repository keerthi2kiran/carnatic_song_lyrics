"""Put the PDF pages of one SSP composition beside its Kannada notation, to
check it by eye before setting "checked": true in its data file.

    python -B code/ssp/compare.py 29.9.2 [out-folder]

Needs PyMuPDF and Pillow, Chrome, and the PDFs in PDFS below. Writes
<id>-side.png (and the HTML it screenshots) to out-folder, by default the
system temp folder.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz
from PIL import Image

try:
    from . import kannada, render
except ImportError:
    import kannada
    import render

CODE = Path(__file__).resolve().parent.parent
PDFS = Path(r"G:\Keerthi\carnatic_song_lyrics\SSP")
CHROME = r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"


def screenshot(data, out, width=760):
    css = (CODE / "site" / "style.css").read_text(encoding="utf-8")
    title = " · ".join(kannada.text(data[k]) for k in ("type", "tala", "composer"))
    page = f"""<!DOCTYPE html><html lang="kn" data-theme="light"><head><meta charset="utf-8"><style>{css}
body{{padding:12px 16px;background:#fff}} main{{max-width:none}}</style></head><body><main class="song">
<section class="notation ssp"><h2>{data['id']} · {title}</h2>
<div class="written" lang="kn">{render.notation(data, True)}</div></section></main></body></html>"""
    html_path = out / f"{data['id']}.html"
    html_path.write_text(page, encoding="utf-8")
    png = out / f"{data['id']}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={width},6000",
                    f"--screenshot={png}", html_path.as_uri()], check=True, capture_output=True)
    shot = Image.open(png).convert("RGB")
    px, h = shot.load(), shot.height
    background = px[2, shot.height - 2]
    while h > 50 and all(px[x, h - 1] == background for x in range(0, shot.width, 7)):
        h -= 1
    return shot.crop((0, 0, shot.width, h + 20))


def main():
    name = sys.argv[1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(tempfile.gettempdir())
    data = render.load(name)
    shot = screenshot(data, out)
    source = data["source"]
    doc = fitz.open(PDFS / source["pdf"])
    pages = [Image.frombytes("RGB", (p.width, p.height), p.samples)
             for p in (doc[n - 1].get_pixmap(dpi=96) for n in source["pages"])]
    left = max(p.width for p in pages)
    canvas = Image.new("RGB", (left + 20 + shot.width, max(sum(p.height for p in pages), shot.height)), "white")
    y = 0
    for p in pages:
        canvas.paste(p, (0, y))
        y += p.height
    canvas.paste(shot, (left + 20, 0))
    path = out / f"{name}-side.png"
    canvas.save(path)
    print(path)


if __name__ == "__main__":
    main()
