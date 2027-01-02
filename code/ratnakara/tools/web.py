# -*- coding: utf-8 -*-
"""python -B -X utf8 tools/web.py   all parts in one reader without scans, in review/web/ (index.html + parts/), to publish as a private page."""
import re,sys,html,json,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).resolve().parent.parent; O=H/'review'/'web'; (O/'parts').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(H)); from build import CSS
UNDONE=set()
P=[]
# the opening pages (1-0a, 1-0b, 2-0) come first, the appendices (1-a1...) after chapter 1
F=sorted((H/'typed').glob('*.txt'),key=lambda f:('-0' not in f.stem,f.stem))
def make(f): subprocess.run([sys.executable,'-B',str(H/'build.py'),f.stem],check=True,capture_output=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(make,F))
for f in F:
    n=f.stem
    t=(H/'review'/f'{n}.html').read_text(encoding='utf8'); m=t[t.index('<main>')+6:t.index('</main>')]
    m=re.sub(r'<details>(?:(?!</details>).)*<img.*?</details>','',m,flags=re.S); assert '<img' not in m,n
    s=[html.unescape(re.sub('<.*?>','',x)) for x in re.findall('<p class="sub">(.*?)</p>',m)]
    sec=next((x for x in s if x.startswith('ಪ್ರಕರಣ')),'').split(' · ')[0]   # chapters 3 and 4 have no sections
    part=next((x for x in s if x.startswith('ಭಾಗ')),'').replace('–LAST','ರಿಂದ'); m=m.replace('–LAST','ರಿಂದ')
    if '-0' in n: sec,part='',s[0]
    if '-a' in n: sec,part='ಅನುಬಂಧಗಳು',s[0]
    if n.startswith('2-2'): sec='ಪ್ರಕರಣ 2: ರಾಗಾಂಗ ಮೊದಲಾದವುಗಳ ನಿರ್ಣಯ'
    tp=[re.sub(r'\s+',' ',html.unescape(re.sub('<.*?>','',x))).strip() for x in re.findall('<h2[^>]*>(.*?)</h2>',m,re.S)]
    (O/'parts'/f'{n}.html').write_text(f'<!DOCTYPE html><html lang="kn"><meta charset="utf-8"><title>{n}</title><main>{m}</main></html>',encoding='utf8')
    P.append(dict(id=n,sec=sec,part=part,undone=n in UNDONE,topics=tp))
toc=''
for c,name in (('0','ಪ್ರಾರಂಭದ ಮಾತುಗಳು'),('1','ಅಧ್ಯಾಯ 1: ಸ್ವರಗತಾಧ್ಯಾಯ'),('2','ಅಧ್ಯಾಯ 2: ರಾಗವಿವೇಕಾಧ್ಯಾಯ'),('3','ಅಧ್ಯಾಯ 3: ಪ್ರಕೀರ್ಣಕಾಧ್ಯಾಯ'),('4','ಅಧ್ಯಾಯ 4: ಪ್ರಬಂಧಾಧ್ಯಾಯ')):
    toc+=f'<h2 class="part">{name}</h2>'; old=''
    for p in P:
        if ('0' if '-0' in p['id'] else p['id'][0])!=c: continue
        if p['sec']!=old: toc+=f'<h3>{html.escape(p["sec"])}</h3>'; old=p['sec']
        toc+=(f'<a class="go" href="#p{p["id"]}"><b>{html.escape(p["part"] or "ಪೂರ್ತಿ ಪ್ರಕರಣ")}</b>'+('<em>ಅಪೂರ್ಣ ಕರಡು</em>' if p['undone'] else '')
              +f'<span>{html.escape("; ".join(p["topics"][:4]))}{" …" if len(p["topics"])>4 else ""}</span></a>')
css=CSS.replace('@media(prefers-color-scheme:dark){:root{','@media(prefers-color-scheme:dark){:root:not([data-theme=light]){')
dark=re.search(r'prefers-color-scheme:dark\)\{[^{]*\{([^}]*)\}',css)[1]
page=f'''<!DOCTYPE html>
<html lang="kn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ಸಂಗೀತರತ್ನಾಕರ ಕನ್ನಡ ಕರಡು</title>
<meta name="claude:search" content="Kannada draft translation of the Sangita Ratnakara for review: a contents list of chapters and parts, and a reader with verses, meaning, comments, footnotes and swara notation. A book reader in plain serif type.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Kannada:wght@400;600;700&display=swap">
<style>{css}
:root[data-theme=dark]{{{dark}}}
main{{overflow-wrap:break-word}}html{{scroll-padding-top:4rem}}
nav{{position:sticky;top:0;z-index:2;display:flex;gap:.5rem;align-items:center;justify-content:space-between;background:var(--bg);border-bottom:1px solid var(--line);padding:.3rem 16px;font-size:.85em}}
nav a{{color:var(--red);text-decoration:none;min-height:44px;display:flex;align-items:center}}nav[hidden],nav a[hidden]{{display:none}}
.go{{display:block;color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line);padding:.6rem 0}}.go b{{color:var(--red)}}
.go span{{display:block;font-size:.82em;line-height:1.55;color:var(--soft)}}.go em,.warn{{font-style:normal;background:var(--q);border-radius:4px;padding:.1rem .5rem;margin-left:.6rem;font-size:.8em}}
.warn{{margin:1rem 0;padding:.6rem .9rem;font-size:.9em}}.hit{{background:var(--q)}}a:focus-visible{{outline:2px solid var(--red)}}
</style></head><body>
<nav hidden><a id="prev">‹ ಹಿಂದಿನದು</a><a href="#top">ಪರಿವಿಡಿ</a><a id="next">ಮುಂದಿನದು ›</a></nav>
<main id="toc"><h1>ಸಂಗೀತರತ್ನಾಕರ</h1><p class="sub">ಶಾರ್ಙ್ಗದೇವ ವಿರಚಿತ · ಕನ್ನಡ ಅನುವಾದ, ಪರಿಶೀಲನೆಗಾಗಿ ಕರಡು</p>
<p class="key">ಆರ್. ಕೆ. ಶೃಂಗಿ ಮತ್ತು ಪ್ರೇಮಲತಾ ಶರ್ಮಾ ಅವರ ಇಂಗ್ಲಿಷ್ ಅನುವಾದದಿಂದ. ಹಳದಿ ಪೆಟ್ಟಿಗೆಗಳಲ್ಲಿ ತಜ್ಞರನ್ನು ಕೇಳಬೇಕಾದ ಪ್ರಶ್ನೆಗಳಿವೆ. ಅಧ್ಯಾಯ 1 ರಿಂದ 4, ಪ್ರಸ್ತಾವನೆಗಳು ಮತ್ತು ಅನುಬಂಧಗಳು ಪೂರ್ತಿಯಾಗಿವೆ.</p>{toc}</main>
<main id="read" hidden></main>
<script>{{
const P={json.dumps([[p['id'],p['undone']] for p in P])},$=i=>document.getElementById(i),nav=document.querySelector('nav');
const mem=(k,v)=>{{try{{return v===undefined?localStorage.getItem(k):localStorage.setItem(k,v)}}catch{{return null}}}};
let now='';
async function show(){{
  const h=location.hash.slice(1),i=P.findIndex(p=>'p'+p[0]===h);
  if(i<0){{now='';$('toc').hidden=false;$('read').hidden=nav.hidden=true;scrollTo(0,+mem('sr-toc')||0);return}}
  const id=P[i][0];$('toc').hidden=true;$('read').hidden=nav.hidden=false;
  for(const [e,p] of [['prev',P[i-1]],['next',P[i+1]]]){{$(e).hidden=!p;if(p)$(e).href='#p'+p[0]}}
  $('read').textContent='ತೆರೆಯುತ್ತಿದೆ…';now='';
  try{{const r=await fetch('parts/'+id+'.html');if(!r.ok)throw r.status;const d=new DOMParser().parseFromString(await r.text(),'text/html');
    if(location.hash.slice(1)!==h)return;
    $('read').replaceChildren(...d.querySelector('main').childNodes);
    if(P[i][1]){{const w=document.createElement('p');w.className='warn';w.textContent='ಅಪೂರ್ಣ ಕರಡು: ಈ ಭಾಗವು ಇನ್ನೂ ಮುಗಿದಿಲ್ಲ; ಪಠ್ಯ ಬಿಟ್ಟುಹೋಗಿರಬಹುದು, ಮಂದ್ರ-ತಾರ ಗುರುತುಗಳನ್ನು ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ.';$('read').prepend(w)}}
    now=id;scrollTo(0,+mem('sr-'+id)||0)
  }}catch{{$('read').textContent='ಈ ಭಾಗವನ್ನು ತೆರೆಯಲಾಗಲಿಲ್ಲ. ಇಂಟರ್ನೆಟ್ ಸಂಪರ್ಕ ನೋಡಿ, ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'}}
}}
let t;addEventListener('scroll',()=>{{clearTimeout(t);t=setTimeout(()=>{{if(now||!$('toc').hidden)mem('sr-'+(now||'toc'),Math.round(scrollY))}},200)}},{{passive:true}});
$('read').addEventListener('click',e=>{{const a=e.target.closest('a[href^="#"]');if(!a)return;e.preventDefault();const x=$(decodeURIComponent(a.getAttribute('href').slice(1)));
  if(x){{document.querySelectorAll('.hit').forEach(y=>y.classList.remove('hit'));x.classList.add('hit');x.scrollIntoView({{block:'center'}})}}}});
addEventListener('hashchange',show);show();
}}</script></body></html>'''
(O/'index.html').write_text(page,encoding='utf8'); print(len(P),'parts',sum(f.stat().st_size for f in O.rglob('*.html'))//1024,'KB')
