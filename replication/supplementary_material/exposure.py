"""Run after prepare.py with array directory and path to posts.csv. No account IDs in output."""
import numpy as np,pandas as pd,sys
from pathlib import Path
out=Path(__file__).parent
def arr(k):return np.load(Path(sys.argv[1])/(k+'.npy'),mmap_mode='r')
u,q,t,k,f=map(arr,'own parent date kind first'.split())
pos=np.zeros(len(u),bool); accepted=pos.copy()
stamp=np.zeros(len(u),'i8')
for d in pd.read_csv(sys.argv[2],usecols=[0,2,4,5],chunksize=750000):
    i=d.post_id.values
    pos[i]=d.score>0
    a=d.accepted_answer_id.dropna().astype(int).values
    accepted[a[a<len(u)]]=True
    j=t[i]>=228
    if j.any():stamp[i[j]]=pd.to_datetime(d.creation_date[j],format='ISO8601').values.astype('datetime64[ms]').astype('i8')
cover=[];records=[];reach=[]
first=np.full(len(u),np.iinfo(np.int64).max,dtype="i8")
for y in range(2019,2024):
    s=12*(y-2000)
    ids=np.flatnonzero((t>=s)&(t<s+12)&(k==1))
    a=np.flatnonzero((t>=s)&(t<s+13)&(k==2))
    a=a[(t[q[a]]>=s)&(t[q[a]]<s+12)&(k[q[a]]==1)]
    dt=stamp[a]-stamp[q[a]]
    peer=(u[a]>0)&(u[q[a]]>0)&(u[a]!=u[q[a]])
    z=[y,len(ids),sum(u[ids]>0)]
    for eligible in [np.ones(len(a),bool),peer]:
        for day in [1,7,30]:
            z.append(len(np.unique(q[a[(dt>=0)&(dt<=day*86400000)&eligible]])))
    cover.append(z)
    if y==2023:break
    i=np.flatnonzero((t>=s)&(t<s+12)&(u>0))
    b=pd.DataFrame({'u':u[i],'a':k[i]==2}).groupby('u').a.agg(['size','sum'])
    b=b[(b['sum']>0)&b['size'].between(6,10)].copy()
    b['mixed']=b['size']!=b['sum'];b['est']=f[b.index]<s
    a=np.flatnonzero((t>=s+12)&(t<s+24)&(k==2)&(u>0))
    a=a[(u[q[a]]>0)&(u[q[a]]!=u[a])]
    # All earlier answers preclude an earliest answer in a later year.
    anyans=np.flatnonzero((t<s+24)&(k==2)&(t>=s+12))
    if y==2019:
        prev=np.flatnonzero((t<s+12)&(k==2))
        first[q[prev]]=0
        del prev
    np.minimum.at(first,q[anyans],stamp[anyans])
    yrs=pd.DataFrame({'u':u[a],'recipient':u[q[a]],'earliest':stamp[a]==first[q[a]]})
    b['multiple']=b.index.isin(yrs.groupby('u').recipient.nunique().loc[lambda z:z>=2].index)
    b['earliest']=b.index.isin(yrs[yrs.earliest].u)
    reach.append(b.reset_index().assign(year=y))
    for window in [6,12]:
        j=a[t[a]<s+12+window]
        frame=pd.DataFrame({'u':u[j],'month':t[j]-s-12,'positive':pos[j],'accepted':accepted[j]})
        g=frame.groupby('u').agg(count=('month','size'),first=('month','min'),positive=('positive','max'),accepted=('accepted','max'))
        r=b.join(g).reset_index().assign(year=y,window=window)
        r['count']=r['count'].fillna(0).astype(int)
        for l in ['positive','accepted']:r[l]=r[l].eq(True).astype(int)
        records.append(r)
pd.DataFrame(cover,columns='year questions known any1 any7 any30 peer1 peer7 peer30'.split()).to_csv(out/'archive_coverage.csv',index=False)
d=pd.concat(records,ignore_index=True)
rows=[]
keys=['year','est','size']
for window in [6,12]:
    b=d[d.window==window]
    for label,extra in [('all',[]),('providers',[]),('quarter',['quarter']),('count_quarter',['count','quarter'])]:
        x=b.copy() if label=='all' else b[b['count']>0].copy()
        x['quarter']=x['first']//3
        m=x[x.mixed].copy();c=x[~x.mixed].copy()
        ref=c.groupby(keys+extra)
        m=m.join(ref.u.size().rename('n'),on=keys+extra).dropna(subset=['n'])
        assert m.groupby(keys).ngroups==40
        w=1/(40*m.groupby(keys).u.transform('size'))
        weights=m.assign(w=w).groupby(keys+extra).w.sum()
        c=c.join(weights.rename('w'),on=keys+extra).dropna(subset=['w'])
        cw=c.w/c.groupby(keys+extra).u.transform('size')
        for metric in ['positive','accepted']:
            p=c.groupby(keys+extra)[metric].mean()
            residual=m[metric]-m.join(p.rename('p'),on=keys+extra).p
            influence=w*(residual-residual.groupby([m[v] for v in keys]).transform('mean'))
            ctrl=-cw*(c[metric]-c.groupby(keys+extra)[metric].transform('mean'))
            se=100*np.linalg.norm(pd.concat([influence.groupby(m.u).sum(),ctrl.groupby(c.u).sum()]).groupby(level=0).sum())
            a=100*w.dot(m[metric]);v=100*cw.dot(c[metric])
            rows.append([window,label,metric,len(m),len(c),a,v,a-v,a-v-1.96*se,a-v+1.96*se])
z=pd.DataFrame(rows,columns='months sample outcome mixed_n reference_n mixed_rate reference_rate gap low high'.split())
z.to_csv(out/'conditional.csv',index=False)
print(z.round(2).to_string(index=False))
b=pd.concat(reach,ignore_index=True)
outcomes=[]
for name in ['multiple','earliest']:
    g=b.groupby(keys+['mixed'])
    p=g[name].mean()
    gaps=(p.xs(True,level=3)-p.xs(False,level=3))*100
    inf=(b[name].astype(float)-g[name].transform('mean'))*np.where(b.mixed,1,-1)*100/40/g.u.transform('size')
    h=1.96*np.linalg.norm(inf.groupby(b.u).sum())
    outcomes.append(['archive',name,gaps.mean(),gaps.mean()-h,gaps.mean()+h])
for x in z[(z.months==12)&(z['sample']=='all')].itertuples():
    outcomes.append(['archive',x.outcome,x.gap,x.low,x.high])
for year,b in pd.read_csv(out/'SEDE/recognition_later.csv').groupby('start_year'):
    for name in ['multiple','positive','accepted']:
        r=b[name]/b.accounts
        diff=10*(r[b.mixed==1].sum()-r[b.mixed==0].sum())
        h=19.6*np.sqrt((r*(1-r)/(b.accounts-1)).sum())
        outcomes.append([str(year),name,diff,diff-h,diff+h])
a=pd.DataFrame(outcomes,columns=['source','outcome','gap','low','high'])
b=a.merge(pd.read_csv(out/'recognition_gaps.csv'),on=['source','outcome'])
assert len(b)==10 and np.allclose(b.gap_x,b.gap_y)
a.to_csv(out/'recognition_intervals.csv',index=False)
