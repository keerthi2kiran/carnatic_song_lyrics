# -*- coding: utf-8 -*-
"""python -B -X utf8 tools/marks.py 2-2a   compare the mandra/tara marks of every notation passage with the saved Sanskrit text
(there anusvara = mandra dot, apostrophe = tara stroke). Prints each passage with our marks and the saved ones where they differ.
python -B -X utf8 tools/marks.py 2-2a letters   lists instead the swaras whose letter or length differs (worn स and म look alike)"""
import re,sys,difflib,os
D=os.path.dirname(os.path.abspath(__file__)); n=sys.argv[1]; LET='letters' in sys.argv; nl=[0]
T=re.compile('(ಸ|ರಿ|ರೀ|ಗ|ಮ|ಪ|ಧ|ನಿ|ನೀ)(ಾ?)([\u0323\u0307]?)')
def ours(l): return [(a+b,c) for a,b,c in T.findall(re.sub(r'\([^)]*\)','',l))]
s=open(D+'/saved-sanskrit.txt',encoding='utf8').read()
a=s.find('कैशिकीकार्मारवी'); start=max(s.rfind('ग्रन्थसंक्षेप',0,a),a-60000) if n[0]=='2' else 0
s=s[start:]
W=re.compile("(?:(?:सा?|रि|री|गा?|मा?|पा?|धा?|नि|नी)(?:ं|म्(?![ऀ-ॿ])|[ङञनणम]्(?=[गपधमनस])|')?|[\\s।॥,०-९-])+")
def kan(x): return ''.join(chr(ord(c)+0x380) if 0x900<=ord(c)<0x970 and c not in '।॥' else c for c in x)
sv=[]
for l in s.split('\n'):
    body=re.split('--|इत्या|इति',l)[0].strip()
    ws=body.split(); ok=[w for w in ws if W.fullmatch(w)]
    if len(ok)>1 and len(ok)>=.7*len(ws) and len(re.sub('[^ऀ-ॿ]','',body))>5:   # one odd word does not lose the line
        body=' '.join(ok); b=re.sub('[ङञनणम]्','ं',body)
        for x,y,z in re.findall("(स|रि|री|ग|म|प|ध|नि|नी)(ा?)(ं|')?",b): sv.append((kan(x+y),{'ं':'\u0323',"'":'\u0307','':''}[z]))
key=[k for k,_ in sv]
def best(q):
    """window of the saved swaras that fits the passage best"""
    L=len(q); idx={}
    for i in range(len(key)-3): idx.setdefault(tuple(key[i:i+4]),[]).append(i)
    v={}
    for j in range(L-3):
        for i in idx.get(tuple(q[j:j+4]),[]): d=(i-j)//8; v[d]=v.get(d,0)+1
    if not v: return None
    d=max(v,key=lambda d:v[d]+v.get(d+1,0)+v.get(d-1,0)); p=max(0,d*8-16)
    return p,sv[p:p+L+48]
sec='';buf=[];tot=[0,0,0]
def flush(no,q):
    if len(q)<8: return
    r=best([k for k,_ in q])
    if not r: print(f'line {no}: not found in the saved text'); return
    p,w=r; m=difflib.SequenceMatcher(None,[k for k,_ in q],[k for k,_ in w],autojunk=False); hit=0; out=[]
    if LET:
        a=[k for k,_ in q]; b=[k for k,_ in w]
        for op,i,j,k,l in m.get_opcodes():
            if op=='equal' or i in(0,) and op=='insert' or i==len(a): continue
            if op=='insert' and l-k>12: continue
            nl[0]+=1; print(f'line {no} #{i+1}:',' '.join(a[max(0,i-4):i]),'[',' '.join(a[i:j]),'| saved',' '.join(b[k:l][:12]),']',' '.join(a[j:j+4]))
        return
    for x,y,k in m.get_matching_blocks():
        for i in range(k):
            hit+=1; o,t=q[x+i][1],w[y+i][1]
            if o!=t: out.append((x+i,o,t))
    tot[0]+=len(q);tot[1]+=hit;tot[2]+=len(out)
    if out:
        N={'':'none','\u0323':'mandra','\u0307':'tara'}
        print(f'line {no}: {len(q)} swaras, {hit} matched, {len(out)} marks differ')
        for i,o,t in out: print('   ',i+1,' '.join(k+c for k,c in q[max(0,i-3):i]),'['+q[i][0]+']',' '.join(k+c for k,c in q[i+1:i+4]),f'| ours {N[o]}, saved {N[t]}')
g=[];g0=0;prev=False
for no,l in enumerate(open(f'{D}/../typed/{n}.txt',encoding='utf8').read().split('\n')+[''],1):
    if l.startswith('G '):
        c=[x.strip() for x in l[2:].split('|')]
        if re.match(r'\d+$',c[0]): g0=g0 or no; g+=ours(' '.join(c[1:]))
        continue
    if g: flush(g0,g); g=[];g0=0
    if l.startswith('C '):
        body=re.split('—|ಇತ್ಯಾ|ಇತಿ',l[2:])[0]
        if len(T.sub('',body).replace(' ','').replace('।',''))<len(body)*.2: flush(no,ours(body))
print(f'{nl[0]} places differ' if LET else f'{tot[0]} swaras, {tot[1]} found in the saved text, {tot[2]} marks differ')
