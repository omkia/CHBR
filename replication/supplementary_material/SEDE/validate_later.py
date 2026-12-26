"""Check the two latest SEDE exports against the preceding grouped files."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).parent
def read(name):return pd.read_csv(p/(name+'.csv'))
def numeric(x):
    assert x.notna().all().all() and (x>=0).all().all() and ((x%1)==0).all().all()
def volume(x):
    numeric(x)
    keys=['established','volume','mixed']
    assert set(x.start_year)=={2023,2024} and not x.duplicated(['start_year']+keys).any()
    assert x.volume.between(2,20).all() and x.mixed.isin([0,1]).all() and x.established.isin([0,1]).all()
    assert (x.accounts>0).all() and (x.answered<=x.returned).all() and (x.returned<=x.accounts).all()
    rows=[]
    for y,b in x.groupby('start_year'):
        old=read('replication_'+str(y))
        old=old[(old.answers>0)&(old.volume>=6)].copy()
        old['returned']=old.accounts-old.silent
        old['answered']=old.a_only+old.both
        old['mixed']=(old.answers!=old.volume).astype(int)
        fields=['accounts','returned','answered']
        pd.testing.assert_frame_equal(old.groupby(keys)[fields].sum(),b[b.volume.between(6,10)].set_index(keys)[fields].sort_index(),check_dtype=False)
        for lo,hi in [(2,2),(3,3),(4,5),(6,10),(11,20)]+[(v,v) for v in range(4,21)]:
            v=b[b.volume.between(lo,hi)].set_index(keys)
            for outcome in ['returned','answered']:
                rates=(v[outcome]/v.accounts).unstack('mixed')
                n=v.accounts.unstack('mixed')
                ok=rates.dropna().index
                g=100*(rates.loc[ok,1]-rates.loc[ok,0]).mean()
                var=(rates*(1-rates)/(n-1)).fillna(.25)
                h=196*np.sqrt(var.loc[ok].sum().sum())/len(ok)
                rows.append([y,lo,hi,outcome,len(ok),n.loc[ok].min().min(),g,g-h,g+h])
    result=pd.DataFrame(rows,columns='year lo hi outcome strata smallest_cell gap low high'.split())
    result.to_csv(p/'volume_gaps.csv',index=False)
    print(result[(result.lo<=3)|(result.lo!=result.hi)].round(2).to_string(index=False))
def check_coverage(x):
    numeric(x)
    assert sorted(x.post_year)==[2023,2024,2025]
    old=read('coverage').query('post_type==1 and post_year>=2023').set_index('post_year')
    x=x.set_index('post_year').sort_index()
    assert x.questions.eq(old.posts).all() and x.known.eq(old.posts-old.unlinked).all()
    for prefix in ['any','peer']:
        assert (x[prefix+'1']<=x[prefix+'7']).all() and (x[prefix+'7']<=x[prefix+'30']).all()
    assert (x.any30<=x.questions).all() and (x.peer30<=x.known).all()
    for j in ['1','7','30']:assert (x['peer'+j]<=x['any'+j]).all()
    print(x.iloc[:,2:].div(x.questions,axis=0).mul(100).round(2))
if __name__=='__main__':
    for name,check in [('volume_later',volume),('question_coverage',check_coverage)]:
        if (p/(name+'.csv')).exists():check(read(name))
