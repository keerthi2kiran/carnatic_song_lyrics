"""Read each raga's mūrcchana (ārohaṇa and avarohaṇa) from Sangita Sampradaya
Pradarshini into code/ssp/murcchana.json.

    python -B code/ssp/murcchana.py [PDF folder]

The site shows these on the pages of songs with SSP notation, as SSP prints
them, in place of the scale looked up elsewhere (code/ragas.json). A raga is
keyed by its janya number ("29.9") or, for a mela raga, its mela number ("29"),
as in the "janya" and "mela" of each file in code/ssp/data.
"""
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convert  # noqa: E402
import pdfpage  # noqa: E402

OUT = Path(__file__).resolve().parent / "murcchana.json"
# Misprints too ("āōhaṇa", "ōhaṇa", "avaōhaṇa"), and "mūrcchana =⇒ ārōhaṇa:" on one row.
LABEL = re.compile(r"^(?:mūrcchana\s*)?(?:=⇒\s*)?(\w*[oō]haṇam?)\s*:")
MELA = re.compile(r"^MĒḶA (\d+)\b")
JANYA = re.compile(r"^(\d+\.\d+) (.+)$")


def after_colon(row, following):
    """The row without its label ("ārohaṇa:"), or the next row when the
    swaras are printed under the label."""
    colon = next(i for i, g in enumerate(row.glyphs) if g.c == ":" and g.text_font)
    rest = row.glyphs[colon + 1:]
    if not rest:
        if following is None:
            return None
        rest = following.glyphs
    rest = convert.Row(rest)
    rest.page_marks = row.page_marks
    return rest


def read_book(path, book, found, report):
    doc = fitz.open(path)
    key = name = None
    for index in range(doc.page_count):
        page = pdfpage.read(doc[index])
        rows, marks = convert.page_rows(page)
        for at, row in enumerate(rows):
            text = row.text
            if row.kind == "title":
                m = MELA.match(text)
                j = JANYA.match(text)
                if m:
                    key, name = m.group(1), text.split("—", 1)[-1].strip().lower()
                elif j:
                    key, name = j.group(1), j.group(2).split("—", 1)[-1].strip()
                continue
            label = LABEL.match(text)
            if not label or key is None:
                continue
            row.page_marks = marks
            swaras = after_colon(row, rows[at + 1] if at + 1 < len(rows) else None)
            if swaras is None:
                report.append(f"{key} ({name}) p. {page.number}: no swaras after {label.group(1)}")
                continue
            items = convert.parse_swara_row(swaras, page, [])
            for it in items:
                it.pop("u", None)       # the border of the box it is printed in
            while items and (items[-1].get("x") == "," or "dot" in items[-1]):
                items.pop()             # "S ," and "s ·": the end of each side
            side = "av" if label.group(1).startswith("av") else "a"
            entry = found.setdefault(key, {"raga": name, "book": book, "page": page.number})
            if side in entry:
                report.append(f"{key} ({name}) p. {page.number}: a second {label.group(1)}, kept the first")
                continue
            entry[side] = items


def main(argv):
    folder = Path(argv[1]) if len(argv) > 1 else convert.PDFS
    found, report = {}, []
    for pdf, book in convert.BOOKS:
        read_book(folder / pdf, book, found, report)
    for key, entry in found.items():
        if "a" not in entry or "av" not in entry:
            report.append(f"{key} ({entry['raga']}): only one side")
    data = {"_help": __doc__.strip().splitlines()[0] + " Made by code/ssp/murcchana.py.",
            "ragas": dict(sorted(found.items(), key=lambda kv: [int(p) for p in kv[0].split(".")]))}
    with open(OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("{" + f'"_help": {json.dumps(data["_help"], ensure_ascii=False)},\n"ragas": {{\n')
        handle.write(",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}"
                                for k, v in data["ragas"].items()))
        handle.write("\n}}\n")
    print(f"{len(found)} ragas")
    for line in report:
        print(" ", line)
    if convert.unknown:
        print("  unread symbols:", dict(convert.unknown))


if __name__ == "__main__":
    main(sys.argv)
