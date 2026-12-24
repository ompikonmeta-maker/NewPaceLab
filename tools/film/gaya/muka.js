// Painted faces: 200 x 200 mm seen from the front, origin = head centre. who 0 taofik, 1 reza
// lv 0: full face; 1: no eyes, no mouth; 2: also no brows
const muka=(who,lv=0)=>{const S=2048,c=document.createElement('canvas');c.width=c.height=S;const x=c.getContext('2d'),k=S/200;x.setTransform(k,0,0,-k,S/2,S*.35);let sd=who*77+5;const R=(a=0,b=1)=>{sd=(sd*16807)%2147483647;return a+(b-a)*sd/2147483647};
 const HR='#2a2023',LN='#5b2f2a';x.lineCap='round';x.lineJoin='round';
 const P=(f,o)=>{x.beginPath();f();if(o.fill){x.fillStyle=o.fill;x.fill()}if(o.line){x.strokeStyle=o.line;x.lineWidth=o.w;x.stroke()}};
 // stroke that starts thick and ends in a point
 const hair=(a,b,d,L,w,col)=>{const X=Math.cos(d),Y=Math.sin(d),q=R(-.18,.18);x.fillStyle=col;x.beginPath();x.moveTo(a-Y*w,b+X*w);x.quadraticCurveTo(a+X*L*.5-Y*(w+q*L),b+Y*L*.5+X*(w+q*L),a+X*L,b+Y*L);x.quadraticCurveTo(a+X*L*.5+Y*(w-q*L),b+Y*L*.5-X*(w-q*L),a+Y*w,b-X*w);x.fill()};
 const ex=who?34.5:36.5,ey=who?-10:-11,ew=who?16.5:18,eu=who?7.6:9.8,ed=who?6.0:7.9,ir=who?7.4:8.9;
 for(const s of[-1,1]){x.save();x.translate(s*ex,ey);x.scale(s,1); // +x = outwards
  // warm shade in the socket, crease, eye white, iris, lashes
  let g;if(!lv){g=x.createRadialGradient(-4,3,1,-4,3,20);g.addColorStop(0,'rgba(168,92,70,.30)');g.addColorStop(1,'rgba(168,92,70,0)');x.fillStyle=g;x.fillRect(-24,-18,48,40);
  const lid=()=>{x.moveTo(-ew,-2.2);x.bezierCurveTo(-ew*.72,eu*.75,-ew*.25,eu*1.18,ew*.20,eu*1.06);x.bezierCurveTo(ew*.62,eu*.92,ew*.88,eu*.40,ew,.6)},low=()=>{x.bezierCurveTo(ew*.72,-ed*.95,ew*.1,-ed*1.35,-ew*.45,-ed*.92);x.bezierCurveTo(-ew*.75,-ed*.62,-ew*.9,-3.4,-ew,-2.2)};
  x.save();x.beginPath();lid();low();x.closePath();x.fillStyle='#fdfbfa';x.fill();x.clip();
  const ix=-.8*s*0+(-.6),iy=.4;g=x.createLinearGradient(0,iy+ir,0,iy-ir);g.addColorStop(0,'#1a1114');g.addColorStop(.5,'#3a2422');g.addColorStop(1,'#7d5140');P(()=>x.ellipse(ix,iy,ir*.92,ir,0,0,7),{fill:g,line:'#170e11',w:1});P(()=>x.ellipse(ix,iy,ir*.45,ir*.5,0,0,7),{fill:'#0d080a'});
  P(()=>x.rect(-20,eu*.55,40,9),{fill:'rgba(70,48,80,.30)'});P(()=>x.ellipse(ix-s*ir*.36,iy+ir*.38,ir*.27,ir*.30,0,0,7),{fill:'#fff'});P(()=>x.ellipse(ix+s*ir*.36,iy-ir*.45,ir*.13,ir*.13,0,0,7),{fill:'rgba(255,255,255,.85)'});x.restore();
  P(()=>{lid();x.bezierCurveTo(ew*.90,eu*.75,ew*.62,eu*1.28,ew*.18,eu*1.40);x.bezierCurveTo(-ew*.3,eu*1.42,-ew*.75,eu*.85,-ew,-2.2)},{fill:'#1d1214'});for(let i=0;i<3;i++)hair(ew*(.80+.08*i),eu*(.62-.24*i),.55-.12*i,3.4,.5,'#1d1214');
  P(()=>{x.moveTo(-ew*.55,-ed*.96);x.bezierCurveTo(0,-ed*1.42,ew*.6,-ed*1.0,ew*.92,-.4)},{line:'rgba(80,42,40,.75)',w:.55});P(()=>{x.moveTo(-ew*.80,eu*.98);x.bezierCurveTo(-ew*.3,eu*1.82,ew*.5,eu*1.72,ew*.98,eu*.72)},{line:'rgba(110,58,48,.8)',w:.6});
  if(who){for(const d of[0,1])P(()=>{x.moveTo(ew+3,-1.5-d*2.6);x.lineTo(ew+7,-1-d*3.8)},{line:'rgba(130,70,55,.6)',w:.45});P(()=>{x.moveTo(-ew*.5,-ed-3.2);x.quadraticCurveTo(2,-ed-5.6,ew*.7,-ed-2.6)},{line:'rgba(130,70,55,.5)',w:.5})}
  }
  // brow
  if(lv<2){  const by=(who?eu+9.5:29)+(lv?who?5:2:0),bh=(who?5.4:6.2)*(lv?1.35:1);P(()=>{x.moveTo(-18,by-3.2);x.bezierCurveTo(-10,by+1.8,4,by+bh,17,by-.5);x.lineTo(19.5,by-3.2);x.bezierCurveTo(8,by-1.2+bh*.25,-6,by-1.5,-17.5,by-3.4-bh*.62);x.closePath()},{fill:HR});for(let i=0;i<16;i++)hair(-18+i*2.1,by-3.6+i*.16,1.15-i*.055,R(4,6.5)*(who?.8:1),.5,HR)}
  x.restore()}
 // nose: one side in shade, tip and nostrils
 P(()=>{x.moveTo(8,-4);x.bezierCurveTo(6,-16,8,-28,13,-39);x.bezierCurveTo(16,-45,11,-49,7,-47.5);x.bezierCurveTo(4,-38,3,-20,5,-4);x.closePath()},{fill:'rgba(178,98,72,.30)'});
 P(()=>{x.moveTo(12.5,-37);x.bezierCurveTo(16.5,-42,15,-48,10.5,-48)},{line:LN,w:.8});P(()=>{x.moveTo(-12,-39);x.bezierCurveTo(-15,-43,-14,-47,-10.5,-47.5)},{line:'rgba(91,47,42,.7)',w:.6});P(()=>{x.moveTo(3,-50.5);x.quadraticCurveTo(6,-52.5,9,-49.5)},{line:LN,w:1.0});P(()=>{x.moveTo(-3,-50.5);x.quadraticCurveTo(-6,-52.5,-9,-49.5)},{line:LN,w:.9});
 // open smile
 if(!lv){ const mw=who?23.5:29,my=who?-68:-66,mh=who?12:15;P(()=>{x.moveTo(-mw,my+2.6);x.quadraticCurveTo(0,my-3.0,mw,my+2.6);x.bezierCurveTo(mw*.72,my-mh,-mw*.72,my-mh,-mw,my+2.6)},{fill:'#6d2b2b'});
 x.save();x.beginPath();x.moveTo(-mw*.93,my+1.7);x.quadraticCurveTo(0,my-3.2,mw*.93,my+1.7);x.bezierCurveTo(mw*.66,my-mh*.80,-mw*.66,my-mh*.80,-mw*.93,my+1.7);x.fillStyle='#fffdfb';x.fill();x.clip();P(()=>x.rect(mw*.45,my-20,30,30),{fill:'rgba(150,160,200,.20)'});for(const q of[-15,-9.5,-4.6,0,4.6,9.5,15])P(()=>{x.moveTo(q,my-2.6);x.lineTo(q,my-4.8)},{line:'rgba(150,130,150,.45)',w:.35});x.restore();
 P(()=>{x.moveTo(-mw-1,my+3.2);x.quadraticCurveTo(0,my-3.0,mw+1,my+3.2)},{line:'#4a2020',w:1.15});P(()=>{x.moveTo(-mw,my+2.6);x.bezierCurveTo(-mw*.72,my-mh,mw*.72,my-mh,mw,my+2.6)},{line:'#7a3a33',w:.75});P(()=>{x.moveTo(-8,my-mh-3.4);x.quadraticCurveTo(0,my-mh-5.6,8,my-mh-3.4)},{line:'rgba(150,75,62,.85)',w:1})}
 if(!who&&!lv)for(const s of[-1,1])P(()=>{x.moveTo(s*16,-44);x.bezierCurveTo(s*24,-49,s*31,-55,s*33,-64)},{line:'rgba(150,80,62,.55)',w:.6});
 if(!who){ // thin moustache and goatee
  if(!lv)for(const s of[-1,1])for(let i=0;i<34;i++){const t=i/33,a=s*(2.5+t*27),b=-58.5-1.5*Math.sin(t*3)-t*t*6;hair(a+R(-.6,.6),b+R(-.6,.9),-Math.PI/2+s*(.35+t*.55),R(3.6,6),.27,'rgba(42,32,35,.85)')}
 }else{ // full beard: solid with ragged edges; moustache joined to it
  const ed=[[-100,-30],[-74,-34],[-60,-43],[-47,-54],[-36,-62],[-31,-68],[-29,-80],[-24,-90],[-12,-95],[0,-93],[12,-95],[24,-90],[29,-80],[31,-68],[36,-62],[47,-54],[60,-43],[74,-34],[100,-30]];P(()=>{x.moveTo(-100,-150);ed.forEach(p=>x.lineTo(...p));x.lineTo(100,-150);x.closePath()},{fill:HR});
  for(let i=0;i<ed.length-1;i++){const[a,b]=ed[i],[d,e]=ed[i+1],n=Math.ceil(Math.hypot(d-a,e-b)/1.0);for(let j=0;j<n;j++){const t=j/n,X=a+(d-a)*t,Y=b+(e-b)*t,an=Math.atan2(e-b,d-a)+Math.PI/2;hair(X-Math.cos(an)*1.5,Y-Math.sin(an)*1.5,an+R(-.5,.5),R(2.5,5.5),.55,HR)}}
  for(const s of[-1,1]){P(()=>{x.moveTo(s*1.5,-55.5);x.bezierCurveTo(s*12,-53,s*25,-56,s*31,-67);x.lineTo(s*33,-80);x.lineTo(s*27.5,-76);x.bezierCurveTo(s*25,-66,s*14,-62.5,s*1.5,-63.5);x.closePath()},{fill:HR});for(let i=0;i<46;i++){const t=i/45,X=s*(1.5+t*30),Y=-56-t*t*9;hair(X,Y-1,-Math.PI/2+s*(.35+.5*t),R(6,9.5)*(1-.2*t)*(lv?.55:1),.55,HR);hair(X,Y-1.5,Math.PI/2+s*R(-.2,.7),R(1.8,3.6),.42,HR)}}
  for(let i=0;i<26;i++){if(lv)break;const X=R(-7,7);hair(X,-86-Math.abs(X)*.5,-Math.PI/2,R(6,11),.5,HR)}
 }
 return c};
// Stubble wrapped around the head: u = angle -110..110 deg from the front, v = height 0..-140 mm. jaw = height of the jaw edge per angle, measured on the mesh
const janggut=jaw=>{const W=3072,H=1536,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');let sd=91;const R=(a=0,b=1)=>{sd=(sd*16807)%2147483647;return a+(b-a)*sd/2147483647};
 const sx=W/220,sy=H/140,E=a=>{const p=(a+110)/220*(jaw.length-1),i=Math.min(jaw.length-2,Math.floor(p));return(jaw[i]+(jaw[i+1]-jaw[i])*(p-i))*1000},sm=(a,b,v)=>{v=Math.max(0,Math.min(1,(v-a)/(b-a)));return v*v*(3-2*v)};
 const up=a=>{a=Math.abs(a);return 15+9*sm(8,34,a)-13*sm(36,66,a)+6*sm(80,100,a)},den=a=>{a=Math.abs(a);return 1-.55*sm(34,62,a)-.25*sm(66,96,a)},K=1.22; // K: mm of arc per degree at the jaw
 for(let k=0;k<2100;k++){const a=R(-104,104),e=E(a),q=Math.pow(R(),1.35),y=e-16+(up(a)+14)*q,r=9;const X=(a+110)*sx,Y=-y*sy;const g=x.createRadialGradient(0,0,0,0,0,1);const al=.050*den(a)*(1-q*.6);g.addColorStop(0,`rgba(92,62,58,${al})`);g.addColorStop(1,'rgba(92,62,58,0)');x.save();x.translate(X,Y);x.scale(r/K*sx,r*.8*sy);x.fillStyle=g;x.fillRect(-1,-1,2,2);x.restore()}
 for(let k=0;k<7600;k++){const a=R(-104,104);if(R()>den(a))continue;const e=E(a),q=Math.pow(R(),1.5),y=e-15+(up(a)+15)*q,L=R(2.2,4.2)*(.65+.35*den(a)),d=-Math.PI/2-Math.sign(a)*R(-.1,.45)*Math.min(1,Math.abs(a)/20),w=.17;
  const X0=(a+110)*sx,Y0=-y*sy,mx=sx/K,X1=X0+Math.cos(d)*L*mx,Y1=Y0-Math.sin(d)*L*sy;x.fillStyle=`rgba(40,30,33,${(R(.45,.9)*(1-q*.35)).toFixed(2)})`;x.beginPath();x.moveTo(X0-w*mx,Y0);x.quadraticCurveTo((X0+X1)/2+R(-.4,.4)*mx,(Y0+Y1)/2,X1,Y1);x.quadraticCurveTo((X0+X1)/2+w*mx,(Y0+Y1)/2,X0+w*mx,Y0);x.fill()}
 return c};
