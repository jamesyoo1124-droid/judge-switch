"""Separate internal implementation. Validates these complete WMT24 frames only."""
from pathlib import Path as P
import csv,json,hashlib,math,itertools
from fractions import Fraction as F
from collections import defaultdict,Counter
from bisect import bisect_left,bisect_right
import numpy as np
from partial_check import bounds
D=P('wmt/mt-metrics-eval-v2/wmt24');R=P('results')
def rows(lp,name):return list(csv.DictReader((R/(lp+'_'+name+'.csv')).open()))
def verify(lp,s):
 systems=s['systems'];K=len(systems)
 doc=[x.split()[1] for x in (D/'documents'/(lp+'.docs')).read_text().splitlines()]
 ids=list(dict.fromkeys(doc));length=[doc.count(x) for x in ids];idx=np.array([ids.index(x) for x in doc]);n=len(ids)
 X={}
 for name,status in s['files'].items():
  if status!='candidate':continue
  d=defaultdict(list)
  for line in (D/'metric-scores'/lp/name).read_text().splitlines():
   m,x=line.split()
   if m in systems:d[m].append(F(x))
  assert all(len(d[m])==len(doc) for m in systems)
  ar=np.zeros((n,K),np.int64)
  for t,row in enumerate(zip(*(d[m] for m in systems))):
   sr=sorted(row);ar[idx[t]]+=[bisect_left(sr,x)+bisect_right(sr,x)-1 for x in row]
  X[name]=ar
 from scipy.optimize import linprog
 from scipy import sparse
 w=[r for r in csv.DictReader(open('weight_intervals.csv')) if r['direction']==lp]
 h=[r for r in csv.DictReader(open('negative_bounds.csv')) if r['direction']==lp]
 cost=np.array(length)/sum(length)
 for r in w+h:
  a,b=X[r['A']],X[r['B']];c=int(a.sum(0).argmax())
  bad=np.maximum(a-a[:,[c]],b-b[:,[c]])
  bad=np.delete(bad,c,axis=1)/(2*(K-1)*np.array(length)[:,None])
  if 'lo' in r:
   assert systems[c]==r['leader']
   u=cost@bad;v=bad.mean(0)
   ends=[linprog([sgn],A_ub=(v-u)[:,None],b_ub=.01-u,bounds=(0,1)) for sgn in [1,-1]]
   if not r['lo']:assert all(z.status==2 for z in ends)
   else:
    for result,key in zip(ends,['lo','hi']):
     assert result.success and abs(result.x[0]-float(F(r[key])))<1e-8
    for key in ['lo','hi']:
     t=F(r[key]);weights=[(1-t)*F(l,sum(length))+t/n for l in length]
     best=max(sum(max(int(A[j]-A[c]),int(B[j]-B[c]))*q/(2*(K-1)*l) for A,B,q,l in zip(a,b,weights,length)) for j in range(K) if j!=c)
     assert best<=F(1,100) and (t in (0,1) or best==F(1,100))
  else:
   # Maximize omitted mass subject to a single competitor budget.
   opt=[]
   for j in range(K-1):
    z=linprog(-cost,A_ub=[cost*(1-bad[:,j])],b_ub=[.01-cost@bad[:,j]],bounds=(0,1))
    assert z.success
    opt.append(1+z.fun)
   assert abs(max(opt)-float(F(r['lower'])))<1e-8
 print(lp,len(w),len(h),'verified')
for lp,s in json.loads(P('proof/inputs.json').read_text())['directions'].items():verify(lp,s)
