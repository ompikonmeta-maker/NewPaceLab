from kit import *
import json,os
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
D=os.environ.get('MAKEHUMAN',S+'makehuman/makehuman/data')+'/'
_m={}
def base():
    if _m: return _m
    V=[];g=None;G={}
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ': g=l[2:].strip()
        elif l[:2]=='f ': G.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    k=json.load(open(D+'rigs/default.mhskel')); w=json.load(open(D+'rigs/default_weights.mhw'))['weights']; nm=list(k['bones']); order=[]
    def add(b):
        if b in order: return
        p=k['bones'][b]['parent']; 
        if p: add(p)
        order.append(b)
    for b in nm: add(b)
    W=np.zeros((len(V),len(order)),'f4')
    for i,b in enumerate(order):
        for v,x in w.get(b,[]): W[int(v),i]=x
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); _m.update(V=np.array(V),G=G,J=k['joints'],B=k['bones'],order=order,W=W); return _m
def target(V,p,k):
    i=[];d=[]
    for l in open(D+'targets/'+p+'.target'):
        q=l.split()
        if len(q)==4 and q[0][0]!='#': i.append(int(q[0])); d.append([float(x) for x in q[1:]])
    if i: V[np.array(i)]+=k*np.array(d)
nz=lambda v:v/np.linalg.norm(v)
def frame(d,h): d=nz(np.array(d,float)); h=np.array(h,float); h=nz(h-d*(h@d)); return np.stack([d,h,np.cross(d,h)],1)
def rot(ax,a): a=math.radians(a); x,y,z=nz(np.array(ax,float)); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def subsurf(V,F,lv):
    o=mesh('tmp',V,F); m=o.modifiers.new('s','SUBSURF'); m.levels=lv; m.render_levels=lv; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles()
    P=np.empty(len(e.vertices)*3,'f4'); e.vertices.foreach_get('co',P); T=np.empty(len(e.loop_triangles)*3,'i4'); e.loop_triangles.foreach_get('vertices',T); bpy.data.objects.remove(o); return P.reshape(-1,3).astype(float),T.reshape(-1,3)
def norms(V,F):
    n=np.zeros_like(V); f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for i in range(3): np.add.at(n,F[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def lap(V,F,it,k=.5):
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); E=np.vstack([E,E[:,::-1]]); c=np.bincount(E[:,0],minlength=len(V))[:,None]
    for _ in range(it):
        s=np.zeros_like(V); np.add.at(s,E[:,0],V[E[:,1]]); V=V+(s/np.maximum(c,1)-V)*k
    return V
def clip(V,F,f):
    """keep f>0, cutting triangles exactly"""
    s=f>0; n=s[F].sum(1); out=[F[n==3]]; X=[V]; cnt=len(V); cache={}
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache: t=f[a]/(f[a]-f[b]); cache[k]=(V[a]+(V[b]-V[a])*t); idx[k]=cnt+len(idx)
        return idx[k]
    idx={}; T=[]
    for t in F[(n==1)|(n==2)]:
        q=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if s[a]: q.append(a)
            if s[a]!=s[b]: q.append(cut(a,b))
        T+= [[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
    V=np.vstack([V]+([np.array([cache[k] for k in idx])] if idx else [])); F=np.vstack([out[0]]+([np.array(T)] if T else [])); u,inv=np.unique(F,return_inverse=True); return V[u],inv.reshape(-1,3)
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nse(P,s,seed=0):
    r=np.random.default_rng(seed); o=np.zeros(len(P))
    for i in range(7): d=nz(r.normal(size=3)); o+=np.sin(P@d*s*(1+i*.45)+r.random()*6.28)/(1+i*.45)
    return o/2.6
# ---- running pose, phase of the left leg 0..1 (0 = foot strike). angles in degrees
K=np.array([[0,.08,.18,.30,.40,.52,.64,.76,.88,1],[27,20,4,-20,-24,-4,28,43,38,27],[17,36,34,16,34,88,108,82,36,17],[4,-1,-8,-32,-40,-28,-6,2,6,4]],float) # phase, thigh, knee, foot pitch(+toe up) world
def cyc(row,p):
    from scipy.interpolate import CubicSpline
    y=K[row].copy(); y[-1]=y[0]; return float(CubicSpline(K[0],y,bc_type='periodic')(p%1))
class Runner:
    def __init__(s,who):
        b=base(); V=b['V'].copy(); s.who=who; g=lambda p,k:target(V,p,k); mu='universal-male-young-'
        a=dict(taofik=.85,reza=.6)[who]; g('macrodetails/asian-male-young',a); g('macrodetails/caucasian-male-young',1-a)
        g('macrodetails/'+mu+'averagemuscle-minweight',.55); g('macrodetails/'+mu+'maxmuscle-minweight',.45); g('macrodetails/proportions/male-young-averagemuscle-minweight-idealproportions',.7)
        T=dict(taofik=[('head/head-oval',.5),('nose/nose-scale-horiz-incr',.35),('chin/chin-prominent-incr',.3),('head/head-fat-decr',.4),('nose/nose-point-up',.2)],reza=[('head/head-rectangular',.5),('nose/nose-hump-incr',.45),('nose/nose-scale-depth-incr',.35),('chin/chin-width-incr',.4),('chin/chin-prominent-incr',.4),('head/head-fat-decr',.55)])[who]
        for p,k in T: g(p,k)
        s.V=np.c_[-V[:,0],V[:,2],V[:,1]]*.1; s.b=b; s.G=b['G']; s.W=b['W']; s.jp=lambda n:s.V[b['J'][n]].mean(0); s.h={q:s.jp(b['B'][q]['head']) for q in b['order']}
        zz=s.V[:13380,2]; s.floor=zz.min(); s.H=zz.max()-zz.min(); s.eye=s.V[14598:14742].mean(0); s.top=zz.max()
        print(who,'tinggi %.3f'%s.H,'mata',s.eye.round(3),'puncak',round(s.top,3))
        s.ids=np.r_[0:13380]; s.tree=cKDTree(s.V[s.ids]); s.tid=np.r_[15328:18002]; s.ttree=cKDTree(s.V[s.tid])
    def solve(s,ph=.05,lean=6,arm=1.,head=(0,0),stand=False):
        b=s.b; R={}; P={}; par=lambda q:b['B'][q]['parent']; h=s.h; X=np.array([1.,0,0]); Zz=np.array([0,0,1.]); L=(ph)%1; Rr=(ph+.5)%1
        c=math.cos((L-.12)*2*math.pi) # + when left foot near stance
        yaw=7*math.cos((L-.02)*2*math.pi); spec={}
        base_=rot(Zz,-yaw*.8)@rot(X,-lean*.7)@rot([0,1,0],-3*math.sin((L-.0)*2*math.pi)); spec['root']=base_
        tor=rot(Zz,yaw*1.1)@rot(X,-lean); 
        for i,q in enumerate(['spine05','spine04','spine03','spine02','spine01']): t=(i+1)/5; spec[q]=rot(Zz,-yaw*.8*(1-t)+yaw*1.1*t)@rot(X,-lean*(.7+.3*t))
        hd=rot(Zz,head[0])@rot(X,-2+head[1])
        spec['neck01']=rot(Zz,yaw*.6)@rot(X,-lean*.8); spec['neck02']=rot(Zz,yaw*.3+head[0]*.4)@rot(X,-lean*.5); spec['neck03']=rot(Zz,head[0]*.7)@rot(X,-3+head[1]*.6); spec['head']=hd
        for sd,q,sg in((L,'L',-1),(Rr,'R',1)):
            th,kn,ft=cyc(1,sd),cyc(2,sd),cyc(3,sd); hip,kne,ank=h['upperleg01.'+q],h['lowerleg01.'+q],h['foot.'+q]
            dv=lambda a,la:np.array([la,math.sin(math.radians(a)),-math.cos(math.radians(a))]); r=frame(kne-hip,X)
            Rt=frame(dv(th,-sg*.045),X)@r.T; Rs=frame(dv(th-kn,-sg*.03),X)@frame(ank-kne,X).T
            for n in('upperleg01.','upperleg02.'): spec[n+q]=Rt
            for n in('lowerleg01.','lowerleg02.'): spec[n+q]=Rs
            spec['foot.'+q]=rot(Zz,-sg*3)@rot(X,ft); toe=max(0,-ft-14)*.9 if sd<.42 else 0
            s_toe=rot(X,toe)
            for t in b['order']:
                if t.startswith('toe') and t.endswith('.'+q): spec[t]=rot(X,ft+toe)
            # arms, opposite to the leg: swing + = forward
            sw=math.cos((sd-.06)*2*math.pi); ua=-14-40*sw*arm; el=92+10*sw-(10 if sw>0 else 0)
            A,E_,Wr=h['upperarm01.'+q],h['lowerarm01.'+q],h['wrist.'+q]; hinge=nz(np.cross(E_-A,Wr-E_))
            u=nz(np.array([sg*(.24-.04*sw),math.sin(math.radians(ua)),-math.cos(math.radians(ua))])); f=ua+el; fo=nz(np.array([-sg*(.20+.16*max(0,-sw)),math.sin(math.radians(f)),-math.cos(math.radians(f))]))
            hg=nz(np.cross(u,fo)); Ru=tor@frame(u,hg)@frame(E_-A,hinge).T; Rf=tor@frame(fo,hg)@frame(Wr-E_,hinge).T
            spec['upperarm01.'+q]=Ru; spec['upperarm02.'+q]=Ru; spec['lowerarm01.'+q]=Rf; spec['lowerarm02.'+q]=Rf@rot(Wr-E_,sg*18); spec['wrist.'+q]=Rf@rot(Wr-E_,sg*30)
            kn_ax=nz(h['finger2-1.'+q]-h['finger5-1.'+q]); palm=1
            s._fing=getattr(s,'_fing',{}); s._fing[q]=(kn_ax,sg)
        for q in b['order']:
            p=par(q); R[q]=spec.get(q,R[p] if p else np.eye(3))
            if q[:6]=='finger' and p in R:
                ax,sg=s._fing[q[-1]]; f=int(q[6]); j=int(q[8]); 
                if f>1: R[q]=R[p]@rot(ax,sg*{1:40,2:56,3:22}[j])
                else: fd=nz(h['finger3-1.'+q[-1]]-h['wrist.'+q[-1]]); nn_=nz(np.cross(ax,fd)); R[q]=R[p]@rot(nn_,TH*{1:14,2:16,3:10}[j])@rot(ax,sg*{1:14,2:16,3:26}[j])
            P[q]=h[q] if not p else P[p]+R[p]@(h[q]-h[p])
        s.R=np.stack([R[q] for q in b['order']]); s.P=np.stack([P[q] for q in b['order']]); s.h0=np.stack([h[q] for q in b['order']]); s.bi={q:i for i,q in enumerate(b['order'])}
        F=np.concatenate([s.skin(s.V[:13380])[:,2]]); s.dz=-F.min(); s.ph=ph
        fl=[max(0,.0+ .05*math.sin(math.pi*((x-.34)/.16))) if .34<x%1<.5 else 0 for x in(L,Rr)]; s.dz+=.018+max(fl) ; return s
    def skin(s,P,W=None):
        if W is None: W=s.weights(P)
        o=np.zeros_like(P,dtype=float)
        for i in np.nonzero(W.max(0)>1e-4)[0]: w=W[:,i:i+1]; o+=w*((P-s.h0[i])@s.R[i].T+s.P[i])
        return o
    def weights(s,P,k=4):
        if len(P)==13380: return s.W[:13380]
        if k==0: d,i=s.ttree.query(P,k=10); i=s.tid[i]; k=10; d=d+.012
        else: d,i=s.tree.query(P,k=k); i=s.ids[i]
        w=1/np.maximum(d,1e-5)**2; w/=w.sum(1,keepdims=True); W=sum(s.W[i[:,j]]*w[:,j:j+1] for j in range(k)); return W/np.maximum(W.sum(1,keepdims=True),1e-6)
    def part(s,name,V,F,m,W=None,solid=0,smooth=True,attr=True,parent=None,sub=0):
        Q=s.skin(V,W); Q[:,2]+=s.dz; o=mesh(s.who+name,Q,F,m,smooth=smooth); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(V,'f4').ravel())
        if solid: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=solid; q.offset=-1
        if sub: q=o.modifiers.new('u','SUBSURF'); q.levels=sub; q.render_levels=sub
        o.parent=s.root; return o
    def build(s,M,detail=2,hair=True):
        s.root=bpy.data.objects.new(s.who,None); bpy.context.scene.collection.objects.link(s.root); V,b=s.V,s.b; h=s.h
        # tights helper as cloth base
        hf=[f for f in s.G['helper-tights']]; F4=np.array([f for f in hf if len(f)==4]); u,inv=np.unique(F4,return_inverse=True); tv,tf=subsurf(V[u],inv.reshape(-1,4),2); n=norms(tv,tf)
        hipz=h['upperleg01.L'][2]; shz=h['upperarm01.L'][2]; nk=h['neck01']; x,y,z=tv.T
        sh=np.minimum(np.linalg.norm(tv-(h['upperarm01.L']+[-.018,0,-.01]),axis=1),np.linalg.norm(tv-(h['upperarm01.R']+[.018,0,-.01]),axis=1))
        ax=np.abs(x); shx=abs(h['upperarm01.L'][0])
        def cut_shirt(P):
            x,y,z=P.T; ax=np.abs(x); up=sst(z,shz-.17,shz+.02); f=np.minimum(z-(hipz-.045),.6); arm=(shx-.010-.030*up)-ax-(0 if 0 else 0); f=np.minimum(f,np.where(z>shz-.20,arm,.195-ax)); t=sst(y-nk[1],-.035,.045); zc_=nk[2]+.028; rz=.050+.058*t; f=np.minimum(f,(np.sqrt((x/(.074+.004*t))**2+((z-zc_)/rz)**2)-1)*.07); return np.minimum(f,zc_-.004-z)
        off=.007+.010*sst(-z,-(hipz+.24),-(hipz-.05)); w=nse(tv*[1,1,.55],62,3)*.0030*(.35+sst(-z,-(shz-.10),-(hipz)))
        sv=lap(tv,tf,7,.5); sm0=sv; w=lap(np.repeat(w[:,None],3,1),tf,6,.5)[:,0]; sv=sv+norms(sv,tf)*(off+w+.003)[:,None]; sv2,sf=clip(sv,tf,cut_shirt(sm0)); s.part('shirt',sv2,sf,M['shirt'],W=s.weights(sv2,0),solid=.0022)
        zc=h['spine04'][2]+.02; zt=.30*h['lowerleg01.L'][2]+.70*hipz-.005
        def cut_short(P): return np.minimum(zc-P[:,2]-.02,P[:,2]-(zt-.012*np.abs(P[:,0])/.1))
        t=sst(-z,-(hipz-.02),-zt); axs=np.where(x[:,None]<0,h['upperleg01.L']+(h['lowerleg01.L']-h['upperleg01.L'])*np.clip((hipz-z)/(hipz-h['lowerleg01.L'][2]),0,1)[:,None],h['upperleg01.R']+(h['lowerleg01.R']-h['upperleg01.R'])*np.clip((hipz-z)/(hipz-h['lowerleg01.R'][2]),0,1)[:,None])
        rad=tv-axs; rad[:,2]=0; rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-6); st=lap(tv,tf,4,.5); cv=st+norms(st,tf)*(.006+.002)+rad*(t*.024*(1+.45*np.sin(np.arctan2(rad[:,1],rad[:,0])*5+z*9)))[:,None]
        cv,cf=clip(cv,tf,cut_short(cv)); s.part('short',cv,cf,M['short'],W=s.weights(cv,0),solid=.002)
        # body, minus what cloth hides
        bf=[f for f in s.G['body']]; F4=np.array([f for f in bf if len(f)==4]); BV=V[:13380]; hid=((cut_shirt(BV)>.022)&(BV[:,2]<shz+.03))|((zc-BV[:,2]>.03)&(BV[:,2]-zt>.05)&(BV[:,2]<hipz+.1)); az=h['foot.L'][2]; hid|=BV[:,2]<az-.035
        keep=~hid[F4].all(1); s.part('body',BV,F4[keep],M['skin'],W=s.W[:13380],sub=detail)
        for q in('helper-l-eye','helper-r-eye'):
            f=np.array(s.G[q]); u,inv=np.unique(f,return_inverse=True); W=np.zeros((len(u),len(b['order'])),'f4'); W[:,s.bi['head']]=1; c=V[u].mean(0); s.part(q,c+(V[u]-c)*1.0,inv.reshape(-1,4),M['eye'],W=W,sub=2)
        # shoes + socks
        for q,sg in(('L',-1),('R',1)):
            i=np.nonzero((BV[:,0]*sg>0)&(BV[:,2]<az+.012))[0]; P=BV[i]; c=P.mean(0); lo=P[:,2].min(); y0,y1=P[:,1].min(),P[:,1].max(); Ln=y1-y0; an=h['foot.'+q]
            n_=44; k_=26; tt=np.linspace(0,1,n_); ring=[]; mid=an[0]+sg*.0
            cx=np.interp(tt,[0,.3,.62,.85,1],[an[0],an[0],an[0]+sg*.006,an[0]+sg*.004,an[0]-sg*.006]); wd=np.interp(tt,[0,.04,.12,.3,.5,.7,.85,.95,1],[.006,.024,.033,.034,.037,.047,.044,.030,.006]); ht=np.interp(tt,[0,.05,.14,.25,.36,.5,.7,.86,.96,1],[.050,.088,.098,.100,.098,.082,.060,.050,.038,.024])
            ys=y0-.012+(Ln+.030)*tt; a=np.linspace(0,2*np.pi,k_,endpoint=False); 
            def loft(hh,ww,z0,ex=2.6,rock=0):
                Q=[]
                for j in range(n_):
                    ca,sa=np.cos(a),np.sin(a); xx=np.sign(ca)*np.abs(ca)**(2/ex)*ww[j]; zz=(np.sign(sa)*np.abs(sa)**(2/ex)*.5+.5)*hh[j]; Q.append(np.c_[cx[j]+xx*(1-.28*np.clip((zz-.03)/.07,0,1)),np.full(k_,ys[j]),lo+z0[j]+zz])
                Q=np.array(Q); return Q.reshape(-1,3)
            i0,j0=np.meshgrid(np.arange(n_-1),np.arange(k_),indexing='ij'); i0,j0=i0.ravel(),j0.ravel(); LF=np.c_[i0*k_+j0,i0*k_+(j0+1)%k_,(i0+1)*k_+(j0+1)%k_,(i0+1)*k_+j0]
            W=np.zeros((n_*k_,len(b['order'])),'f4'); tw=np.repeat(sst(tt,.62,.78),k_); W[:,s.bi['foot.'+q]]=1-tw; W[:,s.bi['toe1-1.'+q]]=tw
            ro=np.interp(tt,[0,.12,.6,.85,1],[.014,.0,0,.006,.026])-.018; s.part('up'+q,loft(ht+.010,wd,ro+.012),LF,M['shoe'],W=W,sub=1)
            so=np.interp(tt,[0,.08,.3,.6,.85,1],[.030,.036,.033,.028,.024,.016]); s.part('sole'+q,loft(so,wd+.0055,ro,ex=4.5),LF,M['sole'],W=W,sub=1)
            sm=np.concatenate([i]); SV,SF=subsurf(BV,F4[((BV[F4][:,:,0]*sg>0).all(1))&((BV[F4][:,:,2]<az+.16).all(1))&((BV[F4][:,:,2]>az-.05).all(1))],1); SV=SV+norms(SV,SF)*.0022; SV,SF=clip(SV,SF,np.minimum((az+.075)-SV[:,2],SV[:,2]-(az-.045))); s.part('sock'+q,SV,SF,M['sock'],solid=.0015)
        # cap: offset, smoothed scalp cut on a tilted plane
        e=s.eye; hf=F4[(BV[F4][:,:,2]>e[2]-.02).all(1)]; hv,hF=subsurf(BV,hf,1); 
        u,inv=np.unique(hF,return_inverse=True); hv=hv[u]; hF=inv.reshape(-1,3); line=lambda P:P[:,2]-(e[2]+.034+.16*(P[:,1]-e[1]+.06))
        sc=lap(hv,hF,14,.5); sc=sc+norms(sc,hF)*.0125; sc[:,2]+=.004+.012*sst(sc[:,1]-e[1],-.075,-.005)*sst(sc[:,2]-e[2],.045,.10); sc=lap(sc,hF,3,.5); cv,cF=clip(sc,hF,line(sc)); hw=lambda n:(lambda W:(W.__setitem__((slice(None),s.bi['head']),1),W)[1])(np.zeros((n,len(b['order'])),'f4'))
        s.part('cap',cv,cF,M['cap'],W=hw(len(cv)),solid=.0025,sub=1)
        tp=cv[np.argmax(cv[:,2])]; ub,vb=np.meshgrid(np.linspace(0,np.pi,9),np.arange(16)/16*2*np.pi,indexing='ij'); B_=np.c_[(np.sin(ub)*np.cos(vb)*.0075).ravel(),(np.sin(ub)*np.sin(vb)*.0075).ravel(),(np.cos(ub)*.0034).ravel()]+[0,float(np.median(cv[cv[:,2]>tp[2]-.004][:,1])),tp[2]+.0012]; i1,j1=np.meshgrid(np.arange(8),np.arange(16),indexing='ij'); i1,j1=i1.ravel(),j1.ravel(); s.part('btn',B_,np.c_[i1*16+j1,(i1+1)*16+j1,(i1+1)*16+(j1+1)%16,i1*16+(j1+1)%16],M['cap'],W=hw(len(B_))); s.capc=B_[:,:2].mean(0)
        M['capc'][0].default_value=-s.capc[0]; M['capc'][1].default_value=-s.capc[1]; M['cape'][0].default_value=-(e[2]+.034+.16*(.06-e[1]))
        ed=cv[np.abs(line(cv))<1e-4]; cc=ed.mean(0); th=np.linspace(-56,56,41); an=np.degrees(np.arctan2(ed[:,0]-cc[0],ed[:,1]-cc[1])); od=np.argsort(an); ex=np.interp(th,an[od],ed[od][:,0]); ey=np.interp(th,an[od],ed[od][:,1]); ez=np.interp(th,an[od],ed[od][:,2]); BR=[]
        nb=14
        for j in range(nb+1):
            r=j/nb; ext=.066*np.cos(np.radians(th)*1.56)**.55; BR.append(np.c_[ex*(1+.02*r),ey-.004+ext*r,ez+.001-.004*r-.016*r**1.5-.10*(ex**2)/.075*r])
        BR=np.array(BR).reshape(-1,3); a_,b_=np.meshgrid(np.arange(nb),np.arange(40),indexing='ij'); a_,b_=a_.ravel(),b_.ravel(); bF=np.c_[a_*41+b_,(a_+1)*41+b_,(a_+1)*41+b_+1,a_*41+b_+1]; s.part('brim',BR,bF,M['cap'],W=hw(len(BR)),solid=.003,sub=1)
        # hair and brows
        if hair:
            r=np.random.default_rng(4); fv=hv; nn=norms(fv,hF); A=np.linalg.norm(np.cross(fv[hF[:,1]]-fv[hF[:,0]],fv[hF[:,2]]-fv[hF[:,0]]),axis=1)
            allv,allF=subsurf(BV,F4[(BV[F4][:,:,2]>e[2]-.075).all(1)],1); u,inv=np.unique(allF,return_inverse=True); allv=allv[u]; allF=inv.reshape(-1,3); nn=norms(allv,allF); A=np.linalg.norm(np.cross(allv[allF[:,1]]-allv[allF[:,0]],allv[allF[:,2]]-allv[allF[:,0]]),axis=1)
            def strands(n,reg,ln,dr,rad,m,lift):
                f=r.choice(len(allF),n,p=A/A.sum()); q=r.random((n,2)); q=np.where(q.sum(1,keepdims=True)>1,1-q,q); T=allF[f]; P=allv[T[:,0]]*(1-q.sum(1,keepdims=True))+allv[T[:,1]]*q[:,:1]+allv[T[:,2]]*q[:,1:]; N_=nz2(nn[T[:,0]]+nn[T[:,1]]+nn[T[:,2]]); k=reg(P,N_)>r.random(n); P,N_=P[k],N_[k]
                d=dr(P,N_)+r.normal(size=P.shape)*.22; d=nz2(d-N_*np.sum(d*N_,1,keepdims=True)); L=ln*(0.6+.7*r.random(len(P)))[:,None]; pt=np.stack([P,P+(d*.5+N_*lift)*L*.5,P+(d*.95+N_*lift*.75)*L],1).reshape(-1,3); pt=s.skin(pt,hw(len(pt))); pt[:,2]+=s.dz
                c=bpy.data.hair_curves.new(s.who+'h'); c.add_curves([3]*len(P)); c.attributes['position'].data.foreach_set('vector',pt.astype('f4').ravel()); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.tile([rad,rad*.8,rad*.15],len(P)).astype('f4')); o=bpy.data.objects.new(s.who+'h',c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.parent=s.root
            nz2=lambda v:v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9); s.nz2=nz2
            earY=h['head'][1]; 
            def scalp(P,N_):
                x,y,z=(P-e).T; ax=np.abs(P[:,0]); back=sst(-y,.080,.092); lowb=sst(z,-.058-.0,-.030); side=sst(-y,.050,.062)*sst(z,-.012,.012); fr=sst(z,.055,.070); ear=np.where((y>-.100)&(y<-.070)&(z<.010)&(ax>.077-.05*np.clip(y+.092,0,1)),0,1); return np.maximum(np.maximum(back*lowb,side),fr)*ear*np.clip((line(P)<.012),0,1)
            strands(150000,scalp,.011,lambda P,N_:np.tile([0,-.35,-1.],(len(P),1)),.000055,M['hair'],.55)
            br=lambda P,N_:(lambda x,y,z:np.exp(-((z-(.0185+.10*(np.abs(x)-.030)-6.*(np.abs(x)-.030)**2))/.0036)**2)*sst(np.abs(x),.010,.016)*sst(-np.abs(x),-.053,-.040)*(y>-.012))(*(P-[0,e[1],e[2]]).T)
            strands(500000,br,.0065,lambda P,N_:np.c_[np.sign(P[:,0])*1.,0*P[:,0],.25+0*P[:,0]],.00005,M['hair'],.25)
        return s.root
TH=float(os.environ.get('TH','1'))
def bibtex(name,num,col):
    f=S+f'bib_{name}.png'; im=Image.new('RGB',(960,800),(250,249,246)); d=ImageDraw.Draw(im); import glob; fs=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in p and 'Oblique' not in p and 'Mono' not in p and 'Italic' not in p]; fs.sort(key=lambda p:('Inter' not in p,'Liberation' not in p,len(p))); ft=lambda z:ImageFont.truetype(fs[0],z)
    d.rectangle([0,0,960,170],fill=col); d.text((480,86),name.upper(),font=ft(112),fill=(255,255,255),anchor='mm'); d.text((480,480),num,font=ft(430),fill=(18,20,24),anchor='mm')
    for x in(50,910):
        for y in(50,750): d.ellipse([x-14,y-14,x+14,y+14],fill=(170,170,168))
    im.save(f); return f
def mats(who):
    C=dict(taofik=dict(c='#2f6fc4',d='#1d4a8c',skin=((.30,.140,.075),(.36,.175,.10)),bib=(23,89,184)),reza=dict(c='#e0702c',d='#a84c16',skin=((.235,.105,.055),(.30,.14,.078)),bib=(207,74,18)))[who]; M={}
    R=lambda n:n('ShaderNodeAttribute',_attribute_name='rest').outputs['Vector']
    def skin(n,b,o):
        p=R(n); a=n('ShaderNodeTexNoise',Vector=p,Scale=38.,Detail=5.); q=n('ShaderNodeTexNoise',Vector=p,Scale=7.,Detail=2.); c=n.mix(n.step(a.outputs[0],.3,.7),C['skin'][0],C['skin'][1]); c=n.mix(n.m('MULTIPLY',n.step(q.outputs[0],.52,.7),.18),c,(.42,.12,.07)); link(n,c,b.inputs['Base Color'])
        v=n('ShaderNodeTexVoronoi',Vector=p,Scale=900.,_feature='F1'); f=n('ShaderNodeTexNoise',Vector=p,Scale=260.,Detail=3.); hh=n.m('ADD',n.m('MULTIPLY',v.outputs[0],.6),n.m('MULTIPLY',f.outputs[0],.7)); nb=n('ShaderNodeBump',Height=hh,Strength=.22,Distance=.0006); link(n,nb,b.inputs['Normal']); link(n,n.m('ADD',.40,n.m('MULTIPLY',f.outputs[0],.18)),b.inputs['Roughness'])
    M['skin']=mat(who+'skin',skin,Subsurface__Weight=.55,Subsurface__Radius=(1.,.42,.24),Subsurface__Scale=.003,Specular__IOR__Level=.45,Coat__Weight=.22,Coat__Roughness=.24)
    def cloth(sc,col,bump=.16,bib=None):
        def f(n,b,o):
            p=R(n); x=n('ShaderNodeSeparateXYZ',Vector=p); wv=lambda ax:n.m('SINE',n.m('MULTIPLY',x.outputs[ax],sc)); hh=n.m('MULTIPLY',wv('X'),wv('Z')); q=n('ShaderNodeTexNoise',Vector=p,Scale=26.,Detail=3.); c=n.mix(n.m('MULTIPLY',n.step(q.outputs[0],.35,.7),.35),hexc(col),tuple(k*.62 for k in hexc(col)[:3])); r=.78; nm=n('ShaderNodeBump',Height=n.m('ADD',hh,n.m('MULTIPLY',q.outputs[0],5.)),Strength=bump,Distance=.0006)
            if bib:
                im=n('ShaderNodeTexImage',_extension='CLIP'); im.image=bpy.data.images.load(bib[0]); W_,H_=.205,.171; u=n.m('ADD',n.m('DIVIDE',n.m('MULTIPLY',x.outputs['X'],-1.),W_),.5); v=n.m('ADD',n.m('DIVIDE',n.m('SUBTRACT',x.outputs['Z'],bib[1]),H_),.5); cc=n('ShaderNodeCombineXYZ',X=u,Y=v); link(n,cc,im.inputs[0]); ins=lambda t:n.m('MULTIPLY',n.m('GREATER_THAN',t,0.),n.m('LESS_THAN',t,1.)); k=n.m('MULTIPLY',n.m('MULTIPLY',ins(u),ins(v)),n.m('GREATER_THAN',x.outputs['Y'],bib[2])); c=n.mix(k,c,im.outputs[0]); link(n,n.m('SUBTRACT',.78,n.m('MULTIPLY',k,.25)),b.inputs['Roughness'])
            link(n,c,b.inputs['Base Color']); link(n,nm,b.inputs['Normal'])
        return f
    def capf(n,b,o):
        p=R(n); x=n('ShaderNodeSeparateXYZ',Vector=p); vx=n.t.nodes.new('ShaderNodeValue').outputs[0]; vy=n.t.nodes.new('ShaderNodeValue').outputs[0]; ve=n.t.nodes.new('ShaderNodeValue').outputs[0]; M['capc']=(vx,vy); M['cape']=(ve,)
        X=n.m('ADD',x.outputs['X'],vx); Y=n.m('ADD',x.outputs['Y'],vy); rad=n.m('SQRT',n.m('ADD',n.m('MULTIPLY',X,X),n.m('MULTIPLY',Y,Y))); ang=n.m('DIVIDE',n.m('ARCTAN2',X,Y),math.pi/3); d=n.m('MULTIPLY',n.m('MULTIPLY',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('ADD',ang,100.5)),.5)),math.pi/3),rad)
        crown=n.step(n.m('SUBTRACT',.103,rad),0.,.004); seam=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.step(d,.0003,.0011)),crown); ed=n.m('ADD',n.m('SUBTRACT',x.outputs['Z'],n.m('MULTIPLY',x.outputs['Y'],.16)),ve); bd=n.m('SUBTRACT',1.,n.step(n.m('ABSOLUTE',n.m('SUBTRACT',ed,.021)),.0003,.0010))
        ds=n.m('GREATER_THAN',n.m('FRACT',n.m('MULTIPLY',n.m('ADD',x.outputs['Z'],n.m('MULTIPLY',ang,.12)),260.)),.38); st=n.m('MULTIPLY',n.m('MULTIPLY',n.m('SUBTRACT',1.,n.step(n.m('ABSOLUTE',n.m('SUBTRACT',d,.0036)),.0003,.0007)),ds),crown)
        wv=lambda ax:n.m('SINE',n.m('MULTIPLY',x.outputs[ax],5200.)); q=n('ShaderNodeTexNoise',Vector=p,Scale=30.,Detail=4.); hh=n.m('ADD',n.m('MULTIPLY',n.m('MULTIPLY',wv('X'),wv('Z')),.10),n.m('ADD',n.m('MULTIPLY',st,.9),n.m('MULTIPLY',n.m('MAXIMUM',seam,n.m('MULTIPLY',bd,.6)),-1.8))); hh=n.m('ADD',hh,n.m('MULTIPLY',q.outputs[0],3.))
        c=n.mix(n.m('MULTIPLY',n.step(q.outputs[0],.35,.7),.3),hexc(C['c']),tuple(k*.66 for k in hexc(C['c'])[:3])); c=n.mix(n.m('MULTIPLY',seam,.6),c,tuple(k*.3 for k in hexc(C['c'])[:3])); c=n.mix(n.m('MULTIPLY',st,.55),c,(.75,.75,.73)); link(n,c,b.inputs['Base Color']); link(n,n('ShaderNodeBump',Height=hh,Strength=.45,Distance=.0011),b.inputs['Normal'])
    M['mkshirt']=lambda z,y:mat(who+'shirt',cloth(3400.,C['c'],bib=(bibtex(who,'42',C['bib']),z,y)),Roughness=.78,Sheen__Weight=.25,Sheen__Roughness=.4)
    M['short']=mat(who+'short',cloth(2600.,'#15181d'),Roughness=.7,Sheen__Weight=.2); M['cap']=mat(who+'cap',capf,Roughness=.8,Sheen__Weight=.3); M['sock']=mat(who+'sock',cloth(1500.,'#e9e8e4',.6),Roughness=.9)
    def shoe(n,b,o):
        p=R(n); v=n('ShaderNodeTexVoronoi',Vector=p,Scale=420.); link(n,n('ShaderNodeBump',Height=v.outputs[0],Strength=.6,Distance=.0012),b.inputs['Normal']); z=n('ShaderNodeSeparateXYZ',Vector=p); link(n,n.mix(n.m('MULTIPLY',n.step(v.outputs[0],.2,.5),.35),hexc(C['c']),hexc(C['d'])),b.inputs['Base Color'])
    M['shoe']=mat(who+'shoe',shoe,Roughness=.6); M['sole']=mat(who+'sole',Base__Color='#efeeea',Roughness=.5)
    M['hair']=bpy.data.materials.get('hair') or mat('hair',Base__Color=(.004,.0032,.003,1),Roughness=.45)
    def eye(n,b,o):
        p=R(n); g=n('ShaderNodeSeparateXYZ',Vector=p); M_=n('ShaderNodeVectorMath',_operation='DISTANCE'); M['eyesock']=M_; n.t.links.new(p,M_.inputs[0]); d=M_.outputs['Value']; a=n.m('ABSOLUTE',g.outputs['X']); cc=n('ShaderNodeCombineXYZ',X=a,Y=g.outputs['Y'],Z=g.outputs['Z']); n.t.links.new(cc.outputs[0],M_.inputs[0]); c=n.mix(n.step(d,.0052,.0060),(.045,.018,.008),(.62,.58,.55)); c=n.mix(n.step(d,.0022,.0027),(.002,.002,.002),c); link(n,c,b.inputs['Base Color'])
    M['eye']=mat(who+'eye',eye,Roughness=.08,Coat__Weight=1.,Coat__Roughness=.02,Subsurface__Weight=.1,Subsurface__Scale=.003); return M
def make(who,ph=.05,**k):
    r=Runner(who).solve(ph,**{a:b for a,b in k.items() if a in('lean','arm','head')}); M=mats(who); z=.44*r.h['upperarm01.L'][2]+.56*r.h['upperleg01.L'][2]; M['shirt']=M['mkshirt'](z,r.h['spine02'][1])
    q=r.V[14598:14668]; q=q[np.argmax(q[:,1])]; M['eyesock'].inputs[1].default_value=(abs(r.V[14598:14668][:,0].mean()),q[1],r.V[14598:14668][:,2].mean()); r.build(M,detail=k.get('detail',2),hair=k.get('hair',True)); return r
