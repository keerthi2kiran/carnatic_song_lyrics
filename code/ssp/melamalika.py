"""The pages of the two ragamalikas in all 72 melas, each one song made of seven
pieces in code/ssp/data: the pallavi (M0, B0) and twelve melas each (M1 ... M6,
B1 ... B6), which the converters in code/melamalika read from the book.

    MRM  Maha Vaidyanatha Iyer's mēḷarāgamālikā, Praṇatārtihara (Sanskrit)
    BMK  Lāvaṇi Veṅkaṭa Rao's Bāhattara Mēḷakartā (Marathi), which it followed

Of the first, twelve ragas are sung at a time and the pallavi comes back after
them, so each twelve is a section that opens and closes; the second is printed
in the same twelves.
"""
import html
from pathlib import Path

try:
    from . import devanagari, kannada, render
except ImportError:
    import devanagari
    import kannada
    import render

FOLDER = Path(__file__).resolve().parent.parent / "melamalika"
PALLAVI = "praṇatārtihara prabhō purārē"
SANSKRIT = str.maketrans({"e": "ē", "o": "ō"})      # always long in Sanskrit
WORKS = {
    "MRM": {
        "file": "Pranatartihara_Mela_Ragamalika.html", "lyrics": "lyrics.txt", "refrain": PALLAVI,
        "name": "Pranatartihara (72 Mela Ragamalika)", "name_kn": "ಪ್ರಣತಾರ್ತಿಹರ (72 ಮೇಳ ರಾಗಮಾಲಿಕೆ)",
        "composer": "Maha Vaidyanatha Iyer", "composer_kn": "ಮಹಾ ವೈದ್ಯನಾಥ ಅಯ್ಯರ್",
        "lang": "Sanskrit", "lang_kn": "ಸಂಸ್ಕೃತ",
        "facts": "ಶ್ರೀ ರಾಗ (ಪಲ್ಲವಿ), 72 ಮೇಳ ರಾಗಗಳು · ಆದಿ ತಾಳ (2 ಕಳೆ) · ಮಹಾ ವೈದ್ಯನಾಥ ಅಯ್ಯರ್",
        "about": "ಒಂದು ಬಾರಿಗೆ 12 ರಾಗಗಳನ್ನು ಹಾಡುವ ರೂಢಿ; ಪ್ರತಿ 12 ರಾಗಗಳ ನಂತರ ಪಲ್ಲವಿ. ಪ್ರತಿ ರಾಗದ ಚಿಟ್ಟೆ ಸ್ವರದ "
                 "ಎರಡನೇ ಸಾಲಿನ ಉತ್ತರಾರ್ಧ ಮುಂದಿನ ರಾಗದಲ್ಲಿದೆ.",
        "key": [
            ("ಸ ರಿ ಗ", "S R G", "ಮೊದಲ ಕಾಲ: 1 ಎಣಿಕೆ", "first kaala: 1 count"),
            ("ಸ ರಿ ಗ, ಕೆಳಗೆ ಒಂದು ಗೆರೆ", "s r g", "ಎರಡನೇ ಕಾಲ: ½", "second kaala: ½"),
            ("ಕೆಳಗೆ ಎರಡು ಗೆರೆ", "s r g underlined", "ಮೂರನೇ ಕಾಲ: ¼ (ಸಾ: ½)", "third kaala: ¼ (a long letter: ½)"),
            ("; ಮತ್ತು ,", "; and ,", "ವಿಸ್ತಾರ: 1 ಮತ್ತು ½", "held: 1 and ½"),
            ("=", "=", "ಹೊಸ ಸಾಲು ಇಲ್ಲಿ ಆರಂಭ; ಅದಕ್ಕೂ ಮೊದಲಿನದು ಹಿಂದಿನ ಸಾಲಿನ ಕೊನೆ",
             "the new line begins here; what is before it ends the line before"),
        ],
        "tala": "ಆದಿ ತಾಳ, ಎರಡು ಕಳೆ: ಒಂದು ಆವರ್ತ 8 | 4 | 4 ಎಣಿಕೆ. ಗೆರೆಗಳು ಪ್ರತಿ ಅಕ್ಷರಕ್ಕೆ (2 ಎಣಿಕೆ) ಬಿಡಿಯಾಗಿವೆ.",
        "credit": "Notation of the Adyar Library edition (1937, Pandit S. Subrahmanya Sastri; revised by S. Sarada, 1989), "
                  "as given in P. P. Narayanaswami's edition of the <i>Mēḷarāgamālikā</i> and <i>Bāhattara Mēḷakartā</i>, "
                  "PDF pages {pages}. The second chitta svarams are by the composer's brother, Ramaswami Sivan.",
        "other": ("BMK", "ಇದಕ್ಕೆ ಮೊದಲು ರಚಿಸಿದ ಮರಾಠಿ ಮೇಳ ರಾಗಮಾಲಿಕೆ: ಬಾಹತ್ತರ ಮೇಳಕರ್ತಾ"),
    },
    "BMK": {
        "file": "Bahattara_Melakarta.html", "lyrics": "lyrics_bahattara.txt", "refrain": "",
        "name": "Shriman Jo Kari (Bahattara Melakarta)", "name_kn": "ಶ್ರೀಮಾನ್ ಜೋ ಕರೀ (ಬಾಹತ್ತರ ಮೇಳಕರ್ತಾ)",
        "composer": "Lavani Venkata Rao", "composer_kn": "ಲಾವಣಿ ವೆಂಕಟ ರಾವ್",
        "lang": "Marathi", "lang_kn": "ಮರಾಠಿ",
        "facts": "ಮಧ್ಯಮಾವತಿ ರಾಗ (ಧ್ರುಪದ), 72 ಮೇಳ ರಾಗಗಳು · ಆದಿ ತಾಳ · ಲಾವಣಿ ವೆಂಕಟ ರಾವ್ (1883)",
        "about": "72 ಮೇಳಗಳ ಮೊದಲ ರಾಗಮಾಲಿಕೆ, ಮರಾಠಿಯಲ್ಲಿ. ಪುಸ್ತಕದಲ್ಲಿ 12 ರಾಗಗಳ ಆರು ಭಾಗಗಳಾಗಿದೆ.",
        "key": [
            ("ಸ ರಿ ಗ", "s r g", "1 ಘಟಕ; ಒಂದು ಅಕ್ಷರಕ್ಕೆ 4", "1 unit; 4 to a beat"),
            ("ಸಾ ರೀ ಗಾ", "S R G", "2 ಘಟಕ", "2 units"),
            ("·", "·", "ವಿಸ್ತಾರ: ಇನ್ನೊಂದು ಘಟಕ", "held for one more unit"),
            ("ಕೆಳಗೆ ಗೆರೆ", "underlined", "ಎರಡರಷ್ಟು ವೇಗ", "twice as fast"),
        ],
        "tala": "ಆದಿ ತಾಳ: ಒಂದು ಆವರ್ತ 16 | 8 | 8 ಘಟಕ. ಪ್ರತಿ ಅಕ್ಷರದ ಮೊದಲು ಸ್ವಲ್ಪ ಅಂತರವಿದೆ.",
        "credit": "Notation of the Adyar Library edition of Govinda's <i>Saṅgraha Cūḍāmaṇi</i> (1938, Pandit S. Subrahmanya "
                  "Sastri), as given in P. P. Narayanaswami's edition of the <i>Mēḷarāgamālikā</i> and <i>Bāhattara "
                  "Mēḷakartā</i>, PDF pages {pages}. The book writes a held swara with dashes (Ri - is ರೀ here).",
        "other": ("MRM", "ಇದರ ನಂತರ ರಚಿಸಿದ ಸಂಸ್ಕೃತ ಮೇಳ ರಾಗಮಾಲಿಕೆ: ಪ್ರಣತಾರ್ತಿಹರ"),
    },
}


def esc(value):
    return html.escape(value, quote=False)


def of(pieces):
    return pieces[0]["source"]["book"]


def lyrics(book):
    """{"pallavi": [line, ...], "caranam": 72 lines, ...}: IAST, or Devanagari for the Marathi."""
    path, out, section = FOLDER / WORKS[book]["lyrics"], {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            section = out.setdefault(line.strip("[]"), [])
        elif line.strip() and not line.startswith("#"):
            section.append(line.strip())
    if len(out["caranam"]) != 72:
        raise SystemExit(f"{path}: {len(out['caranam'])} lines for 72 melas")
    if book == "BMK":
        out = {k: [devanagari.iast(l) for l in v] for k, v in out.items()}
    return out


def in_kannada(line):
    return kannada.text(line.translate(SANSKRIT))


def verses(lines, numbered, final):
    """The sahitya as the lyrics columns keep it; after every twelfth mela, the pallavi."""
    out = []
    for n, line in enumerate(lines, 1):
        out.append(f"{line} ॥{n}॥" if numbered else line)
        if numbered and n % 12 == 0:
            if final:
                out.append(f"({final})")
            if n < len(lines):
                out.append("")
    return "<br>".join(out)


def song(template, pieces):
    book = of(pieces)
    work, text = WORKS[book], lyrics(book)
    out = dict.fromkeys(template)
    out.update(Name=work["name"], Namekey=work["name"], Name_kannada=work["name_kn"], Composer=work["composer"],
               Composer_kannada=work["composer_kn"], Raga="Ragamalika", Raga_kannada="ರಾಗಮಾಲಿಕೆ",
               Tala="Adi", Tala_kannada="ಆದಿ", Lang=work["lang"], Lang_kannada=work["lang_kn"],
               added={"file": work["file"], "type": "Krithis"}, ssp=pieces,
               Pallavi=verses(text["pallavi"], False, ""),
               Charanam=verses(text["caranam"], True, work["refrain"].replace("ō", "o").replace("ē", "e")),
               Pallavi_kannada=verses([in_kannada(l) for l in text["pallavi"]], False, ""),
               Charanam_kannada=verses([in_kannada(l) for l in text["caranam"]], True, kannada.text(work["refrain"])))
    return out


def pdf_pages(pieces):
    pages = [p for d in pieces for p in d["source"]["pages"]]
    return f"{min(pages)}–{max(pages)}"


def twelve(data, work):
    """One collapsible section: its ragas, their notation, and the pallavi's return."""
    melas = data["melas"]
    first, last = melas[0], melas[-1]
    names = [kannada.name(n) for _, n in melas]
    jump = "".join(f'<li><a href="#mela-{n}">{n}. {esc(kn)}</a></li>' for (n, _), kn in zip(melas, names))
    again = (f'\n<p class="again" lang="kn"><a href="#ssp-{data["id"][0]}0">ಪಲ್ಲವಿ: {esc(kannada.text(work["refrain"]))} …</a></p>'
             if work["refrain"] else "")
    return f"""<details class="twelve" id="melas-{first[0]}">
<summary><b lang="kn">ಮೇಳ {first[0]}–{last[0]}</b> <span lang="kn">{esc(names[0])} – {esc(names[-1])}</span>
<span class="en">{esc(first[1])} – {esc(last[1])}</span></summary>
<ul class="chips melas" lang="kn">{jump}</ul>
<div class="written" lang="kn">
{render.notation(data, True)}
</div>{again}
<details class="printed" lang="en"><summary>Melas {first[0]}–{last[0]} in IAST</summary>
<div class="written">
{render.notation(data, False)}
</div></details>
</details>"""


def key(work):
    body = "".join(f'<tr><td lang="kn">{a}</td><td>{b}</td><td lang="kn">{c}</td><td>{d}</td></tr>' for a, b, c, d in work["key"])
    return (f'<details class="printed"><summary><span lang="kn">ಚಿಹ್ನೆಗಳು</span> Symbols</summary>'
            f'<table class="gkey"><tbody>{body}</tbody></table>'
            f'<p class="hint" lang="kn">{work["tala"]}</p></details>')


def block(pieces):
    work = WORKS[of(pieces)]
    pallavi, rest = pieces[0], pieces[1:]
    checked = all(d.get("checked") for d in pieces)
    note = "" if checked else ('<p class="hint" lang="kn">ಈ ಸ್ವರಲಿಪಿಯನ್ನು PDF ಇಂದ ಯಂತ್ರದ ಮೂಲಕ ಓದಲಾಗಿದೆ; '
                               'ಇನ್ನೂ ಕೈಯಿಂದ ಪರಿಶೀಲಿಸಿಲ್ಲ.</p>')
    note_en = "" if checked else " Read from the PDF by program; not yet checked by hand."
    sections = "\n".join(twelve(d, work) for d in rest)
    other, text = work["other"]
    return f"""<section class="notation ssp mela-malika" id="ssp-{pallavi["id"]}">
<h2>ಸ್ವರಲಿಪಿ <span class="en">Notation</span></h2>
<p class="ssp-facts" lang="kn">{work["facts"]}</p>
<p class="hint" lang="kn">{work["about"]}</p>
{note}
{key(work)}
<div class="written" lang="kn">
{render.notation(pallavi, True)}
</div>
<details class="printed" lang="en"><summary>The same in IAST</summary>
<div class="written">
{render.notation(pallavi, False)}
</div></details>
<h3 lang="kn">ಚರಣ</h3>
{sections}
<p lang="kn"><a href="{WORKS[other]["file"]}">{text} &rsaquo;</a></p>
<p class="hint">{work["credit"].format(pages=pdf_pages(pieces))}{note_en}</p>
</section>"""
