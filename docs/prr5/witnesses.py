"""Large sample uncertainty for R4, plus matched controls. No clipping."""
import numpy as np
from pathlib import Path
import csv
rng=np.random.default_rng(20261221)
v=1/3
def factor(n,b,c,F):
    a,d=F/b,F/c
    return (1+v/n)*(2*v*v+v*(a+d)+a*d)
def draw(T,b,L):
    j=rng.poisson(T*b/L)
    if L==1:return j
    return j+rng.negative_binomial(np.maximum(1,j),1/L)*(j>0)
def run(n,b,c,L,m=10000,k=240):
    vals=[]
    for _ in range(k):
        T=rng.gamma(n/v,v,m)
        B=draw(T,b,L);C=draw(T,c,L)
        vals.append(n*((B*C).mean()/(B.mean()*C.mean())-1))
    return dict(n=n,b=b,c=c,burst=L,windows=m,repeats=k,mean=np.mean(vals),
        predicted_sd=np.sqrt(factor(n,b,c,2*L-1)/m),observed_sd=np.std(vals,ddof=1))
if __name__=='__main__':
    rows=[run(16,b,c,L) for b,c,L in [(.5,4,1),(.5,4,10),(2.25,2.25,1),(.2,.2,1)]]
    for r in rows: print(r)
    print("Optimal balanced clicks per turn, theoretical variance ratio at F=19 vs 1:",
          np.sqrt(2)/v,factor(16,.5,4,19)/factor(16,.5,4,1))
    # Two lengths identify fresh gain independent of duration with the same law at both lengths.
    def g(n):return (1+.02**2)*(1+v/n)
    a,b=16,400
    h=(b*g(b)-a*g(a))/(b-a)
    assert np.isclose(a*(g(a)/h-1),v)
    print("Two lengths",g(a),g(b),h,a*(g(a)/h-1))
    with (Path(__file__).parent/'evidence'/'witness.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
