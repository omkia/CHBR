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
    j=i[k[i]==2]
    am=pd.DataFrame({'u':u[j],'month':t[j]-s}).groupby('u').month.agg(['nunique','max'])
    d['am']=am['nunique'];d['al']=am['max']
    blocks.append(d.assign(year=y).reset_index())
d=pd.concat(blocks,ignore_index=True)
d['mixed']=d.a<d.n
Y=['ret','ans','other']
cells=['year','est','n']
m=d[d.mixed&d.n.between(6,10)].copy()
c=d[~d.mixed&(d.n<=10)].copy()
assert (m.months>m.a).sum()==81121
extras={'all':['months','last','prior'],'answer':['am','al','prior'],'initial':[]}
def key(match,timing):return ['year','est',match]+extras[timing]
for t in ['all','answer']:
    for match in ['n','a']:
        ks=key(match,t)
        m=m.join(c.groupby(ks).size().rename(t+match),on=ks)
z=m.dropna(subset=['alla','alln','answera','answern']).copy()
assert len(z)==69581
assert (c.am==c.months).all() and (c.al==c['last']).all()
z['same']=(z.am==z.months)&(z.al==z['last'])
z['later']=z.al<z['last']
z['extra']=z.am<z.months
z['minref']=z[['alla','alln','answera','answern']].min(axis=1)
for tag in ['all','answer']:
 ks=key('a',tag)
 z=z.join(c.groupby(ks).ans.mean().rename(tag),on=ks)
rows=[]
for label,b in [('main',z),('min5',z[z.minref>=5]),('min10',z[z.minref>=10]),('first',z[~z.est]),('established',z[z.est])]+[(str(i),v) for i,v in z.groupby('year')]:
 for mode in ['equal','mixed']:
    w=1/b.groupby(cells).u.transform('size') if mode=='equal' else pd.Series(1.,index=b.index)
    w=w/w.sum()
    est=[100*w.dot(b[k]) for k in ['ans','all','answer','same','later','extra']]
    rows.append([label,mode,len(b),b.groupby(cells).ngroups,*est,est[0]-est[1],est[0]-est[2],est[1]-est[2]])
r=pd.DataFrame(rows,columns='sample weights N cells observed ref_any ref_ans identical_pct later_pct extra_pct gap_any gap_ans paired'.split())

r.to_csv(out/'paired_review.csv',index=False)
w=1/z.groupby(cells).u.transform('size')/40
parts=z.assign(weight=w,delta=(z['all']-z.answer)*w*100).groupby(['extra','later']).agg(n=('u','size'),weight=('weight','sum'),delta=('delta','sum'))
parts.to_csv(out/'paired_components.csv')
assert np.isclose(parts.delta.sum(),r.iloc[0].paired)
print('full eligible',m.groupby('est').size(),z.groupby('est').size())
stats=[]; hist={}
for label,b in [('main',z),('first',z[~z.est]),('established',z[z.est]),('min5',z[z.minref>=5]),('min10',z[z.minref>=10])]:
 for mode in ['equal','mixed']:
  wt=1/b.groupby(cells).u.transform('size') if mode=='equal' else pd.Series(1.,index=b.index)
  wt=100*wt/wt.sum()
  v={}
  for tag in ['all','answer']:
   ks=key('a',tag)
   err=b.ans-b[tag]
   centered=err-err.groupby([b[k] for k in cells]).transform('mean') if mode=='equal' else err-err.mean()
   im=(wt*centered).groupby(b.u).sum()
   mass=b.assign(weight=wt).groupby(ks).weight.sum()
   ctrl=c.join(mass.rename('mass'),on=ks).dropna(subset=['mass'])
   gc=ctrl.groupby(ks).ans
   ic=-ctrl.mass*(ctrl.ans-gc.transform('mean'))/gc.transform('size')
   v[tag]=(wt.dot(err),im.add(ic.groupby(ctrl.u).sum(),fill_value=0))
  v['paired']=(v['answer'][0]-v['all'][0],v['answer'][1].subtract(v['all'][1],fill_value=0))
  if label in ['first','established'] and mode=='equal':hist[label]=v
  for tag,(gap,ifn) in v.items():
   h=1.96*np.linalg.norm(ifn)
   stats.append([label,mode,tag,len(b),gap,gap-h,gap+h])
for tag in ['all','answer','paired']:
    g1,i1=hist['first'][tag];g2,i2=hist['established'][tag]
    h=1.96*np.linalg.norm(i1.subtract(i2,fill_value=0))
    stats.append(['first_minus_established','equal',tag,len(z),g1-g2,g1-g2-h,g1-g2+h])
s=pd.DataFrame(stats,columns='sample weights timing N gap low high'.split())
s.to_csv(out/'paired_review_intervals.csv',index=False)

# Estimate the broad comparison and include sampling variation of pooled cell weights.
b=d[d.n.between(2,20)].copy()
assert len(b)==1136871
pooled=[]
extra=[]
for period in ['archive','2023','2024']:
    if period=='archive':
        r=b.groupby(cells+['mixed']).agg(accounts=('u','size'),ret=('ret','sum'),ans=('ans','sum')).reset_index()
        r['mixed']=r.mixed.astype(int)
    else:
        r=pd.read_csv(out/'SEDE/volume_later.csv')
        r=r[r.start_year==int(period)].rename(columns={'start_year':'year','established':'est','volume':'n','returned':'ret','answered':'ans'})
    r=r.set_index(cells+['mixed']).sort_index()
    n=r.accounts.unstack()
    assert n.notna().all().all() and (n>1).all().all()
    N=n.to_numpy().sum()
    assert len(n)==(152 if period=='archive' else 38)
    for endpoint in ['ret','ans']:
        rate=(r[endpoint]/r.accounts).unstack()
        gap=rate[1]-rate[0]
        for mode in ['equal','observed','volume','history']+([2019,2020,2021,2022] if period=='archive' else []):
            weights=n.sum(axis=1)/N if mode=='observed' else pd.Series(1/len(n),index=n.index)
            est=weights.dot(gap)
            target=(gap-est)/N if mode=='observed' else gap*0
            if mode in ('volume','history'):
                levels=['n'] if mode=='volume' else ['year','est']
                m=n.sum(axis=1).groupby(level=levels)
                weights=m.transform('sum')/(N*m.transform('size'))
                est=weights.dot(gap)
                target=(gap.groupby(level=levels).transform('mean')-est)/N
            if isinstance(mode,int):
                pick=n.index.get_level_values('year')==mode
                ny=n.loc[pick].to_numpy().sum()
                weights=n.sum(axis=1)*pick/ny
                est=weights.dot(gap)
                target=(gap-est)*pick/ny
            assert np.isclose(weights.sum(),1)
            if period=='archive':
                v=b.join(pd.DataFrame({'w':weights,'target':target}),on=cells)
                g=v.groupby(cells+['mixed'])[endpoint]
                inf=v.target+np.where(v.mixed,1,-1)*v.w*(v[endpoint]-g.transform('mean'))/g.transform('size')
                assert abs(inf.sum())<1.e-10
                se=np.linalg.norm(inf.groupby(v.u).sum())
            else:
                se=np.sqrt(((weights**2)*(rate*(1-rate)/n).sum(axis=1)+n.sum(axis=1)*target**2).sum())
            if mode not in ('equal','observed'):
                extra.append([period,mode,endpoint,ny if isinstance(mode,int) else N,100*est,100*(est-1.96*se),100*(est+1.96*se)])
                continue
            small=n.index.get_level_values('n')<=3
            pooled.append([period,mode,endpoint,N,len(n),weights[small].sum(),100*weights[small].dot(gap[small]),100*weights.dot(rate[1]),100*weights.dot(rate[0]),100*est,100*(est-1.96*se),100*(est+1.96*se)])
g=pd.DataFrame(pooled,columns='period weights outcome N cells small_share small_contribution mixed reference gap low high'.split())
g.to_csv(out/'scope.csv',index=False)
print(g.round(3).to_string(index=False))

pd.DataFrame(extra,columns='period target outcome N gap low high'.split()).to_csv(out/'weight_checks.csv',index=False)
