"""Hand checks, section by section, shared by static.py and the editor.

A notation's sections start at each heading (pallavi, anupallavi...), or at
its first line if that comes before any heading. A checked section is kept
in the notation's own file as "checks": {"<n>": {"by": name, "on": date}},
n counting sections from 0. Lyrics are checked column by column
(Pallavi, Pallavi_kannada...) in code/checks.json, by page.
"""
import html
import json
from pathlib import Path

CODE = Path(__file__).resolve().parent
LYRICS_CHECKS = CODE / "checks.json"


def section_starts(blocks):
    """Index of the block that starts each section."""
    starts = []
    for i, block in enumerate(blocks):
        if "heading" in block or (not starts and ("line" in block or "notes" in block)):
            starts.append(i)
    return starts


def all_checked(blocks, checks):
    starts = section_starts(blocks)
    return bool(starts) and all(str(n) in (checks or {}) for n in range(len(starts)))


def tick(info, kannada=True):
    """The mark beside a checked heading."""
    if not info:
        return ""
    who = " ".join(v for v in (info.get("by", ""), info.get("on", "")) if v)
    title = ("ಕೈಯಿಂದ ಪರಿಶೀಲಿಸಲಾಗಿದೆ" if kannada else "Checked by hand") + (f": {who}" if who else "")
    return f' <span class="ok" title="{html.escape(title, quote=True)}">✓</span>'


def section_ticks(blocks, checks):
    """{block index: tick html} for the blocks that start a checked section.
    (An older "checked": true, from before section checks, gives no ticks.)"""
    out = {}
    for n, i in enumerate(section_starts(blocks)):
        info = (checks or {}).get(str(n))
        if info:
            out[i] = tick(info)
    return out


def lyrics_checks():
    if LYRICS_CHECKS.exists():
        return json.loads(LYRICS_CHECKS.read_text(encoding="utf-8"))
    return {}
