import math
G=4.3009e-3; c=299792.458; pc=3.0857e13; Gyr=3.15576e16
MB=6e9; mu=MB/4; v0=388.0; xi=0.5; K=3
def chk(name,val,ref,tol,rel=True):
    ok = abs(val-ref)/ref<=tol
    print(f"{name}: got {val:.4g} vs {ref:.4g} -> {'PASS' if ok else 'FAIL'} (dev {abs(val-ref)/ref*100:.1f}%)"); return ok
res={}
ah=G*mu/(4*v0**2); res['P1']=chk('P1 a_h [pc]',ah,11,0.10)
rsp=G*MB/v0**2; res['P2']=chk('P2 r_sp [pc]',rsp,172,0.03)
H=4*math.pi*math.sqrt(2/math.pi)*xi*K; res['P3']=chk('P3 H',H,15,0.03)
def athr(M,T=13.8):
    m1=m2=M/2; t=T*Gyr
    # Peters: t=(5/256) c^5 a^4/(G^3 m1 m2 M), a in km with G in km^3/s^2/Msun
    Gk=G*pc
    a4=t*256*Gk**3*m1*m2*M/(5*c**5); return a4**0.25/pc
a1,a2=athr(1e8),athr(6e9); print(f"P4 thresholds: {a1:.4f} pc (1e8), {a2:.3f} pc (6e9)")
res['P4']=(1/1.5<=a1/0.05<=1.5) and (1/1.5<=a2/1.0<=1.5); print('P4', 'PASS' if res['P4'] else 'FAIL')
fsp=6e-4; tage=100.0; tr=0.15*tage
th=1*(1/fsp)*tr; ok1=chk('P5a Eq2 t_h [Myr]',th,2.5e4,0.15)
rep=(0.5/fsp,1/fsp); ok2=500<=rep[0] and rep[1]<=2000; print('P5b replenish per e-fold',rep,'PASS' if ok2 else 'FAIL')
req=[J*math.log(10)/(1+tage/tr) for J in (0.5,1)]; ok3=chk('P5c req lo',req[0],0.15,0.10) & chk('P5c req hi',req[1],0.30,0.10)
rr=[0.012*math.sqrt(x/fsp) for x in req]; ok4=chk('P5d rsp/rc lo',rr[0],0.14,0.15) & chk('P5d rsp/rc hi',rr[1],0.27,0.15)
res['P5']=ok1 and ok2 and ok3 and ok4
rc=rsp/0.012; rho0=9*v0**2/(4*math.pi*G*rc**2); print(f"ASSUMED r_c={rc:.0f} pc, rho0={rho0:.4f} Msun/pc^3")
vm=math.sqrt(8/math.pi)*v0; vinv=math.sqrt(2/math.pi)/v0
kms_to_pcGyr=Gyr/pc
def rhs(a):
    Md=math.pi*(K*a)**2*rho0*vm + 2*math.pi*G*MB*K*a*rho0*vinv  # Msun/pc^2 * km/s ... units Msun km/s/pc
    Md*=kms_to_pcGyr  # Msun/Gyr
    dadt_h=-a*2*xi*Md/MB
    Gk=G*pc; m1=m2=MB/2; ak=a*pc
    dadt_gw=-(64/5)*Gk**3*m1*m2*MB/(c**5*ak**3)/pc*Gyr
    return dadt_h+dadt_gw
def run(T,dt=1e-4,a=10.0,t=0.0):
    out={}
    while t<T:
        # RK4
        k1=rhs(a);k2=rhs(a+0.5*dt*k1);k3=rhs(a+0.5*dt*k2);k4=rhs(a+dt*k3)
        a+=dt*(k1+2*k2+2*k3+k4)/6; t+=dt
        for tt in (0.1,3,14):
            if tt not in out and t>=tt: out[tt]=a
        if a<0.01: out.setdefault(3,a); out.setdefault(14,a); break
    return out
o=run(14.0001); print('core-only integration a(0.1,3,14 Gyr):',{k:round(v,3) for k,v in o.items()})
p6a=chk('P6 a3',o[3],5.91,0.25); p6b=chk('P6 a14',o[14],2.44,0.25); res['P6']=p6a and p6b
# sensitivity: H-only focusing limit d(1/a)/dt = H G rho0/v0
res['P7']=o[14]>1.0; print('P7 a14>1pc','PASS' if res['P7'] else 'FAIL')
# rho0 needed to hit paper a3 exactly (diagnostic, not scored)
lo,hi=0.01,2.0
base=rho0
for _ in range(30):
    rho0=(lo*hi)**0.5; a3=run(3.0001,dt=1e-3)[3]
    if a3>5.91: lo=rho0
    else: hi=rho0
print(f"DIAGNOSTIC rho0 that gives a3=5.91: {rho0:.4f} (ratio to assumed {rho0/base:.3f}); a14 then {run(14.0001,dt=1e-3)[14]:.3f}")
print('SUMMARY',res)
