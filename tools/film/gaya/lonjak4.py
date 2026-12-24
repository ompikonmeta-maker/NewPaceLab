# lonjak4.py DIR [N ...] -> frames whose change stands out from their neighbours, outside the real cuts. DIR/N/00000.jpg as written by bagian.sh
# with no N: the whole film, joins between parts included. Printed time = part + second inside it
import sys,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageChops,ImageStat
B=json.loads(subprocess.check_output(['node','-p',"JSON.stringify(require('./bagian.js').BAG4)"]))
D=sys.argv[1]; P=[int(n) for n in sys.argv[2:]] or list(range(1,10))
CUT={(1,4.42),(1,4.93),(4,0),(5,0),(7,0),(8,0),(9,0),(9,1.5),(9,3.55),(9,5.2)}
N=[(n,i) for n in P for i in range(round(B[n]*30))]
def buka(q): return Image.open(f'{D}/{q[0]}/{q[1]:05d}.jpg').convert('RGB').resize((320,180))
def cut(q): n,i=q; return any(n==a and (i-1)/30<c<=i/30+1e-6 for a,c in CUT)
with ThreadPoolExecutor(4) as p: f=list(p.map(buka,N))
d=[sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3 for a,b in zip(f,f[1:])]
for i,v in enumerate(d):
    q=sorted(d[max(0,i-3):i]+d[i+1:i+4]); m=q[len(q)//2]
    if v>1.6*m+1.0 and not cut(N[i+1]): print(f'bagian {N[i+1][0]} detik {N[i+1][1]/30:.2f} beda {v:.1f} sekitar {m:.1f}')
print(len(N),'gambar diperiksa')
