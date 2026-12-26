import numpy as np,pandas as pd
from pathlib import Path
import sys
p=Path(sys.argv[1])
a=np.zeros((32000000,7),np.uint8)
vol=np.zeros((32000000,4),np.uint32)
owner=np.zeros(110000000,np.int32)
seen=np.zeros(110000000,bool)
missing=total=dup=0
for d in pd.read_csv(p/'posts.csv',usecols=[0,1,4,7],chunksize=800000):
 assert d.post_type_id.isin([1,2]).all()
 assert (d.owner_user_id.dropna()>0).all()
 i=d.post_id.to_numpy()
 dup+=seen[i].sum()+len(i)-len(np.unique(i))
 seen[i]=True
 owner[i]=d.owner_user_id.fillna(0).astype(int)
 total+=len(i)
 missing+=d.owner_user_id.isna().sum()
 d=d.dropna()
 y=np.clip(d.creation_date.str[:4].astype(int).values-2018,0,6)
 u=d.owner_user_id.values.astype(int)
 ok=(y>=1)&(y<=4)
 np.add.at(vol,(u[ok],y[ok]-1),1)
 np.bitwise_or.at(a,(u,y),d.post_type_id.values.astype('uint8'))
print(total,missing,dup,pd.__version__,np.__version__)
assert (total,missing,dup)==(59705427,928443,0)
external=np.zeros_like(a)
for d in pd.read_csv(p/'posts.csv',usecols=[1,3,4,7],chunksize=800000):
 d=d[d.post_type_id==2].dropna()
 y=np.clip(d.creation_date.str[:4].astype(int).values-2018,0,6)
 u=d.owner_user_id.values.astype(int)
 parent=owner[d.parent_id.values.astype(int)]
 ok=(parent>0)&(parent!=u)
 external[u[ok],y[ok]]=1
rows=[]
for j in range(1,5):
 for group,mask in [('E',a[:,:j].any(axis=1)),('N',~a[:,:j].any(axis=1))]:
  for role in [1,2,3]:
   for lo,hi in [(v,v) for v in range(1,21)]+[(21,99999999)]:
    v=vol[:,j-1]
    sel=(a[:,j]==role)&mask&(v>=lo)&(v<=hi)
    b=a[sel,j+1]
    rows.append([2018+j,group,role,lo,len(b),external[sel,j+1].sum(),*np.bincount(b,minlength=4)])
out=pd.DataFrame(rows,columns='year group role lower n external silent q a both'.split())
assert (out.n==out.iloc[:,6:].sum(axis=1)).all()
out.to_csv(Path(__file__).with_name('exact.csv'),index=False)
