import math
GM=4.925490947e-6*1.8348e10; hb=6.582119569e-16; chi=0.381
k=GM/hb  # alpha = k*mu
oh=chi/(2*(1+math.sqrt(1-chi*chi)))
for m,claim in [(1,7.2e-22),(2,1.44e-21)]:
    # exact leading-order inversion of chi_sat=4 m a/(m^2+4a^2): a_max = m*(1-sqrt(1-chi^2))/(2 chi)
    a=m*(1-math.sqrt(1-chi*chi))/(2*chi); mu=a/k
    print(f"m={m}: alpha_max={a:.4f} (m*M*Omega_H={m*oh:.4f}) mu_max={mu:.3e} eV claim={claim:.2e} dev={100*(mu/claim-1):+.1f}% ->", "PASS" if abs(mu/claim-1)<0.05 else "FAIL")
a_lo=k*2.3e-22
print(f"lower edge 2.3e-22 eV -> alpha={a_lo:.4f} ->", "PASS" if abs(a_lo-0.03)<=0.005 else "FAIL")
