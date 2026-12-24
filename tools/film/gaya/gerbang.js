// Milestone gates over the road. style: 'balon' (inflatable race arch), 'umbul' (bent bamboo, cloth, tall flags), 'cahaya' (arch of light). Loaded after gaya.js
const GB=[],GP={};{const mk=(vs,fs)=>{const c=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,H+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o};const p=gl.createProgram();gl.attachShader(p,c(gl.VERTEX_SHADER,vs));gl.attachShader(p,c(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const U={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i),k=a.name.replace('[0]','');U[k]={l:gl.getUniformLocation(p,a.name),t:a.type}}return{p,U}};
P.gate=mk(LIB+`layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;layout(location=2) in vec3 aC;layout(location=3) in vec2 aU;layout(location=4) in float aK;out vec3 vW,vN,vC;out vec2 vU;flat out float vK;void main(){vec3 p=aP;vN=aN;float k=aK,w=k==2.?aU.x:k==4.?.18+.82*aU.y:k==6.?1.:k==7.?aU.y:0.;if(w>0.){float g=(.80+.20*sin(uT*.7+aP.y*.23))*(1.+(k==2.?1.0:2.2)*exp(-pow((aP.y-uGust)*.16,2.)));float a=k==4.||k==6.?p.x*1.55-uT*2.6:k==2.?w*4.4+aU.y*2.4-uT*3.6+aP.y*1.7+sign(aP.x)*1.3:uT*2.3+p.x*3.+p.z*2.;float A=k==7.?.10:.13;float d=(sin(a)+.45*sin(a*2.3+uT*1.7))*w*A*g;p.y+=d;p.x+=k==7.?d*.8:0.;if(k==4.){vN=normalize(vN+vec3(-cos(a)*1.55*w*A*g*sign(vN.y),0.,0.));p.z+=aU.y*aU.y*.05*sin(a*.8+1.)*g;}if(k==2.){vN=normalize(vN+vec3(-cos(a)*4.4,0.,-cos(a)*1.3)*w*A*g*.62*sign(vN.y));p.z+=w*g*(.075*sin(a-.9)+.05*sin(uT*1.25+aP.y));p.x+=w*g*.05*sin(a*.5+uT*.6);}}vW=p;vC=aC;vU=aU;vK=aK;gl_Position=uVP*vec4(p,1.);}`,
LIB+`in vec3 vW,vN,vC;in vec2 vU;flat in float vK;out vec4 o;uniform sampler2D uTex;void main(){int k=int(vK+.5);vec3 v=normalize(uEye-vW),n=normalize(vN);if(dot(n,v)<0.)n=-n;vec3 c=vC;
 if(k==4||k==5){vec4 q=texture(uTex,vec2(uEye.y>vW.y?1.-vU.x:vU.x,vU.y));c=pow(q.rgb,vec3(2.2));if(q.a<.5)discard;}
 if(k==3){o=vec4(fog(c,vW),1.);return;}
 float nl=dot(n,uSun),sh=shadow(vW,n*2.);float l=smoothstep(.0,.10,nl)*sh;vec3 r=c*mix(SHAC*1.18,SUNC,l);
 if(k==2||k==4||k>5){float bk=max(dot(-n,uSun),0.);r=mix(r,c*SUNC*.92,smoothstep(.05,.5,bk)*.55);r*=.94+.10*smoothstep(-.4,.7,nl);}
 if(k==1||k==5){float s=dot(n,normalize(uSun+v));r+=smoothstep(.955,.975,s)*.30*SUNC*sh;r*=mix(vec3(.84,.86,.95),vec3(1.),smoothstep(-.55,-.35,nl));}
 if(k==1){float f=abs(fract(vU.x)-.5)*2.;r*=1.-.30*smoothstep(.95,.985,f);r*=1.-.10*smoothstep(.72,.98,f);}
 float e=1.-abs(dot(n,v));if(k<=1){r=mix(r,c*vec3(.20,.20,.34),smoothstep(.86,.93,e)*.75);r+=smoothstep(.62,.72,e)*(1.-smoothstep(.80,.86,e))*smoothstep(-.1,.4,dot(n,normalize(uSun-v*.4)))*mix(vec3(.40),vec3(1.1,.6,.35),uD);}
 o=vec4(fog(r,vW),1.);}`);}
const gateDraw=sp=>{for(const g of GB){const u=g.up||0,V=G.uVP;gl.bindVertexArray(g.v);if(sp)use('flat',{uPos:[0,0,u,1]});else{if(u)G.uVP=mm(V,new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,u,1]));use('gate',{uTex:g.t})}gl.drawArrays(gl.TRIANGLES,0,g.n);G.uVP=V}}; // g.up: a gate still rising out of the ground
// ---- mesh helpers: vertex = pos3 normal3 colour3 uv2 kind
const nrm=v=>{const l=Math.hypot(...v)||1;return v.map(q=>q/l)},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function sheet(O,f,nu,nv,col,kind,uv=(u,v)=>[u,v]){const g=[],e=1e-3;for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){const u=i/nu,v=j/nv,p=f(u,v),a=f(u+e,v),b=f(u-e,v),c=f(u,v+e),d=f(u,v-e);g.push([...p,...nrm(crs(sub(a,b),sub(c,d))),...(typeof col==='function'?col(u,v):col),...uv(u,v),kind])}for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=i*(nv+1)+j,b=a+nv+1;for(const q of[a,b,b+1,a,b+1,a+1])O.push(...g[q])}}
// round tube along a curve that lies (nearly) in the plane of the gate
function tube(O,p,r,n,m,col,kind,uv){const e=4e-3;sheet(O,(u,v)=>{const c=p(u),t=nrm(sub(p(u+e),p(u-e))),N=nrm(crs(t,[0,1,0])),B=crs(t,N),a=v*Math.PI*2,R=r(u);return[0,1,2].map(i=>c[i]+R*(Math.cos(a)*N[i]+Math.sin(a)*B[i]))},n,m,col,kind,uv)}
const L3=h=>hex(h),GC={biru:'#2f7de0',jingga:'#f5823c',putih:'#fbf8f2',tua:'#1f3f86'};
const TEMA={Ramadan:['#0e7c72','#3cb79c'],Rebuild:['#3f6fd6','#7ab0f2'],Marathon:['#7a4fc4','#c07ad0'],Taper:['#d07a3a','#f2b56a'],Absorb:['#3b86a8','#86c9d8'],Build:['#2a62c0','#5f9cec']};
const ikon=(x,s,cx,cy,r,col)=>{x.save();x.translate(cx,cy);x.fillStyle=x.strokeStyle=col;x.lineCap='round';x.lineJoin='round';if(s==='Ramadan'){x.beginPath();x.arc(0,0,r,.6,Math.PI*2-.6,false);x.arc(r*.42,0,r*.76,Math.PI*2-.82,.82,true);x.fill();x.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?r*.12:r*.30;x.lineTo(r*.62+Math.cos(a)*q,Math.sin(a)*q)}x.fill()}
 else if(s==='Rebuild'){x.lineWidth=r*.16;x.beginPath();x.moveTo(0,r*.9);x.quadraticCurveTo(0,0,0,-r*.1);x.stroke();for(const k of[-1,1]){x.beginPath();x.moveTo(0,k<0?r*.25:-r*.05);x.bezierCurveTo(k*r*.2,-r*.7+(k<0?r*.3:0),k*r*.8,-r*.8+(k<0?r*.3:0),k*r*.95,-r*.75+(k<0?r*.3:0));x.bezierCurveTo(k*r*.95,-r*.1+(k<0?r*.3:0),k*r*.5,r*.15+(k<0?r*.3:0),0,k<0?r*.25:-r*.05);x.fill()}}
 else if(s==='lomba'){x.lineWidth=r*.13;x.beginPath();x.arc(0,r*.28,r*.62,0,7);x.stroke();x.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?r*.16:r*.38;x.lineTo(Math.cos(a)*q,r*.28+Math.sin(a)*q)}x.fill();x.lineWidth=r*.22;for(const k of[-1,1]){x.beginPath();x.moveTo(k*r*.24,-r*.32);x.lineTo(k*r*.52,-r*1.0);x.stroke()}}
 else{x.lineWidth=r*.2;for(const k of[-.45,.2]){x.beginPath();x.moveTo(r*k,-r*.6);x.lineTo(r*(k+.5),0);x.lineTo(r*k,r*.6);x.stroke()}}x.restore()};
// painted banner. cloth=true: batik border and torn-free scalloped edge
function kain(g,W,H,cloth){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d'),T=g.big?[GC.biru,GC.jingga]:TEMA[g.a]||TEMA.Build;let gr=x.createLinearGradient(0,0,W,H*.35);if(g.big){gr.addColorStop(0,'#1f5fc4');gr.addColorStop(.40,'#2f7de0');gr.addColorStop(.62,'#8f6fc0');gr.addColorStop(.82,'#f0803c');gr.addColorStop(1,'#f7a04e')}else{gr.addColorStop(0,T[0]);gr.addColorStop(1,T[1])}x.fillStyle=gr;x.fillRect(0,0,W,H);
 // kawung: four petals around a dot
 const s=H/ (cloth?4.2:5);x.save();x.globalAlpha=cloth?.17:.11;x.fillStyle='#fff';for(let i=-1;i<W/s+1;i++)for(let j=-1;j<H/s+1;j++){const X=(i+(j%2?.5:0))*s,Y=j*s;for(let k=0;k<4;k++){x.save();x.translate(X,Y);x.rotate(Math.PI/4+k*Math.PI/2);x.beginPath();x.ellipse(s*.27,0,s*.22,s*.105,0,0,7);x.fill();x.restore()}x.beginPath();x.arc(X,Y,s*.035,0,7);x.fill()}x.restore();
 // brush strokes of light
 x.save();x.globalCompositeOperation='soft-light';for(let i=0;i<9;i++){x.fillStyle=i%2?'rgba(255,255,255,.35)':'rgba(20,30,90,.22)';x.beginPath();const y=H*(i/8-.1);x.moveTo(-20,y);x.bezierCurveTo(W*.3,y-H*.25,W*.6,y+H*.3,W+20,y-H*.05);x.lineTo(W+20,y+H*.05);x.bezierCurveTo(W*.6,y+H*.38,W*.3,y-H*.12,-20,y+H*.07);x.fill()}x.restore();
 // border
 const b=H*.055;x.strokeStyle='rgba(255,250,238,.95)';x.lineWidth=H*.022;x.strokeRect(b,b,W-2*b,H-2*b);if(cloth){x.fillStyle='rgba(255,250,238,.95)';for(let X=b*1.9;X<W-b*1.6;X+=H*.085)for(const[Y,d]of[[b*1.35,1],[H-b*1.35,-1]]){x.beginPath();x.moveTo(X-H*.028,Y);x.lineTo(X+H*.028,Y);x.lineTo(X,Y+d*H*.045);x.fill()}}
 // words
 x.fillStyle='#fffaf0';x.textAlign='left';x.textBaseline='alphabetic';const f=H*(g.b?.50:.62);x.font=`800 ${f}px Inter,"Segoe UI",sans-serif`;x.letterSpacing=(-f*.03)+'px';const w=x.measureText(g.a).width,r=H*.17,gap=H*.16,x0=(W-(w+2*r+gap))/2,by=H*(g.b?.565:.70);x.shadowColor='rgba(12,30,90,.55)';x.shadowBlur=H*.05;x.shadowOffsetY=H*.012;x.fillText(g.a,x0+2*r+gap,by);x.shadowColor='rgba(12,30,90,.35)';ikon(x,g.big?'lomba':g.a,x0+r,by-f*.34,r,'#fffaf0');
 if(g.b){x.font=`600 ${H*.155}px Inter,"Segoe UI",sans-serif`;x.letterSpacing='1px';x.textAlign='center';x.fillText(g.b,W/2,H*.80);const q=x.measureText(g.b).width/2+H*.12;x.lineWidth=H*.012;x.strokeStyle='rgba(255,250,240,.8)';for(const k of[-1,1]){x.beginPath();x.moveTo(W/2+k*q,H*.75);x.lineTo(W/2+k*(q+H*.55),H*.75);x.stroke()}}
 return tex(c)}
const even=f=>{const N=600,T=[0];let q=f(0);for(let i=1;i<=N;i++){const c=f(i/N);T.push(T[i-1]+Math.hypot(c[0]-q[0],c[2]-q[2]));q=c}const L=T[N],g=u=>{if(u<=0||u>=1)return[f(u<=0?0:1)[0],q[1],u<=0?u*L:(1-u)*L];let a=0,b=N;while(b-a>1){const m=a+b>>1;T[m]<u*L?a=m:b=m}return f((a+(u*L-T[a])/(T[b]-T[a]||1))/N)};g.L=L;return g};
const arc=(a,h,p,y)=>even(arc0(a,h,p,y));const arc0=(a,h,p,y)=>u=>{const f=Math.PI*(1-u),c=Math.cos(f),s=Math.max(0,Math.sin(Math.min(Math.PI,Math.max(0,f)))); // superellipse, feet on the ground
 return[a*Math.sign(c)*Math.pow(Math.abs(c),p),y,h*Math.pow(s,p)]};
function gerbang(style,list){GB.length=0;let seed=7;const R=(a=0,b=1)=>{seed=(seed*16807)%2147483647;return a+(b-a)*seed/2147483647};
 for(const g of list){const O=[],y=g.y,big=g.big,put=t=>{const v=vao();buf(new Float32Array(O));attr(0,3,12,0);attr(1,3,12,3);attr(2,3,12,6);attr(3,2,12,9);attr(4,1,12,11);GB.push({v,n:O.length/12,t})};const T=TEMA[g.a]||TEMA.Build,W=L3(GC.putih),cL=L3(big?GC.biru:T[0]),cR=L3(big?GC.jingga:T[1]);
 if(style==='balon'){const a=6.75,h=big?8.6:7.6,r=big?.62:.40,A=arc(a,h,.62,y),N=big?26:30;const seg=u=>Math.floor(u*N),col=u=>{const i=seg(Math.min(.9999,Math.max(0,u)));return i<N*.31?(i%4===3?W:cL):i>=N*.69?((N-1-i)%4===3?W:cR):W};
   tube(O,A,u=>r*(1-.085*Math.pow(Math.abs(2*((u*N)%1)-1),6))*(u<.02||u>.98?1.12:1),N*8,22,u=>col(u),1,(u,v)=>[u*N,v]);
   // panel hangs under the crown and follows its curve
   const ph=big?2.3:1.75,u0=.5-(big?3.6:3.1)/A.L,u1=1-u0;sheet(O,(u,v)=>{const p=A(u0+(u1-u0)*u),k=1-Math.pow(2*u-1,2);return[p[0]*(1-.07*v),y-.20-.16*Math.sin(v*Math.PI)*(.4+.6*k),p[2]-r*.82-v*(ph-.10*(1-k))]},56,10,W,5,(u,v)=>[u,v]);
   // lines and pennants to the roadside
   for(const s of[-1,1])for(const[dy,k]of[[-4.6,0],[4.6,1]]){const p0=A(s<0?.30:.70),p1=[s*8.9,y+dy,.1],ln=u=>[0,1,2].map(i=>p0[i]+(p1[i]-p0[i])*u-(i===2?1.1*4*u*(1-u)*.35:0));tube(O,ln,()=>.018,20,5,L3('#e9edf6'),0);if(!k)for(let i=1;i<13;i++){const u=i/13.5,q=ln(u),d=nrm(sub(ln(u+.01),q)),cc=[W,cL,cR][i%3],wv=R(-.25,.25);sheet(O,(a,b)=>{const w=.17*(1-b);return[q[0]+d[0]*w*(2*a-1)+b*.10*wv,q[1]+d[1]*w*(2*a-1)+b*b*wv*.5,q[2]+d[2]*w*(2*a-1)-b*.46]},3,4,cc,2)}}
   for(const s of[-1,1])tube(O,u=>[s*a,y,-.02+u*.34],u=>r*1.45*(1-.1*u),2,20,L3('#33437a'),0);
   put(kain(g,1536,Math.round(1536*ph/(big?7.2:6.2)),false))}
 if(style==='umbul'){const h=big?8.9:7.6,bam=L3('#d9b46a'),bam2=L3('#a87f3e');
   const pole=(x0,y0,H_,bend,s,r0)=>u=>[x0-s*bend*Math.pow(Math.max(0,u),2.6),y0,H_*(u-.16*Math.pow(Math.max(0,u),3.4))];
   for(const s of[-1,1]){const Pp=pole(s*6.9,y,h*1.12,3.3,s,.1);tube(O,Pp,u=>.105*(1-.72*u)*(1+.10*Math.pow(Math.abs(2*((u*13)%1)-1),14)),130,10,u=>((u*13)%1)>.95?bam2:bam,0);
    // woven coconut leaf hanging from the tip
    const tip=Pp(1);for(let i=0;i<9;i++){const ln=1.0+.16*i%.5,ph=i*.7,wd=.055;const q=[tip[0]+(i-4)*.035,tip[1]+(i%3-1)*.05,tip[2]-.05-i*.02];sheet(O,(a,b)=>[q[0]+(a-.5)*wd*(1-b*.7)+Math.sin(b*5+ph)*.10*b,q[1]-b*.18+Math.cos(b*4+ph)*.05,q[2]-b*ln],2,10,L3(i%2?'#cfe08a':'#a9cc62'),7)}sheet(O,(a,b)=>{const w=.20*Math.sin(Math.PI*Math.min(1,b*1.02));return[tip[0]+(a-.5)*w*2,tip[1]-.03,tip[2]-1.15-b*.62]},8,10,(a,b)=>Math.abs(a-.5)+Math.abs(b-.5)<.30?cR:L3('#f3e6b0'),2);
    // long flag along the pole
    const u0=.20,u1=.80,wf=big?1.15:.95;sheet(O,(a,b)=>{const q=Pp(u0+(u1-u0)*b),w=wf*(.55+.45*Math.sin(Math.PI*Math.min(1,.12+b*.86)));return[q[0]+s*(.07+a*w),q[1]-.05+.17*a*Math.sin(b*9+a*2.6+s),q[2]-a*.32-.10*a*Math.sin(b*7+1)]},10,48,(a,b)=>a<.09||a>.91?W:Math.abs(((b*9+a*.8)%1)-.5)<.07?W:mix3(cL,cR,b*.9+.05),2)}
   // cloth between the poles
   const bw=big?4.9:4.2,bh=big?2.55:1.95,zt=big?7.35:6.2;const F=(u,v)=>{const x=(2*u-1)*bw,sg=.34*(1-Math.pow(2*u-1,2));return[x*(1-.018*v),y-.03+.14*Math.sin(u*17+v*2.2)*(.35+.65*v)+.10*Math.sin(u*7.-v*3.),zt-sg-v*bh*(1+.03*Math.sin(u*21))]};sheet(O,F,120,20,W,4,(u,v)=>[u,v]);
   for(const s of[-1,1])for(const v of[0,.98]){const e=F(s<0?0:1,v),Pp=pole(s*6.9,y,h*1.12,3.3,s,.1);let bu=0,bd=9;for(let i=0;i<=100;i++){const q=Pp(i/100),d=Math.abs(q[2]-(e[2]+(v?-.35:.35)));if(d<bd&&i<96){bd=d;bu=i/100}}const q=Pp(bu);tube(O,u=>[0,1,2].map(i=>e[i]+(q[i]-e[i])*u-(i===2?.12*4*u*(1-u):0)),()=>.020,10,5,L3('#f5ead0'),0)}
   // fringe
   for(let i=0;i<64;i++){const u=(i+.5)/64,q=F(u,1);sheet(O,(a,b)=>[q[0]+(a-.5)*.07,q[1]+b*.03*Math.sin(i),q[2]-b*.20],1,2,L3('#fff3cf'),6)}
   // row of smaller flags on both sides
   for(const s of[-1,1])for(let k=1;k<=(big?4:2);k++)for(const d of[-1]){const yy=y+d*k*3.6,H2=4.6,cc=k%2?cL:cR,Pp=pole(s*7.15,yy,H2,-1.1,s,.05);tube(O,Pp,u=>.042*(1-.6*u),30,7,bam,0);sheet(O,(a,b)=>{const q=Pp(.30+.68*b),w=.72*(.35+.65*Math.sin(Math.PI*(.10+.80*b)));return[q[0]+s*(-.03)-s*a*w,q[1]+.12*a*Math.sin(b*8+k*2+a*2),q[2]-a*.20]},8,26,(a,b)=>a>.88||b<.05?W:Math.abs(b-.42)<.035||Math.abs(b-.52)<.02?W:cc,2)}
   put(kain(g,1536,Math.round(1536*bh/(2*bw)),true))}
 if(style==='cahaya'){const h=big?8.7:7.4,a=6.75,mk=c=>mul(c,1);const n=big?5:3,PA=arc(a,h,.80,y);for(let k=0;k<n;k++){const ph=k*2.1,fr=2.2+k*.45,am=(big?.46:.32)*(k?1:.35),B=arc(a,h,.80,y),wd=[.17,.085,.065,.05,.04][k];
    const Q=u=>{const p=B(u),e=Math.sin(Math.PI*Math.min(1,Math.max(0,u))),q=nrm([p[0],0,p[2]+1.5]),o=am*Math.sin(u*Math.PI*2*fr+ph)*e;return[p[0]+q[0]*o,y+am*1.2*Math.cos(u*Math.PI*2*fr+ph)*e,Math.max(.02,p[2]+q[2]*o)]};
    tube(O,Q,u=>wd*(.25+.75*Math.pow(Math.sin(Math.PI*Math.min(1,Math.max(0,u))),.6))*(.75+.25*Math.sin(u*31+ph)),150,8,u=>{const m=ss(.30,.70,u),c=mix3(cL,cR,m),w=Math.pow(Math.max(0,Math.sin(u*Math.PI*6+ph*2)),10);return mul(mix3(c,[1,1,1],(k?.12:.55)+.4*w),k?1.35:1.75)},3)}
    // petals of light
    for(let i=0;i<(big?90:46);i++){const u=R(.04,.96),p=PA(u),d=R(-1,1),q=[p[0]+d*1.1+R(-.3,.3),y+R(-1.6,1.2),Math.max(.15,p[2]+R(-1.4,.7))],s=R(.025,.07),t=R(0,6.28),c=mul(mix3(mix3(cL,cR,u),[1,1,1],R(.25,.8)),R(1.1,2.0));sheet(O,(A,b)=>{const w=s*Math.sin(Math.PI*b),X=(A-.5)*w*1.3,Z=(b-.5)*s*2.4;return[q[0]+X*Math.cos(t)-Z*Math.sin(t),q[1]+X*.6,q[2]+X*Math.sin(t)+Z*Math.cos(t)]},2,5,c,3)}
    put(tex((()=>{const c=document.createElement('canvas');c.width=c.height=4;return c})()));
    const z=big?5.3:4.7;T3(g.a,[0,y-.3,z],big?2.1:1.5,1,1.5);if(g.b)T3(g.b,[0,y-.3,z-(big?1.05:.80)],big?.62:.50,1,1.1)}
 }}
const {_op}={_op:opaque};opaque=function(o,sp){_op(o,sp);if(!(sp&&GB.cahaya))gateDraw(sp)};
// every gate of the timeline: a race close to the start of a phase carries that phase on its second line, so two cloths never overlap
const gateList=t=>{const ry=at(RY,Math.min(t,TW)),R=F.events.filter(e=>e.ms>NOW&&e.ms<F.weeks).map(e=>({y:wy(e.ms)+WK*.18,a:e.label,b:e.date,big:true})),L=[...R];if(t>27)L.push({y:END,a:'42K',b:F.events.find(e=>e.ms===F.weeks)?.date||'',big:true});
 for(const p of F.phases.slice(1)){const y=wy(p.a)-WK/2,n=R.find(r=>Math.abs(r.y-y)<WK*.6);if(n)n.b+=' · lalu '+p.name;else L.push({y,a:p.name,b:'minggu '+p.a+' – '+p.b})}return L.filter(g=>g.y>ry-30&&g.y<ry+190)};
window.TANPA=true;let _key='';const _world=world;world=t=>{const w=_world(t);if(t>=45||t<5){GB.length=0;_key='';return w}const st=window.GAYA||'umbul',l=gateList(t),k=st+JSON.stringify(l);GB.cahaya=st==='cahaya';if(k!==_key||GB.cahaya){_key=k;gerbang(st,l)}return w};
for(const n of['kota','kotasenja']){const f=S[n];S[n]=async()=>{const o=await f();GB.length=0;_key='';return o}}
S.gerbang=()=>{const gy=wy(31)+WK*.18,t=25.4,w=world(t);if(!GB.cahaya)txt.length=0;const e=[.45,gy-13.6,1.0];w(e);meadow(gy-17);LF.set([]);return{e,to:[.05,gy,3.75],fov:.90,sun:[.52,-.35,.62],az:26,fog:.0024,t,water:1,men:shift(men(t),t,gy-7.6,[-1.5,1.6]),sc:[0,gy+4,0],sr:44,dusk:0}};
S.gerbangsenja=()=>{const o=S.gerbang();return{...o,sun:[-.20,.95,.17],az:4,dusk:1,fog:.0030}};
