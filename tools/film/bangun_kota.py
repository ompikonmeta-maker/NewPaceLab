# Overture (OSM/Google/Microsoft) -> metric meshes. x east, y north, metres, origin la0,lo0
import os
W=os.environ.get('FILM_KERJA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'_kerja'))+'/'
import xml.etree.ElementTree as ET
import pyarrow.parquet as pq,shapely,numpy as np,json,math,mapbox_earcut as E,time
from scipy.spatial import cKDTree
W_=W; t0=time.time(); la0,lo0=-6.2145,106.816; kx,ky=111320*math.cos(math.radians(la0)),110574
pr=lambda g:shapely.transform(g,lambda c:np.c_[(c[:,0]-lo0)*kx,(c[:,1]-la0)*ky]); rd=lambda f:(lambda T:(T,pr(shapely.from_wkb(T['geometry'].to_numpy(zero_copy_only=False)))))(pq.read_table(W_+f))
GPX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../docs/rute/marathon-btn-jakim-2026.gpx'); r=[(float(q.get('lat')),float(q.get('lon'))) for q in ET.parse(GPX).iter() if q.tag.endswith('trkpt')]; RT=np.array([((o-lo0)*kx,(a-la0)*ky) for a,o in r]); RL=shapely.LineString(RT); rng=np.random.default_rng(7)
def tri(polys):
    V=[];F=[];n=0;own=[]
    for i,p in polys:
        p=shapely.set_precision(p,.01) if False else p
        rs=[np.asarray(p.exterior.coords)[:-1]]+[np.asarray(h.coords)[:-1] for h in p.interiors]
        v=np.vstack(rs); f=E.triangulate_float64(v,np.cumsum([len(q) for q in rs]).astype(np.uint32)).reshape(-1,3)
        if len(f)==0: continue
        V.append(v);F.append(f+n);n+=len(v);own.append(np.full(len(v),i))
    return np.vstack(V).astype(np.float32),np.vstack(F).astype(np.int32),np.concatenate(own)
pl=lambda gs:[(i,q) for i,g in enumerate(gs) if g is not None for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1]
# buildings
T,G=rd('b.pq'); P,PG=rd('p.pq')
f=lambda T,c:np.array([x if x else np.nan for x in T[c].to_pylist()],float)
h,fl=f(T,'height'),f(T,'num_floors'); ar=shapely.area(G); hp=np.array([bool(x) for x in T['has_parts'].to_pylist()])
H=np.where(np.isfinite(h),h,np.where(fl>12,fl*3.9+4,fl*3.6+2)); known=np.isfinite(H)
cen=shapely.get_coordinates(shapely.centroid(G)); big=ar>700
kb=known&big; tr=cKDTree(cen[kb]); d,ix=tr.query(cen,k=5); u=rng.random(len(G))
nb=np.median(H[kb][ix],1); est=np.where(ar<220,3.6+u*4.2,np.where(ar<700,6+u*9,np.clip(nb*(.45+.5*u),7,60)))
H=np.where(known,H,est); base=np.zeros(len(G))
ph=f(P,'height'); pf=f(P,'num_floors'); pH=np.where(np.isfinite(ph),ph,np.where(np.isfinite(pf),pf*3.8,12)); pm=np.nan_to_num(f(P,'min_height'))
gd=dict(zip(T['id'].to_pylist(),range(len(G)))); par=np.array([gd.get(x,-1) for x in P['building_id'].to_pylist()])
hasp=np.unique(par[par>=0]); keep=np.ones(len(G),bool); keep[hasp]=False
allG=np.concatenate([G[keep],PG]); allH=np.concatenate([H[keep],pH]); allB=np.concatenate([base[keep],pm]); allK=np.concatenate([known[keep],np.isfinite(ph)|np.isfinite(pf)])
nm=[(x or{}).get('primary') or '' for x in T['names'].to_pylist()]; allN=[n for n,k in zip(nm,keep) if k]+[(x or{}).get('primary') or '' for x in P['names'].to_pylist()]
allG=shapely.simplify(allG,.4); dr=shapely.distance(allG,RL); c2=shapely.get_coordinates(shapely.centroid(allG))
ok=(allH>allB)&~shapely.is_empty(allG)
_,first=np.unique(np.c_[c2.round(0),allH.round(0)],axis=0,return_index=True); dup=np.ones(len(allG),bool); dup[first]=False; ok&=~dup; print('duplikat',dup.sum()); V,F,own=tri([q for q in pl(allG) if ok[q[0]]])
np.savez(W_+'city.npz',V=V,F=F,own=own,H=allH.astype('f4'),B=allB.astype('f4'),known=allK,dr=dr.astype('f4'),cen=c2.astype('f4'),area=shapely.area(allG).astype('f4'),names=np.array(allN),route=RT)
bg=(shapely.area(allG)>800)&(dr<150); print('gedung',len(allG),'tri atap',len(F),'besar dekat rute',bg.sum(),'tinggi asli',round(allK[bg].mean(),3),round(time.time()-t0),'s',flush=True)
# land
S,SG=rd('s.pq'); cl=np.array([x or '' for x in S['class'].to_pylist()]); W={'motorway':13,'trunk':12,'primary':11,'secondary':9,'tertiary':7,'residential':4.5,'living_street':3.4,'unclassified':5,'service':3.2}
sel=np.array([c in W for c in cl]); mj=np.isin(cl,['motorway','trunk','primary','secondary','tertiary'])
def uni(gs): return shapely.simplify(shapely.union_all(gs),.6)
w=np.array([W.get(c,0) for c in cl]); A=uni(shapely.buffer(SG[mj],w[mj]/2,quad_segs=3)); m=sel&~mj; Bm=uni(shapely.buffer(SG[m],w[m]/2,quad_segs=2,cap_style='square'))
WT,WG=rd('w.pq'); wc=np.array([x or '' for x in WT['class'].to_pylist()]); po=np.isin(shapely.get_type_id(WG),[3,6]); wl={'river':14,'canal':14,'stream':5,'drain':3}
wa=uni(np.concatenate([WG[po],shapely.buffer(WG[~po],np.array([wl.get(c,5) for c in wc[~po]])/2)]))
UT,UG=rd('u.pq'); uc=np.array([x or '' for x in UT['class'].to_pylist()]); print(sorted(set(uc)))
gr=np.isin(uc,['park','garden','golf_course','cemetery','grass','recreation_ground','pitch','village_green','nature_reserve','grave_yard','dog_park'])&np.isin(shapely.get_type_id(UG),[3,6]); ga=uni(UG[gr])
o={}
for k,g in dict(major=A,minor=Bm,water=wa,green=ga).items(): a,b,_=tri(pl([g])); o[k+'V']=a;o[k+'F']=b; print(k,len(b))
import pickle; pickle.dump(dict(major=shapely.to_wkb(A),segs=[(shapely.to_wkb(g),c,(n or{}).get('primary') or '') for g,c,n in zip(SG[sel],cl[sel],np.array(S['names'].to_pylist(),dtype=object)[sel]) if g.distance(RL)<120]),open(W_+'roads.pkl','wb'))
np.savez(W_+'land.npz',**o); print(round(time.time()-t0),'s')
st=[(allN[i],c2[i].round(),round(float(shapely.area(allG[i]))),allH[i]) for i in np.argsort(-shapely.area(allG)) if np.hypot(*(c2[i]-RT[-1]))<500][:4]; mo=[(allN[i],c2[i].round(),round(float(shapely.area(allG[i]))),allH[i]) for i in range(len(allG)) if np.hypot(*(c2[i]-np.array([1230,4320])))<300]; print(st,mo)
for q in('Monumen Nasional','Autograph Tower','Wisma 46','Grand Hyatt Jakarta'): print(q,[(c2[i].round(),allH[i],round(dr[i])) for i,n in enumerate(allN) if n==q])
