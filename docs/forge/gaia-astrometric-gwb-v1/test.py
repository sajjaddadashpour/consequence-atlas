"""Forge test for arXiv:2612.00258 (Contaldi & Mentasti). Predictions locked in LOCK.md (commit 6af3e4c)."""
import numpy as np
from scipy.special import sph_harm_y, spherical_jn
from scipy import integrate, stats
out=[]
def say(*a):
    s=' '.join(str(x) for x in a); print(s); out.append(s)

# ---------------- P1: own VSH simulation of Eq. (1) ----------------
N=40000
i=np.arange(N)+0.5
th=np.arccos(1-2*i/N); ph=(np.pi*(1+5**0.5)*i)%(2*np.pi)
n=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],1)
eth=np.stack([np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),-np.sin(th)],1)
eph=np.stack([-np.sin(ph),np.cos(ph),0*ph],1)
w=4*np.pi/N
def deflect(h,p):
    hnn=np.einsum('ij,ni,nj->n',h,n,n)
    hn=n@h.T
    return (n+p)*(hnn/(2*(1+n@p)))[:,None]-0.5*hn
p=np.array([0,0,1.])
ep=np.diag([1.,-1,0]); ex=np.array([[0,1.,0],[1,0,0],[0,0,0]])
LMAX=8; dth=1e-5
def spectra(dn):
    vt=np.einsum('ni,ni->n',dn,eth); vp=np.einsum('ni,ni->n',dn,eph)
    CE=[];CB=[]
    for l in range(1,LMAX+1):
        sE=sB=0
        for m in range(-l,l+1):
            Y=sph_harm_y(l,m,th,ph)
            dY=(sph_harm_y(l,m,th+dth,ph)-sph_harm_y(l,m,th-dth,ph))/(2*dth)
            gth=dY; gph=1j*m*Y/np.sin(th)          # grad Y components
            nrm=np.sqrt(l*(l+1))
            # Y^E=(gth,gph)/nrm ; Y^B = n x gradY = (-gph, gth)/nrm
            aE=w*np.sum(vt*np.conj(gth)+vp*np.conj(gph))/nrm
            aB=w*np.sum(vt*np.conj(-gph)+vp*np.conj(gth))/nrm
            sE+=abs(aE)**2; sB+=abs(aB)**2
        CE.append(sE/(2*l+1)); CB.append(sB/(2*l+1))
    return np.array(CE),np.array(CB)
res={}
for name,e in [('plus',ep),('cross',ex)]:
    dn=deflect(e,p)
    assert np.max(abs(np.einsum('ni,ni->n',dn,n)))<1e-12
    mean=np.sum(np.einsum('ni,ni->n',dn,dn))*w/(4*np.pi)
    CE,CB=spectra(dn); res[name]=(mean,CE,CB)
    say(f"P1 {name}: sky-mean|dn|^2={mean:.6f} (pred 1/6={1/6:.6f}); hh={np.sum(e*e)}")
mean=np.mean([res[k][0] for k in res]); CE=np.mean([res[k][1] for k in res],0); CB=np.mean([res[k][2] for k in res],0)
say(f"P1a pol-avg mean|dn|^2={mean:.6f}, ratio to 1/6 = {mean*6:.5f}")
D=lambda l:(l-1)*l**2*(l+1)**2*(l+2)
for l in range(1,LMAX+1):
    j=l-1
    shape=144/D(l) if l>=2 else 0
    say(f"  l={l}: CE={CE[j]:.6e} CB={CB[j]:.6e} E/B={CE[j]/CB[j] if CB[j]>0 else float('nan'):.5f} C/C2={(CE[j]+CB[j])/(CE[1]+CB[1]):.6f} pred={shape:.6f}")
say(f"P1c C1E/C2E={CE[0]/CE[1]:.2e} C1B/C2B={CB[0]/CB[1]:.2e}")
tot_sim=sum((2*l+1)*(CE[l-1]+CB[l-1]) for l in range(2,LMAX+1)); f2_sim=5*(CE[1]+CB[1])/tot_sim
ls=np.arange(2,2001); f2_an=(5/144)/np.sum((2*ls+1)/D(ls).astype(float))
say(f"P1e l=2 fraction: sim(l<=8)={f2_sim:.6f} analytic(l<=2000)={f2_an:.6f} pred 5/6={5/6:.6f}")
say(f"P1 Parseval check: sum_l(2l+1)(CE+CB)/(4pi) l<=8 = {tot_sim/(4*np.pi):.6f} vs mean {mean:.6f}")

# ---------------- P2: fitted-slope response ----------------
def R(x):
    u=np.pi*x; return 3*spherical_jn(1,u)/u
rng=np.random.default_rng(1)
t=np.linspace(-0.5,0.5,20001)   # units of T
for x in [0.25,0.5,1.0]:
    errs=[]
    for phi in rng.uniform(0,2*np.pi,20):
        eta=np.sin(2*np.pi*x*t+phi)
        slope=np.polyfit(t,eta,1)[0]
        true=2*np.pi*x*np.cos(phi)
        if abs(np.cos(phi))>0.2: errs.append(slope/true)
    say(f"P2 fT={x}: fitted R mean={np.mean(errs):.5f} spread={np.ptp(errs):.1e}; 3j1(u)/u={R(x):.5f}")
xs=np.linspace(1e-4,0.25,2000); say(f"P2 max|1-R| for fT<=1/4: {np.max(abs(1-R(xs))):.4f}")

# ---------------- P3: arithmetic chain ----------------
Mpc=3.0856775814913673e22; yr=365.25*86400; uas=np.pi/180/3600*1e-6
H0=70e3/Mpc; H0u=H0*yr/uas
say(f"P3a H0={H0:.4e} s^-1 = {H0u:.3f} uas/yr")
C2=24.2+7.0
Om_face=3*C2/(2*np.pi*H0u**2)
def hc(Om,f,Rv=1.0): return np.sqrt(3*Om/2)*H0/(np.pi*f*abs(Rv))
for lab,mon in [('30-day',30*86400),('Julian',365.25/12*86400)]:
    say(f"P3c months {lab}: fc(DR3,34mo)={1/(34*mon)*1e9:.3f} nHz, fc(DR4,66mo)={1/(66*mon)*1e9:.3f} nHz")
T=34*30*86400; fc=1/T
say(f"P3b face Omega={Om_face:.4f}; hc(fc)={hc(Om_face,fc):.3e}; rms quad={np.sqrt(5*C2/(4*np.pi)):.3f} uas/yr")
say(f"P3d hc bound (0.18)={hc(0.18,fc):.3e}  (0.178)={hc(0.178,fc):.3e}")
Ol=0.178
for f in [1e-9,1e-12]:
    say(f"P3e narrow-band hc({f:.0e} Hz)={hc(Ol,f,R(f*T)):.3e} (R={R(f*T):.5f})")
say(f"P3e at fc: R(1)={R(1):.5f}, R^-2={R(1)**-2:.3f}, Omega<{Ol/R(1)**2:.3f}")
f04=0.4e-9; h04=hc(Ol,f04,R(f04*T))
say(f"P3f hc(0.4nHz)={h04:.3e}, h0={np.sqrt(2.5)*h04:.3e}; floor h0={np.sqrt(2.5)*hc(2.4e-3,f04,R(f04*T)):.3e}")
say(f"P3g ratios face/floor={Om_face/2.4e-3:.2f} lim/floor={Ol/2.4e-3:.2f} floor hc={hc(2.4e-3,fc):.3e}")
for Om in [0.087,0.024,0.023]: say(f"P3h Omega={Om}: rms quad = {np.sqrt(5/6*Om)*H0u:.3f} uas/yr")
say(f"P3h (5C2B)^.5={np.sqrt(5*7.0):.3f} (5C2E)^.5={np.sqrt(5*24.2):.3f}")

# ---------------- P4 ----------------
Nn=1.07+1.06; q05=0.375
Cl=(C2-Nn)/q05; say(f"P4a (Cobs-N)/q05={Cl:.2f} -> Omega={3*Cl/(2*np.pi*H0u**2):.4f}; (Cobs)/q05 -> {3*C2/q05/(2*np.pi*H0u**2):.4f}; ratio to 0.178: {3*Cl/(2*np.pi*H0u**2)/0.178:.4f}")
q=stats.chi2.ppf(0.05,8.7)/8.7; say(f"P4b chi2 q05(nu=8.7)={q:.4f}; (nu=7.3)={stats.chi2.ppf(0.05,7.3)/7.3:.4f}")
say(f"P4c sqrt(2/8.7)={np.sqrt(2/8.7):.3f} sqrt(2/7.3)={np.sqrt(2/7.3):.3f} sqrt(2/5)={np.sqrt(2/5):.3f} sqrt(2/10)={np.sqrt(0.2):.3f}")
ls=np.arange(2,21); Nl=np.where(ls==2,1.065,0.92); S=1/D(ls).astype(float)
F=(2*ls+1)*(S/Nl)**2
say(f"P4d sigma(l=2)/sigma(2..20)-1 = {np.sqrt(F.sum()/F[0])-1:.4%}")

# ---------------- P5: Table II ----------------
xmin=1e-12*T
def I(nn,lo,hi):
    g=lambda lx: np.exp(nn*lx)*R(np.exp(lx))**2
    edges=np.concatenate([[np.log(lo)],np.log(np.arange(1,int(hi)+1)) if hi>1 else [],[np.log(hi)]])
    edges=np.unique(np.clip(edges,np.log(lo),np.log(hi)))
    return sum(integrate.quad(g,a,b,limit=200)[0] for a,b in zip(edges[:-1],edges[1:]))
tab={0:(8.67,0.1,0.021),2/3:(1.032,1.4,0.17),1:(0.600,2.7,0.30),1.8:(0.263,8.0,0.68),2.4:(0.182,15.8,0.98),3:(0.152,30.0,1.2)}
for nn,(Ip,shp,Oc) in tab.items():
    lo=I(nn,xmin,1.0); hi=I(nn,1.0,3000.0)
    # analytic tail beyond 3000: R^2 ~ 9/2 (pi x)^-4 averaged
    tail=4.5/np.pi**4*3000.0**(nn-4)/(4-nn)
    It=lo+hi+tail
    say(f"P5 n={nn:.3f}: I={It:.4f} (paper {Ip}) share f>1/T={(hi+tail)/It:.2%} (paper {shp}%) Omega_c<{0.178/It:.4f} (paper {Oc}) hc(fc)<{hc(0.178/It,fc):.2e}")

# ---------------- P6 ----------------
A=2.4e-15; fyr=1/yr
hpta=A*(fc/fyr)**(-2/3); Opta=2*np.pi**2*fc**2*hpta**2/(3*H0**2)
say(f"P6 NANOGrav-15 hc(fc)={hpta:.3e} Omega(fc)={Opta:.3e}; bound/PTA={0.18/Opta:.2e}; DR4 sigma/PTA(5.85nHz)=", end='') if False else None
f4=1/(66*30*86400); h4=A*(f4/fyr)**(-2/3); O4=2*np.pi**2*f4**2*h4**2/(3*H0**2)
say(f"P6 NANOGrav-15 hc(fc)={hpta:.3e} Omega(fc)={Opta:.3e}; DR3 bound/PTA={0.18/Opta:.2e}; Omega_PTA(5.85nHz)={O4:.3e}; DR4 sigma/PTA={2.4e-4/O4:.2e}")
open('output.txt','w').write('\n'.join(out)+'\n')
