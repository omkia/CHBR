from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
t=p.parent/'manuscript/manuscript.tex'
s=t.read_text(encoding='utf8').replace('$','') if t.exists() else ''
b=pd.read_csv(p/'sensitivity.csv').set_index('test')
c=pd.read_csv(p/'sensitivity_by_year.csv')
i=pd.read_csv(p/'fixed_intervals.csv')
ref=pd.read_csv(p/'fixed_mixed.csv')
assert len(b)==59 and len(i)==9
for name in ['return','answer','other']:
 np.testing.assert_allclose(b['mixed_'+name]-b['only_'+name],b[name],atol=1e-8)
 assert (b['mixed_'+name].between(0,100)).all()
assert (b.retained<=b.eligible).all()
assert (b.accounts<=b.retained).all()
for k in ['base','earlier','july']:
 sub=c[c.test==k]
 assert (sub['return']>0).all() and (sub.answer<0).all()
np.testing.assert_allclose(i.estimate.values.reshape(3,3)[2],i.estimate.values[3:6]-i.estimate.values[:3])
assert ((i.low<i.estimate)&(i.estimate<i.high)).all()
if s:
 for j,k in enumerate(['posts','answers']):
  for h,col in enumerate(['return','answer','other']):
   r=ref.iloc[j];v=i.iloc[3*j+h]
   assert f"{r['mixed_'+col]:.2f} & {r['only_'+col]:.2f} & {v.estimate:.2f} [{v.low:.2f}, {v.high:.2f}]" in s
 s=(p/"additional_tables.tex").read_text(encoding="utf8").replace("$","")
 for k in ['base','earlier','july','months24','earliest_eligible','no_self','questions_1','history_time','equal_answers','equal_answers_time']:
  r=b.loc[k]
  assert f"{r.retained:,.0f} & {r['return']:.2f} & {r.answer:.2f} & {r.other:.2f}" in s
 print('Tables A2 and S2 reproduce.')
print('All sensitivity identities passed.')

