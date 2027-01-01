# Post-lock diagnostic, written after seeing output.txt. Does not change locked scores.
import numpy as np
from scipy.integrate import solve_ivp

K=1e3/(3.0856775814913673e22)*3.15576e16
H0=68.49*K; Om=.2977; OL=1-Om
def time(a): return np.arcsinh(np.sqrt(OL/Om)*a**1.5)/(1.5*H0*np.sqrt(OL))

for Ni in [-10.,-5.,-3.,-1.]:
  for f in [.1,1.]:
    G=3.05/f*K
    ai=np.exp(Ni); ti=time(ai)
    Xi=f*np.exp(-G*ti); rho_i=Xi/ai**3
    def fun(N,y):
        X,Y,W=y; a=np.exp(N); H=H0*np.sqrt(Om/a**3+OL)
        return [-G*X/H,G*X*a/H,-(3*X/a**3+4*Y/a**4)]
    s=solve_ivp(fun,[Ni,0],[Xi,0.,0.],rtol=1e-11,atol=1e-13,method="DOP853")
    X,Y,W=s.y[:,-1]
    err=X+Y-rho_i-W
    print(f"start N={Ni}, f={f}: rho_initial={rho_i:.6g}, final={X+Y:.6f}, Y={Y:.6f}, balance error={err:.3e}, error/(rho_initial+abs(W))={abs(err)/(abs(rho_i)+abs(W)):.3e}, error/final={err/(X+Y):.3e}")
