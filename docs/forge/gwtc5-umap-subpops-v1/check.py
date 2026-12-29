# check.py — GWTC-5.0 UMAP forge (offline, Table 1/2 numbers transcribed from arXiv:2612.39814v1)
import math
rows = [  # name, N, Mc, m1, m2, q, z
 ("Extreme Low Mass",4,5.84,8.7,5.3,0.60,0.09),
 ("Low Mass Bridge",1,6.94,9.2,6.99,0.76,0.06),
 ("Low Mass",48,8.4,12.9,7.4,0.58,0.15),
 ("Low q, High chi_eff",1,9.09,19.5,6.04,0.31,0.04),
 ("Low Mass, Low chi_eff",1,9.86,14.7,8.9,0.61,0.14),
 ("Intermediate Mass",32,15.2,24.4,13.6,0.61,0.21),
 ("High Mass",171,31,45,30,0.68,0.39),
 ("Extreme High Mass",1,106,132,112,0.86,0.27),
]
Mc=lambda a,b:(a*b)**0.6/(a+b)**0.2
res={}
print("P1 chirp identity (tol 10%)")
p1=[]
for n,N,mc,m1,m2,q,z in rows:
    d=Mc(m1,m2)/mc-1; p1.append(abs(d)<=0.10); print(f"  {n:24s} Mc(m1,m2)={Mc(m1,m2):7.3f} tab={mc:7.2f} dev={d:+.4f}")
res["P1"]=all(p1)
print("P2 q identity (tol 25% N>=4, 15% single)")
p2=[]
for n,N,mc,m1,m2,q,z in rows:
    r=m2/m1; d=r/q-1; tol=0.25 if N>=4 else 0.15; p2.append(abs(d)<=tol); print(f"  {n:24s} m2/m1={r:.3f} q={q:.2f} dev={d:+.4f} tol={tol} {'ok' if abs(d)<=tol else 'FAIL'}")
res["P2"]=all(p2)
tot=sum(r[1] for r in rows); res["P3"]=(tot==259); print("P3 sum N =",tot)
print("P4 component-peak mapping")
def m1of(mc,q): return mc*(1+q)**0.2/q**0.6
lm=rows[2]; hm=rows[6]
a=m1of(8,lm[5]); b=m1of(30,hm[5])
da=a/lm[3]-1; db=b/hm[3]-1
e1=8/0.8706; e2=30/0.8706; de1=e1/10-1; de2=e2/35-1
print(f"  m1(8,q={lm[5]})={a:.2f} vs tab {lm[3]} dev={da:+.3f}; m1(30,q={hm[5]})={b:.2f} vs tab {hm[3]} dev={db:+.3f}")
print(f"  equal-mass: 8/0.8706={e1:.2f} vs 10 dev={de1:+.3f}; 30/0.8706={e2:.2f} vs 35 dev={de2:+.3f}  (0.8706 check: {2**-0.2:.4f})")
res["P4"]=abs(da)<=0.35 and abs(db)<=0.35 and abs(de1)<=0.15 and abs(de2)<=0.15
print("P5 selection scaling")
big=[r for r in rows if r[1]>=10]; big.sort(key=lambda r:r[2])
mono=all(big[i][6]<big[i+1][6] for i in range(len(big)-1))
for r in big: print(f"  {r[0]:20s} Mc={r[2]} z={r[6]}")
pred=(hm[2]/lm[2])**(5/6); obs=hm[6]/lm[6]; ratio=obs/pred
print(f"  monotone={mono}; z ratio obs={obs:.3f} pred (Mc ratio)^(5/6)={pred:.3f}; obs/pred={ratio:.3f}")
# IM vs LM too, informational
print(f"  (info) IM/LM: obs={rows[5][6]/lm[6]:.3f} pred={(rows[5][2]/lm[2])**(5/6):.3f}; HM/IM: obs={hm[6]/rows[5][6]:.3f} pred={(hm[2]/rows[5][2])**(5/6):.3f}")
res["P5"]=mono and (1/1.5)<=ratio<=1.5
print("P6 Table 2 consistency")
names=["GW231123","GW241011","GW241110","GW241113","GW250114","GW240925","GW190521"]
R25=[481,404,256,242,193,143,128]; R1=[276,275,90.5,129,81.3,32.0,54.8]; stated=[1,2,4,3,5,21,10]
desc=all(R25[i]>=R25[i+1] for i in range(len(R25)-1))
order=sorted(range(5),key=lambda i:-R1[i]); ranks=[order.index(i)+1 for i in range(5)]
cons=ranks==stated[:5] and R1[6]<R1[4] and R1[5]<R1[6]
print(f"  R25 descending={desc}; implied top-5 local ranks={ranks} stated={stated[:5]}; GW190521 rank10 & GW240925 rank21 ordering ok={R1[5]<R1[6]<R1[4]}")
res["P6"]=desc and cons
print("SUMMARY", res)
