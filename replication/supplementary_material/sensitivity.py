"""Descriptive sensitivity checks. Inputs are private panel files. Outputs contain aggregates only."""
from pathlib import Path
import numpy as np,pandas as pd,sys
p=Path(sys.argv[1])
dest=Path(__file__).parent
rows=[];details=[];boots=[]
def read(y,offset=0):
 d=pd.read_pickle(p/f'panel{offset}_{y}.pkl')
 assert not d.u.duplicated().any()
 return d
def prep(d):
 d=d.copy()
 d['timing']=pd.cut(d['last'],[-1,5,8,11],labels=False)*3+pd.cut(d.active,[0,2,4,12],labels=False)
 d['experience']=pd.cut(d.prior_a,[-1,0,2,5,10000000],labels=False)
 d['priorask']=(d.prior_q>0).astype(int)
 d['areg']=pd.cut(d.age,[-101,-12,11,35,71,10000],labels=False)
 d['demand']=pd.cut(d.topic_supply,[-1,99,999,9999,10000000],labels=False)
 d['alate']=pd.cut(d.alast,[-1,5,8,11],labels=False)
 return d
def endpoints(d,s=''):
 if s!='24':x=d[['posts'+s,'answers'+s,'external'+s]].values
 if s=='24':x=d[['posts','answers','external']].values+d[['postsnext','answersnext','externalnext']].values
 assert not np.isnan(x).any()
 return (x>0).astype(float)
def run(name,d,v='n',extra=(),low=6,high=10,cut=1,s='',boot=False,target='equal',end=None):
 b=d[d[v].between(low,high)].copy()
 columns=['year','est',v]
 key=columns+list(extra)
 g=b.groupby(key,sort=True).ngroup().to_numpy()
 mix=b.mix.to_numpy()
 counts=np.bincount(g*2+mix,minlength=2*(g.max()+1)).reshape(-1,2)
 keep=(counts.min(axis=1)>=cut)[g]
 x=b[keep].copy()
 ids,ix=np.unique(g[keep],return_inverse=True)
 x['cell']=ix
 sizes=counts[ids].sum(axis=1)
 pool=x.drop_duplicates('cell').sort_values('cell')[columns].copy()
 pool['size']=sizes
 w=(pool['size']/pool.groupby(columns)['size'].transform('sum')).to_numpy()
 if target=='pooled':w=sizes/sizes.sum()
 w=w/w.sum()
 idx=ix*2+mix[keep]
 y=endpoints(x,s) if end is None else end(x)
 def rates(weights):
  den=np.bincount(idx,weights)
  assert den.min()>0
  return np.stack([np.bincount(idx,weights*z)/den for z in y.T],axis=1).reshape(-1,2,3)
 r=rates(np.ones(len(x)))
 est=(w[:,None,None]*r).sum(axis=0)*100
 gap=est[1]-est[0]
 rows.append([name,len(b),len(x),x.u.nunique(),len(ids),*est[0],*est[1],*gap,gap[0]-gap[1]])
 for (yr,h),loc in pool.groupby(['year','est']).indices.items():
  rate=np.average(r[loc],axis=0,weights=w[loc])*100
  details.append([name,yr,h,len(loc),*rate[0],*rate[1],*(rate[1]-rate[0])])
 if boot:
  rng=np.random.default_rng(20261220)
  u,ui=np.unique(x.u,return_inverse=True)
  sim=[]
  for i in range(999):
   # Exponential account weights, reused in every year. Refit rates, hold design weights fixed.
   rb=rates(rng.exponential(size=len(u))[ui])
   delta=(w[:,None]*(rb[:,1]-rb[:,0])).sum(axis=0)*100
   sim.append([*delta,delta[0]-delta[1]])
  for k,o in enumerate(['return','answer','other','qonly']):
   boots.append([name,o,999,*np.quantile(np.array(sim)[:,k],[.025,.975])])
 print(name,len(x),gap.round(2),flush=True)
d=prep(pd.concat([read(i) for i in range(2019,2023)],ignore_index=True))
b=d[d.n.between(6,10)].copy()
assert len(b)==201842
assert (b.mix.sum(),len(b)-b.mix.sum())==(151757,50085)
run('base',b,boot=True)
run('observed_volume',b,target='pooled')
run('registered_by_year_end',b[b.age>=-11])
run('consistent_creation',b[b.age>=b.tenure])
run('cross_account_experience',d[d.n<=20],v='ext')
run('cross_account_time',d[d.n<=20],v='ext',extra=['timing','experience','priorask'],cut=10)
run('both_accounts',b[(b.ext>0)&(b.selfans==0)],extra=['timing','experience','priorask'],cut=10)
run('earliest_count',b.sort_values('year').drop_duplicates('u'),extra=['timing','experience','priorask'],cut=10)
run('no_wiki',b[~b.wiki])
run('no_self',b[b.selfans==0])
run('already_other',b[b.ext>0])
run('all_other',b[b.ext==b.na])
run('one_question_timed',b[b.n-b.na<=1],extra=['timing','experience','priorask'],cut=10)
for j in range(1,6):run('questions_'+str(j),b[(b.n==b.na)|(b.n-b.na==j)])
run('one_q_no_self',b[(b.n-b.na<=1)&(b.selfans==0)])
run('mostly_answers',b[b.na*2>b.n])
run('at_least_two_months',b[b.active>=2])
run('active_last_quarter',b[b['last']>=9])
run('earliest_eligible',b.sort_values('year').drop_duplicates('u'))
run('prior_year_inactive',b[b.prior_n==0])
run('within_time',b,extra=['timing'],cut=10)
run('exact_activity',b,extra=['active','last'],cut=5)
run('history_time',b,extra=['timing','experience','priorask'],cut=10,boot=True)
run('age_time',b,extra=['areg','timing'],cut=10)
run('answer_recency',b,extra=['alate','experience'],cut=10)
run('topic',b[b.atag>0],extra=['atag'],cut=5)
run('demand_time',b[b.atag>0],extra=['timing','demand'],cut=10)
run('equal_answers',d,v='na',boot=True)
run('equal_answers_time',d,v='na',extra=['timing','experience','priorask'],cut=10,boot=True)
run('equal_answers_one_q',d[d.n-d.na<=1],v='na')
run('equal_answers_all_other',d[d.na==d.ext],v='na')
run('equal_answers_alate',d,v='na',extra=['alate','experience'],cut=10)
for k in ('3','6','9'):run('months'+k,b,s=k)
run('months24',b[b.year<=2021],s='24')
run('months12_paired',b[b.year<=2021])
run('year2',b[b.year<=2021],s='next')
run('repeat_threshold',b,end=lambda x:(x[['posts','answers','external']].values>=2).astype(float))
for i in range(2019,2023):run('omit'+str(i),b[b.year!=i])
for lo,hi in [(2,2),(3,3),(4,5),(5,10),(6,9),(7,10),(11,20),(2,20)]:
 run(f'volume_{lo}_{hi}',d,low=lo,high=hi)
for offset,years,label in [(0,range(2012,2019),'earlier'),(6,range(2018,2022),'july')]:
 h=pd.concat([read(i,offset) for i in years],ignore_index=True)
 run(label,h)
 run(label+'_answers',h,v='na')
 del h
cols=['return','answer','other']
names=['only_'+c for c in cols]+['mixed_'+c for c in cols]+cols
pd.DataFrame(rows,columns=['test','eligible','retained','accounts','cells']+names+['qonly']).to_csv(dest/'sensitivity.csv',index=False)
pd.DataFrame(details,columns=['test','year','est','cells']+names).to_csv(dest/'sensitivity_by_year.csv',index=False)
pd.DataFrame(boots,columns=['test','outcome','draws','low','high']).to_csv(dest/'bootstrap.csv',index=False)




