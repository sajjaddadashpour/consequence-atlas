import sys, time, numpy as np
from common import *
n=int(sys.argv[1]); eta=float(sys.argv[2]); cap=int(float(sys.argv[3])); cnt=int(sys.argv[4])
for i in range(cnt):
    cl=gen_random(n,999,i)  # stream 999 = smoke, never used in scored runs
    L=[list(map(int,c)) for c in cl]
    r=cdcl(L,3e6)
    if r["status"]!="SAT": print(i,r["status"],r["conflicts"],round(r["secs"],2)); continue
    a=anneal(L,n,cap,seed64(n,i,999),eta)
    print(i,"SAT cdcl conf",r["conflicts"],round(r["secs"],2),"s | fms",a["solved"],a["steps"],round(a["secs"],2),"s",flush=True)
