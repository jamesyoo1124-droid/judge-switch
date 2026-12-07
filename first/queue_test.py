"""Maximum prefix loss for a queue with bounded displacement, and small exhaustive checks."""
import itertools as it, numpy as np
from numpy.lib.stride_tricks import sliding_window_view
def maxima(x,w):
 x=np.asarray(x,dtype=np.int64);n=len(x);assert 0<=w<n
 f=np.r_[0,x.cumsum()]
 if not w:return f
 h=1+int(np.max(np.abs(x)));t=np.arange(n+1)
 z=sliding_window_view(np.r_[np.full(w,h),x,np.full(w,-h)],2*w)
 return f[np.maximum(0,t-w)]+np.partition(z,w,axis=1)[:,w:].sum(1)-np.maximum(w-t,0)*h
def witness(x,w,t):
 n=len(x);l=max(0,t-w);u=min(n,t+w)
 take=set(sorted(range(l,u),key=lambda i:-x[i])[:t-l])
 order=list(range(l))+sorted(take)+[i for i in range(l,u) if i not in take]+list(range(u,n))
 assert max(abs(i-j) for i,j in enumerate(order))<=w
 return order
def width(d,x):
 # d is the initial margin, x the losses in the reference order
 n=len(x)
 if np.maximum(x,0).sum()<=d:return None
 lo=-1;hi=n-1
 while hi-lo>1:
  m=(lo+hi)//2
  if maxima(x,m).max()>d:hi=m
  else:lo=m
 t=int(np.argmax(maxima(x,hi)>d));order=witness(x,hi,t)
 assert sum(x[i] for i in order[:t])>d
 return hi,t,order
def test():
 rng=np.random.default_rng(8);cases=0
 for n in range(1,9):
  P=np.array(list(it.permutations(range(n))));W=np.max(abs(P-np.arange(n)),axis=1)
  for _ in range(25):
   x=rng.integers(-8,9,n);pref=np.c_[np.zeros(len(P),dtype=int),np.cumsum(x[P],axis=1)]
   for w in range(n):
    exact=pref[W<=w].max(0);assert np.array_equal(exact,maxima(x,w))
    for t,k in enumerate(exact):
     order=witness(x,w,t);assert sum(x[i] for i in order[:t])==k;cases+=1
   d=int(rng.integers(0,20));valid=W[(pref>d).any(1)];got=width(d,x)
   assert (got[0] if got else None)==(min(valid) if len(valid) else None)
 print('Queue checks, including reconstruction',cases)
if __name__=='__main__':test()
