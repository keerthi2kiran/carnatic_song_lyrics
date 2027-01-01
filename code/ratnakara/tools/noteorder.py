# -*- coding: utf-8 -*-
"""python -B -X utf8 tools/noteorder.py <part>...   sections whose footnote numbers jump back by more than 2 in the running text."""
import re,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'typed'
for p in sys.argv[1:]:
    for s in re.split(r'(?m)^(?=# )',(T/f'{p}.txt').read_text(encoding='utf8'))[1:]:
        body='\n'.join(l for l in s.splitlines() if not re.match(r'N\d',l))
        r=[int(x) for x in re.findall(r'\[\^(\d+)\]',body)]
        if any(a-b>2 for a,b in zip(r,r[1:])):
            print(p,s.splitlines()[0][:60],r)
            print('   cross-references:',re.findall(r'[^.;(]{0,25}\d+ನೆಯ ಟಿಪ್ಪಣಿ[^.;)]{0,12}|ಟಿಪ್ಪಣಿ \d+[^.;)]{0,12}',s))
