"""Rough film: python film.py SCENE W H SPP OUTDIR [frames|a:b:step]. 24 fps, one builder per scene -> update(t)"""
from street import *
from plasma import *
FPS=24; DUR={1:6,2:5,3:5,4:6,5:5,6:6,7:5,8:5,9:5}; V0=STRIDE/TR; SKIP=('drop','lampe','plasmataofik','plasmareza','sund','halo')
ez=lambda x,a=0.,b=1.:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a)))); lp=lambda a,b,u:tuple(np.array(a,float)*(1-u)+np.array(b,float)*u)
CAM={}
def shot(loc,look,lens,focus=None,f=0,roll=0.):
    if 'o' not in CAM: CAM['o']=cam((0,0,0),(0,1,0),lens)
    o=CAM['o']; o.location=loc; q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion(); c=o.data; c.lens=lens; c.dof.use_dof=bool(f)
    if f: c.dof.aperture_fstop=f; c.dof.focus_distance=focus or (Vector(look)-Vector(loc)).length
def lin(v=V0,t0=0.): return lambda t:max(0,t-t0)*v
def duo(xa,ya,xb,yb,dist,off=(.0,.36),**k): return Run('taofik',straight(xa,ya),dist,off=off[0],**k),Run('reza',straight(xb,yb),dist,off=off[1],**k)
def road(wet=0.,pud=(0,0,1,1),y0=-700,y1=200):
    quad(-700,700,-1200,1200,-.02,mat('gnd',Base__Color=(.05,.05,.05,1),Roughness=.8)); quad(-7.5,7.5,y0,y1,0,asphalt(wet,pud=pud)); quad(21.5,37,y0,y1,0,bpy.data.materials['asphalt'])
    wk=mat('walk',Base__Color=(.13,.128,.122,1),Roughness=.45); cb=mat('curb',Base__Color=(.30,.295,.28,1),Roughness=.5); box(-14,-7.5,y0,y1,-.1,.16,wk); box(-7.7,-7.45,y0,y1,-.1,.17,cb); box(7.45,7.7,y0,y1,-.1,.17,cb); box(7.7,21.3,y0,y1,-.1,.13,mat('med',Base__Color=(.03,.038,.02,1),Roughness=.9)); box(21.3,21.5,y0,y1,-.1,.17,cb)
def sundisc(sd,col,e,r=22):
    bpy.ops.mesh.primitive_circle_add(vertices=64,radius=r,fill_type='NGON',location=tuple(np.array(sd)*2400)); q=bpy.context.object; q.rotation_mode='QUATERNION'; q.rotation_quaternion=Vector(-np.array(sd)).to_track_quat('Z','Y'); q.data.materials.append(mat('sund',Emission__Color=(*col,1),Emission__Strength=e)); q.visible_diffuse=q.visible_glossy=q.visible_shadow=False; return q
def skyglow(sd,hor,top,glow,pw,st=1.):
    n=N(bpy.context.scene.world.node_tree); G=lambda:n('ShaderNodeTexCoord').outputs['Generated']; g=n('ShaderNodeSeparateXYZ',Vector=G()); dp=n('ShaderNodeVectorMath',{0:G(),1:tuple(sd)},_operation='DOT_PRODUCT').outputs['Value']; c=n.mix(n.step(n.m('MAXIMUM',g.outputs['Z'],0.),.0,.30),hor,top); c=n.mix(n.m('MULTIPLY',n.m('POWER',n.m('MAXIMUM',dp,0.),pw),.95,clamp=True),c,glow); n.t.links.new(n('ShaderNodeBackground',Color=c,Strength=st).outputs[0],n('ShaderNodeOutputWorld').inputs[0])
def ik3(a,b,l1,l2,pole):
    d=b-a; L=min(np.linalg.norm(d),(l1+l2)*.999); u=nzv(d); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=np.array(pole,float); p=nzv(p-u*(p@u)); return a+u*x+p*h,a+u*L
# ---------------- scenes
s1src=lambda:open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'s1.py')).read() # the map scene reuses the paper and facade shaders of the still
def maket():
    src=s1src()
    g=dict(globals()); a=src.index('def fib('); b=src.index("c['B'][:]=0"); g.update(c=city(),L=np.load(S+'land.npz'),R=city()['route']); exec(src[a:b],g); a=src.index('def fac('); b=src.index("ob=buildings(near"); exec(src[a:b],g); c=g['c']; R=g['R']; c['B'][:]=0
    cx,cy=c['cen'].T; near=(cx>-6000)&(cx<9500)&(cy>-9500)&(cy<9500)&((c['area']>170)|(c['H']>13)); near&=~(np.hypot(cx-1236,cy-4323)<45)&~((np.hypot(cx+1483,cy+449)<60)&(c['area']>20000))
    D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; D/=D[-1]; q=np.arange(0,1,1/2500); P=np.c_[np.interp(q,D,R[:,0]),np.interp(q,D,R[:,1])]; d,i=cKDTree(P).query(c['cen']); return g,c,R,D,near,q[i],d
def bins(g,c,near,key,n):
    m=g['mat']('bld',g['fac'],Roughness=.6); out=[]
    e=np.quantile(key[near],np.linspace(0,1,n+1))
    for k in range(n):
        s_=near&(key>=e[k])&(key<(e[k+1] if k<n-1 else 9e9))
        if not s_.any(): continue
        o=buildings(s_,m,zs=1.5,name='b%d'%k); q=o.data.attributes.new('gr','FLOAT','FACE'); q.data.foreach_set('value',np.ones(len(o.data.polygons),'f4')); out.append((o,(e[k]+e[k+1])/2))
    return out
def comets(R,tail=.05,k=1.):
    N_=np.gradient(R,axis=0); N_/=np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-6); N_=np.c_[N_[:,1],-N_[:,0]]; o=[]
    for who,sg in(('taofik',-1),('reza',1)):
        for wd,e,ln in((30,1.5,tail),(8,9.,tail*.8),(74,.55,.05 if tail<1 else 1.)):
            m=bpy.data.materials.new('halo'); m.use_nodes=True; n=N(m.node_tree); f=n.m('POWER',n.m('SUBTRACT',1.,n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']),1.5); em=n('ShaderNodeEmission',Color=(*(((.03,.17,1.),(1.,.20,.015))[sg>0] if wd>12 else ((.30,.58,1.) if sg<0 else (1.,.52,.16))),1),Strength=n.m('MULTIPLY',f,e*.8)); ad=n('ShaderNodeAddShader',{0:em,1:n('ShaderNodeBsdfTransparent',Color=n.mix(n.m('MULTIPLY',f,1. if wd<50 else .45,clamp=True),(1,1,1),(.03,.05,.12) if sg<0 else (.12,.04,.02)))}); n.t.links.new(ad.outputs[0],n('ShaderNodeOutputMaterial').inputs[0]); m.cycles.emission_sampling='NONE'
            q=ribbon(R+N_*sg*20*k,wd*k,34+(wd<20)*13*k,m,h=.5,name='komet'); q.visible_diffuse=q.visible_shadow=False; o.append((q,ln))
    def go_(h):
        for q,ln in o: a,b=min(1,max(0,h-ln)),min(1,max(0,h)); q.hide_render=b-a<1e-4; q.data.bevel_factor_start=a; q.data.bevel_factor_end=b
    return go_
def mapbase(s,light_=True):
    g,c,R,D,near,pr,ds=maket(); stone=mat('st',Base__Color='#fbf9f3',Roughness=.45); mo=monas(1236,4323,2.2,stone,mat('go',Base__Color='#d9a24a',Metallic=1.,Roughness=.25)); gbk(-1483,-449,1.15,stone,mat('rf',Base__Color='#f3f0e8',Roughness=.4),mat('fd',Base__Color='#a9b48b',Roughness=.8))
    src=s1src(); a=src.index('def wl('); b=src.index("; light('SUN'"); exec(src[a:b],dict(globals(),s=s)); light('SUN',5.6,(1,.85,.64),d=sundir(62,25),size=math.radians(2.5)); rt=ribbon(R,44,17,mat('route',Base__Color='#101318',Roughness=.6),h=.4)
    return c,R,near,pr,ds,rt,mo,g
def fogknob(d):
    k=[q for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' for q in n.inputs[:2] if not q.links and abs(q.default_value-d)<1e-9]; return lambda v:[setattr(q,'default_value',v) for q in k]
def orbit(T,dist,el,az): el,az=math.radians(el),math.radians(az); return (T[0]+dist*math.cos(el)*math.sin(az),T[1]+dist*math.cos(el)*math.cos(az),T[2]+dist*math.sin(el))
def s1(s):
    s.view_settings.exposure=.78; c,R,near,pr,ds,rt,mo,g=mapbase(s); key=pr*2.7+np.minimum(ds/3500.,1.)*1.0; B=bins(g,c,near,key,22); K=comets(R,.075,4.2); d0=1/14500; fogify(d0,9e4,hexc('#d8cfbf')[:3],po=4.,skip=SKIP); fk=fogknob(d0); FX.update(st=.5,th=1.35,size=.010,vig=.20,grain=.006); fz=[o for o in bpy.data.objects if o.name.startswith(('monas','flame','gbk'))]; sz={o.name:o.scale.z for o in fz}
    def up(t):
        h=ez(t,.35,3.6)*1.09; rt.data.bevel_factor_end=min(1,h); K(h)
        for o,k in B: x=(t-.95-k*.92)/.75; o.scale.z=max(.004,1.0 if x>=1 else 0 if x<=0 else 1-(1-x)**3*math.cos(x*3.0))
        for o in fz: o.scale.z=sz[o.name]*max(.01,ez(t,*((.9,1.8) if o.name[0]!='g' else (3.4,4.6))))
        u=ez(t,.9,6.); T=lp((60,420,0),(330,350,0),u); ds_=math.exp(math.log(22500)*(1-u)+math.log(7230)*u); shot(orbit(T,ds_,89.5-68.7*u,180+30.7*u),T,40,f=0); fk(d0*(.45+.55*u))
    return up
def s8(s):
    s.view_settings.exposure=.78; c,R,near,pr,ds,rt,mo,g=mapbase(s); B=bins(g,c,near,pr,6); K=comets(R,1.); d0=1/14500; fogify(d0,9e4,hexc('#d8cfbf')[:3],po=4.,skip=SKIP); fk=fogknob(d0); FX.update(st=.5,th=1.35,size=.010,vig=.20,grain=.006); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; at=lambda q:np.array([np.interp(q*D[-1],D,R[:,i]) for i in(0,1)])
    def up(t):
        h=(36.9+4.9*ez(t,-.6,5.4))/42.195; K(h); u=ez(t,.0,5.2); p=at(37.3/42.195); T=lp((*p,20),(150,150,0),u**1.25); shot(orbit(T,math.exp(math.log(900)*(1-u)+math.log(10500)*u),20+26*u,205+2*u),T,34); fk(d0*(1-.42*u))
    return up
def s2(s):
    s.view_settings.exposure=1.05; town(0.,1500,facade(1.,lit=.30,e=2.4),skip=lambda x,y,H,r:(np.hypot(x+21,y+430)<60)|((np.abs(x)<26)&(np.abs(y)<400))); road(1.,pud=(0,1.,3.5,3.)); stone=mat('mst',Base__Color='#e9e2d2',Roughness=.5); gold=mat('mgo',Base__Color='#d9a24a',Emission__Color=(1,.62,.22,1),Emission__Strength=3.2); monas(-21,-430,1.,stone,gold)
    for a in(0,2.1,4.2): light('SPOT',9e6,(1,.78,.52),(-21+70*math.cos(a),-430+70*math.sin(a),2),d=(-math.cos(a)*.62,-math.sin(a)*.62,.78),size=1.).data.spot_size=.9
    trees([(-12.5,-30-24*i) for i in range(6)]+[(13.5,-22-22*i) for i in range(6)],seed=5,ht=6.4,cr=2.4); lamps([(-8.6,-8-32*i) for i in range(5)]+[(9.,-24-32*i) for i in range(5)],power=2600)
    ln=mat('garis',Base__Color=(.8,.8,.78,1),Roughness=.5); quad(-5.2,5.2,.62,.86,.004,ln)
    dist=lambda t:0. if t<2.35 else (3.4*(t-2.35)-1.7*(1-math.exp(-(t-2.35)*2)) if 1 else 0)
    def stand(r,J,D,t):
        e=ez(D,0.,1.5)
        if e>=1: return J
        X=r.path(D); br=.006*math.sin(t*3.1+r.off*9); cr=.05*ez(t,1.5,2.3); hz=.945-cr; Q={}; o=np.array([X[0],X[1],0]); H=o+[0,-.02,hz]; ch=H+[0,.05+cr*1.6,.485+br]; Q['hip'],Q['chest']=H,ch
        for q,sg,fy in(('L',-1,.20),('R',1,-.22)):
            h=H+[sg*.07,0,0]; k,tp=ik3(h,o+[sg*.10,fy,R_],L1,L2,(0,1,.1)); Q['h'+q],Q['k'+q],Q['t'+q]=h,k,tp; sh=ch+[sg*.122,0,-.014]; ar=-sg if 1 else 1; w=sh+np.array([sg*.10,-.02+ar*(.05+cr*3.2),-.44+cr*3.0]); el,w=ik3(sh,w,.275,.245,(sg*.4,-1,0)); Q['s'+q],Q['e'+q],Q['w'+q]=sh,el,w
        Q['head']=ch+[0,.03+cr*.3,.062+HEAD+.040]; return {k:Q[k]*(1-e)+J[k]*e for k in J}
    a,b=duo(.62,0,-.62,0,dist,off=(.98,.46),L=3.2,stand=stand); world((.008,.013,.028),(.060,.056,.058),1.); light('SUN',.08,(.55,.68,1.),d=(.3,.5,-.8),size=.3).visible_glossy=False
    light('AREA',55,(.7,.82,1),(-3.2,4.6,3.0),d=(.6,-.8,-.4),size=2.); light('AREA',60,(1,.76,.5),(3.6,-3.2,3.4),d=(-.7,.55,-.5),size=1.4); fogify(.0030,46.,(.075,.066,.064),skip=SKIP); bloom(s,.9,.5)
    def up(t): a.update(t); b.update(t); u=ez(t,0,3.4); shot((.27+.02*u,5.6-.9*u,.30+.12*u),(-.14+.02*u,-3,1.55-.18*u),33,f=4.,focus=5.4)
    return up
def s3(s):
    s.view_settings.exposure=1.05; town(4,900,facade(1.,lit=.36,e=2.6),skip=lambda x,y,H,r:(np.abs(x-15)<26)&(np.abs(y)<600)&(H<25)); road(1.,pud=(-.6,-3,3.4,11.))
    trees([(-12.5,-48-24*i) for i in range(7)]+[(12.5,30-24*i) for i in range(9)],seed=5,ht=6.8,cr=2.6); lamps([(-8.6,-28-30*i) for i in range(6)]+[(9.0,18-30*i) for i in range(8)],power=2600)
    COL['reza']='#f0903f'; a,b=duo(-.75,-13.,1.15,-12.95,lin(),off=(.0,.60),pre=9.); world((.010,.017,.034),(.075,.078,.092),1.); light('SUN',.10,(.55,.68,1.),d=(.3,-.5,-.8),size=.3).visible_glossy=False
    A=[(light('AREA',120,(1,.76,.50),(-3.8,-4.5,3.6),d=(.7,.85,-.45),size=1.2),-4.5),(light('AREA',70,(1,.84,.66),(-4.2,4.6,3.0),d=(.72,-.72,-.32),size=1.6),4.6)]; fogify(.0040,60.,(.050,.054,.066),skip=SKIP); bloom(s,.9,.42)
    def up(t):
        a.update(t); b.update(t); y=-13+V0*t; u=ez(t,.7,3.8)
        for l,o in A: l.location.y=y+o
        shot(lp((-2.7,y+1.5,.13),(-4.3,y+3.7,.34),u),lp((-.6,y-.15,.33),(.33,y-.55,.86),u),lp((36,),(31,),u)[0],f=2.8,focus=lp((2.6,),(5.4,),u)[0])
    return up
def s4(s):
    s.view_settings.exposure=1.0; C=np.array([781.,2172.]); c=city(); o=c['cen']-C; r=np.hypot(*o.T); ob=buildings((r<1300)&(r>70),facade(1.,lit=.36,e=2.4),off=C); RP=24.; RR=28.2
    lathe([(0.1,-.9),(RP,-.9),(RP,.42),(RP+.55,.46),(RP+.9,.42),(RP+.9,0)],128,mat('rim',Base__Color=(.34,.33,.31,1),Roughness=.45)); quad(-700,700,-700,700,-1.,mat('gnd',Base__Color=(.05,.05,.05,1),Roughness=.8)); lathe([(RP+.9,.0),(RP+44,.0)],128,asphalt(1.,pud=(0,0,1,1)),name='jalan'); lathe([(RP+44,.12),(RP+300,.12)],96,mat('walk',Base__Color=(.05,.055,.045,1),Roughness=.8),name='tepi')
    def wt(n,b,o_):
        p=n('ShaderNodeNewGeometry').outputs['Position']; tm=CAM['tm']=n.t.nodes.new('ShaderNodeValue').outputs[0]; q=n('ShaderNodeTexNoise',_noise_dimensions='4D',Vector=p,W=tm,Scale=1.6,Detail=3.); link(n,n('ShaderNodeBump',Height=q.outputs[0],Strength=.35,Distance=.05),b.inputs['Normal'])
        w=n('ShaderNodeVectorMath',{0:p,1:n('ShaderNodeVectorMath',{0:q.outputs[1],1:(1.1,1.1,0)},_operation='MULTIPLY').outputs[0]},_operation='ADD').outputs[0]; v=n('ShaderNodeTexVoronoi',_voronoi_dimensions='4D',_feature='SMOOTH_F1',Vector=w,W=tm,Scale=1.5,Smoothness=.25); link(n,n.m('ADD',.05,n.m('MULTIPLY',n.m('POWER',n.m('MULTIPLY',v.outputs[0],1.15),6.),1.3)),b.inputs['Emission Strength'])
    lathe([(.1,.16),(RP,.16)],128,mat('air',wt,Base__Color=(.006,.03,.04,1),Roughness=.03,Emission__Color=(.12,.62,.66,1)),name='air')
    st=mat('batu',Base__Color='#cfc6b4',Roughness=.6); lathe([(5.2,-.5),(5.2,1.),(4.6,1.2),(1.5,1.4),(1.15,3),(1.05,11.),(1.9,11.6),(1.9,12.),(.1,12.)],24,st,name='tiang'); br=mat('perunggu',Base__Color=(.34,.20,.10,1),Metallic=.85,Roughness=.38)
    for sg in(-1,1): # the two welcome figures, arm raised
        J={k:v.copy() for k,v in pose(.13).items()}; H=np.array([0,0,1.0]); ch=H+[0,.0,.485]; J['hip'],J['chest']=H,ch; J['head']=ch+[0,.02,.062+HEAD+.04]
        for q,g in(('L',-1),('R',1)): h=H+[g*.07,0,0]; J['h'+q],J['k'+q],J['t'+q]=h,h+[g*.02,.03,-.46],h+[g*.03,.0,-.92]; sh=ch+[g*.122,0,-.014]; J['s'+q]=sh; J['e'+q],J['w'+q]=(sh+[g*.12,.06,.25],sh+[g*.17,.12,.49]) if g==sg else (sh+[g*.10,0,-.26],sh+[g*.13,.09,-.49])
        V,F=body(J,.02); m=mesh('patung',V*3.5+[sg*.75,0,12.0],F,br,smooth=True); bpy.ops.mesh.primitive_uv_sphere_add(radius=HEAD*3.5,location=tuple(J['head']*3.5+[sg*.75,0,12.0])); bpy.context.object.data.materials.append(br); bpy.ops.object.shade_smooth()
    for a_ in(.6,2.7,4.8): light('SPOT',8000,(1,.80,.55),(15*math.cos(a_),15*math.sin(a_),.6),d=(-math.cos(a_)*.72,-math.sin(a_)*.72,.70),size=.4).data.spot_size=.75
    A0=math.radians(200); arc=lambda R:(lambda d:(R*math.cos(A0+d/R),R*math.sin(A0+d/R),-(A0+d/R))); a=Run('taofik',arc(RR+1.2),lambda t:(V0*t-.5)*(RR+1.2)/RR,off=.1,L=3.0,pre=9.); b=Run('reza',arc(RR),lambda t:V0*t+1.75,off=.55,L=3.0,pre=9.)
    world((.012,.022,.046),(.085,.085,.10),1.); light('AREA',1500,(1,.80,.56),(11*math.cos(A0+.3),11*math.sin(A0+.3),9.5),d=(-math.cos(A0+.3)*.85,-math.sin(A0+.3)*.85,.5),size=1.5).visible_glossy=False; k=light('AREA',260,(1,.8,.58),(0,0,4),d=(0,0,-1),size=2.); fogify(.0032,60.,(.060,.066,.082),skip=SKIP); bloom(s,.9,.45)
    def up(t):
        a.update(t); b.update(t); CAM['tm'].default_value=t*.55; aR=A0+(V0*t+.45)/RR; u=ez(t,-.8,6.8); ac=aR+math.radians(-9+16*u); rc=35.8-1.3*math.sin(math.pi*u); zc=.75+.8*u; p=np.array([math.cos(aR),math.sin(aR)])*RR
        k.location=(math.cos(ac)*(RR+6),math.sin(ac)*(RR+6),4.6); d=Vector((p[0],p[1],.9))-k.location; k.rotation_quaternion=d.to_track_quat('-Z','Y'); shot((math.cos(ac)*rc,math.sin(ac)*rc,zc),(p[0]*.62,p[1]*.62,4.3+.5*u),24,f=0)
    return up
def s5(s):
    s.view_settings.exposure=.75; town(8.9,1500,facade(.9,lit=.24,e=2.0),skip=lambda x,y,H,r:(np.abs(x-15)<25)&(np.abs(y)<800)&(H<25)); road(.6,pud=(0,0,1,1)); trees([(-12.5,-200+17*i) for i in range(20)]+[(14.,-192+17*i) for i in range(20)],seed=5,ht=6.8,cr=2.6); lamps([(-8.6,-190+30*i) for i in range(10)]+[(9.0,-175+30*i) for i in range(10)],power=1500,real=99)
    COL['reza']='#f0903f'; a,b=duo(1.2,0,-1.0,-1.2,lambda t:9+V0*t,off=(.2,.72),L=15.,e=1.6,glow=55.,wd=lambda t:1+2.6*ez(t,.8,4.6)); world((.055,.095,.19),(.21,.23,.29),1.); light('SUN',.35,(.55,.7,1.),d=(-.3,-.5,-.8),size=.6).visible_glossy=False; k=light('AREA',80,(.75,.86,1),(-3,0,3),d=(.5,-.75,-.4),size=2.); fogify(.0019,75.,(.17,.195,.255),skip=SKIP); bloom(s,.95,.45)
    def up(t): a.update(t); b.update(t); y=9+V0*t; u=ez(t,.2,5.6); k.location=(-3,y+4,3); shot((-1.2+3.5*u,y+4.6+27*u**1.25,1.0+14.5*u**1.5),(-.0+1.*u,y-1.2-58*u,1.1-1.5*u),lp((30,),(24,),u)[0])
    return up
def s6(s):
    s.view_settings.exposure=.22; town(17.5,2600,facade(.55,lit=.12,e=2.0),skip=lambda x,y,H,r:(np.abs(x-10)<27)&(H<25)); bpy.data.objects['bld'].visible_shadow=False
    quad(-400,400,-900,900,-.02,mat('gnd',Base__Color=(.05,.05,.05,1),Roughness=.8)); quad(-7.5,7.5,-300,300,0,asphalt(0.)); quad(13,28,-300,300,0,bpy.data.materials['asphalt']); box(7.5,13,-300,300,-.1,.16,mat('med',Base__Color=(.045,.05,.032,1),Roughness=.9)); box(28,34,-300,300,-.1,.16,mat('walk',Base__Color=(.2,.19,.18,1),Roughness=.7)); trees([(10.2,-40),(10.2,-20),(10.2,31),(31,-34),(31,-14),(31,42),(33,60)],seed=9,ht=7,cr=2.8)
    COL['reza']='#f0903f'; dd=lin(V0*.45); a=Run('taofik',straight(0,-3.2),dd,off=.10,L=1.9,day=1.,e=.8,glow=12.); b=Run('reza',straight(.5,-4.55),dd,off=.52,L=1.9,day=1.,e=.8,glow=12.); a.dist=b.dist=lambda t:4.+V0*.45*t; el=5.6; sd=np.array([math.sin(math.radians(67))*math.cos(math.radians(el)),math.cos(math.radians(67))*math.cos(math.radians(el)),math.sin(math.radians(el))]); light('SUN',42,(1,.60,.31),d=-sd,size=math.radians(1.2)); skyglow(sd,(.46,.34,.27),(.15,.21,.31),(1.7,.92,.42),70.,.95)
    A=[(light('AREA',52,(.72,.84,1),(-3.6,2.6,2.6),d=(.78,-.52,-.34),size=2.6),2.6),(light('AREA',14,(1,.86,.7),(-2.2,-2.4,1.2),d=(.6,.6,.1),size=1.8),-2.4)]
    for q in('gnd','asphalt','med','walk'): bpy.data.materials[q].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.0
    fogify(.0011,55.,(.27,.245,.25),(1.25,.66,.30),sd,60.,skip=SKIP); sundisc(sd,(1,.62,.28),26.); bloom(s,1.1,.34,vig=.22)
    def up(t):
        a.update(t); b.update(t); y=.12+V0*.45*t-.05
        for l,o in A: l.location.y=y+o
        th=math.radians(69); d=np.array([math.sin(th),math.cos(th),0]); u=ez(t,0,6); T=np.array([.25,y-.25+.15*u,1.03]); C_=T-d*(11.6-1.2*u); C_[2]=.80; shot(tuple(C_),tuple(T),98+8*u,f=1.8,focus=10.9-1.2*u)
    return up
def s7(s):
    s.view_settings.exposure=.25; town(33.3,1200,facade(.0),skip=lambda x,y,H,r:(np.abs(x)<15)&(np.abs(y)<700)); quad(-600,600,-900,900,-.02,mat('gnd',Base__Color=(.10,.095,.08,1),Roughness=.9)); quad(-5.6,5.6,-400,600,0,asphalt(0.)); wk=mat('walk',Base__Color=(.30,.28,.25,1),Roughness=.7)
    for q in(-1,1): box(min(q*5.6,q*10),max(q*5.6,q*10),-400,600,-.1,.16,wk)
    trees([(q*(7.3+.5*(i%2)),-30+8.5*i+(q>0)*4) for i in range(26) for q in(-1,1)],seed=3,ht=8.6,cr=3.6)
    a=Run('taofik',straight(-.62,0),None,off=.1,L=2.7,day=.8,e=.8,glow=9.); b=Run('reza',straight(.75,.9),None,off=.55,L=2.7,day=.8,e=.8,glow=9.); a.dist=b.dist=lambda t:6.+V0*t; sd=nzv((.16,1.,.36)); light('SUN',13,(1,.80,.56),d=-sd,size=math.radians(1.4)); skyglow(sd,(.95,.80,.62),(.42,.52,.62),(2.6,1.9,1.1),24.,.62)
    fogify(.0065,26.,(.40,.36,.30),(1.6,1.12,.62),sd,8.,skip=SKIP); bloom(s,1.3,.30,vig=.22)
    def up(t): a.update(t); b.update(t); y=6+V0*t; u=ez(t,0,5); shot((2.6-1.0*u,y-4.0-.7*u,.42+.5*u),(-.75+.35*u,y+2.6,1.18),33,f=4.,focus=4.4)
    return up
def s9(s):
    s.view_settings.exposure=.15; sy=1.35; red=mat('lintasan',Base__Color=(.30,.085,.045,1),Roughness=.75); grs=mat('rumput',lambda n,b,o:link(n,n.mix(n.m('GREATER_THAN',n.m('FRACT',n.m('DIVIDE',n('ShaderNodeSeparateXYZ',Vector=n('ShaderNodeNewGeometry').outputs['Position']).outputs['Y'],14.)),.5),(.07,.12,.035),(.09,.15,.045)),b.inputs['Base Color']),Roughness=.85)
    lathe([(.1,0),(76,0)],128,red,sy=sy,name='tr'); lathe([(.1,.03),(56,.03),(56,0)],128,grs,sy=sy,name='gr')
    def seat(n,b,o): v=n('ShaderNodeTexWhiteNoise',Vector=n('ShaderNodeVectorMath',{0:n('ShaderNodeNewGeometry').outputs['Position'],1:(1.6,1.6,1.6)},_operation='MULTIPLY').outputs[0]); v2=n('ShaderNodeTexVoronoi',Vector=n('ShaderNodeNewGeometry').outputs['Position'],Scale=1.5); link(n,n.mix(n.m('MULTIPLY',n.step(n('ShaderNodeSeparateXYZ',Vector=v2.outputs['Color']).outputs['X'],.3,.5),.8),(.30,.29,.28),n.mix(n('ShaderNodeSeparateXYZ',Vector=v2.outputs['Color']).outputs['Y'],(.16,.15,.15),(.62,.58,.53))),b.inputs['Base Color'])
    pr=[(76,0),(76,1.6)]; r_,z_=80.,1.6
    for k in range(34): pr+=[(r_,z_),(r_,z_+.62)]; r_+=1.25; z_+=.62+(2.2 if k==16 else 0)
    lathe([(r_,z_) for r_,z_ in pr],160,mat('tribun',seat,Roughness=.8),sy=sy,smooth=False,name='tribun'); lathe([(pr[-1][0],pr[-1][1]),(pr[-1][0]+3,pr[-1][1]+13)],160,mat('dinding',Base__Color=(.5,.49,.47,1),Roughness=.7),sy=sy,name='dd'); lathe([(128,38),(116,41.5),(106,42),(106,41.2),(116,40.4),(128,36.5)],160,mat('atap',Base__Color=(.66,.65,.62,1),Roughness=.4),sy=sy,name='atap')
    X=66.; ln=mat('garis',Base__Color=(.82,.82,.80,1),Roughness=.6); blk=mat('hitam',Base__Color=(.02,.02,.02,1),Roughness=.6); quad(X-5.6,X+5.6,-62,62,.012,red)
    for k in range(9): quad(X-5.+k*1.25-.025,X-5.+k*1.25+.025,-62,62,.018,ln)
    for i in range(20):
        for j in range(3): quad(X-5+i*.5,X-4.5+i*.5,j*.5,(j+1)*.5,.022,ln if (i+j)%2 else blk)
    T0=3.55; sp=lambda t:V0*(1.25-.72*ez(t,1.6,3.2)); tb=np.linspace(0,6,601); cu=np.r_[0,np.cumsum([sp(x)*.01 for x in tb[:-1]])]; dist=lambda t:float(np.interp(t,tb,cu)); d0=dist(T0)
    def cheer(r,J,D,t):
        e=ez(t,2.5,3.3)
        if e<=0: return J
        for q,g in(('L',-1),('R',1)):
            inn=(r.who=='taofik')==(g<0); sh=J['s'+q]; mid=np.array([X,sh[1]+.03,J['chest'][2]+.36]); W=mid if inn else sh+[g*.24,.04,.42]; W=J['w'+q]*(1-e)+W*e; el,w=ik3(sh,W,.275,.245,(g*.5,-.4*(1-e)-.05,-.3)); f=ez(e,0,.5); J['e'+q]=J['e'+q]*(1-f)+el*f; J['w'+q]=J['w'+q]*(1-f)+w*f
        return J
    a=Run('taofik',straight(X+.46,.6-d0),None,off=.0,L=3.2,day=.9,e=1.,glow=14.,arms=cheer,pre=9.); b=Run('reza',straight(X-.46,.6-d0),None,off=.5,L=3.2,day=.9,e=1.,glow=14.,arms=cheer,pre=9.); a.dist=b.dist=lambda t:dist(t)
    for r in(a,b): p=r.path; r.path=(lambda p:lambda d:(p(d)[0],p(d)[1],0.))(p); r.L=3.2
    sd=nzv((-.55,-.62,.62)); light('SUN',5.,(1,.90,.74),d=-sd,size=math.radians(1.5)); skyglow(sd,(.92,.86,.76),(.40,.54,.72),(1.6,1.4,1.1),12.,.8); fogify(.0016,60.,(.62,.60,.56),(1.0,.9,.72),sd,6.,skip=SKIP); bloom(s,1.4,.28,vig=.18)
    def up(t):
        a.update(t); b.update(t); u=ez(t,0,3.6); y=.6-d0+dist(t); shot((X+3.6*(1-u)-.1,max(y+4.0,2.2+3.6*u),.55+.25*u),(X-.05*u,y*.6-1.,1.25+.12*u),lp((30,),(34,),u)[0],f=4.,focus=5.); FX['white']=ez(t,4.15,4.95)
    return up
if __name__=='__main__':
    n=int(sys.argv[1]); w,h,spp=map(int,sys.argv[2:5]); od=sys.argv[5]; fr=sys.argv[6] if len(sys.argv)>6 else '0:%d:1'%(DUR[n]*FPS); fr=range(*map(int,fr.split(':'))) if ':' in fr else [int(x) for x in fr.split(',')]
    t0=time.time(); s=reset(w,h,spp); s.cycles.transparent_max_bounces=48; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3; os.makedirs(od,exist_ok=True); FX.update(st=0.); up=globals()['s%d'%n](s); print('siap',round(time.time()-t0,1),flush=True)
    for f in fr:
        o=f'{od}/{n}_{f:04d}.png'
        if os.path.exists(o) and ':' in (sys.argv[6] if len(sys.argv)>6 else ':'): continue
        t1=time.time(); up(f/FPS); t2=time.time(); go(s,o); [bpy.data.images.remove(i) for i in list(bpy.data.images) if i.name.startswith('o')]
        if FX.get('white'): im=Image.open(o).convert('RGB'); Image.blend(im,Image.new('RGB',im.size,(246,247,248)),FX['white']).save(o)
        print('f',f,'susun',round(t2-t1,1),'total',round(time.time()-t1,1),flush=True)
