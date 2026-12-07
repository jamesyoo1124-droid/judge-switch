"""Post hoc only. Run in restored WMT directory after replay. Does not alter signed files."""
from fractions import Fraction as F
from pathlib import Path as P
from statistics import mean,median
import run,csv,numpy as np,math
def load(lp,s):return list(csv.DictReader(open('results/'+lp+'_'+s+'.csv')))
def put(name,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def cover(length,z):
 # Minimum fractional mass revealed, with one covering constraint.
 D=sum(length); target=F(99,100)*D
 order=sorted(range(len(z)),key=lambda i:F(z[i],length[i]),reverse=True)
 paid=0
 for i in order:
  if z[i]>=target:
   ans=F(paid)+target*length[i]/z[i]
   lam=F(length[i],z[i])
   dual=lam*F(99,100)*D-sum(max(0,lam*q-l) for q,l in zip(z,length))
   assert ans==dual
   return ans/D
  paid+=length[i];target-=z[i]
 raise AssertionError
def weights(v,lens,den):
 n=len(lens);m=sum(lens)
 left=[F(sum(col),den*m) for col in v.T]
 right=[sum(F(int(x),l) for x,l in zip(col,lens))/(den*n) for col in v.T]
 l,h=F(0),F(1);t=F(-1,100)
 for x,y in zip(left,right):
  if x==y:
   if x<t:return None
  elif y>x:l=max(l,(t-x)/(y-x))
  else:h=min(h,(t-x)/(y-x))
 if l>h:return None
 for a in [l,h]:
  z=min((1-a)*x+a*y for x,y in zip(left,right))
  assert z>=t and (a in (0,1) or z==t)
 return l,h
W=[];N=[];grid=[F(i,4) for i in range(5)]
for lp,S in run.freeze['directions'].items():
 names,ids,lens,mat,_=run.get(lp,S);lens=list(map(int,lens));d=2*(len(names)-1)
 pairs={(x['A'],x['B'],x['mode']):x for x in load(lp,'pairs')}
 for p in load(lp,'pilot'):
  key=p['A'],p['B'];a,b=[pairs[key+(mode,)] for mode in ['main','equal_doc']]
  shared=a['status']==b['status']=='eligible' and a['leader_A']==b['leader_A']
  if not shared and int(p['yes']):continue
  _,u,v=run.margins(*(mat[x][0] for x in key),names.index(a['leader_A']))
  v=np.minimum(u,v).astype(object)
  if shared:
   I=weights(v,lens,d)
   hit=[int(not I or not I[0]<=g<=I[1]) for g in grid]
   assert hit[0]==int(a['flag1']) and hit[-1]==int(b['flag1'])
   W.append(dict(direction=lp,A=key[0],B=key[1],leader=a['leader_A'],lo=I[0] if I else '',hi=I[1] if I else '',**dict(zip(['p0','p25','p50','p75','p100'],hit))))
  if int(p['yes'])==0:
   lower=max(cover(lens,[F(x,d)+l for x,l in zip(col,lens)]) for col in v.T)
   actual=F(int(p['segments_seen']),sum(lens));assert 0<=lower<=actual
   N.append(dict(direction=lp,A=key[0],B=key[1],lower=lower,observed=actual))
assert (len(W),len(N))==(173,180)
put('weight_intervals',W);put('negative_bounds',N)
for k in [*run.freeze['directions'],'all']:
 w=[x for x in W if k=='all' or x['direction']==k];n=[x for x in N if k=='all' or x['direction']==k]
 l=[x['lower'] for x in n];a=[x['observed'] for x in n]
 print(k,len(w),[sum(x[s] for x in w) for s in ['p0','p25','p50','p75','p100']], 'empty',sum(x['lo']=='' for x in w),'N',len(n),'lower,median,actual',*[float(x) for x in [mean(l),median(l),mean(a)]], '>=90%,95%',*[sum(x>=q for x in l) for q in [F(9,10),F(19,20)]])
