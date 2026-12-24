// The comet: a long tail of light bands, a blue head and a bright red one that breaks away. Loaded after film4.js
P.komet=prog(TRI,LIB+`in vec2 u;out vec4 o;uniform vec4 uHd,uTl,uMr;uniform vec2 uEx;uniform float uRd,uRs;
 float gs(float x,float w){x/=w;return exp(-x*x);}
 float seg(vec2 p,vec2 a,vec2 b,out float t){vec2 e=b-a;t=clamp(dot(p-a,e)/dot(e,e),0.,1.);return length(p-a-e*t);}
 void main(){vec2 p=(u*2.-1.)*uEx;vec3 c=vec3(0.);vec2 a=uTl.xy,b=vec2(a.y,-a.x)*uRd;float L=uTl.z,cu=uTl.w;
  vec2 q=p-uHd.xy;float s=dot(q,a),v=dot(q,b),S=max(s,0.);
  if(s>-.03&&s<L){float in_=smoothstep(-.004,.010,s),fd=smoothstep(L,L*.45,s),w=.0040+.044*S+.016*S*S,v0=cu*S*S;
   float st=.42+1.16*fbm(vec2((v-v0)/(w+.010)*3.4+3.,S*1.5-uT*.55)),s2=.40+1.2*fbm(vec2((v-v0)/(w+.02)*9.+9.,S*2.6-uT*.9)),z=smoothstep(.05,.42,S);
   float n0=v-v0,v2=n0-(.13*S*S+.060*S)*z,v3=n0-(.21*S*S+.125*S)*z;
   c+=vec3(1.55,1.85,1.95)*gs(n0,w*.50)*(.55+.45*st);                                   // white core
   c+=vec3(.16,.66,1.20)*gs(n0,w*1.35)*.80*st;                                         // cyan fringe
   c+=vec3(.10,.26,1.05)*(gs(n0+w*.9,w*2.3)*.55+gs(v3-w*1.4,w*2.2)*.50*z)*st;           // deep blue on both sides
   c+=vec3(.62,.34,1.15)*gs(n0-w*1.10,w*.60)*.62*z*st;                                  // violet edge of the core
   c+=vec3(.12,1.02,1.08)*gs(v2,w*.46)*.95*z*(.55+.6*s2);                               // second band
   c+=vec3(.85,.12,.88)*gs(v3-w*.25,w*.90)*.72*z*st;                                 // magenta
   c+=vec3(1.25,.66,.20)*gs(v3-w*1.45,w*.42)*.42*z*s2;                                  // a thin gold edge
   c*=in_*fd;
   float n4=v+.085*S-.0;c+=vec3(.22,.42,1.2)*gs(n4+cu*S*S*.6,.0030+.012*S)*.55*in_*smoothstep(.42,.05,s);} // thin second tail
  float r=length(q);c+=(vec3(.35,.95,1.7)*exp(-r*46.)*1.3+vec3(1.6,1.9,2.)*exp(-r*r*16000.))*1.;
  if(uMr.y>0.){vec2 h=uHd.zw,j=uHd.xy+a*uMr.x+b*(cu*uMr.x*uMr.x+.030*uMr.x),d=normalize(uMr.zw),m=h-d*.56*length(j-h);            // red head: thin curved tail that joins the big one
   vec2 g=p-h;float bx=length(g);if(bx<length(j-h)*1.35){vec2 A=h;float best=1e3,bt=0.;for(int i=1;i<=18;i++){float t=float(i)/18.;vec2 B=mix(mix(h,m,t),mix(m,j,t),t);float tt,e=seg(p,A,B,tt);if(e<best){best=e;bt=(float(i)-1.+tt)/18.;}A=B;}
     float w=(.0016+.0058*bt)*sqrt(uRs),f=smoothstep(1.,.72,bt)*uMr.y;c+=(mix(vec3(1.5,.75,.95),vec3(.62,.46,1.7),smoothstep(.02,.22,bt))*gs(best,w)*.95+mix(vec3(1.4,.10,.18),vec3(.20,.12,1.25),smoothstep(.0,.16,bt))*gs(best,w*3.2)*.50)*f;}
   float rr=length(g)/uRs;c+=vec3(1.9,.07,.10)*(exp(-rr*32.)*.85+exp(-rr*10.)*.075)*uMr.y;c+=vec3(2.1,1.25,.75)*exp(-rr*rr*9000.)*1.5*uMr.y;
   vec2 k=vec2(d.y,-d.x);for(int i=0;i<7;i++){float fi=float(i),an=(fi-3.)*.155+.05*sin(uT*9.+fi*2.),ln=(.12+.08*h21(vec2(fi,3.)))*(1.-abs(fi-3.)*.05)*(.85+.25*sin(uT*13.+fi*4.));vec2 e=-d*cos(an)+k*sin(an);float t,ds=seg(p,h,h+e*ln*uRs,t)/uRs;c+=mix(vec3(2.2,1.25,.70),vec3(1.9,.10,.12),smoothstep(0.,.55,t))*gs(ds,.0070*(1.-t*.8)+.0010)*(1.-t*.40)*1.5*uMr.y;}}
  vec2 ed=smoothstep(uEx,uEx*.86,abs(p));c*=ed.x*ed.y;float al=clamp(max(c.r,max(c.g,c.b))*.75,0.,1.);o=vec4(c,al);}`);
let KMR=null;const WKM=[[1.5,1.5,1.6],[1.5,1.05,.36],[.45,.85,1.7],[1.6,.22,.20]]; // sparkles: white, gold, blue, red
// o: d = direction of the picture, h1/h2 = heads (tangent units), a = direction of the tail at the head, len, cu = bend, rd = side of the bend, red 0..1, fall = direction of the red head, join
const kometLangit=(t,eye,o)=>{const D=nrm(o.d),R=nrm([D[1],-D[0],0]),U=crs(R,D),ex=o.ex||[1.5,1.05];if(!KMR)KMR=target(1920,1344,{mip:1});const f=gl.getParameter(gl.FRAMEBUFFER_BINDING);
 gl.bindFramebuffer(gl.FRAMEBUFFER,KMR.f);gl.viewport(0,0,KMR.w,KMR.h);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);const a=nrm([...o.a,0]),rd=o.rd??1,fl=o.fall||[.12,-1];use('komet',{uHd:[...o.h1,...(o.h2||[9,9])],uTl:[a[0],a[1],o.len??2.2,o.cu??.20],uMr:[o.join??.5,o.red??0,...fl],uEx:ex,uRd:rd,uRs:o.rs??1,uT:t});gl.bindVertexArray(none);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindTexture(gl.TEXTURE_2D,KMR.t);gl.generateMipmap(gl.TEXTURE_2D);gl.bindFramebuffer(gl.FRAMEBUFFER,f);
 Object.assign(G,{uKm:KMR.t,uKo:o.op??1,uKR:R,uKU:U,uKD:D,uKe:ex});
 const X=900,put=(x,y,s,c,ph)=>{if(o.tutup&&o.tutup(x,y))return;kil(add(eye,mul(nrm(add(D,add(mul(R,x),mul(U,y)))),X)),s*X,c,ph)},b=[a[1]*rd,-a[0]*rd],L=o.len??2.2,cu=o.cu??.20,op=o.op??1;
 // sparkles that drift along the tail, more of them where it is wide; a few big stars
 _s=4711;for(let i=0;i<(o.n??760);i++){const r1=rnd(),r2=rnd(),r3=rnd(),r4=rnd(),sp=rnd(),s0=Math.pow(r1,.62)*Math.min(L,1.9),s=(s0+t*(.03+.05*sp))%Math.min(L,1.9),w=.0045+.05*s+.02*s*s,z=ss(.05,.42,s),g=(r2+r3-1)*1.7,v=cu*s*s+(.14*s*s+.09*s)*z*r4*1.3+g*w*2.6,big=r4>.965;
  put(o.h1[0]+a[0]*s+b[0]*v,o.h1[1]+a[1]*s+b[1]*v,(big?.034:.0085+.013*Math.pow((r4*7)%1,3))*op*ss(0,.05,s)*(.6+.4*Math.sin(t*(3+5*sp)+r2*40)),WKM[sp<.40?0:sp<.66?1:sp<.86?2:3],r3)}
 // red splinters behind the red head
 if((o.red||0)>0){const k=nrm([...fl,0]);for(let i=0;i<70;i++){const r1=rnd(),r2=rnd()-.5,r3=rnd(),n=(t*(.5+.5*r3)+r1)%1,rs=o.rs??1,d=(.02+.20*n)*rs,w=(.012+.055*n)*r2*2*rs;put(o.h2[0]-k[0]*d-k[1]*w,o.h2[1]-k[1]*d+k[0]*w,(.010+.014*r3*r3)*Math.sin(Math.PI*Math.min(1,n*1.05+.05))*o.red,r3>.62?[1.6,1.0,.55]:[1.7,.16,.18],r1)}}};
{const _b=bersih3;window.bersihK=()=>{_b();G.uNt=0;G.uKo=0}}
// ---- a. the night before the race: they stand on still water and look up
const malam=t=>{const Y=END+420,X=-260,u=clamp(t/4.2),n=ss(.15,.95,t),e=[X-.2+.5*u,Y-7.4+.7*u,.85+.25*u],to=[X+.15,Y+6,lerp(3.0,6.0,ss(.1,1.5,t))-3.0*ss(3.2,3.9,t)];
 const Q=RUN.map((r,i)=>{const j=tulang4({...POSE.berdiri,nod:-.30*ss(.5,1.3,t)+.2*ss(3.3,3.8,t)});if(i)for(const a in j)j[a]=[-j[a][0],j[a][1],j[a][2]];if(i)for(const a of['h','k','t','s','e','w']){const z=j[a+'L'];j[a+'L']=j[a+'R'];j[a+'R']=z}const lo=Math.min(j.tL[2],j.tR[2])-.068;return{o:[X+(i?1.0:-.75),Y+(i?-.25:0),.922+.01-lo-.068+.0],m:{x:[1,0,0],y:[0,1,0],z:[0,0,1]},s:1,j,fl:1}});
 PL=lari(t,Y,0);const o=dunia(t,Y,{e,to,v:1.06},{tw:28,sun:[.10,.62,.55],az:14,fog:.0016,dusk:0,sc:[X,Y+6,0],sr:20,k:0});GB.length=0;txt.length=0;pn=0;G.uNt=1;o.rig=Q.map((q,i)=>rig4(i,q));
 // both heads leave from the upper right; the red one breaks away at 1.35 s, then falls to the horizon
 const s=1-Math.exp(-2.6*clamp(t-.25,0,9)),g=.05*(t-1.2),H1=[lerp(1.25,-.50,s)-g*.9,lerp(1.12,.045,s)-g*.42],pc=ss(1.25,1.75,t),jt=Math.pow(clamp((t-3.10)/.76),2.2),H2=[lerp(lerp(H1[0],-.02,pc)-.05*(t-1.3)*pc,.035,jt),lerp(lerp(H1[1],.075,pc)-.028*Math.max(0,t-1.3),-.352,jt)];
 kometLangit(t,e,{d:[0,1,.36],h1:H1,h2:H2,a:[.66,.75],cu:.13,rd:1,len:2.4,red:pc*(1-ss(3.86,3.94,t)),fall:[.04,-1],join:.84,rs:1.45,op:ss(.2,.5,t)});
 const kn=t-1.32;if(kn>0&&kn<.8){_s=99;const D=nrm([0,1,.36]),R=[1,0,0],U=crs(R,D);for(let i=0;i<60;i++){const a=rnd()*TAU,r=(.02+.16*rnd())*(1-Math.exp(-5*kn));kil(add(e,mul(nrm(add(D,add(mul(R,H2[0]+Math.cos(a)*r),mul(U,H2[1]+Math.sin(a)*r)))),900)),(4+7*rnd()*rnd())*(1-kn/.8),WKM[i%4],rnd())}}
 // it reaches the horizon: gold light opens race day
 const fl=t-3.86;if(fl>-.05){const p=[X+9.6,Y+260,1];halo(p,60+500*Math.max(0,fl),[1.7,1.1,.5],1.1*ss(-.05,.12,fl));halo(p,160+900*Math.max(0,fl),[1.5,1.2,.8],.9*ss(0,.25,fl),1)}
 return{...o,white:.98*ss(3.98,4.2,t)+.9*(1-ss(0,.35,t)),flare:0}};
// ---- b. end of the countdown: the comet falls into gate 42K and opens the portal. ti = seconds of film3.js, 28.2 .. 31
const jatuh=ti=>{const c=hitung(ti,{kam:1}),o=adegan3(ti),n=ss(28.3,29.0,ti)*(1-ss(30.5,30.9,ti));G.uNt=.62*n;const s=1-Math.exp(-2.4*clamp(ti-28.45,0,9)),dv=ss(29.75,30.46,ti),gt=[0,-.115];
 const H1=mix3([lerp(.62,.20,s)-.01*(ti-28.5),lerp(1.5,.30,s)-.03*(ti-28.5),0],[gt[0]+.01,gt[1],0],dv*dv),pc=ss(29.0,29.4,ti),H2=mix3([lerp(H1[0],.055,pc),lerp(H1[1],.21,pc)-.03*(ti-29),0],[gt[0]-.01,gt[1],0],dv);
 kometLangit(ti,c.e,{d:[0,1,.26],h1:H1.slice(0,2),h2:H2.slice(0,2),a:[.30,.95],cu:.14,rd:1,len:2.2,red:pc*(1-ss(30.40,30.5,ti)),fall:[-.10,-1],join:.36,op:n,n:420});return o};
// ---- c. duel: one head above each runner, tails stream behind them
const duelK=u=>{const ti=16.5+u,o=adegan3(ti),n=ss(.1,.9,u);G.uNt=.70*n;const s=1-Math.exp(-2.2*clamp(u-.2,0,9)),e=o.e,D=[-1,.02,.30],H1=[lerp(-1.4,.52,s)+.012*u,lerp(1.1,.245,s)-.010*u],pc=ss(.9,1.5,u),H2=[lerp(H1[0],-.02,pc)+.012*u,lerp(H1[1],.13,pc)-.010*u];
 kometLangit(ti,e,{d:D,h1:H1,h2:H2,a:[-.93,.36],cu:.10,rd:-1,len:2.3,red:pc,fall:[.50,-1],join:.80,op:n,n:480});return o};
const KSC={a:[malam,4.2],b:[u=>jatuh(28.2+u),2.8],c:[duelK,4.5]};
let _ck=null;const teksK=(n,t)=>{const c=document.getElementById('caps');if(!_ck){_ck=document.createElement('div');_ck.className='cp';_ck.innerHTML='<i></i><b>Malam sebelum lomba</b><span>Sabtu, 12 Juni 2027</span>';c.appendChild(_ck)}for(const e of c.children)if(e!==_ck)e.style.opacity=0;_ck.style.opacity=n==='a'?ss(.5,.95,t)*(1-ss(3.3,3.7,t)):0;_ck.firstChild.style.transform=`scaleX(${ss(.6,1.4,t)})`};
window.kometUji=k=>{const[n,v]=k.split('@'),t=+v,[f,L]=KSC[n];bersihK();teksK(n,t);if(n==='b'&&28.2+t>30.42){const c=hitung(28.2+t,{kam:1}),o=start4(28.2+t,{e:sub(c.e,[0,END,0]),to:sub(c.to,[0,END,0]),v:c.v});o.lesat=0;render({...o,only:1});bersihK()}const o=f(t);o.lesat=0;render(o);gl.finish()};
