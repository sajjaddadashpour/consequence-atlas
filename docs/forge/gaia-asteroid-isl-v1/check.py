GM=1.32712440018e20; AU=1.495978707e11; a0=1.2e-10; aP=8.74e-10
Dobs=-0.22e-10; sig=3.69e-10
gN=lambda r: GM/(r*AU)**2
g27=gN(2.7); f95=3.12e-13/g27; ref=1.96*sig
print(f"g_N(2.7AU)={g27:.4e} m/s^2; f95={f95:.3e}; 1.96*sigma={ref:.3e}; ratio={f95/ref:.3f}")
print("P1", "PASS" if 0.2<=f95/ref<=5 else "FAIL")
geo=2.7**2-(2.3**2+3.1**2)/2
DA=lambda A: A*AU**2/GM*geo
D2=DA(a0); n2=abs(D2-Dobs)/sig
print(f"geom factor={geo:.3f}; D_a0={D2:.3e}; nsigma={n2:.2f}")
print("P2", "PASS" if (n2>5 and D2<0) else "FAIL")
f=lambda r: (a0**2/(2*gN(r)))/gN(r)
D3=f(2.7)-(f(2.3)+f(3.1))/2; n3=abs(D3)/sig
print(f"D_std={D3:.3e}; nsigma={n3:.2e}")
print("P3", "PASS" if n3<1 else "FAIL")
D4=DA(aP); n4=abs(D4-Dobs)/sig
print(f"D_Pioneer={D4:.3e}; nsigma={n4:.2f}")
print("P4", "PASS" if n4>5 else "FAIL")
print(f"info: a0/limit_gauss={a0/3.12e-13:.0f}")
