"""Anime runner: poses of stick.py dressed as a person. Each part is one smooth surface with its own colour id.
python orang.py OUT.bin  -> runner meshes (pos, normal, part) for the poses used in the stills"""
import sys,json,numpy as np; import os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stick import pose,cone,smin,rx,rz
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as GF
HC=[]
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def surf(items,vx,k,pad=.05):
    """items: (a,b,ra,rb) cones, or (c,R3x3,(rx,ry,rz)) ellipsoids"""
    lo=np.min([np.minimum(i[0],i[1])-max(i[2],i[3]) if len(i)==4 else i[0]-max(i[2]) for i in items],0)-pad; hi=np.max([np.maximum(i[0],i[1])+max(i[2],i[3]) if len(i)==4 else i[0]+max(i[2]) for i in items],0)+pad; n=np.ceil((hi-lo)/vx).astype(int)
    P=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*vx for i in range(3)],indexing='ij'),-1); D=None
    for i in items:
        if len(i)==4: d=cone(P,*[np.asarray(q,float) if np.ndim(q) else q for q in i])
        else: q=(P-i[0])@i[1]/np.array(i[2]); l=np.linalg.norm(q,axis=-1); d=(l-1)*min(i[2])
        D=d if D is None else smin(D,d,k)
    V,F,_,_=marching_cubes(GF(D,.6),0,spacing=(vx,)*3); g=np.stack(np.gradient(GF(D,1.),vx),-1); q=np.clip((V/vx).round().astype(int),0,n-1); N=g[q[:,0],q[:,1],q[:,2]]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; return V+lo,N,F
def runner(ph,seed,hair):
    J=pose(ph,8.); rg=np.random.default_rng(seed); O=[]; add=lambda part,it,vx=.0065,k=.02:O.append((part,)+surf(it,vx,k)); m=lambda a,b,t:J[a]*(1-t)+J[b]*t
    up=nz(J['chest']-J['hip']); rt=nz(J['sR']-J['sL']); fw=nz(np.cross(up,rt)); 
    # legs, arms, neck: skin
    for s in'LR':
        h,k,t=J['h'+s],J['k'+s],J['t'+s]; sh=nz(t-k); th=nz(k-h); bk=nz(np.cross(rt,sh)); bk=bk if bk@fw<0 else -bk; an=t+np.array([0,0,.045])-sh*.0
        add(0,[(h,k,.080,.049),(k,an,.047,.031),(k+sh*.12+bk*.018,k+sh*.20+bk*.018,.040,.030)],k=.03)
        # shoe and sock: foot points forward, toe follows the shin a little
        ft=nz(np.array([0,1,0])*(1-.0)+sh*.0); a=np.degrees(np.arctan2(sh[1],-sh[2])); ft=nz(rx(np.clip(a,-75,12))@np.array([0,1,0])); dn=nz(np.cross(ft,rt)); dn=dn if dn@sh>0 else -dn
        add(4,[(an-sh*.055,an,.036,.037)],k=.01); add(3,[(an+dn*.022-ft*.055,an+dn*.026+ft*.05,.040,.043),(an+dn*.030+ft*.05,an+dn*.040+ft*.155,.043,.030),(an-sh*.012,an+dn*.02,.041,.042)],k=.03); add(5,[(an+dn*.060-ft*.075,an+dn*.062+ft*.16,.017,.013)],k=.01)
        S,E,Wr=J['s'+s],J['e'+s],J['w'+s]; f=nz(Wr-E); S=S*.93+J['chest']*.07; add(0,[(S,E,.043,.034),(E,Wr,.035,.023),(Wr,Wr+f*.045,.028,.034),(Wr+f*.05,Wr+f*.075+nz(np.cross(f,rt))*.0,.034,.026)],k=.02)
        # short sleeve, flared
        add(1,[(S+up*.004,m('s'+s,'e'+s,.52),.056,.064)],k=.02)
        # shorts leg, flared
        add(2,[(h+up*.02,h+th*.25,.090,.093)],k=.03)
    c=J['chest']; hp=J['hip']
    # shirt: chest wide, waist narrower, loose hem blown back
    R=np.stack([rt,fw,up],1); add(1,[(c+up*.005-rt*.0,R,(.158,.098,.088)),(c-up*.13,R,(.150,.105,.16)),(hp+up*.16,R,(.137,.100,.16)),(hp+up*.045-fw*.014,R,(.143,.110,.090)),(hp-up*.012-fw*.020,R,(.150,.119,.060)),(J['sL']*.86+c*.14,J['sR']*.86+c*.14,.052,.052)],k=.07)
    add(2,[(hp-up*.035,R,(.132,.100,.080)),(J['hL'],J['hR'],.090,.090)],k=.05)
    hd=J['head']; hc=hd+np.array([0,.012,-.020]); add(0,[(c+up*.03,hc-np.array([0,.01,.03]),.050,.044),(hc,np.eye(3),(.079,.094,.108)),(hc+np.array([0,.045,-.062]),np.eye(3),(.048,.045,.050)),(hc+np.array([0,.088,-.018]),hc+np.array([0,.100,-.030]),.011,.010)],vx=.0055,k=.035)
    for s in(-1,1): add(0,[(hc+np.array([s*.079,-.004,-.020]),np.eye(3),(.012,.021,.028))],vx=.005,k=.01)
    # hair: smooth cap + pointed locks swept back by the wind, short fringe lying on the forehead
    cap=hc+np.array([0,-.016,.026]); it=[(cap,np.eye(3),(.091,.103,.098)),(hc+np.array([0,-.056,-.022]),np.eye(3),(.072,.056,.066))]; er=np.array([.088,.100,.096]); lk=[]
    for e,n,l0 in((1.25,5,.085),(.85,10,.105),(.42,12,.110),(.02,10,.095),(-.38,8,.075)):
        for i in range(n):
            a=2*np.pi*(i+rg.uniform(-.3,.3))/n+e; d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
            if d[1]>.30 and d[2]<.55: continue
            q=cap+d*er; bk=np.array([d[0]*.35+rg.normal(0,.12),-1.0,-.30+rg.normal(0,.16)+(.12 if hair else 0)]); tg=nz(bk-(bk@d)*d*.80); l=l0*rg.uniform(.85,1.25); mid=q+tg*l*.5+d*.004; tip=q+tg*l+d*.010+np.array([0,0,-.010]); lk+=[(q-d*.020-tg*.02,mid,.026,.017),(mid,tip,.017,.0015)]
    for x in np.linspace(-.066,.066,6):
        y=lambda x_,z_:.094*np.sqrt(max(0,1-(x_/.082)**2-((z_)/.112)**2)); z0,z1=.066,.024+rg.uniform(-.010,.010)-abs(x)*.25; x1=x*1.08+(.012 if hair else -.012); lk+=[(hc+np.array([x*.8,y(x*.8,z0)+.004,z0]),hc+np.array([x1,y(x1,z1)+.007,z1]),.017,.002)]
    it+=lk; add(6,it,vx=.0036,k=.007); HC.append(hc.tolist())
    # face details as thin shells: eyes, brows, mouth
    return O
out=[];meta=[]
for name,ph,seed,hr in json.loads(sys.argv[2]):
    P=runner(ph,seed,hr); st=len(out)
    V=np.concatenate([np.c_[v[f.ravel()],n[f.ravel()],np.full(f.size,p)] for p,v,n,f in P]).astype('f4'); meta.append(dict(name=name,hc=HC[-1],start=sum(len(o) for o in out),n=len(V))); out.append(V); print(name,len(V)//3,'segitiga')
np.concatenate(out).tofile(sys.argv[1]+'.bin'); json.dump(meta,open(sys.argv[1]+'.json','w'))
