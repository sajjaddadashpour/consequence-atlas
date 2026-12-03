"""exp2: area vs mean-width (V1) pricing of entanglement. See LOCK.md (sha256 c1acf850...)."""
import numpy as np, json, itertools, time, sys
L=32; t=1.0
LOG2=np.log(2)

def kgrid(L):
    k=(2*np.arange(L)+1)*np.pi/L
    kx,ky,kz=np.meshgrid(k,k,k,indexing='ij')
    return -2*t*(np.cos(kx)+np.cos(ky)+np.cos(kz))

def kernel(g,L):
    G=np.fft.ifftn(g)
    def at(r):  # r: (...,3) int array, |r_i|<L
        idx=np.mod(r,L)
        ph=np.exp(1j*np.pi*r.sum(-1)/L)
        v=ph*G[idx[...,0],idx[...,1],idx[...,2]]
        return v
    return at

E_NN=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])

class System:
    def __init__(self,L,m):
        self.L=L; self.m=m
        eps=kgrid(L)
        if m>0:
            self.F=kernel(1/np.sqrt(eps**2+m**2),L); self.nzero=0
        else:
            n=np.where(eps< -1e-12,1.0,0.0); z=np.abs(eps)<=1e-12
            n[z]=0.5; self.nzero=int(z.sum())
            self.G=kernel(n,L)
    def CA(self,X):  # X: (V,3) site coords
        D=X[None,:,:]-X[:,None,:]   # y-x ; for gapped we need x-y : use -D
        if self.m==0:
            C=self.G(D)
        else:
            R=-D  # x-y
            s=(-1.0)**(X.sum(1))
            HF=self.m*s[:,None]*self.F(R)
            for e in E_NN: HF=HF - t*self.F(R+e)
            C=0.5*np.eye(len(X)) - 0.5*HF
        im=np.abs(C.imag).max(); C=C.real
        return 0.5*(C+C.T), im

def entropy(C):
    nu=np.clip(np.linalg.eigvalsh(C),1e-15,1-1e-15)
    return float(-(nu*np.log2(nu)+(1-nu)*np.log2(1-nu)).sum())

def validate(m,Lv=8):
    # brute force full Hamiltonian, APBC
    N=Lv**3; idx=lambda x,y,z: (x*Lv+y)*Lv+z
    H=np.zeros((N,N))
    for x,y,z in itertools.product(range(Lv),repeat=3):
        i=idx(x,y,z); H[i,i]=m*(-1)**(x+y+z)
        for d in range(3):
            c=[x,y,z]; c[d]+=1; sgn=1.0
            if c[d]==Lv: c[d]=0; sgn=-1.0
            j=idx(*c); H[i,j]+=-t*sgn; H[j,i]+=-t*sgn
    E,U=np.linalg.eigh(H)
    w=np.where(E< -1e-9,1.0,np.where(np.abs(E)<=1e-9,0.5,0.0))
    P=(U*w)@U.T
    sysv=System(Lv,m)
    X=np.array(list(itertools.product(range(Lv),repeat=3)))
    C,im=sysv.CA(X)
    return float(np.abs(C-P).max()), float(np.trace(C)/N), im

def regions():
    out=[]
    for a in range(1,13):
        for b in range(a,13):
            for c in range(b,13): out.append((a,b,c))
    return out

def run_T5a(m,log):
    S=System(L,m); res=[]; t0=time.time(); maxim=0
    for (a,b,c) in regions():
        X=np.array(list(itertools.product(range(a),range(b),range(c))))
        C,im=S.CA(X); maxim=max(maxim,im)
        res.append(dict(a=a,b=b,c=c,A=2*(a*b+b*c+c*a),V1=a+b+c,vol=a*b*c,S=entropy(C)))
    log(f"m={m}: {len(res)} regions in {time.time()-t0:.0f}s, nzero={S.nzero}, max|imag|={maxim:.2e}")
    return res, S.nzero, maxim

def ols(Xcols,y):
    X=np.column_stack([np.ones(len(y))]+Xcols)
    beta,*_=np.linalg.lstsq(X,y,rcond=None)
    rss=float(((y-X@beta)**2).sum()); return beta,rss,X

def fitall(data,models):
    y=np.array([d['S'] for d in data]); n=len(y)
    A=np.array([d['A'] for d in data],float); V=np.array([d['V1'] for d in data],float)
    lg=np.log(1+V/3)
    feats={'M_A':[A],'M_V':[V],'M_AV':[A,V],'M_AlogL':[A*lg],'M_VlogL':[V*lg],'M_A+AlogL':[A,A*lg]}
    perm=np.random.default_rng(12345).permutation(n); folds=np.array_split(perm,10)
    out={}
    for mname in models:
        cols=feats[mname]; beta,rss,X=ols(cols,y); k=len(beta)+1
        aic=n*np.log(rss/n)+2*k; bic=n*np.log(rss/n)+k*np.log(n)
        err=[]
        for f in folds:
            tr=np.setdiff1d(np.arange(n),f)
            b,_,_=ols([c[tr] for c in cols],y[tr])
            Xt=np.column_stack([np.ones(len(f))]+[c[f] for c in cols])
            err.append(y[f]-Xt@b)
        cv=float(np.sqrt(np.mean(np.concatenate(err)**2)))
        out[mname]=dict(coef=[float(v) for v in beta],RSS=rss,RMSE=float(np.sqrt(rss/n)),AIC=float(aic),BIC=float(bic),CV_RMSE=cv,k=k)
    out['_n']=n; out['_corr_A_V1']=float(np.corrcoef(A,V)[0,1])
    return out

def fixedV1(data):
    groups={}
    for d in data: groups.setdefault(d['V1'],[]).append(d)
    sa=[];ss=[];ng=0
    for v,g in groups.items():
        As=np.array([d['A'] for d in g],float)
        if len(g)>=3 and len(set(As))>=2:
            Ss=np.array([d['S'] for d in g]); sa.append(As-As.mean()); ss.append(Ss-Ss.mean()); ng+=1
    sa=np.concatenate(sa); ss=np.concatenate(ss)
    slope=float((sa*ss).sum()/(sa*sa).sum()); r2=float(1-((ss-slope*sa)**2).sum()/(ss**2).sum())
    return dict(groups=ng,n=len(sa),slope=slope,within_R2=r2)

# ---- T5b GHZ
def ent_state(psi,N,sub):
    rest=[i for i in range(N) if i not in sub]
    M=np.transpose(psi.reshape([2]*N),list(sub)+rest).reshape(2**len(sub),-1)
    s=np.linalg.svd(M,compute_uv=False)**2; s=s[s>1e-300]
    return float(-(s*np.log2(s)).sum())

def T5b():
    rng=np.random.default_rng(2026); out={}; maxdev=0
    for N in range(2,13):
        psi=np.zeros(2**N); psi[0]=psi[-1]=1/np.sqrt(2)
        if N<=10:
            subs=[s for k in range(1,N) for s in itertools.combinations(range(N),k)]
        else:
            subs=[]
            for _ in range(300):
                k=rng.integers(1,N); subs.append(tuple(sorted(rng.choice(N,k,replace=False))))
        Ss=np.array([ent_state(psi,N,s) for s in subs]); dev=float(np.abs(Ss-1).max()); maxdev=max(maxdev,dev)
        out[N]=dict(n_subsets=len(subs),max_abs_dev=dev)
    # 2x2x3 cluster, contiguous subcuboids
    coords=list(itertools.product(range(2),range(2),range(3))); N=12
    psi=np.zeros(2**N); psi[0]=psi[-1]=1/np.sqrt(2); cub=[]
    for a,b,c in itertools.product(range(1,3),range(1,3),range(1,4)):
        for ox,oy,oz in itertools.product(range(3-a),range(3-b),range(4-c)):
            sub=tuple(i for i,(x,y,z) in enumerate(coords) if ox<=x<ox+a and oy<=y<oy+b and oz<=z<oz+c)
            if 0<len(sub)<N: cub.append(dict(dims=(a,b,c),A_full=2*(a*b+b*c+c*a),V1=a+b+c,S=ent_state(psi,N,sub)))
    uniq={}
    for d in cub: uniq[d['dims']]=d
    return dict(per_N=out,max_abs_dev=maxdev,PASS=maxdev<1e-10,cluster_2x2x3=list(uniq.values()))

# ---- T5c Page
def page(k,N):
    m=2**k;n=2**(N-k)
    if m>n: m,n=n,m
    return (sum(1/j for j in range(n+1,m*n+1))-(m-1)/(2*n))/LOG2

def T5c():
    N=16; rng=np.random.default_rng(7)
    psi=rng.normal(size=2**N)+1j*rng.normal(size=2**N); psi/=np.linalg.norm(psi)
    coords=list(itertools.product(range(2),range(2),range(4)))
    recs=[]
    for a,b,c in itertools.product(range(1,3),range(1,3),range(1,5)):
        for ox,oy,oz in itertools.product(range(3-a),range(3-b),range(5-c)):
            sub=tuple(i for i,(x,y,z) in enumerate(coords) if ox<=x<ox+a and oy<=y<oy+b and oz<=z<oz+c)
            if 0<len(sub)<N: recs.append(dict(kind='cuboid',dims=(a,b,c),k=len(sub),S=ent_state(psi,N,sub)))
    r2=np.random.default_rng(8)
    for _ in range(200):
        k=int(r2.integers(1,N)); sub=tuple(sorted(r2.choice(N,k,replace=False)))
        recs.append(dict(kind='random',k=k,S=ent_state(psi,N,sub)))
    byk={}
    for r in recs: byk.setdefault(r['k'],[]).append(r['S'])
    tab={k:dict(n=len(v),mean=float(np.mean(v)),std=float(np.std(v)),page=page(k,N)) for k,v in sorted(byk.items())}
    p1=all(abs(tab[k]['mean']-tab[k]['page'])<0.05 for k in tab if k<=8)
    p2=all(tab[k]['std']<0.05 for k in tab if tab[k]['n']>=2)
    return dict(table=tab,P_page_mean=p1,P_shape_independent=p2,records=recs)

if __name__=='__main__':
    logf=open('run.log','w')
    def log(s): print(s); logf.write(s+'\n'); logf.flush()
    R={'L':L,'lock_sha256':open('lock.sha256').read().split()[0]}
    R['validation']={}
    for m in (1.0,0.3,0.0):
        d,tr,im=validate(m); R['validation'][str(m)]=dict(maxdiff=d,filling=tr,imag=im,PASS=bool(d<1e-10 and abs(tr-0.5)<1e-10))
        log(f"validate m={m}: maxdiff={d:.2e} filling={tr:.12f} imag={im:.1e}")
    R['T5a']={}
    for m,label in ((1.0,'gapped_m1'),(0.3,'gapped_m0.3'),(0.0,'gapless')):
        data,nz,im=run_T5a(m,log)
        models=['M_A','M_V','M_AV'] + (['M_AlogL','M_VlogL','M_A+AlogL'] if m==0 else [])
        sub=[d for d in data if d['a']>=2]
        R['T5a'][label]=dict(m=m,nzero=nz,max_imag=im,data=data,fits_all=fitall(data,models),fits_a2=fitall(sub,models),fixedV1=fixedV1(data))
        f=R['T5a'][label]['fits_all']
        log(label+': '+', '.join(f"{k} BIC={f[k]['BIC']:.1f} CV={f[k]['CV_RMSE']:.4f}" for k in models))
    R['T5b']=T5b(); log(f"T5b GHZ max dev {R['T5b']['max_abs_dev']:.2e}")
    R['T5c']=T5c(); log(f"T5c page {R['T5c']['P_page_mean']} shape {R['T5c']['P_shape_independent']}")
    json.dump(R,open('results.json','w'),indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
    log('done')
