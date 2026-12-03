# POST-HOC / EXPLORATORY (not part of the locked test): more seeds on T3 at small k
import numpy as np, json, sys
sys.argv=['x']
exec(open('exp1.py').read().split('out = {}')[0])  # reuse helper functions only
res={}
for k in (2,4,8):
    a=[];c=[]
    for s in range(2000):
        rng=np.random.default_rng(5_000_000+k*10000+s)
        X=rng.standard_normal((k,3)); X/=np.linalg.norm(X,axis=1)[:,None]; a.append(V1(np.vstack([X,-X])))
        Y=rng.standard_normal((2*k,3)); Y/=np.linalg.norm(Y,axis=1)[:,None]; c.append(V1(Y))
    a=np.array(a);c=np.array(c); d=a.mean()-c.mean(); se=np.sqrt(a.var(ddof=1)/2000+c.var(ddof=1)/2000)
    res[k]=dict(a=a.mean(),c=c.mean(),diff=d,se=se,z=d/se); print(k,res[k])
json.dump({str(k):{kk:float(v) for kk,v in r.items()} for k,r in res.items()},open('posthoc_t3.json','w'),indent=1)
