"""Real buildings around a route km -> flat triangle list for WebGL. python kota.py KM RADIUS OUT KERJA (KERJA holds city.npz and land.npz of bangun_kota.py)
vertex = pos3 normal3 uv2(m) colour3 kind rnd   kind 0 plain, 1 facade, 2 roof tiles, 3 road, 4 green ground"""
import sys,numpy as np
cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
km,R,O=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; c=np.load(sys.argv[4]+'/city.npz'); rt=c['route']; D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rt,axis=0),axis=1))]; at=lambda q:np.stack([np.interp(q,D,rt[:,0]),np.interp(q,D,rt[:,1])],-1); d=km*D[-1]/42.195
p=at(d); u=at(d+150)-at(d-150); u/=np.linalg.norm(u); M=np.array([[u[1],u[0]],[-u[0],u[1]]]); loc=lambda q:(np.asarray(q,float)-p)@M
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
cen=loc(c['cen']); H=c['H']; A=c['area']; rr=np.hypot(*cen.T); keep=(rr<R)&(cen[:,1]>-140)&~((np.abs(cen[:,0])<9)&(cen[:,1]<700)); rg=np.random.default_rng(5); rnd=rg.random(len(H)).astype('f4')
F=c['F']; own=c['own'][F[:,0]]; F=F[keep[own]]; ow=c['own'][F[:,0]]; V=loc(c['V'][F.ravel()]).reshape(-1,3,2)
sg=cr(V[:,1]-V[:,0],V[:,2]-V[:,0]); V[sg<0]=V[sg<0][:,::-1]; F=F.copy(); F[sg<0]=F[sg<0][:,::-1]
out=[]
def tri(P,N,UV,C,k,r): n=P.shape[0]*3; out.append(np.c_[P.reshape(n,3),np.repeat(N,3,0) if N.shape[0]*3==n else N.reshape(n,3),UV.reshape(n,2),np.repeat(C,3,0),np.repeat(k,3),np.repeat(r,3)].astype('f4'))
small=(A<260)&(H<11); WALL=np.array([hx(q) for q in('#f4efe6','#e9e2d6','#dfe6ea','#f2e3cf','#cfdbe2','#ead7cb','#f7f5f0','#d9cfc6')]); ROOF=np.array([hx(q) for q in('#c8623f','#b5553a','#d9825a','#a5564a','#8d6a66','#c97a5b')]); FLAT=np.array([hx(q) for q in('#cfd3d6','#bfc7cd','#dcd8cf','#b9c2c4','#c9d3c6')])
wc=WALL[(rnd*7919%1*8).astype(int)]; rc=ROOF[(rnd*3571%1*6).astype(int)]; fc=FLAT[(rnd*1237%1*5).astype(int)]
z=H[ow]; big=~small[ow]; P=np.concatenate([V,np.repeat(z[:,None,None],3,1)],-1); tri(P[big],np.tile([0,0,1.],(big.sum(),1)),V[big],fc[ow][big],np.zeros(big.sum()),rnd[ow][big])
e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]).astype('i8'); eo=np.tile(ow,3); ev=np.concatenate([V[:,[0,1]],V[:,[1,2]],V[:,[2,0]]]); n=c['V'].shape[0]; k=e[:,0]*n+e[:,1]; b=~np.isin(k,e[:,1]*n+e[:,0]); ev,eo=ev[b],eo[b]; L=np.linalg.norm(ev[:,1]-ev[:,0],axis=1); g=L>.3; ev,eo,L=ev[g],eo[g],L[g]
t=(ev[:,1]-ev[:,0])/L[:,None]; N=np.c_[t[:,1],-t[:,0],0*L]; h=H[eo]; a,b_=ev[:,0],ev[:,1]; q=lambda s,z:np.c_[s,z]; z0=0*h
f=lambda x,y,w,uv:tri(np.stack([x,y,w],1),N,np.stack(uv,1),wc[eo],np.ones(len(L)),rnd[eo]); f(q(a,z0),q(b_,z0),q(b_,h),(np.c_[z0,z0],np.c_[L,z0],np.c_[L,h])); f(q(a,z0),q(b_,h),q(a,h),(np.c_[z0,z0],np.c_[L,h],np.c_[z0,h]))
s=small[eo]; ap=np.c_[cen[eo],H[eo]+np.clip(np.sqrt(A[eo])*.22,1.2,3.2)]; mid=(a+b_)/2; o=.55; a2=a+(a-cen[eo])/(np.linalg.norm(a-cen[eo],axis=1)[:,None]+1e-6)*o; b2=b_+(b_-cen[eo])/(np.linalg.norm(b_-cen[eo],axis=1)[:,None]+1e-6)*o; P=np.stack([q(a2,h),q(b2,h),ap],1)[s]; NN=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-6; tri(P,NN,np.stack([np.c_[z0,z0],np.c_[L,z0],np.c_[L/2,np.sqrt(A[eo])*.5]],1)[s],rc[eo][s],np.full(s.sum(),2.),rnd[eo][s])
# roof clutter on larger buildings near enough to see
def box(x,y,z0,w,l,hh,col,k=0.,r=.5):
    v=np.array([[i,j,m] for m in(0,1) for j in(0,1) for i in(0,1)],float)*[w,l,hh]+[x-w/2,y-l/2,z0]; Q=[(0,2,3,1,[0,0,-1]),(4,5,7,6,[0,0,1]),(0,1,5,4,[0,-1,0]),(2,6,7,3,[0,1,0]),(0,4,6,2,[-1,0,0]),(1,3,7,5,[1,0,0])]
    for i,j,m,n_,nn in Q: tri(np.stack([v[[i,j,m]],v[[i,m,n_]]]),np.array([nn,nn],float),np.zeros((2,3,2)),np.array([col,col]),np.array([k,k]),np.array([r,r]))
for i in np.where(keep&~small&(rr<620)&(cen[:,1]>5))[0]:
    w=np.sqrt(A[i]); 
    for _ in range(int(rg.integers(2,6))): q_=rg.normal(0,.13,2)*w; box(cen[i,0]+q_[0],cen[i,1]+q_[1],H[i]-.02,rg.uniform(1.5,min(7,w*.3)+1.6),rg.uniform(1.5,min(7,w*.3)+1.6),rg.uniform(1.,3.4),(hx('#e6e8e8'),hx('#c3ccd1'),hx('#d8cfc2'),hx('#9fb0ba'))[int(rg.integers(4))])
l=np.load(sys.argv[4]+'/land.npz')
for n_,z_,col,k in(('minor',.05,'#c4c8cf',3),('major',.10,'#b3b8c2',3),('green',.08,'#7fae57',4)):
    v=loc(l[n_+'V']); f_=l[n_+'F']; w=v[f_]; m=np.hypot(*w.mean(1).T)<R*1.3; w=w[m]; sg=cr(w[:,1]-w[:,0],w[:,2]-w[:,0]); w[sg<0]=w[sg<0][:,::-1]; tri(np.concatenate([w,np.full((len(w),3,1),z_)],-1),np.tile([0,0,1.],(len(w),1)),w,np.tile(hx(col),(len(w),1)),np.full(len(w),float(k)),np.full(len(w),.5))
np.concatenate(out).tofile(O+'.bin')
# trees: where there is no building; denser near the route and in green areas
from scipy.spatial import cKDTree
T=cKDTree(cen[keep]); X=np.c_[rg.uniform(-R*.6,R*.6,60000),rg.uniform(-20,R*.8,60000)]; X=X[np.abs(X[:,0])>11]; dd,ii=T.query(X); rad=np.sqrt(A[keep][ii])*.62+2.0; X=X[dd>rad]; pr=np.exp(-np.hypot(*X.T)/420); X=X[rg.random(len(X))<pr*.5]; X=X[np.argsort(np.hypot(*X.T))][:2600]
np.c_[X,rg.uniform(3.6,6.8,len(X)),rg.random(len(X))].astype('f4').tofile(O+'_pohon.bin'); near=keep&(rr<700)&(cen[:,1]>0)
print('km',km,'segitiga',sum(len(o) for o in out)//3,'gedung',keep.sum(),'tinggi>80 m di depan:',int((near&(H>80)).sum()),'pohon',len(X))
