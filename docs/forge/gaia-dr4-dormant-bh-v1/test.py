# Forge test for arXiv:2612.04279 (Gaia DR4 dormant BHs). Table 1 transcribed (IMPORTED) from papers/table1_raw.txt.
import numpy as np
from scipy.optimize import brentq
# name, plx, splx, P_d, a0, sa0, M1, M2, M2_up, M2_lo, type
T = """BH1 2.114 0.012 185.425 2.651 0.024 0.93 8.69 0.20 0.20 O
BH2 0.848 0.007 1276.85 3.6839 0.0072 0.97 8.89 0.15 0.15 O,S
BH3 1.715 0.012 4399.63 28.15 0.16 0.81 31.11 0.62 0.60 A
BH4 1.327 0.018 1.877802 0.071 0.015 1.12 8.89 0.71 0.28 S
BH5 0.704 0.066 1174 3.46 0.48 0.71 12.84 7.58 4.80 O
BH6 1.251 0.020 2951 10.5 1.2 0.45 9.80 1.67 1.57 O
BH7 0.472 0.021 1821 3.183 0.028 1.11 14.30 1.92 1.57 O
BH8 0.656 0.013 1828 3.961 0.059 1.31 11.01 0.64 0.61 O
BH9 0.380 0.039 1333.3 1.847 0.061 0.92 10.23 3.39 2.32 O
BH10 0.439 0.030 1820 2.57 0.07 0.45 8.88 1.97 1.50 O
BH11 0.876 0.023 164.13 0.948 0.043 0.94 7.87 1.05 0.92 O
BH12 1.818 0.005 1790.3 10.558 0.011 1.15 9.40 0.42 0.41 A
BH13 0.464 0.042 1147 1.572 0.049 1.42 6.03 1.54 1.10 O
BH14 0.555 0.019 1237.0 2.356 0.023 2.03 9.74 0.83 0.73 O
BH15 0.369 0.016 2620.7 4.60 0.12 0.80 37.4 1.7 1.7 A
BH16 1.235 0.016 925.48 4.18 0.19 0.91 7.59 0.98 0.88 O
BH17 1.281 0.009 21.6491217 0.358 0.010 2.18 7.82 1.47 1.29 O
BH18 0.901 0.011 1902 6.732 0.064 1.01 17.23 0.71 0.68 O
BH19 0.821 0.029 621.99 2.078 0.036 0.86 7.05 0.76 0.66 O
BH20 0.832 0.027 585.95 2.136 0.044 0.71 7.82 0.81 0.71 O
BH21 5.019 0.114 172.78 6.461 0.092 0.37 10.24 0.79 0.73 O
BH22 1.044 0.011 104.20 0.990 0.060 0.93 12.14 2.00 1.78 O
BH23 0.730 0.046 2144 4.33 0.26 0.83 7.49 2.10 1.78 O
BH24 0.664 0.026 2117 4.222 0.094 0.86 9.16 1.35 1.13 O
BH25 0.689 0.019 1397 3.032 0.033 0.92 7.37 0.67 0.61 O
BH26 3.387 0.014 1984.4 20.181 0.032 0.83 8.13 0.87 0.79 A"""
rows=[l.split() for l in T.splitlines()]
YR=365.25
def m2(f,M1): return brentq(lambda m: m**3/(M1+m)**2-f, 1e-3, 1e4)
print("P1: Kepler M2 from (a0/plx)^3/P^2 with median M1")
ok=0; n=0; prec_ok=True; out=[]
for r in rows:
    nm,plx,sp,P,a0,sa,M1,M2,up,lo,ty=r[0],*map(float,r[1:10]),r[10]
    if ty=='S': continue
    n+=1
    f=(a0/plx)**3/(P/YR)**2; M=m2(f,M1)
    rel=(M-M2)/M2; sig=up if M>M2 else lo
    tol=max(0.05*M2, sig); good=abs(M-M2)<=tol; ok+=good
    precise = sp/plx<0.03 and sa/a0<0.03
    if precise and abs(rel)>0.05: prec_ok=False
    out.append((nm,f,M,M2,rel,(M-M2)/sig,precise,good))
    print(f"{nm:5s} {ty:4s} f={f:7.3f} M2mine={M:6.2f} table={M2:6.2f} rel={rel*100:+6.2f}% ({(M-M2)/sig:+.2f}sig) precise={precise} {'OK' if good else 'OUT'}")
print(f"P1 within tol: {ok}/{n}; all precise within 5%: {prec_ok}")
pr=[abs(o[4]) for o in out if o[6]]; print(f"precise subset N={len(pr)} max|rel|={max(pr)*100:.2f}% median={np.median(pr)*100:.2f}%")
# BH4 note: what would a0 imply
r=[x for x in rows if x[0]=='BH4'][0]; f=(0.071/1.327)**3/(1.877802/YR)**2; print(f"BH4 (S, excluded): f from a0 = {f:.3f}, M2 = {m2(f,1.12):.2f} vs table 8.89")
print("\nP2: distances")
d=np.array([1000/float(r[1]) for r in rows]); names=[r[0] for r in rows]
near=[(names[i],round(d[i])) for i in np.argsort(d) if d[i]<600]; print("d<600pc:",near, "count",len(near))
print(f"nearest {names[np.argmin(d)]} {d.min():.1f} pc = {d.min()*3.26156:.0f} ly (+/- {d.min()*0.114/5.019:.1f} pc)")
print(f"median d = {np.median(d):.0f} pc; N in 1-2 kpc = {np.sum((d>=1000)&(d<=2000))}; farthest {names[np.argmax(d)]} {d.max():.0f} pc")
print("\nP3: periods")
P=np.array([float(r[3]) for r in rows])
print("short (<250 d):", [(names[i],P[i]) for i in range(26) if P[i]<250], "N=",np.sum(P<250))
print("long (>500 d) N=",np.sum(P>500), " range", P[P>500].min(), P[P>500].max())
print("long outside [540,3300]:", [(names[i],P[i]) for i in range(26) if P[i]>500 and not 540<=P[i]<=3300])
print("long outside [600,3000] literal:", [(names[i],P[i]) for i in range(26) if P[i]>500 and not 600<=P[i]<=3000])
print("\nP4: selection")
M1=np.array([float(r[6]) for r in rows]); M2=np.array([float(r[7]) for r in rows]); lo=np.array([float(r[9]) for r in rows])
print("all M2>5:",bool(np.all(M2>5)),"all M2>2M1:",bool(np.all(M2>2*M1)), "min M2/M1:",round((M2/M1).min(),2),names[np.argmin(M2/M1)])
print("M2>20:",[(names[i],M2[i]) for i in range(26) if M2[i]>20])
print("\nP6: min(M2 - sigma_lo) =", round((M2-lo).min(),2), names[np.argmin(M2-lo)])
print("\nP5: Sect.5 arithmetic")
a=13*(1/2.5)**2; print(f"(a) 13*(1/2.5)^2 = {a:.2f}")
for Nst in (1e7,1e8): print(f"(b) 2/{Nst:.0e} = {2/Nst:.1e} per star -> x1e11 = {2/Nst*1e11:.1e}")
print(f"(c) max chain incl. short-period doubling = {2*2/1e7*1e11:.1e} vs abstract 1e5")
Ns=4e5*(1/0.1)**3; print(f"(d) uniform sphere stars within 1 kpc = {Ns:.1e}; rate {2/Ns:.1e}; N_long {2/Ns*1e11:.0f}")
