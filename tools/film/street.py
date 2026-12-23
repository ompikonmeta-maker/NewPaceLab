from human import *
def frame_at(km):
    R=city()['route']; D_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; d=km*D_[-1]/42.195; at=lambda q:np.array([np.interp(q,D_,R[:,0]),np.interp(q,D_,R[:,1])]); p=at(d); u=nz(at(d+150)-at(d-150)); return p,u
def facade(night=0.,glass=.5,lit=.30,e=5.):
    def f(n,b,o):
        A=lambda k:n('ShaderNodeAttribute',_attribute_name=k).outputs['Fac']; r,wl,ed,H=A('rnd'),A('wall'),A('edge'),A('hgt'); x=n('ShaderNodeSeparateXYZ',Vector=n('ShaderNodeUVMap').outputs[0]); X,Y=x.outputs['X'],x.outputs['Y']; fx,fy=n.m('FRACT',X),n.m('FRACT',Y)
        r7=n.m('FRACT',n.m('MULTIPLY',r,7.31)); r3=n.m('FRACT',n.m('MULTIPLY',r,37.7))
        inn=lambda t,a,b:n.m('MULTIPLY',n.step(t,a-.02,a+.02),n.m('SUBTRACT',1.,n.step(t,b-.02,b+.02))); g=n.m('MULTIPLY',inn(fx,.07,.93),inn(fy,.20,.90)); band=n.m('MULTIPLY',inn(fy,.30,.86),1.); m=n.m('ADD',n.m('MULTIPLY',g,n.m('GREATER_THAN',r7,.45)),n.m('MULTIPLY',band,n.m('LESS_THAN',r7,.45)),clamp=True); m=n.m('MULTIPLY',m,wl)
        body=n.mix(r3,hexc('#8d8b86'),hexc('#c9c5bc')); body=n.mix(n.m('LESS_THAN',r3,.25),body,hexc('#4a5058')); p=n('ShaderNodeNewGeometry').outputs['Position']; st=n('ShaderNodeTexNoise',Vector=p,Scale=.25,Detail=5.); body=n.mix(n.m('MULTIPLY',n.step(st.outputs[0],.45,.75),.35),body,(.09,.085,.08))
        wn=n('ShaderNodeTexWhiteNoise',_noise_dimensions='3D',Vector=n('ShaderNodeCombineXYZ',X=n.m('FLOOR',X),Y=n.m('FLOOR',Y),Z=n.m('ADD',ed,n.m('MULTIPLY',r,999.)))); wv=wn.outputs[0]
        link(n,n.mix(m,body,n.mix(wv,(.020,.026,.032),(.05,.06,.07))),b.inputs['Base Color']); link(n,n.m('SUBTRACT',.75,n.m('MULTIPLY',m,.66)),b.inputs['Roughness'])
        if night:
            fl=n('ShaderNodeTexWhiteNoise',_noise_dimensions='2D',Vector=n('ShaderNodeCombineXYZ',X=n.m('FLOOR',Y),Y=n.m('MULTIPLY',r,777.))); on=n.m('GREATER_THAN',n.m('ADD',n.m('MULTIPLY',wv,.62),n.m('MULTIPLY',fl.outputs[0],.38)),1-lit*.62); bri=n('ShaderNodeTexWhiteNoise',_noise_dimensions='1D',W=n.m('MULTIPLY',wv,91.)); col=n.mix(n.m('GREATER_THAN',r3,.55),n.mix(bri.outputs[0],(1.,.66,.34),(1.,.80,.55)),(.80,.90,1.)); link(n,col,b.inputs['Emission Color']); link(n,n.m('MULTIPLY',n.m('MULTIPLY',on,m),n.m('MULTIPLY',n.m('ADD',.25,bri.outputs[0]),e*night)),b.inputs['Emission Strength'])
    return mat('fac',f,Specular__IOR__Level=.6)
def town(km,rad,m,zs=1.,skip=None,clear=9):
    p,u=frame_at(km); c=city(); o=c['cen']-p; r=np.hypot(*o.T); y=o@u; x=o@np.array([u[1],-u[0]]); k=(r<rad)
    if skip is not None: k&=~skip(x,y,c['H'],r)
    ob=buildings(k,m,off=p,zs=zs); ob.rotation_euler[2]=math.pi/2-math.atan2(u[1],u[0]); return p,u,(x,y,c['H'],k)
def asphalt(wet=0.,cl=(0,0),pud=(0,0,1,1)):
    def f(n,b,o):
        p=n('ShaderNodeNewGeometry').outputs['Position']; g=n('ShaderNodeTexVoronoi',Vector=p,Scale=95.); g2=n('ShaderNodeTexNoise',Vector=p,Scale=170.,Detail=3.); st=n('ShaderNodeTexNoise',Vector=p,Scale=.55,Detail=6.,Roughness=.62); lg=n('ShaderNodeTexNoise',Vector=p,Scale=2.6,Detail=5.,Roughness=.6)
        x=n('ShaderNodeSeparateXYZ',Vector=p); c=n.mix(n.step(st.outputs[0],.3,.7),(.030,.031,.033),(.062,.062,.063)); c=n.mix(n.m('MULTIPLY',n.step(g2.outputs[0],.55,.75),.45),c,(.15,.148,.142)); cr=n('ShaderNodeTexVoronoi',Vector=n('ShaderNodeVectorMath',{0:p,1:n('ShaderNodeVectorMath',{0:lg.outputs[1],1:(1.2,1.2,0)},_operation='MULTIPLY').outputs[0]},_operation='ADD').outputs[0],Scale=.35,_feature='DISTANCE_TO_EDGE'); ck=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.step(cr.outputs[0],.0,.006)),n.step(st.outputs[0],.5,.56)); c=n.mix(n.m('MULTIPLY',ck,.8),c,(.008,.008,.008))
        # paint: solid edge lines + dashes, worn
        X,Y=x.outputs['X'],x.outputs['Y']; near=lambda t,c_,w:n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',t,c_)),w); ln=n.m('ADD',near(X,-5.3,.07),near(X,5.3,.07)); d1=n.m('MULTIPLY',n.m('ADD',near(X,-1.75,.065),near(X,1.75,.065)),n.m('LESS_THAN',n.m('FRACT',n.m('DIVIDE',n.m('ADD',Y,4000.+cl[1]),8.)),.42)); pt=n.m('ADD',ln,d1,clamp=True); wr=n('ShaderNodeTexNoise',Vector=p,Scale=16.,Detail=6.,Roughness=.7); pt=n.m('MULTIPLY',pt,n.step(wr.outputs[0],.36,.52)); c=n.mix(n.m('MULTIPLY',pt,.9),c,(.62,.61,.58))
        hh=n.m('ADD',n.m('MULTIPLY',g.outputs[0],.8),n.m('MULTIPLY',g2.outputs[0],.6)); ro=.86
        if wet:
            pn=n('ShaderNodeTexNoise',Vector=n('ShaderNodeVectorMath',{0:p,1:(.42,.20,0)},_operation='MULTIPLY').outputs[0],Scale=1.,Detail=4.,Roughness=.5); dd=n('ShaderNodeVectorMath',{0:n('ShaderNodeVectorMath',{0:p,1:(-pud[0],-pud[1],0)},_operation='ADD').outputs[0],1:(1/pud[2],1/pud[3],0)},_operation='MULTIPLY'); ln_=n('ShaderNodeVectorMath',{0:dd.outputs[0]},_operation='LENGTH').outputs['Value']
            q=n.step(n.m('ADD',n.m('ADD',pn.outputs[0],n.m('MULTIPLY',n.m('SUBTRACT',lg.outputs[0],.5),.22)),n.m('MULTIPLY',n.m('SUBTRACT',1.,n.step(ln_,.35,1.25)),.34)),.53-.02*wet,.55-.02*wet)
            c=n.mix(1.,c,(0,0,0)) if 0 else n.mix(n.m('ADD',.45,n.m('MULTIPLY',q,.35)),c,(.010,.011,.013)); hh=n.m('MULTIPLY',hh,n.m('SUBTRACT',1.,q)); rp=n('ShaderNodeTexNoise',Vector=p,Scale=5.,Detail=2.); hh=n.m('ADD',hh,n.m('MULTIPLY',n.m('MULTIPLY',rp.outputs[0],q),.05)); rr=n.m('SUBTRACT',n.m('ADD',.30,n.m('MULTIPLY',g2.outputs[0],.28)),n.m('MULTIPLY',q,.42),clamp=True); link(n,n.m('MAXIMUM',rr,.012),b.inputs['Roughness'])
        else: b.inputs['Roughness'].default_value=ro
        link(n,c,b.inputs['Base Color']); link(n,n('ShaderNodeBump',Height=hh,Strength=.55,Distance=.006),b.inputs['Normal'])
    return mat('asphalt',f,Specular__IOR__Level=.5)
def quad(x0,x1,y0,y1,z,m,name='q'): return mesh(name,[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],np.array([[0,1,2,3]]),m)
def box(x0,x1,y0,y1,z0,z1,m,name='b',bev=0):
    V=[[x,y,z] for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; o=mesh(name,V,np.array([[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]),m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
_t={}
def tree_mesh(seed,leafm,barkm,ht=9.,cr=3.6,n=9000):
    r=np.random.default_rng(seed); V=[];F=[];mi=[]; nv=0
    def tube(P,r0,r1,k=7):
        nonlocal nv
        P=np.array(P); m=len(P); 
        for i in range(m):
            d=nz(P[min(i+1,m-1)]-P[max(i-1,0)]); a=nz(np.cross(d,[.3,.9,.1])); b_=np.cross(d,a); R_=r0+(r1-r0)*i/(m-1); t=np.arange(k)/k*2*np.pi; V.append(P[i]+R_*(np.outer(np.cos(t),a)+np.outer(np.sin(t),b_)))
        for i in range(m-1):
            for j in range(k): F.append([nv+i*k+j,nv+i*k+(j+1)%k,nv+(i+1)*k+(j+1)%k,nv+(i+1)*k+j]); mi.append(1)
        nv+=m*k
    fk=ht*.42; tr=[np.array([0,0,0.])]; 
    for i in range(5): tr.append(tr[-1]+np.array([r.normal()*.10,r.normal()*.10,fk/5]))
    tube(tr,.20,.13); C=[]
    for i in range(8):
        a=i/8*6.28+r.random(); L=cr*(.55+.5*r.random()); e=tr[-1]+np.array([math.cos(a)*L,math.sin(a)*L,ht*.30+ht*.24*r.random()]); md=(tr[-1]+e)/2+np.array([0,0,.5]); tube([tr[-1],(tr[-1]+md)/2+[0,0,.1],md,(md+e)/2+[0,0,.1],e],.085,.025,5); C+=[(e,1.5),(md+[0,0,.6],1.2)]
    C+= [(tr[-1]+[0,0,ht*.5],1.6)]; w=np.array([c[1]**3 for c in C]); ix=r.choice(len(C),n,p=w/w.sum()); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); rad=np.array([C[i][1] for i in ix])*(.55+.5*r.random(n)**.5); ce=np.array([C[i][0] for i in ix])+d*rad[:,None]*[1.15,1.15,.72]
    a=r.normal(size=(n,3))+d*.4; a/=np.linalg.norm(a,axis=1,keepdims=True); b_=np.cross(a,r.normal(size=(n,3))); b_/=np.linalg.norm(b_,axis=1,keepdims=True); s=(.075+.05*r.random(n))[:,None]; Lf=np.stack([ce-a*s*1.7,ce-b_*s*.62,ce+a*s*1.7,ce+b_*s*.62],1).reshape(-1,3); V=np.vstack(V+[Lf]); F=np.vstack([np.array(F),nv+np.arange(4*n).reshape(-1,4)]); mi=np.r_[mi,np.zeros(n)]
    return mesh('tree',V,F,mats=[leafm,barkm],mi=np.array(mi))
def trees(P,seed=1,**k):
    def lf(n,b,o):
        g=n('ShaderNodeNewGeometry').outputs['Random Per Island']; c=n.mix(g,(.030,.060,.014),(.085,.12,.030)); link(n,c,b.inputs['Base Color']); t=n('ShaderNodeBsdfTranslucent',Color=n.mix(g,(.16,.24,.03),(.34,.36,.06))); m=n('ShaderNodeMixShader',{0:.42,1:b,2:t}); link(n,m,o.inputs[0])
    L=mat('leaf',lf,Roughness=.42); B=mat('bark',Base__Color=(.075,.058,.043,1),Roughness=.95); T=[tree_mesh(seed+i,L,B,**k) for i in range(3)]; r=np.random.default_rng(seed)
    for t in T: bpy.context.scene.collection.objects.unlink(t)
    for i,(x,y) in enumerate(P): o=bpy.data.objects.new('t',T[i%3].data); s=.85+.4*r.random(); o.scale=(s,s,s*(.92+.2*r.random())); o.rotation_euler[2]=r.random()*6.28; o.location=(x,y,.12); bpy.context.scene.collection.objects.link(o)
def lamps(P,power=900,col=(1,.70,.40),h=9.,side=lambda x:-1 if x>0 else 1,cone=2.2,real=99,e=60):
    pole=mat('pole',Base__Color=(.10,.105,.11,1),Metallic=.6,Roughness=.45); em=mat('lampe',Emission__Color=(*col,1),Emission__Strength=e)
    for i,(x,y) in enumerate(P):
        sd=side(x); bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=.11,radius2=.05,depth=h,location=(x,y,h/2)); bpy.context.object.data.materials.append(pole); hx=x+sd*2.1; ribbon([[x,y],[x+sd*.7,y],[hx,y]],.08,h-.05,pole,h=1); box(hx-.42,hx+.42,y-.15,y+.15,h-.12,h+.02,pole); quad(hx-.36,hx+.36,y-.11,y+.11,h-.125,em)
        if i<real: q=light('SPOT',power,col,(hx,y,h-.2),d=(0,.001,-1),size=.18); q.data.spot_size=cone; q.data.spot_blend=.8
def fog(d,x=(-160,160),y=(-260,160),z=(0.,60),an=.55,col=(1,1,1)):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; n=N(m.node_tree); o=n('ShaderNodeOutputMaterial'); v=n('ShaderNodeVolumeScatter',Color=(*col,1),Density=d,Anisotropy=an); n.t.links.new(v.outputs[0],o.inputs['Volume']); b=box(x[0],x[1],y[0],y[1],z[0]+.0,z[1],m,'fog'); b.visible_shadow=False; return b
def world(top,hor,str_=1.,gnd=None):
    n=N(bpy.context.scene.world.node_tree); g=n('ShaderNodeSeparateXYZ',Vector=n('ShaderNodeTexCoord').outputs['Generated']); c=n.mix(n.step(g.outputs['Z'],-.02,.55),hor,top); n.t.links.new(n('ShaderNodeBackground',Color=c,Strength=str_).outputs[0],n('ShaderNodeOutputWorld').inputs[0]); return n
def drops(c,n,seed,m,vy=-1.):
    r=np.random.default_rng(seed)
    a=r.random(n)*6.28; t=r.random(n)*.20+.02; v=np.c_[np.cos(a)*(.6+1.5*r.random(n)),np.sin(a)*(.6+1.6*r.random(n))+vy,1.0+2.2*r.random(n)]; P=np.array(c)+np.c_[np.cos(a),np.sin(a),0*a]*.05+v*t[:,None]; P[:,2]-=4.9*t**2; P=P[P[:,2]>.004]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1,location=(0,0,-50)); q=bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(m); q.hide_render=True
    for p in P: o=bpy.data.objects.new('d',q.data); s=.0016+.0055*r.random()**3; o.scale=(s,s,s*1.25); o.location=p; bpy.context.scene.collection.objects.link(o)
def fogify(d,hf,col,sun=None,sd=(0,0,1),pw=10.,skip=(),po=1.):
    """depth fog evaluated inside every surface shader, so depth of field and reflections stay correct"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name in skip: continue
        t=m.node_tree; o=next((q for q in t.nodes if q.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs['Surface'].links: continue
        src=o.inputs['Surface'].links[0].from_socket; n=N.__new__(N); n.t=t; lp=n('ShaderNodeLightPath'); ge=n('ShaderNodeNewGeometry'); z=n('ShaderNodeSeparateXYZ',Vector=ge.outputs['Position']).outputs['Z']
        k=n.m('EXPONENT',n.m('DIVIDE',n.m('MULTIPLY',n.m('MAXIMUM',z,0.),-.5),hf)); f=n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('MULTIPLY',n.m('POWER',n.m('MULTIPLY',n.m('MULTIPLY',lp.outputs['Ray Length'],k),d),po),-1.))); vis=n.m('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray']); f=n.m('MULTIPLY',f,vis); c=(*col,1)
        if sun:
            dp=n('ShaderNodeVectorMath',_operation='DOT_PRODUCT'); t.links.new(ge.outputs['Incoming'],dp.inputs[0]); dp.inputs[1].default_value=tuple(-np.array(sd)); g=n.m('POWER',n.m('MAXIMUM',dp.outputs['Value'],0.),pw); c=n.mix(n.m('MULTIPLY',g,1.,clamp=True),col,sun)
        e=n('ShaderNodeEmission',Color=c,Strength=1.); mx=n('ShaderNodeMixShader',{0:f}); t.links.new(src,mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs['Surface'])
