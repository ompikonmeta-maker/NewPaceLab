"""Heads of the two runners. taofik: glasses, thin moustache and goatee (painted). reza: full beard. Units metres, origin = head centre.
Parts: 0 skin, 6 hair, 7 beard, 8 glasses frame. Eyes, brows, mouth and stubble are painted by gaya.js (muka)."""
import numpy as np
from stick import cone,smin
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as GF
A=np.array; nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SK=dict(taofik=[((0,-.004,.010),(.077,.096,.098)),((0,.026,-.034),(.066,.058,.064)),((0,.024,-.070),(.057,.050,.032)),((0,.0540,-.0960),(.029,.0170,.0150))],
        reza=[((0,-.004,.010),(.079,.096,.096)),((0,.028,-.040),(.066,.059,.072)),((0,.034,-.084),(.049,.046,.038)),((0,.060,-.106),(.024,.020,.017))])
JW=dict(taofik=((.057,.000,-.056),(.025,.0500,-.0960),.0150,.0145),reza=((.055,-.002,-.054),(.015,.060,-.108),.015,.013)) # jaw line, ear to chin
def ell(P,c,r): return (np.linalg.norm((P-A(c))/A(r),axis=-1)-1)*min(r)
def skull(P,who):
    D=None
    for c,r in SK[who]: d=ell(P,c,r); D=d if D is None else smin(D,d,.045)
    return D
def grid(lo,hi,vx):
    n=np.ceil((A(hi)-A(lo))/vx).astype(int); return np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*vx for i in range(3)],indexing='ij'),-1).astype('f4')
def iso(D,lo,vx,s=.6):
    V,F,_,_=marching_cubes(GF(D,s),0,spacing=(vx,)*3); g=np.stack(np.gradient(GF(D,1.),vx),-1); q=np.clip((V/vx).round().astype(int),0,A(D.shape)-1); N=g[q[:,0],q[:,1],q[:,2]]; return V+A(lo),N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9),F
def add(D,P,lo,vx,a,b,ra,rb,k):
    """smooth union of one cone, only in its own box"""
    m=max(ra,rb)+k+vx*2; l=np.maximum(((np.minimum(a,b)-m-lo)/vx).astype(int),0); h=np.maximum(((np.maximum(a,b)+m-lo)/vx).astype(int)+1,0); s=tuple(slice(l[i],h[i]) for i in range(3))
    if D[s].size: D[s]=smin(D[s],cone(P[s],A(a,float),A(b,float),ra,rb),k)
def onskull(d,who):
    """point on the skull in direction d from (0,0,0)"""
    r=np.linspace(.03,.19,400); return d*np.interp(0,skull(d*r[:,None],who),r)
def jaw(who,n=111):
    """height of the jaw edge around the head: for each angle (0 = front, +x positive, -110..110 deg) the z where the face turns under"""
    th=np.radians(np.linspace(-110,110,n)); z=np.arange(-.135,.0,.0010); r=np.linspace(.0,.14,281); out=[]
    for t in th:
        P=np.stack([np.sin(t)*r[None]+0*z[:,None],np.cos(t)*r[None]+0*z[:,None],np.broadcast_to(z[:,None],(len(z),len(r)))],-1); I=skull(P,who)<0
        R=np.where(I.any(1),len(r)-1-np.argmax(I[:,::-1],1),0)*(r[1]-r[0]); R=np.convolve(np.pad(R,3,'edge'),np.ones(7)/7,'valid'); d=np.gradient(R,z); ok=(R>.02)&(d<1.0); out.append(z[np.argmax(ok)])
    return GF(np.array(out),2.,mode='nearest').round(5).tolist()
BL=([0,.024,.031,.045,.058,.072],[-.094,-.091,-.068,-.057,-.046,-.036]) # upper edge of the beard, open around the mouth
def head(who,seed):
    rg=np.random.default_rng(seed); O=[]; rz=who=='reza'; lo,vx=A([-.11,-.135,-.185]),.0032; P=grid(lo,(.11,.15,.155),vx); S=skull(P,who); x,y,z=P[...,0],P[...,1],P[...,2]; ax=abs(x)
    # skin: skull, nose, brow ridge, ears
    D=S.copy(); w=.0125 if rz else .0112; add(D,P,lo,vx,(0,.086,-.002),(0,.103,-.040),.007,.0095,.016); [add(D,P,lo,vx,(s*.0085,.090,-.043),(s*w,.086,-.044),.0070,.0060,.008) for s in(-1,1)]
    for s in(-1,1):
        E=ell(P,(s*.080,-.008,-.020),(.010,.020,.031)); E=-smin(-E,ell(P,(s*.092,-.004,-.018),(.011,.011,.020)),.006); D=smin(D,E,.010)
    O.append((9,)+iso(D,lo,vx)) # 9 = skin of the head, the only part that carries paint
    # hair: shell over the skull above a hairline, then locks
    zl=np.interp(y,[-.10,-.050,-.034,-.026,.004,.012,.026,.044,.10],[-.078,-.074,-.052,.018,.018,-.034 if not rz else -.060,-.030 if not rz else -.060,.040,.071])-np.where(y>.03,(ax/.07)**3*.014,0)+.0025*np.sin(x*900+y*700)
    m=ss(-.006,.006,z-zl); top=ss(.030,.095,z); th=(.005+.017*top) if not rz else (.0045+.009*top)
    H=S-(th*m-.012*(1-m)); er=1.
    n=170 if not rz else 330
    for i in range(n):
        u=(i+.5)/n; e=np.arcsin(1-1.35*u); a=i*2.39996+rg.uniform(-.2,.2); d=A([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); q=onskull(d,who)
        zz=np.interp(q[1],[-.10,-.050,-.034,-.026,.004,.012,.026,.044,.10],[-.066,-.060,-.036,.032,.032,-.010,.0,.052,.078])
        if q[2]<zz: continue
        tp=ss(.045,.095,q[2])
        if rz: f=A([-d[0]*.1+rg.normal(0,.15),.25+rg.normal(0,.2),-1.*(1-tp)+.1]); L=rg.uniform(.020,.030)*(1+.3*tp); r=.0075+.002*tp; up=.0045+.008*tp
        else:
            sd=1. if q[0]<.030 else -1. # parting on the left side
            f=(1-tp)*A([0,-.55,-.95])+tp*A([-sd*1.0,-.42 if q[1]<.045 else -.25,.25]); f=f+rg.normal(0,.13,3); L=rg.uniform(.036,.050)*(.62+.75*tp); r=.0085+.0045*tp; up=.004+.016*tp
        t=nz(f-(f@d)*d*(.95 if tp<.5 else .75)); b=q+d*up; mid=b+t*L*.5+d*.003; tip=b+t*L-d*(.004 if tp<.5 else -.004); add(H,P,lo,vx,b-t*.010-d*.004,mid,r,r*.72,.0035); add(H,P,lo,vx,mid,tip,r*.72,.0008,.0025)
    if not rz: # quiff: front locks go up, over and to the side
        for k,xx in enumerate(np.linspace(-.050,.050,11)):
            q=onskull(nz([xx,.080,.080-abs(xx)*.30]),who); s=-1 if xx<.034 else .7; b=q+A([0,-.004,.002]); mid=b+A([s*.012,.004,.026+rg.uniform(-.004,.004)]); tip=mid+A([s*rg.uniform(.022,.034),-.018,.010+rg.uniform(-.006,.006)]); add(H,P,lo,vx,b,mid,.0110,.0115,.004); add(H,P,lo,vx,mid,tip,.0115,.0008,.003)
    O.append((6,)+iso(H,lo,vx,.45))
    if rz: # beard: thickens towards the chin, ragged lower edge
        ln=np.where(y>.030,np.interp(ax,*BL),-.030)+.002*np.sin(x*800+z*500); m=ss(-.005,.005,ln-z)*ss(-.022,-.008,y); lowr=ss(-.04,-.12,z)
        B=S-((.0035+.011*lowr)*m-.012*(1-m))
        for i in range(260):
            a=rg.uniform(-.12,np.pi+.12); e=-np.arcsin(rg.uniform(.30,.98)); d=A([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); q=onskull(d,who); l=-.030 if q[1]<.030 else np.interp(abs(q[0]),BL[0],A(BL[1])-.006)
            if q[2]>l-.006 or q[1]<-.004: continue
            lw=ss(-.05,-.12,q[2]); f=A([d[0]*.25-np.sign(d[0])*.10+rg.normal(0,.10),.10+rg.normal(0,.10),-1.]); t=nz(f-(f@d)*d*.75*(1-lw*.8)); L=rg.uniform(.016,.025)*(1+.25*lw); b=q+d*(.002+.008*lw); mid=b+t*L*.5; tip=b+t*L; r=.0072+.002*lw; add(B,P,lo,vx,b-t*.006,mid,r,r*.7,.003); add(B,P,lo,vx,mid,tip,r*.7,.0008,.0022)
        O.append((7,)+iso(B,lo,vx,.45))
    else: # glasses: rounded rectangles on a gentle curve, bridge, temples hooked over the ears
        gx=.0016; gl=A([-.10,-.045,-.050]); Q=grid(gl,(.10,.125,.030),gx); G=np.full(Q.shape[:3],1.,'f4'); Y=lambda x_:.112-2.0*x_*x_; w_,h_,r_,cx,cz=.0280,.0190,.0115,.0370,-.0135
        c=[(sx*(w_-r_)+r_*np.cos(t),sz*(h_-r_)+r_*np.sin(t)) for sx,sz,t0 in((1,1,0),(-1,1,np.pi/2),(-1,-1,np.pi),(1,-1,1.5*np.pi)) for t in t0+np.linspace(0,np.pi/2,7)]
        for s in(-1,1):
            L=[A([s*(cx+u),Y(cx+u),cz+v+(.0015*u/w_)]) for u,v in c]
            for p,q in zip(L,L[1:]+L[:1]): t=.0017+.0008*ss(-.015,-.002,(p[2]+q[2])/2); add(G,Q,gl,gx,p,q,t,t,.001)
            hin=A([s*.0650,Y(.0650),.002]); jt=A([s*.0775,.086,.003]); ear=A([s*.0835,-.004,.002]); add(G,Q,gl,gx,hin,jt,.0025,.0024,.002); add(G,Q,gl,gx,jt,ear,.0023,.0019,.002); add(G,Q,gl,gx,ear,ear+A([-s*.003,-.024,-.018]),.0021,.0021,.002)
        br=[A([v,Y(v)+.001,-.002+.0035*(1-(v/.0095)**2)]) for v in np.linspace(-.0095,.0095,6)]; [add(G,Q,gl,gx,p,q,.0020,.0020,.001) for p,q in zip(br,br[1:])]
        O.append((8,)+iso(G,gl,gx,.45))
    return O
