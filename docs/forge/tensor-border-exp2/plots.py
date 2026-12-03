import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=json.load(open('results.json'))
cases=['gapped_m1','gapped_m0.3','gapless']
fig,ax=plt.subplots(2,3,figsize=(15,9))
for j,c in enumerate(cases):
    d=R['T5a'][c]['data']; A=np.array([x['A'] for x in d]); V=np.array([x['V1'] for x in d]); S=np.array([x['S'] for x in d])
    sc=ax[0,j].scatter(A,S,c=V,s=10,cmap='viridis'); ax[0,j].set_xlabel('area A (cut bonds)'); ax[0,j].set_ylabel('S (bits)'); ax[0,j].set_title(f'{c}: S vs area (colour=V1)'); plt.colorbar(sc,ax=ax[0,j])
    sc=ax[1,j].scatter(V,S,c=A,s=10,cmap='plasma'); ax[1,j].set_xlabel('V1 = a+b+c'); ax[1,j].set_ylabel('S (bits)'); ax[1,j].set_title(f'{c}: S vs V1 (colour=area)'); plt.colorbar(sc,ax=ax[1,j])
plt.tight_layout(); plt.savefig('T5a_scatter.png',dpi=110)
fig,ax=plt.subplots(1,3,figsize=(15,4.5))
for j,c in enumerate(cases):
    d=R['T5a'][c]['data']; A=np.array([x['A'] for x in d],float); V=np.array([x['V1'] for x in d],float); S=np.array([x['S'] for x in d])
    f=R['T5a'][c]['fits_all']
    for m,col in (('M_A','C0'),('M_V','C3'),('M_AV','C2')):
        co=f[m]['coef']; pred=co[0]+(co[1]*A if m!='M_V' else co[1]*V)+(co[2]*V if m=='M_AV' else 0)
        ax[j].scatter(A,S-pred,s=6,c=col,label=f"{m} BIC={f[m]['BIC']:.0f}")
    ax[j].axhline(0,c='k',lw=.5); ax[j].set_xlabel('area A'); ax[j].set_ylabel('residual (bits)'); ax[j].set_title(c); ax[j].legend(fontsize=8)
plt.tight_layout(); plt.savefig('T5a_residuals.png',dpi=110)
fig,ax=plt.subplots(1,2,figsize=(11,4.5))
cl=R['T5b']['cluster_2x2x3']; ax[0].scatter([x['A_full'] for x in cl],[x['S'] for x in cl],label='S vs area'); ax[0].scatter([x['V1'] for x in cl],[x['S'] for x in cl],marker='x',label='S vs V1')
ax[0].set_ylim(0,2); ax[0].set_title('GHZ, 12 qubits on 2x2x3: S = 1 bit always'); ax[0].set_xlabel('area or V1 of subcuboid'); ax[0].legend()
t=R['T5c']['table']; ks=sorted(int(k) for k in t); ax[1].plot(ks,[t[str(k)]['mean'] for k in ks],'o',label='Haar state, mean S'); ax[1].plot(ks,[t[str(k)]['page'] for k in ks],'-',label='Page formula')
ax[1].set_xlabel('|A| (sites)'); ax[1].set_ylabel('S (bits)'); ax[1].set_title('Random 16-qubit state: volume law'); ax[1].legend()
plt.tight_layout(); plt.savefig('T5bc.png',dpi=110)
