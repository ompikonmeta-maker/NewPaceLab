import os
W=os.environ.get('FILM_KERJA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'_kerja'))+'/'
import bpy,numpy as np,math,sys,time
from mathutils import Vector,Matrix
S=W
def reset(w,h,spp,view='ACES 2.0',exp=0,look=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'
    c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.volume_bounces=0; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.threads_mode='AUTO'; s.render.use_persistent_data=True
    vs=s.view_settings; opts=[i.identifier for i in vs.bl_rna.properties['view_transform'].enum_items]
    try: vs.view_transform=view
    except Exception as e: print('VIEW?',e)
    vs.exposure=exp; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; return s
class N:
    """tiny node helper: n('ShaderNodeX', input=value|socket, _prop=value) -> node"""
    def __init__(s,tree): s.t=tree; tree.nodes.clear()
    def __call__(s,k,_i={},**kw):
        n=s.t.nodes.new(k)
        for a,v in kw.items():
            if a[0]=='_': setattr(n,a[1:],v)
        for a,v in list(_i.items())+[(a.replace('__',' '),v) for a,v in kw.items() if a[0]!='_']:
            q=n.inputs[a]
            if hasattr(v,'links') or isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,q)
            elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],q)
            else: q.default_value=v
        return n
    def m(s,op,a,b=0,c=0,clamp=False):
        n=s.t.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for q,v in zip(n.inputs,(a,b,c)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,q)
            elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],q)
            else: q.default_value=v
        return n.outputs[0]
    def mix(s,f,a,b):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'
        for q,v in ((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,q)
            else: q.default_value=v if not isinstance(v,tuple) or len(v)==4 else (*v,1)
        return n.outputs[2]
    def step(s,x,a,b): # smoothstep a..b -> 0..1
        n=s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'
        s.t.links.new(x,n.inputs[0]) ; n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
def hexc(h): 
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)
def mat(name,fn=None,**p):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=N(m.node_tree); o=n('ShaderNodeOutputMaterial'); b=n('ShaderNodeBsdfPrincipled')
    for k,v in p.items():
        k=k.replace('__',' '); b.inputs[k].default_value=hexc(v) if isinstance(v,str) else v
    n.t.links.new(b.outputs[0],o.inputs[0]); 
    if fn: fn(n,b,o)
    return m
def link(n,a,b): n.t.links.new(a if isinstance(a,bpy.types.NodeSocket) else a.outputs[0],b)
def mesh(name,V,F,m=None,uv=None,attr={},smooth=False,mats=None,mi=None):
    """V (n,3); F (k,3|4) or list of such arrays; uv per-corner; attr per-face float"""
    Fs=F if isinstance(F,list) else [F]; me=bpy.data.meshes.new(name); V=np.asarray(V,'f4')
    lv=np.concatenate([f.ravel() for f in Fs]).astype('i4'); sz=np.concatenate([np.full(len(f),f.shape[1]) for f in Fs]); st=np.r_[0,np.cumsum(sz)[:-1]].astype('i4')
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index',lv); me.polygons.add(len(sz)); me.polygons.foreach_set('loop_start',st)
    if mi is not None: me.polygons.foreach_set('material_index',mi.astype('i4'))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.uv.foreach_set('vector',np.asarray(uv,'f4').ravel())
    for k,a in attr.items(): q=me.attributes.new(k,'FLOAT','FACE'); q.data.foreach_set('value',np.asarray(a,'f4'))
    me.update(calc_edges=True); 
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for q in (mats or ([m] if m else [])): me.materials.append(q)
    return o
_c={}
def city():
    if not _c: _c.update(np.load(S+'city.npz',allow_pickle=False))
    return _c
def buildings(mask,m,grow=None,zs=1.,floor=3.8,win=3.2,off=(0,0),name='bld'):
    c=city(); fm=mask[c['own'][c['F'][:,0]]]; F=c['F'][fm]; u,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3).astype('i4'); P=c['V'][u]-np.array(off,'f4'); o=c['own'][u]
    H=c['H']*zs; B=c['B']*zs
    if grow is not None: H=B+(H-B)*grow
    a,b,d=P[F[:,0]],P[F[:,1]],P[F[:,2]]; sg=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0]); F[sg<0]=F[sg<0][:,::-1]; n=len(P)
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]).astype('i8'); k=e[:,0]*n+e[:,1]; rk=e[:,1]*n+e[:,0]; e=e[~np.isin(k,rk)]
    top=np.c_[P,H[o]]; bot=np.c_[P,B[o]]; V=np.vstack([top,bot]); Q=np.c_[e[:,0]+n,e[:,1]+n,e[:,1],e[:,0]]
    L=np.linalg.norm(P[e[:,1]]-P[e[:,0]],axis=1); nw=np.maximum(1,np.round(L/win)); eo=o[e[:,0]]; z0=B[eo]/floor/zs; z1=z0+(H-B)[eo]/zs/floor
    wu=np.stack([np.c_[0*nw,z0],np.c_[nw,z0],np.c_[nw,z1],np.c_[0*nw,z1]],1).reshape(-1,2); ru=P[F.ravel()]*.1
    r=np.random.default_rng(3).random(len(c['H'])); fo=o[F[:,0]]
    return mesh(name,V,[F,Q],m,uv=np.vstack([ru,wu]),attr=dict(rnd=np.r_[r[fo],r[eo]],wall=np.r_[np.zeros(len(F)),np.ones(len(Q))],hgt=np.r_[c['H'][fo],c['H'][eo]],edge=np.r_[np.zeros(len(F)),np.arange(len(Q))%997]))
def ribbon(P,w,z,m,h=0,name='rb'):
    P=np.asarray(P,float); k=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>.5]; P=P[k]
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co',np.c_[P,np.full(len(P),z),np.ones(len(P))].ravel()); cu.bevel_depth=w/2; cu.bevel_resolution=3
    o=bpy.data.objects.new(name,cu); o.scale=(1,1,h if h else .3); o.location.z=z*(1-(h if h else .3)); cu.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def cam(loc,look,lens,f=0,focus=None,roll=0,clip=60000):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=clip; c.clip_start=.02; o=bpy.data.objects.new('c',c); o.location=loc
    q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion()
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus or (Vector(look)-Vector(loc)).length
    return o
def light(kind,e,col=(1,1,1),loc=(0,0,0),d=None,size=.1,**k):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col[:3]
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); o.location=loc
    if d is not None: o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat('-Z','Y')
    o.visible_glossy=(kind!='AREA'); bpy.context.scene.collection.objects.link(o); return o
def sundir(az,al): a,b=math.radians(az),math.radians(al); return Vector((-math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),-math.sin(b)))
FX=_post={}
def bloom(s,th=1.,st=.25,size=.02,vig=.25,grain=.012): _post.update(th=th,st=st,size=size,vig=vig,grain=grain)
def go(s,out):
    from scipy.ndimage import gaussian_filter as G
    f=S+'_'+out.split('/')[-1][:-4]+'.exr'; r=s.render; r.filepath=f; s.view_layers[0].use_pass_z=True; r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else 'IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; t=time.time(); bpy.ops.render.render(write_still=True); print('render',out,round(time.time()-t),'s',flush=True); post(s,f,out)
def GB(a,s):
    """wide gaussian on a reduced grid (same result, much faster)"""
    from scipy.ndimage import gaussian_filter as G
    f=max(1,int(s/4)); h,w=a.shape
    if f==1: return G(a,s,mode='constant')
    P=int(np.ceil(s*3/f))*f; H=-(-(h+P)//f)*f; W=-(-(w+P)//f)*f; q=np.zeros((H,W),'f4'); q[:h,:w]=a; q=q.reshape(H//f,f,W//f,f).mean((1,3)); q=G(q,np.sqrt(max((s/f)**2-1/12-1/6,.1)),mode='constant')
    y=(np.arange(h)+.5)/f-.5; x=(np.arange(w)+.5)/f-.5; y0=np.clip(np.floor(y).astype(int),0,q.shape[0]-2); x0=np.clip(np.floor(x).astype(int),0,q.shape[1]-2); u=(y-y0)[:,None]; v=(x-x0)[None]
    r=q[y0]*(1-u)+q[y0+1]*u; return r[:,x0]*(1-v)+r[:,x0+1]*v
def post(s,f,out):
    from scipy.ndimage import gaussian_filter as G
    import OpenEXR
    C={}; [C.update(q.channels) for q in OpenEXR.File(f,separate_channels=True).parts]; k=lambda e:next(q for q in C if q.endswith(e)); c=np.stack([C[k('Combined.'+q)].pixels for q in 'RGB'],-1).astype('f4'); zk=[q for q in C if 'Depth' in q][0]; Z=C[zk].pixels.astype('f4'); h,w=c.shape[:2]; p=_post; c=np.nan_to_num(c)
    if p.get('fog'):
        d,col,hf,mx=p['fog']; cm=s.camera; f_=cm.data.lens/36*w; y,x=np.mgrid[0:h,0:w]; vx=(x-w/2)/f_; vy=-(y-h/2)/f_; R=np.array(cm.matrix_world.to_3x3()); rz=R[2,0]*vx+R[2,1]*vy-R[2,2]; ln=np.sqrt(1+vx*vx+vy*vy); Z=np.minimum(Z,mx); dist=Z*ln; dz=rz*Z; z0=max(cm.matrix_world.translation.z,0); 
        q=dz/hf; q=np.where(np.abs(q)<1e-3,1e-3,q); od=d*dist*np.exp(-z0/hf)*(1-np.exp(-q))/q; T=np.exp(-np.maximum(od,0))[...,None]; F=np.array(col[0])*np.ones_like(c)
        if len(col)>1: # sun-side tint: (colour, direction, power)
            D3=np.stack([R[i,0]*vx+R[i,1]*vy-R[i,2] for i in range(3)],-1)/ln[...,None]; g=np.clip(D3@np.array(col[2]),0,1)[...,None]**col[3]; F=F+np.array(col[1])*g
        c=c*T+F*(1-T)
    if p.get('st'):
        l=c.max(-1,keepdims=True); b=np.minimum(c*np.clip((l-p['th'])/np.maximum(l,1e-6),0,1),40); acc=0
        for k,wt in((.25,.40),(1.,.30),(3.,.20),(8.,.10)): acc=acc+wt*np.stack([GB(b[...,q],p['size']*w*k) for q in range(3)],-1)
        c=c+p['st']*acc
    if p.get('vig'): y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; c=c*(1-p['vig']*np.clip((x**2+y**2*.7)/1.7,0,1)**1.4)[...,None]
    if p.get('grain'): g=G(np.random.default_rng(1).normal(size=(h,w)),.6); c=c*(1+p['grain']*2.2*g[...,None])
    a=np.ones((h,w,4),'f4'); a[...,:3]=c[::-1]; o=bpy.data.images.new('o',w,h,float_buffer=True); s.render.image_settings.media_type='IMAGE'; o.pixels.foreach_set(a.ravel()); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='8'; s.render.image_settings.color_mode='RGB'; o.save_render(out,scene=s)
def args(): 
    a=sys.argv; return int(a[1]),int(a[2]),int(a[3]),a[4]
def lathe(prof,seg,m,loc=(0,0,0),sx=1,sy=1,smooth=True,name='lathe',rot=0):
    P=np.array(prof,float); a=np.arange(seg)/seg*2*np.pi+rot; V=np.stack([np.outer(np.cos(a),P[:,0])*sx+loc[0],np.outer(np.sin(a),P[:,0])*sy+loc[1],np.tile(P[:,1]+loc[2],(seg,1))],-1).reshape(-1,3); n=len(P)
    i,j=np.meshgrid(np.arange(seg),np.arange(n-1),indexing='ij'); i,j=i.ravel(),j.ravel(); k=(i+1)%seg
    return mesh(name,V,np.c_[i*n+j,k*n+j,k*n+j+1,i*n+j+1],m,smooth=smooth)
def monas(x,y,s,stone,gold,hs=1.):
    # real proportions: 45 m square cup at 17 m, shaft to 115 m, platform 11 m, flame to 132 m
    r2=math.sqrt(2)
    lathe([(4.5*r2,0),(4.6*r2,3),(5.5*r2,8),(8*r2,12),(14*r2,15),(22.5*r2,17),(22.5*r2,18.6),(4.6*r2,18.6),(3.9*r2,24),(3.*r2,45),(2.2*r2,80),(1.75*r2,112),(2.1*r2,114),(5.4*r2,115.6),(5.4*r2,117.6),(.1,117.6)],4,stone,(x,y,0),smooth=False,rot=math.pi/4,name='monas').scale=(s,s,s*hs)
    o=bpy.context.scene.collection.objects['monas']; 
    f=lathe([(.1,117.6),(2.4,118),(3.4,120.5),(3.0,123.5),(1.7,127),(.7,130),(.05,132)],24,gold,(0,0,0),name='flame')
    for q in f.data.vertices: k=max(0,(q.co.z-120)/12); q.co.x+=1.6*math.sin(k*3)*k; q.co.x*=1+.18*math.sin(6*math.atan2(q.co.y,q.co.x+1e-6)+k*3)
    for q,ob in((0,o),(1,f)):
        if q==0:
            for v in ob.data.vertices: v.co.x-=x; v.co.y-=y
        ob.location=(x,y,0); ob.scale=(s,s,s*hs)
    return o,f
def gbk(x,y,s,wall,roof,field):
    a,b=151,130; k=lambda p:[(q*s,z*s) for q,z in p]
    lathe(k([(150,0),(156,14),(158,30),(152,31),(150,16),(120,12),(88,2)]),96,wall,(x,y,1),sy=.86,name='gbk'); lathe(k([(162,33),(150,41),(120,40),(92,35),(92,34),(120,37.5),(150,38),(162,33)]),96,roof,(x,y,1),sy=.86,name='gbkroof'); lathe(k([(88,2.2),(.1,2.2)]),48,field,(x,y,1),sy=.8,name='gbkf')
