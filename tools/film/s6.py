from street import *
w,h,spp,out=args(); s=reset(w,h,spp,exp=.22); s.cycles.transparent_max_bounces=8
ob=town(17.5,2600,facade(.55,lit=.12,e=2.0),skip=lambda x,y,H,r:(np.abs(x-10)<27)&(H<25))
bpy.data.objects['bld'].visible_shadow=False
quad(-400,400,-900,900,-.02,mat('gnd',Base__Color=(.05,.05,.05,1),Roughness=.8)); quad(-7.5,7.5,-300,300,0,asphalt(0.)); quad(13,28,-300,300,0,bpy.data.materials['asphalt']); box(7.5,13,-300,300,-.1,.16,mat('med',Base__Color=(.05,.07,.03,1),Roughness=.9)); box(28,34,-300,300,-.1,.16,mat('walk',Base__Color=(.2,.19,.18,1),Roughness=.7))
trees([(10.2,-40),(10.2,-20),(10.2,31),(31,-34),(31,-14),(31,42),(33,60)],seed=9,ht=7,cr=2.8)
a=make('taofik',.80,head=(6,0)); b=make('reza',.22,head=(10,-1)); a.root.location=(0,.36,0); b.root.location=(.62,-.10,0); a.root.rotation_euler[2]=b.root.rotation_euler[2]=math.radians(13)
SA=math.radians(67); sd=np.array([math.sin(SA)*math.cos(math.radians(5.5)),math.cos(SA)*math.cos(math.radians(5.5)),math.sin(math.radians(5.5))])
light('SUN',42,(1,.60,.31),d=-sd,size=math.radians(1.2))
n=N(s.world.node_tree); g=n('ShaderNodeSeparateXYZ',Vector=n('ShaderNodeTexCoord').outputs['Generated']); dp=n('ShaderNodeVectorMath',{0:n('ShaderNodeTexCoord').outputs['Generated'],1:tuple(sd)},_operation='DOT_PRODUCT').outputs['Value']; z=n.m('MAXIMUM',g.outputs['Z'],0.)
c=n.mix(n.step(z,.0,.20),(.46,.34,.27),(.15,.21,.31)); glow=n.m('POWER',n.m('MAXIMUM',dp,0.),70.); c=n.mix(n.m('MULTIPLY',glow,.95,clamp=True),c,(1.7,.92,.42)); n.t.links.new(n('ShaderNodeBackground',Color=c,Strength=.95).outputs[0],n('ShaderNodeOutputWorld').inputs[0])
light('AREA',52,(.72,.84,1),(-3.6,2.6,2.6),d=(.78,-.52,-.34),size=2.6); light('AREA',14,(1,.86,.7),(-2.2,-2.4,1.2),d=(.6,.6,.1),size=1.8)
for q in('gnd','asphalt','med','walk'):
    bpy.data.materials[q].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.0
fogify(.0011,55.,(.27,.245,.25),(1.25,.66,.30),sd,60.)
bpy.ops.mesh.primitive_circle_add(vertices=64,radius=22,fill_type='NGON',location=tuple(sd*2400)); q=bpy.context.object; q.rotation_mode='QUATERNION'; q.rotation_quaternion=Vector(-sd).to_track_quat('Z','Y'); q.data.materials.append(mat('sund',Emission__Color=(1,.62,.28,1),Emission__Strength=26.)); q.visible_diffuse=q.visible_glossy=q.visible_shadow=False
za=a.eye[2]+a.dz; th=math.radians(68.5); d=np.array([math.sin(th),math.cos(th),0]); T=np.array([.30,.17,za-.008]); C_=T-d*4.4; C_[2]=za-.221
cam(tuple(C_),tuple(T),132,f=2.4,focus=4.3); bloom(s,1.1,.34,vig=.22)
go(s,out)
