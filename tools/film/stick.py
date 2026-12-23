"""3D version of the dashboard's runner icon: loose ball head, one-colour rounded limbs. Forward = +y.
Stance leg by IK (planted tip moves back at exactly the running speed), swing leg by a periodic spline."""
from kit import *
from scipy.interpolate import CubicSpline
from skimage.measure import marching_cubes
R_=.068; HEAD=.138; L1=L2=.462; ST=.31; X0,X1=.25,-.285; TR=.71
STRIDE=(X0-X1)/ST; COL=dict(taofik='#2a6fd0',reza='#e8702a')
hipz=lambda t:.846-.022*np.cos(4*np.pi*(np.asarray(t)-ST/2))
def _ik(x,z): # tip relative to hip -> thigh angle (+forward), knee flexion, degrees
    d=np.hypot(x,z); k=np.pi-np.arccos(np.clip((L1*L1+L2*L2-d*d)/(2*L1*L2),-1,1)); a=np.arctan2(x,-z)
    return np.degrees(a+np.arctan2(L2*np.sin(k),L1+L2*np.cos(k))),np.degrees(k)
_t=np.linspace(0,ST,21); _a,_k=_ik(X0+(X1-X0)*_t/ST,-hipz(_t))
_sw=np.array([[.40,-13,56],[.48,4,92],[.57,27,104],[.67,45,88],[.77,50,62],[.87,44,38],[.95,36,27]],float)
_T=np.r_[_t,_sw[:,0],1]; TH=CubicSpline(_T,np.r_[_a,_sw[:,1],_a[0]],bc_type='periodic'); KN=CubicSpline(_T,np.r_[_k,_sw[:,2],_k[0]],bc_type='periodic')
def rx(a): a=np.radians(a); return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def rz(a): a=np.radians(a); return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
def ry(a): a=np.radians(a); return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
def leg(p,h,H):
    """planted: exact IK from the real hip joint; swinging: spline + the end corrections faded across"""
    ik=lambda q,dy,dz:np.array(_ik(X0+(X1-X0)*q/ST-dy,-float(hipz(q))-dz)); dy,dz=h[1]-H[1],h[2]-H[2]
    if p<ST: return ik(p,dy,dz)
    t=(p-ST)/(1-ST); fd=lambda x:1-min(1,x)**2*(3-2*min(1,x)); e=lambda q:ik(q,dy,dz)-ik(q,0,0); b=np.array([float(TH(p)),float(KN(p))]); return b+e(ST)*fd(2*t)+e(0.)*fd(2-2*t)
def pose(ph,lean=9.,arm=1.):
    """ph: phase of the left leg, 0 = its foot strike. Returns joints"""
    J={}; w=2*np.pi; c=np.cos(w*(ph-.02)); hz=float(hipz(ph%.5))+R_; H=np.array([0,0,hz])
    roll=2.5*np.sin(w*(ph+.02)); Pel=rz(-6*c)@ry(roll); Tor=rz(8*c)@rx(-(lean+1.8*np.cos(2*w*(ph-.02)-.6)))@ry(-roll*.5)
    J['hip']=H; ch=H+Tor@np.array([0,0,.485]); J['chest']=ch
    for q,sg,p in(('L',-1,ph%1),('R',1,(ph+.5)%1)):
        h=H+Pel@np.array([sg*.070,0,0]); a,k=leg(p,h,H); d=lambda e,la:nzv([la,np.sin(np.radians(e)),-np.cos(np.radians(e))])
        kn=h+d(a,0)*L1; tip=kn+d(a-k,0)*L2
        J['h'+q],J['k'+q],J['t'+q]=h,kn,tip
        s=ch+Tor@np.array([sg*.122,0,-.014]); u=np.cos(w*(p-.03)); f=np.cos(w*(p-.075)) # +1 = this side's leg in front -> arm back; the forearm lags a little
        ua=-6-41*u*arm; el=88-20*f*arm; A=Tor@nzv([sg*(.25+.05*u),np.sin(np.radians(ua)),-np.cos(np.radians(ua))]); b=ua+el; F=Tor@nzv([-sg*(.16-.20*u),np.sin(np.radians(b)),-np.cos(np.radians(b))])
        J['s'+q]=s; J['e'+q]=s+A*.275; J['w'+q]=J['e'+q]+F*.245
    J['head']=ch+rz(2*c)@rx(-lean*.6)@np.array([0,.022,.062+HEAD+.040+.004*np.cos(2*w*(ph-.02)-1.2)]); return J
def nzv(v): v=np.array(v,float); return v/np.linalg.norm(v)
def cone(P,a,b,ra,rb):
    ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
def body(J,vx=.0075):
    A=np.stack(list(J.values())); lo=A.min(0)-.16; n=np.ceil((A.max(0)+.16-lo)/vx).astype(int); g=[lo[i]+np.arange(n[i])*vx for i in range(3)]; D=np.full(n,1.,'f4'); r=R_
    def add(a,b,ra,rb,k):
        l=np.minimum(a,b)-r-.09; u=np.maximum(a,b)+r+.09; s=tuple(slice(max(int((l[i]-lo[i])/vx),0),int((u[i]-lo[i])/vx)+1) for i in range(3)); P=np.stack(np.meshgrid(*[g[i][s[i]] for i in range(3)],indexing='ij'),-1); D[s]=smin(D[s],cone(P,a,b,ra,rb).astype('f4'),k)
    for q in'LR': add(J['h'+q],J['s'+q]*.96+J['chest']*.04,r*.98,r*.96,.13)
    add(J['sL'],J['sR'],r*.96,r*.96,.10); [add(J['hip']+(J['h'+q]-J['hip'])*.45,J['chest']+(J['s'+q]-J['chest'])*.5,r*.97,r*.97,.10) for q in'LR']; add(J['hip'],J['chest'],r,r,.10)
    for q in'LR':
        add(J['h'+q],J['k'+q],r*1.04,r*.97,.05); add(J['k'+q],J['t'+q],r*.97,r,.045)
        add(J['s'+q],J['e'+q],r*.92,r*.86,.05); add(J['e'+q],J['w'+q],r*.86,r*.86,.045)
    V,F,_,_=marching_cubes(D,0,spacing=(vx,)*3); return V+lo,F[:,::-1]
class Stick: pass
def smat(who):
    def f(n,b,o):
        q=n('ShaderNodeTexNoise',Vector=n('ShaderNodeNewGeometry').outputs['Position'],Scale=900.,Detail=2.); link(n,n('ShaderNodeBump',Height=q.outputs[0],Strength=.10,Distance=.0004),b.inputs['Normal'])
    return mat(who+'stick',f,Base__Color=COL[who],Roughness=.42,Subsurface__Weight=.12,Subsurface__Radius=(1.,.6,.4),Subsurface__Scale=.012,Coat__Weight=.18,Coat__Roughness=.25)
def make(who,ph=.05,lean=9.,arm=1.,head=None,m=None,size=1.):
    s=Stick(); s.who=who; s.J=J=pose(ph,lean,arm); V,F=body(J); m=m or smat(who); s.root=bpy.data.objects.new(who,None); bpy.context.scene.collection.objects.link(s.root)
    o=mesh(who+'body',V,F,m,smooth=True); q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=4
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=HEAD,location=tuple(J['head'])); hd=bpy.context.object; bpy.ops.object.shade_smooth(); hd.data.materials.append(m)
    o.parent=hd.parent=s.root; s.root.scale=(size,)*3; s.eye=J['head']*size; s.dz=0.; s.parts=(o,hd); return s
def slide():
    """foot speed during stance against the body's speed; 0 = no skating"""
    P=np.linspace(0,ST-1e-6,30); y=np.array([pose(p)['tL'][1] for p in P]); v=np.diff(y)/np.diff(P); return v.min(),v.max(),-STRIDE
if __name__=='__main__':
    # strip: eight phases of one stride, side view, runner moves to the right like the icon
    w,h,spp,out=args(); s=reset(w,h,spp,exp=.35); print('slide',slide(),'langkah %.2f m, %.2f m/dtk'%(STRIDE,STRIDE/TR))
    g=mat('g',Base__Color='#c9c7c1',Roughness=.6); quad=lambda *a:mesh('q',[[a[0],a[2],a[4]],[a[1],a[2],a[4]],[a[1],a[3],a[4]],[a[0],a[3],a[4]]],np.array([[0,1,2,3]]),g); quad(-30,30,-30,30,0)
    M={k:smat(k) for k in COL}; n=8
    for row,who in enumerate(('taofik','reza')):
        for i in range(n):
            a=make(who,i/n+(.0 if row==0 else .0),m=M[who]); a.root.rotation_euler[2]=-math.pi/2; a.root.location=((i-(n-1)/2)*1.28,-row*0,0) if row==0 else (99,0,0)
        if row==0: break
    N(s.world.node_tree); W=N(s.world.node_tree); W.t.links.new(W('ShaderNodeBackground',Color=hexc('#d8d6d0'),Strength=.75).outputs[0],W('ShaderNodeOutputWorld').inputs[0])
    light('SUN',3.,(1,.93,.84),d=(.45,.55,-.75),size=.12); cam((0,-16,1.35),(0,0,.86),50); bloom(s,9,0,vig=.1,grain=.004); go(s,out)
