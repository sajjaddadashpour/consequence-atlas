
import numpy as np
from scipy.optimize import brentq, minimize_scalar
L = 16*np.pi**2
E = np.exp
def G(h, lam, sp, mu=1.0):
    s = lam*h*h
    for n,g,M2,d in sp:
        m2 = M2+g*h*h
        s += n*g*m2*(np.log(m2/mu**2)-d+0.5)/L
    return s
def G0(lam, sp, mu=1.0):
    return sum(n*g*M2*(np.log(M2/mu**2)-d+0.5)/L for n,g,M2,d in sp if M2>0)
def exact(lam, sp, mu=1.0):
    hs = np.logspace(-4,4,40001)
    Gv = np.array([G(h,lam,sp,mu) for h in hs])
    i = int(np.argmax(Gv))
    if i in (0,len(hs)-1): return None
    r = minimize_scalar(lambda x: -G(E(x),lam,sp,mu), bracket=(np.log(hs[i-1]),np.log(hs[i]),np.log(hs[i+1])), tol=1e-14)
    hm = E(r.x)
    return hm, 2*(G(hm,lam,sp,mu)-G0(lam,sp,mu))
def paper(lam, sp, mu=1.0, hguess=None):
    f = lambda h: L*lam + sum(n*g*g*(np.log((M2+g*h*h)/mu**2)-d+1.5) for n,g,M2,d in sp)
    hm = brentq(f, hguess*0.3, hguess*3, xtol=1e-15, rtol=1e-14)
    S = sum(n*g*g for n,g,M2,d in sp)
    F = -2*hm*hm*S/L + sum(2*n*M2*g*np.log1p(g*hm*hm/M2)/L for n,g,M2,d in sp if M2>0)
    return hm, F
out=[]
def P(s): print(s); out.append(s)
rng = np.random.default_rng(20270102)
P("== P1: Eq35+37 vs direct numerics (random spectra)")
worst=0; ntest=0
while ntest<6:
    sp=[(-12, rng.uniform(.2,.5), 0.0, 1.5),(6, rng.uniform(.05,.15),0.0,5/6),
        (-4, rng.uniform(1,4), rng.uniform(0,.3)**2, 1.5)]
    if ntest>=3: sp.append((1, rng.uniform(.1,.5), rng.uniform(.05,.5)**2, 1.5))
    lam = rng.uniform(-.05,.1)
    ex = exact(lam, sp)
    if ex is None or ex[1]<=0: continue
    hp,Fp = paper(lam, sp, hguess=ex[0])
    rel = abs(Fp-ex[1])/abs(ex[1]); relh=abs(hp-ex[0])/ex[0]; worst=max(worst,rel)
    P(f"  spec{ntest} lam={lam:+.4f} nsp={len(sp)} h_max exact={ex[0]:.6g} paper={hp:.6g} (rel {relh:.1e}) m2crit exact={ex[1]:.6g} F_max={Fp:.6g} rel={rel:.2e}")
    ntest+=1
P(f"  P1 worst rel = {worst:.2e} -> {'PASS' if worst<1e-5 else 'FAIL'}")

P("== P2: conventional limit M->0")
sp=[(-12,.35,0,1.5),(6,.1,0,5/6),(3,.13,0,5/6),(-4,2.0,0,1.5)]
S=sum(n*g*g for n,g,M2,d in sp)
hI=1.0; lam=-sum(n*g*g*(np.log(g*hI**2)-d) for n,g,M2,d in sp)/L
ex=exact(lam,sp); conv=E(-1.5)*2*abs(S)/L*hI**2
r1=abs(ex[0]/hI-E(-.75))/E(-.75); r2=abs(ex[1]-conv)/conv
P(f"  h_max/h_I={ex[0]/hI:.8f} vs e^-3/4={E(-.75):.8f} rel {r1:.1e}; m2crit={ex[1]:.8g} vs conv {conv:.8g} rel {r2:.1e} -> {'PASS' if max(r1,r2)<1e-5 else 'FAIL'}")

P("== P3: C~1 approximations Eq46/47")
gs=3.0; sp0=[(-12,.2,0,1.5)]; 
def spM(M2): return sp0+[(-4,gs,M2,1.5)]
S=sum(n*g*g for n,g,_,d in spM(0)); C=(-4*gs*gs)/S
lam=-sum(n*g*g*(np.log(g)-d) for n,g,_,d in spM(0))/L  # h_I=1
M2=0.3*E(-1.5)*gs
ex=exact(lam,spM(M2))
h46=E(-1.5)-M2/gs
F47=-2*(-4)*gs*gs/L*(E(-1.5)-M2/gs*(np.log(gs/M2)-0.5))
e1=abs(h46-ex[0]**2)/ex[0]**2; e2=abs(F47-ex[1])/ex[1]
P(f"  C={C:.4f}; h_max^2 exact={ex[0]**2:.6g} Eq46={h46:.6g} rel {e1:.3f} (tol .05); F exact={ex[1]:.6g} Eq47={F47:.6g} rel {e2:.3f} (tol .10) -> {'PASS' if e1<.05 and e2<.10 else 'FAIL'}")
# also Eq44 self-consistent
h2=E(-1.5)
for _ in range(200): h2=E(-1.5)*(1+M2/(gs*h2))**(-C)
P(f"  (info) Eq44 fixed point h_max^2={h2:.6g} rel {abs(h2-ex[0]**2)/ex[0]**2:.1e}")

P("== P4: monotonic decrease with fermion M")
Msat=np.sqrt(E(-1.5)*gs); vals=[]
for M in np.linspace(0,0.99*Msat,25):
    e=exact(lam,spM(M*M if M>0 else 0.0)); vals.append(np.nan if e is None else e[1])
vals=np.array(vals); inc=np.sum(np.diff(vals)>0)
P(f"  m2crit from {vals[0]:.5g} (M=0) to {vals[-1]:.5g} (M=0.99 Msat); ratio m_crit {np.sqrt(vals[-1]/vals[0]):.3f}; increases={inc}; nan={np.isnan(vals).sum()} -> {'PASS' if inc==0 and not np.isnan(vals).any() else 'FAIL'}")

P("== P5: benchmark M=9.2 TeV, y=2.9 (frozen couplings at mu_I)")
def bench(y, yt=0.80, g2=0.62, g1=0.36, MPsi=9.2, mconv=5.0):
    sp=[(-12,yt**2/2,0,1.5),(6,g2**2/4,0,5/6),(3,(g2**2+g1**2)/4,0,5/6),(-4,y*y/2,0,1.5)]
    S=sum(n*g*g for n,g,_,d in sp)
    muI=mconv/np.sqrt(E(-1.5)*2*abs(S)/L)
    lam=-sum(n*g*g*(np.log(g)-d) for n,g,_,d in sp)/L  # h_I=mu_I
    spr=sp[:3]+[(-4,y*y/2,MPsi**2,1.5)]
    e=exact(lam,spr,mu=muI)
    e0=exact(lam,sp,mu=muI)
    return muI, (None if e is None else np.sqrt(e[1])), np.sqrt(e0[1]), MPsi**2/(E(-1.5)*y*y/2*muI**2)
for y in (2.8,2.9,3.0):
    muI,mref,mconv,sat=bench(y)
    P(f"  y={y}: mu_I={muI:.3f} TeV, conv check={mconv:.4f} TeV, M^2/(e^-1.5 gamma mu_I^2)={sat:.3f}, refined m_crit={mref if mref is None else round(mref,3)} TeV")
muI,mref,_,_=bench(2.9)
P(f"  P5 (y=2.9) refined={mref:.3f} TeV in [0.5,2.0]? -> {'PASS' if mref and .5<=mref<=2 else 'FAIL'}")
open("outputs.txt","w").write("\n".join(out)+"\n")
