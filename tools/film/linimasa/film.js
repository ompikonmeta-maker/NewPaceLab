// ===== math (x right of the road, y along the timeline, z up; matrices column-major) =====
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,sm=x=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10)},ss=(a,b,x)=>sm((x-a)/(b-a)),TAU=Math.PI*2;
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>mul(a,1/(Math.hypot(...a)||1)),mix3=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
const mm=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s}return o};
const lin=v=>v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4),hex=h=>[1,3,5].map(i=>lin(parseInt(h.slice(i,i+2),16)/255));
// orientation as quaternion, so the camera can turn from "page seen from above" to "road" without flipping
const basis=(f,up)=>{f=norm(f);const r=norm(cross(f,up)),u=cross(r,f);return[r,u,mul(f,-1)]};
const toQ=([r,u,b])=>{const m=[r[0],u[0],b[0],r[1],u[1],b[1],r[2],u[2],b[2]],t=m[0]+m[4]+m[8];let s;if(t>0){s=Math.sqrt(t+1)*2;return[(m[7]-m[5])/s,(m[2]-m[6])/s,(m[3]-m[1])/s,s/4]}if(m[0]>m[4]&&m[0]>m[8]){s=Math.sqrt(1+m[0]-m[4]-m[8])*2;return[s/4,(m[1]+m[3])/s,(m[2]+m[6])/s,(m[7]-m[5])/s]}if(m[4]>m[8]){s=Math.sqrt(1+m[4]-m[0]-m[8])*2;return[(m[1]+m[3])/s,s/4,(m[5]+m[7])/s,(m[2]-m[6])/s]}s=Math.sqrt(1+m[8]-m[0]-m[4])*2;return[(m[2]+m[6])/s,(m[5]+m[7])/s,s/4,(m[3]-m[1])/s]};
const slerp=(a,b,t)=>{let d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3];if(d<0){b=b.map(v=>-v);d=-d}if(d>.9995)return a.map((v,i)=>lerp(v,b[i],t));const w=Math.acos(d),s=Math.sin(w);return a.map((v,i)=>(v*Math.sin((1-t)*w)+b[i]*Math.sin(t*w))/s)};
const fromQ=q=>{const l=Math.hypot(...q),[x,y,z,w]=q.map(v=>v/l);return[[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)],[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)],[2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]]};
const view=(e,[r,u,b])=>new Float32Array([r[0],u[0],b[0],0,r[1],u[1],b[1],0,r[2],u[2],b[2],0,-dot(r,e),-dot(u,e),-dot(b,e),1]);
const persp=(f,a,n,z)=>{const t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(z+n)/(n-z),-1,0,0,2*z*n/(n-z),0])};
// ===== world: one week = 14 m of road; page pixels map onto the same ground =====
const F=window.FILM,WK=14,NOW=F.now,K=WK/(1140/F.weeks),PX0=130+(NOW-.5)*1140/F.weeks,PB=383,wy=ms=>(ms-NOW)*WK,pgx=py=>(py-PB)*K,pgy=px=>(px-PX0)*K;
const HX=.27,FLAT=.94*K,BLU=hex('#2a78d6'),ORA=hex('#eb6834'),PAPER=hex('#f3f3f1'),END=wy(F.weeks+.5),SIGN=wy(NOW)-20;
const R_=.068,HEAD=.138,STR=1.726,NP=F.pose.length,NJ=19,JN=F.joints,ji=n=>JN.indexOf(n);
const J=(p,k,o)=>{p=((p%1)+1)%1*NP;const i=Math.floor(p),f=p-i,A=F.pose[i%NP],B=F.pose[(i+1)%NP];for(let c=0;c<3;c++)o[c]=(A[k*3+c]*(1-f)+B[k*3+c]*f)/1000;return o};
// runner progress and gait phase, integrated once so every seek gives the same picture
const DT=1/120,TW=32.2,N=Math.ceil(TW/DT)+2,RY=new Float32Array(N),PH=new Float32Array(N);
const T={rew:[.9,2.0],stand:[1.9,3.9],dive:[2.0,5.0],night:[2.7,4.7],run:4.2,lamp:11,duel:16.4,today:23.4,go:27.2,end:32};
let yg=0;(()=>{const y0=wy(7)-10;let y=y0,ph=0;const v0=2.43,far=(SIGN-17)-y0,a=T.run,b=T.lamp-.2; // long hop from week 7 to the light board
 for(let i=0;i<N;i++){const t=i*DT;let v;if(t<a)v=0;else if(t<b){const u=(t-a)/(b-a);y=y0+far*(u*u*(3-2*u)*.86+u*.14);v=null}else{const slow=1-.72*ss(T.today,T.today+1.3,t)*(1-ss(T.go-.2,T.go+.6,t));v=v0*slow;if(t>T.go){if(!yg)yg=y;y=yg+(END+5-yg)*sm((t-T.go)/4.6);v=null}}
  if(v!==null&&t>=b)y+=v*DT;if(v===null&&t>b)v=STR*2.;RY[i]=y;const nat=t<a?1.0:v===null?1.75:Math.min(v/STR,2.);ph+=nat*DT;PH[i]=ph}})();
const at=(A,t)=>{const q=clamp(t/DT,0,N-2),i=Math.floor(q);return lerp(A[i],A[i+1],q-i)};
const RUN=[{who:0,px:704,x:-1.15,off:.05,col:BLU,hot:[.06,.26,1],end:[.02,.08,.9]},{who:1,px:752,x:1.25,off:.55,col:ORA,hot:[1,.30,.05],end:[.95,.09,.015]}];
function runner(r,t){const back=ss(...T.rew,t)*(1-ss(45,45.01,t)),st=stand(t),y1=wy(7)-10,py=lerp(pgy(r.px),y1+(r.px-728)*K*.25,back),land=t>=45?0:ss(2.4,4.3,t),dash=ss(T.duel-.6,T.duel+1.6,t)*(1-ss(T.today-.6,T.today+1.2,t))*(r.who===F.fast?1.2:-1.2),y=t>=45?pgy(r.px):lerp(py,at(RY,t)+(r.who?-.35:0)+dash,land);
 const s=Math.exp(lerp(Math.log(44*K/1.76),0,land)),x=lerp(pgx(246),r.x,land),up=[-Math.cos(st),0,Math.sin(st)];return{x,y,z:.02,s,up,side:[Math.sin(st),0,Math.cos(st)],ph:(t>=45?(t-45)*.9:at(PH,Math.min(t,TW)))+r.off}}
const stand=t=>t>=45?0:Math.PI/2*ss(2.1,3.7,t);
// ===== camera =====
let ASP=16/9;const FOV=.61;
function cams(t){const ry=at(RY,Math.min(t,TW)),H=Math.max(787*K/2,1400*K/2/ASP)/Math.tan(FOV/2),wide=ASP<1?1.55:1,cy=lerp(yg-11,END-pd(),sm((t-T.go)/4.6));
 return[{e:[pgx(393.5),pgy(700),H],f:[0,0,-1],u:[-1,0,0],v:FOV},
  {e:[-.7,ry-10.5*wide,3.7],to:[.2,ry+15,3.3],v:.72},
  {e:[-.5,ry-6.6*wide,1.25],to:[0,Math.max(SIGN,ry+4),3.1],v:.72},
  {e:[5.3,ry-.25+.05*(t-19),1.15],to:[0,ry-.25,1.36],v:ASP<1?1.35:.88},
  {e:[-.7+.12*(t-25),-25*(ASP<1?1.5:1)+.35*(t-25),6.1+.1*(t-25)],to:[0,8,3.1],v:.66},
  {e:[0,cy,lerp(4.6,3.5,ss(29.6,31.8,t))],to:[0,cy+30,lerp(3.4,3.5,ss(29.6,31.8,t))],v:.70}]}
const pd=()=>.93*3.375/Math.tan(.35)*Math.min(1,(16/9)/ASP);
const CUT=[T.dive,[10.3,12.0],[T.duel-.8,T.duel+1.2],[T.today-.9,T.today+1.3],[26.9,28.3]];
function camera(t){if(t>=45)t=0;const C=cams(t);let i=0;while(i<CUT.length&&t>=CUT[i][1])i++;const g=c=>({e:c.e,q:toQ(basis(c.f||sub(c.to,c.e),c.u||[0,0,1])),v:c.v});let a=g(C[i]);if(i<CUT.length&&t>CUT[i][0]){const b=g(C[i+1]),u=ss(...CUT[i],t);let e=mix3(a.e,b.e,u);const q=slerp(a.q,b.q,i===0?ss(2.7,4.7,t):u);if(i===0){/* dive: keep the point of interest centred while the page turns into a road */const fw=k=>mul(fromQ(k)[2],-1),d0=a.e[2],d1=12,D=Math.exp(lerp(Math.log(d0),Math.log(d1),ss(2.0,4.9,t))),A=[a.e[0],a.e[1],0],B=add(b.e,mul(fw(b.q),d1));e=sub(mix3(A,B,ss(2.1,3.7,t)),mul(fw(q),D))}a={e,q,v:lerp(a.v,b.v,u)}}return{e:a.e,b:fromQ(a.q),v:a.v}}
const night=t=>t>=45?0:ss(...T.night,t);
// ===== scene lists =====
const box=[],cap=[],txt=[];const pushBox=(o,ex,ey,ez,c,kind,p=0,q=0,a=1)=>box.push(...o,p,...ex,q,...ey,a,...ez,kind,...c,0);
function build(t){box.length=cap.length=txt.length=0;const n=night(t),pg=1-n,ry=at(RY,Math.min(t,TW)),day=t>=45;
 for(let w=0;w<2;w++){const sg=w?1:-1,base=w?ORA:BLU;for(const[ms,km,down]of F.plan[w]){
   const d=(ms-7)/(F.weeks-7),u=day?0:ss(T.stand[0]+d*1.1,T.stand[0]+.9+d*1.1,t),th=u*Math.PI/2,op=day?0:ss(2.3,4.1,t),cx=130+(ms-.5)*1140/F.weeks,y0=lerp(pgy(cx+(w?.4:-6.3)),wy(ms)-2.2,op),ly=lerp(5.8*K,4.4,op),h=km*lerp(FLAT,HX,op),hinge=lerp(0,w?7.4:-7.4,op),dep=lerp(.05,4,ss(.15,1,u));
   const up=[-Math.cos(th),0,Math.sin(th)],out=w?[Math.sin(th),0,Math.cos(th)]:[-Math.sin(th),0,-Math.cos(th)],o=[hinge,y0,.03+(w||u>0?0:.05*Math.cos(th))];const c=down?mix3(base,[.12,.12,.12],.5):base,act=F.actual[w][ms]||0,fill=day?0:ss(-26,2,ry-wy(ms))*ss(3.6,4.4,t);
   if(ms<=NOW&&act&&fill>.001)pushBox(add(add(o,mul(out,.05)),[0,.05,0]),mul(out,dep*.97),[0,ly-.1,0],mul(up,act*HX*fill),c,0,HX*10,act*HX*fill);
   pushBox(add(o,mul(out,-.012)),mul(out,dep+.02),[0,ly,0],mul(up,h),c,1,h,ms<=NOW?1:0,1)}}
 if(!day&&n>.02){
  const panel=[.012,.015,.022],post=(x,y,h)=>pushBox([x-.15,y-.15,0],[.3,0,0],[0,.3,0],[0,0,h],panel,2);
  const gate=(y,a,b,big)=>{if(window.TANPA||Math.abs(y-ry)>190||y<ry-30)return;const h=big?9.3:9.4;post(-6.05,y,h);post(6.05,y,h);pushBox([-6.2,y-.14,h-(big?2.4:2.0)],[12.4,0,0],[0,.28,0],[0,0,big?2.4:2],panel,2);T3(a,[0,y-.17,h-(big?1.2:.82)],big?1.7:1.02,1,1.5);if(b)T3(b,[0,y-.17,h-1.58],.42,1,1.1)};
  for(const p of F.phases.slice(1))gate(wy(p.a)-WK/2,p.name,'minggu '+p.a+' – '+p.b);
  for(const e of F.events)if(e.ms>NOW&&e.ms<F.weeks)gate(wy(e.ms)+WK*.18,e.label,e.date);
  // the light board
  if(t<23){post(-6,SIGN,6.7);post(6,SIGN,6.7);F.light.forEach((L,i)=>{const cx=i?3.05:-3.05;pushBox([cx-2.8,SIGN-.1,3.45],[5.6,0,0],[0,.2,0],[0,0,3.2],panel,2);T3(L.name,[cx-1.25,SIGN-.13,6.05],.74,1,1.5,-1);L.rows.forEach((q,j)=>T3(q[0],[cx-1.25,SIGN-.13,5.24-.62*j],.52,1,1.35,-1,q[1]?[1,.55,.12]:null));
    [[.9,.05,.03],[1,.50,.05],[.06,.85,.20]].forEach((c,j)=>{const on=L.lamp===j,p=[cx-2.06,SIGN-.12,6.02-.93*j],k=on?ss(11.1+i*.5,11.7+i*.5,t):0;cap.push(...p,.34,...p,.34,...mul(c,.10+k*5.5),1)})})}
  if(t<T.today+6)for(let ms=7;ms<=F.weeks;ms++)if(Math.abs(wy(ms)-ry)<60)T3(String(ms),[-5.2,wy(ms),.03],.9,.75*n,1.,0,null,[1,0,0],[0,1,0]);
  const a4=ss(T.today-.2,T.today+1.,t)*(1-ss(28.4,29.2,t));if(a4>0){pushBox([-6.1,.9,.012],[12.2*a4,0,0],[0,.3,0],[0,0,.012],[1,1,1],3,1.7);T3('Hari ini',[4.2,2.1,.03],.85,a4,1.4,0,null,[1,0,0],[0,1,0]);
   for(let w=0;w<2;w++){const x=w?9.4:-9.4,k=fmt(F.actual[w][NOW]||0);T3(k,[x,-2.35,4.9],1.8,a4,1.5);T3('dari '+fmt((F.plan[w].find(q=>q[0]===NOW)||[0,0])[1])+' km',[x,-2.35,3.55],.62,a4,1.3)}}
  const a3=ss(T.duel+.6,T.duel+1.4,t)*(1-ss(T.today-1.1,T.today-.5,t));if(a3>0)RUN.forEach((r,i)=>{const q=runner(r,t);[F.names[i],...F.duel[i]].forEach((s,j)=>T3(s,[r.x+.05,q.y+.10,[2.80,2.52,2.27,2.03][j]],j===1?.28:.2,a3,1.35,-1,null,[0,1,0]))});
  if(t>27){gate(END,'42K','',true);pushBox([-6.2,END+.02,.05],[.35,0,0],[0,.1,0],[0,0,6.9],[1,1,1],3,2.2*(1-ss(31,31.6,t)));pushBox([5.85,END+.02,.05],[.35,0,0],[0,.1,0],[0,0,6.9],[1,1,1],3,2.2*(1-ss(31,31.6,t)))}
 }
 // tag on the page
 const a0=day?1:1-ss(.7,1.1,t);if(a0>0)txt.push(['tag',[pgx(168),pgy(719),.6],[0,1,0],[-1,0,0],20*K,a0,0,1]);
 for(const r of RUN){if(!day&&at(RY,Math.min(t,TW))>END+.5)break;const q=runner(r,t),P=[],o=[0,0,0],w=k=>{J(q.ph,k,o);return add([q.x,q.y,q.z],add(add(mul(q.side,o[0]*q.s),[0,o[1]*q.s,0]),mul(q.up,o[2]*q.s)))};for(let k=0;k<JN.length;k++)P.push(w(k));q.P=P;const g=n=>P[ji(n)],C=(a,b,ra,rb)=>cap.push(...a,ra*q.s,...b,rb*q.s,...r.col,0);
  for(const s of'LR'){C(g('h'+s),g('k'+s),R_*1.04,R_*.97);C(g('k'+s),g('t'+s),R_*.97,R_);C(g('s'+s),g('e'+s),R_*.92,R_*.86);C(g('e'+s),g('w'+s),R_*.86,R_*.86);C(g('h'+s),g('s'+s),R_*.98,R_*.96)}
  C(g('sL'),g('sR'),R_*.96,R_*.96);C(g('hL'),g('hR'),R_,R_);C(g('hip'),g('chest'),R_*1.25,R_*1.1);const m=(a,b,t)=>mix3(g(a),g(b),t);C(m('hL','sL',.5),m('hR','sR',.5),R_*.95,R_*.95);C(m('hL','sL',.8),m('hR','sR',.8),R_*.95,R_*.95);C(g('head'),g('head'),HEAD,HEAD)}
}
const fmt=v=>String(Math.round(v*10)/10).replace('.',',');
function T3(s,p,h,a=1,e=1,al=0,col=null,rt=[1,0,0],up=[0,0,1]){txt.push([s,p,rt,up,h,a,al,e,col])}
// ===== plasma: the path each joint took over the last metres =====
const SEED=[['wL','wL',0],['wR','wR',0],['eL','wL',.5],['eR','wR',.5],['eL','eL',0],['eR','eR',0],['tL','tL',0],['tR','tR',0],['kL','tL',.5],['kR','tR',.5],['kL','kL',0],['kR','kR',0],['hL','kL',.5],['hR','kR',.5],['sL','sL',0],['sR','sR',0],['chest','hip',.4],['head','head',0],['head','chest',.35]];
let _s=11;const rnd=()=>{_s=(_s*1664525+1013904223)>>>0;return _s/4294967296},PLS=window.PLASMA,PCK=PLS?[2,2,1,1,0,0,2,2,0,0,1,1,0,0,0,0,0,4,0]:SEED.map(()=>3),PLEN=PLS?1.6:1; // window.PLASMA = 1: few, longer lines (16 per runner); default 57
const FIL=RUN.map(()=>SEED.flatMap(([a,b,t],si)=>[0,1,2,3].slice(0,PCK[si]).map(c=>({hd:PLS&&a==='head'?[1.75,.55,2.65,1.15][c]:null,a:ji(a),b:ji(b),t:t+(c?(rnd()-.5)*.5:0),w:[.022,.011,.008,.012][c]*(PLS?1.25:1)*(.8+rnd()*.5),g:[1.5,.9,.75,.9][c]*(.6+rnd()*.6),sp:[0,.03,.045,.03][c],sd:rnd(),ln:PLS?(.78+rnd()*.22)*(a==='head'?.72:1):.6+rnd()*.4}))));
const NS=PLS?120:36,NV=RUN.length*FIL[0].length*(NS*2+4),PD=new Float32Array(NV*12);let pn=0;
function plasma(t){pn=0;const M=window.PLM,day=!M&&t>=45,go=M?M.go:day?0:ss(T.go,T.go+1.2,t)*(window.BEBAS?1-ss(30.2,31.2,t):1),hk=window.BEBAS?1-.72*ss(10.2,11.2,t)*(1-ss(15.8,17,t)):1,hg=window.BEBAS?1-ss(10,10.8,t)*(1-ss(16.3,17.2,t)):1,hop=M?M.hop:ss(4.3,5.2,t)*(1-ss(9.6,11,t)),A=[0,0,0],B=[0,0,0];const k0=M?M.k??1:day?0:ss(2.4,3.6,t);
 RUN.forEach((r,ri)=>{const q=runner(r,t),L=PLEN*(2.7+hop*9+go*42)*Math.min(q.s,6)*Math.max(ss(.0,.8,t)*.9,k0),wd=(1+hop*1.2+go*4.5)*Math.min(q.s,9),y=window.BEBAS?q.y:at(RY,Math.min(t,TW));
  if(!day&&!window.BEBAS&&y>END+.5)return;for(const f of FIL[ri]){const ph=f.sd*40;let prev=null;const pts=[];for(let i=0;i<=NS;i++){const u=Math.pow(i/NS,1.15),d=u*2.7*PLEN,p=q.ph-d/STR;J(p,f.a,A);J(p,f.b,B);let x=lerp(A[0],B[0],f.t),yy=lerp(A[1],B[1],f.t),z=lerp(A[2],B[2],f.t);if(PLS)yy*=1-ss(.04,.34,u);if(window.BEBAS&&/^[we]/.test(JN[f.a])){const sg=JN[f.a][1]==='L'?-1:1;x=lerp(x,sg*Math.max(sg*x,.27),ss(-.01,.05,u))} // arms: pass beside the body, not through it
     if(f.sh){ // shoulder: over the cap of the shoulder, then back, a little outward and down so it never crosses the head
      const e=u*L/q.s,a=.35+Math.min(1,e/.20)*1.45,o=Math.max(0,e-.20),s=ss(0,.42,u);x=A[0]+f.sh*(.012+.030*f.sv+.34*s);yy=A[1]*(1-ss(.04,.34,u))+.095*Math.cos(a)-o+e;z=A[2]-.075+.085*Math.sin(a)-.055*f.sv-.46*s}
     if(f.hd!=null){ // head: air that slides over the hair from the forehead and leaves at the back
      const e=u*L*hk/q.s,a=.95+Math.min(1,e/.17)*1.35,r=Math.sin(a)*(1-.25*ss(.2,2,e));x=A[0]+.097*r*Math.cos(f.hd);yy=A[1]+.012+.116*Math.cos(a)-Math.max(0,e-.17)+e;z=A[2]+.004+.124*r*Math.sin(f.hd)}
     const am=(f.sh?.008+.13*ss(.10,.9,u):f.hd!=null?.13*ss(.05,.8,u):f.sp+.115*Math.pow(u,1.2))*.8*(1+go*2)*(PLS?.85:1),hf=PLS?.12:.5,lf=PLS?.62:1,yw=y/ (1+hop*3+go*12)-d,tm=t*2.2;
     x+=am*(Math.sin(yw*3.1*lf+ph+tm*1.1)+hf*Math.sin(yw*7.3+ph*2-tm*1.7));z+=am*(Math.sin(yw*2.6*lf+ph*1.3-tm)+hf*Math.sin(yw*8.1+ph*.7+tm*2.1)+.7*u*(f.hd!=null?hk:1));z=Math.max(z,.03);
     const wx=q.s;pts.push([q.x+q.side[0]*x*wx+q.up[0]*z*wx,q.y+yy*wx-u*L*(f.hd!=null?hk:1),q.z+q.side[2]*x*wx+q.up[2]*z*wx+.02])}
   if(PLS&&f.hd==null)for(let k=0;k<2;k++){const o=pts.map(q=>q.slice());for(let i=1;i<NS;i++){const h=Math.min(i,NS-i,7);for(let c=0;c<3;c++){let v=0;for(let j=i-h;j<=i+h;j++)v+=o[j][c];pts[i][c]=v/(2*h+1)}}}
   for(let i=0;i<=NS;i++){const a=pts[i],b=pts[Math.min(i+1,NS)],c=pts[Math.max(i-1,0)],u=clamp(Math.pow(i/NS,1.15)/f.ln),w=f.w*wd*Math.pow(1-u,.6)*(.55+.45*Math.min(1,u*7));const reps=(i===0?[-1,-1,1]:i===NS?[-1,1,1]:[-1,1]);for(const s of reps){PD.set([a[0],a[1],a[2],b[0]-c[0],b[1]-c[1],b[2]-c[2],s,w,u,f.g*(f.hd!=null?hg:1)*Math.min(1,.05+u*4.5),f.sd,ri],pn*12);pn++}}}})}
