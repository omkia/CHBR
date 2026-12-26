from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
def read(n):return pd.read_csv(p/(n+'.csv'))
t=(p.parent/'manuscript/manuscript.tex').read_text(encoding='utf8').replace('$','')
w=read('weights')
a=read('recognition_gaps')
s=read('common_support')
for method in ['equal','pooled']:
    for outcome in ['ret','ans','other_answer']:
        if method=='pooled' and outcome=='other_answer':continue
        row=w[(w.weights==method)&(w.outcome==outcome)]
        assert ' & '.join(f'{v:.2f}' for v in row.gap) in t
for name in ['positive','accepted','multiple']:
    assert '--- & '+' & '.join(f'{v:.2f}' for v in a[(a.source!='archive')&(a.outcome==name)].gap) in t
for name in ['positive','accepted','multiple','earliest']:
    assert f"{a[(a.source=='archive')&(a.outcome==name)].gap.iloc[0]:.2f}" in t
tim=read('timing')
for method in ['all','answer','answer-all']:
    row=tim.query("subset=='shared' and timing==@method and match=='a' and outcome=='ans'").iloc[0]
    assert row.mixed_n==69581 and all(f'{v:.2f}' in t for v in [row.gap,row.low,row.high])
assert abs(tim.query("subset=='all' and timing=='all' and match=='a' and outcome=='ans'").gap.iloc[0]-s.query("spec=='exact' and match=='a' and outcome=='ans'").gap.iloc[0])<1e-8
for z in read('conditional').query("months==12 and sample=='count_quarter'").itertuples():
    assert all(f'{v:.2f}' in t for v in [z.gap,z.low,z.high])
for z in read('SEDE/question_coverage').itertuples():
    assert f'{100*z.peer30/z.questions:.2f}' in t
for y in [2023,2024]:
    g=read('SEDE/volume_gaps').query("year==@y and lo==6 and hi==10")
    for a1,a2 in [('ret','returned'),('ans','answered')]:
        assert np.isclose(g[g.outcome==a2].gap.iloc[0],w.query("year==@y and weights=='equal' and outcome==@a1").gap.iloc[0])
x=read('cells')
x=x[(x.lower>=2)&(x.lower<=20)]
for f in ['ret','ans','other']:
    v=x.groupby(['lower','role'])[f].mean().unstack()
    np.testing.assert_allclose(v[3]-v[2],read('gradient').query('outcome==@f').gap)
for yr in [2021,2023,2024]:
    d=read('SEDE/replication_'+str(yr))
    d=d[(d.answers>0)&(d.volume>=6)]
    for count in d.groupby(d.answers<d.volume).accounts.sum():assert f'{count:,}' in t
    g=read('SEDE/comparisons')
    z=g[(g.source=='replication_'+str(yr))&(g.group=='all')&(g.match=='volume')]
    for f in ['ret','ans','other_answer']:
        assert abs(w[(w.year==yr)&(w.weights=='equal')&(w.outcome==f)].gap.iloc[0]-z[z.outcome==f].gap.iloc[0])<1e-5
print('Table A3, both benchmarks on common support, recognition, exact-volume gradients and SEDE identities verified.')
