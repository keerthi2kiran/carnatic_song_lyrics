"""python -B verses.py <name>   compare the V lines of typed/<name>.txt with the saved Sanskrit text; prints only differences."""
import re,sys,difflib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8'); H=Path(__file__).parent
def norm(s):
    s=re.sub(r'[^ಀ-೿]','',s); s=re.sub(r'[೦-೯ಽ]','',s).replace('ರ್ಚ್ಛ','ರ್ಛ')
    s=re.sub(r'[ಙಞಣನಮ]್(?=[ಕ-ನಪ-ಭಶ-ಹ])','ಂ',s); return re.sub(r'ರ್([ಕ-ಹ])್\1',r'ರ್\1',s)
raw=(H/'saved-sanskrit.txt').read_text(encoding='utf8')
L=[l.strip() for l in ''.join(chr(ord(c)+0x380) if 0x900<=ord(c)<0x964 else c for c in raw).split('\n') if l.strip()]
n=sys.argv[1]; ch=int(n[0]); marks=[0]+[next(i for i,l in enumerate(L) if w in l) for w in ('ಅಥ ದ್ವಿತೀಯೋ ರಾಗ','ಪ್ರಕೀರ್ಣಕಾಖ್ಯಸ್ತೃತೀಯ','ಅಥ ಚತುರ್ಥಃ ಪ್ರಬಂಧ' if any('ಅಥ ಚತುರ್ಥಃ ಪ್ರಬಂಧ' in x for x in L) else 'ಅಥ ಚತುರ್ಥಃ ಪ್ರಬನ್ಧ','ಅಥ ಪಞ್ಚಮಸ್ತಾಲ')]
L=L[marks[ch-1]:marks[ch]]; N=[norm(l) for l in L]
rt=lambda a,b: difflib.SequenceMatcher(None,a,b,False).ratio()
pos=None
for ln,l in enumerate((H.parent/'typed'/f'{n}.txt').read_text(encoding='utf8').splitlines(),1):
    if not l.startswith('V '): continue
    for part in l[2:].split(' / '):
        a=norm(part)
        if not a: continue
        R=range(len(N)) if pos is None else range(max(0,pos-6),min(len(N),pos+30))
        b=max(R,key=lambda i:rt(a,N[i])); r=rt(a,N[b])
        if r>.6: pos=b
        if a!=N[b]: print(ln,'%.2f'%r,'\n  typed',part.strip(),'\n  saved',L[b])
