"""Annual mixed-target contrasts by baseline history. No private inputs."""
from pathlib import Path
import pandas as pd
import numpy as np
p=Path(__file__).parent
rows=[]
for rule in ['volume','prior_count','repeat_volume','repeat_prior_count']:
    key=rule.removeprefix('repeat_')
    x=pd.read_csv(p/('match_'+rule+'.csv'))
    for year,y in x.groupby('start_year'):
        for hist,g in [('pooled',y),('first',y[y.established==0]),('established',y[y.established==1])]:
            z=g.set_index(['established',key,'mixed'])
            n=z.accounts.unstack()
            r=z.peer.unstack()/n
            N=n[1].sum()
            w=n[1]/N
            m,c=w@r[1],w@r[0]
            gap=m-c
            var=(w**2*(r*(1-r)/n).sum(axis=1)+w*(r[1]-r[0]-gap)**2/N).sum()
            h=1.96*np.sqrt(var)
            rows.append([year,hist,rule,N,int(z.peer.unstack()[1].sum()),100*m,100*c,100*gap,100*(gap-h),100*(gap+h)])
d=pd.DataFrame(rows,columns='year history match mixed_n peer_n mixed reference gap low high'.split())
d['repeat']=d.match.str.startswith('repeat')
assert (d.groupby(['year','history','repeat'])[['mixed_n','peer_n']].nunique()==1).all().all()
for r in pd.read_csv(p/'peer_benchmarks.csv').query("outcome=='peer'").itertuples():
    b=d[(d.match==r.match)&(d.history=='pooled')]
    assert b.mixed_n.sum()==r.n_mixed
    np.testing.assert_allclose(np.average(b.gap,weights=b.mixed_n),r.gap)
d.to_csv(p/'annual_peer.csv',index=False)
print(d.pivot(index=['year','history'],columns='match',values='gap').round(2).to_string())
print(d[(d.history=='pooled')&~d.repeat].round(2).to_string(index=False))
