"""Further standardize on pre-baseline histories, without using future outcomes for eligibility."""
import sys,numpy as np,pandas as pd
from pathlib import Path
p=Path(sys.argv[1]); dest=Path(__file__).parent
def get(k):return np.load(p/(k+'.npy'),mmap_mode='r')
own,parent,date,kind=map(get,'own parent date kind'.split())
past=np.zeros((32000000,3),dtype='i4')
start=0;rows=[]
for y in range(2019,2023):
 t=(y-2000)*12
 ix=np.flatnonzero((date>=start)&(date<t)&(own>0))
 np.add.at(past,(own[ix],kind[ix]-1),1)
 j=ix[(kind[ix]==2)&(own[ix]==own[parent[ix]])]
 np.add.at(past[:,2],own[j],1)
 d=pd.read_pickle(p/f'panel0_{y}.pkl')
 d=d[d.n.between(6,10)].copy()
 d[['hq','ha','hs']]=past[d.u.values]
 assert (d.est==((d.hq+d.ha)>0)).all()
 assert (d.hs<=d.ha).all()
 rows.append(d)
 start=t
d=pd.concat(rows,ignore_index=True)
d['priorSelf']=(d.hs>0).astype(int)
d['share']=np.select([d.hq+d.ha==0,d.ha==0,d.hq==0,d.ha<d.hq],[0,1,2,3],default=4)
d['time']=pd.cut(d['last'],[-1,5,8,11],labels=False)*3+pd.cut(d.active,[0,2,4,12],labels=False)
d['count']=pd.cut(d.ha,[-1,0,2,5,20,1e9],labels=False)
d['ten']=pd.cut(d.tenure,[-12,11,35,71,10000],labels=False)
d['ret']=d.posts>0;d['ans']=d.answers>0;d['oth']=d.external>0
result=[]
for keys in [[],['share'],['priorSelf'],['priorSelf','share','count','ten'],['priorSelf','share','count','ten','time']]:
 k=['year','est','n']+keys
 g=d.groupby(k+['mix']).agg(N=('u','size'),ret=('ret','mean'),ans=('ans','mean'),oth=('oth','mean')).unstack()
 z=g[g.N.min(axis=1,skipna=False)>=5]
 pool=z.N.sum(axis=1)
 w=pool/pool.groupby(level=[0,1,2]).transform('sum')
 assert abs(w.sum()-40)<1e-6
 delta=[(w*(z[key][1]-z[key][0])).sum()*2.5 for key in ['ret','ans','oth']]
 result.append(['+'.join(keys) or 'base',int(pool.sum()),len(z),*delta])
out=pd.DataFrame(result,columns=['history','retained','cells','return','answer','other'])
print(out);out.to_csv(dest/'history.csv',index=False)

