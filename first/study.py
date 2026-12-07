"""Offline empirical replay. Python 3.11+, numpy, scipy, pyarrow. No model calls."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import combinations
from fractions import Fraction as F
import sys,json,csv,math,hashlib,urllib.request
import numpy as np
import pyarrow.parquet as pq
from scipy.stats import rankdata
OUT=Path('results');OUT.mkdir(exist_ok=True)
DATA=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
sources=[
('lmsys/mt_bench_human_judgments','f7d2896d2cc5d80f8b55c2bbc722613555233c25','gpt4_pair-00000-of-00001-c0b431264a82ddc0.parquet','57068327ffb5f8fddb15fedbbfe40b26fe862da2326331e5cf64a42320a00e71'),
('lmsys/mt_bench_human_judgments','f7d2896d2cc5d80f8b55c2bbc722613555233c25','human-00000-of-00001-25f4910818759289.parquet','4877bc46a40929f4082c3c79593700fb897b1d6c7f4c473032694a01322f5769'),
('ibm-research/justrank_judge_scores','b2863dc58936b7c5d8380c802601c21f26d48d2e','test-00000-of-00001.parquet','7780962c512deba0c357acfc5d7bd7c1ce00d814b53d1cd0c279b3f71d035536')]
def get(i):
 repo,sha,file,digest=sources[i];DATA.mkdir(exist_ok=True);p=DATA/file
 if not p.exists():urllib.request.urlretrieve(f'https://huggingface.co/datasets/{repo}/resolve/{sha}/data/{file}',p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
 return pq.read_table(p)
def save(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def curve(d,l): # losses for one comparison, exact integer units
 return d-np.r_[0,np.cumsum(np.sort(l)[::-1])]
def first(z):
 ix=np.flatnonzero(z<0);return int(ix[0]) if len(ix) else None
def check_order(A,B,c,order):
 path=A.sum(0)+np.cumsum((B-A)[order],axis=0)
 return bool(np.any(path>path[:,[c]]))
def trials(A,B,c,orders):
 D=(B-A);d=A.sum(0);ans=[]
 for order in orders:
  path=d+np.cumsum(D[order],axis=0)
  x=(path>path[:,[c]]).any(1);ans.append((x.any(),x[len(A)//2-1]))
 return np.sum(ans,0)
def cube():
 t=get(2);df=t.to_pandas()
 keys=['judge_model','judge_realization','arena_hard_question_id','system']
 assert len(df)==1512000 and not df.duplicated(keys).any()
 wide=df.pivot(index=keys[:2],columns=keys[2:],values='judgment_score').sort_index().sort_index(axis=1)
 labels=[' / '.join(a) for a in wide.index];q=list(wide.columns.levels[0].sort_values());s=list(wide.columns.levels[1].sort_values())
 assert list(wide.columns)==[(a,b) for a in q for b in s] and len(labels)==48
 return wide.to_numpy().reshape(48,500,63),labels,q,s
def jr(R=256):
 X,L,Q,S=cube();print('nan',np.isnan(X).sum());ok=np.isfinite(X).all(2);print('global complete',ok.all(0).sum())
 rows=[];examples=[];bybase=[]
 for frame in ['pair','global']:
  reasons=Counter()
  for i,j in combinations(range(48),2):
   mask=ok[i]&ok[j] if frame=='pair' else ok.all(0);n=int(mask.sum());assert n
   A,B=(2*(rankdata(X[[i,j]][:,mask],axis=2)-1)).astype(np.int64)
   sums=A.sum(0),B.sum(0);c=int(sums[0].argmax())
   if any((s==s.max()).sum()!=1 for s in sums):reasons['tie']+=1;continue
   if sums[1].argmax()!=c:reasons['different']+=1;continue
   reasons['same']+=1
   M=A[:,[c]]-A;N=B[:,[c]]-B;loss=M-N
   z=M.sum(0)[:,None]-np.c_[np.zeros(63,dtype=int),np.cumsum(np.sort(loss,axis=0)[::-1].T,axis=1)]
   z[c]=10**9;v=z.min(0);p=first(v);r=first(v[::-1]);w=int(z[:,p].argmin()) if p else None
   order=np.argsort(-loss[:,w],kind='stable')[:p] if p else []
   if p:
    mixed=A.sum(0)+(B-A)[order].sum(0);assert mixed[w]>mixed[c]
    examples.append(dict(frame=frame,a=L[i],b=L[j],winner=S[c],rival=S[w],n=n,t=p,margin_A=int(M[:,w].sum()),margin_B=int(N[:,w].sum()),mixed=int(mixed[c]-mixed[w]),prompts=np.asarray(Q)[mask][order].tolist()))
   rec=dict(frame=frame,a=L[i],b=L[j],n=n,winner=S[c],same_model=L[i].split(' / ')[0]==L[j].split(' / ')[0],same_format=L[i].split(' / ')[1]==L[j].split(' / ')[1],possible=int(bool(p)),first_A=p,first_B=r,within_1pct=int(any(v[:n//100+1]<0) or any(v[::-1][:n//100+1]<0)),within_5pct=int(any(v[:n//20+1]<0) or any(v[::-1][:n//20+1]<0)),half=int(v[n//2]<0))
   if frame=='pair':
    rng=np.random.Generator(np.random.PCG64(20261208+100*i+j));orders=[rng.permutation(n) for _ in range(R)]
    anyhit,mid=trials(A,B,c,orders) if p else (0,0)
    rec.update(permutations=R,ever=int(anyhit),half_hits=int(mid))
    for a,b,name in [(A,B,'A'),(B,A,'B')]:
     # Smaller within-prompt top-two gap first. Resolve ties by sorted prompt ID.
     gap=np.sort(a,axis=1);gap=gap[:,-1]-gap[:,-2]
     rec['small_gap_'+name]=int(check_order(a,b,c,np.argsort(gap,kind='stable')))
     rec['large_gap_'+name]=int(check_order(a,b,c,np.argsort(-gap,kind='stable')))
     rec['id_'+name]=int(check_order(a,b,c,np.arange(n)))
   rows.append(rec)
  print(frame,reasons,flush=True)
  sub=[r for r in rows if r['frame']==frame]
  print('n range',min(r['n'] for r in sub),max(r['n'] for r in sub))
  for k in sub[0]:
   if k not in ('n','first_A','first_B') and isinstance(sub[0][k],int):print(k,sum(r[k] for r in sub))
  for k in ['same_model','same_format']:print(k,Counter((r[k],r['possible']) for r in sub))
 save('judge_pairs.csv',rows);(OUT/'witnesses.json').write_text(json.dumps(examples,indent=1))
if __name__=='__main__':jr()
