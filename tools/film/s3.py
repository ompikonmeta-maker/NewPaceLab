from street import *
w,h,spp,out=args(); s=reset(w,h,spp,exp=1.05); s.cycles.volume_bounces=0
town(4,900,facade(1.,lit=.36,e=2.6),skip=lambda x,y,H,r:(np.abs(x-15)<26)&(np.abs(y)<600)&(H<25))
quad(-400,400,-900,400,-.02,mat('gnd',Base__Color=(.035,.036,.038,1),Roughness=.8)); quad(-7.5,7.5,-600,90,0,asphalt(1.,pud=(-.6,1.3,2.6,2.7))); quad(21.5,37,-600,90,0,bpy.data.materials['asphalt'])
wk=mat('walk',Base__Color=(.13,.128,.122,1),Roughness=.45); cb=mat('curb',Base__Color=(.30,.295,.28,1),Roughness=.5); box(-14,-7.5,-600,90,-.1,.16,wk); box(-7.7,-7.45,-600,90,-.1,.17,cb,bev=.02); box(7.45,7.7,-600,90,-.1,.17,cb,bev=.02); box(7.7,21.3,-600,90,-.1,.13,mat('med',Base__Color=(.025,.035,.016,1),Roughness=.9)); box(21.3,21.5,-600,90,-.1,.17,cb)
trees([(-12.5,-34-24*i) for i in range(9)]+[(12.5,-26-22*i) for i in range(10)]+[(17.5,-37-22*i) for i in range(10)],seed=5,ht=6.8,cr=2.6)
lamps([(-8.6,2-30*i) for i in range(8)]+[(9.0,-12-30*i) for i in range(8)],power=2600,real=99)
a=make('taofik',.985,head=(3,0)); b=make('reza',.60,head=(-4,0)); a.root.location=(-.75,0,0); b.root.location=(1.0,-.9,0)
gl=mat('drop',Base__Color=(1,1,1,1),Roughness=.0,Transmission__Weight=1.,IOR=1.33); 
f=a.skin(a.V[:13380])[:,:]; f[:,2]+=a.dz; i=np.argmin(f[:,2]); drops((f[i,0]-.75,f[i,1]-.05,.01),240,2,gl)
world((.010,.017,.034),(.075,.078,.092),1.); light('SUN',.10,(.55,.68,1.),d=(.3,-.5,-.8),size=.3).visible_glossy=False
light('AREA',120,(1,.76,.50),(-3.8,-4.5,3.6),d=(.7,.85,-.45),size=1.2); light('AREA',70,(1,.84,.66),(-4.2,4.6,3.0),d=(.72,-.72,-.32),size=1.6); light('AREA',38,(.60,.76,1),(4.6,3.2,2.6),d=(-.8,-.55,-.30),size=2.4)
fogify(.0040,60.,(.050,.054,.066),skip=('drop','lampe'))
cam((-1.75,5.3,.30),(.25,-1.4,.72),33,f=2.0,focus=5.4); bloom(s,.9,.42)
go(s,out)
