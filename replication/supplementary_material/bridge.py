"""Fix the mixed cohort, change only its answer-only reference distribution."""
from pathlib import Path
import pandas as pd,numpy as np,sys
p=Path(sys.argv[1]); dest=Path(__file__).parent
d=pd.concat([pd.read_pickle(p/f'panel0_{i}.pkl') for i in range(2019,2023)],ignore_index=True)
m=d[(d.mix==1)&d.n.between(6,10)].copy()
m['group']=np.where(m.est==1,'E','N')
a=pd.read_csv(dest/'cells.csv').query('role==2')
rows=[]
for name,sub in [('all',m),('one_question',m[m.n-m.na==1]),('two_or_more',m[m.n-m.na>=2]),('no_self',m[m.selfans==0]),('single_answer',m[m.na==1]),('multiple_answers',m[m.na>=2])]:
 x=sub.copy()
 w=1/x.groupby(['year','group','n']).u.transform('size')
 w=w/w.sum()
 mixed=(x[['posts','answers','external']].values>0).T@w.to_numpy()*100
 for v in ['n','na']:
  ref=x.merge(a[['year','group','lower','ret','ans','other']],left_on=['year','group',v],right_on=['year','group','lower'],validate='m:1',how='left')
  assert not ref.ret.isna().any()
  control=ref[['ret','ans','other']].values.T@w.to_numpy()
  rows.append([name,v,len(x),*mixed,*control,*(mixed-control)])
cols=['return','answer','other']
res=pd.DataFrame(rows,columns=['subset','reference','n']+['mixed_'+k for k in cols]+['only_'+k for k in cols]+cols)
res.to_csv(dest/'fixed_mixed.csv',index=False)
print(res.round(2).to_string(index=False))
# Confirm independent recovery of all cell counts and endpoints for both roles, counts 2-20
d=d[d.n.between(2,20)].copy()
d['group']=np.where(d.est==1,'E','N')
d['role']=d.mix+2
d['lower']=d.n
d['silent']=d.posts==0
d['q']=(d.posts>0)&(d.answers==0)
d['a']=(d.answers>0)&(d.posts==d.answers)
d['both']=(d.answers>0)&(d.posts>d.answers)
d['external']=d.external>0
key=['year','group','role','lower']
h=d.groupby(key)[['silent','q','a','both','external']].sum()
orig=pd.read_csv(dest/'exact.csv').query('role>1 and 2<=lower<=20').set_index(key)
pd.testing.assert_frame_equal(h,orig[h.columns].sort_index(),check_dtype=False)
print('Verified',len(h),'cells')

