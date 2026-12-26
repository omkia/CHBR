"""Standardize each cohort separately. Condition on the observed matching weights."""
from pathlib import Path
import pandas as pd
import numpy as np
from validate import check
base=Path(__file__).parent
rows=[]
for source in ['archive_2021','replication_2021','replication_2023','replication_2024']:
    d=pd.read_csv(base/(source+'.csv'))
    assert d.start_year.eq(int(source[-4:])).all()
    z=check(pd.read_csv(base/'coverage.csv'),d)
    z['possible']=z.other_answer+z.ambiguous
    a=z[z.volume==z.answers]
    m=z[(z.volume>=6)&(z.answers>0)&(z.answers<z.volume)]
    for group,g in [('all',m),('self',m[m.own_answer==1]),('no_self',m[m.own_answer==0])]:
        g=g.copy()
        g['w']=g.accounts/g.groupby(['established','volume']).accounts.transform('sum')/10
        assert np.isclose(g.w.sum(),1)
        for match in ['volume','answers']:
            keys=['established',match]
            w=g.groupby(keys).w.sum()
            ref=a.groupby(keys).sum(numeric_only=True).loc[w.index]
            def estimate(x,weights,name):
                p=x[name]/x.accounts
                assert (x.accounts>0).all()
                return 100*(weights*p).sum(),10000*(weights**2*(p*(1-p)/(x.accounts-1)).fillna(0.25)).sum()
            # Pool mixed observations by the volume, history and (when matched) answer count.
            mix=g.groupby(['established','volume']+(['answers'] if match=='answers' else [])).sum(numeric_only=True)
            for name in ['ret','ans','q_only','other_answer','two_answers','two_months','possible']:
                mp,mv=estimate(mix,mix.w,name)
                rp,rv=estimate(ref,w,name)
                gap=mp-rp
                half=1.96*np.sqrt(mv+rv)
                rows.append([source,group,match,name,g.accounts.sum(),ref.accounts.sum(),mp,rp,gap,gap-half,gap+half])
r=pd.DataFrame(rows,columns='source group match outcome mixed_n ref_n mixed_rate ref_rate gap low high'.split())
v=r.pivot(index=['source','group','match'],columns='outcome',values='gap')
assert np.allclose(v.ret,v.ans+v.q_only)
r.to_csv(base/'comparisons.csv',index=False,float_format='%.6f')
print(r[(r.source=='replication_2024')&((r.group=='all')|(r.outcome=='other_answer'))].round(3).to_string(index=False))


