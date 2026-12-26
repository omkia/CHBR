"""Recover four destinations from the aggregate data and test weighted estimates."""
from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).parent
d=pd.read_csv(p/'cells.csv')
g=d[d.lower.between(6,10)&(d.role>1)].copy()
cols=['silent','q','a','both']
assert len(g)==80
g[cols]=100*g[cols].div(g.n,axis=0)
r=g.groupby('role')[cols].mean()
r.loc['difference']=r.loc[3]-r.loc[2]
r.to_csv(p/'destinations.csv')
print(r)
s=pd.read_csv(p/'sensitivity.csv').set_index('test')
x=s.loc['base']
np.testing.assert_allclose([r.loc['difference','q'],r.loc['difference','both']+r.loc['difference','a']],[x.qonly,x.answer])
print('All primary destinations reproduce.')

