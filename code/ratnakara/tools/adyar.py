"""python -B adyar.py <vol> <page> [<page> ...]   the Adyar edition's page text (Sanskrit + both commentaries), kept in tools/adyar/.
Vol 1: page = Adyar page + 42 (chapter 1, section 3 is about 100-140). Vol 2 has chapters 2-4."""
import sys,re,html,subprocess
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8'); v=sys.argv[1]; D=Path(__file__).parent/'adyar'; D.mkdir(exist_ok=True)
for n in sys.argv[2:]:
    f=D/f'{v}-{int(n):03d}.txt'
    if not f.exists():
        u=f'https://jainqq.org/pagetext/Sangit_Ratnakar_Part_0{v}_Kalanidhi_Sudhakara/03422{6+int(v)}/{n}'
        t=subprocess.run(['curl','-s','-m','30',u],capture_output=True).stdout.decode('utf8','replace')
        t=re.sub(r'(?s)<(script|style).*?</\1>','',t); t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
        if len(t)<300: print('##',n,'not fetched'); continue
        f.write_text(t.split('________________',1)[-1][:6000],encoding='utf8')
    print('##',n,f.read_text(encoding='utf8'))
