// Reviewer's minimal forward RUP checker. Deletions are honoured for stored clauses (lazy removal); top-level units stay assigned (sound: every lemma is implied by the formula).
// usage: rup inst.cnf proof.drat ; prints VERIFIED if the empty clause is derived by unit propagation after RUP-checked lemmas.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct {int *d; int n, cap;} vec;
static void push(vec *v,int x){ if(v->n==v->cap){v->cap=v->cap?2*v->cap:4; v->d=realloc(v->d,sizeof(int)*v->cap);} v->d[v->n++]=x; }
int nv; signed char *val; // val[var]: 0 unassigned, 1 true, -1 false
int *arena; long asz=0, acap=0; // clause: [len, lits...]
vec *watch; // per literal index
int *trail, tn=0, qh=0;
static inline int li(int l){ return l>0 ? 2*l : -2*l+1; }
static inline int lv(int l){ int v=val[abs(l)]; return l>0? v : -v; }
static void assign(int l){ val[abs(l)] = l>0?1:-1; trail[tn++]=l; }
static int propagate(void){ // returns 1 on conflict
  while(qh<tn){ int l=trail[qh++]; int f=-l; vec *w=&watch[li(f)]; int j=0;
    for(int i=0;i<w->n;i++){ int c=w->d[i]; int *cl=arena+c+1; int len=arena[c]; if(len<0) continue;
      if(cl[0]==f){cl[0]=cl[1];cl[1]=f;}
      if(lv(cl[0])==1){ w->d[j++]=c; continue; }
      int found=0;
      for(int k=2;k<len;k++) if(lv(cl[k])!=-1){ int t=cl[1];cl[1]=cl[k];cl[k]=t; push(&watch[li(cl[1])],c); found=1; break; }
      if(found) continue;
      w->d[j++]=c;
      if(lv(cl[0])==-1){ for(i++;i<w->n;i++) w->d[j++]=w->d[i]; w->n=j; return 1; }
      assign(cl[0]);
    }
    w->n=j; }
  return 0; }
static int done=0;
#define HS (1<<22)
int *hhead; vec hnext_c, hnext_n; // chained: entries (clause offset, next)
static int cmpi(const void*a,const void*b){ return *(int*)a-*(int*)b; }
static unsigned hsh(int *l,int n){ unsigned s=0,x=0,p=1; for(int i=0;i<n;i++){ unsigned u=(unsigned)l[i]; s+=u; x^=u*2654435761u; p*=(2u*u+1u); } return (s*1000003u ^ x ^ p*31u) & (HS-1); }
static void hadd(int *l,int n,int c){ unsigned h=hsh(l,n); push(&hnext_c,c); push(&hnext_n,hhead[h]); hhead[h]=hnext_c.n; }
static long ndel=0, nmiss=0;
static void del_clause(int *l,int n){ static int a[1<<16], b[1<<16]; unsigned h=hsh(l,n); memcpy(a,l,sizeof(int)*n); qsort(a,n,sizeof(int),cmpi);
  for(int e=hhead[h]; e; e=hnext_n.d[e-1]){ int c=hnext_c.d[e-1]; if(arena[c]!=n) continue; memcpy(b,arena+c+1,sizeof(int)*n); qsort(b,n,sizeof(int),cmpi);
    if(!memcmp(a,b,sizeof(int)*n)){ arena[c]=-n; ndel++; return; } }
  nmiss++; }
static void add_clause(int *l,int n){ // at top level (all assignments permanent)
  // move non-false literals to front
  int m=0; for(int i=0;i<n;i++){ if(lv(l[i])==1) return; } // satisfied at top level: drop
  for(int i=0;i<n;i++) if(lv(l[i])!=-1){ int t=l[m]; l[m]=l[i]; l[i]=t; m++; }
  if(m==0){ done=1; return; }
  if(m==1){ assign(l[0]); if(propagate()) done=1; return; }
  if(asz+n+1>acap){ acap=2*acap+n+1024; arena=realloc(arena,sizeof(int)*acap); }
  long c=asz; arena[asz++]=n; memcpy(arena+asz,l,sizeof(int)*n); asz+=n;
  push(&watch[li(l[0])],(int)c); push(&watch[li(l[1])],(int)c); hadd(l,n,(int)c); }
int main(int argc,char**argv){
  FILE *f=fopen(argv[1],"r"); int nc; char buf[1<<16];
  while(fgets(buf,sizeof buf,f)){ if(buf[0]=='p'){ sscanf(buf,"p cnf %d %d",&nv,&nc); break; } }
  hhead=calloc(HS,sizeof(int)); val=calloc(nv+2,1); watch=calloc(2*nv+4,sizeof(vec)); trail=malloc(sizeof(int)*(nv+2));
  static int lits[1<<16]; int n=0,x; long read=0;
  while(fscanf(f,"%d",&x)==1){ if(x){ lits[n++]=x; } else { add_clause(lits,n); n=0; read++; if(done){ printf("conflict by UP in original formula\nVERIFIED\n"); return 0; } } }
  fclose(f); fprintf(stderr,"read %ld clauses\n",read);
  f=fopen(argv[2],"r"); long nl=0, checked=0;
  while(fgets(buf,sizeof buf,f)){
    char *p=buf; while(*p==' ')p++;
    int isd=0; if(*p=='d'){ isd=1; p++; }
    n=0; char *e; for(;;){ long v=strtol(p,&e,10); if(e==p) break; p=e; if(v==0) break; lits[n++]=(int)v; }
    if(isd){ del_clause(lits,n); continue; }
    nl++;
    // RUP check
    int mark=tn, sat=0, conflict=0;
    for(int i=0;i<n;i++){ int v=lv(lits[i]); if(v==1){ sat=1; break; } if(v==0) assign(-lits[i]); }
    if(!sat){ conflict=propagate(); if(!conflict){ printf("LEMMA %ld NOT RUP\nFAILED\n",nl); return 1; } checked++; }
    while(tn>mark){ val[abs(trail[--tn])]=0; } qh=tn;
    if(n==0){ printf("empty clause derived at lemma %ld (RUP-checked %ld lemmas, %ld deletions applied, %ld ignored)\nVERIFIED\n",nl,checked,ndel,nmiss); return 0; }
    add_clause(lits,n);
    if(done){ printf("top-level conflict after lemma %ld (RUP-checked %ld lemmas, %ld deletions applied, %ld ignored)\nVERIFIED\n",nl,checked,ndel,nmiss); return 0; }
  }
  printf("proof ended without empty clause (%ld lemmas)\nFAILED\n",nl); return 1; }
