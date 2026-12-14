import math
from scipy import stats, integrate
T={ # sample: model: (chi2, dchi2, lnZ, dlnZ, w0, wa, alpha, numass, H0str)
'Pantheon+':{'LCDM':(12390.909,0,-6244.4,0,None,None,None,0.061,'68.31^{+0.44}_{-0.36}'),
 'CPL':(12384.750,-6.159,-6247.15,-2.75,-0.85,-0.54,None,0.090,'67.47 +- 0.77'),
 'PL':(12384.970,-5.939,-6247.06,-2.66,-0.878,-0.32,0.37,0.071,'67.3^{+1.0}_{-0.68}'),
 'MPL':(12384.375,-6.54,-6247.2,-2.80,-0.845,-0.51,1.23,0.095,'67.4 +- 0.7')},
'DESY5':{'LCDM':(12634.2,0,-6364.95,0,None,None,None,0.067,'68.20^{+0.45}_{-0.36}'),
 'CPL':(12618.494,-15.706,-6364.38,0.57,-0.768,-0.80,None,0.095,'66.69 +- 0.9'),
 'PL':(12618.48,-15.720,-6364.55,0.40,-0.83,-0.37,0.452,0.068,'66.3^{+1.2}_{-0.65}'),
 'MPL':(12619.331,-14.869,-6364.57,0.38,-0.739,-0.82,2.24,0.091,'66.61^{+0.71}_{-0.63}')},
'Union3':{'LCDM':(11011.49,0,-5554.046,0,None,None,None,0.062,'68.33^{+0.45}_{-0.34}'),
 'CPL':(11002.806,-8.684,-5554.59,-0.544,-0.716,-0.92,None,0.096,'66.17^{+0.96}_{-1.1}'),
 'PL':(11001.296,-10.194,-5555.74,-1.694,-0.812,-0.396,0.488,0.068,'65.6^{+2.3}_{-1.1}'),
 'MPL':(11001.821,-9.669,-5554.73,-0.684,-0.708,-0.91,2.6,0.088,'66.61^{+0.71}_{-0.63}')}}
DM=['CPL','PL','MPL']
def V(ok): return 'SURVIVED' if ok else 'KILLED'
# P1,P2
e1=[];e2=[]
for s,d in T.items():
  for mdl in DM:
    e1.append((s,mdl,round(d[mdl][0]-d['LCDM'][0]-d[mdl][1],4)))
    e2.append((s,mdl,round(d[mdl][2]-d['LCDM'][2]-d[mdl][3],4)))
print('P1 residuals',e1); print('P1',V(all(abs(x[2])<=0.002 for x in e1)))
print('P2 residuals',e2); print('P2',V(all(abs(x[2])<=0.01 for x in e2)))
# P3
r3=[]
for s,d in T.items():
  w0,wa,al=d['PL'][4],d['PL'][5],d['PL'][6]; r3.append((s,'PL',round(al*w0,4),wa,round(al*w0-wa,4)))
  w0,wa,al=d['MPL'][4],d['MPL'][5],d['MPL'][6]; r3.append((s,'MPL',round(al*w0/2,4),wa,round(al*w0/2-wa,4)))
for x in r3: print('P3',x)
print('P3',V(all(abs(x[4])<=0.03 for x in r3)))
# P4
def wPL(z,w0,al): return w0*(1+z)**al
def wMPL(z,w0,al): a=1/(1+z); return 2*w0/(1+a**al)
def num(wf,z,*p):
  I,_=integrate.quad(lambda lx: 3*(1+wf(math.exp(lx)-1,*p)), 0, math.log(1+z), epsabs=1e-13, epsrel=1e-13, limit=200)
  return math.exp(I)
def ePL(z,w0,al): return (1+z)**3*math.exp(3*w0/al*((1+z)**al-1))
def eMPL(z,w0,al): return (1+z)**3*((1+(1+z)**al)/2)**(6*w0/al)
mx=0
for z in (0.5,2,30):
  a=num(wPL,z,-0.85,0.4); b=ePL(z,-0.85,0.4); c=num(wMPL,z,-0.85,1.2); d=eMPL(z,-0.85,1.2)
  rel=(abs(a/b-1),abs(c/d-1)); mx=max(mx,*rel); print('P4 z=%g PL num %.8e eq %.8e | MPL num %.8e eq %.8e rel %s'%(z,a,b,c,d,rel))
z=1e4; h=1e-4; L=math.log(1+z)
sl=(math.log(eMPL(math.exp(L+h)-1,-0.85,1.2))-math.log(eMPL(math.exp(L-h)-1,-0.85,1.2)))/(2*h)
print('P4 MPL slope at z=1e4 %.6f vs 3+6w0 %.6f'%(sl,3+6*-0.85))
print('P4',V(mx<1e-6 and abs(sl-(3+6*-0.85))<0.01))
# P5
ab={'Pantheon+':[0.061,0.090,0.071,0.095]}
abd={'Pantheon+':[-2.75,-2.66,-2.80],'DESY5':[0.57,0.40,0.38],'Union3':[-0.544,-1.694,-0.684]}
ok5=[T['Pantheon+'][k][7] for k in ['LCDM']+DM]==ab['Pantheon+'] and all([T[s][k][3] for k in DM]==v for s,v in abd.items())
print('P5',V(ok5))
# P6
d21,d31,d32=7.49e-5,2.513e-3,-2.484e-3
NO=math.sqrt(d21)+math.sqrt(d31)
m2=math.sqrt(-d32); m1=math.sqrt(-d32-d21); IO=m1+m2
print('P6 floors NO %.5f IO %.5f eV'%(NO,IO))
b6=[(s,k,T[s][k][7],round(T[s][k][7]-NO,4),round(IO-T[s][k][7],4)) for s in T for k in T[s]]
for x in b6: print('P6',x)
print('P6',V(all(NO<x[2]<IO for x in b6)), 'min margin above NO %.4f eV'%min(x[3] for x in b6))
# P7
desi={'Pantheon+':2.8,'DESY5':4.2,'Union3':3.8}
ok7=True
for s in T:
  for k in DM:
    dc=-T[s][k][1]; p=stats.chi2.sf(dc,2); sg=stats.norm.isf(p/2)
    tag=''
    if k=='CPL':
      tag=' DESI %.1f diff %.2f'%(desi[s],sg-desi[s]); ok7 &= abs(sg-desi[s])<=0.5
    print('P7 %s %s dchi2 %.3f p %.3e sigma %.3f%s'%(s,k,dc,p,sg,tag))
print('P7',V(ok7))
# P8
def grade(x):
  a=abs(x); return 'inconclusive' if a<1 else 'weak' if a<2.5 else 'moderate' if a<5 else 'strong'
exp8={('Pantheon+',k):'moderate' for k in DM}
exp8.update({('DESY5',k):'inconclusive' for k in DM}); exp8.update({('Union3','CPL'):'inconclusive',('Union3','MPL'):'inconclusive',('Union3','PL'):'weak'})
ok8=True
for (s,k),g in exp8.items():
  gg=grade(T[s][k][3]); ok8&= gg==g; print('P8',s,k,T[s][k][3],gg,'expected',g)
print('P8',V(ok8))
# post-hoc observation (not locked): duplicated H0 strings across panels
seen={}
for s in T:
  for k in DM:
    seen.setdefault((k,T[s][k][8]),[]).append(s)
print('POST-HOC duplicate H0 cells:',[(k,v,ss) for (k,v),ss in seen.items() if len(ss)>1])
