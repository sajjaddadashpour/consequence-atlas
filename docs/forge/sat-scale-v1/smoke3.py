import sys
from common import *
n=300
for i in [1,2,4]:
    L=[list(map(int,c)) for c in gen_random(n,999,i)]
    for s in range(3):
        a=anneal(L,n,int(1e9),seed64(n,i,999,s),0.4)
        print(i,s,a,flush=True)
