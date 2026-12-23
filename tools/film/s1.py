from street import *
w,h,spp,out=args(); s=reset(w,h,spp,exp=.78); c=city(); L=np.load(S+'land.npz'); R=c['route']
def fib(col,rough=.92,k=.10,cre=0):
    def f(n,b,o):
        p=n('ShaderNodeNewGeometry').outputs['Position']; a=n('ShaderNodeTexNoise',Vector=p,Scale=.03,Detail=7.,Roughness=.75); g=n('ShaderNodeTexNoise',Vector=p,Scale=.0008,Detail=3.); q=hexc(col)
        c=n.mix(n.step(g.outputs[0],.35,.65),tuple(x*.94 for x in q[:3]),tuple(min(1,x*1.03) for x in q[:3])); link(n,n.mix(n.m('MULTIPLY',n.step(a.outputs[0],.45,.8),k),c,(.35,.32,.27)),b.inputs['Base Color'])
        x=n('ShaderNodeSeparateXYZ',Vector=p); h=n.m('MULTIPLY',a.outputs[0],.5)
        for ax,sp,of in(('X',2600.,1500.),('Y',2600.,200.)):
            d=n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',n.m('ADD',x.outputs[ax],of+52000.),sp)),.5)); h=n.m('ADD',h,n.m('MULTIPLY',n.step(d,0.,.012),9.))
        link(n,n('ShaderNodeBump',Height=h,Strength=.6,Distance=3.),b.inputs['Normal'])
    return mat(col,f,Roughness=rough)
z=lambda k,zz:(np.c_[L[k+'V'],np.full(len(L[k+'V']),zz)],L[k+'F'])
mesh('paper',[[-3e4,-3e4,0],[3e4,-3e4,0],[3e4,3e4,0],[-3e4,3e4,0]],np.array([[0,1,2,3]]),fib('#e6dcc8'))
mesh('green',*z('green',.8),fib('#c2c7a8')); mesh('minor',*z('minor',1.1),fib('#f6f2e8',k=.05)); mesh('water',*z('water',1.4),fib('#93aab4',.6)); mesh('major',*z('major',2.),fib('#fdfaf2',k=.04))
c['B'][:]=0; cy=c['cen'][:,1]; cx=c['cen'][:,0]; r=np.random.default_rng(1).random(len(cy)); r2=np.random.default_rng(2).random(len(cy))
g=np.clip((cy+1650-300*np.sin(cx/1100.)+700*(r-.5))/1700.,0,1); g=g*g*(3-2*g); g=np.maximum(g,.004)
near=(cx>-5000)&(cx<9000)&(cy>-9000)&(cy<8500); mo=(np.hypot(cx-1236,cy-4323)<45); st=(np.hypot(cx+1483,cy+449)<60)&(c['area']>20000); near&=~mo&~st
def fac(n,b,o):
    r=n('ShaderNodeAttribute',_attribute_name='rnd').outputs['Fac']; wl=n('ShaderNodeAttribute',_attribute_name='wall').outputs['Fac']; x=n('ShaderNodeSeparateXYZ',Vector=n('ShaderNodeUVMap').outputs[0]); H=n('ShaderNodeAttribute',_attribute_name='hgt').outputs['Fac']; gr=n('ShaderNodeAttribute',_attribute_name='gr').outputs['Fac']
    solid=n.mix(r,hexc('#e6e0d4'),hexc('#fbf9f3')); base=n.mix(n.step(gr,.02,.35),n.mix(r,hexc('#b3a489'),hexc('#c4b69c')),solid); fl=n.step(n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',x.outputs['Y']),.5)),.18,.30)
    k=n.m('MULTIPLY',n.m('SUBTRACT',1.,fl),n.m('MULTIPLY',wl,n.step(H,14.,26.))); link(n,n.mix(n.m('MULTIPLY',k,.62),base,hexc('#5d666e')),b.inputs['Base Color'])
ob=buildings(near,mat('bld',fac,Roughness=.6),grow=g,zs=1.5)
fm=near[c['own'][c['F'][:,0]]]; fo=c['own'][c['F'][:,0]][fm]; n=len(ob.data.polygons); H=np.empty(n,'f4'); ob.data.attributes['rnd'].data.foreach_get('value',H)
rr=np.random.default_rng(3).random(len(cy)).astype('f4'); od=np.argsort(rr); G=g[od[np.clip(np.searchsorted(rr[od],H),0,len(od)-1)]]; q=ob.data.attributes.new('gr','FLOAT','FACE'); q.data.foreach_set('value',G.astype('f4'))
stone=mat('st',Base__Color='#fbf9f3',Roughness=.45); gold=mat('go',Base__Color='#d9a24a',Metallic=1.,Roughness=.25)
monas(1236,4323,2.2,stone,gold); gbk(-1483,-449,1.15,stone,mat('rf',Base__Color='#f3f0e8',Roughness=.4),mat('fd',Base__Color='#a9b48b',Roughness=.8))
ribbon(R,44,17,mat('route',Base__Color='#101318',Roughness=.6),h=.4)
for p,col,dx in((R[0],'#1560c8',0),(R[-1],'#ee8436',0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=80,depth=50,location=(p[0],p[1],75),vertices=96); o=bpy.context.object; o.data.materials.append(mat(col,Base__Color=col,Roughness=.28)); m=o.modifiers.new('b','BEVEL'); m.width=16; m.segments=5; bpy.ops.object.shade_smooth()
def wl(n):
    lp=n('ShaderNodeLightPath').outputs['Is Camera Ray']; a=n('ShaderNodeBackground',Color=(.62,.74,.92,1),Strength=.30); b=n('ShaderNodeBackground',Color=hexc('#d8cfbf'),Strength=1.); m=n('ShaderNodeMixShader',{0:lp,1:a,2:b}); n.t.links.new(m.outputs[0],n('ShaderNodeOutputWorld').inputs[0])
wl(N(s.world.node_tree)); light('SUN',5.6,(1,.85,.64),d=sundir(62,25),size=math.radians(2.5))
V=dict(a=((-3150,-5450,2550),(330,350,0),40,(-300,-400,0)),b=((-4600,-3900,2100),(500,900,0),40,(-300,200,0)))[sys.argv[5] if len(sys.argv)>5 else 'a']
fogify(1/14500,9e4,hexc('#d8cfbf')[:3],po=4.)
c0=cam(V[0],V[1],V[2],f=0); c0.data.dof.use_dof=True; c0.data.dof.aperture_fstop=.00042; c0.data.dof.focus_distance=(Vector(V[3])-Vector(V[0])).length
FX.update(st=0.,vig=.20,grain=.006)
go(s,out)
