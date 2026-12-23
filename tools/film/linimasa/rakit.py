"""Build the single-file film page: python rakit.py KERJA OUT.html
KERJA holds fc.json (dashboard data), page.png (dashboard top without bars and runners), pose.json, jakarta.webm"""
import sys,json,base64,os
K,O=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__)); rd=lambda p:open(p,encoding='utf-8').read(); b64=lambda p,m:'data:%s;base64,'%m+base64.b64encode(open(p,'rb').read()).decode()
D=json.load(open(K+'/fc.json')); P=json.load(open(K+'/pose.json')); BL='Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split(); tg=lambda s:f"{int(s[8:])} {BL[int(s[5:7])-1]}"
LB={'LOMBA 10K':'10K','LOMBA HALF MARATHON':'Half','MARATON':'42K'}
F=dict(now=D['now'],weeks=D['weeks'],plan=D['pl'],actual=[{str(m):k for m,k in a} for a in D['ac']],phases=D['ph'],events=[dict(ms=e['ms'],label=LB.get(e['event'],e['event']),date=tg(e['date'])) for e in D['ev']],pose=P['pose'],joints=P['joints'],**D['film'])
s=rd(H+'/halaman.html')
for k,v in{'/*VIDEO*/':b64(K+'/jakarta.webm','video/webm'),'/*PAGE*/':b64(K+'/page.png','image/png'),'/*DATA*/':json.dumps(F,separators=(',',':'),ensure_ascii=False),'/*FILM*/':rd(H+'/film.js'),'/*RENDER*/':rd(H+'/render.js')}.items():
    assert s.count(k)==1,k; s=s.replace(k,v)
open(O,'w',encoding='utf-8').write(s); print(O,round(len(s)/1e6,2),'MB')
