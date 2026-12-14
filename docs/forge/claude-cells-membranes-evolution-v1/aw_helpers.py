
import numpy as np
def lz76(sq):
    n=len(sq); i,k,l=0,1,1; c=1; kmax=1
    while True:
        if sq[i+k-1]==sq[l+k-1]:
            k+=1
            if l+k>n: c+=1; break
        else:
            kmax=max(k,kmax); i+=1
            if i==l:
                c+=1; l+=kmax
                if l+1>n: break
                i=0; k=1; kmax=1
            else: k=1
    return c
def intent(X,k=16,shuffles=5,seed=0):
    k=min(k,X.shape[1]); Z=X-X.mean(0); _,_,Vt=np.linalg.svd(Z,full_matrices=False); Y=Z@Vt[:k].T
    def kl(Y):
        P=np.concatenate([Y[:-1],Y[1:]],1); P=P-P.mean(0); Sf=(P.T@P)/(len(P)-1)+1e-12*np.eye(2*k)
        perm=np.r_[k:2*k,0:k]; Sr=Sf[np.ix_(perm,perm)]
        return 0.5*(np.trace(np.linalg.solve(Sr,Sf))-2*k)
    r=np.random.default_rng(seed); fl=np.mean([kl(Y[r.permutation(len(Y))]) for _ in range(shuffles)])
    return max(0.0,kl(Y)-fl)
def potential(D, absmin=1e-6):
    trials=D.shape[1]; m=D.mean(1); se=D.std(1,ddof=1)/np.sqrt(trials)
    B=((np.abs(m)>3*se)&(np.abs(m)>absmin)).astype(np.uint8); sq=B.T.flatten(); q=sq.mean(); S=float(B.any(0).mean())
    if q in (0,1): return 0.0,S
    H=-(q*np.log2(q)+(1-q)*np.log2(1-q)); return lz76(list(sq))*np.log2(len(sq))/(len(sq)*H)*S, S
