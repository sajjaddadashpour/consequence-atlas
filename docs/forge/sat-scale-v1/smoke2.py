import sys, time
from common import *
from pysat.solvers import Cadical153
n=int(sys.argv[1]); cnt=int(sys.argv[2])
for i in range(cnt):
    L=[list(map(int,c)) for c in gen_random(n,999,i)]
    r=cdcl(L,2e6)
    s=Cadical153(bootstrap_with=L); t=time.perf_counter(); res=s.solve(); dt=time.perf_counter()-t
    print(n,i,"minisat",r["status"],r["conflicts"],round(r["secs"],1),"| cadical",res,round(dt,1),flush=True)
