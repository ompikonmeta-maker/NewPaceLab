"""Rigged anime runners for the film: one rest mesh per person, two bones per vertex, moved in the browser by the joints of stick.py.
CELANA=pendek|legging|dobel|panjang python rangka.py OUT   -> Reza in shorts, leggings, leggings under the shorts (default), or long loose trousers
python rangka.py OUT   -> OUT.bin (vertices: pos3 normal3 part boneA boneB weightB flutter), OUT.idx (uint32), OUT.json"""
import sys,json,os,numpy as np
RAMAI=sys.argv[2:]==["ramai"]; sys.argv=[sys.argv[0],sys.argv[1]]; H=os.path.dirname(os.path.abspath(__file__))
src=open(H+'/orang.py').read(); src=src[:src.index('out=[];meta=[]')]; exec(src)   # surf, nz, head, jaw, rx, rz
import fast_simplification as FS
BONE='badan kepala pahaL betisL kakiL lenganL hastaL pahaR betisR kakiR lenganR hastaR'.split(); B={n:i for i,n in enumerate(BONE)}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rest():
    """symmetric mid-stride: every joint near the middle of its range, so the skin is never far from its built shape"""
    J=pose(.25,8.); hp=np.array([0,0,.93]); Tor=rx(-8.); J['hip']=hp; ch=hp+Tor@np.array([0,0,.485]); J['chest']=ch; dr=lambda e,la:nz([la,np.sin(np.radians(e)),-np.cos(np.radians(e))])
    for q,sg in(('L',-1),('R',1)):
        h=hp+[sg*.070,0,0]; k=h+dr(14,0)*.462; J['h'+q],J['k'+q],J['t'+q]=h,k,k+dr(14-42,0)*.462
        s=ch+Tor@np.array([sg*.122,0,-.014]); ua,el=-6,88; J['s'+q]=s; J['e'+q]=s+Tor@dr(ua,sg*.34)*.275; J['w'+q]=J['e'+q]+Tor@nz([-sg*.10,np.sin(np.radians(ua+el)),-np.cos(np.radians(ua+el))])*.245
    J['head']=ch+rx(-4.8)@np.array([0,.022,.062+.138+.040]); return J
CEL='pendek' if RAMAI else os.environ.get('CELANA','dobel') # what Reza wears; omPik chose 'dobel' on 24 Dec
CEL='' if CEL=='pendek' else CEL
LOD=.035 if RAMAI else 1. # ramai = light people for the crowd
def person(seed,hair,hijab=False):
    J=rest(); O=[]; up=nz(J['chest']-J['hip']); rt=np.array([1.,0,0]); fw=nz(np.cross(up,rt)); c=J['chest']; hp=J['hip']; R=np.stack([rt,fw,up],1)
    def add(part,it,w,vx=.0065,k=.02,cut=None,hole=None,keep=.45): # w(V) -> boneA, boneB, weightB, flutter
        V,N,F=surf(it,vx,k,cut=cut,hole=hole); O.append(pack(part,V,F,w,keep,N))
    def pack(part,V,F,w,keep,N0):
        V=V.astype('f4'); F=F.astype('i4'); keep=max(.004,keep*LOD)
        if keep<1:
            V2,F2=FS.simplify(V,F,target_reduction=1-keep)
            from scipy.spatial import cKDTree
            N=N0[cKDTree(V).query(V2,k=3)[1]].mean(1); V,F=V2,F2
        else: N=N0
        N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9); a,b,q,fl=w(V); n=len(V); f=lambda x:np.broadcast_to(np.asarray(x,'f4'),(n,)); return np.c_[V,N,f(part),f(a),f(b),f(q),f(fl)].astype('f4'),F
    one=lambda b,fl=0.:(lambda V:(B[b],B[b],0.,fl))
    for s,sg in(('L',-1),('R',1)):
        h,k,t=J['h'+s],J['k'+s],J['t'+s]; sh=nz(t-k); th=nz(k-h); bk=nz(np.cross(rt,sh)); bk=bk if bk@fw<0 else -bk; an=t+np.array([0,0,.045])
        bis=nz(th+sh); kn=lambda V:(B['paha'+s],B['betis'+s],ss(-.050,.050,(V-k)@bis),0.)
        cel=CEL if hair else ''; hem=an-sh*.022
        if cel=='panjang': add(2,[(h+th*.12,k,.082,.071),(k,hem+sh*.03,.068,.056)],lambda V:(B['paha'+s],B['betis'+s],ss(-.060,.060,(V-k)@bis),ss(.05,.38,(V-k)@sh)*.55),k=.04,cut=(hem,sh),keep=.9)
        elif cel: add(11,[(h+th*.10,k,.0715,.0525),(k,an,.0505,.0415),(k+sh*.12+bk*.018,k+sh*.20+bk*.018,.0435,.0335)],kn,k=.03,cut=(an-sh*.030,sh),keep=.9)   # a clean hem over the sock
        else: add(0,[(h+th*.10,k,.068,.049),(k,an,.047,.031),(k+sh*.12+bk*.018,k+sh*.20+bk*.018,.040,.030)],kn,k=.03)
        ft=np.array([0,1.,0]); ft=nz(rx(np.clip(np.degrees(np.arctan2(sh[1],-sh[2])),-75,12))@ft); dn=nz(np.cross(ft,rt)); dn=dn if dn@sh>0 else -dn
        add(4,[(an-sh*(.012 if cel else .055),an,.030 if cel else .036,.037)],one('betis'+s),k=.01); add(3,[(an+dn*.022-ft*.055,an+dn*.026+ft*.05,.040,.043),(an+dn*.030+ft*.05,an+dn*.040+ft*.155,.043,.030),(an-sh*.012,an+dn*.02,.041,.042)],one('kaki'+s),k=.03); add(5,[(an+dn*.060-ft*.075,an+dn*.062+ft*.16,.017,.013)],one('kaki'+s),k=.01)
        S,E,Wr=J['s'+s],J['e'+s],J['w'+s]; f=nz(Wr-E); S=S*.93+c*.07; ua=nz(E-S); be=nz(ua+f)
        add(0,[(S,E,.043,.034),(E,Wr,.035,.023),(Wr,Wr+f*.040,.024,.030)],lambda V:(B['lengan'+s],B['hasta'+s],ss(-.034,.034,(V-E)@be),0.),k=.02)
        pi=-rt if s=='R' else rt; tu=nz(np.cross(f,pi)); tu=tu if tu@up>0 else -tu; K=[Wr+f*.070+tu*(.024-.016*i)-pi*.010 for i in range(4)]
        add(0,[(Wr+f*.02,Wr+f*.045,.026,.030)]+[(Wr+f*.045+tu*(.018-.012*i)-pi*.012,q,.0125,.0118) for i,q in enumerate(K)]+[(q,q-f*.016+pi*.030,.0115,.0095) for q in K]+[(Wr+f*.022+tu*.022,Wr+f*.052+tu*.036+pi*.014,.0125,.0100),(Wr+f*.052+tu*.036+pi*.014,Wr+f*.074+tu*.022+pi*.024,.0100,.0088)],one('hasta'+s),vx=.0042,k=.006,keep=.35)
        add(1,[(S+up*.004,S*.48+E*.52,.056,.064)],lambda V:(B['lengan'+s],B['lengan'+s],0.,ss(.06,.17,(V-S)@ua)*.7),k=.02)
        add(11 if cel=='legging' else 2,[(h,h+th*.17,.077,.073) if cel=='legging' else (h,h+th*.25,.077,.084) if cel=='panjang' else (h,h+th*.25,.077,.091)],lambda V:(B['badan'],B['paha'+s],ss(-.055,.085,(V-h)@th),ss(.05,.20,(V-h)@th)*.8),k=.03,keep=.6)
    def cloth(V): # the hem rides on the thighs: strongest in front and at the sides, none in the middle
        x=V[:,0]; z=(V-hp)@up; w=ss(.12,-.06,z)*ss(-.015,.06,np.abs(x))*.86; return np.where(x<0,B['pahaL'],B['pahaR'])*0+B['badan'],np.where(x<0,B['pahaL'],B['pahaR']),w,ss(.30,-.07,z)*(.35+.65*ss(.02,-.08,(V-hp)@fw))
    add(1,[(c+up*.005,R,(.152,.096,.070)),(c-up*.13-fw*.010,R,(.150,.107,.16)),(hp+up*.16-fw*.010,R,(.139,.102,.16)),(hp+up*.045+fw*.004,R,(.143,.102,.090)),(hp-up*.01+fw*.020,R,(.156,.110,.170)),(J['sL']*.86+c*.14,J['sR']*.86+c*.14,.050,.050),(c+up*.03,c+up*.055,.080,.060)]+[(J['h'+q],J['h'+q]+nz(J['k'+q]-J['h'+q])*.25,.084,.097) for q in'LR'],cloth,vx=.0055,k=.05,cut=(hp-up*.070,-up),hole=(c+up*.098+fw*.030,R,(.070,.074,.062)),keep=.40)
    add(0,[(c,R,(.138,.084,.060)),(c+up*.02,c+up*.05,.070,.050)],one('badan'),k=.04); add(11 if hair and CEL=='legging' else 2,[(hp-up*.035+fw*.008,R,(.132,.086,.080)),(J['hL'],J['hR'],.074,.074)],one('badan'),k=.05)
    hd=J['head']; hc=hd+np.array([0,.012,-.004]); nk=lambda V:(B['badan'],B['kepala'],ss(.03,.13,(V-c)@up),0.); add(0,[(c+up*.03,hc-np.array([0,.014,.045]),.056,.050)],nk,k=.02)
    if hijab: add(10,[(hc+np.array([0,-.014,.010]),R,(.099,.121,.132)),(c+up*.05,hc-np.array([0,.02,.05]),.088,.082),(c+up*.015,R,(.158,.112,.085)),(c-up*.05+fw*.03,R,(.120,.085,.09))],lambda V:(B['badan'],B['kepala'],ss(.03,.13,(V-c)@up),ss(.0,-.12,(V-c)@up)*.5),k=.05,hole=(hc+np.array([0,.112,-.016]),R,(.060,.085,.086)),keep=1.)
    for p,V,N,F in head('reza' if hair else 'taofik',seed):
        if RAMAI and (p==8 or hijab and p in(6,7) or p==7): continue
        O.append(pack(p,V+hc,F,(lambda V:(B['kepala'],B['kepala'],0.,ss(.06,.16,V[:,2]-hc[2])*.5)) if p==6 else one('kepala'),{6:.40,7:.45,9:.6}.get(p,.6),N))
    return J,hc,O
vs=[];ix=[];meta=[];nv=ni=0
for name,seed,hr,hj in((('a',3,0,0),('b',14,1,0),('c',3,0,1)) if RAMAI else (('taofik',3,0,0),('reza',14,1,0))):
    J,hc,O=person(seed,hr,hj); s=ni
    for V,F in O: vs.append(V); ix.append((F+nv).astype('u4').ravel()); nv+=len(V); ni+=F.size
    meta.append(dict(name=name,jaw=jaw('reza' if hr else 'taofik'),hc=hc.tolist(),start=s,n=ni-s,rest={k:v.tolist() for k,v in J.items()})); print(name,(ni-s)//3,'segitiga',nv,'titik')
np.concatenate(vs).tofile(sys.argv[1]+'.bin'); np.concatenate(ix).tofile(sys.argv[1]+'.idx'); json.dump(dict(bone=BONE,men=meta),open(sys.argv[1]+'.json','w'))
