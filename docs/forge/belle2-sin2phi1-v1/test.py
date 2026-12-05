"""Forge test, Belle II sin2phi1 (arXiv:2612.04684). Labels in comments. Run: python3 test.py"""
import numpy as np
q=lambda *a: float(np.sqrt(sum(x*x for x in a)))
def nsig(a,sa,b,sb): return abs(a-b)/q(sa,sb)
def iv(vals):
    w=np.array([1/s**2 for _,s in vals]); x=np.array([v for v,_ in vals])
    return float((w*x).sum()/w.sum()), float(1/np.sqrt(w.sum()))
res={}
# IMPORTED
B2=(0.735,q(0.023,0.011)); modes=[(0.755,0.028),(0.643,0.047),(0.812,0.074)]
Belle=(0.667,q(0.023,0.012)); BaBar=(0.687,q(0.028,0.012)); LHCb12=(0.724,0.014)
B2old=(0.724,q(0.035,0.009)); PDG=(0.709,0.011)
lam,A,rb,eb=0.22501,0.826,0.1591,0.3523
# P1 DERIVED
m,s=iv(modes); print(f"P1 IV modes: {m:.4f} +- {s:.4f}; total err {B2[1]:.4f}")
res['P1']=abs(m-0.735)<=0.003 and abs(s-0.023)<=0.002 and abs(B2[1]-0.0255)<=0.0005
# P2
n=nsig(*B2,*PDG); print(f"P2 BelleII vs PDG: {n:.3f} sigma"); res['P2']=0.8<=n<=1.1
# P3
n=nsig(*B2,*Belle); print(f"P3 BelleII vs Belle2012: {n:.3f} sigma (diff {B2[0]-Belle[0]:+.3f})"); res['P3']=1.6<=n<=2.1
# P4
m,s=iv([Belle,B2]); r=s/0.014; print(f"P4 Belle+BelleII IV: {m:.4f} +- {s:.4f}; ratio to LHCb 0.014: {r:.3f}")
res['P4']=s<=0.019 and 1.20<=r<=1.45
# P5
m,s=iv([BaBar,Belle,B2,LHCb12]); m2,s2=iv([BaBar,Belle,B2old,LHCb12])
print(f"P5 naive WA new: {m:.4f} +- {s:.4f}; with old BelleII: {m2:.4f} +- {s2:.4f} (PDG 0.709, diff {m2-0.709:+.4f})")
res['P5']=0.705<=m<=0.720 and 0.0085<=s<=0.0110 and abs(m2-0.709)<=0.008
# P6 DERIVED unitarity triangle apex
def s2b(r,e): return 2*e*(1-r)/((1-r)**2+e**2)
c=s2b(rb,eb); d1=(s2b(rb+1e-5,eb)-c)/1e-5; d2=(s2b(rb,eb+1e-5)-c)/1e-5
sc=q(d1*0.0094,d2*0.0072); beta=np.degrees(np.arctan2(eb,1-rb))
n=nsig(B2[0],B2[1],c,sc)
print(f"P6 CKM-fit sin2b {c:.4f} +- {sc:.4f} (beta {beta:.2f} deg; sin2beta check {np.sin(2*np.radians(beta)):.4f}); BelleII {n:.3f} sigma")
res['P6']=abs(c-0.713)<=0.004 and n<=1.0
# P7 DERIVED exact standard parametrization
s12=lam; s23=A*lam**2; z=rb+1j*eb
s13e=A*lam**3*z*np.sqrt(1-A**2*lam**4)/(np.sqrt(1-lam**2)*(1-A**2*lam**4*z))
s13=abs(s13e); delta=np.angle(s13e)
c12,c23,c13=[np.sqrt(1-x*x) for x in (s12,s23,s13)]
J=c12*c23*c13**2*s12*s23*s13*np.sin(delta)
# full matrix check of J = Im(Vus Vcb Vub* Vcs*)
e=np.exp(1j*delta)
V=np.array([[c12*c13,s12*c13,s13/e],
 [-s12*c23-c12*s23*s13*e, c12*c23-s12*s23*s13*e, s23*c13],
 [s12*s23-c12*c23*s13*e, -c12*s23-s12*c23*s13*e, c23*c13]])
Jm=np.imag(V[0,1]*V[1,2]*np.conj(V[0,2])*np.conj(V[1,1]))
unit=np.abs(V@V.conj().T-np.eye(3)).max()
print(f"P7 J = {J:.4e} (matrix Im {Jm:.4e}); delta = {np.degrees(delta):.2f} deg; |Vub| {abs(V[0,2]):.5f} |Vcb| {abs(V[1,2]):.5f} |Vtd| {abs(V[2,0]):.5f}; unitarity err {unit:.1e}")
res['P7']=abs(J-3.12e-5)<=0.05e-5
# beta from matrix
bm=np.degrees(np.angle(-V[1,0]*np.conj(V[1,2])/(V[2,0]*np.conj(V[2,2]))))
print(f"     beta from matrix {bm:.3f} deg, sin2beta {np.sin(2*np.radians(bm)):.4f}")
# P8 IMPORTED formula, ASSUMED masses
mt,mb,mc,ms,md,mu=172.57,4.183,1.2730,0.0935,0.00470,0.00216
D=(mt**2-mc**2)*(mt**2-mu**2)*(mc**2-mu**2)*(mb**2-ms**2)*(mb**2-md**2)*(ms**2-md**2)
for T in (100.,160.):
    dcp=J*D/T**12; print(f"P8 T={T:.0f} GeV: J*D = {J*D:.3e} GeV^12, delta_CP = {dcp:.3e}, eta_B/delta_CP = {6.1e-10/dcp:.2e}")
    if T==100.: res['P8']=1e-20<=dcp<=3e-19 and 6.1e-10/dcp>=1e8
# MS-bar mt(mt)=162.5 variant
D2=D*((162.5**2-mc**2)*(162.5**2-mu**2))/((mt**2-mc**2)*(mt**2-mu**2))
print(f"     variant mt(mt)=162.5: delta_CP(100) = {J*D2/1e24:.3e}")
# P9
sc9=0.035*np.sqrt(362/493); print(f"P9 scaled stat {sc9:.4f}; observed 0.028"); res['P9']=0.026<=0.028<=0.031
# P10
sC=q(0.016,0.012); print(f"P10 |C|/sigma = {0.004/sC:.3f}"); res['P10']=0.004/sC<1
print("\nSUMMARY:",{k:('SURVIVED' if v else 'KILLED') for k,v in res.items()})
