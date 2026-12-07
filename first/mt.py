from study import *
def read(i):
 d=defaultdict(list)
 for r in get(i).to_pylist():
  q,t,a,b,w=[r[k] for k in ('question_id','turn','model_a','model_b','winner')]
  assert w in ['model_a','model_b','tie','tie (inconsistent)']
  x=F(1,2) if w.startswith('tie') else F(int(w=='model_a'));ca,cb=r['conversation_a'],r['conversation_b']
  if a>b:a,b,x,ca,cb=b,a,1-x,cb,ca
  d[q,t,a,b].append((x,ca,cb,w,r['judge']))
 return d
def run():
 g,h=read(0),read(1);assert len(g)==2400 and all(len(v)==1 for v in g.values()) and len(h)==1814 and sum(map(len,h.values()))==3355
 assert all(all(z[1:3]==g[k][0][1:3] for z in v) for k,v in h.items())
 rows=[]; summaries=[]
 for frame in ['matched','fallback','turn1','turn2','multi','consistent','no_self']:
  S=defaultdict(lambda:[[F(),F()] for _ in range(80)]);N=Counter();n=0
  for k,v in g.items():
   q,t,a,b=k
   if k not in h and frame!='fallback':continue
   if frame.startswith('turn') and t!=int(frame[-1]):continue
   if frame=='multi' and len(h[k])<2:continue
   if frame=='consistent' and v[0][3]=='tie (inconsistent)':continue
   if frame=='no_self' and 'gpt-4' in [a,b]:continue
   u=v[0][0];z=sum(x[0] for x in h[k])/len(h[k]) if k in h else u;n+=1
   for m,x,y in [(a,u,z),(b,1-u,1-z)]:
    N[m]+=1;S[m][q-81][0]+=x;S[m][q-81][1]+=y
  A={m:sum(x for x,y in S[m])/N[m] for m in S};B={m:sum(y for x,y in S[m])/N[m] for m in S}
  order=sorted(A,key=A.get,reverse=True);c=order[0];assert len(set(A.values()))==len(A)
  rng=np.random.Generator(np.random.PCG64(1729));perms=np.array([rng.permutation(80) for _ in range(20000)])
  event=np.zeros(len(perms),bool)
  for a,b in combinations(order,2):
   d=A[a]-A[b];x=[(s-t)/N[a]-(u-v)/N[b] for (s,t),(u,v) in zip(S[a],S[b])]
   mult=math.lcm(d.denominator,*(v.denominator for v in x));assert (d+sum(map(abs,x)))*mult<2**62
   D=int(d*mult);X=np.array([int(z*mult) for z in x],dtype=np.int64)
   z=curve(D,X);assert F(int(z[-1]),mult)==B[a]-B[b]
   p=first(z);end=80-first(z[::-1]) if p else None
   witness=np.argsort(-X,kind='stable')[:p] if p else []
   assert not p or sum(x[i] for i in witness)>d
   if a==c and p:event|=(np.cumsum(X[perms],axis=1)>D).any(1)
   rows.append(dict(frame=frame,a=a,b=b,cells=n,den_a=N[a],den_b=N[b],A=str(d),B=str(B[a]-B[b]),worst=str(F(int(z.min()),mult)),first=p,last=end,witness=' '.join(str(81+i) for i in witness)))
  s=dict(frame=frame,cells=n,A_winner=c,B_winner=max(B,key=B.get),same_order=order==sorted(B,key=B.get,reverse=True) and len(set(B.values()))==len(B),first_loss=min([r['first'] for r in rows if r['frame']==frame and r['a']==c and r['first']] or [None]),ever=int(event.sum()),trials=len(perms))
  print(s);summaries.append(s)
 save('mt_pairs.csv',rows);save('mt_summary.csv',summaries)
if __name__=='__main__':run()
