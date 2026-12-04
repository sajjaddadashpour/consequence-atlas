import math
from scipy.integrate import quad
ns=lambda a,sa,b,sb: abs(a-b)/math.hypot(sa,sb)
tot=math.sqrt(0.98**2+1.21**2+1.2**2); print("P1 total sigma", round(tot,4))
print("P2 Nsigma vs Planck", round(ns(68.65,tot,67.4,0.5),4), "(using rounded 1.97:", round(ns(68.65,1.97,67.4,0.5),4),")")
print("P3 Nsigma vs SH0ES", round(ns(68.65,tot,73.04,1.04),4))
w1,w2=1/1.97**2,1/1.23**2; m=(68.65*w1+74.33*w2)/(w1+w2); s=(w1+w2)**-0.5
print("P4 IV average", round(m,3), "+-", round(s,3))
# post-hoc candidates for 72.59+-2.7 (labelled post-hoc)
print("  posthoc: plain mean", (68.65+74.33)/2, " half-difference", (74.33-68.65)/2)
print("  posthoc: IV with errors inflated by sys 1.2 in quadrature on SH0ES subset:")
s2=math.hypot(1.23,1.2); w2b=1/s2**2; print("   ", round((68.65*w1+74.33*w2b)/(w1+w2b),3), round((w1+w2b)**-0.5,3))
print("P4b 72.59+-2.7 vs Planck", round(ns(72.59,2.7,67.4,0.5),3), " vs SH0ES", round(ns(72.59,2.7,73.04,1.04),3))
c=299792.458
def dl_cosmo(z,H0,q0,j0): return c*z/H0*(1+(1-q0)*z/2-(1-q0-3*q0**2+j0)*z**2/6)
def dl_lcdm(z,H0,Om=0.315):
    return (1+z)*c/H0*quad(lambda x:1/math.sqrt(Om*(1+x)**3+1-Om),0,z)[0]
print("P5 dH0 from q0 -0.55 -> -0.5275 (H0 = 68.65 scaled by dL ratio at fixed mu):")
worst=0
for z in [0.01,0.023,0.03,0.04,0.05,0.06,0.1]:
    r=dl_cosmo(z,1,-0.5275,1)/dl_cosmo(z,1,-0.55,1); dH=68.65*(r-1)
    t=dl_cosmo(z,1,-0.5275,1)/dl_lcdm(z,1)-1
    if z<=0.06: worst=max(worst,abs(dH))
    print(f"  z={z}: dH0={dH:+.4f}  truncation(cosmo q0=-0.5275 vs exact LCDM)={t*100:+.4f}%  (q0=-0.55 vs LCDM {100*(dl_cosmo(z,1,-0.55,1)/dl_lcdm(z,1)-1):+.4f}%)")
print("  worst |dH0| z<=0.06:", round(worst,4))
