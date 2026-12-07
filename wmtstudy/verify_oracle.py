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
 from scipy.optimize import milp,Bounds,LinearConstraint
 L=np.array(length);den=2*(K-1)*sum(length);cap=2*(K-1)*L
 cases=[x for x in csv.DictReader(open('oracle.csv')) if x['direction']==lp]
 orders={(x['A'],x['B']):x for x in csv.DictReader(open('order_results.csv')) if x['direction']==lp}
 for r in cases:
  A=X[r['A']];B=X[r['B']];c=int(A.sum(0).argmax())
  u=np.delete(A[:,[c]]-A,c,axis=1);v=np.delete(B[:,[c]]-B,c,axis=1)
  z=np.minimum(u,v);yes=int(r['yes']);cost=int(r['oracle']);mask=np.isin(ids,json.loads(r['documents']))
  assert L@mask==cost and yes==int(100*z.sum(0).min() < -den)
  if yes:
   assert 100*np.where(mask[:,None],z,u).sum(0).min() < -den
   # Forward exact-cost DP (unreachable capacities have a negative sentinel).
   for j in np.where(100*z.sum(0)<-den)[0]:
    gains=u[:,j]-z[:,j];best=np.full(cost,-10*den,dtype=np.int64);best[0]=0
    for k,h in zip(length,gains):
     if k<cost:best[k:]=np.maximum(best[k:],best[:-k]+h)
    assert 100*(u[:,j].sum()-best.max())>=-den
  else:
   assert 100*np.where(mask[:,None],z,-cap[:,None]).sum(0).min()>=-den
   # Independently solve for the largest omitted set under all rival slacks.
   con=LinearConstraint((z+cap[:,None]).T,-np.inf,z.sum(0)+den//100)
   sol=milp(-L,integrality=1,bounds=Bounds(0,1),constraints=con,options={'mip_rel_gap':0,'presolve':False})
   assert sol.success and sum(length)+round(sol.fun)==cost
   omitted=np.rint(sol.x).astype(int)
   assert L@omitted==sum(length)-cost and np.all((z+cap[:,None]).T@omitted<=z.sum(0)+den//100)
   if lp=='en-es' and r['A']=='COMET-22-refA.seg.score' and r['B']=='MetricX-24-Hybrid-refA.seg.score':
    # Exhaust all omitted sets. Nonnegative coefficients make pruning exact.
    H=z+cap[:,None];slack=z.sum(0)+den//100
    def visit(i,left):
     return max([0]+[length[k]+visit(k+1,left-H[k]) for k in range(i,n) if np.all(left>=H[k])])
    assert visit(0,slack)==sum(length)-cost==2
  j=int(u.sum(0).argmin());q=sorted(range(n),key=lambda i:-F(int(u[i,j]),length[i]))
  for seq,field in [(range(n),'archive'),(q,'policy')]:
   low=np.full(K-1,-den,dtype=np.int64);up=u.sum(0);seen=0
   for i in seq:
    low+=z[i]+cap[i];up+=z[i]-u[i];seen+=length[i]
    if 100*low.min()>=-den or 100*up.min() < -den:break
   assert seen==int(orders[r['A'],r['B']][field]) and seen>=cost
 print(lp,len(cases),'offline optima and both deterministic orders verified')
for lp,s in json.loads(P('proof/inputs.json').read_text())['directions'].items():verify(lp,s)
