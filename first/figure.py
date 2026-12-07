import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd,numpy as np
from queue_test import maxima
q=pd.read_csv('results/queues.csv');s=pd.read_csv('results/demo.csv');a=(s.A_leader-s.A_rival).to_numpy();b=(s.B_leader-s.B_rival).to_numpy()
f,ax=plt.subplots(1,2,figsize=(9,3.15),layout='constrained')
x=np.arange(353);ax[0].plot(x,[(q.width<=w).sum() for w in x],color='#09695e',lw=2)
ax[0].set(xlabel='Maximum movement per prompt (positions)',ylabel='Queues allowing a reversal',ylim=(0,1170),xlim=(0,352),title='All 1,146 directed queues')
ax[0].axhline(934,ls=':',color='#465763');ax[0].text(190,985,'934 even without a limit',fontsize=9)
for w,col in [(0,'#08645d'),(4,'#6083a1'),(5,'#b74813')]:
 m=a.sum()-maxima(a-b,w);ax[1].plot(range(408,438),m[408:438],color=col,label='Limit '+str(w),lw=1.8)
ax[1].axhline(0,ls=':',color='black');ax[1].legend(frameon=False,fontsize=8);ax[1].set(title='One queue near the first reversal',xlabel='Prompts switched',ylabel='Lowest margin (integer units)')
for v in ax:
 v.spines[['right','top']].set_visible(False);v.grid(axis='y',alpha=.15)
f.savefig('queue.pdf')
