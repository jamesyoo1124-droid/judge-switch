"""Exact bounds for a partially observed change of evaluator.
Rows are documents. Supply raw integer sums of within-segment pairwise points
(two per win, one per tie), document segment counts and index of a fixed leader.
Each unknown B row is None. Use a complete roster throughout. No probability
model is imposed. Input scores are assumed to be realizable.
"""
from fractions import Fraction as F
from itertools import permutations,product

def bounds(A,B,lengths,c):
    n=len(A)
    if not n or len(B)!=n or len(lengths)!=n: raise ValueError('unaligned documents')
    k=len(A[0])
    if k<2 or not 0<=c<k: raise ValueError('invalid roster')
    capacities=[2*(k-1)*m for m in lengths]
    for m,w,a,b in zip(lengths,capacities,A,B):
        if type(m)!=int or m<1:raise ValueError('invalid length')
        for row in [a]+([] if b is None else [b]):
            if len(row)!=k or any(type(x)!=int or not 0<=x<=w for x in row) or sum(row)!=m*k*(k-1):
                raise ValueError('use integer rank points for the entire roster')
    by_rival=[]
    for j in range(k):
        if j==c:continue
        lo=hi=0
        for w,a,b in zip(capacities,A,B):
            d=a[c]-a[j]
            if b is None:lo-=w;hi+=d
            else:
                x=min(d,b[c]-b[j]);lo+=x;hi+=x
        by_rival.append((lo,hi))
    den=sum(capacities)
    return tuple(F(min(col),den) for col in zip(*by_rival))

def verdict(lo,hi,tau=F(1,100)):
    if tau<0 or lo>hi:raise ValueError('invalid bounds or tolerance')
    if lo>=-tau:return 'No mixture crosses the threshold'
    if hi< -tau:return 'Some mixture crosses the threshold'
    return 'Unresolved'

def test():
    ranks=list(permutations((0,2,4)))+[(2,2,2),(3,3,0),(1,1,4)]
    A=[(4,2,0),(4,0,2),(2,4,0)]
    actual={}
    for B in product(ranks,repeat=3):
        vals=[]
        for mask in product((0,1),repeat=3):
            totals=[sum((B if bit else A)[i][j] for i,bit in enumerate(mask)) for j in range(3)]
            vals.append(F(totals[0]-max(totals[1:]),12))
        z=min(vals)
        for known in product((0,1),repeat=3):
            partial=tuple(row if flag else None for row,flag in zip(B,known))
            actual.setdefault(partial,[]).append(z)
    for partial,v in actual.items():
        assert bounds(A,partial,[1]*3,0)==(min(v),max(v))
    assert verdict(F(-1,100),F(0)).startswith('No')
    assert verdict(F(-1),F(-1,100))=='Unresolved'
    assert bounds([(8,4,0),(4,0,2)],[None,(0,4,2)],[2,1],0)==(F(-1),F(0))
    print(len(actual),'partial tables passed, plus boundary and document-size checks')
if __name__=='__main__':test()
