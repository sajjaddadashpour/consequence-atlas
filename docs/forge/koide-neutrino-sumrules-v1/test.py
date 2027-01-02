import sympy as sp, numpy as np, json
out={}
# P1 exact algebra
m0=sp.symbols('m0',positive=True); s2=sp.sqrt(2)
m1,m2,m3=2*m0,(3*s2-2)*m0,(3*s2+2)*m0
d21=sp.expand(m2**2-m1**2); d31=sp.expand(m3**2-m1**2)
Dp=sp.sqrt(d21)+sp.sqrt(d31); Dm=sp.sqrt(d31)-sp.sqrt(d21)
chk={
 'a_R':sp.nsimplify(sp.simplify(d31/d21-(1+s2)**4)),
 'b1':sp.simplify(sp.radsimp(sp.sqrtdenest(Dp/sp.sqrt(12)))-m1),
 'b2':sp.simplify(sp.radsimp(sp.sqrtdenest(Dm/sp.sqrt(6)))-m1),
 'b3':sp.simplify(sp.sqrt(sp.Rational(2,3))*sp.root(sp.expand(d21*d31),4)-m1),
 'c':sp.simplify(2*m1+m2-m3),
 'd':sp.simplify((m1**2+m2**2+m3**2)/(m2+m3)**2-sp.Rational(2,3)),
 'e':sp.simplify(sp.sqrtdenest(sp.sqrt(m1**2+m2**2+m3**2))-sp.sqrtdenest(Dp)),
 'f':sp.simplify(sp.sqrtdenest(m1+m2+m3-(3*s2+1)/(2*sp.sqrt(3))*Dp)),
}
num={k:float(sp.N(v.subs(m0,1),50)) for k,v in chk.items()}
out['P1']={k:str(v) for k,v in chk.items()}; out['P1_num']=num
print('P1 symbolic residuals:',out['P1']); print('P1 50-digit numeric residuals:',num)
Rth=float((1+np.sqrt(2))**4)
def spec(d21,d31,s12,s13):
    Dp=np.sqrt(d21)+np.sqrt(d31); Dm=np.sqrt(d31)-np.sqrt(d21)
    a=Dp/np.sqrt(12); b=Dm/np.sqrt(6); c=np.sqrt(2/3)*(d21*d31)**0.25
    m1=a; m2=np.sqrt(m1**2+d21); m3=np.sqrt(m1**2+d31)  # from splittings
    # paper route: eq 3.4
    v=np.array([2,3*np.sqrt(2)-2,3*np.sqrt(2)+2])/(4*np.sqrt(3))*Dp
    c12,c13=1-s12,1-s13
    U=np.array([c12*c13,s12*c13,s13])
    mb=np.sqrt(U@v**2)
    mbb=lambda a2,a3: abs(U[0]*v[0]+U[1]*v[1]*np.exp(1j*a2)+U[2]*v[2]*np.exp(1j*a3))
    return dict(m1_31=a*1e3,m1_32=b*1e3,m1_35=c*1e3,m_eq34=(v*1e3).tolist(),m2_split=m2*1e3,m3_split=m3*1e3,Sigma=v.sum()*1e3,mbeta=mb*1e3,
                mbb_pipi=mbb(np.pi,np.pi)*1e3,mbb_pi0=mbb(np.pi,0)*1e3,mbb_00=mbb(0,0)*1e3,R=d31/d21)
sets={'T1':(7.388e-5,2.509e-3,0.3036,0.02175),'N1':(7.49e-5,2.513e-3,0.308,0.02215),'N2':(7.49e-5,2.534e-3,0.307,0.02195),'J1':(7.50e-5,2.513e-3,0.3092,0.02215)}
errs={'N1':(0.19e-5,0.020e-3),'N2':(0.19e-5,0.024e-3),'J1':(0.12e-5,0.020e-3)}
res={k:spec(*v) for k,v in sets.items()}
for k,r in res.items(): print(k,{a:(round(b,4) if isinstance(b,float) else [round(x,3) for x in b]) for a,b in r.items()})
# P2
T=res['T1']; tgt=dict(m1=16.94,m2=19.00,m3=52.88,Sigma=88.82,mbeta=19.06,pp=4.75,p0=7.05,oo=18.34)
got=dict(m1=T['m1_31'],m2=T['m_eq34'][1],m3=T['m_eq34'][2],Sigma=T['Sigma'],mbeta=T['mbeta'],pp=T['mbb_pipi'],p0=T['mbb_pi0'],oo=T['mbb_00'])
tol=dict(m1=.02,m2=.03,m3=.03,Sigma=.03,mbeta=.03,pp=.05,p0=.05,oo=.05)
p2={k:(round(got[k],4),tgt[k],abs(got[k]-tgt[k])<=tol[k]) for k in tgt}
spread=max(T['m1_31'],T['m1_32'],T['m1_35'])-min(T['m1_31'],T['m1_32'],T['m1_35'])
p2['m1_spread']=(round(spread,4),0.02,spread<=0.02); p2['R_T1']=(round(T['R'],4),33.960,abs(T['R']-33.960)<=0.002); p2['Rth']=(round(Rth,4),33.971,abs(Rth-33.971)<=0.001)
print('P2',p2)
# P3
p3={}
for k,(e21,e31) in errs.items():
    d21,d31=sets[k][:2]; R=d31/d21; sR=R*np.hypot(e21/d21,e31/d31); p3[k]=(round(R,3),round(sR,3),round((R-Rth)/sR,3))
print('P3 (R, sigma_R, pull):',p3)
# P4,P5
for k,r in res.items(): print('P4/P5',k,'Sigma',round(r['Sigma'],2),'excess over 64 meV %',round(100*(r['Sigma']/64-1),1),'<160',r['Sigma']<160,'mbeta<450',r['mbeta']<450,'mbbmax<28',r['mbb_00']<28)
# P6
for k in ['N1','N2','J1']:
    R=sets[k][1]/sets[k][0]; sR=R*np.hypot(0.003,0.002); print('P6',k,'R',round(R,3),'future sigma',round(sR,3),'pull',round((R-Rth)/sR,2))
# diagnostic: Sigma if m1=0 floor, and m1 needed for Sigma=64
for k,r in res.items():
    d21,d31=sets[k][:2]; f=lambda m: m+np.sqrt(m*m+d21)+np.sqrt(m*m+d31)
    lo,hi=0,0.1
    for _ in range(80):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid)<0.064 else (lo,mid)
    print('diag',k,'NO floor meV',round(f(0)*1e3,2),'max m1 allowed by 64 meV',round(lo*1e3,2))
