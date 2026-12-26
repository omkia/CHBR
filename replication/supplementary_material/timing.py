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
rows=[];hrows=[]
def record(label,t,match,measure,n,g,inf):
    half=1.96*np.linalg.norm(inf)
    rows.append([label,t,match,measure,n,g,g-half,g+half])
def contrast(z,t,match,metric,interaction=False):
    ks=key(match,t)
    w=100/z.groupby(cells).u.transform('size')/40
    if interaction:w*=np.where(z.est,-2,2)
    ref=c.groupby(ks)[metric].mean()
    diff=z[metric]-z.join(ref.rename('pred'),on=ks).pred
    assert diff.notna().all()
    inf=w*(diff-diff.groupby([z[x] for x in cells]).transform('mean'))
    mass=z.assign(w=w).groupby(ks).w.sum()
    control=c.join(mass.rename('mass'),on=ks).dropna(subset=['mass'])
    gc=control.groupby(ks)[metric]
    ic=-control.mass*(control[metric]-gc.transform('mean'))/gc.transform('size')
    return w.dot(diff),pd.concat([inf.groupby(z.u).sum(),ic.groupby(control.u).sum()]).groupby(level=0).sum()
for subset,methods in [('full',['initial']),('all',['all']),('answer',['answer']),('shared',['all','answer'])]:
    cols=[method+k for method in methods if method!='initial' for k in ['a','n']]
    z=m.dropna(subset=cols) if cols else m
    assert z.groupby(cells).ngroups==40
    for match in ['n','a']:
        for metric in ['ans','ret']:
            v={}
            for t in dict.fromkeys(['initial']+methods):
                g,i=contrast(z,t,match,metric)
                v[t]=g,i
                record(subset,t,match,metric,len(z),g,i)
                if match=='n' and (subset=='full' or subset=='shared'):
                    gg,ii=contrast(z,t,match,metric,True)
                    h=1.96*np.linalg.norm(ii)
                    hrows.append(['archive',subset,t,metric,gg,gg-h,gg+h])
                if t!='initial':
                    record(subset,t+'-initial',match,metric,len(z),g-v['initial'][0],i.subtract(v['initial'][1],fill_value=0))
            if subset=='shared':
                record(subset,'answer-all',match,metric,len(z),v['answer'][0]-v['all'][0],v['answer'][1].subtract(v['all'][1],fill_value=0))
r=pd.DataFrame(rows,columns='subset timing match outcome mixed_n gap low high'.split())
r.to_csv(out/'timing.csv',index=False)
w=pd.read_csv(out/'weights.csv')
for (year,o),b in w[w.weights.isin(['first','established'])].groupby(['year','outcome']):
    x=b.set_index('weights')
    g=x.loc['first','gap']-x.loc['established','gap']
    h=np.linalg.norm(x.high-x.gap)
    hrows.append([year,'full','initial',o,g,g-h,g+h])
h=pd.DataFrame(hrows,columns='year subset timing outcome gap low high'.split())
h.to_csv(out/'moderation.csv',index=False)
print(r[(r.outcome=='ans')&(r.match=='a')].round(3))
print(h.round(3))
checks=[]
for method in ['all','answer']:
    for cutoff in [1,2,5,10,20]:
        z=m[(m[method+'a']>=cutoff)&(m[method+'n']>=cutoff)]
        for match in ['n','a']:
            ks=key(match,method)
            x=z.join(c.groupby(ks).ans.mean().rename('bench'),on=ks)
            g=(x.ans-x.bench).groupby([x[k] for k in cells]).mean()
            checks.append([method,cutoff,match,len(z),len(g),g.mean()*100])
pd.DataFrame(checks,columns='timing minimum match mixed_n cells gap'.split()).to_csv(out/'thresholds.csv',index=False)
