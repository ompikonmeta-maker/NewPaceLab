import os
W=os.environ.get('FILM_KERJA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'_kerja'))+'/'
import sys,io,re,urllib.request,urllib.parse,json,concurrent.futures as cf,time
import pyarrow.parquet as pq, pyarrow as pa
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'; R='release/2026-12-16.0/'
BB=(106.755,-6.300,106.915,-6.130)
def get(u,h={}):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=60).read()
        except Exception as e:
            if k==4: raise
            time.sleep(1+k)
class F(io.RawIOBase):
    def __init__(s,key,size): s.u=B+urllib.parse.quote(key,safe='/='); s.n=size; s.p=0; s.t=None
    def readable(s):return True
    def seekable(s):return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def tell(s):return s.p
    def read(s,n=-1):
        if n<0:n=s.n-s.p
        if n==0:return b''
        a=s.p
        if s.t is None and a+n>=s.n-600000 and n<600000:
            st=max(0,s.n-600000); s.t=(st,get(s.u,{'Range':f'bytes={st}-{s.n-1}'}))
        if s.t and a>=s.t[0]: d=s.t[1][a-s.t[0]:a-s.t[0]+n]
        else: d=get(s.u,{'Range':f'bytes={a}-{a+n-1}'})
        s.p+=len(d); return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
def keys(t):
    x=get(B+'?list-type=2&max-keys=1000&prefix='+urllib.parse.quote(R+t+'/',safe='/=')).decode()
    return [(k,int(z)) for k,z in re.findall(r'<Key>([^<]*)</Key>.*?<Size>(\d+)</Size>',x)]
def scan(ks):
    f=pq.ParquetFile(F(*ks)); m=f.metadata; hit=[]
    ix={m.schema.column(i).path:i for i in range(m.num_columns)}
    for g in range(m.num_row_groups):
        r=m.row_group(g); s=lambda c:r.column(ix['bbox.'+c]).statistics
        if s('xmin').min<=BB[2] and s('xmax').max>=BB[0] and s('ymin').min<=BB[3] and s('ymax').max>=BB[1]: hit.append(g)
    return f,hit
def run(t,cols,out):
    t0=time.time(); ks=keys(t); tabs=[]
    with cf.ThreadPoolExecutor(24) as ex:
        res=[(f,g) for f,h in ex.map(scan,ks) for g in h]
    print(t,len(ks),'file; grup cocok',len(res),round(time.time()-t0),'s',flush=True)
    def rd(a):
        f,g=a; have=[c for c in cols if c in f.schema_arrow.names]
        q=pq.ParquetFile(F_re(f)).read_row_group(g,columns=have) if False else f.read_row_group(g,columns=have)
        b=q.column('bbox').combine_chunks(); import pyarrow.compute as pc
        fl=lambda c:pc.struct_field(b,c)
        m=pc.and_(pc.and_(pc.less_equal(fl('xmin'),BB[2]),pc.greater_equal(fl('xmax'),BB[0])),pc.and_(pc.less_equal(fl('ymin'),BB[3]),pc.greater_equal(fl('ymax'),BB[1])))
        return q.filter(m)
    by={}
    for f,g in res: by.setdefault(id(f),[]).append((f,g))
    with cf.ThreadPoolExecutor(8) as ex:
        for L in ex.map(lambda v:[rd(a) for a in v],by.values()): tabs+=L
    T=pa.concat_tables(tabs,promote_options='permissive'); pq.write_table(T,W+out); print(out,T.num_rows,round(time.time()-t0),'s',flush=True)
J={'b':('theme=buildings/type=building',['id','geometry','bbox','height','num_floors','names','class','subtype','sources','roof_shape','facade_color','has_parts'],'b.pq'),
'p':('theme=buildings/type=building_part',['id','geometry','bbox','height','min_height','num_floors','building_id','names'],'p.pq'),
's':('theme=transportation/type=segment',['id','geometry','bbox','names','class','subtype'],'s.pq'),
'w':('theme=base/type=water',['id','geometry','bbox','names','class','subtype'],'w.pq'),
'u':('theme=base/type=land_use',['id','geometry','bbox','names','class','subtype'],'u.pq')}
import os
os.makedirs(W,exist_ok=True); run(*J[sys.argv[1]])
