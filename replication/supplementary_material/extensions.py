"""Run after compare.py. Use disjoint owner groups within years only."""
import pandas as pd,numpy as np
from pathlib import Path
p=Path(__file__).parent
rng=np.random.default_rng(4137)
def read(y):return pd.read_csv(p/'SEDE'/f'replication_{y}.csv')
def eligible(y):
    d=read(y)
    d=d[(d.answers>0)&(d.volume>=6)].copy()
    d['mixed']=(d.answers!=d.volume).astype(int)
    d['ret']=d.accounts-d.silent
    d['ans']=d.a_only+d.both
    return d
keys=['established','volume','mixed']
rec=pd.read_csv(p/'SEDE/recognition_later.csv')
assert len(rec)==40 and set(rec.start_year)=={2023,2024}
assert rec.notna().all().all() and (rec>=0).all().all() and ((rec%1)==0).all().all()
core=pd.read_csv(p/'recognition.csv').rename(columns={'est':'established','size':'volume','other':'other_answer'})
core["mixed"]=core.mixed.astype(int)
results=[]
for y,x in [('archive',core),(2023,rec[rec.start_year==2023]),(2024,rec[rec.start_year==2024])]:
    if y!='archive':
        old=eligible(y).groupby(keys)[['accounts','other_answer']].sum()
        pd.testing.assert_frame_equal(x.set_index(keys)[old.columns].sort_index(),old)
    fields=['other_answer','positive','accepted','multiple']+(['earliest'] if y=='archive' else [])
    assert (x[fields].le(x.other_answer,axis=0)).all().all() and (x.other_answer<=x.accounts).all()
    z=x.set_index((['year'] if y=='archive' else [])+keys)
    r=z[fields].div(z.accounts,axis=0)*100
    a,b=[r.xs(i,level='mixed').mean() for i in [1,0]]
    for k in fields:results.append([y,k,a[k],b[k],a[k]-b[k]])
summary=pd.DataFrame(results,columns=['source','outcome','mixed','reference','gap'])
summary.to_csv(p/'recognition_gaps.csv',index=False)
print(summary.round(3))
def counts(d):return d.groupby(keys)[['accounts','ret','ans','other_answer']].sum().sort_index()
common=sum(counts(eligible(y)).accounts.groupby(level=[0,1]).sum().values for y in [2021,2023,2024])
out=[];small=[]
for y in [2021,2023,2024]:
    d=eligible(y)
    b=counts(d)
    n=b.accounts.values.reshape(10,2)
    assert n.min()>=20
    draws=rng.multinomial(n.sum(),n.ravel()/n.sum(),size=1999).reshape(-1,10,2)
    assert draws.min()>0
    for name in ['ret','ans','other_answer']:
        prob=b[name].values.reshape(10,2)/n
        gap=100*(prob[:,1]-prob[:,0])
        var=10000*(prob*(1-prob)/(n-1)).sum(axis=1)
        sim=rng.binomial(draws,prob)/draws
        ds=100*(sim[:,:,1]-sim[:,:,0])
        for method,w in [('equal',np.ones(10)),('first',np.repeat([1.,0.],5)),('established',np.repeat([0.,1.],5)),('pooled',n.sum(1)),('mixed',n[:,1]),('common',common)]:
            w=w/w.sum()
            est=w@gap
            half=1.96*np.sqrt(w**2@var)
            boot=np.average(ds,axis=1,weights=draws.sum(2) if method=='pooled' else draws[:,:,1] if method=='mixed' else w)
            out.append([y,method,name,n.sum(),n.min(),w[:5].sum(),est,est-half,est+half,*np.percentile(boot,[2.5,97.5])])
    for cutoff in [1,5,10,20]:
        x=d[(d.accounts>=cutoff)|(d.mixed==0)]
        g=counts(x)
        assert len(g)>10
        z=g[['ret','ans','other_answer']].div(g.accounts,axis=0)*100
        small.append([y,cutoff,len(g)-10,x[x.mixed==1].accounts.sum(),*(z.xs(1,level=2)-z.xs(0,level=2)).mean()])
r=pd.DataFrame(out,columns='year weights outcome total min_cell first_share gap low high boot_low boot_high'.split())
r.to_csv(p/'weights.csv',index=False)
s=pd.DataFrame(small,columns='year threshold supported_strata mixed_n ret ans other'.split())
s.to_csv(p/'sparse.csv',index=False)
print(r.query("outcome=='ret'").round(2).to_string(index=False))
print(s.round(3))


