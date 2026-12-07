from pathlib import Path as P
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
D=P('wmtstudy')
v=pd.read_csv(D/'oracle.csv').merge(pd.read_csv(D/'order_results.csv'),validate='one_to_one')
plt.rcParams.update({'font.size':11,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(6.1,2.7),sharey=True,layout='constrained')
for ax,k in zip(axs,[1,0]):
 x=v[v.yes==k]
 for label,col,color,ls in [('Archive','archive','#98461c','-'),('A only','policy','#3d5195','--'),('Offline minimum','oracle','#087069','-')]:
  ax.plot([(i+.5)*100/len(x) for i in range(len(x))],sorted(100*x[col]/x.total),label=label,color=color,ls=ls,lw=1.7)
 ax.set(xlim=(0,100),ylim=(0,104),xlabel='Percentile within verdict',title=('Possible' if k else 'Ruled out')+' (n = '+str(len(x))+')')
 ax.grid(axis='y',alpha=.15)
axs[0].set_ylabel('Segments read (%)');axs[1].legend(loc='lower right',frameon=False,fontsize=10)
fig.savefig('oracle.pdf')
