"""Run with numpy, pandas, Pillow and Arial fonts installed. TIFF outputs in current directory."""
import pandas as pd,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
s=Path(__file__).parent.parent/'supplementary_material'
ink='#172b3a'
colors=['#00665e','#a24015']
def init(h):
    global im,d
    im=Image.new('RGB',(2100,h),'white')
    d=ImageDraw.Draw(im)
def txt(x,y,t,size=38,b=False,anchor='mm'):
    d.text((x,y),str(t),font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',size),fill=ink,anchor=anchor)
def dot(x,y,k):
    (d.rectangle if k else d.ellipse)((x-10,y-10,x+10,y+10),fill=colors[k])
def line(x,y,u,v,c='#d8e2e5',w=3):
    d.line((x,y,u,v),fill=c,width=w)
def legend(a,b):
    for k,(x,label) in enumerate([(635,a),(1170,b)]):
        dot(x,46,k)
        txt(x+32,46,label,40,True,'lm')
def save(i):
    im.save('Fig%d.tif'%i,dpi=(300,300),compression='tiff_lzw')
init(1120)
legend('Any return','Any answer')
g=pd.read_csv(s/'gradient.csv')
X=lambda x:202+101*(x-2)
Y=lambda y:538-23*y
d.rectangle((X(5.5),108,X(10.5),935),fill='#ebf0f4')
for v in range(-15,19,5):
    line(140,Y(v),2070,Y(v),'#617888' if v==0 else '#ccd7da')
    txt(123,Y(v),v,37,False,'rm')
for v in range(2,21):txt(X(v),979,v)
txt(1090,1065,'Baseline posts',42,True)
lab=Image.new('RGB',(840,58),'white')
ImageDraw.Draw(lab).text((420,29),'Difference (percentage points)',font=ImageFont.truetype('arialbd.ttf',39),anchor='mm',fill=ink)
im.paste(lab.rotate(90,expand=True),(0,103))
def basis(x):
    return np.column_stack([x**i for i in range(4)]+[np.maximum(x-j,0)**3 for j in (5,10,15)])
for k,key in enumerate(['ret','ans']):
    t=g[g.outcome==key]
    x=t.volume.values
    beta=np.linalg.lstsq(basis(x),t.gap.values,rcond=None)[0]
    grid=np.linspace(2,20,400)
    d.line(list(zip(X(grid),Y(basis(grid)@beta))),fill=colors[k],width=5)
    for r in t.itertuples():
        x,y,h=X(r.volume),Y(r.gap),23*1.96*r.se
        line(x,y-h,x,y+h,colors[k],4)
        for v in [y-h,y+h]:line(x-9,v,x+9,v,colors[k],4)
        dot(x,y,k)
save(1)
init(1040)
legend('First observed','Established')
t=pd.read_csv(s/'weights.csv')
for j,key in enumerate(['ret','ans']):
    left=170+j*975
    X=lambda v:left+(v+18)*26.7
    txt(left+450,135,['Any return','Any answer'][j],44,True)
    for v in range(-15,16,5):
        line(X(v),192,X(v),820,'#617888' if v==0 else '#d9e2e5')
        txt(X(v),875,v)
    for i,yr in enumerate([2021,2023,2024]):
        y=289+214*i
        if j==0:txt(84,y,yr,40,True)
        for k,group in enumerate(['first','established']):
            a=t[(t.outcome==key)&(t.year==yr)&(t.weights==group)].iloc[0]
            v=y+(-34 if k==0 else 34)
            line(X(a.low),v,X(a.high),v,colors[k],6)
            for u in [a.low,a.high]:line(X(u),v-11,X(u),v+11,colors[k],4)
            dot(X(a.gap),v,k)
txt(1100,973,'Difference (percentage points)',42,True)
save(2)

