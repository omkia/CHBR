"""Private processing only. Run after prepare.py with the same private directory."""
from pathlib import Path
import numpy as np,pandas as pd,sys
p=Path(sys.argv[1])
def get(k):return np.load(p/(k+'.npy'),mmap_mode='r')
own,parent,date,kind,tag,first,age,wiki=map(get,'own parent date kind tag first age wiki'.split())
def events(t):
 i=np.flatnonzero((date>=t)&(date<t+12)&(own>0)).astype('i4')
 q=np.where(kind[i]==1,i,parent[i])
 other=(kind[i]==2)&(own[q]>0)&(own[q]!=own[i])
 return pd.DataFrame(dict(u=own[i],m=date[i]-t,a=(kind[i]==2).astype('i4'),other=other.astype('i4'),selfans=((kind[i]==2)&(own[q]==own[i])).astype('i4'),tag=tag[q],wiki=wiki[i]))
def make(y,offset,b,f,pr,second):
 t=12*(y-2000)+offset
 g=b.groupby('u',sort=False)
 d=g.agg(n=('a','size'),na=('a','sum'),ext=('other','sum'),selfans=('selfans','sum'),active=('m','nunique'),last=('m','max'),wiki=('wiki','max'))
 d=d[(d.na>0)&((d.n.between(2,20))|(d.na.between(6,10)))].copy()
 d['mix']=(d.n>d.na).astype(int)
 d['year']=y
 d['est']=(first[d.index]<t).astype(int)
 d['age']=(t-age[d.index]).astype(int)
 d.loc[age[d.index]<0,'age']=-100
 d['tenure']=t-first[d.index]
 # Last baseline answer by post ID, not last question.
 ans=b[b.a==1]
 last=ans.drop_duplicates('u',keep='last').set_index('u')
 d['atag']=last.tag
 d['topic_supply']=d.atag.map(b[b.a==0].tag.value_counts())
 d['alast']=ans.groupby('u').m.max()
 d['prior_a']=pr.groupby('u').a.sum()
 d['prior_n']=pr.groupby('u').size()
 d['prior_q']=d.prior_n-d.prior_a
 def follow(e,s):
  h=e.groupby('u',sort=False)
  d['posts'+s]=h.size()
  d['answers'+s]=h.a.sum()
  d['external'+s]=h.other.sum()
 follow(f,'')
 for k in (3,6,9):follow(f[f.m<k],str(k))
 if second is not None:follow(second,'next')
 d=d.fillna(0).reset_index()
 d.to_pickle(p/f'panel{offset}_{y}.pkl')
 print(y,offset,len(d),flush=True)
for offset,start,end in [(0,2012,2022),(6,2018,2021)]:
 def ev(y):return events((y-2000)*12+offset)
 pr,b,f=map(ev,[start-1,start,start+1])
 for y in range(start,end+1):
  second=ev(y+2) if y<end else None
  make(y,offset,b,f,pr,second)
  pr,b,f=b,f,second


