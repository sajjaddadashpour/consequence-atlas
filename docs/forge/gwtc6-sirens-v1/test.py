import numpy as np
from math import sqrt
def red(a,b): return 100*(1-a/b)
W=lambda u,l:u+l
print("P1 width Default",W(13.0,11.4),"Transition",W(9.6,8.8),"reduction %.2f%%"%red(W(9.6,8.8),W(13.0,11.4)))
print("P2 baseline",W(12.2,12.1),"reduction %.2f%%"%red(W(9.6,8.8),W(12.2,12.1)))
print("  alt 90%% widths: vs Default %.2f%%, vs baseline %.2f%%"%(red(14.4+15.8,18.3+21.2),red(14.4+15.8,19.4+21.1)))
print("  alt fractional (W/median): vs Default %.2f%%, vs baseline %.2f%%"%(red(18.4/65.0,24.4/70.7),red(18.4/65.0,24.3/68.7)))
t_pl=(71.9-67.4)/sqrt(6.3**2+0.5**2); t_sh=(73.04-71.9)/sqrt(8.8**2+1.04**2)
print("P3 Planck %.3f sigma, SH0ES %.3f sigma"%(t_pl,t_sh))
print("P4 Xi0 CI",1.1-0.3,1.1+0.4,"c_M CI",0.7-1.3,0.7+1.4)
exp=red(sqrt(242),sqrt(303)); print("P5 sqrtN expected reduction %.2f%% vs observed 8.5%%"%exp)
print("   implied GWTC-5 width %.2f"%(15.1/(1-0.085)))
x=np.linspace(0,200,400001)
def sn(x,m,u,l): return np.where(x>=m,np.exp(-0.5*((x-m)/u)**2),np.exp(-0.5*((x-m)/l)**2))
def summ(p):
  c=np.cumsum(p); c/=c[-1]; q=lambda f:x[np.searchsorted(c,f)]
  return q(0.5),q(0.5)-q(0.1585),q(0.8415)-q(0.5)
for name,p in [("bright alone",sn(x,70.0,12.0,8.0)),("dark alone",sn(x,71.0,11.6,11.0)),("product",sn(x,70.0,12.0,8.0)*sn(x,71.0,11.6,11.0))]:
  m,lo,hi=summ(p); print("P6 %-12s median %.2f -%.2f +%.2f width %.2f"%(name,m,lo,hi,lo+hi))
m,lo,hi=summ(sn(x,70.0,12.0,8.0)*sn(x,68.7,12.2,12.1)); print("P6b bright x spectral median %.2f -%.2f +%.2f (paper Spectral+Bright 71.0 -6.4 +9.3)"%(m,lo,hi))
sig_now=(8.8+6.3)/2; target=(73.04-67.4)/3
print("P7 sigma now %.2f, target %.2f, N needed %.0f"%(sig_now,target,303*(sig_now/target)**2))
