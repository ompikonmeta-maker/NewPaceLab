"""Runner that moves through the world and leaves plasma light behind.
The trail is not decoration pinned to the body: every filament is the real path one joint took over the last metres,
so hands and feet draw waves in the rhythm of the stride. Parametrised by distance, so slow motion keeps its length."""
from stick import *
import stick,os
NT=180; _J=[pose(i/NT) for i in range(NT)]; JN=list(_J[0]); TAB=np.stack([[j[k] for k in JN] for j in _J]) # phase x joint x 3
SEED=[('wL','wL',0),('wR','wR',0),('eL','wL',.5),('eR','wR',.5),('eL','eL',0),('eR','eR',0),('tL','tL',0),('tR','tR',0),('kL','tL',.5),('kR','tR',.5),('kL','kL',0),('kR','kR',0),('hL','kL',.5),('hR','kR',.5),
      ('sL','sL',0),('sR','sR',0),('chest','hip',.35),('chest','hip',.7),('head','head',0),('head','chest',.35)]
HOT=dict(taofik=((.10,.34,1.),(.03,.10,.95)),reza=((1.,.36,.07),(.95,.10,.02)))
def pmat(who,day=0.,e=1.):
    m=bpy.data.materials.new('plasma'+who); m.use_nodes=True; n=N(m.node_tree); A=lambda k:n('ShaderNodeAttribute',_attribute_name=k).outputs['Fac']; a,g,sd,co=A('age'),A('gain'),A('seed'),A('core'); mid,end=HOT[who]
    f=n.m('SUBTRACT',1.,n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']); f=n.m('POWER',n.m('MAXIMUM',f,0.),1.7)
    fl=n('ShaderNodeTexNoise',_noise_dimensions='2D',Vector=n('ShaderNodeCombineXYZ',X=n.m('MULTIPLY',a,9.),Y=n.m('MULTIPLY',sd,53.)),Scale=1.,Detail=3.); fk=n.m('ADD',.35,n.m('MULTIPLY',n.step(fl.outputs[0],.35,.68),1.1))
    q=n.m('MULTIPLY',n.m('MULTIPLY',f,g),n.m('MULTIPLY',fk,n.m('POWER',n.m('SUBTRACT',1.,a,clamp=True),1.5)))
    c=n.mix(n.step(a,.0,.75),mid,end); wh=n.m('MULTIPLY',n.m('MULTIPLY',co,n.m('POWER',f,2.)),n.m('SUBTRACT',1.,n.step(a,.0,.45))); c=n.mix(n.m('MULTIPLY',wh,.85),c,(1.,.93,.86) if who=='reza' else (.80,.92,1.))
    em=n('ShaderNodeEmission',Color=c); o=n('ShaderNodeOutputMaterial')
    if day: # against a bright sky light alone washes out, so the plasma also covers a little
        k=n.m('MULTIPLY',q,.16*day,clamp=True); n.t.links.new(n.m('MULTIPLY',q,5.2*e).node.outputs[0],em.inputs[1]); tr=n('ShaderNodeBsdfTransparent',Color=n.mix(k,(1,1,1),tuple(.25*x for x in end)))
    else: n.t.links.new(n.m('MULTIPLY',q,4.2*e),em.inputs[1]); tr=n('ShaderNodeBsdfTransparent')
    ad=n('ShaderNodeAddShader',{0:em,1:tr}); n.t.links.new(ad.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
class Run:
    """path(dist) -> x,y,heading (0 = +y); dist(t) = metres run at film time t"""
    def __init__(s,who,path,dist,off=0.,L=2.7,day=0.,e=1.,glow=26.,z=0.,vx=.011,arms=None,mat_=None,stand=None,wd=lambda t:1.,pre=0.):
        s.__dict__.update(who=who,path=path,dist=dist,off=off,L=L,z=z,vx=vx,arms=arms,stand=stand,glow=glow,wd=wd,pre=pre); s.m=mat_ or smat(who); s.pm=pmat(who,day,e); s.obs=[]; s.r=np.random.default_rng(4 if who=='taofik' else 9)
        s.F=[]
        for k,(a,b,t) in enumerate(SEED):
            for c in range(3): s.F.append((JN.index(a),JN.index(b),t+(0 if c==0 else s.r.uniform(-.25,.25)),(.014,.007,.005)[c]*s.r.uniform(.8,1.3),(1.5,.9,.8)[c]*s.r.uniform(.6,1.2),(0.,.03,.045)[c],s.r.random(),1.,s.r.uniform(.6,1.)))
        for a,b,t,rd,g in(('chest','chest',0,.13,.16),('hip','chest',.3,.12,.16),('head','head',0,.10,.13),('kL','hL',.4,.075,.13),('kR','hR',.4,.075,.13)): s.F.append((JN.index(a),JN.index(b),t,rd,g,0.,s.r.random(),0.,.8))
        s.lt=[light('POINT',1,HOT[who][0],size=.25) for _ in range(2)]
        for l in s.lt: l.visible_glossy=False
    def joints(s,d): # d: distances (n,) -> world joints (n,j,3)
        d=np.atleast_1d(np.asarray(d,float)); p=(d/STRIDE+s.off)%1*NT; i=np.floor(p).astype(int)%NT; f=(p-np.floor(p))[:,None,None]; J=TAB[i]*(1-f)+TAB[(i+1)%NT]*f; X=np.array([s.path(q) for q in d]); c,k=np.cos(X[:,2]),np.sin(X[:,2])
        return np.stack([J[...,0]*c[:,None]+J[...,1]*k[:,None]+X[:,0:1],-J[...,0]*k[:,None]+J[...,1]*c[:,None]+X[:,1:2],J[...,2]+s.z],-1)
    def update(s,t):
        for o in s.obs: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        D=float(s.dist(t)); J=dict(zip(JN,s.joints(D)[0])); h=s.path(D)
        if s.stand: J=s.stand(s,J,D,t)
        if s.arms: J=s.arms(s,J,D,t)
        V,F=body(J,s.vx); o=mesh(s.who,V,F,s.m,smooth=True); q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=4; s.obs=[o]; s.J=J
        u,v=np.meshgrid(np.linspace(0,np.pi,25),np.arange(40)/40*2*np.pi,indexing='ij'); H=J['head']+HEAD*np.stack([np.sin(u)*np.cos(v),np.sin(u)*np.sin(v),np.cos(u)],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(24),np.arange(40),indexing='ij'); i,j=i.ravel(),j.ravel(); k=(j+1)%40; s.obs.append(mesh(s.who+'h',H,np.c_[i*40+j,(i+1)*40+j,(i+1)*40+k,i*40+k],s.m,smooth=True))
        L=min(s.L,D+s.pre); fw=np.array([math.sin(h[2]),math.cos(h[2]),0])
        for l,b in zip(s.lt,(.42,1.25)): X=s.path(D-min(b,L)); l.location=(X[0],X[1],s.z+1.0); l.data.energy=s.glow*min(1,L/1.5)*(1. if b<1 else .55)
        if L>.12: s.obs.append(s.trail(D,L,t,n=int(max(54,L*13)),wd=s.wd(t)))
        return s
    def trail(s,D,L,t,n=54,k=6,wd=1.):
        a=np.linspace(0,1,n)**1.15; W=s.joints(D-a*L); Vs=[];At=[];S=[];G=[];C=[]; nf=len(s.F); w=a*L/s.L; wg=a*L/2.7
        for (ia,ib,tt,rd,g,sp,sd,co,ln) in s.F:
            P=W[:,ia]*(1-tt)+W[:,ib]*tt; ph=sd*40; amp=(sp+.115*np.minimum(wg,1.6)**1.2)[:,None]; q=P*1.; tm=t*2.2
            q=P+amp*np.stack([np.sin(P[:,1]*3.1+ph+tm*1.1)+.5*np.sin(P[:,1]*7.3+ph*2-tm*1.7),np.sin(P[:,2]*5+ph*1.7+w*6)*.5,np.sin(P[:,1]*2.6+ph*1.3-tm)+.5*np.sin(P[:,1]*8.1+ph*.7+tm*2.1)+.7*w],-1)*.8; q[:,2]=np.maximum(q[:,2],s.z+.03)
            T=np.gradient(q,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); X=np.cross(T,[.13,.2,1.]); X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(T,X)
            b=np.clip(w/ln,0,1); r=wd*rd*(1-b)**.6*(.55+.45*np.minimum(1,w*7))*(1+(.8*w if co else .2*w)); th=np.arange(k)/k*2*np.pi; k_=np.cos(th)[None,:,None]*X[:,None]+np.sin(th)[None,:,None]*Y[:,None]; Vs.append((q[:,None]+k_*np.maximum(r,1e-4)[:,None,None]).reshape(-1,3)); At.append(np.repeat(b,k)); G.append(np.repeat(g*np.minimum(1,.15+w*L*4),k)); S.append(np.full(n*k,sd)); C.append(np.full(n*k,co))
        i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij'); i,j=i.ravel(),j.ravel(); q=np.c_[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j]; F=np.vstack([q+f*n*k for f in range(nf)])
        o=mesh(s.who+'pl',np.vstack(Vs),F,s.pm,smooth=True)
        for nm,v in(('age',At),('gain',G),('seed',S),('core',C)): x=o.data.attributes.new(nm,'FLOAT','POINT'); x.data.foreach_set('value',np.concatenate(v).astype('f4'))
        o.visible_diffuse=False; o.visible_shadow=False; return o
straight=lambda x,y0:(lambda d:(x,y0+d,0.))
