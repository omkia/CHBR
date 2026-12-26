"""Run with python validate.py coverage.csv yearfile.csv [remaining bucket CSVs for the same year]."""
import sys,pandas as pd,numpy as np
from pathlib import Path
def numbers(d):
 for k in d:
  if k not in ('site','last_post'):
   d[k]=pd.to_numeric(d[k].astype(str).str.replace(',','',regex=False))
   assert d[k].notna().all() and (d[k]>=0).all() and (d[k]%1==0).all(),k
def check(c,d):
 numbers(c);numbers(d)
 assert c.site.nunique()==d.site.nunique()==1 and c.site.iloc[0]==d.site.iloc[0]
 assert 'stackoverflow' in c.site.iloc[0].lower() and 'meta' not in c.site.iloc[0].lower()
 assert c.last_post.nunique()==1
 assert not c.duplicated(['post_year','post_type']).any()
 assert c.post_type.isin([1,2]).all() and (c.months_seen==12).all()
 assert (c.unlinked<=c.posts).all() and (c.owner_count<=c.posts).all()
 assert d.start_year.nunique()==d.buckets.nunique()==1
 y=int(d.start_year.iloc[0])
 assert pd.Timestamp(c.last_post.iloc[0])>=pd.Timestamp(y+2,1,1)
 assert len(c[c.post_year.isin([y,y+1])])==4
 assert set(d.bucket)==set(range(int(d.buckets.iloc[0])))
 key=['established','volume','answers','own_answer']
 assert not d.duplicated(['bucket']+key).any()
 assert d.established.isin([0,1]).all() and d.own_answer.isin([0,1]).all()
 assert d.volume.between(1,10).all() and (d.answers<=d.volume).all()
 assert ((d.volume>=6)|(d.answers==d.volume)).all() and (d.own_answer<=d.answers).all()
 assert (d.accounts==d.silent+d.q_only+d.a_only+d.both).all()
 assert (d.accounts>0).all() and (d.two_months<=d.two_answers).all()
 assert (d.two_answers<=d.a_only+d.both).all() and (d.other_answer+d.ambiguous<=d.a_only+d.both).all()
 assert (d.accounts*d.volume).sum()<=c.loc[c.post_year==y,'posts'].sum()
 z=d.groupby(key,as_index=False)[['accounts','silent','q_only','a_only','both','other_answer','two_answers','two_months','ambiguous']].sum()
 z['ret']=z.accounts-z.silent;z['ans']=z.a_only+z.both
 print('year',y,'site',c.site.iloc[0],'last post',c.last_post.iloc[0])
 for label,b in [('all',z),('exclude mixed self',z[(z.own_answer==0)|(z.answers==z.volume)])]:
  m=b[(b.volume>=6)&(b.answers>0)&(b.answers<b.volume)].copy()
  a=b[b.volume==b.answers].groupby(['established','volume']).sum(numeric_only=True)
  den=m.groupby(['established','volume']).accounts.transform('sum')
  assert m.groupby(['established','volume']).ngroups==10,'missing mixed stratum'
  w=m.accounts/den/10
  print(label,'mixed',m.accounts.sum(),'answer-only 6-10',a.loc[a.index.get_level_values(1)>=6,'accounts'].sum())
  for k in ['volume','answers']:
   ref=a.reindex(pd.MultiIndex.from_arrays([m.established,m[k]]))
   assert ref.accounts.notna().all(),'no support'
   names=['ret','ans','other_answer','two_answers','two_months']
   gaps=[round(float(100*(w*(m[n]/m.accounts-(ref[n]/ref.accounts).values)).sum()),3) for n in names]
   print(k,dict(zip(names,gaps)))
 return z
if __name__=='__main__':
 cov=pd.read_csv(sys.argv[1])
 d=pd.concat([pd.read_csv(x) for x in sys.argv[2:]],ignore_index=True)
 check(cov,d)

