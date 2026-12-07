"""Replay after verifying the archived manifest. Requires NumPy 2.3.5."""
import csv,hashlib,json,math,sys,datetime as dt
from itertools import combinations,groupby
from collections import Counter,defaultdict
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path as P
import numpy as np
assert np.__version__=='2.3.5'
D=P('wmt/mt-metrics-eval-v2/wmt24');O=P('results');O.mkdir(exist_ok=True)
freeze=json.loads(P('proof/inputs.json').read_text());manifest=json.loads(P('wmt/manifest.json').read_text())
def check(f,h):assert hashlib.sha256(P(f).read_bytes()).hexdigest()==h,f
check('protocol.txt',freeze['files']['protocol.txt']);check('wmt/manifest.json',freeze['files']['wmt/manifest.json'])
for f,h in manifest['files'].items():check(P('wmt')/f,h)
def save(name,rows):
 with (O/name).open('w',newline='') as f:
  fields=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def get(lp,S):
 names=S['systems'];k=len(names);doc=[x.split()[1] for x in (D/'documents'/(lp+'.docs')).read_text().splitlines()]
 blocks=[(n,len(list(g))) for n,g in groupby(doc)];ids=[x[0] for x in blocks];length=np.array([x[1] for x in blocks]);assert len(set(ids))==len(ids)
 for f in (D/'system-outputs'/lp).glob('*.*'):
  if f.stem in names:
   with f.open() as fp:assert sum(1 for _ in fp)==len(doc),f
 mat={};audit=[]
 for fn,reason in S['files'].items():
  rec=dict(direction=lp,file=fn,status=reason);audit.append(rec)
  if reason!='candidate':continue
  cols=defaultdict(list)
  with (D/'metric-scores'/lp/fn).open() as f:
   for line in f:
    system,num=line.split()
    if system in names:
     value=Decimal(num) if num!='None' else Decimal('NaN')
     cols[system].append(value if value.is_finite() else None)
  bad={s:len(cols[s]) for s in names if len(cols[s])!=len(doc)}
  if bad:rec.update(status='absent system or wrong segment count',counts=json.dumps(bad));continue
  z=np.zeros((len(doc),k),dtype=np.int64);missing=np.zeros(len(doc),dtype=bool);nulls=0
  for t,vals in enumerate(zip(*(cols[s] for s in names))):
   if None in vals:missing[t]=True;nulls+=vals.count(None);continue
   ix=sorted(range(k),key=vals.__getitem__)
   a=0
   for v,grp in groupby(ix,key=vals.__getitem__):
    group=list(grp);b=a+len(group);z[t,group]=a+b-1;a=b
   assert z[t].sum()==k*(k-1)
  starts=np.r_[0,length.cumsum()[:-1]];ok=~np.logical_or.reduceat(missing,starts)
  rec.update(status='included',missing_cells=nulls,excluded_documents=int(sum(~ok)),excluded_segments=int(length[~ok].sum()))
  mat[fn]=np.add.reduceat(z,starts,axis=0),ok
 print(lp,k,len(ids),len(doc),Counter(r['status'] for r in audit),flush=True)
 return names,np.array(ids),length,mat,audit
def leaders(a):
 s=a.sum(0);ix=np.flatnonzero(s==s.max());return int(ix[0]) if len(ix)==1 else None
def margins(A,B,c):
 ix=[j for j in range(A.shape[1]) if j!=c]
 return ix,A[:,[c]]-A[:,ix],B[:,[c]]-B[:,ix]
def pilot(A,B,c,L,den):
 # The two prefix bounds use only rows revealed by that time.
 ix,a,b=margins(A,B,c);worst=np.minimum(a,b);cap=2*(A.shape[1]-1)*L
 lo=-den+np.vstack([np.zeros(len(ix),int),(worst+cap[:,None]).cumsum(0)]).min(1)
 hi=(a.sum(0)+np.vstack([np.zeros(len(ix),int),(worst-a).cumsum(0)])).min(1)
 assert np.all(lo<=hi) and np.all(np.diff(lo)>=0) and np.all(np.diff(hi)<=0)
 assert lo[-1]==hi[-1]==worst.sum(0).min()
 unresolved=(100*lo < -den)&(100*hi >= -den);t=int(np.flatnonzero(~unresolved)[0]);assert not unresolved[t:].any()
 yes=int(100*hi[t]<-den);assert yes==int(100*lo[-1]<-den)
 return dict(yes=yes,first=t,dfrac=t/len(L),sfrac=int(L[:t].sum())/int(L.sum()),segments_seen=int(L[:t].sum()),**{f'open{p}':int(unresolved[len(L)*p//100]) for p in [25,50,75]})
def simulation(a,b,den,seed,possible):
 n=len(a);rng=np.random.Generator(np.random.PCG64(seed));start=a.sum(0);diff=b-a
 def hits(perms):
  m=(start+diff[perms].cumsum(axis=1)).min(axis=2)
  both=[m.min(1),m[:,n//2-1]]
  return np.array([both[0]<0,100*both[0]<-den,both[1]<0,100*both[1]<-den]).sum(1)
 counts=np.zeros(4,dtype=int)
 if possible:
  for _ in range(32):counts+=hits(np.stack([rng.permutation(n) for _ in range(64)]))
 result={'seed':str(seed),'R':2048,'exact_zero_all':int(not possible)}
 for label,v in [('random',counts),('forward',hits(np.arange(n)[None,:])),('reverse',hits(np.arange(n-1,-1,-1)[None,:]))]:
  result.update({label+'_'+s:int(x) for s,x in zip(['any0','any1','half0','half1'],v)})
 return result
def analyze(lp):
 names,ids,L,mats,audit=get(lp,freeze['directions'][lp]);save(lp+'_files.csv',audit)
 common=np.logical_and.reduce([v[1] for v in mats.values()]);k=len(names);pairs=[];pil=[];wit=[]
 for fa,fb in combinations(sorted(mats),2):
  xa,oa=mats[fa];xb,ob=mats[fb]
  for mode in ['main','common','equal_doc']:
   sel=common if mode=='common' else oa&ob;l=L[sel];A=xa[sel];B=xb[sel]
   base=dict(direction=lp,A=fa,B=fb,docs=len(l),segments=int(l.sum()),systems=k,drop_docs=int(sum(~sel)),drop_segments=int(L[~sel].sum()))
   row=dict(**base,mode=mode);pairs.append(row)
   if k<2 or len(l)<2:row.update(status='insufficient');continue
   den=2*(k-1)*int(l.sum())
   if mode=='equal_doc':
    mult=math.lcm(*map(int,l));f=np.array([mult//int(x) for x in l],dtype=object)[:,None];A=A.astype(object)*f;B=B.astype(object)*f;den=2*(k-1)*len(l)*mult
   c=leaders(A);d=leaders(B);row.update(leader_A=names[c] if c is not None else '',leader_B=names[d] if d is not None else '')
   if mode=='main' and c is not None:pil.append(dict(**base,**pilot(A,B,c,l,den)))
   if c is None or d is None:row.update(status='tie');continue
   if c!=d:row.update(status='different');continue
   ix,a,b=margins(A,B,c);v=np.minimum(a,b).sum(0);t=int(v.argmin());j=ix[t];take=b[:,t]<a[:,t];m=int(v[t])
   mixed=np.where(take[:,None],B,A).sum(0);assert int(mixed[c]-mixed[j])==m and int(mixed[c]-max(mixed[ix]))==m
   row.update(status='eligible',rival=names[j],margin=str(F(m,den)),flag0=int(m<0),flag1=int(100*m< -den))
   wit.append(dict(direction=lp,mode=mode,A=fa,B=fb,leader=names[c],rival=names[j],margin=str(F(m,den)),switch_to_B=ids[sel][take].tolist()))
   if mode=='main':
    seed=int.from_bytes(hashlib.sha256('|'.join((lp,fa,fb)).encode()).digest()[:8],'big')
    row.update(simulation(a,b,den,seed,m<0))
    assert row['random_half1']<=row['random_any1']<=row['random_any0']<=2048*row['flag0']
    assert row['random_any1']<=2048*row['flag1']
 save(lp+'_pairs.csv',pairs);save(lp+'_pilot.csv',pil);(O/(lp+'_witness.json')).write_text(json.dumps(wit,ensure_ascii=False))
 for mode in ['main','common','equal_doc']:
  rr=[r for r in pairs if r['mode']==mode];print(lp,mode,Counter(r['status'] for r in rr),sum(r.get('flag1',0) for r in rr),flush=True)
if __name__=='__main__':
 print('Analysis started',dt.datetime.now(dt.timezone.utc),flush=True)
 for lp in sys.argv[1:] or list(freeze['directions']):analyze(lp)
