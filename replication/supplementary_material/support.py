import sys,numpy as np,pandas as pd
from pathlib import Path
out=Path(__file__).parent
def arr(k):return np.load(Path(sys.argv[1])/(k+'.npy'),mmap_mode='r')
u,q,t,k,f=map(arr,'own parent date kind first'.split())
blocks=[]
for y in range(2019,2023):
    s=12*(y-2000)
    i=np.flatnonzero((t>=s)&(t<s+12)&(u>0))
    d=pd.DataFrame({'u':u[i],'a':k[i]==2,'m':t[i]-s}).groupby('u').agg(n=('m','size'),a=('a','sum'),months=('m','nunique'),last=('m','max'))
    d=d[(d.a>0)&(d.n<=20)].copy()
    d['est']=f[d.index]<s
    d['prior']=pd.Series(u[(t>=s-12)&(t<s)&(u>0)]).value_counts().reindex(d.index,fill_value=0).clip(upper=2)
    j=np.flatnonzero((t>=s+12)&(t<s+24)&(u>0))
    h=j[k[j]==2]
    for name,ids in [('ret',j),('ans',h),('other',h[(u[q[h]]>0)&(u[q[h]]!=u[h])])]:d[name]=d.index.isin(u[ids]).astype(int)
    blocks.append(d.assign(year=y).reset_index())
d=pd.concat(blocks,ignore_index=True)
d['mixed']=d.a<d.n
Y=['ret','ans','other']
cells=['year','est','n']
rows=[]
for v,b in d[d.n>=2].groupby('n'):
    g=b.groupby(cells+['mixed'])
    p=g[Y].transform('mean')
    delta=(b[Y]-p).mul(np.where(b.mixed,1,-1)/g.u.transform('size')*100/8,axis=0)
    se=np.sqrt(delta.groupby(b.u).sum().pow(2).sum())
    a=g[Y].mean()
    gap=(a.xs(True,level=3)-a.xs(False,level=3)).mean()*100
    for name in Y:rows.append([v,name,gap[name],se[name]])
pd.DataFrame(rows,columns=['volume','outcome','gap','se']).to_csv(out/'gradient.csv',index=False)
m=d[d.mixed&d.n.between(6,10)].copy()
c=d[~d.mixed&(d.n<=10)]
assert len(m)==151757
rows=[]
for label,extra in [('base',[]),('coarse',['m3','quarter','prior']),('exact',['months','last','prior'])]:
    m1=m.assign(m3=m.months.clip(upper=3),quarter=m['last']//3)
    c1=c.assign(m3=c.months.clip(upper=3),quarter=c['last']//3)
    for match in ['n','a']:
        keys=['year','est',match]+extra
        ref=c1.groupby(keys)[Y].mean().add_prefix(match)
        m1=m1.join(ref,on=keys)
    z=m1.dropna()
    assert z.groupby(cells).ngroups==40
    for match in ['n','a']:
        unadjusted=z.join(c1.groupby(['year','est',match])[Y].mean().add_prefix('ref'),on=['year','est',match])
        for name in Y:
            simple=(unadjusted[name]-unadjusted['ref'+name]).groupby([z[x] for x in cells]).mean().mean()*100
            rows.append([label+'_restricted',len(z),match,name,simple])
            diff=(z[name]-z[match+name]).groupby([z[x] for x in cells]).mean().mean()*100
            rows.append([label,len(z),match,name,diff])
r=pd.DataFrame(rows,columns=['spec','mixed_n','match','outcome','gap'])
r.to_csv(out/'common_support.csv',index=False)
print(r.round(3))

