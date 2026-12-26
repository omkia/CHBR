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
    b=n[n.between(1,20)&n.index.isin(a.index)].rename('volume').to_frame()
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
    b['prior_count']=pd.Series(owner[peer(baseline)]).value_counts().reindex(b.index,fill_value=0)
    frames.append(b[b.prior_peer])

d=pd.concat(frames)
d['joint_peer']=d.both*d.peer
assert d.mixed.sum()==409879
outcomes=['returned','answered','peer','joint_peer']
rows=[]
for label in ['volume','prior_count','repeat_volume','repeat_prior_count']:
    match=label.removeprefix('repeat_')
    keys=['start_year','established',match]
    v=d[d.volume>=2] if match=='volume' else d
    if label.startswith('repeat_'):
        v=v[v.prior_count>=2]
    cells=v.groupby(keys+['mixed'])[outcomes].sum()
    cells['accounts']=v.groupby(keys+['mixed']).size()
    n=cells.accounts.unstack()
    n=n[n[1].fillna(0)>0]
    assert n[0].min()>1 and n.notna().all().all()
    v=v.join(n[1].rename('target'),on=keys,how='inner')
    cells=cells.loc[cells.index.droplevel(-1).isin(n.index)]
    cells.to_csv(out/('match_'+label+'.csv'))
    N=n[1].sum()
    for endpoint in outcomes:
        rates=cells[endpoint].unstack()/n
        m,c=(n[1]/N)@rates[1],(n[1]/N)@rates[0]
        gap=m-c
        z=v.join(pd.DataFrame({'ref':rates[0],'ratio':n[1]/n[0]}),on=keys)
        score=pd.Series(np.where(z.mixed==1,z[endpoint]-z.ref-gap,-z.ratio*(z[endpoint]-z.ref))/N,index=z.index)
        assert abs(score.sum())<1e-10
        var=score.groupby(level=0).sum().pow(2).sum()
        h=1.96*np.sqrt(var)
        rows.append([label,endpoint,int(N),int(n[0].sum()),int(n[0].min()),len(n),m*100,c*100,100*gap,100*(gap-h),100*(gap+h),(var-score.pow(2).sum())/2])
r=pd.DataFrame(rows,columns='match outcome n_mixed n_ref min_ref cells mixed reference gap low high cross_sum'.split())
r.to_csv(out/'peer_benchmarks.csv',index=False)
print(r.round(3).to_string(index=False))

