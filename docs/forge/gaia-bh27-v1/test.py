# Gaia BH27 forge test — inputs labelled; run after LOCK 0ddd500
import math
AU_c=499.004784  # s, IMPORTED
P_yr=16.3; Pd=5945; Pd_e=28; Mbh=8.9; Mbh_e=0.3; Mwd=1.10; d=129.0
Pyr_p=Pd/365.25
print("P from days (yr):", round(Pyr_p,4))
# P1
for lab,P in [("abstract 16.3",P_yr),("paper 5945 d",Pyr_p)]:
    a=( (Mbh+Mwd)*P**2 )**(1/3); a1=a*Mbh/(Mbh+Mwd)
    print(f"P1/P2 [{lab}] a_tot={a:.4f} AU  a_WD={a1:.4f} AU  vs paper a1=12.30+-0.14 -> diff {100*(a1/12.30-1):+.2f}%")
    print(f"   alpha=a_WD/d={1000*a1/d:.3f} mas vs paper a0=95.1+-0.6 -> {100*(1000*a1/d/95.1-1):+.2f}%;  with paper parallax 7.73: {a1*7.73:.3f} mas -> {100*(a1*7.73/95.1-1):+.2f}%")
# P3
i=math.radians(52.6)
for lab,a1 in [("paper a1",12.30),("Kepler a1",((Mbh+Mwd)*Pyr_p**2)**(1/3)*Mbh/(Mbh+Mwd))]:
    K=a1*math.sin(i)*AU_c/60
    print(f"P3 [{lab}] a1 sin i/c = {K:.3f} min vs paper astrometric 81.3+-1.0 -> {100*(K/81.3-1):+.2f}%; vs timing 76.5+-2.5 -> {100*(K/76.5-1):+.2f}%")
print("   paper timing/astrometry ratio 76.5/81.3 =", round(76.5/81.3,4), " (paper f=0.94+-0.03; tension", round((81.3-76.5)/math.hypot(1.0,2.5),2),"sigma)")
# P4
print("P4 d=129 pc; 1000/7.73 =", round(1000/7.73,2), "pc; vs BH21 199.2 pc, Gaia BH1 ~480 pc")
# P5
print("P5 DR4 66 mo /P =", round((66/12)/Pyr_p,4))
# P6
fm=12.30**3/Pyr_p**2
print("P6 f_m=a1^3/P^2 =", round(fm,4), "Msun vs paper 7.03+-0.24")
# solve M2^3/(M1+M2)^2 = fm
def solve(fm,M1):
    lo,hi=0.1,100
    for _ in range(200):
        m=(lo+hi)/2
        (lo,hi)=(m,hi) if m**3/(M1+m)**2<fm else (lo,m)
    return m
for M1 in (1.05,1.10,1.15):
    print(f"   M2(M1={M1}) = {solve(fm,M1):.4f}")
# error prop on a1 alone
for a1 in (12.16,12.44):
    print(f"   a1={a1}: M2={solve(a1**3/Pyr_p**2,1.10):.3f}")
# Timing-only distance consistency: a1 = K c / sin i ; d = a1/alpha
a1_t=76.5*60/AU_c/math.sin(i); print("post: timing a1 =",round(a1_t,3),"AU; timing parallax=a0/a1 =",round(95.1/a1_t,3),"mas vs paper ground+timing 7.91+-0.51, Gaia 7.73+-0.07")
# post: spin vs breakup (WD R from Nauenberg mass-radius, IMPORTED approx)
Mch=1.44; R=0.0112*((Mwd/Mch)**(-2/3)-(Mwd/Mch)**(2/3))**0.5  # Rsun
G=6.674e-11;Ms=1.989e30;Rs=6.957e8
Pk=2*math.pi*math.sqrt((R*Rs)**3/(G*Mwd*Ms))
print("post: Nauenberg R_WD =",round(R,5),"Rsun; Kepler breakup period",round(Pk,2),"s; spin/breakup =",round(21.6929*60/Pk,1))
