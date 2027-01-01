# -*- coding: utf-8 -*-
"""python -B -X utf8 tools/renumber.py <part> <section no, from 1>...   renumber a section's footnotes in reading order.
Lines that name a footnote by number are printed: correct those by hand."""
import re,sys
from pathlib import Path
f=Path(__file__).resolve().parent.parent/'typed'/f'{sys.argv[1]}.txt'
parts=re.split(r'(?m)^(?=# )',f.read_text(encoding='utf8'))
for k in map(int,sys.argv[2:]):
    L=parts[k].splitlines()
    isn=lambda l:re.match(r'N(\d+) ',l)
    order=[]
    for l in L:
        if not isn(l):
            for x in re.findall(r'\[\^(\d+)\]',l):
                if x not in order: order.append(x)
    notes={isn(l)[1]:l for l in L if isn(l)}
    assert sorted(order)==sorted(notes),(k,set(order)^set(notes))
    assert sum(1 for l in L if isn(l))==len(notes)
    new={o:str(i+1) for i,o in enumerate(order)}
    assert not any('[^' in l for l in notes.values())
    at=next(i for i,l in enumerate(L) if isn(l))
    out=[re.sub(r'\[\^(\d+)\]',lambda m:f'[^{new[m[1]]}]',l) for l in L if not isn(l)]
    out[at:at]=[re.sub(r'^N\d+',f'N{new[o]}',notes[o]) for o in order]
    tail=parts[k][len(parts[k].rstrip('\n')):]
    parts[k]='\n'.join(out).rstrip('\n')+tail
    print(k,L[0][:40],{a:b for a,b in new.items() if a!=b})
    for l in out:
        if re.search(r'\d+ನೆಯ ಟಿಪ್ಪಣಿ|ಟಿಪ್ಪಣಿ \d',l): print('   by hand:',l[:160])
open(f,'w',encoding='utf8',newline='\n').write(''.join(parts))
