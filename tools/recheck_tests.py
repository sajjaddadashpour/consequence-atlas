"""Recompute, from scratch, numbers stated on some of our own test records.

The original run folders are not in this repository, so each function rebuilds the calculation
from what the record says. Needs numpy. Run one by name, or all but the slow one:

    python3 tools/recheck_tests.py [willow magic heat landauer drift rings clocks zollman]

``fresh_seeds DIR`` scores Starter card outputs saved by engine/starter/cli/run-card.ts --out
DIR/<card id>.json, against the effect stated on each card.
"""
import itertools
import json
import math
import re
import statistics
import sys
from pathlib import Path

import numpy as np

def willow():
    # magic square: best classical win rate, by trying every deterministic strategy pair
    rows=[r for r in itertools.product((1,-1),repeat=3) if np.prod(r)==1]
    cols=[c for c in itertools.product((1,-1),repeat=3) if np.prod(c)==-1]
    best=max(sum(max(sum(R[i][j]==c[i] for i in range(3)) for c in cols) for j in range(3)) for R in itertools.product(rows,repeat=3))
    chi=max(sum(np.prod(M[i]) for i in range(3))-sum(np.prod([M[i][j] for i in range(3)]) for j in range(3))
            for v in itertools.product((1,-1),repeat=9) for M in [np.array(v).reshape(3,3)])
    X=np.array([[0,1],[1,0]]);Z=np.diag([1,-1]);I=np.eye(2);Y=np.array([[0,-1j],[1j,0]])
    k=np.kron
    PM=[[k(X,I),k(I,X),k(X,X)],[k(I,Z),k(Z,I),k(Z,Z)],[k(X,Z),k(Z,X),k(Y,Y)]]
    q=sum(np.trace(PM[i][0]@PM[i][1]@PM[i][2]).real/4 for i in range(3))+sum(abs(np.trace(PM[0][j]@PM[1][j]@PM[2][j]).real)/4 for j in range(3))
    p=8/9; z=(0.9830-p)/math.sqrt(p*(1-p)/900000)
    e=7e-3; f=lambda n:(1-(1-2*e)**n)/2
    ceil=1-np.mean([f(a+b) for a in (1,1,2) for b in (1,1,2)])
    return dict(classical=f'{best}/9',chi_classical=int(chi),chi_quantum=q,z=round(z,1),ceiling=round(ceil,4))

def stabilizers():
    P=[np.eye(2),np.array([[0,1],[1,0]]),np.array([[0,-1j],[1j,0]]),np.diag([1,-1])]
    PP=[np.kron(a,b) for a in P for b in P]; out=[]
    for A,B in itertools.combinations(PP[1:],2):
        if np.allclose(A@B,B@A):
            for s,t in itertools.product((1,-1),repeat=2):
                pr=(np.eye(4)+s*A)@(np.eye(4)+t*B)/4
                w,v=np.linalg.eigh(pr); psi=v[:,-1]
                if w[-1]>.99 and not any(abs(abs(np.vdot(o,psi))-1)<1e-9 for o in out): out.append(psi)
    return out,PP
def magic():
    S,PP=stabilizers(); assert len(S)==60
    def m2max(a,b):
        T=np.array([a[i]*b[j] for i in (0,1) for j in (0,1)]); best=0
        for s in S:
            v=T*s; n=np.linalg.norm(v)
            if n<1e-12: continue
            v=v/n; best=max(best,-math.log2(sum(np.vdot(v,p@v).real**4 for p in PP)/4))
        return best
    g=lambda t3,Q,s:(t3-Q*s,-Q*s)
    r={}
    for s in (.25,.2312,.2387):
        e,u,d=g(-.5,-1,s),g(.5,2/3,s),g(-.5,-1/3,s)
        r[s]=dict(emu=m2max(e,e),ud=m2max(u,d),e_ratio=e[0]/e[1],u_ratio=u[0]/u[1],d_ratio=d[0]/d[1])
    v=0
    for s in S:
        w=np.exp(.1j*np.array([1,-1,-1,1]))*s
        v=max(v,-math.log2(sum(np.vdot(w,p@w).real**4 for p in PP)/4))
    r['exp(0.1i ZZ)']=v
    return r

def heat():
    from fractions import Fraction as F
    grav,area=212,F(64,1)     # (212/180) Riem^2/(16 pi^2), integral of Riem^2 = 64 pi^2 on Schwarzschild
    c=F(grav,180)*area/16
    q=F(257,302)
    return dict(C_local=str(c),half=str(c/2),cD=str(q/(2*(1-q))),minus_half=str(q/(2*(1-q))-F(1,2)),x2=str(q/(2-q)))

def landauer():
    return {n:25*n/math.log(2) for n in (7e6,9e5,3e6,2e4,6e4)}

def zollman(R=1000,T=10000,n=1000,pa=.5,pb=.499):
    rng=np.random.default_rng(20261227); out={}
    for N in (4,6,8,10,12):
        for net in ('cycle','wheel','complete'):
            A=np.eye(N)
            if net=='complete': A[:]=1
            else:
                m=N if net=='cycle' else N-1; o=0 if net=='cycle' else 1
                for i in range(m): A[o+i,o+(i+1)%m]=A[o+(i+1)%m,o+i]=1
                if o: A[0]=1;A[:,0]=1
            al=rng.uniform(0,4,(2,R,N)); be=rng.uniform(0,4,(2,R,N))
            last=np.zeros(R); arm=None
            for t in range(T):
                good=al[0]/(al[0]+be[0])>al[1]/(al[1]+be[1])
                last[~good.all(1)]=t+1
                k=np.where(good,rng.binomial(n,pa,(R,N)),rng.binomial(n,pb,(R,N)))
                g=good.astype(float)
                al[0]+=(k*g)@A; be[0]+=((n-k)*g)@A; al[1]+=(k*(1-g))@A; be[1]+=((n-k)*(1-g))@A
            good=(al[0]/(al[0]+be[0])>al[1]/(al[1]+be[1])).all(1)
            out[N,net]=(good.mean(),last[good].mean())
    res={}
    for net in ('cycle','wheel','complete'):
        v=[out[N,net] for N in (4,6,8,10,12)]
        res[net]=dict(reliability=round(float(np.mean([x[0] for x in v])),3),speed=round(float(np.mean([x[1] for x in v]))))
    return res

def drift():
    # Bohr magneton and Boltzmann constant in meV per tesla and per kelvin; 9 photons, 268 ns
    c=2.998e8; tau=268; n=9
    return dict(kelvin_per_tesla=2*0.0578838/0.0861733,speed_ratio=c/2.6e5,flight_ns=10/c*1e9,
                t99_ns=10/c*1e9-tau/2*math.log(1+math.log(.01)/n))

def _rings(kappa,R,N=4,a=2.0):
    """R rings of N states, drive a per step, energy -kappa * sum of cos(phase differences)."""
    S=list(itertools.product(range(N),repeat=R)); ix={s:i for i,s in enumerate(S)}; n=len(S)
    U=lambda s:-kappa*sum(math.cos(2*math.pi*(s[i]-s[j])/N) for i in range(R) for j in range(i))
    W=np.zeros((n,n)); C=np.zeros((n,n)); V=np.zeros((n,n))
    for s in S:
        for r in range(R):
            for d in (1,-1):
                t=list(s); t[r]=(t[r]+d)%N; t=tuple(t); k=math.exp((d*a-U(t)+U(s))/2)
                W[ix[t],ix[s]]+=k; C[ix[t],ix[s]]+=k*d/N/R; V[ix[t],ix[s]]+=k/(N*R)**2
    P=W.T.copy()                                   # stationary state without subtractions
    for k in range(n-1,0,-1):
        P[:k,k]/=P[k,:k].sum(); P[:k,:k]+=np.outer(P[:k,k],P[k,:k])
    p=np.zeros(n); p[0]=1
    for k in range(1,n): p[k]=p[:k]@P[:k,k]
    p/=p.sum(); J=(C@p).sum()
    L=W-np.diag(W.sum(0)); q=np.linalg.lstsq(np.vstack([L,np.ones(n)]),np.append(J*p-C@p,0),rcond=None)[0]
    return J,J/((V@p).sum()+2*(C@q).sum())
def rings():
    return {f'{R} rings, kappa {k}':'J %.3g, pooled precision %.3f'%_rings(k,R) for R in (2,4) for k in (0,1,4)}|{
        '4 rings, kappa 8':'J %.3g'%_rings(8,4)[0]}

def clocks(turns=4000,runs=4000):
    # clock A: 3 equal stages per tick (K = 3); clock B: 5 stages; count B ticks while A ticks `turns` times
    rng=np.random.default_rng(20261227); out={}
    for scale in (1,10):
        TA=rng.gamma(3*turns,1/(3*scale),runs)
        nB=rng.poisson(TA*0.6*5*scale)//5          # B ticks at 0.6 per unit time
        r=nB/turns
        out[f'rate x{scale}']=dict(ratio=float(r.mean()),relative_variance=float(r.var()/r.mean()**2*nB.mean()))
    return out|dict(formula=1/5+0.6/3)

def fresh_seeds(folder):
    held=[];lost=[];root=Path(__file__).resolve().parent.parent
    for f in sorted(root.glob('cards/starter/*/*/card.json')):
        d=json.loads(f.read_text()); o=Path(folder)/(d['id']+'.json')
        m=re.search(r'Best primary measure: (\w+)',d.get('notes',''))
        if not o.exists() or not m: continue
        o=json.loads(o.read_text())
        get=lambda r:r['m']['S']/r['m']['Sref'] if m[1]=='SS' else r['m'][m[1]]
        A,C=[get(r) for r in o['A']],[get(r) for r in o['C']]
        z=(statistics.mean(A)-statistics.mean(C))/math.sqrt(statistics.variance(A)/len(A)+statistics.variance(C)/len(C))
        (held if z*d['result']['z']>0 and abs(z)>3.32 else lost).append((d['id'],round(z,1)))
    return dict(cards=len(held)+len(lost),held=len(held),lost=lost)

if __name__=='__main__':
    names=sys.argv[1:] or ['willow','magic','heat','landauer','drift','rings','clocks']
    if names[0]=='fresh_seeds': print(fresh_seeds(names[1]))
    else:
        for n in names: print(n,globals()[n]())
