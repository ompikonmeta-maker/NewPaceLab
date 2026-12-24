"""Anime runner: poses of stick.py dressed as a person. Each part is one smooth surface with its own colour id.
python orang.py OUT.bin  -> runner meshes (pos, normal, part) for the poses used in the stills"""
import sys,json,numpy as np; import os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stick import pose,cone,smin,rx,rz
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as GF
from kepala import head,jaw
HC=[]
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def surf(items,vx,k,pad=.05,cut=None,hole=None):
    """items: (a,b,ra,rb) cones, or (c,R3x3,(rx,ry,rz)) ellipsoids"""
    lo=np.min([np.minimum(i[0],i[1])-max(i[2],i[3]) if len(i)==4 else i[0]-max(i[2]) for i in items],0)-pad; hi=np.max([np.maximum(i[0],i[1])+max(i[2],i[3]) if len(i)==4 else i[0]+max(i[2]) for i in items],0)+pad; n=np.ceil((hi-lo)/vx).astype(int)
    P=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*vx for i in range(3)],indexing='ij'),-1); D=None
    for i in items:
        if len(i)==4: d=cone(P,*[np.asarray(q,float) if np.ndim(q) else q for q in i])
        else: q=(P-i[0])@i[1]/np.array(i[2]); l=np.linalg.norm(q,axis=-1); d=(l-1)*min(i[2])
        D=d if D is None else smin(D,d,k)
    if hole: D=np.maximum(D,-(np.linalg.norm(((P-hole[0])@hole[1])/np.array(hole[2]),axis=-1)-1)*min(hole[2]))
    if cut: D=np.maximum(D,(P-cut[0])@cut[1])
    V,F,_,_=marching_cubes(GF(D,.6),0,spacing=(vx,)*3); g=np.stack(np.gradient(GF(D,1.),vx),-1); q=np.clip((V/vx).round().astype(int),0,n-1); N=g[q[:,0],q[:,1],q[:,2]]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; return V+lo,N,F
def runner(ph,seed,hair):
    J=pose(ph,8.); rg=np.random.default_rng(seed); O=[]; add=lambda part,it,vx=.0065,k=.02,cut=None,hole=None:O.append((part,)+surf(it,vx,k,cut=cut,hole=hole)); m=lambda a,b,t:J[a]*(1-t)+J[b]*t
    up=nz(J['chest']-J['hip']); rt=nz(J['sR']-J['sL']); fw=nz(np.cross(up,rt)); 
    # legs, arms, neck: skin
    for s in'LR':
        h,k,t=J['h'+s],J['k'+s],J['t'+s]; sh=nz(t-k); th=nz(k-h); bk=nz(np.cross(rt,sh)); bk=bk if bk@fw<0 else -bk; an=t+np.array([0,0,.045])-sh*.0
        add(0,[(h+th*.10,k,.068,.049),(k,an,.047,.031),(k+sh*.12+bk*.018,k+sh*.20+bk*.018,.040,.030)],k=.03)
        # shoe and sock: foot points forward, toe follows the shin a little
        ft=nz(np.array([0,1,0])*(1-.0)+sh*.0); a=np.degrees(np.arctan2(sh[1],-sh[2])); ft=nz(rx(np.clip(a,-75,12))@np.array([0,1,0])); dn=nz(np.cross(ft,rt)); dn=dn if dn@sh>0 else -dn
        add(4,[(an-sh*.055,an,.036,.037)],k=.01); add(3,[(an+dn*.022-ft*.055,an+dn*.026+ft*.05,.040,.043),(an+dn*.030+ft*.05,an+dn*.040+ft*.155,.043,.030),(an-sh*.012,an+dn*.02,.041,.042)],k=.03); add(5,[(an+dn*.060-ft*.075,an+dn*.062+ft*.16,.017,.013)],k=.01)
        S,E,Wr=J['s'+s],J['e'+s],J['w'+s]; f=nz(Wr-E); S=S*.93+J['chest']*.07; add(0,[(S,E,.043,.034),(E,Wr,.035,.023),(Wr,Wr+f*.040,.024,.030)],k=.02); pi=-rt if s=='R' else rt; tu=nz(np.cross(f,pi)); tu=tu if tu@up>0 else -tu; K=[Wr+f*.070+tu*(.024-.016*i)-pi*.010 for i in range(4)]; add(0,[(Wr+f*.02,Wr+f*.045,.026,.030)]+[(Wr+f*.045+tu*(.018-.012*i)-pi*.012,q,.0125,.0118) for i,q in enumerate(K)]+[(q,q-f*.016+pi*.030,.0115,.0095) for q in K]+[(Wr+f*.022+tu*.022,Wr+f*.052+tu*.036+pi*.014,.0125,.0100),(Wr+f*.052+tu*.036+pi*.014,Wr+f*.074+tu*.022+pi*.024,.0100,.0088)],vx=.0042,k=.006)
        # short sleeve, flared
        add(1,[(S+up*.004,m('s'+s,'e'+s,.52),.056,.064)],k=.02)
        # shorts leg, flared
        add(2,[(h,h+th*.25,.085,.092)],k=.03)
    c=J['chest']; hp=J['hip']
    # shirt: chest wide, waist narrower, loose hem blown back
    R=np.stack([rt,fw,up],1); add(1,[(c+up*.005-rt*.0,R,(.152,.096,.070)),(c-up*.13,R,(.150,.105,.16)),(hp+up*.16,R,(.137,.100,.16)),(hp+up*.045-fw*.014,R,(.143,.110,.090)),(hp-up*.01-fw*.006,R,(.158,.136,.170)),(J['sL']*.86+c*.14,J['sR']*.86+c*.14,.050,.050),(c+up*.03,c+up*.055,.080,.060)]+[(J[q],J[q]+nz(J['k'+q[1]]-J[q])*.25,.096,.103) for q in('hL','hR')],vx=.0055,k=.05,cut=(hp-up*.070,-up),hole=(c+up*.098+fw*.030,R,(.070,.074,.062))); add(0,[(c,R,(.138,.084,.060)),(c+up*.02,c+up*.05,.070,.050)],k=.04)
    add(2,[(hp-up*.035,R,(.132,.100,.080)),(J['hL'],J['hR'],.084,.084)],k=.05)
    hd=J['head']; hc=hd+np.array([0,.012,-.004]); add(0,[(c+up*.03,hc-np.array([0,.014,.045]),.056,.050)],k=.02)
    for p,V,N,F in head('reza' if hair else 'taofik',seed): O.append((p,V+hc,N,F))
    HC.append(hc.tolist())
    return O
out=[];meta=[]
for name,ph,seed,hr in json.loads(sys.argv[2]):
    P=runner(ph,seed,hr); st=len(out)
    V=np.concatenate([np.c_[v[f.ravel()],n[f.ravel()],np.full(f.size,p)] for p,v,n,f in P]).astype('f4'); meta.append(dict(name=name,jaw=jaw('reza' if hr else 'taofik'),hc=HC[-1],start=sum(len(o) for o in out),n=len(V))); out.append(V); print(name,len(V)//3,'segitiga')
np.concatenate(out).tofile(sys.argv[1]+'.bin'); json.dump(meta,open(sys.argv[1]+'.json','w'))
