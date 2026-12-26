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
    j=ids(start+12)
    h=j[kind[j]==2]
    other=h[(owner[parent[h]]>0)&(owner[parent[h]]!=owner[h])]
    for key,ix in [('returned',j),('answered',h),('peer',other)]:
        b[key]=b.index.isin(owner[ix]).astype(int)
    b['both']=b.answered*b.index.isin(owner[j[kind[j]==1]])
    b['answers_only']=b.answered-b.both
    b['start_year']=year
    frames.append(b)
d=pd.concat(frames)
assert len(d)==1136871
keys=['start_year','established','volume']
cols=['returned','answered','peer','both','answers_only']
archive=d.groupby(keys+['mixed'])[cols].sum()
archive['accounts']=d.groupby(keys+['mixed']).size()
archive.reset_index().to_csv(out/'archive_cells.csv',index=False)
later=pd.read_csv(s1/'SEDE/volume_later.csv')
original=pd.read_csv(s1/'scope.csv')
rows=[]
parts=[]
for name in ['archive','2023','2024']:
    data=archive if name=='archive' else later[later.start_year.eq(int(name))].set_index(keys+['mixed'])
    counts=data.accounts.unstack()
    assert counts.min().min()>0 and not counts.isna().any().any()
    total=counts.sum(axis=1)
    data=data.copy()
    data['questions_only']=data.returned-data.answered
    for outcome in ['returned','answered','questions_only']+(['peer','both','answers_only'] if name=='archive' else []):
        y=data[outcome].unstack()
        rates=y/counts
        delta=rates[1]-rates[0]
        for mode,w in [('observed',total/total.sum()),('equal',total*0+1/len(total))]:
            m,c=w@rates[1],w@rates[0]
            gap=m-c
            target=(delta-gap)/total.sum() if mode=='observed' else delta*0
            if name=='archive':
                if outcome=='questions_only': d[outcome]=d.returned-d.answered
                tmp=d.join(pd.DataFrame({'w':w,'t':target}),on=keys)
                g=tmp.groupby(keys+['mixed'])[outcome]
                score=tmp.t+(2*tmp.mixed-1)*tmp.w*(tmp[outcome]-g.transform('mean'))/g.transform('size')
                se=np.linalg.norm(score.groupby(level=0).sum())
                mat=pd.DataFrame({'id':tmp.index,'year':tmp.start_year.values,'score':score.values}).pivot(index='id',columns='year',values='score').fillna(0)
                cross=mat.T@mat
                assert abs(cross.values.sum()-se**2)<1e-14
                for i in cross.index:
                    for j in cross.columns:
                        if j>i: parts.append([mode,outcome,i,j,cross.loc[i,j]])
            else:
                se=np.sqrt((w**2*(rates*(1-rates)/counts).sum(axis=1)+total*target**2).sum())
            if outcome in ('returned','answered'):
                old=original.query('period==@name and weights==@mode and outcome==@code',local_dict={'code':outcome[:3],'mode':mode,'name':name}).iloc[0]
                np.testing.assert_allclose([m,c,gap,gap-1.96*se,gap+1.96*se],old[['mixed','reference','gap','low','high']].astype(float)/100,atol=1e-9)
            rows.append([name,mode,outcome,*list(100*np.array([m,c,gap,gap-1.96*se,gap+1.96*se]))])
pd.DataFrame(parts,columns='weights outcome year1 year2 product'.split()).to_csv(out/'cross_year.csv',index=False)
result=pd.DataFrame(rows,columns='period weights outcome mixed reference gap lower upper'.split())
result.to_csv(out/'decomposition.csv',index=False)
print(result.round(2).to_string(index=False))

