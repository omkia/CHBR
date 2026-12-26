import numpy as np,pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.interpolate import LSQUnivariateSpline
p=Path(__file__).parent
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,'pdf.fonttype':42,'axes.edgecolor':'#869199','axes.labelcolor':'#1c3447','xtick.color':'#364758','ytick.color':'#364758'})
g=pd.read_csv(p/'gradient.csv')
fig,ax=plt.subplots(figsize=(6.3,2.95),layout='constrained')
ax.axhline(0,color='#687784',lw=.8)
ax.axvspan(5.5,10.5,color='#edf1f3')
for field,label,color,mark in [('ret','Any return','#006963','o'),('ans','Any answer','#9c4018','s')]:
    x=g[g.outcome==field]
    v=x.volume.to_numpy()
    ax.errorbar(v,x.gap,yerr=1.96*x.se,fmt=mark,color=color,ms=3.6,capsize=2,lw=.85,label=label)
    s=LSQUnivariateSpline(v,x.gap,[5,10,15])
    grid=np.linspace(2,20,200)
    ax.plot(grid,s(grid),color=color,lw=1.25)
ax.set(xticks=v,xlabel='Baseline posts',ylabel='Difference (percentage points)',ylim=(-17,19))
ax.legend(ncol=2,frameon=False,loc='lower right')
fig.savefig(p.parent/'manuscript/volume.pdf')
w=pd.read_csv(p/'weights.csv')
fig,axes=plt.subplots(1,2,figsize=(6.35,2.9),sharey=True,layout='constrained')
for ax,metric,title in zip(axes,['ret','ans'],['Any return','Any answer']):
    ax.axvline(0,color='#737979',lw=.85)
    ax.set_title(title,fontsize=10,weight='bold')
    for h,lab,color,mark,off in [('first','First observed','#006963','o',.14),('established','Established','#9c4018','s',-.14)]:
        x=w[(w.weights==h)&(w.outcome==metric)]
        ax.errorbar(x.gap,np.arange(3)[::-1]+off,xerr=x.high-x.gap,fmt=mark,color=color,ms=5,capsize=2,label=lab)
    ax.set(yticks=[2,1,0],yticklabels=['2021','2023','2024'],ylim=(-.45,2.45),xlim=(-18,15),xticks=[-15,-10,-5,0,5,10,15])
axes[0].set_ylabel('SEDE baseline year')
fig.supxlabel('Difference (percentage points)',fontsize=9)
fig.legend(*axes[0].get_legend_handles_labels(),loc='outside upper center',ncol=2,frameon=False)
fig.savefig(p.parent/'manuscript/history.pdf')
