"""Run after prepare.py with private array directory and processed posts.csv."""
import sys,numpy as np,pandas as pd
from pathlib import Path
out=Path(__file__).parent
def arr(k):return np.load(Path(sys.argv[1])/(k+'.npy'),mmap_mode='r')
u,q,t,k,f=map(arr,'own parent date kind first'.split())
pos=np.zeros(len(u),bool); accepted=pos.copy()
first=np.full(len(u),np.iinfo(np.int64).max,'i8')
for d in pd.read_csv(sys.argv[2],usecols=[0,2,4,5],chunksize=1000000):
    i=d.post_id.values
    pos[i]=d.score>0
    a=d.accepted_answer_id.dropna().astype(int).values
    accepted[a[a<len(u)]]=True
    j=k[i]==2
    dates=pd.to_datetime(d.creation_date[j],format='ISO8601').values.astype('datetime64[ms]').astype('i8')
    np.minimum.at(first,q[i[j]],dates)
    # identify all ties in a second pass only for follow-up years
earliest=np.zeros(len(u),bool)
for d in pd.read_csv(sys.argv[2],usecols=[0,4],chunksize=1000000):
    i=d.post_id.values
    j=(k[i]==2)&(t[i]>=240)&(t[i]<288)
    dates=pd.to_datetime(d.creation_date[j],format='ISO8601').values.astype('datetime64[ms]').astype('i8')
    earliest[i[j]]=first[q[i[j]]]==dates
results=[]
for y in range(2019,2023):
    start=12*(y-2000)
    base=np.flatnonzero((t>=start)&(t<start+12)&(u>0))
    b=pd.DataFrame({'u':u[base],'a':k[base]==2}).groupby('u').a.agg(['size','sum'])
    b=b[(b['sum']>0)&b['size'].between(6,10)].copy()
    b['mixed']=b['size']!=b['sum'];b['est']=f[b.index]<start
    i=np.flatnonzero((t>=start+12)&(t<start+24)&(k==2)&(u>0))
    i=i[(u[q[i]]>0)&(u[q[i]]!=u[i])]
    for label,flag in [('other',np.ones(len(i),bool)),('positive',pos[i]),('accepted',accepted[i]),('earliest',earliest[i])]:
        b[label]=b.index.isin(u[i[flag]])
    z=pd.DataFrame({'u':u[i],'recipient':u[q[i]]}).groupby('u').recipient.nunique()
    b['multiple']=b.index.isin(z[z>=2].index)
    g=b.reset_index().groupby(['est','size','mixed']).agg(accounts=('u','size'),**{n:(n,'sum') for n in ['other','positive','accepted','earliest','multiple']}).reset_index()
    results.append(g.assign(year=y))
d=pd.concat(results)
assert d.accounts.sum()==201842
d.to_csv(out/'recognition.csv',index=False)
