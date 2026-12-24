# lembar.py COLS a.jpg b.jpg ... -> t.png, pictures side by side with their name
import sys,glob
from PIL import Image,ImageDraw
F=sys.argv[2:]; n=int(sys.argv[1]); w=640 if n<3 else 480; h=w*9//16; o=Image.new('RGB',(n*(w+4),-(-len(F)//n)*(h+4)))
for k,f in enumerate(F): i=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(i).text((6,6),f[-10:-4],fill=(255,255,0)); o.paste(i,(k%n*(w+4),k//n*(h+4)))
o.save('t.png')
