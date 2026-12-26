"""Run with Python, numpy and pandas. Arguments: private array directory, original S1 directory."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
arrays,s1=map(Path,sys.argv[1:3])
out=Path(__file__).parent
owner,date,kind,first,parent=[np.load(arrays/(k+'.npy'),mmap_mode='r') for k in ('own','date','kind','first','parent')]
frames=[]
for year in range(2019,2023):
    start=(year-2000)*12
    def ids(t):
        return np.flatnonzero((date>=t)&(date<t+12)&(owner>0))
    i=ids(start)
    n=pd.Series(owner[i]).value_counts()
    a=pd.Series(owner[i[kind[i]==2]]).value_counts()
    b=n[n.between(2,20)&n.index.isin(a.index)].rename('volume').to_frame()
    b['mixed']=(a.reindex(b.index)<b.volume).astype(int)
    b['established']=(first[b.index]<start).astype(int)
    baseline=i[kind[i]==2]
    def peer(ix):
        return ix[(owner[parent[ix]]>0)&(owner[parent[ix]]!=owner[ix])]
    b['prior_peer']=b.index.isin(owner[peer(baseline)])
    j=ids(start+12)
    h=j[kind[j]==2]
    other=h[(owner[parent[h]]>0)&(owner[parent[h]]!=owner[h])]
    for key,ix in [('returned',j),('answered',h),('peer',other)]:
        b[key]=b.index.isin(owner[ix]).astype(int)
    b['unlinked']=b.index.isin(owner[h[owner[parent[h]]<=0]])
    b['both']=b.answered*b.index.isin(owner[j[kind[j]==1]])
    b['answers_only']=b.answered-b.both
    b['start_year']=year
    frames.append(b)
d=pd.concat(frames)
assert len(d)==1136871
keys=['start_year','established','volume']
cols=['returned','answered','peer','both','answers_only']

d['joint_peer']=d.both*d.peer
d['joint_unknown']=d.both*(1-d.peer)*d.unlinked
d['joint_self']=d.both-d.joint_peer-d.joint_unknown
cols+=['joint_peer','joint_unknown','joint_self']
print('Unique accounts',d.index.nunique())
rows=[]
parts=[]
for sample,v in [('all',d),('prior_peer',d[d.prior_peer])]:
    print(sample,len(v),v.index.nunique(),v.mixed.sum())
    r=v.groupby(keys+['mixed'])[cols].sum()
    r['accounts']=v.groupby(keys+['mixed']).size()
    r.to_csv(out/(sample+'_cells.csv'))
    n=r.accounts.unstack()
    assert n.shape==(152,2) and n.notna().all().all() and n.min().min()>1
    w=n.sum(axis=1)/len(v)
    for k in cols:
        rates=r[k].unstack()/n
        m,c=w@rates[1],w@rates[0]
        g=m-c
        x=v.join(pd.DataFrame({'w':w,'target':(rates[1]-rates[0]-g)/len(v)}),on=keys)
        gr=x.groupby(keys+['mixed'])[k]
        score=x.target+(2*x.mixed-1)*x.w*(x[k]-gr.transform('mean'))/gr.transform('size')
        var=score.groupby(level=0).sum().pow(2).sum()
        diag=score.pow(2).sum()
        parts.append([sample,k,(var-diag)/2])
        h=1.96*np.sqrt(var)
        rows.append([sample,k,len(v),v.index.nunique(),int(v.mixed.sum()),*list(100*np.array([m,c,g,g-h,g+h]))])
r=pd.DataFrame(rows,columns='sample outcome n unique_accounts mixed_n mixed reference gap low high'.split())
r.to_csv(out/'peer_results.csv',index=False)
pd.DataFrame(parts,columns=['sample','outcome','cross_sum']).to_csv(out/'peer_covariance.csv',index=False)
print(r.round(2).to_string(index=False))
