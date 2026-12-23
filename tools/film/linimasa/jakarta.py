"""Cut 4 scenes of film.py (frames in FRAMEDIR) into KERJA/jakarta.webm: python jakarta.py FRAMEDIR KERJA"""
import sys
import subprocess,numpy as np,imageio_ffmpeg
from PIL import Image
S=[(2,20,86),(3,22,80),(6,40,96),(9,0,120)]; M=10; W,H=960,540
fr=lambda n,i:np.asarray(Image.open(f'{sys.argv[1]}/{n}_{i:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS),'f4')
p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libvpx-vp9','-crf','34','-b:v','0','-g','24','-row-mt','1','-deadline','good','-cpu-used','4','-pix_fmt','yuv420p',sys.argv[2]+'/jakarta.webm'],stdin=subprocess.PIPE); t=0
for j,(n,a,L) in enumerate(S):
    print(n,round(t/24,2))
    for i in range(M if j else 0,L):
        x=fr(n,a+i); k=i-(L-M)
        if k>=0 and j+1<len(S): u=(k+1)/(M+1); q=S[j+1]; x=x*(1-u)+fr(q[0],q[1]+k)*u
        p.stdin.write(x.clip(0,255).astype('u1').tobytes()); t+=1
p.stdin.close(); p.wait(); print('detik',t/24)
