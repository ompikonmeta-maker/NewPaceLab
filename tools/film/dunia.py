"""Key frames for the idea "the dashboard timeline is the road". python dunia.py MODE W H SPP OUT"""
from street import *
from plasma import *
import json
T=json.load(open(S+'tl.json')); WK=14.; NOW=27; HX=.27

def font(k): p='/usr/share/fonts/opentype/inter/Inter-%s.otf'%k; return next((f for f in bpy.data.fonts if f.filepath==p),None) or bpy.data.fonts.load(p)
def text(s,loc,size,m,rot=(math.pi/2,0,0),al='CENTER',k='SemiBold',ex=.0):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=font(k); c.size=size; c.align_x=al; c.align_y='CENTER'; c.extrude=ex; o=bpy.data.objects.new('teks',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
def glas(nm,col,a,e=0.):
    def f(n,b,o): pass
    m=mat(nm,Base__Color=(*col,1),Roughness=.25,Alpha=a,Emission__Color=(*col,1),Emission__Strength=e); return m
BL,OR=(.018,.155,.62),(.80,.155,.03)
def rows():
    out=[]
    for i,a in enumerate(T['all']):
        P={p['ms']:p['km'] for p in a['plan']}; K={w['ms']:w['km'] for w in a['weeks']}; out.append([(ms,P.get(ms) or 0,K.get(ms) or 0) for ms in range(7,52)])
    return out
def towers(night,ty=0.,hx=HX,x0=7.4,w=4.,ln=4.4,flat=False):
    for sg,R_,col,nm in((-1,rows()[0],BL,'t'),(1,rows()[1],OR,'r')):
        def done(n,b,o,col=col): # floor lines so a tower reads as a building, windows lit at night
            p=n('ShaderNodeNewGeometry').outputs['Position']; g=n('ShaderNodeSeparateXYZ',Vector=p); fl=n.m('FRACT',n.m('DIVIDE',g.outputs['Z'],hx*10)); l=n.m('LESS_THAN',fl,.05); link(n,n.mix(l,col,tuple(min(1,c*.35+.55) for c in col)),b.inputs['Base Color'])
            if night: link(n,n.mix(l,tuple(c*.55 for c in col),(1,1,1)),b.inputs['Emission Color']); link(n,n.m('ADD',.30,n.m('MULTIPLY',l,1.1)),b.inputs['Emission Strength'])
        md=mat('jadi'+nm,done,Base__Color=(*col,1),Roughness=.35); mg=glas('rencana'+nm,tuple(.5*c+.5*(.25 if night else .9) for c in col),.20 if night else .30,.25 if night else 0.); me=mat('garis'+nm,Base__Color=(*col,1),Emission__Color=(*col,1),Emission__Strength=1.6 if night else .2)
        for ms,p,k in R_:
            y=(ms-NOW)*WK+ty; a,b=sorted((sg*x0,sg*(x0+w))); hk=k*hx if ms<=NOW else 0; hp=p*hx
            if hk>.1: box(a,b,y-ln/2,y+ln/2,0,hk,md)
            if hp>hk+.3:
                box(a,b,y-ln/2,y+ln/2,hk+.02,hp,mg); r=.035
                for X in(a,b):
                    for Y in(y-ln/2,y+ln/2): box(X-r,X+r,Y-r,Y+r,hk,hp,me)
                for Z in(hp,): [box(a,b,Y-r,Y+r,Z-r,Z+r,me) for Y in(y-ln/2,y+ln/2)]; [box(X-r,X+r,y-ln/2,y+ln/2,Z-r,Z+r,me) for X in(a,b)]
def gate(ms,nm,sub,mt,mp,hh=9.5): # phase gate before week ms
    y=(ms-NOW-.5)*WK
    for q in(-1,1): box(q*6.1-.16,q*6.1+.16,y-.16,y+.16,0,hh,mp)
    box(-6.26,6.26,y-.16,y+.16,hh-1.9,hh,mp); text(nm,(0,y-.2,hh-.78),1.15,mt,k='Bold'); text(sub,(0,y-.2,hh-1.52),.46,mt)
if __name__=='__main__':
    md=sys.argv[1]; w,h,spp=map(int,sys.argv[2:5]); out=sys.argv[5]; s=reset(w,h,spp,exp=.75 if md=='halaman' else .6); s.cycles.transparent_max_bounces=64; COL['reza']='#f0803a'
    if md in('jalan','lampu','sesi'):
        tw=mat('tw',Base__Color=(.9,.9,.88,1),Emission__Color=(1,.97,.9,1),Emission__Strength=1.5); ps=mat('tiang2',Base__Color=(.05,.055,.065,1),Roughness=.4); gr=mat('gnd',Base__Color=(.045,.05,.06,1),Roughness=.6); quad(-400,400,-600,900,-.02,gr); quad(-6.2,6.2,-600,900,0,asphalt(.75,pud=(0,-2,5,9)))
        towers(True); PH=T['ph']
        for p in PH[1:]: gate(p['a'],p['name'],'minggu %d – %d'%(p['a'],p['b']),tw,ps)
        for ms in range(7,52): text(str(ms),(-5.3,(ms-NOW)*WK,.02),.95,tw,rot=(0,0,0)); quad(-6.1,6.1,(ms-NOW-.5)*WK-.04,(ms-NOW-.5)*WK+.04,.012,mat('gw',Base__Color=(.4,.42,.45,1),Roughness=.6))
        sd=nzv((.35,1.,.10)); world((.05,.08,.15),(.34,.30,.30),.9); skyglow=None; light('SUN',1.1,(1,.72,.48),d=-sd,size=math.radians(4)).visible_glossy=False; light('SUN',.5,(.6,.75,1.),d=(.3,.7,-.7),size=.8).visible_glossy=False
        if md=='jalan':
            a=Run('taofik',straight(-1.1,-20),lambda t:20.,off=.30-20/STRIDE,L=2.4,e=.7,glow=40.).update(0); b=Run('reza',straight(1.2,-20.4),lambda t:20.,off=.86-20/STRIDE,L=2.4,e=.7,glow=40.).update(0)
            quad(-6.1,6.1,.95,1.25,.02,mat('ini',Base__Color=(1,1,1,1),Emission__Color=(1,1,1,1),Emission__Strength=1.6)); text('Hari ini',(4.2,1.95,.02),.8,tw,rot=(0,0,0),k='Bold')
            fogify(.0042,60.,(.20,.21,.25),(.95,.60,.38),sd,8.,skip=('plasmataofik','plasmareza','tw')); [text(t,(q*9.4,-2.3,z),h,tw,k=k) for q,V in((-1,('7,4','dari 44 km')),(1,('6,4','dari 44 km'))) for t,z,h,k in((V[0],4.6,1.7,'Bold'),(V[1],3.35,.62,'SemiBold'))]; cam((-.9,-21.5,6.3),(.0,8,3.2),29,0); bloom(s,1.1,.4)
        elif md=='sesi':
            a=Run('taofik',straight(-1.5,-20),lambda t:20.,off=.285-20/STRIDE,L=3.4,e=1.,glow=30.).update(0); b=Run('reza',straight(1.3,-17.5),lambda t:20.,off=.89-20/STRIDE,L=3.0,e=1.,glow=30.).update(0); R3=(math.pi/2,0,-math.pi/2)
            light('AREA',120,(1,.80,.58),(-5.2,-2.5,3.4),d=(.7,.55,-.4),size=1.6).visible_glossy=False
            for x,y0,V in((-1.5,-.35,('7:14 /km','148 bpm','165 spm')),(1.3,2.15,('8:23 /km','151 bpm','169 spm'))):
                for j,t in enumerate(V): text(t,(x-.05,y0-.1,1.98+(2-j)*.25+(x>0)*.10),.22+(x>0)*.05,tw,rot=R3,al='LEFT',k='Bold' if j==0 else 'SemiBold')
            fogify(.0042,60.,(.20,.21,.25),(.95,.60,.38),sd,8.,skip=('plasmataofik','plasmareza','tw')); cam((-7.4,1.5,1.15),(.2,.35,1.36),29,0); bloom(s,1.1,.4)
        else:
            y=9.
            a=Run('taofik',straight(-1.7,-20),lambda t:20.,off=.05-20/STRIDE,L=3.,e=1.,glow=30.).update(0); b=Run('reza',straight(1.7,-20.3),lambda t:20.,off=.62-20/STRIDE,L=3.,e=1.,glow=30.).update(0)
            pn=mat('papan',Base__Color=(.018,.022,.03,1),Roughness=.35)
            for q,who,lv,V in((-1,'Taofik','Hijau',('HRV 60','Tidur 6:02','Body Battery 61')),(1,'Reza','Kuning',('HRV 45','Tidur 6:15','Body Battery 47'))):
                cx=q*3.05; box(cx-2.75,cx+2.75,y-.1,y+.1,3.5,6.6,pn); box(q*6.0-.12,q*6.0+.12,y-.1,y+.12,0,6.6,ps); text(who,(cx-1.25,y-.14,6.0),.8,tw,al='LEFT',k='Bold')
                for j,t in enumerate(V): text(t,(cx-1.25,y-.14,5.2-.62*j),.56,mat('am',Emission__Color=(1,.62,.16,1),Emission__Strength=2.2) if q>0 and j==2 else tw,al='LEFT')
                for j,(c,on) in enumerate((((.9,.05,.03),0),((1,.55,.06),q>0),((.08,.85,.22),q<0))):
                    bpy.ops.mesh.primitive_uv_sphere_add(radius=.36,location=(cx-2.05,y-.12,5.98-.93*j)); o=bpy.context.object; o.scale.y=.35; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('lamp%d%d'%(q,j),Base__Color=(*[x*.12 for x in c],1),Emission__Color=(*c,1),Emission__Strength=7. if on else .02,Roughness=.3))
                    if on: light('POINT',160,c,(cx-2.05,y-1.2,5.98-.93*j),size=.4).visible_glossy=False
            fogify(.0042,60.,(.20,.21,.25),(.95,.60,.38),sd,8.,skip=('plasmataofik','plasmareza','tw','lamp','am')); cam((-.5,-7.2,1.1),(.0,9,3.3),30,0); bloom(s,1.1,.42)
    else: # 'halaman': the real dashboard page as ground, its bars standing up
        im=bpy.data.images.load(S+'d2.png'); PW=40.; PH_=PW*9/16; sc=PW/1400; X=lambda px:px*sc-PW/2; Y=lambda py:PH_/2-py*sc
        def pg(n,b,o): t=n('ShaderNodeTexImage'); t.node.image=im if hasattr(t,'node') else im; link(n,t.outputs[0],b.inputs['Base Color'])
        m=bpy.data.materials.new('hal'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=im; nt.links.new(tx.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6
        V=np.array([(-PW/2,-PH_/2,0),(PW/2,-PH_/2,0),(PW/2,PH_/2,0),(-PW/2,PH_/2,0)],float); o=mesh('hal',V,np.array([[0,1,2,3]]),m); uv=o.data.uv_layers.new(name='u'); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]
        quad(-300,300,-300,300,-.05,mat('meja',Base__Color=(.80,.80,.78,1),Roughness=.8))
        x0,x1,yb=130,1270,383; ww=(x1-x0)/51
        for sg,R_,col,nm in((0,rows()[0],BL,'t'),(1,rows()[1],OR,'r')):
            ms_=mat('p'+nm,Base__Color=(*col,1),Roughness=.35); mf=mat('f'+nm,Base__Color=(*[.45*c+.55*.85 for c in col],1),Roughness=.4,Alpha=.45)
            for k,p,q in R_: a=X(x0+(k-1)*ww+4.5+sg*7.2); box(a,a+6.2*sc,Y(yb),Y(yb-9),0,p*.046,ms_ if k<=NOW else mf)
        for who,x,ph in(('reza',651,.55),('taofik',693,.05)): # the page's own runners, now standing on the progress bar
            r=Run(who,(lambda x0_:lambda d:(x0_+(d-20)*1.,0.,math.pi/2))(0.),lambda t:20.,off=ph-20/STRIDE,L=2.6,day=.9,e=1.,glow=.0); r.update(0); g=bpy.data.objects.new('g'+who,None); bpy.context.collection.objects.link(g)
            for o in r.obs: o.parent=g
            g.scale=(1.55,)*3; g.location=(X(x),Y(249),.05)
        for l in [l for l in bpy.data.objects if l.type=='LIGHT']: bpy.data.objects.remove(l)
        world((.80,.84,.92),(.92,.91,.88),.55); light('SUN',3.4,(1,.93,.82),d=(.55,.45,-.62),size=math.radians(3)); cam((-7.6,-8.2,9.2),(-1.2,3.2,.9),30,3.2,15.); bloom(s,2.5,.1,vig=.10)
    go(s,out)
