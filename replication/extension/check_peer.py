"""Rebuild peer comparisons and clustered interval limits from public aggregates."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).parent
def read(k):return pd.read_csv(p/(k+'.csv'))
def verify(row,m,c,variance):
    h=1.96*np.sqrt(variance)
    np.testing.assert_allclose([row.mixed,row.reference,row.gap,row.low,row.high],100*np.array([m,c,m-c,m-c-h,m-c+h]),atol=1e-8)
all_cells=read('all_cells')
orig=read('archive_cells')
pd.testing.assert_frame_equal(all_cells[orig.columns],orig)
prior=read('prior_peer_cells')
assert (prior.accounts<=all_cells.accounts).all()
res=read('peer_results')
cov=read('peer_covariance').set_index(['sample','outcome'])
assert len(res)==16
for r in res.itertuples():
    a=all_cells if r.sample=='all' else prior
    assert (a.both==a.joint_peer+a.joint_self+a.joint_unknown).all()
    assert (a.joint_peer<=a.peer).all()
    a=a.set_index(['start_year','established','volume','mixed'])
    n=a.accounts.unstack()
    pr=a[r.outcome].unstack()/n
    w=n.sum(axis=1)/r.n
    m,c=w@pr[1],w@pr[0]
    v=(w**2*(pr*(1-pr)/n).sum(axis=1)+w*(pr[1]-pr[0]-m+c)**2/r.n).sum()
    verify(r,m,c,v+2*cov.loc[(r.sample,r.outcome),'cross_sum'])
b=read('peer_benchmarks')
assert len(b)==16
for r in b.itertuples():
    a=read('match_'+r.match).set_index(['start_year','established',r.match.removeprefix('repeat_'),'mixed'])
    n=a.accounts.unstack()
    assert n[1].sum()==r.n_mixed and n[0].sum()==r.n_ref and n[0].min()==r.min_ref
    pr=a[r.outcome].unstack()/n
    w=n[1]/r.n_mixed
    m,c=w@pr[1],w@pr[0]
    v=(w**2*(pr*(1-pr)/n).sum(axis=1)+w*(pr[1]-pr[0]-m+c)**2/r.n_mixed).sum()
    verify(r,m,c,v+2*r.cross_sum)
assert np.allclose(b.groupby(['n_mixed','outcome']).mixed.std(),0)
print('Verified all 16 recipient comparisons and 16 matched benchmarks, including interval limits.')


