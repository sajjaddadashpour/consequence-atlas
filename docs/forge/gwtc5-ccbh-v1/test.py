# GWTC-5 CCBH forge test — run after LOCK 1568b48. Labels: IMPORTED (paper/LVK), DERIVED (computed here).
import math
from scipy.integrate import quad
from scipy.optimize import brentq
# IMPORTED (paper abstract/Sec IV B)
k_med,k_lo,k_hi,k95=0.22,0.09,0.37,0.48
k95_O3=1.74; k_med_O3,ep_O3,em_O3=0.51,0.91,0.34
F_k,F_up,F_dn=3.11,1.19,1.33   # Farrah 2023 (IMPORTED, reg.ccbh)
sig=(k_hi-k_lo)/2
print(f"sigma (sym, ASSUMED) = {sig:.3f}; asym: +{k_hi-k_med:.2f} / -{k_med-k_lo:.2f}")
# P1
up=k_med+1.645*sig; up_hi=k_med+1.645*(k_hi-k_med)
print(f"P1 Gaussian 95% one-sided = {up:.3f} (upper-side sigma: {up_hi:.3f}) vs paper 0.48 -> diff {up-k95:+.3f} / {up_hi-k95:+.3f}")
# P2
ns=(F_k-k_med)/math.hypot(F_dn,sig); ns_hi=(F_k-k_med)/math.hypot(F_dn,k_hi-k_med)
print(f"P2 Farrah vs GWTC-5: {ns:.3f} sigma (with +0.15 side: {ns_hi:.3f}); Farrah lower 1sig edge {F_k-F_dn:.2f} vs k95 0.48")
# P3
print(f"P3 w_eff=-k/3: k95 -> {-k95/3:.3f}; median -> {-k_med/3:.3f}; k=3 -> -1; O1-O3 k95 -> {-k95_O3/3:.3f}")
# cosmology (paper: H0=67.9, Om=0.3065; lock said Planck18 67.66/0.3111; use both)
def H(z,H0,Om): return H0*math.sqrt(Om*(1+z)**3+1-Om)
def t_of_z(z,H0,Om):  # Gyr
    kmsMpc_to_invGyr=1/977.792
    return quad(lambda zz:1/((1+zz)*H(zz,H0,Om)*kmsMpc_to_invGyr),z,math.inf,limit=200)[0]
def z_of_t(t,H0,Om): return brentq(lambda z:t_of_z(z,H0,Om)-t,0,1e4)
# P4
g=(3/1.2)**k_med
print(f"P4 growth z=2->0.2 at k=0.22: {g:.4f}; at k=0.09/0.37/0.48: {(2.5)**0.09:.4f}/{(2.5)**0.37:.4f}/{(2.5)**0.48:.4f}; k=3: {(2.5)**3:.2f}")
print(f"   k>0 preference (Gaussian) median/sigma = {k_med/sig:.3f}; using lower side 0.13: {k_med/0.13:.3f}")
# P5
for lab,H0,Om in [("paper 67.9/0.3065",67.9,0.3065),("Planck18 67.66/0.3111",67.66,0.3111)]:
    for zm in (0.39,0.40):
        tm=t_of_z(zm,H0,Om); zb=z_of_t(tm-0.050,H0,Om)
        gD=((1+zb)/(1+zm))**3
        print(f"P5 [{lab}] z_m={zm}: t_m={tm:.4f} Gyr, z_b(50 Myr earlier)={zb:.5f}, g_Delta={gD:.5f}")
m1,m2,c1,c2,zgw=137.,101.,0.90,0.80,0.40   # IMPORTED LVK 2507.08219 abstract (combined)
print(f"P5 mass-only ceiling m1+m2-2*70*g = {m1+m2-140*gD:.2f} Msun; paper median 45 (68% 35-54); cap 150: m1,m2<150 -> {m1<150 and m2<150}")
# Post-hoc: Eq.(8)-(9) bound at LVK point estimates
def risco(s):
    Z1=1+(1-s*s)**(1/3)*((1+s)**(1/3)+(1-s)**(1/3)); Z2=math.sqrt(3*s*s+Z1*Z1)
    return 3+Z2-math.copysign(1,s)*math.sqrt((3-Z1)*(3+Z1+2*Z2)) if s!=0 else 6.0
def ell(s): r=risco(s); return 2/(3*math.sqrt(3))*(1+2*math.sqrt(3*r-2))
print("check ISCO r(0),r(0.998),r(-1):",round(risco(0),4),round(risco(0.998),4),round(risco(-1+1e-12),4),"; ell(0)=",round(ell(0),4),"(2*sqrt3=3.4641)")
def S(ms,chis,cap,gD):
    tot=0;parts=[]
    for m,c in zip(ms,chis):
        umax=min((cap/m)**2,gD**-2)
        s=m*quad(lambda u:1/ell(u),umax,max(umax,c))[0] if c>umax else 0.0
        parts.append(round(s,2)); tot+=s
    return tot,parts
for cap in (70,150):
    for lab,ms,chis in [("LVK median point",(m1,m2),(c1,c2)),("primary only lower spin 0.71",(m1,m2),(0.71,c2))]:
        t,p=S(ms,chis,cap,gD); print(f"post-hoc S(cap={cap}) [{lab}] = {t:.2f} Msun parts {p}")
# Post-hoc: O1-O3 / width ratios
print(f"post-hoc O1-O3 Gaussian(upper side) 95% = {k_med_O3+1.645*ep_O3:.3f} vs 1.74; width {ep_O3+em_O3:.2f}->{k_hi-k_lo:.2f}: reduction {1-(k_hi-k_lo)/(ep_O3+em_O3):.3f} (paper ~78%); sqrt(N) expectation 69->259: width x{math.sqrt(69/259):.3f} -> {(ep_O3+em_O3)*math.sqrt(69/259):.3f}")
print(f"post-hoc DeltalnL 20.3 (spins) vs 8.7 (no spins) -> spins carry {20.3/8.7:.2f}x the k information at k 0.125->0.75")
