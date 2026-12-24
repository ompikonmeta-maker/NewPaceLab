# loncat.py DIR name...  -> frames whose change stands out from the frames around them (should be empty)
import sys,glob
from PIL import Image,ImageChops,ImageStat
D=sys.argv[1]
for k in sys.argv[2:]:
    f=[Image.open(f'{D}/{k}_{i:04d}.jpg').convert('RGB').resize((480,270)) for i in range(len(glob.glob(f'{D}/{k}_*.jpg')))]
    d=[sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3 for a,b in zip(f,f[1:])]
    m=lambda i:sorted(d[max(0,i-3):i]+d[i+1:i+4])[len(d[max(0,i-3):i]+d[i+1:i+4])//2]
    print(k,'loncat:',[(i+1,round(v,2),round(m(i),2)) for i,v in enumerate(d) if v>1.35*m(i)+.25])
