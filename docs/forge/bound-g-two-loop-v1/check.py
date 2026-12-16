from fractions import Fraction as Fr
import math
a=1/137.035999177
pi=math.pi;ln2=math.log(2)
b63=-32/27; b62=151/45-64/9*ln2; b62s=65/27-64/9*ln2
b51n=56*pi/135; b51o=28*pi/135; b50=-0.769918
def parts(Z):
    Za=Z*a; L=math.log(Za**-2); p=(a/pi)**2
    t6=p*Za**6*(b63*L**3+b62s*L**2); t5=p*Za**5*((b51n-b51o)*L+b50)
    return L,t6,t5,t6+t5
for Z in (14,6):
    L,t6,t5,tot=parts(Z); print(f"Z={Z} L={L:.5f} (Za)^6 part={t6:.4e} (Za)^5 part={t5:.4e} total={tot:.4e}")
gSi_old=1.995348958291; gSi_new=1.995348957411
eo=1.995348957626; en=1.995348957614
print("P1 resid old",(eo-gSi_old)*1e10,"new",(en-gSi_new)*1e10,"sig",math.hypot(39,101)*1e-12*1e10)
d=(gSi_new-gSi_old); s=parts(14)[3]; print("P2 table shift",d,"computed",s,"ratio",s/d)
gC=2.00104159018
dc=parts(6)[3]*gSi_new/gC; print("P3 table exp shift",en-eo,"computed",dc,"diff",dc-(en-eo))
# variant without old-b51 removal and without b50, for diagnosis (post-hoc)
Za=14*a;L=math.log(Za**-2);p=(a/pi)**2
print("diag: (Za)^6 b63 only",p*Za**6*b63*L**3,"b62s only",p*Za**6*b62s*L**2,"b51 delta",p*Za**5*(b51n-b51o)*L,"b50",p*Za**5*b50)
print("P4",2.03/1.08,6.65/1.08)
print("P5",Fr(151,45)-Fr(65,27))
