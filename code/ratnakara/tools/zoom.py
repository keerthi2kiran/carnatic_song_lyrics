"""python -B zoom.py <out.png> <vol> 88R:.4:.7[:x0:x1] ...   crop strips of a half page at high zoom (fractions of the half page)."""
import sys,glob,fitz
from PIL import Image
d=fitz.open(glob.glob(f'G:/Keerthi/carnatic_song_lyrics/Sangeetha Ratnakara/*Vol {sys.argv[2]}*')[0]); ims=[]
for a in sys.argv[3:]:
    h,*f=a.split(':'); f=[float(x) for x in f]; y0,y1=f[:2]; x0,x1=(f[2:] or [0.05,0.97])
    p=d[int(h[:-1])-1]; w,H=p.rect.width/2,p.rect.height; o=0 if h[-1]=='L' else w
    q=p.get_pixmap(matrix=fitz.Matrix(6,6),clip=fitz.Rect(o+x0*w,y0*H,o+x1*w,y1*H)); ims.append(Image.frombytes('RGB',(q.width,q.height),q.samples))
W=max(i.width for i in ims); b=Image.new('RGB',(W,sum(i.height+12 for i in ims)),'red'); y=0
for i in ims: b.paste(i,(0,y)); y+=i.height+12
b.thumbnail((1900,1900)); b.save(sys.argv[1])
