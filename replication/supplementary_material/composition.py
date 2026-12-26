"""Role transitions, fixed-population contrasts and account-clustered linearization."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
p=Path(sys.argv[1]); dest=Path(__file__).parent
def read(i,j):return pd.read_pickle(p/f'check_{i}_{j}.pkl')
outputs=[];parts=[];miss=[];mat=[]
Y=['ret','ans','oth','twice','multi','possible']
for period,shift,years in [('main',0,range(2019,2023)),('early',0,range(2012,2019)),('july',6,range(2018,2022))]:
 d=pd.concat([read(shift,y) for y in years],ignore_index=True)
 d['ret']=d.f_n>0;d['ans']=d.f_answers>0;d['oth']=d.external
 d['twice']=d.f_answers>=2;d['multi']=d.f_months>=2
 d['possible']=d.oth|(d.f_unknown>0)
 d['base_unknown']=d.unknown>0;d['later_unknown']=d.f_unknown>0
 d['ambig']=d.possible&~d.oth
 d['self_yes']=d.self_n>0
 d['questions']=d.n-d.answers
 d['fraction']=pd.cut(d.questions/d.n,[0,1/3,2/3,1],labels=['low','middle','high'])
 d['self_group']=np.where(d.self_yes,'self','no_self')
 assert not d.duplicated(['u','year']).any()
 b=d[d.n>=6].copy()
 for (yr,r),x in b.groupby(['year','role']):
  miss.append([period,yr,r,len(x),int((x.answers>0).sum()),int(x.answers.sum()),int(x.unknown.sum()),x.base_unknown.sum(),x.ret.sum(),x.ans.sum(),int(x.f_answers.sum()),int(x.f_unknown.sum()),x.later_unknown.sum(),x.oth.sum(),x.ambig.sum()])
 key=['year','est','n']
 for r,x in b.groupby('role'):
  z=x.groupby(key)[['silent','q','a','both']].mean()
  assert len(z)==len(years)*10
  mat.append([period,r,len(x),x.u.nunique(),*x[['silent','q','a','both']].sum(),*(100*z.mean())])
 ctrl=d[d.role==2].copy()
 mix=b[b.role==3].copy()
 keys=['year','est']
 def code(x,v):return ((x.year-years.start)*2+x.est)*10+x[v]-1
 c=code(ctrl,'n').to_numpy()
 size=len(years)*20
 count=np.bincount(c,minlength=size)
 assert count.min()>0
 yc=ctrl[Y].to_numpy(dtype=float)
 def mean(g,y,n):
  return np.stack([np.bincount(g,weights=z,minlength=len(n))/np.maximum(1,n) for z in y.T],axis=1)
 mu=mean(c,yc,count)
 def fit(label,m,v):
  g=code(m,'n').to_numpy(); ref=code(m,v).to_numpy()
  den=np.bincount(g,minlength=size)
  assert (den>0).sum()==len(years)*10
  w=1/(den[g]*len(years)*10)
  target=np.bincount(ref,weights=w,minlength=size)
  ym=m[Y].to_numpy(dtype=float)
  gap=ym-mu[ref]
  delta=(w[:,None]*gap).sum(axis=0)
  cm=(w[:,None]*(gap-mean(g,gap,den)[g]))
  cc=-(target[c]/count[c])[:,None]*(yc-mu[c])
  uc=target[c]>0
  units,inv=np.unique(np.r_[m.u.to_numpy(),ctrl.u.to_numpy()[uc]],return_inverse=True)
  scores=np.vstack([cm,cc[uc]])
  assert np.max(np.abs(scores.sum(axis=0)))<1e-8
  se=np.sqrt([(np.bincount(inv,weights=z)**2).sum() for z in scores.T])
  rm=(w[:,None]*ym).sum(axis=0)
  for j,k in enumerate(Y):
   outputs.append([period,label,v,k,len(m),m.u.nunique(),int(uc.sum()),ctrl.u[uc].nunique(),len(units),100*rm[j],100*(rm[j]-delta[j]),100*delta[j],100*se[j],100*(delta[j]-1.96*se[j]),100*(delta[j]+1.96*se[j])])
  if label=='all':
   for who,yes in [('self',m.self_yes),('no_self',~m.self_yes)]:
    rows=yes.to_numpy()
    parts.append([period,v,who,rows.sum(),w[rows].sum(),*(100*(w[rows,None]*gap[rows]).sum(axis=0))])
 for v in ['n','answers']:
  fit('all',mix,v)
  if period=='main':
   for k in ['fraction','self_group']:
    for label,m in mix.groupby(k,observed=True):fit(label,m,v)
   for label,m in mix.groupby(['fraction','self_group'],observed=True):
    if m.groupby(key).ngroups==40:fit('_'.join(label),m,v)
   fit('known_no_self',mix[(mix.unknown==0)&(~mix.self_yes)],v)
   fit('earliest_mixed',mix.sort_values('year').drop_duplicates('u'),v)
 if period=='main':
  print(len(mix),mix.groupby(['fraction','self_group'],observed=True).size())
  assert len(mix)==151757
  mix.groupby(['n','questions','self_group']).agg(rows=('u','size'),returned=('ret','sum'),answered=('ans','sum'),other=('oth','sum'),multi=('multi','sum')).to_csv(dest/'question_counts.csv')
 print(period,flush=True)
pd.DataFrame(miss,columns='period start_year role rows baseline_answerers baseline_answers base_unknown_answers base_affected returners next_answerers next_answers next_unknown_answers next_affected confirmed_other ambiguous_only'.split()).to_csv(dest/'linkage.csv',index=False)
pd.DataFrame(mat,columns='period role rows accounts silent q a both silent_pct q_pct a_pct both_pct'.split()).to_csv(dest/'transitions.csv',index=False)
pd.DataFrame(parts,columns=['period','benchmark','subgroup','n','weight']+Y).to_csv(dest/'self_decomposition.csv',index=False)
pd.DataFrame(outputs,columns='period subgroup benchmark endpoint mixed_n mixed_accounts ref_n ref_accounts clusters mixed_rate ref_rate gap se lo hi'.split()).to_csv(dest/'composition.csv',index=False)


