"""Independent aggregate checks for the broad population and paired timing results."""
from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
def read(n):return pd.read_csv(p/(n+'.csv'))
def eq(a,b):np.testing.assert_allclose(a,b,rtol=1.e-8,atol=1.e-9)
main=(p.parent/'manuscript/manuscript.tex').read_text(encoding='utf8').replace('$','')
sup=(p/'additional_tables.tex').read_text(encoding='utf8').replace('$','')
def ci(r):return f'{r.gap:.2f} [{r.low:.2f}, {r.high:.2f}]'
j=read('scope').set_index(['period','weights','outcome'])
for y in ['archive','2023','2024']:
 if y=='archive':
    x=read('exact').query('role>1 and 2<=lower<=20').rename(columns={'group':'established','lower':'volume','n':'accounts'})
    x['returned']=x.accounts-x.silent
    x['answered']=x.a+x.both
    x['mixed']=x.role-2
 else:
    x=read('SEDE/volume_later')
    x=x[x.start_year==int(y)].assign(year=int(y))
 x=x.set_index(['year','volume','established','mixed'])
 n=x.accounts.unstack()
 assert n.notna().all().all() and (n>0).all().all()
 for how in ['equal','observed']:
    w=n.sum(axis=1)/n.sum().sum() if how=='observed' else pd.Series(1/len(n),index=n.index)
    line=[y.title(),how.title(),f'{int(x.accounts.sum()):,}']
    for k,outcome in [('ret','returned'),('ans','answered')]:
        row=j.loc[y,how,k]
        means=100*(x[outcome]/x.accounts).unstack()
        g=means[1]-means[0]
        eq([row.mixed,row.reference,row.gap,row.N],[w.dot(means[1]),w.dot(means[0]),w.dot(g),n.sum().sum()])
        ix=n.index.get_level_values('volume')<=3
        eq([row.small_share,row.small_contribution],[w[ix].sum(),w[ix].dot(g[ix])])
        if y!='archive':
            vv=((means*(100-means)/n).sum(axis=1)*w**2).sum()
            if how=='observed':vv+=w.dot((g-w.dot(g))**2)/x.accounts.sum()
            eq(row.high-row.low,3.92*np.sqrt(vv))
        line.append(ci(row))
        assert f'{row.mixed:.2f} & {row.reference:.2f} & {100*row.small_share:.2f} & {row.small_contribution:.2f}' in sup
    assert ' & '.join(line) in main
 for target in ['volume','history']+(['2019','2020','2021','2022'] if y=='archive' else []):
    data=x.loc[[int(target)]] if target.isdigit() else x
    counts=data.accounts.unstack()
    total=counts.sum(axis=1)
    levels={'volume':['volume'],'history':['year','established']}.get(target,list(total.index.names))
    freq=total.groupby(level=levels).sum()/total.sum()
    reported=read('weight_checks').set_index(['period','target','outcome'])
    printed=[f'{int(total.sum()):,}']
    for code,col in [('ret','returned'),('ans','answered')]:
        mu=100*(data[col]/data.accounts).unstack()
        d=(mu[1]-mu[0]).groupby(level=levels)
        avg=d.mean()
        val=avg.dot(freq)
        row=reported.loc[y,target,code]
        eq([row.N,row.gap,(row.high+row.low)/2],[total.sum(),val,val])
        if target.isdigit() or y!='archive':
            residual=(mu*(100-mu)/counts).sum(axis=1).groupby(level=levels).sum()/d.size()**2
            variance=residual.dot(freq**2)+freq.dot((avg-val)**2)/total.sum()
            eq(row.high-row.low,3.92*np.sqrt(variance))
        printed.append(ci(row))
        if code=='ret':assert f'{val:+.2f}' in main
    assert ' & '.join(printed) in sup
parts=read('paired_components')
q=read('paired_review')
iv=read('paired_review_intervals').set_index(['sample','weights','timing'])
for r in q.itertuples():
 eq([r.gap_any,r.gap_ans,r.paired],[r.observed-r.ref_any,r.observed-r.ref_ans,r.ref_any-r.ref_ans])
 if (r.sample,r.weights,'all') in iv.index:
    a,b,c=[iv.loc[r.sample,r.weights,k] for k in ['all','answer','paired']]
    eq([a.gap,b.gap,c.gap],[r.gap_any,r.gap_ans,r.paired])
    if r.weights=='equal' or r.sample=='main':
        assert ' & '.join([f'{r.N:,}',ci(a),ci(b),ci(c)]) in sup
eq([parts.n.sum(),parts.weight.sum(),parts.delta.sum()],[69581,1,iv.loc['main','equal','paired'].gap])
for a,b in [('all','all'),('answer','answer'),('answer-all','paired')]:
 x=read('timing')
 t=x[(x.subset=='shared')&(x.outcome=='ans')&(x.match=='a')&(x.timing==a)].iloc[0]
 eq(iv.loc['main','equal',b][['gap','low','high']].values,[t.gap,t.low,t.high])
 eq(iv.loc['first_minus_established','equal',b].gap,iv.loc['first','equal',b].gap-iv.loc['established','equal',b].gap)
for yr,block in read('role_counts').groupby('year'):
 t=block.groupby('group')[['n','silent']].sum()
 assert str(yr)+' & '+' & '.join(f'{v:,}' for k in ['E','N'] for v in [t.loc[k,'n'],t.loc[k,'n']-t.loc[k,'silent']]) in sup
print('Broad estimates, estimated weights, paired contrasts, support counts and Tables 2 and S11-S14 verified.')
