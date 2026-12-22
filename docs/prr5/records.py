"""PRR Round 5. Reanalyse coarsened labels, never infer an unobserved jump count.
See evidence/manifest.json for paths, source and blob IDs. Python 3.10+, NumPy.
"""
from pathlib import Path
import csv, json, itertools, hashlib, io, sys
import numpy as np
base=Path(__file__).resolve().parent
def counts(x,y):
    return np.bincount(3*x+y,minlength=9).reshape(3,3)
def edge(a,b):
    return int(a @ np.roll(b,-1) - b @ np.roll(a,-1))
def area(x):
    return edge((x==0).astype('int64'),(x==2).astype('int64'))
def signmatrix():
    w=np.zeros((3,3));w[0,2]=1;w[2,0]=-1
    return w
def moments(x,C):
    # Conditional on a fixed ring of length >=3 with independent relabellings.
    # Adjacent edges share one noisy label. Other edges are independent.
    W=signmatrix()
    h=C@W@C.T; v=C@(W*W)@C.T-h*h
    i,j,k=np.roll(x,1),x,np.roll(x,-1)
    hc=np.einsum('ib,jb,bk->ijk',C@W,C,W@C.T)
    cov=hc[i,j,k]-h[i,j]*h[j,k]
    mean=h[i,j].sum()
    assert np.isclose(mean,np.linalg.det(C)*area(x),atol=1e-7)
    return mean,np.sqrt(max(0,(v[i,j]+2*cov).sum()))
def exact_tests():
    C=np.array([[.87,.10,.03],[.2,.75,.05],[.1,.1,.8]])
    x=np.array([0,2,1,0,2,1])
    w=signmatrix()
    paths=np.array(list(itertools.product(range(3),repeat=len(x))))
    weights=C[x,paths].prod(axis=1)
    scores=w[paths,np.roll(paths,-1,axis=1)].sum(axis=1)
    mu=weights@scores
    assert np.allclose([mu,np.sqrt(weights@((scores-mu)**2))],moments(x,C))
    rng=np.random.default_rng(20261221)
    for _ in range(100):
        C=rng.dirichlet([1,1,1],size=3)
        moments(rng.integers(3,size=100),C)
    assert np.isclose(np.linalg.det(.9*np.eye(3)+.1/3),.81)
    # Reversibility of a singleton indicator under an asymmetric Markov law.
    P=np.array([[.3,.3,.4],[.1,.5,.4],[.5,.2,.3]])
    pi=np.linalg.solve(np.eye(3)-P.T+np.ones((3,3)),np.ones(3))
    def prob(bits):
        r=pi
        for bit in bits:r=(r*((np.arange(3)==0)==bit))@P
        return r.sum()
    assert max(abs(prob(b)-prob(b[::-1])) for b in itertools.product([0,1],repeat=10))<1e-13
    # Duration ratios from independent exponential inspection.
    Q=P-np.eye(3); r=0.17; R=r*np.linalg.inv(r*np.eye(3)-Q)
    assert np.allclose(np.eye(3)-np.linalg.inv(R),Q/r)
def write(name,rows):
    with (base/'evidence'/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    exact_tests()
    manifest=json.loads((base/'evidence/manifest.json').read_text())
    if len(sys.argv)==2:
        source=Path(sys.argv[1])
        arr={n:np.load(source/path,allow_pickle=False) for _,n,path,_ in manifest['files']}
    else:
        arr=np.load(base/'evidence/traces.npz',allow_pickle=False)
    rows=[];diagnostic=[]
    for i,n,path,blob in json.loads((base/'evidence/manifest.json').read_text())['files']:
        x=arr[n]
        # Reconstruct the source NPY object from its losslessly archived array.
        buf=io.BytesIO();np.save(buf,x,allow_pickle=False);raw=buf.getvalue()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob
        assert x.shape==(111331,) and set(x)=={0,1,2}
        a=(x==0).astype('int64'); b=(x==2).astype('int64')
        M=counts(x,np.roll(x,-1))
        net=area(x)
        assert net==M[0,2]-M[2,0]==M[2,1]-M[1,2]==M[1,0]-M[0,1]==-area(x[::-1])
        assert (a @ np.roll(1-a,-1))==((1-a) @ np.roll(a,-1))
        blocks=[area(z) for z in np.array_split(x,20)]
        shifts={'shift_'+str(k):edge(a,np.roll(b,-k)) for k in range(-4,5)}
        c=counts(x[:-1],x[1:])
        rows.append(dict(folder=path.split('/')[1],name=n,length=len(x),open02=c[0,2],open20=c[2,0],
             closure=net-(c[0,2]-c[2,0]),net=net,positive_blocks=sum(z>0 for z in blocks),
             min_block=min(blocks),max_block=max(blocks),**shifts))
        if n.startswith('B'):
            y=arr['P'+n[1:]]; mid=len(x)//2
            C=counts(x[:mid],y[:mid]);C=C/C.sum(axis=1,keepdims=True)
            m,sd=moments(x[mid:],C)
            diagnostic.append(dict(id=n[1:],train=mid,heldout=len(x)-mid,det=round(np.linalg.det(C),6),
                dc=area(x[mid:]),predicted_rf=round(m,3),conditional_sd=round(sd,3),rf=area(y[mid:]),
                C=json.dumps(C.tolist())))
    write('currents.csv',rows);write('channel-check.csv',diagnostic)
    for z in diagnostic:print(*list(z.values())[:-1])
    print('Verified all 18 source blobs. Eighteen traces from nine runs.')
if __name__=='__main__':main()
