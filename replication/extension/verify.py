"""Verify primary results from aggregate files only. No individual data needed."""
from pathlib import Path
import pandas as pd
import numpy as np
p=Path(__file__).parent
s=p.parent/'supplementary_material'
a=pd.read_csv(p/'archive_cells.csv')
c=pd.read_csv(p/'cross_year.csv').rename(columns={'product':'product_value'})
e=pd.read_csv(s/'exact.csv')
e=e[e.role.isin([2,3])&e.lower.between(2,20)]
b=pd.DataFrame(dict(start_year=e.year,established=e.group.eq('E').astype(int),volume=e.lower,mixed=e.role-2,returned=e.n-e.silent,answered=e.a+e.both,peer=e.external,both=e.both,answers_only=e.a,accounts=e.n))
pd.testing.assert_frame_equal(a,b.sort_values(list(a.columns[:4])).reset_index(drop=True))
d=pd.read_csv(s/'SEDE/volume_later.csv')
ref=pd.read_csv(p/'decomposition.csv')
t=(p.parent/'manuscript/manuscript.tex').read_text(encoding='utf8').replace('$','') if (p.parent/'manuscript/manuscript.tex').exists() else None
assert len(c)==72 and len(ref)==24
for r in ref.itertuples():
    z=(a if r.period=='archive' else d[d.start_year==int(r.period)]).copy()
    z['questions_only']=z.returned-z.answered
    assert (z.questions_only>=0).all()
    z=z.set_index(['start_year','established','volume','mixed'])
    n=z.accounts.unstack()
    rates=z[r.outcome].unstack()/n
    N=n.sum(axis=1)
    w=N/N.sum() if r.weights=='observed' else N*0+1/len(N)
    mixed,base=w@rates[1],w@rates[0]
    gap=mixed-base
    target=(rates[1]-rates[0]-gap)/N.sum() if r.weights=='observed' else w*0
    variance=(w**2*(rates*(1-rates)/n).sum(axis=1)+N*target**2).sum()
    if r.period=='archive':
        variance+=2*c[(c.weights==r.weights)&(c.outcome==r.outcome)].product_value.sum()
    h=1.96*np.sqrt(variance)
    np.testing.assert_allclose(100*np.array([mixed,base,gap,gap-h,gap+h]),[r.mixed,r.reference,r.gap,r.lower,r.upper],atol=1e-9)
    if t is not None and r.period=='archive' and r.weights=='observed':
        assert f'{100*mixed:.2f} & {100*base:.2f} & {100*gap:.2f} [{100*(gap-h):.2f}, {100*(gap+h):.2f}]' in t
print('304 archive cells, 24 decompositions with intervals verified.')


