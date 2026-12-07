from study import *
def run():
 X,L,Q,S=cube();ok=np.isfinite(X).all(2);rows=[]
 for i,j in combinations(range(48),2):
  mask=ok[i]&ok[j];A,B=(2*(rankdata(X[[i,j]][:,mask],axis=2)-1)).astype(np.int64)
  c=int(A.sum(0).argmax())
  if any(list(np.flatnonzero(s==s.max()))!=[c] for s in [A.sum(0),B.sum(0)]):continue
  # For each rival allow the worse prompt contribution; the maximizing rival has one common feasible subset.
  loss=np.maximum(A-A[:,[c]],B-B[:,[c]]).sum(0).max()
  n=len(A);den=n*124
  rng=np.random.Generator(np.random.PCG64(20261208+100*i+j))
  wins=[]
  if loss:
   for block in range(16):
    perm=np.stack([rng.permutation(n) for _ in range(16)])
    path=A.sum(0)+(B-A)[perm].cumsum(1)
    wins.extend((path-path[:,:,[c]]).max((1,2)).tolist())
  else:wins=[0]*256
  rec=dict(a=L[i],b=L[j],n=n,peak=int(loss),den=den)
  for bp in [0,50,100,200,500]:
   rec['possible_'+str(bp)]=int(loss*10000>den*bp)
   rec['ever_'+str(bp)]=sum(w*10000>den*bp for w in wins)
  rows.append(rec)
 save('size.csv',rows)
 for k in list(rows[0])[5:]:print(k,sum(x[k] for x in rows))
if __name__=='__main__':run()
