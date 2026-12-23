"""Local, strong-blockade transport model from Round 4, rounded parameters.
Units use first hopping g=1. Frequencies are in g, site offsets and bias in
thermal units for the Fermi functions. In the charge sectors the common
occupied energy commutes. No measured powers or detector efficiencies.
"""
import numpy as np
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def cumulants(L,X,Y,t):
    rho=np.linalg.solve(L+np.outer(t,t),t)
    j=t@X@rho
    z=np.linalg.solve(L+np.outer(rho,t),X@rho-j*rho)
    d=t@Y@rho-2*t@X@z
    assert abs(t@rho-1)<1e-8 and np.linalg.norm(L@rho)<1e-8
    assert abs(j.imag)+abs(d.imag)<1e-8 and d.real>0
    return j.real,d.real,rho
def finite_diff(L,X,Y):
    def f(s):
        z=L+np.sinh(s)*X+(np.cosh(s)-1)*Y
        w=np.linalg.eigvals(z)
        return w[np.argmax(w.real)].real
    h=.001
    return (f(h)-f(-h))/(2*h),(f(h)+f(-h)-2*f(0))/h**2
def model(n=4,nu=.25,check=False):
    gs,GL,GR,e,A=([1,1.3249,2.1227],13.5194,6.5574,-.8496,6.) if n==4 else ([1],4.906,3.62,-.669,3.6105)
    d=n+1;m=d*d; I=np.eye(d);t=I.ravel(); H=np.zeros_like(I)
    for i,g in enumerate(gs,1):H[i,i+1]=H[i+1,i]=g
    L=-1j*(np.kron(I,H)-np.kron(H.T,I))
    X=np.zeros((m,m));Y=X.copy()
    for k,mu,G in [(1,A/2,GL),(n,-A/2,GR)]:
        f=1/(1+np.exp(e-mu))
        for i,j,w,a in [(k,0,-1,G*f),(0,k,1,G*(1-f))]:
            v=np.outer(I[i],I[j]);B=a*np.kron(v,v);D=a*v.T@v
            L+=B-.5*(np.kron(I,D)+np.kron(D,I))
            if k==n:X+=w*B;Y+=B
    # E empty, M occupied except last, R last. Stochastic projective probes.
    E,R=np.diag(I[0]),np.diag(I[-1])
    ps=[E,I-E-R,R]
    gains=[nu*np.kron(p,p) for p in ps]
    avg=L-nu*np.eye(m)+sum(gains)
    J,D,rho=cumulants(avg,X,Y,t)
    # Compare against Grok's single projector at gamma=2*nu.
    grok=L+nu*(2*np.kron(R,R)-np.kron(I,R)-np.kron(R,I))
    j0,d0,_=cumulants(grok,X,Y,t)
    assert np.allclose([J,D],[j0,d0],atol=1e-9)
    # Fourier mixing produces three equiprobable, state-blind phase kicks.
    omega=np.exp(2j*np.pi/3)
    kicks=[np.sqrt(nu/3)*sum(omega**(i*k)*p for i,p in enumerate(ps)) for k in range(3)]
    assert all(np.allclose(u.conj().T@u,nu/3*I) for u in kicks)
    assert np.allclose(sum(np.kron(u.conj(),u) for u in kicks),sum(gains))
    # Last-mark register. Reward only M-to-R minus R-to-M sightings.
    aug=np.kron(np.eye(3),L-nu*np.eye(m))
    Xo=np.zeros_like(aug);Yo=np.zeros_like(aug)
    for i in range(3):
        for k,G in enumerate(gains):
            sl=np.s_[k*m:(k+1)*m,i*m:(i+1)*m]
            w=int((i,k)==(1,2))-int((i,k)==(2,1))
            aug[sl]+=G; Xo[sl]+=w*G;Yo[sl]+=w*w*G
    jo,do,r_aug=cumulants(aug,Xo,Yo,np.tile(t,3))
    assert np.allclose(r_aug.reshape(3,m).sum(0),rho)
    if check:
        for args,target in [((avg,X,Y),(J,D)),((aug,Xo,Yo),(jo,do))]:
            assert np.allclose(finite_diff(*args),target,atol=1e-7,rtol=1e-4)
    return dict(sites=n,nu=nu,gamma=2*nu,J=J,D=D,K=J/D,observed_J=jo,observed_D=do,
                hidden_ratio=2*J/(D*A),observed_ratio=2*jo**2/(do*A*J),
                probes_per_transfer=nu/J)
def local_global(scale):
    # Secular illustration at two identical sites, no probe. Energies e +/- .01 kT.
    # Same g units for time, common scaling of both lead broadenings.
    A=3.6105; e=-.669; GL=4.906*scale; GR=3.62*scale
    L=np.zeros((3,3));X=L.copy();Y=L.copy()
    for i,u in enumerate([e+.01,e-.01],1):
        for G,mu in [(GL,A/2),(GR,-A/2)]:
            f=1/(1+np.exp(u-mu))
            for a,b,w,p in [(i,0,-1,G*f/2),(0,i,1,G*(1-f)/2)]:
                L[a,b]+=p;L[b,b]-=p
                if mu<0:X[a,b]+=p*w;Y[a,b]+=p
    j,d,_=cumulants(L,X,Y,np.ones(3))
    # Local model on empty, left, right and Im(rho_LR)
    a=GL/(1+np.exp(e-A/2)); b=GR/(1+np.exp(e+A/2)); l=GL-a;r=GR-b
    L=np.array([[-a-b,l,r,0],[a,-l,0,-2],[b,0,-r,2],[0,1,-1,-(l+r)/2]])
    X=np.zeros_like(L);X[0,2]=r;X[2,0]=-b
    jl,dl,_=cumulants(L,X,abs(X),np.array([1.,1.,1.,0.]))
    return dict(scale=scale,local=jl/dl,secular=j/d)
def save(name,rows):
    with (root/'evidence'/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    rows=[model(n,u,u==.25) for n in (2,4) for u in (.025,.1,.25,.5,1.,2.,4.,8.,16.,32.,64.)]
    save('device.csv',rows)
    for row in rows:
        print(' '.join('%9.6f'%v for v in row.values()))
    bath=[local_global(s) for s in (.01,.1,1)]
    save('bath.csv',bath);print(bath)
