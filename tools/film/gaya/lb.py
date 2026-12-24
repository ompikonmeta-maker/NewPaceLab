# lb.py DIR COLS FROM TO STEP [W] -> contact sheet lb.png of film frames
import sys
from PIL import Image,ImageDraw
import os
D,C,A,B,S=sys.argv[1],*map(int,sys.argv[2:6]); W=int(sys.argv[6]) if len(sys.argv)>6 else 320; H=W*9//16
N=[i for i in range(A,B,S) if os.path.exists(f'{D}/{i:05d}.jpg')]
o=Image.new('RGB',(C*W,((len(N)+C-1)//C)*H))
for k,i in enumerate(N):
    m=Image.open(f'{D}/{i:05d}.jpg').convert('RGB').resize((W,H)); ImageDraw.Draw(m).text((4,4),f'{i/30:.2f}',fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0)); o.paste(m,(k%C*W,k//C*H))
o.save('lb.png')
