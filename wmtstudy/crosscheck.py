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
 W={(x['mode'],x['A'],x['B']):x for x in json.loads((R/(lp+'_witness.json')).read_text())}
 seen=Counter();sensitivity=Counter()
 for r in rows(lp,'pairs'):
  mode,fa,fb=r['mode'],r['A'],r['B'];A=X[fa];B=X[fb];den=2*(K-1)*sum(length)
  if mode=='equal_doc':
   mult=math.lcm(*length);scale=np.array([mult//v for v in length],object)[:,None];A=A*scale;B=B*scale;den=2*(K-1)*n*mult
  a=A.sum(0);b=B.sum(0);c=int(a.argmax());eligible=a[c]==max(a) and b[c]==max(b) and list(a).count(a[c])==list(b).count(b[c])==1
  assert eligible==(r['status']=='eligible')
  if not eligible:continue
  delta=B-A;gain=delta-delta[:,[c]];adv=a-a[c]+np.maximum(gain,0).sum(0);adv[c]=-2*den
  j=int(adv.argmax());w=W.pop((mode,fa,fb));assert w['rival']==systems[j]
  take=[i for i,id in enumerate(ids) if id in set(w['switch_to_B'])]
  total=a+delta[take].sum(0)
  assert total[j]-total[c]==adv[j] and F(-int(adv[j]),den)==F(r['margin'])
  assert int(adv[j]*100>den)==int(r['flag1']) and int(adv[j]>0)==int(r['flag0']);seen[mode]+=1
  if mode!='main':continue
  seed=int(hashlib.sha256((lp+'|'+fa+'|'+fb).encode()).hexdigest()[:16],16)
  assert int(r['seed'])==seed
  counts=np.zeros(4,dtype=int)
  def score(order):
   totals=a+delta[order].cumsum(0);p=totals.max(1)-totals[:,c];z=p.max();h=p[n//2-1]
   return np.array([z>0,z*100>den,h>0,h*100>den],dtype=int)
  rng=np.random.Generator(np.random.PCG64(seed))
  if adv[j]>0:
   for _ in range(2048):counts+=score(rng.permutation(n))
  for kind,arr in [('random',counts),('forward',score(np.arange(n))),('reverse',score(np.arange(n)[::-1]))]:
   assert list(arr)==[int(r[kind+'_'+k]) for k in ['any0','any1','half0','half1']]
 assert not W
 for r in rows(lp,'pilot'):
  A=X[r['A']];B=X[r['B']];c=int(A.sum(0).argmax());t=int(r['first'])
  for m in {t,max(0,t-1),n//4,n//2,3*n//4,n}:
   lo,hi=bounds(A.tolist(),B[:m].tolist()+[None]*(n-m),length,c)
   unresolved=lo<F(-1,100)<=hi
   assert unresolved==(m<t)
   if m>=t:assert int(hi<F(-1,100))==int(r['yes'])
   for p in [25,50,75]:
    if m==n*p//100:assert int(unresolved)==int(r['open'+str(p)])
  assert sum(length[:t])==int(r['segments_seen'])
 # Post hoc sensitivity omitting the canary block.
 keep=np.array([x!='canary' for x in ids]);assert keep.sum()==n-1
 for a,b in itertools.combinations(X.values(),2):
  for mode in ['segment','document']:
   l=np.array(length)[keep];A=a[keep];B=b[keep];den=2*(K-1)*int(l.sum())
   if mode=='document':
    h=math.lcm(*map(int,l));scale=np.array([h//int(v) for v in l],object)[:,None];A=A*scale;B=B*scale;den=2*(K-1)*h*len(l)
   u=A.sum(0);v=B.sum(0);c=u.argmax()
   if list(u).count(u[c])!=1 or list(v).count(v[c])!=1 or v[c]!=max(v):continue
   sensitivity[mode+'_n']+=1
   sensitivity[mode+'_positive']+=int(max(np.maximum(A-A[:,[c]],B-B[:,[c]]).sum(0))*100>den)
 print(lp,dict(seen),len(rows(lp,'pilot')),dict(sensitivity),flush=True)
 return dict(sensitivity)
out={lp:verify(lp,s) for lp,s in json.loads(P('proof/inputs.json').read_text())['directions'].items()}
(R/'canary.json').write_text(json.dumps(out,indent=2))
