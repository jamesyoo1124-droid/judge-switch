"""Checks prompted by manuscript review. Execute from the WMT replay directory."""
import run,csv,hashlib,numpy as np
from fractions import Fraction as F
seeds=[]
for lp in run.freeze['directions']:
 for r in csv.DictReader(open('results/'+lp+'_pairs.csv')):
  if r['mode']=='main' and r['status']=='eligible':
   seed=int.from_bytes(hashlib.sha256('|'.join([lp,r['A'],r['B']]).encode()).digest()[:8],'big')
   assert seed==int(r['seed']);seeds.append(seed)
assert len(set(seeds))==len(seeds)==259
assert len({20261208+100*i+j for i in range(48) for j in range(i+1,48)})==1128
print('No duplicate initial seeds within either archive.')
lp='ja-zh';names,ids,l,m,_=run.get(lp,run.freeze['directions'][lp])
a,b=[m[f+'-refA.seg.score'][0] for f in ['BERTScore','PrismRefMedium']]
ix,u,v=run.margins(a,b,names.index('Claude-3.5'));g=np.minimum(u,v)
d=2*(len(names)-1);t=F(-1,100)
lines=[]
for j,col in zip(ix,g.T):
 x=F(int(col.sum()),d*int(l.sum()));y=sum(F(int(z),int(h)) for z,h in zip(col,l))/(d*len(l))
 lines.append((x,y,names[j]))
for w in [F(0),F(314986712040,2309336488777),F(14,100),F(2414898125640,16402380626843),F(1)]:
 val,x,y,r=min(((1-w)*x+w*y,x,y,r) for x,y,r in lines)
 print(str(w),r,float(100*val),float(100*x),float(100*y));assert (val==t) == (w not in (0,1,F(14,100)))
