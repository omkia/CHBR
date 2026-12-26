from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
d=pd.read_csv(p/'cells.csv')
g=d.groupby(['year','group'])[['n','silent']].sum()
assert (g.n-g.silent).tolist()==[245032,109345,228647,108624,207574,89461,177139,69636]
assert d[(d.role>1)&(d.lower>1)].n.sum()==1216197
z=d.set_index(['year','group','lower','role'])[['ret','ans','other']]
delta=(z.xs(3,level=3)-z.xs(2,level=3)).dropna().reset_index()
six=delta.query('6<=lower<=10')
assert len(six)==40 and (six.ret>0).all() and (six.ans<0).all()
assert (delta.other<0).all()
assert (delta.query('lower==2').ret<0).all()
assert set([12,15,19]).issubset(set(delta[delta.ans>0].lower))
c=pd.read_csv(p/'contrasts.csv')
assert len(c)==48
tex=p.parent/'manuscript/manuscript.tex'
if tex.exists():
 t=tex.read_text(encoding='utf8').replace('$','')
 for _,r in c[c.band=='6-10'].iterrows():
  assert ' & '.join(f'{r[k]:.2f}' for k in ['ret','ask','ans','other']) in t
 t=(p/'additional_tables.tex').read_text(encoding='utf8').replace('$','')
 for _,b in c.groupby('band'):
  assert ' & '.join(f'{b[k].min():.2f} to {b[k].max():.2f}' for k in ['ret','ans','other']) in t
print('Annual totals, exact contrasts and band ranges passed.')
