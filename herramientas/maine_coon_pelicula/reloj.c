// El reloj de la máquina, reemplazado por el de la película (lo escribe el guion en RELOJ, en microsegundos). LD_PRELOAD.
#define _GNU_SOURCE
#include <time.h>
#include <dlfcn.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <stdlib.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/time.h>

static volatile int64_t *reloj; static int probado; static int64_t base_ns, ult, ult_real;
static int (*real_)(clockid_t, struct timespec*);
static int64_t ns_real(clockid_t c){ struct timespec t; real_(c,&t); return (int64_t)t.tv_sec*1000000000LL+t.tv_nsec; }
int clock_gettime(clockid_t c, struct timespec *t){
  if(!real_) real_=dlsym(RTLD_NEXT,"clock_gettime");
  int r=real_(c,t);
  if(c!=CLOCK_MONOTONIC && c!=CLOCK_MONOTONIC_RAW && c!=CLOCK_MONOTONIC_COARSE) return r;
  if(!probado){ probado=1; const char*p=getenv("RELOJ"); if(p){ int f=open(p,O_RDWR|O_CREAT,0644); if(f>=0){ if(ftruncate(f,8)==0){ void*m=mmap(0,8,PROT_READ,MAP_SHARED,f,0); if(m!=MAP_FAILED) reloj=m; } close(f);} } }
  if(reloj){ int64_t v=*reloj; if(v>0){
      int64_t rn=(int64_t)t->tv_sec*1000000000LL+t->tv_nsec;
      if(!base_ns) base_ns=rn-v*1000;
      if(v!=ult){ ult=v; ult_real=rn; }
      int64_t extra=rn-ult_real; if(extra>3000000) extra=3000000; if(extra<0) extra=0;   // que nunca quede del todo quieto
      int64_t n=base_ns+v*1000+extra; t->tv_sec=n/1000000000LL; t->tv_nsec=n%1000000000LL; } }
  return r;
}

// La hora de verdad (de ahí sale la estación del año), corrida DESFASE segundos.
static int (*gtod_)(struct timeval*, void*);
int gettimeofday(struct timeval *restrict t, void *restrict z){ if(!gtod_) gtod_=dlsym(RTLD_NEXT,"gettimeofday"); int r=gtod_(t,z); const char*p=getenv("DESFASE"); if(p&&t) t->tv_sec+=atol(p); return r; }
