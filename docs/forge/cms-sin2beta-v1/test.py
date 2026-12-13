import math
q = lambda *a: math.sqrt(sum(x*x for x in a))
out=[]; res={}
def rec(k, ok, txt):
    res[k] = 'SURVIVED' if ok else 'KILLED'; out.append(f"{k}: {txt} -> {res[k]}")

# IMPORTED CMS values
S, Sst, Ssy = 0.711, 0.013, 0.009
C, Cst, Csy = 0.011, 0.011, 0.006
Ss, Ssst, Sssy = -0.06, 0.19, 0.01
sS = q(Sst, Ssy); sC = q(Cst, Csy); sSs = q(Ssst, Sssy)
rec('P1', abs(sS-0.0158)<=0.0003 and abs(sC-0.0125)<=0.0003, f"S_B0 total {sS:.5f} (lock 0.0158); C_B0 total {sC:.5f} (lock 0.0125)")

t4 = [0.001,0.005,0.005,0.001,0.006]
t4b = t4 + [0.001]*3
qa, qb = q(*t4), q(*t4b)
rec('P2', abs(qa-0.009)<=0.001, f"Table 4 syst quadrature {qa:.5f}; with <1e-3 entries = 0.001: {qb:.5f} (quoted total 0.009)")

r_lhcb = sS/0.014
rec('P3', sS<0.029 and sS<0.0195 and 1.0<=r_lhcb<=1.25, f"sigma CMS {sS:.4f} vs UTfit 0.029, CKMfitter sym 0.0195; ratio to LHCb 0.014 = {r_lhcb:.3f}")

n_hflav = abs(S-0.712)/q(sS,0.011)
n_pdg = abs(S-0.709)/q(sS,0.011)
rec('P4', n_hflav<0.3 and n_pdg<0.4, f"CMS vs HFLAV 0.712+-0.011: {n_hflav:.3f} sigma; vs PDG2024 WA 0.709+-0.011: {n_pdg:.3f} sigma")

n_lhcb = abs(S-0.726)/q(sS,0.014)
b2 = 0.735; sb2 = q(0.023,0.011)
n_b2 = abs(S-b2)/q(sS,sb2)
rec('P5', n_lhcb<1.0 and n_b2<1.0, f"CMS vs LHCb 0.726+-0.014: {n_lhcb:.3f} sigma; CMS vs Belle II 2026 0.735+-{sb2:.4f}: {n_b2:.3f} sigma")

n_ut = abs(S-0.768)/q(sS,0.029)
n_ckm = abs(S-0.757)/q(sS,0.027)
rec('P6', 1.4<=n_ut<=2.1 and 1.2<=n_ckm<=1.9 and S<0.768 and S<0.757, f"CMS vs UTfit 0.768+-0.029: {n_ut:.3f} sigma; vs CKMfitter 0.757 (+0.012 -0.027, lower used): {n_ckm:.3f} sigma; CMS below both: {S<0.757}")

ratio = 0.41/sSs
rec('P7', 1.8<=ratio<=2.4, f"B0s S: previous 0.41 / CMS total {sSs:.4f} = {ratio:.3f}")

n_c0 = abs(C)/sC
n_ssm = abs(Ss-(-0.04))/sSs
rec('P8', n_c0<1.5 and n_ssm<0.5, f"C_B0 vs 0: {n_c0:.3f} sigma; S_B0s -0.06 vs tree SM -0.04: {n_ssm:.3f} sigma")

data = {'BaBar2009': (0.687, q(0.028,0.012)), 'Belle2012': (0.667, q(0.023,0.012)),
        'BelleII2026': (b2, sb2), 'LHCb_Run1&2': (0.724, 0.014), 'CMS2026': (S, sS)}
def iv(d):
    w = {k: 1/v[1]**2 for k,v in d.items()}
    W = sum(w.values()); m = sum(w[k]*d[k][0] for k in d)/W
    chi2 = sum(w[k]*(d[k][0]-m)**2 for k in d)
    return m, 1/math.sqrt(W), chi2, len(d)-1
m4, s4, c4, d4 = iv({k:v for k,v in data.items() if k!='CMS2026'})
m5, s5, c5, d5 = iv(data)
rec('P9', 0.708<=m5<=0.718 and 0.0080<=s5<=0.0100 and s5<0.0104,
    f"IV without CMS {m4:.4f} +- {s4:.4f} (chi2 {c4:.2f}/{d4}); with CMS {m5:.4f} +- {s5:.4f} (chi2 {c5:.2f}/{d5})")

a_ut = abs(m5-0.768)/q(s5,0.029)
a_ckm = abs(m5-0.757)/q(s5,0.0195)
rec('P10', a_ut<2.5 and a_ckm<2.5, f"updated average vs UTfit: {a_ut:.3f} sigma; vs CKMfitter sym: {a_ckm:.3f} sigma")

out.append("")
out.append("Inputs: " + "; ".join(f"{k} {v[0]} +- {v[1]:.4f}" for k,v in data.items()))
out.append(f"SUMMARY: {res}")
print("\n".join(out))
