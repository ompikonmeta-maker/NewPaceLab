"""Painted cumulus panorama: fractal puffs splatted into a depth buffer, lit, then smeared like brush strokes.
Output awan.png  R=light 0..1  G=openness (1 = outside, 0 = deep crevice)  B=height in cloud  A=cover. 32 px per degree, 150 x 52 deg"""
import numpy as np,time
from PIL import Image
from scipy.ndimage import gaussian_filter as GF,map_coordinates,median_filter,zoom
T=time.time(); rg=np.random.default_rng(21); W,H=4800,1664; Y0=1500 # row of the horizon
def noise(sh,cell,o=4,seed=0,ax=1.):
    r=np.random.default_rng(seed); s=np.zeros(sh,'f4'); a=1.; t=0
    for i in range(o):
        c=max(cell/2**i,2); g=r.random((int(sh[0]/c)+3,int(sh[1]/(c*ax))+3)).astype('f4'); yy=np.linspace(0,sh[0]/c,sh[0],dtype='f4'); xx=np.linspace(0,sh[1]/(c*ax),sh[1],dtype='f4'); s+=a*zoom_at(g,yy,xx); t+=a; a*=.5
    return s/t
def zoom_at(g,yy,xx):
    y0=yy.astype(int); x0=xx.astype(int); fy=(yy-y0)[:,None]; fx=(xx-x0)[None]; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
    a=g[np.ix_(y0,x0)]; b=g[np.ix_(y0,x0+1)]; c=g[np.ix_(y0+1,x0)]; d=g[np.ix_(y0+1,x0+1)]; return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
Z=np.full((H,W),-1e9,'f4'); N=np.zeros((H,W,3),'f4'); HB=np.zeros((H,W),'f4')
def splat(c,r,base,top):
    x,y,z=c; x0,x1=int(max(0,x-r)),int(min(W,x+r+1)); y0,y1=int(max(0,y-r)),int(min(H,y+r+1))
    if x1<=x0 or y1<=y0: return
    X=(np.arange(x0,x1)-x)/r; Y=(np.arange(y0,y1)-y)/r; d=1-X[None]**2-Y[:,None]**2; m=d>0; s=np.sqrt(np.maximum(d,0)); zz=z+r*s; q=Z[y0:y1,x0:x1]; m&=zz>q
    q[m]=zz[m]; n=N[y0:y1,x0:x1]; n[...,0][m]=np.broadcast_to(X[None],m.shape)[m]; n[...,1][m]=-np.broadcast_to(Y[:,None],m.shape)[m]; n[...,2][m]=s[m]; h=HB[y0:y1,x0:x1]; h[m]=(np.clip((base-np.arange(y0,y1))/(top+1e-3),0,1.2)[:,None]*np.ones(x1-x0))[m]
def puff(c,r,lv,base,top):
    splat(c,r,base,top)
    if r<7 or lv>4: return
    n=int(rg.integers(13,19)) if lv<2 else int(rg.integers(8,13)) if lv<3 else int(rg.integers(4,8))
    for _ in range(n):
        a=rg.uniform(-.75,np.pi+.75); e=rg.uniform(.0,1.45); d=np.array([np.cos(a)*np.cos(e),-np.sin(a)*np.cos(e),np.sin(e)]); k=rg.uniform(.28,.52); p=c+d*r*(1-.35*k)
        if p[1]+r*k*.3>base: continue
        puff(p,r*k,lv+1,base,top)
def cloud(x,base,w,h,z,n):
    """heap: wide low puffs, a few towers"""
    for i in range(n):
        u=rg.normal(0,.36); env=max(.12,(1-min(1,abs(u))**1.6)); y=rg.random()**1.2*env*h; r=(.20+.16*rg.random())*h*(.55+.6*env)*(1-.35*y/h); r=min(r,h*.42)
        puff(np.array([x+u*w,base-max(y,r*.5),z+rg.uniform(-.3,.3)*r]),r,1,base,h)
# far band, middle heaps, two big towers with room between them
for i in range(46): cloud(rg.uniform(0,W),Y0-rg.uniform(10,70),rg.uniform(200,420),rg.uniform(60,150),-6000+i,7)
for x,w,h in((330,520,330),(1250,420,250),(2480,620,230),(1750,420,170),(2950,360,150),(3300,480,260),(4560,470,360)): cloud(x,Y0-95-rg.uniform(0,30),w,h,-3000,13)
cloud(760,Y0-150,560,860,0,30); cloud(3930,Y0-130,620,1040,0,34); cloud(2050,Y0-300,420,250,-1200,12); cloud(2820,Y0-560,300,150,-900,9); cloud(1560,Y0-700,260,120,-900,8)
print('puff',round(time.time()-T,1))
cov=(Z>-1e8).astype('f4'); zf=np.where(cov>0,Z,np.nan)
def occ(s): # how much the neighbourhood stands in front of this pixel
    zz=np.where(cov>0,Z,0); w=GF(cov,s)+1e-4; return np.clip((GF(zz*cov,s)/w-Z)/(s*1.6),0,1)*cov
lyr=np.zeros((H,W),'f4')
for s,a in((5,.45),(14,.5),(40,.45)): lyr+=a*occ(s)
op=np.clip(1-lyr,0,1); op=np.where(Z<-4000,np.clip(op+.62,0,.92),op)
def big(s): # normal of the smoothed form
    w=GF(cov,s)+1e-3; g=np.stack([GF(N[...,i],s)/w for i in range(3)],-1); return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-4)
n=N*.26+big(8)*.30+big(30)*.42+big(110)*.42; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-4; L=np.array([.60,.66,.46]); L/=np.linalg.norm(L); lit=np.clip((n@L)*.74+.30,0,1)*(.45+.55*op)*(.66+.34*np.clip(HB*2.2,0,1)); lit=np.clip(lit+(noise((H,W),70,5,31)-.5)*.30+(noise((H,W),14,3,32,1.6)-.5)*.10,0,1)*cov
print('cahaya',round(time.time()-T,1))
# ragged, brushed: warp by noise, then smear small strokes
base=np.clip((HB)*9,0,1); al=cov*(base*.75+.25)
nx=(noise((H,W),46,5,1)-.5); ny=(noise((H,W),46,5,2)-.5); fx=(noise((H,W),9,3,3)-.5); fy=(noise((H,W),9,3,4)-.5); yy,xx=np.mgrid[0:H,0:W].astype('f4'); co=[yy+ny*30+fy*13,xx+nx*30+fx*13]
O=[map_coordinates(q,co,order=1,mode='nearest') for q in(lit,op,np.clip(HB,0,1),al)]
O=[GF(median_filter(q,7),.9) for q in O]
A=O[3]; e=noise((H,W),20,4,8); A=np.clip((A-(.22+.50*e*(1-GF(O[2],6))))/.22,0,1); O[3]=A
w=np.clip((noise((H,W),150,6,51,3.2)-.56)/.16,0,1)*np.clip((noise((H,W),520,2,52,1.5)-.45)/.2,0,1)*np.clip((Y0-np.arange(H))/500-.35,0,1)[:,None]*.62; O[0]=np.where(A>w,O[0],.80); O[1]=np.where(A>w,O[1],1); O[2]=np.where(A>w,O[2],.8); O[3]=A+(1-A)*w
A=O[3]; im=np.stack(O,-1); Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1'),'RGBA').save('awan.png'); print('selesai',round(time.time()-T,1))
