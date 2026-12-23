// ===== WebGL2 renderer: reflection + shadow mask + MSAA HDR scene + bloom + ACES =====
const cv=document.getElementById('cv'),gl=cv.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:!!window.REC});
const HDR=gl&&gl.getExtension('EXT_color_buffer_float'),FLIN=gl&&gl.getExtension('OES_texture_float_linear');
const COMMON=`uniform mat4 uVP;uniform vec3 uEye;uniform float uN,uT;`;
const SKYF=`vec3 sky(vec3 d){float y=max(d.y*0.+d.z,0.);vec3 h=vec3(.135,.118,.128),z=vec3(.018,.024,.040);vec3 c=mix(h,z,1.-exp(-y*4.2));c+=vec3(.20,.10,.045)*exp(-y*13.)*pow(max(d.y,0.),6.);return mix(vec3(${PAPER.map(v=>v.toFixed(4))}),c,uN);}
vec3 fog(vec3 c,vec3 w){vec3 v=w-uEye;float d=length(v);v/=d;return mix(c,sky(vec3(v.xy,max(v.z,.0))),uN*(1.-exp(-pow(d*.0062,1.5))));}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.55+vn(p*2.1+7.)*.28+vn(p*4.7+3.)*.17;}`;
const H='#version 300 es\nprecision highp float;precision highp int;\n';
const SRC={
 bg:[`out vec2 u;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);u=p;gl_Position=vec4(p,.99999,1.);}`,
  `in vec2 u;out vec4 o;uniform vec3 uR,uU,uF;uniform vec2 uTan;uniform vec3 uEye;uniform float uN,uT;${SKYF}void main(){o=vec4(sky(normalize(uF+uR*u.x*uTan.x+uU*u.y*uTan.y)),1.);}`],
 ground:[`${COMMON}out vec3 vW;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vW=vec3(p.x*900.,uEye.y+p.y*1200.,0.);gl_Position=uVP*vec4(vW,1.);}`,
  `in vec3 vW;out vec4 o;uniform vec3 uEye;uniform float uN,uT;uniform sampler2D uPage,uRef,uSh;uniform vec2 uRes;uniform vec4 uMap;uniform vec4 uRun[2];uniform vec3 uGlow;${SKYF}
  float ln(float x,float w){float f=fwidth(x);return 1.-smoothstep(w-f,w+f,abs(x));}
  void main(){vec2 s=gl_FragCoord.xy/uRes;vec2 pg=vec2((vW.y-uMap.x)/uMap.y,(vW.x-uMap.z)/uMap.w);vec3 day=vec3(${PAPER.map(v=>v.toFixed(4))});if(pg.x>0.&&pg.x<1.&&pg.y>0.&&pg.y<1.)day=texture(uPage,pg).rgb;
   float sh=0.;for(int i=0;i<12;i++){float a=float(i)*2.4,r=sqrt(float(i)+.5)*.0014;sh+=texture(uSh,s+vec2(cos(a),sin(a)*1.6)*r).r;}sh/=12.;
   vec3 v=normalize(vW-uEye);float d=length(vW-uEye);
   vec3 c=day*(1.-sh*.30);
   if(uN>.001){float w=smoothstep(.40,.62,fbm(vW.xy*vec2(.42,.20)));float far=exp(-d*.03);float g=fbm(vW.xy*3.)*far;float road=smoothstep(6.1,5.9,abs(vW.x));
    vec3 b=mix(vec3(.030,.031,.036),vec3(.020,.021,.026),road)*(.75+.5*g)*(1.-.5*w);
    float lane=(ln(abs(vW.x)-5.6,.055)*.55+ln(vW.x,.05)*step(.5,fract(vW.y/7.))*.4);float wk=fract(vW.y/14.+.5);wk=min(wk,1.-wk)*14.;lane+=(1.-smoothstep(.03,.03+fwidth(vW.y)*1.5+.01,wk))*step(abs(vW.x),5.6)*.35*far;b+=lane*vec3(.62,.63,.66)*.55;
    vec3 L=vec3(0.);for(int i=0;i<2;i++){vec2 q=vW.xy-uRun[i].xy;q.y*=.55;L+=(i==0?vec3(.10,.28,1.):vec3(1.,.36,.08))*exp(-dot(q,q)*.16)*uRun[i].w;}b+=b*L*7.+L*.012;
    float fr=.045+.955*pow(1.-max(-v.z,0.),5.);fr=mix(fr,1.,.10);vec2 nz=(vec2(fbm(vW.xy*vec2(5.,2.)+uT*.0),fbm(vW.xy*vec2(5.,2.)+9.))-.5)*mix(.055,.012,w)*min(1.,9./d);
    vec3 rf=textureLod(uRef,s+nz,mix(3.4,.6,w)).rgb;b=b*(1.-sh*.45)+min(rf,vec3(3.))*fr*mix(.38,1.,w);b=fog(b,vW);c=mix(c,b,uN);}
   o=vec4(c,1.);}`],
 box:[`layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;layout(location=2) in vec4 iO;layout(location=3) in vec4 iX;layout(location=4) in vec4 iY;layout(location=5) in vec4 iZ;layout(location=6) in vec4 iC;${COMMON}uniform vec4 uProj;
  out vec3 vW,vN,vL,vD;out vec3 vC;flat out vec4 vE;void main(){vec3 p=iO.xyz+iX.xyz*aP.x+iY.xyz*aP.y+iZ.xyz*aP.z;vL=aP;vD=vec3(length(iX.xyz),length(iY.xyz),length(iZ.xyz));vN=aN;vec3 n=aN.x*iX.xyz/vD.x+aN.y*iY.xyz/max(vD.y,1e-4)+aN.z*iZ.xyz/max(vD.z,1e-4);vN=normalize(n);if(uProj.w>0.){p.xy-=uProj.xy*p.z;p.z=0.;}vW=p;vC=iC.rgb;vE=vec4(iO.w,iX.w,iY.w,iZ.w);gl_Position=uVP*vec4(p,1.);}`,
  `in vec3 vW,vN,vL,vD;in vec3 vC;flat in vec4 vE;out vec4 o;uniform vec3 uEye;uniform float uN,uT,uMask;${SKYF}
  void main(){if(uMask>0.){o=vec4(vE.w==1.?mix(1.,vE.y>0.?.0:.0,uN):1.);return;}int k=int(vE.w+.5);vec3 n=normalize(vN),v=normalize(uEye-vW);if(dot(n,v)<0.)n=-n;vec3 L=normalize(vec3(-.35,-.45,.82));float df=max(dot(n,L),0.);
   if(k==3){o=vec4(vC*vE.x*vE.z,1.);return;}
   vec3 q=vL*vD,e=min(q,vD-q);vec3 an=abs(vN);float fx;
   if(k==1){vec3 dc=mix(vec3(.80,.80,.785),vC,vE.y>.5?1.:.30);dc*=mix(1.,.62+.44*df,smoothstep(0.,1.,vD.x-.3));
    vec3 lm=min(vL,1.-vL)*vD;vec3 fw=fwidth(vL*vD);float t=.085;vec3 ed=1.-smoothstep(vec3(t)-fw*.0,vec3(t)+fw*1.5+.001,lm);vec3 fl=fwidth(vL);ed*=vec3(fl.x>1e-6?1.:0.,fl.y>1e-6?1.:0.,fl.z>1e-6?1.:0.);float m=max(ed.x,max(ed.y,ed.z));
    float fr=pow(1.-abs(dot(n,v)),3.);float hg=vL.z;vec3 nc=vC*(.10+.10*hg+.35*fr)+sky(reflect(-v,n))*(.10+.5*fr);float na=.17+.12*fr+.07*(1.-hg);vec3 ec=vC*(1.6+1.2*hg)+.04;float far=clamp(1.-length(vW-uEye)/210.,.25,1.);nc=mix(nc,ec,m*far);na=mix(na,1.,m*far);nc=fog(nc,vW);float fa=mix(1.,na,uN);o=vec4(mix(dc,nc,uN)*fa,fa);return;}
   vec3 c=vC;if(k==0){float hz=vL.z*vE.y;float l=fract(hz/vE.x);l=min(l,1.-l)*vE.x;float w=fwidth(hz)*1.2+.035;float ln=(1.-smoothstep(.0,w,l-.03))*step(an.z,.5)*step(.3,hz);float top=smoothstep(vE.y-.14-fwidth(hz),vE.y-.10,hz)*step(an.z,.5);
     c=vC*(.16+.55*df+.35*vL.z*step(an.z,.5))+sky(reflect(-v,n))*.10;c+=vC*(.12+.30*pow(1.-abs(dot(n,v)),3.));c+=vec3(.8)*ln*.55+(vC*.5+.5)*top*2.2;if(vN.z>.5)c=vC*1.5+.05;}
   if(k==2)c=vC*(.5+df)+sky(reflect(-v,n))*(.05+.4*pow(1.-abs(dot(n,v)),4.));
   o=vec4(fog(c,vW),1.);}`],
 cap:[`layout(location=0) in vec4 aP;layout(location=2) in vec4 iA;layout(location=3) in vec4 iB;layout(location=4) in vec4 iC;${COMMON}uniform vec4 uProj;out vec3 vW,vN;out vec4 vC;
  void main(){vec3 ax=iB.xyz-iA.xyz;float l=length(ax);ax=l>1e-4?ax/l:vec3(0,0,1);vec3 u=normalize(cross(ax,abs(ax.z)<.9?vec3(0,0,1):vec3(1,0,0))),v=cross(ax,u);vec3 n=u*aP.x+v*aP.y+ax*aP.z;vec3 p=mix(iA.xyz,iB.xyz,aP.w)+n*mix(iA.w,iB.w,aP.w);if(uProj.w>0.){p.xy-=uProj.xy*p.z;p.z=0.;}vW=p;vN=n;vC=iC;gl_Position=uVP*vec4(p,1.);}`,
  `in vec3 vW,vN;in vec4 vC;out vec4 o;uniform vec3 uEye;uniform float uN,uT,uMask;uniform vec4 uRun[2];${SKYF}
  void main(){if(uMask>0.){o=vec4(1.);return;}vec3 n=normalize(vN),v=normalize(uEye-vW),L=normalize(vec3(-.45,-.55,.70));if(vC.a>.5){float f=max(dot(n,v),0.);o=vec4(vC.rgb*(.5+.6*f),1.);return;}
   float w=dot(n,L)*.5+.5;vec3 c=vC.rgb;float fr=pow(1.-max(dot(n,v),0.),3.);vec3 h=normalize(L+v);float sp=pow(max(dot(n,h),0.),48.);
   vec3 day=c*mix(.62,1.08,smoothstep(.1,.95,w))+sp*.10;vec3 nt=c*(.10+.62*w*w)+vec3(.62,.70,.9)*fr*.42+c*fr*.8+sp*.35+sky(reflect(-v,n))*.10;nt+=c*max(-n.y,0.)*.35;nt*=mix(.55,1.,smoothstep(0.,.5,vW.z));o=vec4(fog(mix(day,nt,uN),vW),1.);}`],
 pl:[`layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;${COMMON}out vec4 vD;flat out float vR;out float vS;void main(){vec3 d=normalize(vec3(a0.w,a1.xy)+vec3(1e-5,-1e-5,0.));vec3 s=normalize(cross(d,uEye-a0.xyz));vec3 p=a0.xyz+s*a1.z*a1.w;p.z=max(p.z,.015);vD=vec4(a1.z,a2.xyz);vR=a2.w;vS=a1.w;gl_Position=uVP*vec4(p,1.);}`,
  `in vec4 vD;flat in float vR;in float vS;out vec4 o;uniform float uN,uT;uniform vec3 uHot[2],uEnd[2];float h(float x){return fract(sin(x*91.7)*4375.5);}float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
  void main(){float r=abs(vD.x),u=vD.y;int k=int(vR+.5);float core=pow(max(1.-r*2.1,0.),1.4),halo=pow(1.-r,2.2);float fl=.55+.9*n1(u*9.-uT*3.+vD.w*50.)*n1(u*3.+uT*1.3+vD.w*20.);float fade=pow(1.-u,1.3);vec3 c=mix(uHot[k],uEnd[k],smoothstep(0.,.8,u));vec3 hot=mix(vec3(1.),uHot[k],smoothstep(.05,.55,u));
   float I=vD.z*fade*fl;vec3 e=(c*halo*1.5+hot*core*2.6)*I;float day=1.-uN;float a=clamp(I*(halo*.75+core*.6),0.,1.);vec3 dc=mix(c,vec3(1.),core*.55*(1.-u))*a;o=vec4(mix(e,dc,day),a*mix(.12,1.,day));}`],
 tx:[`${COMMON}uniform vec3 uO,uRt,uUp;uniform vec4 uQ;out vec2 vU;out vec3 vW;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1);vU=vec2(p.x,1.-p.y);vW=uO+uRt*(uQ.x+p.x*uQ.y)+uUp*(uQ.z+p.y*uQ.w);gl_Position=uVP*vec4(vW,1.);}`,
  `in vec2 vU;in vec3 vW;out vec4 o;uniform sampler2D uTex;uniform vec4 uCol;uniform vec3 uEye;uniform float uN,uT,uVid;${SKYF}void main(){if(uVid>0.){vec3 c=texture(uTex,vU).rgb;o=vec4(mix(vec3(2.4,2.3,2.2),c*1.05,uCol.a)*uVid,1.);return;}float a=texture(uTex,vU).a*uCol.a;float f=exp(-pow(length(vW-uEye)*.0062,1.5));o=vec4(uCol.rgb*a*f,a);}`],
 down:[`out vec2 u;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);u=p*.5+.5;gl_Position=vec4(p,0.,1.);}`,
  `in vec2 u;out vec4 o;uniform sampler2D uTex;uniform vec2 uP;uniform float uTh;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec2 d=vec2(i%2,i/2)*2.-1.;vec3 c=min(texture(uTex,u+d*uP).rgb,vec3(9.));if(uTh>0.){float l=max(c.r,max(c.g,c.b));c*=max(l-uTh,0.)/max(l,.001);}s+=c;}o=vec4(s*.25,1.);}`],
 up:[null,`in vec2 u;out vec4 o;uniform sampler2D uTex;uniform vec2 uP;void main(){vec3 s=texture(uTex,u).rgb*4.;for(int i=0;i<4;i++){vec2 d=vec2(i%2,i/2)*2.-1.;s+=texture(uTex,u+d*uP).rgb*2.;}for(int i=0;i<4;i++){float a=float(i)*1.5708;s+=texture(uTex,u+vec2(cos(a),sin(a))*uP*2.).rgb;}o=vec4(s/16.,1.);}`],
 comp:[null,`in vec2 u;out vec4 o;uniform sampler2D uTex,uB;uniform float uN,uT,uW,uAsp;
  vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}vec3 enc(vec3 c){return mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));}
  void main(){vec3 c=texture(uTex,u).rgb,b=texture(uB,u).rgb;vec2 q=(u-.5)*vec2(uAsp,1.)/max(uAsp,1.);float vg=1.-uN*.55*smoothstep(.22,.75,length(q));vec3 n=aces((c+b*.16)*1.15*vg);vec3 d=clamp(c+b*.02*uN,0.,1.);vec3 r=enc(mix(d,n,uN));float g=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+uT*7.)*43758.5)-.5;r+=g*.018*uN;r=mix(r,vec3(1.),uW);o=vec4(r,1.);}`]};
const P={};for(const k in SRC){const mk=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,H+s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(k+': '+gl.getShaderInfoLog(x));return x};const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,SRC[k][0]||SRC.down[0]));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,SRC[k][1]));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(k+': '+gl.getProgramInfoLog(p));const U={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name;U[n.replace('[0]','')]=gl.getUniformLocation(p,n)}P[k]={p,U}}
const buf=(d,u=gl.STATIC_DRAW)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,u);return b},vao=()=>{const v=gl.createVertexArray();gl.bindVertexArray(v);return v},attr=(l,n,s,o,d=0)=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,s*4,o*4);gl.vertexAttribDivisor(l,d)};
const inst=(stride)=>{const b=gl.createBuffer();return{b,stride,n:0,set(a){gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.DYNAMIC_DRAW);this.n=a.length/stride}}};
const none=vao();
// cube
const cu=[];for(let a=0;a<3;a++)for(const s of[0,1]){const b=(a+1)%3,c=(a+2)%3,q=(i,j)=>{const p=[0,0,0];p[a]=s;p[b]=i;p[c]=j;const n=[0,0,0];n[a]=s*2-1;return[...p,...n]};const w=s?[[0,0],[1,0],[1,1],[0,0],[1,1],[0,1]]:[[0,0],[1,1],[1,0],[0,0],[0,1],[1,1]];for(const[i,j]of w)cu.push(...q(i,j))}
const mkBox=()=>{const v=vao();buf(new Float32Array(cu));attr(0,3,6,0);attr(1,3,6,3);const I=inst(20);gl.bindBuffer(gl.ARRAY_BUFFER,I.b);for(let i=0;i<5;i++)attr(2+i,4,20,i*4,1);return{v,I}},BX=mkBox(),BG=mkBox();
// capsule: unit sphere split at the equator
const cs=[],SG=20,RG=8,sp=(i,j,e)=>{const a=i/SG*TAU,t=(e?j/RG:-j/RG)*Math.PI/2;return[Math.cos(a)*Math.cos(t),Math.sin(a)*Math.cos(t),Math.sin(t),e]};for(let i=0;i<SG;i++){for(const e of[0,1])for(let j=0;j<RG;j++){const A=sp(i,j,e),B=sp(i+1,j,e),C=sp(i+1,j+1,e),D=sp(i,j+1,e);cs.push(...(e?[A,B,C,A,C,D]:[A,C,B,A,D,C]).flat())}const A=sp(i,0,0),B=sp(i+1,0,0),C=sp(i+1,0,1),D=sp(i,0,1);cs.push(...[A,B,C,A,C,D].flat())}
const CP=(()=>{const v=vao();buf(new Float32Array(cs));attr(0,4,4,0);const I=inst(12);gl.bindBuffer(gl.ARRAY_BUFFER,I.b);for(let i=0;i<3;i++)attr(2+i,4,12,i*4,1);return{v,I,n:cs.length/4}})();
const PV=vao(),PB_=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,PB_);gl.bufferData(gl.ARRAY_BUFFER,PD.byteLength,gl.DYNAMIC_DRAW);for(let i=0;i<3;i++)attr(i,4,12,i*4);gl.bindVertexArray(null);
const tex=(src,o={})=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,o.srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,src);const wr=gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wr);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wr);if(o.mip!==false){gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);const e=gl.getExtension('EXT_texture_filter_anisotropic');if(e)gl.texParameterf(gl.TEXTURE_2D,e.TEXTURE_MAX_ANISOTROPY_EXT,8)}else gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);return t};
const TC={},label=(s,big)=>{const k=s;if(TC[k])return TC[k];const c=document.createElement('canvas'),x=c.getContext('2d'),f=112,ft=`700 ${f}px Inter,"Segoe UI",Roboto,system-ui,sans-serif`;x.font=ft;x.letterSpacing='-2px';const w=Math.ceil(x.measureText(s).width)+24;c.width=w;c.height=160;x.font=ft;x.letterSpacing='-2px';x.fillStyle='#fff';x.textBaseline='alphabetic';x.fillText(s,12,118);return TC[k]={t:tex(c),w}};
// targets
let W=0,HH=0,RT={};function target(w,h,o={}){const f=gl.createFramebuffer(),t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);const F_=HDR?gl.RGBA16F:gl.RGBA8,lv=o.mip?Math.floor(Math.log2(Math.max(w,h)))+1:1;gl.texStorage2D(gl.TEXTURE_2D,lv,F_,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,o.mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);let d=null;if(o.depth){d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d)}return{f,t,w,h,free(){gl.deleteFramebuffer(f);gl.deleteTexture(t);d&&gl.deleteRenderbuffer(d)}}}
function resize(w,h){if(w===W&&h===HH)return;W=w;HH=h;cv.width=w;cv.height=h;ASP=w/h;for(const k in RT)RT[k].free();RT={};RT.ref=target(w>>1,h>>1,{mip:1,depth:1});RT.sh=target(w>>1,h>>1);RT.main=target(w,h);for(let i=0;i<5;i++)RT['b'+i]=target(Math.max(2,w>>(i+1)),Math.max(2,h>>(i+1)));
 const f=gl.createFramebuffer(),c=gl.createRenderbuffer(),d=gl.createRenderbuffer(),s=Math.min(4,gl.getParameter(gl.MAX_SAMPLES));gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.bindRenderbuffer(gl.RENDERBUFFER,c);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,s,HDR?gl.RGBA16F:gl.RGBA8,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,c);gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,s,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);
 RT.ms={f,w,h,free(){gl.deleteFramebuffer(f);gl.deleteRenderbuffer(c);gl.deleteRenderbuffer(d)}}}
let pageTex=null,vidTex=null;const vid=document.getElementById('vid'),VS=30.35;
const use=(k,o)=>{const{p,U}=P[k];gl.useProgram(p);for(const n in o){const l=U[n],v=o[n];if(l==null||v==null)continue;if(typeof v==='number')gl.uniform1f(l,v);else if(v.length===16)gl.uniformMatrix4fv(l,false,v);else if(v.length===2)gl.uniform2fv(l,v);else if(v.length===3)gl.uniform3fv(l,v);else if(v.length===4)gl.uniform4fv(l,v);else if(v.length===6)gl.uniform3fv(l,v);else gl.uniform4fv(l,v)}return U};
const bindT=(k,n,u,t)=>{gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(P[k].U[n],u)};
const HOT=[...RUN[0].hot,...RUN[1].hot],EN=[...RUN[0].end,...RUN[1].end];
let glass=[],solid=[];
function scene(vp,c,t,n,mirror){const e=mirror?[c.e[0],c.e[1],-c.e[2]]:c.e,G={uVP:vp,uEye:e,uN:n,uT:t,uProj:[0,0,0,0],uMask:0};
 gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);
 if(solid.n){use('box',G);gl.bindVertexArray(BX.v);gl.drawArraysInstanced(gl.TRIANGLES,0,36,BX.I.n)}
 use('cap',{...G,uRun:c.run});gl.bindVertexArray(CP.v);gl.drawArraysInstanced(gl.TRIANGLES,0,CP.n,CP.I.n);
 if(t>VS-1.6&&t<45&&vidTex){const U=use('tx',{...G,uO:[-6,END+.12,.125],uRt:[1,0,0],uUp:[0,0,1],uQ:[0,12,0,6.75],uVid:1,uCol:[1,1,1,ss(VS-.4,VS+.5,t)]});bindT('tx','uTex',0,vidTex);gl.bindVertexArray(none);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
 use('box',G);gl.bindVertexArray(BG.v);gl.enable(gl.CULL_FACE);if(n>.02){gl.depthMask(false);gl.cullFace(mirror?gl.BACK:gl.FRONT);gl.drawArraysInstanced(gl.TRIANGLES,0,36,BG.I.n)}gl.depthMask(true);gl.cullFace(mirror?gl.FRONT:gl.BACK);gl.drawArraysInstanced(gl.TRIANGLES,0,36,BG.I.n);gl.disable(gl.CULL_FACE);gl.depthMask(false);
 use('tx',{...G,uVid:0});gl.bindVertexArray(none);for(const[s,p,rt,up,h,a,al,em,col]of txt){if(s==='tag'||a<.004)continue;const L=label(s),k=h/112,w=L.w*k,cc=col?col.map(lin):[1,1,1];const U=P.tx.U;gl.uniform3fv(U.uO,p);gl.uniform3fv(U.uRt,rt);gl.uniform3fv(U.uUp,up);gl.uniform4f(U.uQ,al<0?-12*k:-w/2,w,-82*k,160*k);gl.uniform4f(U.uCol,cc[0]*em,cc[1]*em,cc[2]*em,a);bindT('tx','uTex',0,L.t);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
 if(pn){use('pl',{...G,uHot:HOT,uEnd:EN});gl.bindVertexArray(PV);gl.drawArrays(gl.TRIANGLE_STRIP,0,pn)}
 gl.depthMask(true);gl.disable(gl.BLEND)}
function draw(t){if(t<45&&t>=T.end+.02&&vidTex&&t<44.99){/* camera is parked in front of the gate: same picture, video moves on */}
 const n=night(t),c=camera(t);build(t);plasma(t);const r0=runner(RUN[0],t),r1=runner(RUN[1],t),go=t<45?1:0;c.run=[r0.x,r0.y,0,n*go,r1.x,r1.y,0,n*go];
 // split boxes, glass far to near
 const g=[],s=[];for(let i=0;i<box.length;i+=20)(box[i+15]===1?g:s).push(i);g.sort((a,b)=>Math.hypot(box[b]-c.e[0],box[b+1]-c.e[1])-Math.hypot(box[a]-c.e[0],box[a+1]-c.e[1]));const take=l=>{const o=new Float32Array(l.length*20);l.forEach((i,k)=>{for(let j=0;j<20;j++)o[k*20+j]=box[i+j]});return o};BX.I.set(take(s));BG.I.set(take(g));solid.n=s.length;CP.I.set(cap);if(pn){gl.bindBuffer(gl.ARRAY_BUFFER,PB_);gl.bufferSubData(gl.ARRAY_BUFFER,0,PD,0,pn*12)}
 const near=Math.max(.15,c.e[2]*.08),pj=persp(c.v,ASP,near,2400),vw=view(c.e,c.b),VP=mm(pj,vw),MZ=new Float32Array([1,0,0,0,0,1,0,0,0,0,-1,0,0,0,0,1]),tan=[Math.tan(c.v/2)*ASP,Math.tan(c.v/2)],bg=(m)=>({uR:m?[c.b[0][0],c.b[0][1],-c.b[0][2]]:c.b[0],uU:m?[c.b[1][0],c.b[1][1],-c.b[1][2]]:c.b[1],uF:m?[-c.b[2][0],-c.b[2][1],c.b[2][2]]:mul(c.b[2],-1),uTan:tan,uEye:c.e,uN:n,uT:t});
 // shadow mask
 gl.bindFramebuffer(gl.FRAMEBUFFER,RT.sh.f);gl.viewport(0,0,RT.sh.w,RT.sh.h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);const S={uVP:VP,uEye:c.e,uN:n,uT:t,uProj:[-.42,-.5,0,1],uMask:1};if(n<.98){use('box',S);gl.bindVertexArray(BG.v);gl.drawArraysInstanced(gl.TRIANGLES,0,36,BG.I.n)}use('cap',S);gl.bindVertexArray(CP.v);gl.drawArraysInstanced(gl.TRIANGLES,0,CP.n,CP.I.n);
 // reflection
 gl.bindFramebuffer(gl.FRAMEBUFFER,RT.ref.f);gl.viewport(0,0,RT.ref.w,RT.ref.h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);if(n>.02){gl.disable(gl.DEPTH_TEST);use('bg',bg(true));gl.bindVertexArray(none);gl.drawArrays(gl.TRIANGLES,0,3);scene(mm(VP,MZ),c,t,n,true);gl.bindTexture(gl.TEXTURE_2D,RT.ref.t);gl.generateMipmap(gl.TEXTURE_2D)}
 // scene
 gl.bindFramebuffer(gl.FRAMEBUFFER,RT.ms.f);gl.viewport(0,0,W,HH);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);use('bg',bg(false));gl.bindVertexArray(none);gl.drawArrays(gl.TRIANGLES,0,3);
 gl.enable(gl.DEPTH_TEST);gl.depthMask(true);use('ground',{uVP:VP,uEye:c.e,uN:n,uT:t,uRes:[W,HH],uMap:[pgy(0),1400*K,pgx(0),787.5*K],uRun:c.run});bindT('ground','uPage',0,pageTex);bindT('ground','uRef',1,RT.ref.t);bindT('ground','uSh',2,RT.sh.t);gl.bindVertexArray(none);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
 scene(VP,c,t,n,false);gl.bindFramebuffer(gl.READ_FRAMEBUFFER,RT.ms.f);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,RT.main.f);gl.blitFramebuffer(0,0,W,HH,0,0,W,HH,gl.COLOR_BUFFER_BIT,gl.NEAREST);
 // bloom
 gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.bindVertexArray(none);let src=RT.main;for(let i=0;i<5;i++){const d=RT['b'+i];gl.bindFramebuffer(gl.FRAMEBUFFER,d.f);gl.viewport(0,0,d.w,d.h);use('down',{uP:[.5/src.w,.5/src.h],uTh:i?0:.85});bindT('down','uTex',0,src.t);gl.drawArrays(gl.TRIANGLES,0,3);src=d}
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);for(let i=4;i>0;i--){const d=RT['b'+(i-1)],s=RT['b'+i];gl.bindFramebuffer(gl.FRAMEBUFFER,d.f);gl.viewport(0,0,d.w,d.h);use('up',{uP:[1/s.w,1/s.h]});bindT('up','uTex',0,s.t);gl.drawArrays(gl.TRIANGLES,0,3)}gl.disable(gl.BLEND);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W,HH);const wh=t>=45?1-ss(45,46.1,t):ss(44.2,45,t);use('comp',{uN:n,uT:t,uW:wh,uAsp:ASP});bindT('comp','uTex',0,RT.main.t);bindT('comp','uB',1,RT.b0.t);gl.drawArrays(gl.TRIANGLES,0,3)}
