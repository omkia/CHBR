"""Build private arrays in a user-specified local working directory. Never deposit these arrays."""
import sys,hashlib
import numpy as np,pandas as pd
from pathlib import Path
src,tmp=map(Path,sys.argv[1:3])
tmp.mkdir(exist_ok=True)
dest=Path(__file__).parent
def months(x):
 return (x.str[:4].astype('int32')-2000)*12+x.str[5:7].astype('int32')-1
n=81000000
own=np.zeros(n,'i4')
parent=np.zeros_like(own)
tag=np.zeros_like(own)
date=np.zeros(n,'i2')
kind=np.zeros(n,'i1')
tags={}
wiki=np.zeros(n,bool)
for d in pd.read_csv(src/'posts.csv',usecols=[0,1,3,4,7,8,9],chunksize=1000000):
 i=d.post_id.to_numpy()
 assert i.max()<n and i.min()>0 and d.post_type_id.isin([1,2]).all()
 own[i]=d.owner_user_id.fillna(0).astype('i4')
 parent[i]=d.parent_id.fillna(0).astype('i4')
 date[i]=months(d.creation_date)
 kind[i]=d.post_type_id
 wiki[i]=d.community_owned_date.notna()
 q=d[d.post_type_id==1]
 lab=q.tags.fillna('').str.strip('|').str.split('|',n=1).str[0]
 tag[q.post_id.values]=[tags.setdefault(k,len(tags)+1) if k else 0 for k in lab]
print('posts',np.count_nonzero(kind),flush=True)
assert np.count_nonzero(kind)==59705427
ids=np.flatnonzero(kind)
miss=pd.DataFrame({'year':date[ids]//12+2000,'type':kind[ids],'missing':own[ids]==0}).groupby(['year','type']).missing.agg(['size','sum','mean'])
miss.to_csv(dest/'owner_loss.csv')
first=np.full(32000000,400,'i2')
np.minimum.at(first,own[ids],date[ids])
age=np.full_like(first,-1)
for d in pd.read_csv(src/'users_creation.csv',chunksize=1000000):
 age[d.user_id.values]=months(d.creation_date)
for name in ['own','parent','date','kind','tag','first','age','wiki']:
 np.save(tmp/name,globals()[name])
for name in ['posts.csv','users_creation.csv']:
 with (src/name).open('rb') as f:print(name,hashlib.file_digest(f,'sha256').hexdigest())

