"""Standardize each year to a common, fixed 2019-22 distribution across 38 cells."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
out=Path(__file__).parent
a=pd.read_csv(out/'archive_cells.csv')
d=pd.concat([a,pd.read_csv(Path(sys.argv[1])/'SEDE/volume_later.csv')])
cols=['established','volume']
w=a.groupby(cols).accounts.sum()/a.accounts.sum()
rows=[]
for year,b in d.groupby('start_year'):
    b=b.set_index(cols+['mixed'])
    n=b.accounts.unstack()
    assert n.index.equals(w.index) and n.min().min()>0 and n.notna().all().all()
    b['questions_only']=b.returned-b.answered
    for endpoint in ['returned','answered','questions_only']:
        y=b[endpoint].unstack()
        p=y/n
        g=100*w.dot(p[1]-p[0])
        se=100*np.sqrt((w**2*(p*(1-p)/n).sum(axis=1)).sum())
        raw=100*y.sum()/n.sum()
        rows.append([year,endpoint,int(n[1].sum()),int(n[0].sum()),int(n.min().min()),raw[1]-raw[0],g,g-1.96*se,g+1.96*se])
r=pd.DataFrame(rows,columns='year outcome mixed_n reference_n smallest_cell raw_gap fixed_gap low high'.split())
r.to_csv(out/'fixed_population.csv',index=False)
print(r.round(2).to_string(index=False))
