# lonjak.py DIR STEP -> frames of the film whose change stands out from their neighbours, outside the real cuts
import sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageChops,ImageStat
D,S=sys.argv[1],int(sys.argv[2]); N=[i for i in range(0,1440,S)]
CUT=[2.8,3.85,5.2,16.5,21,33.4,37.1,40.8,42.3,44.35]
def buka(i): return Image.open(f'{D}/{i:05d}.jpg').convert('RGB').resize((320,180))
with ThreadPoolExecutor(4) as p: f=list(p.map(buka,N))
d=[sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3 for a,b in zip(f,f[1:])]
def m(i):
    q=sorted(d[max(0,i-3):i]+d[i+1:i+4]); return q[len(q)//2]
for i,v in enumerate(d):
    t=N[i+1]/30
    if v>1.6*m(i)+1.0 and not any(N[i]/30<c<=t+1e-6 for c in CUT): print(f'{t:.2f} beda {v:.1f} sekitar {m(i):.1f}')
