// Focused Metropolis Search (FMS), constant temperature. One run per call.
// clauses: m x 3 int array, literals are +-(var+1), 0 = padding (no literal).
// returns steps used (Metropolis attempts) if solved, else -1 (cap hit); assignment written to asg (0/1).
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static inline uint64_t rotl(const uint64_t x, int k){return (x<<k)|(x>>(64-k));}
typedef struct { uint64_t s[4]; } rng_t;
static uint64_t splitmix(uint64_t *x){uint64_t z=(*x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
static inline uint64_t nxt(rng_t*r){uint64_t*s=r->s;uint64_t res=rotl(s[1]*5,7)*9;uint64_t t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45);return res;}
static inline double unif(rng_t*r){return (nxt(r)>>11)*(1.0/9007199254740992.0);}
static inline uint32_t below(rng_t*r,uint32_t k){return (uint32_t)(((nxt(r)>>32)*(uint64_t)k)>>32);}

long long fms_run(int n, int m, const int *cl, double eta, long long cap, uint64_t seed, int *asg, long long *accepted)
{
  rng_t R; uint64_t sm=seed; for(int i=0;i<4;i++) R.s[i]=splitmix(&sm);
  int *occ_start=calloc(n+2,sizeof(int));
  for(int c=0;c<m;c++) for(int j=0;j<3;j++){int l=cl[3*c+j]; if(l) occ_start[abs(l)]++;}
  // occ lists for variable v (1-based): clause indices
  int tot=0; for(int v=1;v<=n+1;v++){int t=occ_start[v];occ_start[v]=tot;tot+=t;}
  int *occ=malloc((tot+1)*sizeof(int)); int *fill=calloc(n+2,sizeof(int));
  for(int c=0;c<m;c++) for(int j=0;j<3;j++){int l=cl[3*c+j]; if(l){int v=abs(l); occ[occ_start[v]+fill[v]++]=c;}}
  int *nt=calloc(m>0?m:1,sizeof(int)); int *ul=malloc((m>0?m:1)*sizeof(int)); int *pos=malloc((m>0?m:1)*sizeof(int)); int nu=0;
  for(int v=1;v<=n;v++) asg[v-1]=(int)(nxt(&R)>>63);
  for(int c=0;c<m;c++){int t=0;for(int j=0;j<3;j++){int l=cl[3*c+j]; if(l){int v=abs(l)-1; if((l>0)==(asg[v]==1)) t++;}} nt[c]=t; if(t==0){pos[c]=nu;ul[nu++]=c;} else pos[c]=-1;}
  double pw[64]; for(int d=0;d<64;d++) pw[d]=pow(eta,d);
  long long steps=0, acc=0, ret=-1;
  while(1){
    if(nu==0){ret=steps;break;}
    if(steps>=cap) break;
    steps++;
    int c=ul[below(&R,nu)];
    int lits[3],k=0; for(int j=0;j<3;j++) if(cl[3*c+j]) lits[k++]=cl[3*c+j];
    if(k==0){ret=-1;break;} // empty clause: unsatisfiable, caller should never pass this
    int l=lits[below(&R,k)]; int v=abs(l)-1;
    // delta = breaks - makes
    int br=0,mk=0;
    for(int q=occ_start[v+1]; q<occ_start[v+1]+fill[v+1]; q++){
      int cc=occ[q]; int lit=0; for(int j=0;j<3;j++) if(abs(cl[3*cc+j])==v+1) {lit=cl[3*cc+j];break;}
      int istrue=((lit>0)==(asg[v]==1));
      if(istrue){ if(nt[cc]==1) br++; } else { if(nt[cc]==0) mk++; }
    }
    int d=br-mk;
    if(d>0){ if(d>=64 || unif(&R)>=pw[d]) continue; }
    // flip
    acc++;
    for(int q=occ_start[v+1]; q<occ_start[v+1]+fill[v+1]; q++){
      int cc=occ[q]; int lit=0; for(int j=0;j<3;j++) if(abs(cl[3*cc+j])==v+1) {lit=cl[3*cc+j];break;}
      int istrue=((lit>0)==(asg[v]==1));
      if(istrue){ nt[cc]--; if(nt[cc]==0){pos[cc]=nu;ul[nu++]=cc;} }
      else { nt[cc]++; if(nt[cc]==1){int p=pos[cc];int last=ul[--nu];ul[p]=last;pos[last]=p;pos[cc]=-1;} }
    }
    asg[v]^=1;
  }
  *accepted=acc;
  free(occ_start);free(occ);free(fill);free(nt);free(ul);free(pos);
  return ret;
}
