"""Sangita Ratnakara in Kannada: typed/<chapter>-<section>.txt -> review/<same>.html, with the scans beside.

python -B code/ratnakara/build.py 1-1

Line marks in typed/: = and == titles; @ part heading | Sanskrit;
# (n) Kannada title | Sanskrit title | verses | scan halves;
V verse (/ = new line); S small heading; T translation; C comment; L list item; N<n> note;
G table row (cells split by |; the first row is the header);
X our own explanation, not in the book ( | = new paragraph); Q doubt for the reviewer.
ಜೀವನ* (of the jiva, not "life") gets a * note of ours after the notes of its section.
"""
import html, re, sys
from pathlib import Path
HERE = Path(__file__).parent
PDF = Path('G:/Keerthi/carnatic_song_lyrics/Sangeetha Ratnakara')
STOP = 'ಕಖಗಘಚಛಜಝಟಠಡಢತಥದಧಪಫಬಭಶಷಸಹ'

STAR = '‘ಜೀವನ’ ಎಂದರೆ ಇಲ್ಲಿ ‘ಜೀವನು’ ಎಂಬುದರ ಷಷ್ಠೀ ವಿಭಕ್ತಿ, ಅಂದರೆ ಜೀವಾತ್ಮನ; ‘ಬದುಕು’ ಎಂಬ ಅರ್ಥದ ಜೀವನವಲ್ಲ. (ಅನುವಾದಕರ ಟಿಪ್ಪಣಿ; ಪುಸ್ತಕದ್ದಲ್ಲ.)'

CSS = """
:root{--bg:#fbf8f1;--ink:#2a231b;--soft:#75695a;--line:#e2d8c6;--red:#8c2f1b;--verse:#f4ecdb;--q:#fff1c2}
@media(prefers-color-scheme:dark){:root{--bg:#1b1815;--ink:#eee6d8;--soft:#ad9f8c;--line:#3d362d;--red:#eb9a80;--verse:#26211b;--q:#40361a}}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.75 "Noto Serif Kannada","Tunga","Nirmala UI",serif}
main{max-width:46rem;margin:auto;padding:2rem 16px 5rem}
h1{font-size:1.9rem;line-height:1.35;margin:.2em 0}.sub{color:var(--soft);margin:.1em 0}
h2{color:var(--red);font-size:1.4rem;line-height:1.4;margin:3.2rem 0 0;border-top:1px solid var(--line);padding-top:1.6rem}
h2.part{font-size:1.65rem;color:var(--ink);border-top:3px double var(--line);margin-top:4rem}
h3{font-size:1.08rem;margin:1.6em 0 .2em}
.verses{background:var(--verse);padding:.6rem 1.1rem;border-radius:6px;margin:1rem 0}
.verses p{margin:.7em 0;font-weight:600;overflow-wrap:break-word}
.c{font-size:.95em}.notes{font-size:.86em;line-height:1.65;border-top:1px solid var(--line);margin-top:1.4rem;padding:0}
.notes p{margin:.5em 0;padding-left:2em;text-indent:-2em}.notes p.more{text-indent:0}.notes b{display:inline-block;min-width:2em;text-indent:0}
sup a{color:var(--red);text-decoration:none;padding:0 .15em}:target{background:var(--q)}
.q{background:var(--q);border-radius:6px;padding:.5rem .9rem;font-size:.86em;margin:.6rem 0}
@media(min-width:760px){.g.wide table{font-size:.72em}.g.wide th,.g.wide td{padding:.35em .3em}}
.lo,.hi{position:relative;display:inline-block}.lo::after,.hi::after{content:"";position:absolute;left:50%;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%;background:currentColor}.lo::after{bottom:.02em}.hi::after{top:-.06em}
li.own{list-style:none}.m{border-left:4px solid #b9ab84;padding:.2rem 0 .2rem 1rem;margin:1.2rem 0;font-size:.9em}
.x{border-left:4px solid var(--red);padding:.2rem 0 .2rem 1rem;margin:1.2rem 0;font-size:.95em}.x b{color:var(--red)}.x p{margin:.4em 0}
.g{overflow-x:auto;margin:1rem 0}table{border-collapse:collapse;font-size:.88em;line-height:1.5}td,th{border:1px solid var(--line);padding:.3rem .6rem;text-align:left;vertical-align:top}th{background:var(--verse)}
details{margin:.8rem 0}summary{cursor:pointer;color:var(--red);font-size:.9em}details img{width:100%;background:#fff;margin:.4rem 0}
.key{font-size:.86em;color:var(--soft)}li{margin:.15em 0}
"""

def parse(path):
    secs, titles, part = [], [], ''
    for k, ln in enumerate(path.read_text(encoding='utf8').splitlines(), 1):
        if not ln.strip(): continue
        mark, _, text = ln.partition(' ')
        if mark in ('=', '=='): titles.append(text)
        elif mark == '@': part = text
        elif mark == '#':
            t = [x.strip() for x in text.split('|')]
            secs.append(dict(title=t[0], skt=t[1], range=t[2], scans=t[3].split(), part=part, rows=[])); part = ''
        elif re.fullmatch(r'[VSTCLQXGM]|N\d+', mark): secs[-1]['rows'].append((mark, text))
        else: sys.exit(f'{path.name}:{k}: unknown mark {mark!r}')
    return titles, secs

def check(secs):
    bad, last = [], None   # a part may start at any verse
    for s in secs:
        rows = s['rows']; t = s['title']
        refs = sorted(int(x) for _, r in rows for x in re.findall(r'\[\^(\d+)\]', r))
        notes = [int(m[1:]) for m, _ in rows if m[0] == 'N']
        if refs != notes: bad.append(f'{t}: refs {refs} / notes {notes}')
        for m, r in rows:
            if m == 'V':
                for n in re.findall(r'॥(\d+)॥', r):
                    if last is not None and int(n) != last + 1: bad.append(f'verse {n} after {last}')
                    last = int(n)
            for w in re.findall(rf'\S*[ಾ-ೌಅ-ಔಕ-ಹ][ಙಞಣನಮ]್[{STOP}]\S*', re.sub('ಕುನ್ಹನ್|ಸ್ತಾನ್ಪೂರ್ವಾ|ಅಮ್ಹಉ', '', r)): bad.append(f'nasal before stop: {w}')
            for w in re.findall(r'\S*ರ್([ಕ-ಹ])್\1\S*', r): bad.append(f'doubled after r: {r[:40]}')
            if re.search(r'[\u0900-\u0963\u0966-\u097f]', r): bad.append(f'Devanagari left: {r[:40]}')
    return bad, last

def scans(names, out, vol):
    import fitz
    pdf = next(PDF.glob(f'*Vol {vol}*')); d = fitz.open(pdf); out.mkdir(parents=True, exist_ok=True)
    for n in names:
        f = out / f'{"" if vol == 1 else "v2-"}{n}.png'
        if f.exists(): continue
        p = d[int(n[:-1]) - 1]; w, h = p.rect.width, p.rect.height
        a, b = (0, .5) if n[-1] == 'L' else (.5, 1)
        p.get_pixmap(matrix=fitz.Matrix(2.6, 2.6), clip=fitz.Rect(w*a, 0, w*b, h), colorspace=fitz.csGRAY).save(f)

def page(titles, secs, vol=1):
    o = [f'<h1>{titles[0]}</h1>'] + [f'<p class="sub">{t}</p>' for t in titles[1:]]
    o.append(f'<p class="key">ಶಾರ್ಙ್ಗದೇವನ ಸಂಗೀತರತ್ನಾಕರ, ಸಂಪುಟ {vol} (ಆರ್. ಕೆ. ಶೃಂಗಿ ಮತ್ತು ಪ್ರೇಮಲತಾ ಶರ್ಮಾ ಅವರ ಇಂಗ್ಲಿಷ್ ಅನುವಾದದಿಂದ). ಪರಿಶೀಲನೆಗಾಗಿ ಕರಡು.<br>'
             'ಪೂ = ಶ್ಲೋಕದ ಪೂರ್ವಾರ್ಧ, ಉ = ಉತ್ತರಾರ್ಧ. ‘ಕ’ = ಕಲ್ಲಿನಾಥನ ವ್ಯಾಖ್ಯಾನ, ‘ಸಿಂ’ = ಸಿಂಹಭೂಪಾಲನ ವ್ಯಾಖ್ಯಾನ. ಹಳದಿ ಚೌಕಗಳು ಪರಿಶೀಲಕರಿಗೆ ಪ್ರಶ್ನೆಗಳು; ಪುಸ್ತಕದ ಭಾಗವಲ್ಲ.</p>')
    for i, s in enumerate(secs):
        ref = lambda t: re.sub(r'\[\^(\d+)\]', rf'<sup id="r{i}-\1"><a href="#n{i}-\1">\1</a></sup>', html.escape(t))
        if s['part']:
            a, b = s['part'].split(' | '); o.append(f'<h2 class="part">{a}</h2><p class="sub">{b}</p>')
        o.append(f'<h2>{s["title"]}</h2><p class="sub">{s["skt"]} · {s["range"]}</p>')
        o.append('<details><summary>ಮೂಲ ಪುಟಗಳನ್ನು ನೋಡಿ (ಸ್ಕ್ಯಾನ್)</summary>' + ''.join(
            f'<img loading="lazy" src="scans/{"" if vol == 1 else "v2-"}{n}.png" alt="ಸ್ಕ್ಯಾನ್ {n}">' for n in s['scans']) + '</details>')
        rows = list(s['rows'])
        star = 'ಜೀವನ*' in s['title'] or any('ಜೀವನ*' in t for _, t in rows)
        if star:
            at = max((j for j, (m, _) in enumerate(rows) if m[0] in 'NC'), default=len(rows) - 1) + 1
            rows.insert(at, ('N*', STAR))
        was = ''
        for j, (m, t) in enumerate(rows + [('', '')]):
            k = m[:1]
            if k != was:
                o.append({'V': '</div>', 'N': '</div>', 'L': '</ol>', 'G': '</table></div>'}.get(was, ''))
                o.append({'V': '<div class="verses">', 'N': '<div class="notes">', 'L': '<ol>', 'G': f'<div class="g{" wide" if t.count("|") > 9 else ""}"><table>'}.get(k, ''))
            d = 'td' if k == was or (rows + [('', '')] * 2)[j + 1][0] != 'G' else 'th'; was = k   # a single row has no header
            if k == 'V': o.append('<p>' + '<br>'.join(x.strip() for x in t.split(' / ')) + '</p>')
            elif k == 'S': o.append(f'<h3>{ref(t)}</h3>')
            elif k == 'T': o.append(f'<p>{ref(t)}</p>')
            elif k == 'C': o.append(f'<p class="c">{ref(t)}</p>')
            elif k == 'L':
                num = re.match(r'(\d+)\. ', t)        # typed with its number: let the list show it, once
                o.append(f'<li value="{num[1]}">{ref(t[num.end():])}</li>' if num else f'<li{" class=own" if t.startswith("(") else ""}>{ref(t)}</li>')
            elif k == 'G': o.append('<tr>' + ''.join(f'<{d}>{ref(x.strip())}</{d}>' for x in t.split('|')) + '</tr>')
            elif k == 'X': o.append('<div class="x"><b>ಸರಳ ವಿವರಣೆ (ಪುಸ್ತಕದ್ದಲ್ಲ)</b>' + ''.join(f'<p>{x}</p>' for x in html.escape(t).split(' | ')) + '</div>')
            elif k == 'M': o.append(f'<div class="m"><b>ಪಾಠದ ಟಿಪ್ಪಣಿ (ಪುಸ್ತಕದ್ದಲ್ಲ):</b> {ref(t)}</div>')
            elif k == 'Q': o.append(f'<div class="q">❓ {html.escape(t)}</div>')
            elif m == 'N*': o.append(f'<p id="s{i}"><b>*</b>{t}</p>')
            elif k == 'N':
                a, *more = html.escape(t).split(' | ')
                o.append(f'<p id="n{i}-{m[1:]}"><b><a href="#r{i}-{m[1:]}" style="color:inherit">{m[1:]}</a>.</b>{a}</p>' + ''.join(f'<p class="more">{x}</p>' for x in more))
        if star: o = [re.sub(r'ಜೀವನ\*', f'ಜೀವನ<sup><a href="#s{i}">*</a></sup>', x) for x in o]
    # the fonts lack the combining dots: mandra (U+0323) and tara (U+0307) are drawn with CSS
    o = [re.sub(r'([ಅ-ಹ][\u0cbc-\u0ccd]*)([\u0323\u0307])', lambda m: f'<span class="{"lo" if m[2] == chr(0x323) else "hi"}">{m[1]}</span>', x) for x in o]
    return ('<!DOCTYPE html><html lang="kn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>ಸಂಗೀತರತ್ನಾಕರ: {titles[0]}</title><style>{CSS}</style><main>' + '\n'.join(o) + '</main></html>')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    name = sys.argv[1]; titles, secs = parse(HERE / 'typed' / f'{name}.txt')
    bad, last = check(secs); print('\n'.join(bad) or 'checks clean', '| last verse', last)
    vol = 1 if name.startswith('1-') else 2   # chapters 2-4 are in volume 2
    out = HERE / 'review'; scans({n for s in secs for n in s['scans']}, out / 'scans', vol)
    (out / f'{name}.html').write_text(page(titles, secs, vol), encoding='utf8')
    print(out / f'{name}.html')
