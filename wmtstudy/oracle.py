"""Exploratory offline minimum certificates. Run after WMT replay. All accepted optima have integer checks."""
import run,csv,json,math
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint,linprog
from pathlib import Path as P
def dp(g,l): # maximum value attainable with capacity <= t for every t
 n=len(l);D=int(sum(l));z=np.zeros((n+1,D+1),dtype=np.int64)
 for i in range(n-1,-1,-1):
  k=l[i];z[i]=z[i+1];z[i,k:]=np.maximum(z[i,k:],g[i]+z[i+1,:-k])
 return z
def positive(a,m,l,den):
 # for each rival require sum(a-min)>sum a + .01 normalized
 best=sum(l)+1;sol=None
 for j in range(a.shape[1]):
  g=a[:,j]-m[:,j];h=int(sum(a[:,j]))+den//100+1
  if sum(g)<h:continue
  z=dp(g,l);t=int(np.searchsorted(z[0],h))
  assert z[0,t]>=h and (t==0 or z[0,t-1]<h)
  if t>=best:continue
  best=t;sol=[]
  for i,k in enumerate(l):
   if z[i+1,t]<h:sol.append(i);h-=g[i];t-=k
  assert h<=0 and t==0
 assert sol is not None
 return best,sol,0
def negative(m,l,unit,den):
 g=(m+unit*l[:,None]).T;h=(99*den+99)//100
 x=milp(l.astype(float),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(g,h,np.inf),options={'mip_rel_gap':0})
 assert x.success
 mask=x.x>.5;best=int(l@mask);assert np.all(g@mask>=h)
 # Prove infeasibility at best-1 by exact branch-and-bound.
 # Add a valid integer-weighted sum of constraints, suggested by the LP.
 res=linprog(l,A_ub=-g,b_ub=-np.full(len(g),h),bounds=(0,1))
 mu=np.maximum(0,-res.ineqlin.marginals);q=np.rint(mu/max(mu)*1000000).astype(np.int64)
 assert int(q.sum())*2*den<2**62
 order=np.argsort(-((q@g)/l),kind='stable');L=l[order]
 G=np.vstack([q@g,g])[:,order];H=np.r_[h*q.sum(),np.full(len(g),h)]
 cache=np.stack([dp(row,L) for row in G],axis=-1)
 nodes=0
 def dfs(i,b,v):
  nonlocal nodes
  nodes+=1
  if np.any(cache[i,b]<v):return False
  if np.all(v<=0):return True
  if i==len(L):return False
  if L[i]<=b and dfs(i+1,b-L[i],v-G[:,i]):return True
  return dfs(i+1,b,v)
 assert not dfs(0,best-1,H)
 return best,np.flatnonzero(mask).tolist(),nodes
out=[]
for lp,S in run.freeze['directions'].items():
 names,ids,l,mat,_=run.get(lp,S);unit=2*(len(names)-1);den=int(unit*sum(l))
 for k,p in enumerate(csv.DictReader(open('results/'+lp+'_pilot.csv'))):
  A,B=[mat[p[z]][0] for z in ['A','B']];c=run.leaders(A);_,a,b=run.margins(A,B,c);m=np.minimum(a,b)
  yes=int(p['yes']);t,idx,nodes=positive(a,m,l,den) if yes else negative(m,l,unit,den)
  assert int(l[idx].sum())==t<=int(p['segments_seen'])
  lo=m[idx].sum(0)-(den-unit*t);hi=a.sum(0)+(m-a)[idx].sum(0)
  assert (100*hi.min() < -den) if yes else (100*lo.min()>=-den)
  out.append(dict(direction=lp,A=p['A'],B=p['B'],yes=yes,total=int(sum(l)),oracle=int(t),archive=int(p['segments_seen']),nodes=nodes,documents=json.dumps(ids[idx].tolist())))
  if k%20==0:print(lp,k,nodes,flush=True)
with open('oracle.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
