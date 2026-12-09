"""ATLAS H->mumu (arXiv:2612.11444v1) locked checks P1-P8. Run after LOCK 8b7436e."""
import math
from scipy.stats import norm

def ok(c): return "SURVIVED" if c else "KILLED"

# P1 background-only probability
Z = 4.3
p1 = norm.sf(Z); p2 = 2*norm.sf(Z); quoted = 1.8e-5
r2 = p2/quoted; r1 = quoted/p1
c1 = abs(r2-1) <= 0.10 and r1 > 1.8
print(f"P1 one-sided tail(4.3) = {p1:.4e}; two-sided = {p2:.4e}; quoted = {quoted:.1e}")
print(f"   two-sided/quoted = {r2:.4f} (tol +-10%); quoted/one-sided = {r1:.3f} (>1.8?)  -> {ok(c1)}")

# P2 branching-ratio translation
mu_c = 1.45; bsm = 0.0217; bobs = 0.031
b = mu_c*bsm
c2 = abs(b-bobs) <= 0.0015
print(f"P2 1.45 x 0.0217% = {b:.5f}%  vs quoted 0.031%  diff {b-bobs:+.5f}  -> {ok(c2)}")

# P3 IV combination
m2, s2 = 1.21, (0.63+0.61)/2
m3, s3 = 1.57, (0.45+0.43)/2
w2, w3 = 1/s2**2, 1/s3**2
mc = (m2*w2 + m3*w3)/(w2+w3); sc = 1/math.sqrt(w2+w3)
c3 = abs(mc-1.45) <= 0.05 and abs(sc-0.36) <= 0.04
print(f"P3 Run2 {m2} +-{s2:.3f}; Run3 {m3} +-{s3:.3f}; IV -> mu = {mc:.4f}, sigma = {sc:.4f}  (paper 1.45 +0.37 -0.35)  -> {ok(c3)}")
# sensitivity to correlated systematics: add common syst in quadrature-correlated way (worst case rho on syst parts)
# syst Run2 +0.17-0.12 -> ~0.145; Run3 +0.22-0.17 -> ~0.195 (Fig4)
sy2, sy3 = (0.17+0.12)/2, (0.22+0.17)/2
for rho in (0.0, 0.5, 1.0):
    # variance of weighted mean with covariance rho*sy2*sy3
    W = w2+w3
    var = (w2**2*s2**2 + w3**2*s3**2 + 2*w2*w3*rho*sy2*sy3)/W**2
    print(f"   (diag) correlated-syst rho={rho}: sigma_comb = {math.sqrt(var):.4f}")

# P4 quadrature stat+syst
q_cp = math.sqrt(0.33**2+0.15**2); q_cm = math.sqrt(0.33**2+0.12**2)
q_3p = math.sqrt(0.40**2+0.22**2); q_3m = math.sqrt(0.39**2+0.17**2)
c4 = all([abs(q_cp-0.37)<=0.02, abs(q_cm-0.35)<=0.02, abs(q_3p-0.45)<=0.02, abs(q_3m-0.43)<=0.02])
print(f"P4 comb: +{q_cp:.4f} vs +0.37; -{q_cm:.4f} vs -0.35 | Run3: +{q_3p:.4f} vs +0.45; -{q_3m:.4f} vs -0.43  -> {ok(c4)}")

# P5 SM compatibility p-values (two-sided)
pc = 2*norm.sf((1.45-1)/0.36); p3 = 2*norm.sf((1.57-1)/0.44)
c5 = abs(pc-0.20) <= 0.03 and abs(p3-0.18) <= 0.03
print(f"P5 SM p-value comb (1.45-1)/0.36 = {(1.45-1)/0.36:.3f} sigma -> {pc:.4f} vs 20%; Run3 (1.57-1)/0.44 = {(1.57-1)/0.44:.3f} sigma -> {p3:.4f} vs 18%  -> {ok(c5)}")

# P6 significance bookkeeping
zc_obs = 1.45/0.35; z3_obs = 1.57/0.43
zc_exp = 1/0.36; z3_exp = 1/0.44
c6 = all([abs(zc_obs-4.3)<=0.3, abs(z3_obs-3.8)<=0.3, abs(zc_exp-3.0)<=0.4, abs(z3_exp-2.5)<=0.4])
print(f"P6 obs: comb 1.45/0.35 = {zc_obs:.3f} vs 4.3; Run3 1.57/0.43 = {z3_obs:.3f} vs 3.8")
print(f"   exp: comb 1/0.36 = {zc_exp:.3f} vs 3.0; Run3 1/0.44 = {z3_exp:.3f} vs 2.5  -> {ok(c6)}")
# diagnostic (not locked): expected Z ~ mu_hat / sigma of observed significance?
print(f"   (diag) obs/exp ratio paper: comb {4.3/3.0:.3f}, Run3 {3.8/2.5:.3f}; mu_hat: comb 1.45, Run3 1.57")

# P7 coupling modifier
k = math.sqrt(1.45); sk = 0.36/(2*k)
nsig = abs(k-1)/sk
# asymmetric: kappa errors from mu +0.37 -0.35
kp = math.sqrt(1.45+0.37)-k; km = k-math.sqrt(1.45-0.35)
c7 = nsig < 2
print(f"P7 kappa_mu = sqrt(1.45) = {k:.4f} (+{kp:.4f} -{km:.4f}); |k-1|/sigma = {nsig:.3f} (<2?)  -> {ok(c7)}")

# P8 luminosity scaling
lr = math.sqrt(307/140); er = s2/s3
c8 = 1.26 <= er <= 1.70
print(f"P8 sqrt(307/140) = {lr:.4f}; error ratio Run2/Run3 = {s2:.3f}/{s3:.3f} = {er:.4f}; ratio-of-ratios {er/lr:.4f}  -> {ok(c8)}")

# Post-hoc diagnostics (not locked)
print("POST-HOC (not locked):")
# stat-only scaling
st2 = 0.60; st3 = (0.40+0.39)/2
print(f"   stat-only error ratio Run2/Run3 = {st2}/{st3:.3f} = {st2/st3:.4f} vs sqrt-lumi {lr:.4f}")
# production-mode groups Run 3: IV of ttH, VH, VBF, ggF
modes = {"ttH": (2.34,(2.27+2.02)/2), "VH": (4.51,(2.39+2.27)/2), "VBF": (0.60,(0.70+0.66)/2), "ggF": (1.85,(0.56+0.54)/2)}
W = sum(1/s**2 for _, s in modes.values()); M = sum(m/s**2 for m, s in modes.values())/W
print(f"   Run3 production-mode IV combination = {M:.3f} +- {1/math.sqrt(W):.3f} vs Run3 combined 1.57 +- 0.44 (modes may overlap/correlate; diagnostic only)")
# chi2 compatibility of modes with their common value
chi2 = sum((m-M)**2/s**2 for m, s in modes.values())
from scipy.stats import chi2 as chi2d
print(f"   mode compatibility chi2 = {chi2:.2f} / 3 dof, p = {chi2d.sf(chi2,3):.3f} (paper: 26% for four groups)")
