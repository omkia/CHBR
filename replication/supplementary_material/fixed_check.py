"""Independently recover controls, including accounts with only one answer, and resample entire accounts."""
import sys
import numpy as np,pandas as pd
from pathlib import Path
p=Path(sys.argv[1]); dest=Path(__file__).parent
def get(k):return np.load(p/(k+'.npy'),mmap_mode='r')
own,parent,date,kind,first=map(get,'own parent date kind first'.split())
blocks=[]
for year in range(2019,2023):
 t=(year-2000)*12
 ids=np.flatnonzero((date>=t)&(date<t+24)&(own>0))
 base=ids[date[ids]<t+12]
 fol=ids[date[ids]>=t+12]
 b=pd.DataFrame({'u':own[base],'na':kind[base]==2}).groupby('u').na.agg(['size','sum']).rename(columns={'size':'n','sum':'na'})
 b=b[(b.na>0)&(b.n<=10)&((b.n==b.na)|(b.n>=6))].copy()
 b['est']=first[b.index]<t
 b['h']=2*(year-2019)+b.est.astype(int)
 ans=fol[kind[fol]==2]
 other=ans[(own[parent[ans]]>0)&(own[parent[ans]]!=own[ans])]
 for k,i in [('r',fol),('a',ans),('o',other)]:b[k]=b.index.isin(own[i])
 blocks.append(b.reset_index())
b=pd.concat(blocks,ignore_index=True)
m=b.na<b.n
g=(b.h*10+b.n-1).values
ja=(b.h*10+b.na-1).values[m]
ix=g[m]
cell=np.arange(80).reshape(8,10)[:,5:].ravel()
ctrl=g[~m]
y=b[['r','a','o']].to_numpy(dtype=float)
ym=y[m];yc=y[~m]
u,ui=np.unique(b.u,return_inverse=True)
def estimate(w):
 a=w[~m]
 count=np.bincount(ctrl,a,minlength=80)
 c=np.stack([np.bincount(ctrl,a*z,minlength=80)/count for z in yc.T],axis=1)
 weights=w[m]
 weights=weights/np.bincount(ix,weights)[ix]/40
 mix=(weights[:,None]*ym).sum(axis=0)
 return 100*np.array([mix-c[cell].mean(axis=0),mix-(np.bincount(ja,weights,minlength=80)[:,None]*c).sum(axis=0)])
point=estimate(np.ones(len(b)))
print(point,flush=True)
np.testing.assert_allclose(point,pd.read_csv(dest/'fixed_mixed.csv').iloc[:2][['return','answer','other']].values,atol=1e-8)
rng=np.random.default_rng(20261221)
draws=np.array([estimate(rng.exponential(size=len(u))[ui]) for _ in range(999)])
summary=[]
for j,match in enumerate(['posts','answers','change']):
 for k,out in enumerate(['return','answer','other']):
  val=point[j,k] if j<2 else point[1,k]-point[0,k]
  sample=draws[:,j,k] if j<2 else draws[:,1,k]-draws[:,0,k]
  summary.append([match,out,val,*np.quantile(sample,[.025,.975])])
pd.DataFrame(summary,columns=['reference','outcome','estimate','low','high']).to_csv(dest/'fixed_intervals.csv',index=False)

