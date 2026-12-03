# POST-HOC diagnostics (not locked): split P1 by solution provenance; implied a0/plx scale for outliers; distance bands.
import numpy as np
from scipy.optimize import brentq
exec(open('test.py').read().split('rows=[l.split()')[0])  # reuse table T
rows=[l.split() for l in T.splitlines()]; YR=365.25
improved={'BH1','BH2','BH3','BH4','BH15','BH17'}
def m2(f,M1): return brentq(lambda m: m**3/(M1+m)**2-f,1e-3,1e4)
pure=[];other=[]
for r in rows:
    nm,plx,sp,P,a0,sa,M1,M2,up,lo,ty=r[0],*map(float,r[1:10]),r[10]
    if ty=='S': continue
    M=m2((a0/plx)**3/(P/YR)**2,M1); rel=(M-M2)/M2
    if ty=='O' and nm not in improved: pure.append((nm,rel))
    else:
        fT=M2**3/(M1+M2)**2; s=(fT*(P/YR)**2)**(1/3)/(a0/plx)  # factor on a0/plx that would give table M2
        other.append((nm,ty,nm in improved,rel,s))
print(f"pure astrometric Orbital, not improved: N={len(pure)}, max|rel|={max(abs(x[1]) for x in pure)*100:.2f}%, median={np.median([abs(x[1]) for x in pure])*100:.2f}%")
for o in other: print(f"{o[0]:5s} type={o[1]:4s} improved={o[2]!s:5s} rel={o[3]*100:+6.2f}%  a0/plx scale needed for table M2 = {o[4]:.4f} ({(o[4]-1)*100:+.2f}%)")
d=np.array([1000/float(r[1]) for r in rows])
print("distance bands (pc): <600:",np.sum(d<600)," 600-1000:",np.sum((d>=600)&(d<1000))," 1000-2000:",np.sum((d>=1000)&(d<=2000))," >2000:",np.sum(d>2000))
