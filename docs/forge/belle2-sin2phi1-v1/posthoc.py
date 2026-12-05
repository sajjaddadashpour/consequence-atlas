"""Post-hoc (not locked): mode consistency in Table II; Belle-vs-Belle II with PDG-like scale factor."""
import numpy as np
from scipy import stats
modes={'J/psiKS':(0.755,0.028,0.009),'J/psiKL':(0.643,0.047,0.029),'psi2SKS':(0.812,0.074,0.019)}
w=np.array([1/s**2 for _,s,_ in modes.values()]); x=np.array([v for v,_,_ in modes.values()])
m=(w*x).sum()/w.sum(); chi2=((x-m)**2*w).sum()
print(f"stat-only chi2 = {chi2:.3f} / 2 dof, p = {stats.chi2.sf(chi2,2):.4f}")
w2=np.array([1/(s**2+y**2) for _,s,y in modes.values()]); m2=(w2*x).sum()/w2.sum(); chi2b=((x-m2)**2*w2).sum()
print(f"stat+syst chi2 = {chi2b:.3f} / 2 dof, p = {stats.chi2.sf(chi2b,2):.4f}")
a,b=modes['J/psiKS'],modes['J/psiKL']
print(f"KS vs KL: diff {a[0]-b[0]:+.3f}, {abs(a[0]-b[0])/np.hypot(np.hypot(a[1],a[2]),np.hypot(b[1],b[2])):.2f} sigma (stat+syst)")
# 4-experiment WA chi2 and PDG scale factor
ex={'BaBar':(0.687,np.hypot(0.028,0.012)),'Belle':(0.667,np.hypot(0.023,0.012)),'BelleII':(0.735,np.hypot(0.023,0.011)),'LHCb12':(0.724,0.014)}
w=np.array([1/s**2 for _,s in ex.values()]); x=np.array([v for v,_ in ex.values()])
m=(w*x).sum()/w.sum(); chi2=((x-m)**2*w).sum(); S=max(1,np.sqrt(chi2/3))
print(f"WA {m:.4f} +- {1/np.sqrt(w.sum()):.4f}; chi2 {chi2:.2f}/3, p {stats.chi2.sf(chi2,3):.3f}, PDG scale S {S:.2f} -> +- {S/np.sqrt(w.sum()):.4f}")
