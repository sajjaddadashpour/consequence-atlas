import math
names=[f"BH {n}" for n in range(41,53)]
Pd=[7260,1689,2732,3442,5346,2537,3969,9659,4828,2249,4396,1643]
Py=[19.9,4.62,7.48,9.42,14.6,6.95,10.87,26.4,13.22,6.16,12.04,4.50]
e=[0.15,0.85,0.56,0.29,0.53,0.42,0.48,0.81,0.61,0.30,0.24,0.85]
inc=[49,35,148,96.3,107,117.1,52,39,92.2,46,147,139]
a0=[10.82,6.50,5.14,53.7,4.21,22.2,6.08,4.81,9.52,1.18,1.55,2.44]
plx=[0.473,0.938,0.769,6.01,0.412,2.39,0.503,0.244,0.518,0.108,0.109,0.265]
a1=[22.9,7.0,6.7,8.9,10.3,9.4,12.1,20.0,19.1,11.0,14.2,9.3]
fm=[30.2,16.0,5.4,8.1,5.1,17.2,15.1,10.7,36.9,34.8,19.4,39.8]
M1=[0.79,0.58,0.92,0.66,1.11,0.50,0.77,0.84,0.64,0.81,0.83,0.81]
M2=[31.8,17.2,6.9,9.3,6.9,18.1,16.5,12.2,38.1,36.4,21.0,41.4]
lim3=[18.9,9.4,3.2,5.1,3.4,4.8,4.9,3.9,10.6,6.4,7.5,6.2]
K1=[26,48,17,29,23,40,30,23,52,39,20,70]
gaia3=[4.60,10.10,2.36,0.39,2.65,0.64,2.46,2.61,5.66,9.86,5.83,6.81]
dist=[2.12,1.07,1.30,0.167,2.43,0.418,1.99,4.09,1.93,9.28,9.15,3.77]
def rel(x,y): return (x-y)/y
print("P1 a0/plx vs a1")
r1=[rel(a0[k]/plx[k],a1[k]) for k in range(12)]
for k in range(12): print(f"  {names[k]} {a0[k]/plx[k]:.2f} vs {a1[k]} {100*r1[k]:+.1f}%")
n1=sum(abs(x)<=0.10 for x in r1); print(f"  pass {n1}/12 max|dev| {100*max(map(abs,r1)):.1f}%  -> {'SURVIVED' if n1==12 else 'KILLED'}")
print("P2 a1^3/P^2 vs fm")
r2=[rel(a1[k]**3/Py[k]**2,fm[k]) for k in range(12)]
for k in range(12): print(f"  {names[k]} {a1[k]**3/Py[k]**2:.2f} vs {fm[k]} {100*r2[k]:+.1f}%")
n2=sum(abs(x)<=0.15 for x in r2); print(f"  pass {n2}/12 -> {'SURVIVED' if n2>=10 else 'KILLED'}")
print("P3 solve M2 from fm,M1")
def solve(f,m1):
  lo,hi=0.0,1e4
  for _ in range(200):
    mid=(lo+hi)/2
    if mid**3/(m1+mid)**2<f: lo=mid
    else: hi=mid
  return lo
r3=[]
for k in range(12):
  m2=solve(fm[k],M1[k]); r3.append(rel(m2,M2[k])); print(f"  {names[k]} {m2:.2f} vs {M2[k]} {100*r3[-1]:+.2f}%  (fm+2M1={fm[k]+2*M1[k]:.2f})")
n3=sum(abs(x)<=0.05 for x in r3); print(f"  pass {n3}/12 max|dev| {100*max(map(abs,r3)):.2f}% -> {'SURVIVED' if n3==12 else 'KILLED'}")
print("P4 K1")
r4=[]
for k in range(12):
  kk=2*math.pi*a1[k]*abs(math.sin(math.radians(inc[k])))/(Py[k]*math.sqrt(1-e[k]**2))*4.74047
  r4.append(rel(kk,K1[k])); print(f"  {names[k]} {kk:.1f} vs {K1[k]} {100*r4[-1]:+.1f}%")
n4=sum(abs(x)<=0.20 for x in r4); print(f"  pass {n4}/12 -> {'SURVIVED' if n4>=10 else 'KILLED'}")
print("P5 min 3sigma",min(lim3),"max",max(lim3),"all>2.5:",all(x>2.5 for x in lim3),"abstract match:",(min(lim3),max(lim3))==(3.2,18.9))
print("P6a gaia-only >3:",sum(x>3 for x in gaia3),[names[k] for k in range(12) if gaia3[k]>3])
print("P6b P>5.5yr:",sum(p>5.5 for p in Py),"span",min(Py),max(Py),"Pd/365.25 maxdev %.2f%%"%(100*max(abs(rel(Pd[k]/365.25,Py[k])) for k in range(12))))
top=sorted(M2,reverse=True)[:4]; print("P6c top4 M2",top, "in [31.5,41.5]:",all(31.5<=x<=41.5 for x in top))
wd=[k for k in range(12) if dist[k] in (0.167,0.418)]; print("P6d",[(names[k],dist[k],lim3[k],gaia3[k]) for k in wd])
