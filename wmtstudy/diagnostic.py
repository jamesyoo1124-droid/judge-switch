"""Post hoc subset and one illustrative witness. Run in the replay directory."""
import json
import pandas as pd
from pathlib import Path as P
import run
R=P('results')
def read(kind):return pd.concat([pd.read_csv(p) for p in sorted(R.glob('*_'+kind+'.csv'))])
a=read('pairs').query("mode=='main' and status=='eligible'")
h=read('pilot').merge(a[['direction','A','B','flag1']],validate='one_to_one')
assert len(h)==259 and (h.yes==h.flag1).all()
out={'mean':h.sfrac.mean(),'median':h.sfrac.median(),'unresolved':h[['open25','open50','open75']].sum().to_dict(),'outcomes':h.groupby('yes').sfrac.agg(['size','mean','median']).to_dict()}
w=next(x for x in json.loads((R/'en-de_witness.json').read_text()) if x['mode']=='main' and x['A']=='BLCOM_1-refB.seg.score' and x['B']=='CometKiwi-src.seg.score')
names,ids,l,m,_=run.get('en-de',run.freeze['directions']['en-de'])
A,B=[m[w[k]][0] for k in ('A','B')]
C=A.copy()
for i,id in enumerate(ids):
 if id in w['switch_to_B']:C[i]=B[i]
d=2*(len(names)-1)*l.sum()
out['example']={'switch_count':len(w['switch_to_B']),'leader_minus_rival_pp':[100*(z[:,names.index(w['leader'])]-z[:,names.index(w['rival'])]).sum()/d for z in [A,B,C]]}
print(json.dumps(out,indent=2))
(R/'diagnostic.json').write_text(json.dumps(out,indent=2))
