"""Cross-check published counts and every supplied JuStRank witness by direct opponent comparisons."""
from study import *
import pandas as pd
def run():
 X,L,Q,S=cube();available=np.isfinite(X).all(2);T=np.zeros(X.shape,dtype=np.int32)
 for i in range(len(X)):
  v=X[i,available[i]];T[i,available[i]]=(2*(v[:,:,None]>v[:,None,:])+(v[:,:,None]==v[:,None,:])).sum(2)-1
 rows=pd.read_csv(OUT/'judge_pairs.csv');data=pd.read_csv(OUT/'size.csv');queues=pd.read_csv(OUT/'queues.csv')
 assert len(data)==573 and len(queues)==1146
 counts=Counter();witnesses={(r['frame'],r['a'],r['b']):r for r in json.loads((OUT/'witnesses.json').read_text())}
 for frame in ['pair','global']:
  for i,j in combinations(range(48),2):
   mask=available[i]&available[j] if frame=='pair' else available.all(0)
   A,B=T[[i,j]][:,mask];a,b=A.sum(0),B.sum(0)
   if sum(a==max(a))!=1 or sum(b==max(b))!=1 or a.argmax()!=b.argmax():continue
   counts[frame]+=1;c=a.argmax()
   low=np.minimum(A[:,[c]]-A,B[:,[c]]-B).sum(0).min()
   key=frame,L[i],L[j]
   if low>=0:assert key not in witnesses;continue
   w=witnesses.pop(key);k=S.index(w['rival']);selected=np.isin(np.array(Q)[mask],w['prompts'])
   m=np.where(selected[:,None],B,A).sum(0)
   assert selected.sum()==w['t'] and m[c]-m[k]==w['mixed']<0 and w['winner']==S[c]
   if w['t']>1:
    v=(A[:,[c]]-A)-(B[:,[c]]-B)
    assert np.all(a[c]-a>=np.sort(np.maximum(0,v),axis=0)[-(w['t']-1):].sum(0))
   counts[frame+' reversed']+=1
 assert not witnesses
 assert dict(counts)=={'pair':573,'pair reversed':467,'global':420,'global reversed':310}
 d=rows[rows.frame=='pair'].reset_index(drop=True)
 assert (data.ever_0==d.ever).all() and (data.possible_0==d.possible).all()
 assert [int(data['ever_'+str(t)].sum()) for t in [0,50,100,200,500]]==[9224,878,111,0,0]
 assert [int(data['possible_'+str(t)].sum()) for t in [0,50,100,200,500]]==[467,445,400,285,144]
 assert [int((queues.width<=t).sum()) for t in [0,1,5,10,25,50,500]]==[78,89,129,177,275,400,934]
 assert int(d.half_hits.sum())==902
 print('Direct comparisons, all 777 witnesses, aggregates and size checks passed.',dict(counts))
if __name__=='__main__':run()
