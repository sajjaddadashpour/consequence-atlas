# POST-HOC (after lock): checks suggested by Table 9 caption and Sect. 8.5
import math
c=299792.458
ns=lambda a,sa,b,sb: abs(a-b)/math.hypot(sa,sb)
rows=[("Fiducial",68.65,1.97,0.61,1.97),("SH0ES cal only",70.37,2.00,1.44,1.18),("SH0ES both rungs",70.86,2.10,1.60,0.93),
("Cepheid centres",71.45,1.67,2.32,0.81),("Pantheon+ mcorr",72.05,1.90,2.36,0.46)]
for n,h,s,pp,ps in rows:
    print(f"{n:18s} Planck {ns(h,s,67.4,0.5):.3f} (tab {pp})  SH0ES {ns(h,s,73.04,1.04):.3f} (tab {ps})")
print("caption check: stat (+) SN-sys only =", round(math.hypot(0.98,1.21),3), " stat+SN+TRGB =", round(math.sqrt(.98**2+1.21**2+1.2**2),3))
def f(z,q0,j0): return z*(1+(1-q0)*z/2-(1-q0-3*q0**2+j0)*z**2/6)
for z in [0.023,0.03,0.04,0.06]:
    r=f(z,-0.283,-0.45)/f(z,-0.55,1)
    print(f"Sect8.5 z={z}: H0 shift for (q0,j0)=(-0.283,-0.45) vs (-0.55,1): {68.65*(r-1):+.3f}")
