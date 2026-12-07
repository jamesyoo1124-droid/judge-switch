import matplotlib as m
m.use('Agg')
import matplotlib.pyplot as p
import numpy as np,csv
from fractions import Fraction as F
from pathlib import Path
D=Path('wmtstudy')
def rows(name):return list(csv.DictReader(open(D/(name+'.csv'))))
w=rows('weight_intervals');h=rows('negative_bounds')
m.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#80929d','text.color':'#16374a','axes.labelcolor':'#16374a','xtick.color':'#284956','ytick.color':'#284956'})
blue='#116d73';orange='#ac4e24'
fig,axs=p.subplots(1,2,figsize=(7,2.45),layout='constrained')
a,b=axs
for lp,c in zip(['en-de','en-es','ja-zh'],[blue,'#6353a3',orange]):
 g=[r for r in w if r['direction']==lp]
 intervals=[(float(F(r['lo'])),float(F(r['hi']))) for r in g if r['lo']]
 pts=sorted({0.,1.,*[v for t in intervals for v in t]})
 y=[100*(1-sum(l<=(x+z)/2<=u for l,u in intervals)/len(g)) for x,z in zip(pts,pts[1:])]
 a.stairs(y,pts,baseline=None,label=lp,color=c,lw=1.6)
a.set(xlim=(0,1),ylim=(0,100),xlabel='Weight on equal-document averaging',ylabel='Pairs allowing a reversal (%)',xticks=[0,.25,.5,.75,1]);a.legend(frameon=False,loc='upper left',fontsize=8)
b.axvspan(.136397061914,.147228513993,color='#b6e3dc')
b.plot([.125,.136397061914],[.5,.5],lw=7,color=orange);b.plot([.147228513993,.16],[.5,.5],lw=7,color=orange)
b.plot([.136397061914,.147228513993],[.5,.5],lw=7,color=blue);b.scatter([.136397061914,.147228513993],[.5,.5],color=blue,s=44,zorder=4)
for x,s,c in [(.130,'Yes',orange),(.1418,'No',blue),(.154,'Yes',orange)]:b.text(x,.64,s,color=c,ha='center',weight='bold')
for x,s in [(.136397061914,'0.13640'),(.147228513993,'0.14723')]:b.text(x,.35,s,ha='center',fontsize=8)
b.set(xlim=(.125,.16),ylim=(0,1),yticks=[],xticks=[.125,.135,.145,.155],xlabel='Weight on equal-document averaging')
b.spines['left'].set_visible(False);b.set_title('Can the leader lose by over one point?',fontsize=9);a.set_title('Matched pairs by direction',fontsize=9)
fig.savefig('weights.pdf');p.close()
fig,a=p.subplots(figsize=(6.45,2.04),layout='constrained')
for col,color,label in [('lower',blue,'Necessary fraction (lower bound)'),('observed',orange,'Archive-order stopping fraction')]:
 y=sorted(100*float(F(r[col])) for r in h)
 a.plot(range(1,len(y)+1),y,color=color,label=label,lw=1.75)
a.set(xlim=(1,180),ylim=(5*np.floor(min(100*float(F(r['lower'])) for r in h)/5),101),xticks=[1,45,90,135,180],xlabel='Rank among 180 negative cases, sorted separately for each curve',ylabel='Segments (%)')
a.legend(loc='lower right',frameon=False,fontsize=8);fig.savefig('cost.pdf')
