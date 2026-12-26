from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
d=pd.read_csv(p/'exact.csv')
assert not d.duplicated(['year','group','role','lower']).any()
assert (d.n==d.silent+d.q+d.a+d.both).all()
assert (d.external<=d.a+d.both).all()
assert d.n.sum()==3969101
if (p/'role_counts.csv').exists():
 pd.testing.assert_frame_equal(d.groupby(['year','group','role'])[['n','silent','q','a','both']].sum().reset_index(),pd.read_csv(p/'role_counts.csv'))
d=d[d.n>0].copy()
d['ret']=100*(d.n-d.silent)/d.n
d['ans']=100*(d.a+d.both)/d.n
d['other']=100*d.external/d.n
d['ask']=100*d.q/d.n
d['band']=pd.cut(d.lower,[0,1,2,3,5,10,20,21],labels=['1','2','3','4-5','6-10','11-20','21+'])
d.to_csv(p/'cells.csv',index=False)
keys=['year','group','band','role']
cols=['ret','ans','other','ask']
g=d.groupby(keys,observed=True)
s=g[cols].mean()
s['n']=g.n.sum()
s.to_csv(p/'standardized.csv')
m=s.xs(3,level='role')
a=s.xs(2,level='role').reindex(m.index)
z=m-a
assert np.allclose(z.ret,z.ans+z.ask)
z.drop(columns='n').to_csv(p/'contrasts.csv')
print(z.groupby(level='band',observed=True)[cols].agg(['min','max']).round(2))
print(s.loc[(2022,'E')].round(2))
print(z.xs('6-10',level='band').round(2))
print(d.groupby('role').n.sum())
print(d[d.lower.between(6,10)].groupby('role').n.sum())
print(d[d.lower.between(6,10)].groupby('role').n.min())

