// Reads dist/dashboard-demo.html -> KERJA/fc.json (plan, km, phases, events) and KERJA/page.png (top of the page without bars and runners).
// Rough version: lamp, session, estimate and "now" are typed from the demo page of 23 Dec; in the dashboard they must come from DATA.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),K=process.env.FILM_KERJA||__dirname+'/../_kerja';fs.mkdirSync(K,{recursive:true});
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:2.5});await p.goto('file://'+path.resolve(__dirname,'../../../dist/dashboard-demo.html'));await p.waitForTimeout(500);await p.keyboard.press('Escape');await p.waitForTimeout(5000);
const D=await p.evaluate(()=>({pl:DATA.athletes.map(a=>a.plan.map(q=>[q.ms,q.km,q.down?1:0])),ac:DATA.athletes.map(a=>a.weeks.map(q=>[q.ms,q.km])),ph:DATA.phases,ev:DATA.all_events}));
await p.addStyleTag({content:'.wkcol i,.pair.duel{visibility:hidden!important}'});await p.waitForTimeout(400);await p.screenshot({path:K+'/page.png',clip:{x:0,y:0,width:1400,height:787.5}});
D.now=27;D.weeks=51;D.film={fast:0,names:['Taofik','Reza'],est:['4:07','4:52'],sisa:172,sesi:'Sabtu, 19 Desember',light:[{name:'Taofik',lamp:2,rows:[['HRV 60',0],['Tidur 6:02',0],['Body Battery 61',0]]},{name:'Reza',lamp:1,rows:[['HRV 45',0],['Tidur 6:15',0],['Body Battery 47',1]]}],duel:[['7:14 /km','148 bpm','165 spm'],['8:23 /km','151 bpm','169 spm']]};
fs.writeFileSync(K+'/fc.json',JSON.stringify(D));await b.close()})()
