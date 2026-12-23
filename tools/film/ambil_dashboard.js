const {chromium}=require('playwright');const fs=require('fs'),K=process.env.FILM_KERJA||__dirname+'/_kerja';(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:2});await p.goto('file://'+require('path').resolve(__dirname,'../../dist/dashboard-demo.html')+'');await p.waitForTimeout(1200);await p.keyboard.press('Escape');await p.waitForTimeout(1500);
const o=await p.evaluate(()=>({w:DATA.athletes.map(a=>a.weeks.slice(-3)),pl:DATA.athletes[0].plan.slice(0,2),ph:DATA.phases,ev:DATA.all_events,est:DATA.athletes.map(a=>[a.est.sec,a.est.from]),pb:DATA.athletes.map(a=>a.pb),td:DATA.athletes.map(a=>a.today),all:DATA.athletes.map(a=>({plan:a.plan,weeks:a.weeks}))}));
fs.writeFileSync(K+'/tl.json',JSON.stringify(o));;
await p.screenshot({path:K+'/d2.png',clip:{x:0,y:0,width:1400,height:1400*9/16}});
await b.close()})()
