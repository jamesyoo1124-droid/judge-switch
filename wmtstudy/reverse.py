"""Post hoc direction check on the same 259 comparisons. No B endpoint knowledge in ordering or stopping."""
import run,csv,numpy as np
from fractions import Fraction as F
out=[]
for lp,S in run.freeze['directions'].items():
 names,ids,l,mat,_=run.get(lp,S);den=2*(len(names)-1)*int(sum(l))
 for p in csv.DictReader(open('results/'+lp+'_pairs.csv')):
  if p['mode']!='main' or p['status']!='eligible':continue
  for way in ('AB','BA'):
   A,B=[mat[p[x]][0] for x in way];c=run.leaders(A);_,a,_=run.margins(A,B,c);j=int(a.sum(0).argmin())
   q=sorted(range(len(l)),key=lambda i:-F(int(a[i,j]),int(l[i])))
   old=run.pilot(A,B,c,l,den);new=run.pilot(A[q],B[q],c,l[q],den)
   assert old['yes']==new['yes']==int(p['flag1'])
   out.append(dict(direction=lp,A=p['A'],B=p['B'],way=way,yes=new['yes'],archive=old['sfrac'],policy=new['sfrac']))
with open('reverse.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
import pandas as pd
x=pd.DataFrame(out);x['change']=np.sign(x.policy-x.archive)
print(x.groupby(['way','yes'])[['archive','policy']].mean())
print(pd.crosstab([x.way,x.yes],x.change))
z=pd.read_csv('order_results.csv').merge(pd.read_csv('oracle.csv'),validate='one_to_one')
print(pd.crosstab(z.yes,np.sign(z.policy-z.archive)))
