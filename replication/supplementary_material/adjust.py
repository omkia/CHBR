"""Descriptive logistic standardization, linkage sensitivity and overlap diagnostics."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
from scipy.special import expit
from scipy.sparse import csr_matrix,hstack
from scipy.optimize import minimize
p=Path(sys.argv[1])
dest=Path(__file__).parent
dest.mkdir(exist_ok=True)
d=pd.concat([pd.read_pickle(p/f'panel0_{i}.pkl') for i in range(2019,2023)],ignore_index=True)
d['ret']=(d.posts>0).astype(int)
d['ans']=(d.answers>0).astype(int)
d['oth']=(d.external>0).astype(int)
out=[];bal=[];tip=[];restricted=[]
loss=pd.read_csv(dest/'owner_loss.csv')
def indicators(cat):
 code,uniq=pd.factorize(cat,sort=True)
 assert code.min()>=0
 return csr_matrix((np.ones(len(cat)),(np.arange(len(cat)),code)),shape=(len(cat),len(uniq)))[:,1:]
for v in ['n','na']:
 b=d[d[v].between(6,10)].copy()
 b['cell']=b.groupby(['year','est',v]).ngroup()
 w=1/b.groupby('cell').u.transform('size').values
 w=w/w.sum()
 b['recent']=b['last']>=9
 b['recent_a']=b.alast>=9
 b['any_prior']=b.prior_a>0
 b['popular']=b.topic_supply>=10000
 b['nq']=b.n-b.na
 for name in ['n','na','nq','active','recent','recent_a','any_prior','popular','selfans','ext']:
  means=b.groupby(['mix','cell'])[name].mean().groupby(level=0).mean()
  bal.append([v,name,*means.values])
 top=b.atag.value_counts().head(30).index
 features=[pd.cut(b.active,[0,1,2,3,4,5,6,12]),b['last'],pd.cut(b.age,[-101,11,35,71,10000]),pd.cut(b.tenure,[-12,11,35,71,10000]),pd.cut(b.prior_a,[-1,0,2,5,10,1e8]),pd.cut(b.prior_q,[-1,0,2,5,10,1e8]),b.atag.where(b.atag.isin(top),-1),pd.cut(b.topic_supply,[-1,99,999,9999,1e8])]
 X=hstack([np.ones((len(b),1)),indicators(b.cell)]+[indicators(c) for c in features],format='csr')
 X=(X@__import__('scipy').sparse.diags(1/np.sqrt(np.asarray(X.mean(axis=0)).ravel()))).tocsr()
 # Fit each role separately. Standardize predictions to identical pooled profile within each count-year-history stratum.
 for label in ['mix','ret','ans','oth']:
  pred=[]
  for role in ([None] if label=='mix' else [0,1]):
   mask=np.ones(len(b),bool) if role is None else (b.mix==role).values
   x=X[mask]; y=b[label].values[mask]
   def obj(beta):
    eta=x@beta
    return np.mean(np.logaddexp(0,eta)-eta*y),x.T@(expit(eta)-y)/len(y)
   fit=minimize(obj,np.zeros(x.shape[1]),method='L-BFGS-B',jac=True,options={'maxiter':1200,'ftol':1e-12,'gtol':1e-7})
   assert fit.success,fit.message
   print(v,label,role,fit.nit,np.abs(fit.jac).max(),flush=True)
   pred.append(expit(X@fit.x))
  if label=='mix':
   ok=(pred[0]>=.05)&(pred[0]<=.95)
   sub=b[ok];score=pred[0][ok];idx=sub.cell.to_numpy()*2+sub.mix.to_numpy()
   ow=np.where(sub.mix==1,1-score,score)
   for endpoint in ['ret','ans','oth']:
    r=(np.bincount(idx,weights=ow*sub[endpoint].values)/np.bincount(idx,weights=ow)).reshape(-1,2)
    assert np.isfinite(r).all() and len(r)==40
    restricted.append([v,endpoint,len(sub),*r.mean(axis=0)*100,(r[:,1]-r[:,0]).mean()*100])
   bal.append([v,'outside_05_95',*[( (pred[0][b.mix==k]<.05)|(pred[0][b.mix==k]>.95)).mean() for k in (0,1)]])
  else:
   lo,hi=[100*(w*q).sum() for q in pred]
   out.append([v,label,lo,hi,hi-lo])
   print(out[-1],flush=True)
 if v=='n':
  for yr,h in b.groupby('year'):
   for name,k in [('ret',0),('ans',1)]:
    group=h[h.mix==k].groupby('cell')[name].agg(['size','sum']).sort_values('size')
    gap=abs(h.groupby(['mix','cell'])[name].mean().groupby(level=0).mean().diff().iloc[1])
    cost=0; remain=gap
    for size,success in group.values:
     moves=min(size-success,np.ceil(remain*size*len(group)))
     cost+=moves
     remain-=moves/(size*len(group))
     if remain<=1e-12:break
    avail=loss[(loss.year==yr+1)&((loss.type==2) if k else True)]['sum'].sum()
    tip.append([yr,name,gap*100,int(cost),int(avail),cost/avail])
pd.DataFrame(out,columns=['match','endpoint','only','mixed','gap']).to_csv(dest/'adjusted.csv',index=False)
pd.DataFrame(bal,columns=['match','measure','only','mixed']).to_csv(dest/'balance.csv',index=False)
pd.DataFrame(tip,columns=['baseline','endpoint','gap_abs','minimum_flips','unlinked_posts','fraction']).to_csv(dest/'tipping.csv',index=False)





pd.DataFrame(restricted,columns=['match','endpoint','rows','only','mixed','gap']).to_csv(dest/'overlap.csv',index=False)
