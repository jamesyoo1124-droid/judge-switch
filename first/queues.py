from study import *
from queue_test import width
def run():
 X,L,Q,S=cube();ok=np.isfinite(X).all(2);records=[];demos=[]
 for i,j in combinations(range(48),2):
  mask=ok[i]&ok[j];A,B=(2*(rankdata(X[[i,j]][:,mask],axis=2)-1)).astype(np.int64)
  c=int(A.sum(0).argmax())
  if any(list(np.flatnonzero(s==s.max()))!=[c] for s in [A.sum(0),B.sum(0)]):continue
  for ia,ib,a,b in [(i,j,A,B),(j,i,B,A)]:
   v=np.sort(a,axis=1);order=np.argsort(v[:,-1]-v[:,-2],kind='stable');n=len(a)
   M=(a[:,[c]]-a)[order];N=(b[:,[c]]-b)[order];loss=M-N;d=M.sum(0)
   rivals=np.flatnonzero(np.maximum(loss,0).sum(0)>d)
   best=None
   # Test rivals in increasing order of the actual smallest margin.
   for k in sorted(rivals,key=lambda k:(d[k]-loss[:,k].cumsum()).min()):
    if best and best[0]==0:break
    if best:
     from queue_test import maxima
     if maxima(loss[:,k],best[0]-1).max()<=d[k]:continue
    w,t,perm=width(d[k],loss[:,k]);best=(w,t,int(k),perm)
   rec=dict(a=L[ia],b=L[ib],n=n,winner=S[c],width='',prefix='',rival='',margin='',min_A='',min_B='')
   if best:
    w,t,k,perm=best;mix=a.sum(0)+(b-a)[order[perm[:t]]].sum(0);assert mix[k]>mix[c]
    rec.update(width=w,prefix=t,rival=S[k],margin=int(mix[c]-mix[k]),min_A=int(d[k]),min_B=int(N[:,k].sum()))
    if 0<w<=5 and not demos:
     q=np.asarray(Q)[mask][order]
     demo=[dict(prompt=qi,A_leader=u,A_rival=v,B_leader=x,B_rival=y) for qi,(u,v),(x,y) in zip(q,a[order][:,[c,k]],b[order][:,[c,k]])]
     save('demo.csv',demo);demos.append({**rec,'new_queue_one_based':[x+1 for x in perm]})
   records.append(rec)
  if len(records)%100==0:print(len(records),flush=True)
 save('queues.csv',records);(OUT/'demo.json').write_text(json.dumps(demos,indent=1))
 print('total',len(records));print('cumulative',[(w,sum(r['width']!='' and r['width']<=w for r in records)) for w in [0,1,2,5,10,25,50,100,500]])
 print('median among possible',np.median([r['width'] for r in records if r['width']!='']))
if __name__=='__main__':run()
