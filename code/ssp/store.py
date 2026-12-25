"""Reading and writing code/ssp/data/<id>.json, for convert.py and the editor."""
import json


def protected(path):
    """A file corrected or checked by hand: the converter leaves it alone."""
    if not path.exists():
        return False
    first = path.read_text(encoding="utf-8").split("\n", 1)[0]
    return '"checked": true' in first or '"edited": true' in first


def write(path, data):
    """One item to a line, so that a hand correction is easy to find. Keys
    starting with _ are working values of the renderer and are left out."""
    head = f'"id": {json.dumps(data["id"])}, "checked": {json.dumps(bool(data.get("checked")))}'
    if data.get("edited"):
        head += ', "edited": true'
    lines = ["{" + head + ","]
    rest = {k: v for k, v in data.items() if k not in ("id", "checked", "edited", "blocks")}
    for k, v in rest.items():
        lines.append(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},")
    lines.append(' "blocks": [')
    clean = lambda it: {k: v for k, v in it.items() if not k.startswith("_")}
    for n, block in enumerate(data["blocks"]):
        comma = "," if n < len(data["blocks"]) - 1 else ""
        kind = "line" if "line" in block else "fix" if "fix" in block else None
        if kind:
            inner = ",\n   ".join(json.dumps(clean(it), ensure_ascii=False) for it in block[kind])
            extra = f'"verses": {json.dumps(block["verses"])}, ' if "verses" in block else ""
            if block.get("as_written"):
                extra += '"as_written": true, '
            lines.append(f'  {{"page": {block.get("page", 0)}, {extra}"{kind}": [\n   {inner}]}}{comma}')
        else:
            lines.append("  " + json.dumps(block, ensure_ascii=False) + comma)
    lines.append(" ]")
    lines.append("}")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
