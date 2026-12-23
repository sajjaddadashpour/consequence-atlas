"""Independent audit of PRR Edition 1, Claude F1/F3 and Grok transport, logger and redundancy.
Run with Python 3, NumPy and SciPy. No external inputs needed. Claude parameters copied
from claude_final_results.json. The separate QPC Monte Carlo sensitivity experiment
is described in the report and requires Grok's original simulation.
"""
import numpy as np

from scipy.optimize import brentq
from scipy.integrate import quad_vec
from scipy.special import expit
from math import *
DATA = {'F1_signed_logger': {'rows': [{'entropy_per_entry': 2.6666666666666665,
                                'best_K': 1.2317655439146027,
                                'TUR_cap': 1.3333333333333333,
                                'log_kw': 0.5763636957616237,
                                'log_kr': -1.3279028237307462,
                                'share_on_write': 0.4999999744146485},
                               {'entropy_per_entry': 4,
                                'best_K': 1.6771189488800566,
                                'TUR_cap': 2.0,
                                'log_kw': 0.35006459478577695,
                                'log_kr': -1.5542017023008694,
                                'share_on_write': 0.49999998403779017},
                               {'entropy_per_entry': 6,
                                'best_K': 2.0799501967551417,
                                'TUR_cap': 3.0,
                                'log_kw': -0.07159467924953962,
                                'log_kr': -1.9758609196820638,
                                'share_on_write': 0.5000000354977079},
                               {'entropy_per_entry': 8,
                                'best_K': 2.260480101814776,
                                'TUR_cap': 4.0,
                                'log_kw': -0.5411572323833244,
                                'log_kr': -2.445423495943433,
                                'share_on_write': 0.5000000073986475},
                               {'entropy_per_entry': 12,
                                'best_K': 2.3598452912451706,
                                'TUR_cap': 6.0,
                                'log_kw': -1.5254828113075294,
                                'log_kr': -3.4297492515342882,
                                'share_on_write': 0.5000000121498966},
                               {'entropy_per_entry': 16,
                                'best_K': 2.3737798583294403,
                                'TUR_cap': 8.0,
                                'log_kw': -2.5233433697052434,
                                'log_kr': -4.4276084010297065,
                                'share_on_write': 0.5000000855613559},
                               {'entropy_per_entry': 24,
                                'best_K': 2.375588615395253,
                                'TUR_cap': 12.0,
                                'log_kw': -6.092205484504715,
                                'log_kr': -4.960990892757273,
                                'share_on_write': 0.6224186339635058},
                               {'entropy_per_entry': 40,
                                'best_K': 2.2842750495334725,
                                'TUR_cap': 20.0,
                                'log_kw': -6.072613005849135,
                                'log_kr': -6.17398148563025,
                                'share_on_write': 0.7051113573311043}]},
 'F3_retention': [{'A': 4.0,
                   'K_quantum': 3.1793251207544615,
                   'closed_form': 3.181733938622339,
                   'gross_per_net_quantum': 1.1133110480828037,
                   'K_best_classical_ring': 1.999932664353686,
                   'classical_N': 199,
                   'gross_per_net_classical': 99.50335006119339,
                   'eta_break_even_vs_TUR': 0.8572,
                   'eta_break_even_vs_classical_same_eta': 0.5,
                   'eta_break_even_vs_perfect_classical': 0.85719,
                   'ratio_at_eta_0.95_vs_TUR': 1.34002459756697},
                  {'A': 6.0,
                   'K_quantum': 3.8657303199036654,
                   'closed_form': 3.8657986745551107,
                   'gross_per_net_quantum': 1.0149341078617804,
                   'K_best_classical_ring': 2.9997727536700056,
                   'classical_N': 199,
                   'gross_per_net_classical': 66.33835838282678,
                   'eta_break_even_vs_TUR': 0.93149,
                   'eta_break_even_vs_classical_same_eta': 0.5,
                   'eta_break_even_vs_perfect_classical': 0.93147,
                   'ratio_at_eta_0.95_vs_TUR': 1.068030612899376},
                  {'A': 10.0,
                   'K_quantum': 3.9974591776787167,
                   'closed_form': 3.99745920237778,
                   'gross_per_net_quantum': 1.000272420191047,
                   'K_best_classical_ring': 4.998948103640446,
                   'classical_N': 199,
                   'gross_per_net_classical': 39.80837485691835,
                   'eta_break_even_vs_TUR': None,
                   'eta_break_even_vs_classical_same_eta': 0.5,
                   'eta_break_even_vs_perfect_classical': None,
                   'ratio_at_eta_0.95_vs_TUR': 0.660491469520517}]}

def logger(S,kw,kr,f):
 W=np.zeros((8,8))
 for i in range(8):
  x,b=divmod(i,2)
  for j in [(i+2)%8,(i-2)%8]:W[i,j]=1
  rate=kw*exp((1-2*b)*S*f/2) if x==0 else kr*exp((2*b-1)*S*(1-f)/2)
  W[i,i^1]=rate
 W-=np.diag(W.sum(axis=1))
 p=np.linalg.solve(W.T+np.ones((8,8)),np.ones(8))
 j=p[0]*W[0,1]-p[1]*W[1,0]
 # Signed current across the marked write edge, including reverse jumps.
 X=np.zeros_like(W)
 X[0,1],X[1,0]=W[0,1],-W[1,0]
 one=np.ones(8)
 z=np.linalg.solve(-W+np.outer(one,p), X@one-j*one)
 D=p@abs(X)@one+2*p@X@z
 if abs(S-8/3)<1e-9:
  assert abs(j/D-1.23176554)<1e-6 and abs(j/.5-.22676)<1e-4
  print("Precision, share of classical ceiling",j/D,2*j/D/S)
 # Stationary rate of visits on which the flag changes during marked visit (sampled at independent Exp(2) exit)
 up=sum(p[i] for i in [2,6])*W[0,1]/(2+W[0,1]+W[1,0])
 down=sum(p[i] for i in [3,7])*W[1,0]/(2+W[0,1]+W[1,0])
 assert abs(j-(up-down))<1e-8
 print('S J net/return +1 -1 0',S,j,j/.5,up/.5,down/.5,1-(up+down)/.5)
def negf(e):
 a=np.diag(np.array([e+.25j,e,e,e+.25j]))-.25*(np.eye(4,k=1)+np.eye(4,k=-1))
 T=.25*abs(np.linalg.inv(a)[0,3])**2
 l,r=expit(3-e),expit(-3-e)
 return np.array([T*(l-r),T*(l*(1-l)+r*(1-r))+T*(1-T)*(l-r)**2])/(2*pi)
if __name__=='__main__':
 for a in DATA['F1_signed_logger']['rows']:
  logger(a['entropy_per_entry'],exp(np.clip(a['log_kw'],-6,9)),exp(np.clip(a['log_kr'],-6,9)),np.clip(a['share_on_write'],.0001,.9999))
 for a in DATA['F3_retention']:
  A,K,r=a['A'],a['K_quantum'],a['gross_per_net_quantum']
  ratio=lambda e:2*e/(A*(e/K+(1-e)*r))
  print('bias, eta, ratio(.95)',A,brentq(lambda e:ratio(e)-1,0,1) if ratio(1)>1 else None,ratio(.95))
  eta=np.linspace(.5,1,50001)
  target=eta/(eta/K+(1-eta)*r)
  best=np.zeros_like(eta)
  for n in range(1,200):
   u=tanh(A/(2*n))
   best=np.maximum(best,eta/(eta/(n*u)+(1-eta)/u))
  print("First grid point where a uniform ring wins",eta[best>target][:1])
  for e in [.5,.95,.99,1.]:
   k=lambda k,r:e/(e/k+(1-e)*r)
   print(e,k(K,r),max((k(n*tanh(A/(2*n)),1/tanh(A/(2*n))),n) for n in range(1,200)))
 (j,d),err=quad_vec(negf,-60,60,points=[-1,0,1],epsrel=1e-11)
 print('NEGF J,D,ratio',j,d,j/(3*d))
 K=lambda A:1/(1/tanh(A/2)-.75*tanh(A/2))
 print('4/3',brentq(lambda a:K(a)-4/3,.1,4),K(1.661))
 for rho in (0,.25,1):
  e=1-(.01+.09*rho);r=1.13088;C=6+1/.46396+2*r*log(2)
  print('corr,eta,ratio',rho,e,2*e/(C*(e/6.00286+(1-e)*r)))

 assert abs(j/(3*d)-1.55354938947)<1e-9
 print("Extra log lifetime for 99 percent survival",-log(-log(.99)))
 print("Hours of effective holding for gap ln(t_closed/t_open)")
 t=10.525*3600; p=1/(1+t/.001)
 print(1/(p/.001+(1-p)/t)/3600)
 for c in (20,100,1000):
  print("Budget",c,"first M",next(m for m in range(1,500) if (c+log(m))/m<2*7.6252-6))
