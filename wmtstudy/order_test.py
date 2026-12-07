"""Exploratory order comparison, outside v1.0. No B input to the policy."""
import csv,hashlib,json,run
import numpy as np
from fractions import Fraction as F
from pathlib import Path as P
def schedule(a,l):
 # A alone, breaking ties in frozen roster order and document order.
 j=int(a.sum(0).argmin())
 return np.array(sorted(range(len(l)),key=lambda i:-F(int(a[i,j]),int(l[i]))))
rows=[]
for lp,S in run.freeze['directions'].items():
 names,ids,l,mat,_=run.get(lp,S);unit=2*(len(names)-1);den=int(unit*sum(l))
 for p in csv.DictReader(open('results/'+lp+'_pilot.csv')):
  A,B=[mat[p[z]][0] for z in ['A','B']];c=run.leaders(A);_,a,b=run.margins(A,B,c);m=np.minimum(a,b)
  seed=int.from_bytes(hashlib.sha256('|'.join(('review',lp,p['A'],p['B'])).encode()).digest()[:8],'big')
  rng=np.random.Generator(np.random.PCG64(seed));q=schedule(a,l)
  orders=np.stack([np.arange(len(l)),q]+[rng.permutation(len(l)) for _ in range(256)])
  if int(p['yes']):
   resolved=((a.sum(0)-(a-m)[orders].cumsum(1)).min(2)*100 < -den)
  else:resolved=((m+unit*l[:,None])[orders].cumsum(1).min(2)*100>=99*den)
  assert resolved[:,-1].all()
  t=resolved.argmax(1);used=l[orders].cumsum(1)[np.arange(len(t)),t]
  assert used[0]==int(p['segments_seen'])
  # Check the proposed policy with the original two-sided decision test.
  assert int(run.pilot(A[q],B[q],c,l[q],den)['segments_seen'])==used[1]
  rows.append(dict(direction=lp,A=p['A'],B=p['B'],total=int(sum(l)),archive=used[0],policy=used[1],uniform_mean=used[2:].mean(),uniform_var=used[2:].var(ddof=1)))
with open('order_results.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
