"""Exact check of the slope formulas in arXiv:2612.17061v1, from the update rule itself.

Solves the takeover chances and their first-order change on a star in exact fractions, then compares with the paper's
closed forms (hub and leaf starts, cooperator and defector). Run: python3 lean-papers/checks/star_slopes.py
"""

from fractions import Fraction as F

def probs(s,i,n,d,b,c):
    """first-order (value, d/dw at 0) of the two outgoing one-step probabilities"""
    N=n+1
    pay=lambda s,i:( (i*b-n*c if s else i*b), (b-c if s else -c), (b if s else 0)) # hub, C leaf, D leaf
    h,lc,ld=pay(s,i); f=lambda p:(F(1),F(p)-1)
    def quo(a,b): return (a[0]/b[0],(a[1]*b[0]-a[0]*b[1])/b[0]**2)
    def sc(k,a): return (k*a[0],k*a[1])
    ad=lambda a,b:(a[0]+b[0],a[1]+b[1])
    leaves=ad(sc(i,f(lc)),sc(n-i,f(ld))); tot=ad(leaves,f(h))
    hub=quo(f(h),tot)
    k=n-i if s else i                       # leaves of the other type than the hub
    kf=sc(k,f(ld if s else lc))
    leafch=ad((d*F(k,N),F(0)), sc((1-d)*F(k,n),hub))
    hubch=ad(sc(d*F(1,N),quo(kf,leaves)), sc(1-d,quo(kf,tot)))
    t=ad(leafch,hubch); return quo(leafch,t),quo(hubch,t)
def slopes(n,d,b,c):
    # states C0..C(n-1), D1..Dn; solve h (order 0 and 1)
    idx={('C',i):i for i in range(n)}; idx.update({('D',i):n+i-1 for i in range(1,n+1)})
    m=2*n
    P={}
    for (s,i),r in idx.items():
        lf,hb=probs(s=='C',i,n,d,b,c); P[s,i]=(lf,hb)
    def solve(rhs):
        A=[[F(0)]*(m+1) for _ in range(m)]
        for (s,i),r in idx.items():
            A[r][r]+=1; lf,hb=P[s,i]
            for q,t in ((lf[0],(s,i+1) if s=='C' else (s,i-1)),(hb[0],('D' if s=='C' else 'C',i))):
                if t in idx: A[r][idx[t]]-=q
            A[r][m]=rhs[s,i]
        for a in range(m):
            p=next(x for x in range(a,m) if A[x][a]!=0); A[a],A[p]=A[p],A[a]
            v=A[a][a]; A[a]=[x/v for x in A[a]]
            for x in range(m):
                if x!=a and A[x][a]!=0:
                    k=A[x][a]; A[x]=[u-k*w for u,w in zip(A[x],A[a])]
        return {k:A[r][m] for k,r in idx.items()}
    g=lambda S,k:S.get(k,F(1) if k==('C',n) and S is h0 else F(0))
    h0=solve({k:(P[k][0][0] if k==('C',n-1) else F(0)) for k in idx})
    rhs={}
    for (s,i) in idx:
        lf,hb=P[s,i]; a=(s,i+1) if s=='C' else (s,i-1); e=('D' if s=='C' else 'C',i)
        rhs[s,i]=lf[1]*g(h0,a)+hb[1]*g(h0,e)
    h1=solve(rhs)
    return dict(Ch=h1['C',0],Cl=h1['D',1],Dh=-h1['D',n],Dl=-h1['C',n-1])
def closed(n,d,b,c):
    e=1-d;Q=e*(n-1)**2+2*n
    Uh=e*n**2*(n**2-4*n-1)-2*e**2*n**2*(n-1)**2
    Vh=2*n**2*(n-1)+e*n*(6*n**3-9*n**2+10*n-3)+e**2*(n-1)**2*(2*n**3-5*n**2+6*n-1)-e**3*(n-1)**5
    Ul=e*n**3*(n**2-8*n+3)+e**2*n**2*(n-1)*(n-2)*(n**2-6*n+1)-2*e**3*n**2*(n-1)**3*(n-2)
    Vl=6*n**3*(n-1)+e*n**2*(2*n-1)*(7*n**2-16*n+13)+e**2*n*(n-1)*(2*n**2-4*n+1)*(5*n**2-10*n+9)+2*e**3*(n-1)**3*(n**4-6*n**3+11*n**2-8*n+1)-e**4*(n-1)**6*(n-2)
    Uth=e*n**2*(n**2+4*n-1)+2*e**2*n**2*(n-1)**2
    Vth=2*n**2*(n-1)+e*n*(4*n**3-9*n**2+12*n-3)+e**2*(n-1)**2*(2*n**3-5*n**2+6*n-1)-e**3*(n-1)**5
    Utl=e*n**3*(3*n**2-8*n+1)+e**2*n**3*(n-1)*(n**2-10*n+13)-2*e**3*n**2*(n-1)**3*(n-2)
    Vtl=6*n**3*(n-1)+e*n**2*(16*n**3-39*n**2+40*n-13)+e**2*n*(n-1)*(10*n**4-42*n**3+63*n**2-44*n+9)+2*e**3*(n-1)**3*(n**4-6*n**3+11*n**2-8*n+1)-e**4*(n-1)**6*(n-2)
    L=2*n*(n+1)*(n-e*(n-1))*Q**2
    return dict(Ch=(b*Uh-c*Vh)/(2*(n+1)*Q**2),Cl=(b*Ul-c*Vl)/L,Dh=(b*Uth+c*Vth)/(2*(n+1)*Q**2),Dl=(c*Vtl-b*Utl)/L)
if __name__=='__main__':
    bad=tot=0
    for n in range(2,13):
        for d in (F(0),F(1,3),F(1,2),F(9,10),F(1)):
            for b,c in ((F(3),F(1)),(F(1),F(0)),(F(5,2),F(2))):
                S,T=slopes(n,d,b,c),closed(n,d,b,c)
                for k in S:
                    tot+=1
                    if S[k]!=T[k]: bad+=1; print(n,d,b,c,k,S[k],T[k]) if bad<15 else 0
    print('compared',tot,'mismatched',bad)
