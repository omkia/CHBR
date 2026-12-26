from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).parent
def read(n):return pd.read_csv(p/(n+'.csv'))
d=read('composition')
a=d.query("period=='main'").set_index(['subgroup','benchmark','endpoint'])
mat=read('transitions')
assert (mat[['silent','q','a','both']].sum(axis=1)==mat.rows).all()
np.testing.assert_allclose(mat[['silent_pct','q_pct','a_pct','both_pct']].sum(axis=1),100)
assert read('question_counts').rows.sum()==151757
link=read('linkage')
assert (link.next_affected<=link.next_answerers).all() and (link.base_affected<=link.baseline_answerers).all()
assert (link.confirmed_other+link.ambiguous_only<=link.next_answerers).all()
flow=read('answerer_flows')
assert (flow.next_answerers==flow.continuing+flow.entrants_or_returners).all()
assert (flow.baseline_answerers==flow.continuing+flow.absent_from_answering).all()
sfile=p.parent/'manuscript/manuscript.tex'
s=sfile.read_text(encoding='utf8').replace('$','') if sfile.exists() else ''
if s:
 s_main=s
 s=(p/"additional_tables.tex").read_text(encoding="utf8").replace("$","")
 for r in mat.query("period=='main'").itertuples():
  assert f"{r.rows:,} & {r.silent_pct:.2f} & {r.q_pct:.2f} & {r.a_pct:.2f} & {r.both_pct:.2f}" in s
 for k in ['low','middle','high','self','no_self']:
  vals=[a.loc[k,j,l] for j,l in [('n','ret'),('n','ans'),('answers','ans'),('answers','oth')]]
  assert f'{vals[0].mixed_n:,.0f} & '+' & '.join('%.2f'%v.gap for v in vals) in s
for group in [['low','middle','high'],['self','no_self']]:
 assert sum(a.loc[k,'n','ans'].mixed_n for k in group)==151757
f=read('fixed_mixed')
for label in ['all','no_self']:
 for k,bm in [('n','n'),('answers','na')]:
  r=f[(f.subset==label)&(f.reference==bm)].iloc[0]
  np.testing.assert_allclose([a.loc[label,k,i].gap for i in ['ret','ans','oth']],[r['return'],r.answer,r.other],atol=1e-8)
bounds=[]
for (period,subgroup,benchmark),g in d.groupby(['period','subgroup','benchmark']):
 t=g.set_index('endpoint')
 assert t.loc['multi'].mixed_rate<=t.loc['twice'].mixed_rate<=t.loc['ans'].mixed_rate<=t.loc['ret'].mixed_rate
 bounds.append([period,subgroup,benchmark,t.loc['oth'].mixed_rate-t.loc['possible'].ref_rate,t.loc['possible'].mixed_rate-t.loc['oth'].ref_rate])
pd.DataFrame(bounds,columns=['period','subgroup','benchmark','low','high']).to_csv(p/'ownership_bounds.csv',index=False)
for (period,v),g in read('self_decomposition').groupby(['period','benchmark']):
 for k in ['ans','ret','oth','twice','multi']:
  t=d[(d.period==period)&(d.benchmark==v)&(d.endpoint==k)&(d.subgroup=='all')]
  np.testing.assert_allclose(g[k].sum(),t.gap.iloc[0])
d.query("subgroup=='all'").to_csv(p/'period_results.csv',index=False)
print('Transitions, composition, linkage, flows, subgroup decomposition and benchmark checks passed.')

if s:
 t=read('role_counts').groupby(['year','group'])[['n','silent']].sum()
 for yr in range(2019,2023):
  v=[]
  for key in ['E','N']:
   row=t.loc[(yr,key)]
   v.extend([row.n,row.n-row.silent])
  assert str(yr)+' & '+' & '.join(f'{n:,}' for n in v) in s
 print('Tables S11 and S3 verified against underlying cells.')
