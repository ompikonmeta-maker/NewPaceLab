"""Join the frames of film.py into one mp4: python rakit.py FRAMEDIR OUT.mp4 [step]. step 2 = only even frames (12 fps check)"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
D,O=sys.argv[1:3]; st=int(sys.argv[3]) if len(sys.argv)>3 else 1; W,H=960,540
DUR={1:6,2:5,3:5,4:6,5:5,6:6,7:5,8:5,9:5}
LB={1:('Peta menjadi kota','42,195 km'),2:('Monas','km 0 · 04.00'),3:('Jalan Thamrin','km 4 · 04.28'),4:('Bundaran HI','km 5 · 04.36'),5:('Kuningan','km 9 · 05.04'),6:('Rasuna Said','km 17,5 · 06.04'),7:('Prapanca','km 33 · 07.54'),8:('Kembali ke peta','km 37'),9:('Gelora Bung Karno','km 42,195 · 09.00')}
MIX={2:.5,6:.6,7:.5,8:.5,9:.5} # seconds of dissolve into this scene; others are straight cuts
def font(b,z):
    for p in('/usr/share/fonts/opentype/inter/Inter-%s.otf'%('SemiBold' if b else 'Regular'),'/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),'/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%('Bold' if b else 'Regular')):
        if os.path.exists(p): return ImageFont.truetype(p,z)
    return ImageFont.load_default(z)
F1,F2=font(1,17),font(0,14)
def label(n):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); c=(28,32,38) if n in(1,8) else (255,255,255); d.text((28,H-58),'%d  %s'%(n,LB[n][0]),font=F1,fill=(*c,235)); d.text((28,H-34),LB[n][1],font=F2,fill=(*c,190)); return L
LL={n:label(n) for n in LB}
def fr(n,i):
    im=Image.open(f'{D}/{n}_{i:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS); t=i/24; a=min(1,max(0,(t-.35)/.5))*min(1,max(0,((4.1 if n==9 else DUR[n])-t)/.4)); L=LL[n]
    if a>0: q=L.copy(); q.putalpha(L.getchannel('A').point(lambda v:int(v*a))); im.paste(q,(0,0),q)
    return np.asarray(im,'f4')
p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(24//st),'-i','-','-c:v','libx264','-crf','27','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',O],stdin=subprocess.PIPE); tot=0; ks=sorted(DUR); ks=[k for k in ks if os.path.exists(f'{D}/{k}_{(DUR[k]*24-st):04d}.png')]
for j,n in enumerate(ks):
    a=int(MIX.get(n,0)*24)//st*st if j else 0; nx=ks[j+1] if j+1<len(ks) else None; b=int(MIX.get(nx,0)*24)//st*st if nx else 0; N=DUR[n]*24
    for i in range(a,N,st):
        x=fr(n,i)
        if i>=N-b: k=i-(N-b); u=(k+st)/(b+st); u=u*u*(3-2*u); x=x*(1-u)+fr(nx,k)*u
        p.stdin.write(x.clip(0,255).astype('u1').tobytes()); tot+=1
p.stdin.close(); p.wait(); print('adegan',ks,'gambar',tot,'detik',round(tot*st/24,2),'MB',round(os.path.getsize(O)/1e6,2))
