"""Event-based verification and new sensitivity inputs. Run after prepare.py."""
import numpy as np,pandas as pd,sys
from pathlib import Path
p=Path(sys.argv[1]); dest=Path(__file__).parent
def get(k):return np.load(p/(k+'.npy'),mmap_mode='r')
own,parent,date,kind,first=map(get,'own parent date kind first'.split())
def yearblock(t):
 i=np.flatnonzero((date>=t)&(date<t+12)&(own>0))
 j=i[kind[i]==2]
 q=own[parent[j]]
 s=pd.DataFrame({'u':own[j],'month':date[j],'self_n':own[j]==q,'other':(q>0)&(own[j]!=q),'unknown':q==0})
 a=s.groupby('u').agg(answers=('u','size'),months=('month','nunique'),self_n=('self_n','sum'),other=('other','sum'),unknown=('unknown','sum'))
 b=pd.Series(own[i]).value_counts(sort=False).rename('n').to_frame().join(a).fillna(0).astype('int32')
 assert (b.answers==b.other+b.self_n+b.unknown).all()
 return b
orig=pd.read_csv(dest/'exact.csv')
parts=[];flow=[]
for shift,start,end in [(0,2012,2022),(6,2018,2021)]:
 t=(start-2000)*12+shift
 b=yearblock(t)
 for year in range(start,end+1):
  f=yearblock(t+12)
  rows=b.join(f.add_prefix('f_')).fillna(0)
  rows['year']=year;rows['est']=(first[rows.index]<t).astype('int8')
  rows['role']=np.where(rows.answers==0,1,np.where(rows.answers==rows.n,2,3))
  rows['lower']=rows.n.clip(upper=21)
  rows['silent']=rows.f_n==0
  rows['q']=(rows.f_n>0)&(rows.f_answers==0)
  rows['a']=(rows.f_answers>0)&(rows.f_answers==rows.f_n)
  rows['both']=(rows.f_answers>0)&(rows.f_answers<rows.f_n)
  rows['external']=rows.f_other>0
  if shift==0 and year>=2019:
   rows['group']=np.where(rows.est==1,'E','N')
   key=['year','group','role','lower']
   h=rows.groupby(key)[['external','silent','q','a','both']].sum()
   ref=orig[orig.year==year].set_index(key)
   pd.testing.assert_frame_equal(h.reindex(ref.index,fill_value=0),ref[h.columns],check_dtype=False)
   assert len(rows)==ref.n.sum()
   old=b.index[b.answers>0]; new=f.index[f.answers>0]
   flow.append([year,len(old),len(new),len(old.intersection(new)),len(old.difference(new)),len(new.difference(old)),b.answers.sum(),f.answers.sum()])
  rows=rows[(rows.n<=10)&((rows.n>=6)|(rows.role==2))].copy()
  rows.index.name='u'
  rows.reset_index().to_pickle(p/f'check_{shift}_{year}.pkl')
  print(shift,year,len(rows),flush=True)
  b=f;t+=12
pd.DataFrame(flow,columns='year baseline_answerers next_answerers continuing absent_from_answering entrants_or_returners baseline_answers next_answers'.split()).to_csv(dest/'answerer_flows.csv',index=False)

