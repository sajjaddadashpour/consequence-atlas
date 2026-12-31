import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import norm

K = 1e3 / (3.0856775814913673e22) * 3.15576e16  # (km/s/Mpc) -> 1/Gyr
res = {}
def rel(a,b): return abs(a-b)/abs(b)
def report(name, ok):
    res[name] = bool(ok)
    print(f"{name}: {'PASS' if ok else 'FAIL'}")

print(f"conversion K = {K:.8e} Gyr^-1 per km/s/Mpc; reciprocal = {1/K:.3f}")
ok = rel(1.022e-3,K) < .002 and rel(977.8,1/K)<.002
print("P1 conversion")
for g,t in [(3.05,321),(26.7,36.7),(24.9,39),(90.4,11)]:
    calc=1/(g*K); e=rel(calc,t); ok &= e<.02
    print(f"  Table 3: Gamma={g} -> tau={calc:.3f} Gyr vs {t}; rel={e:.4%}")
g=3.05*1.022
print(f"  Table 6 present rate={g:.4f}e-3 vs 3.12; rel={rel(g,3.12):.4%}")
ok &= rel(g,3.12)<.02
for gg,t in [(6.25,160),(5.90,170),(4.01,249),(3.72,269),(3.12,321),(3.72e-3*0+5.9,170)]:
    calc=1000/gg; e=rel(calc,t); ok &= e<.02
    print(f"  Table 6: Gamma={gg}e-3 -> tau={calc:.3f} Gyr vs {t}; rel={e:.4%}")
report("P1",ok)

new=3.05*1.022e-3
inc=3.72e-3/new-1
red=1-new/3.72e-3
print(f"P2 lifetime lower-bound increase={inc:.4%}; decay-rate upper-bound reduction={red:.4%}")
report("P2",abs(inc-.19)<=.015)

ok=True
sig=np.array([4.25,4.23,4.24])
for f,s,printed,tp in [(0.25,4.25,16.7,140),(0.5,4.23,8.5,141),(1,4.24,4.24,140)]:
    calc=s/f; e=rel(calc,printed)
    q=norm.ppf(.95)*s
    tau=1/(q*K)
    print(f"P3 f={f}: sigma(Gamma)={calc:.4f} vs {printed} (rel {e:.4%}); 95% half-normal rate={q:.4f}, tau={tau:.3f} Gyr vs {tp} (rel {rel(tau,tp):.4%})")
    ok &= e<.01 and rel(tau,tp)<.03
spread=(sig.max()-sig.min())/sig.mean()
print(f"P3 full relative spread={spread:.4%}; max deviation from mean={np.max(np.abs(sig-sig.mean()))/sig.mean():.4%}")
ok &= spread<=.005
# diagnostics for ratios
print("P3 diagnostic: 4.2/.25 =",4.2/0.25,"; 4.17/.25 =",4.175/0.25)
print(f"P3 diagnostic: 95% forecast / present 95% limit = {norm.ppf(.95)*4.24/3.05:.4f}")
report("P3",ok)

print("P4 stated prior [0,30]; Table 3 Gamma_dcdm limits: baseline 24.9, no CMB 90.4")
report("P4",all(0<=v<=30 for v in [24.9,90.4]))

H0=68.49*K; Om=.2977; OL=1-Om
t0=np.arcsinh(np.sqrt(OL/Om))/(1.5*H0*np.sqrt(OL))
print(f"toy age t0={t0:.5f} Gyr")
def eta(a):
    return np.arcsinh(np.sqrt(OL/Om)*a**1.5)/(1.5*H0*np.sqrt(OL))

ok=True
for f in [0,1,.25]:
    frac=1.0 if f==0 else (1-f+f*np.exp(-(3.05/f)*K*t0))
    val=(.022482+.1183*frac)/.6849**2
    e=rel(val,Om); ok &= e<.03
    print(f"P5 f={f}: surviving CDM fraction={frac:.6f}, Omega_matter={val:.6f} vs 0.2977; rel={e:.4%}")
report("P5",ok)

def run(geff,f):
    G=geff/f*K
    Ni=-10.; ai=np.exp(Ni); ti=eta(ai)
    # normalized initial total CDM comoving density = 1 at t=0
    Xi=f*np.exp(-G*ti)
    rho_i=Xi/ai**3
    def fun(N,y):
        X,Y,W=y
        a=np.exp(N)
        H=H0*np.sqrt(Om/a**3+OL)
        rd=X/a**3; rr=Y/a**4
        return [-G*X/H,G*X*a/H,-(3*rd+4*rr)]
    sol=solve_ivp(fun,[Ni,0],[Xi,0,0],rtol=1e-11,atol=1e-13,method="DOP853")
    assert sol.success
    X,Y,W=sol.y[:,-1]
    lost=f*(1-np.exp(-G*t0))
    ana=f*np.exp(-G*t0)
    return dict(lost=lost,dr=Y,numerr=rel(X,ana),
                balance=abs((X+Y)-(rho_i+W))/abs(rho_i),
                balance_final=abs((X+Y)-(rho_i+W)))

ok5=True; ok6a=True; ok6c=True
data={}
for geff in [3.05,20.]:
  data[geff]={}
  for f in [.1,.25,.5,1.]:
    d=run(geff,f); data[geff][f]=d
    lin=geff*K*t0
    print(f"P6 Gamma_eff={geff}, f={f}: lost={d['lost']:.6f}, linear={lin:.6f}, rel diff={rel(d['lost'],lin):.4%}, rho_dr(0)={d['dr']:.6f}, analytic num err={d['numerr']:.2e}, energy balance abs={d['balance_final']:.3e}, rel initial={d['balance']:.3e}")
    ok6c &= d['numerr']<1e-6 and d['balance']<1e-6
    if geff==3.05: ok6a &= rel(d['lost'],lin)<.03

def sep(geff):
    a=data[geff][.1]['dr']; b=data[geff][1.]['dr']
    return abs(a-b)/b
s1,s2=sep(3.05),sep(20.)
print(f"P6 dark-radiation separation f=0.1 vs 1: at 3.05 = {s1:.4%}; at 20 = {s2:.4%}; ratio={s2/s1:.4f}")
ok6a &= s1<.05
report("P6a",ok6a); report("P6b",s2/s1>=3); report("P6c",ok6c)

def toy(L,gamma_max=30.):
    n=1200
    f=(np.arange(n)+.5)/n
    # exact integration over flat Gamma for each f
    mf=np.minimum(1.,L/(f*gamma_max))
    # exact integration over flat f for each Gamma
    g=(np.arange(n)+.5)/n*gamma_max
    mg=np.minimum(1.,L/g)
    def quant(x,w):
        c=np.cumsum(w); c/=c[-1]
        return float(np.interp(.95,c,x))
    return quant(f,mf),quant(g,mg)

b=toy(3.05); c=toy(26.7)
print(f"P7 toy baseline: f95={b[0]:.4f} vs 0.82; Gamma95={b[1]:.4f} vs 24.9")
print(f"P7 toy no CMB: f95={c[0]:.4f} vs 0.86; Gamma95={c[1]:.4f} vs 90.4 (diagnostic only)")
report("P7",abs(b[0]-.82)<=.05 and abs(c[0]-.86)<=.05 and rel(b[1],24.9)<=.10)

# unlocked diagnostic: Kaiser multipoles
x,w=np.polynomial.legendre.leggauss(32)
beta=1.3; xi=2.0; bar=.8
xs=xi+beta/3*bar+beta*x*x*(xi-bar)
x0=.5*np.sum(w*xs)
x2=2.5*np.sum(w*xs*(3*x*x-1)/2)
x0bar=(1+beta/3)*bar
lhs=x0-x0bar; rhs=x2*(3+beta)/(2*beta)
print(f"Diagnostic Kaiser Eq.(21): lhs={lhs:.6f}, rhs={rhs:.6f}, xi0={x0:.6f}, xi2={x2:.6f}")

c2=toy(26.7,100.)
print(f"Diagnostic no-CMB toy with prior Gamma<=100: f95={c2[0]:.4f}; Gamma95={c2[1]:.4f}")
print("SUMMARY",sum(res.values()),"/",len(res),"passed")
