import math
from scipy import stats, integrate
N=6
def p_of(b): return stats.poisson.sf(N-1,b)
def Z(p): return stats.norm.isf(p)
for b in (0.33,0.48,0.64): print(f"P1 b={b}: p={p_of(b):.3e} Z={Z(p_of(b)):.3f}")
sb=0.155; b0=0.48
norm=integrate.quad(lambda b: stats.norm.pdf(b,b0,sb),0,10)[0]
pm=integrate.quad(lambda b: p_of(b)*stats.norm.pdf(b,b0,sb),0,10)[0]/norm
print(f"P2 marginalised: p={pm:.3e} Z={Z(pm):.3f}")
zth=(2.4-1)/1.0
print(f"P3 z_th={zth:.2f}")
r1=abs(Z(p_of(0.48))-4.0)<=0.3; r2=abs(Z(pm)-4.0)<=0.3; r3=zth<2
print("PASS" if r1 else "FAIL","P1;","PASS" if r2 else "FAIL","P2;","PASS" if r3 else "FAIL","P3")
