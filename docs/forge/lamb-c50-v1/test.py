from math import pi, log
mpf=float  # float64 suffices: tolerances >= 1e-12 on O(10) numbers
T={'a':mpf('-7.81874639891726'),'b':mpf('8.32168890361643'),'c':mpf('-0.45158728805038'),'d':mpf('-1.02296953256799'),
 'e':mpf('-0.77382611334296'),'f':mpf('0.23017447506705'),'g':mpf('-1.08791372244818'),'h':mpf('-0.06965814864970'),'i':mpf('-0.11745817418354')}
C50=mpf('-2.7902959994765'); VP=mpf('6.84713208299806'); LBL=mpf('-1.81868168355733')
s=sum(T.values()); print('P1 sum9',s,'diff',s-C50)
vp=T['b']+T['c']+T['d']; lb=sum(T[k] for k in 'efghi'); print('P1 VP',vp,vp-VP,' LbL',lb,lb-LBL)
r=s-T['b']; print('P1 a+c..i',r, r-mpf('-11.1119849030930'))
T2=[mpf(x) for x in ['-0.021458354622','-0.390151740487','1.012985056350','0.077245964134','2.191245641513','0.037331399526','-0.012608357732','-0.245713760916']]
s2=sum(T2); print('P1 TableII sum',s2,s2-mpf('2.648875847767'),' x pi',s2*pi,s2*pi-T['b'])
print('P2 LbL/C50 %',100*LBL/C50)
B50=mpf('-21.554506'); print('P2 B50 LbL/B50 %',100*mpf('-0.122916230')*pi/B50)
A50SE=(mpf(139)/32-2*log(2))*pi; A50=A50SE+5*pi/48; print('P2 A50',A50,' SE share %',100*A50SE/A50)
print('P2 Pi2C*pi',T2[4]*pi,' offsets % of (a)',100*T2[4]*pi/abs(T['a']))
print('P2 a+b',T['a']+T['b'],' % of b',100*(T['a']+T['b'])/T['b'])
print('P2 B50 diff/sigma',(B50-mpf('-21.55447'))/mpf('0.00013'))
# P3
al=mpf('7.2973525643e-3'); mec2=mpf('0.51099895069e6')/mpf('4.135667696e-15')
mpme=mpf('1836.152673426'); mame=mpf('7294.29954171')
def P(Z,M): return (al/pi)**3*(Z*al)**5*(1/(1+1/M))**3*mec2
PH=P(1,mpme); PHe=P(2,mame); print('P3 P(H) Hz',PH,' P(He) Hz',PHe)
# P4
print('P4 dE1S H',C50*PH,' He',C50*PHe)
print('P4 LbL H',LBL*PH,' He',LBL*PHe)
print('P4 vs CODATA est H',(C50+mpf('3.3'))*PH,' He',(C50+mpf('3.3'))*PHe)
print('P4 removed unc H',10.5*PH,' He',10.5*PHe,' He 1S-2S',10.5*PHe*7/8)
print('P4 1S-2S H',-C50*PH*7/8,' He',-C50*PHe*7/8)
print('P4 ratio to exp 10Hz',-C50*PH*7/8/10,' 11Hz',-C50*PH*7/8/11)
# P5
earl=[(mpf('-0.021458'),mpf('1e-6')),(mpf('-0.390152'),mpf('7e-6')),(mpf('1.01588'),mpf('5e-5')),(mpf('0.0773'),mpf('4e-4')),(mpf('2.1913'),mpf('4e-4')),(mpf('0.03736'),mpf('1e-5')),(mpf('-0.012610'),mpf('3e-6')),(mpf('-0.24571'),mpf('7e-5'))]
names=['Pi31C','Pi1Pi2C','Pi3C','Pi21C','Pi2C','Pi1C Pi1R','Pi21R','Pi2R']
for n,x,(e,u) in zip(names,T2,earl): print('P5',n,'nsigma',(x-e)/u,' rel%',100*(x-e)/e)
# P6/P7/P8
lam=mpf('386.15926744')
def EFS(Z,M,r): return mpf(2)/3*(Z*al)**4*(1/(1+1/M))**3*mec2*(r/lam)**2
rp=mpf('0.84075'); dnu=(C50+mpf('3.3'))*PH*mpf(7)/8
EH=EFS(1,mpme,rp); dnudr=2*EH/rp*mpf(7)/8
print('P6 E_FS(1S,H) Hz',EH,' d nu(1S-2S)/dr Hz/fm',dnudr)
print('P6 dnu(1S-2S) Hz',dnu,' implied dr_p fm',dnu/dnudr,' frac of u(rp)',dnu/dnudr/mpf('0.00064'))
nu=mpf('2466061413187035'); print('P6 dnu/nu',dnu/nu,' / u_r(Rinf)',dnu/nu/mpf('1.1e-12'))
print('P7 C50 unc on H 1S-2S Hz',10.5*PH*7/8, ' /10Hz',10.5*PH*7/8/10)
for ra,u,lab in [(mpf('1.6785'),mpf('0.0021'),'CODATA'),(mpf('1.67824'),mpf('0.00083'),'muonic He 2021')]:
    E=EFS(2,mame,ra); unc=2*E/ra*u*mpf(7)/8
    print('P8',lab,'E_FS(1S,He+) MHz',E/1e6,' 1S-2S unc kHz',unc/1e3,' ratio to 9.4 kHz',unc/9.4e3)
