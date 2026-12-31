"""Luz de verdad para estudio.py: rebota entre las cosas, hace sombras blandas, se refleja en el piso mojado y en el oro, y desenfoca lo que queda lejos.

No toca estudio.py. Recibe lo mismo que Estudio.dibujar (los triángulos de una Escena y una camara()) y devuelve la imagen; solo cambia cómo cae la luz:

    G = [de_modelo(e, e.pose('Reposo', 0)), de_mundo(modelo_del_ring)]              # triángulos con su material: pelo, soga, satén, oro, piedra mojada...
    im = foto(1200, 1200, G, camara(...), fov=32, luces=[sol(...), farol(...)], ambiente=AMB, muestras=64, enfoque=4.2, lente=.03)

Por cada punto de la imagen tira rayos (un árbol de cajas de a cuatro, en C y con dos hilos). Al final limpia el grano sin mezclar una cara con otra.
Medidas en bloques. Colores en luz lineal.
"""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from estudio import hx, dire, vista, srgb2lin
_C = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <immintrin.h>
#include <omp.h>
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
static inline v3 mas(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 men(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 por(v3 a,float k){return V(a.x*k,a.y*k,a.z*k);} static inline v3 mul(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float pt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 cruz(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline v3 uni(v3 a){return por(a,1.0f/sqrtf(pt(a,a)+1e-20f));} static inline float cl(float x){return x<0?0:x>1?1:x;} static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float lum(v3 c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;} static inline v3 mez(v3 a,v3 b,float t){return mas(por(a,1-t),por(b,t));}
/* ------------------------------------------------ árbol de cajas */
typedef struct __attribute__((aligned(16))){float b[6][4]; int32_t h[4];}Nodo;                 /* h>=0: otro nodo; h<0: hoja (~h = paquete*4 + cuántos-1); 0x7fffffff: vacío */
typedef struct __attribute__((aligned(16))){float v[3][4],e[3][4],f[3][4]; int32_t id[4];}Tri4;
typedef struct{Nodo*N;Tri4*T;int nn,nt;void*es;float*ve;uint32_t*ix;}Arbol;
typedef struct{float lo[3],hi[3];int a,n,i,d;}N2;
typedef struct{const float*T;float*bx;float*ce;int*pe;N2*A;int na;}Ar;
static inline float area(const float*l,const float*h){float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];return x*y+y*z+z*x;}
#define NB 16
static int arma(Ar*Q,int a,int n){
  int yo=Q->na++; N2*q=Q->A+yo; float cl_[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f}; for(int k=0;k<3;k++){q->lo[k]=1e30f;q->hi[k]=-1e30f;}
  for(int i=a;i<a+n;i++){int p=Q->pe[i];const float*b=Q->bx+p*6,*c=Q->ce+p*3;for(int k=0;k<3;k++){q->lo[k]=mn(q->lo[k],b[k]);q->hi[k]=mx(q->hi[k],b[k+3]);cl_[k]=mn(cl_[k],c[k]);ch[k]=mx(ch[k],c[k]);}}
  q->a=a;q->n=n;q->i=q->d=-1; if(n<=4) return yo;
  float me=1e30f;int ej=-1,co=0;
  for(int k=0;k<3;k++){float an=ch[k]-cl_[k]; if(an<1e-9f) continue; float L[NB][3],H[NB][3];int c[NB]; for(int j=0;j<NB;j++){c[j]=0;for(int s=0;s<3;s++){L[j][s]=1e30f;H[j][s]=-1e30f;}} float es=NB*.9999f/an;
    for(int i=a;i<a+n;i++){int p=Q->pe[i],j=(int)((Q->ce[p*3+k]-cl_[k])*es);const float*b=Q->bx+p*6;c[j]++;for(int s=0;s<3;s++){L[j][s]=mn(L[j][s],b[s]);H[j][s]=mx(H[j][s],b[s+3]);}}
    float ad[NB];int nd=0;float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f}; for(int j=NB-1;j>0;j--){nd+=c[j];for(int s=0;s<3;s++){l[s]=mn(l[s],L[j][s]);h[s]=mx(h[s],H[j][s]);}ad[j]=nd?area(l,h)*((nd+3)/4):0;}
    int ni=0;for(int s=0;s<3;s++){l[s]=1e30f;h[s]=-1e30f;} for(int j=0;j<NB-1;j++){ni+=c[j];for(int s=0;s<3;s++){l[s]=mn(l[s],L[j][s]);h[s]=mx(h[s],H[j][s]);} if(!ni||ni==n) continue; float v=area(l,h)*((ni+3)/4)+ad[j+1]; if(v<me){me=v;ej=k;co=j;}} }
  int m; if(ej<0){m=a+n/2;} else { float an=ch[ej]-cl_[ej],es=NB*.9999f/an; int i=a,j=a+n-1; while(i<=j){int p=Q->pe[i]; if((int)((Q->ce[p*3+ej]-cl_[ej])*es)<=co) i++; else {int t=Q->pe[j];Q->pe[j]=p;Q->pe[i]=t;j--;}} m=i; if(m==a||m==a+n) m=a+n/2; }
  int i=arma(Q,a,m-a),d=arma(Q,m,a+n-m); q=Q->A+yo;q->i=i;q->d=d; return yo; }
static int junta(Arbol*B,Ar*Q,int r){
  int h[4],n=0; N2*q=Q->A+r; if(q->i<0){h[n++]=r;} else {h[n++]=q->i;h[n++]=q->d;}
  while(n<4){int m=-1;float ma=-1; for(int k=0;k<n;k++){N2*c=Q->A+h[k]; if(c->i<0) continue; float a=area(c->lo,c->hi); if(a>ma){ma=a;m=k;}} if(m<0) break; N2*c=Q->A+h[m]; h[m]=c->i;h[n++]=c->d;}
  int yo=B->nn++; for(int k=0;k<4;k++){ Nodo*o=B->N+yo; if(k>=n){for(int s=0;s<3;s++){o->b[s][k]=1e30f;o->b[s+3][k]=-1e30f;}o->h[k]=0x7fffffff;continue;} N2*c=Q->A+h[k]; for(int s=0;s<3;s++){o->b[s][k]=c->lo[s]-1e-5f;o->b[s+3][k]=c->hi[s]+1e-5f;}
    if(c->i<0){int p=B->nt;int cu=0; for(int i=0;i<c->n;i+=4){Tri4*t=B->T+B->nt++;cu++; for(int j=0;j<4;j++){int z=i+j<c->n?Q->pe[c->a+i+j]:-1; t->id[j]=z; const float*v=z>=0?Q->T+z*9:0; for(int s=0;s<3;s++){t->v[s][j]=v?v[s]:0;t->e[s][j]=v?v[3+s]-v[s]:0;t->f[s][j]=v?v[6+s]-v[s]:0;}}} o->h[k]=~(p*4+cu-1);}
    else {int z=junta(B,Q,h[k]);B->N[yo].h[k]=z;} } return yo; }
/* Embree, si está: se abre a mano, sin sus cabeceras */
#include <dlfcn.h>
typedef struct __attribute__((aligned(16))){float ox,oy,oz,t0,dx,dy,dz,ti,tf;uint32_t ma,id,fl;}Rayo; typedef struct __attribute__((aligned(16))){Rayo r;float nx,ny,nz,u,v;uint32_t pr,ge,in[9];}RayoG;
typedef struct __attribute__((aligned(16))){float ox[4],oy[4],oz[4],t0[4],dx[4],dy[4],dz[4],ti[4],tf[4];uint32_t ma[4],id[4],fl[4];float nx[4],ny[4],nz[4],u[4],v[4];uint32_t pr[4],ge[4],in[32];}RayoG4;          /* cuatro rayos parecidos a la vez */
static void*eD; static void*(*eEscena)(void*),*(*eGeo)(void*,int); static void(*eBuf)(void*,int,unsigned,int,const void*,size_t,size_t,size_t),(*eListoG)(void*),(*eSueltaG)(void*),(*eListo)(void*),(*eSuelta)(void*),(*eRayo)(void*,void*,void*),(*eRayo4)(const int*,void*,void*,void*),(*eTapa)(void*,void*,void*),(*eMarcas)(void*,int); static unsigned(*ePone)(void*,void*);
int embree(const char*ruta){ void*h=dlopen(ruta,RTLD_NOW|RTLD_GLOBAL); if(!h) return 0; void*(*nu)(const char*)=dlsym(h,"rtcNewDevice");
  #define S_(v,n) if(!(*(void**)&v=dlsym(h,n))) return 0
  S_(eEscena,"rtcNewScene");S_(eGeo,"rtcNewGeometry");S_(eBuf,"rtcSetSharedGeometryBuffer");S_(eListoG,"rtcCommitGeometry");S_(eSueltaG,"rtcReleaseGeometry");S_(eListo,"rtcCommitScene");S_(eSuelta,"rtcReleaseScene");S_(eRayo,"rtcIntersect1");S_(eRayo4,"rtcIntersect4");S_(eTapa,"rtcOccluded1");S_(ePone,"rtcAttachGeometry");S_(eMarcas,"rtcSetSceneFlags"); if(!nu) return 0; eD=nu(0); return eD!=0; }
static int rapido_=0; void rapido(int v){rapido_=v;}                                                     /* para filmar: uno de cada cien mil puntos cambia y tarda un diez por ciento menos */
void*arbol(int n,const float*T){
  Arbol*B=calloc(1,sizeof(Arbol)); if(n<=0) return B;
  if(eD){ B->nn=1; B->ve=malloc(sizeof(float)*(9*(size_t)n+8)); memcpy(B->ve,T,sizeof(float)*9*(size_t)n); B->ix=malloc(sizeof(uint32_t)*(3*(size_t)n+4)); for(int i=0;i<3*n;i++) B->ix[i]=i; B->es=eEscena(eD); eMarcas(B->es,rapido_?0:4); void*g=eGeo(eD,0); eBuf(g,1,0,0x9003,B->ve,0,12,3*(size_t)n); eBuf(g,0,0,0x5003,B->ix,0,12,n); eListoG(g); ePone(B->es,g); eSueltaG(g); eListo(B->es); return B; }
  Ar Q; Q.T=T; Q.bx=malloc(sizeof(float)*6*n);Q.ce=malloc(sizeof(float)*3*n);Q.pe=malloc(sizeof(int)*n);Q.A=malloc(sizeof(N2)*(2*(size_t)n+2));Q.na=0;
  for(int i=0;i<n;i++){const float*v=T+i*9;Q.pe[i]=i;for(int k=0;k<3;k++){float a=mn(v[k],mn(v[3+k],v[6+k])),b=mx(v[k],mx(v[3+k],v[6+k]));Q.bx[i*6+k]=a;Q.bx[i*6+3+k]=b;Q.ce[i*3+k]=.5f*(a+b);}}
  arma(&Q,0,n); if(posix_memalign((void**)&B->N,64,sizeof(Nodo)*(size_t)(Q.na+1))||posix_memalign((void**)&B->T,64,sizeof(Tri4)*(size_t)(n+4))) return 0; junta(B,&Q,0); free(Q.bx);free(Q.ce);free(Q.pe);free(Q.A); return B; }
void suelta(void*b){Arbol*B=b; if(!B) return; if(B->es) eSuelta(B->es); free(B->ve);free(B->ix); free(B->N);free(B->T);free(B);}
static int traza(const Arbol*B,v3 o,v3 d,float t0,float*tm,int*id,int cualquiera){
  if(!B->nn) return 0;
  if(B->es){ RayoG q; q.r=(Rayo){o.x,o.y,o.z,t0,d.x,d.y,d.z,0,*tm,0xffffffffu,0,0}; if(cualquiera){ eTapa(B->es,&q.r,0); return q.r.tf<0; } q.ge=q.pr=0xffffffffu; q.in[0]=q.in[1]=0xffffffffu; eRayo(B->es,&q,0); if(q.ge==0xffffffffu) return 0; *tm=q.r.tf; *id=(int)q.pr; return 1; }
  float ix=1/(fabsf(d.x)>1e-12f?d.x:1e-12f),iy=1/(fabsf(d.y)>1e-12f?d.y:1e-12f),iz=1/(fabsf(d.z)>1e-12f?d.z:1e-12f);
  __m128 OX=_mm_set1_ps(o.x),OY=_mm_set1_ps(o.y),OZ=_mm_set1_ps(o.z),IX=_mm_set1_ps(ix),IY=_mm_set1_ps(iy),IZ=_mm_set1_ps(iz),DX=_mm_set1_ps(d.x),DY=_mm_set1_ps(d.y),DZ=_mm_set1_ps(d.z),T0=_mm_set1_ps(t0),CE=_mm_setzero_ps(),UN=_mm_set1_ps(1);
  int nx=ix<0?3:0,ny=iy<0?4:1,nz=iz<0?5:2,fx=ix<0?0:3,fy=iy<0?1:4,fz=iz<0?2:5; int32_t pi[96]; float pt_[96]; int sp=0; float t=*tm; int hit=0; int32_t c=0;
  for(;;){
    if(c>=0){ const Nodo*q=B->N+c; __m128 a=_mm_max_ps(_mm_max_ps(_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[nx]),OX),IX),_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[ny]),OY),IY)),_mm_max_ps(_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[nz]),OZ),IZ),T0));
      __m128 b=_mm_min_ps(_mm_min_ps(_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[fx]),OX),IX),_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[fy]),OY),IY)),_mm_min_ps(_mm_mul_ps(_mm_sub_ps(_mm_load_ps(q->b[fz]),OZ),IZ),_mm_set1_ps(t)));
      int m=_mm_movemask_ps(_mm_cmple_ps(a,b)); if(m){ float ta[4]; _mm_storeu_ps(ta,a); int s0=sp; while(m){int k=__builtin_ctz(m);m&=m-1; if(q->h[k]==0x7fffffff) continue; int j=sp++; while(j>s0&&pt_[j-1]<ta[k]){pi[j]=pi[j-1];pt_[j]=pt_[j-1];j--;} pi[j]=q->h[k];pt_[j]=ta[k];} } }
    else { int z=~c,p=z>>2,cu=(z&3)+1; for(int g=0;g<cu;g++){ const Tri4*q=B->T+p+g; __m128 e0=_mm_load_ps(q->e[0]),e1=_mm_load_ps(q->e[1]),e2=_mm_load_ps(q->e[2]),f0=_mm_load_ps(q->f[0]),f1=_mm_load_ps(q->f[1]),f2=_mm_load_ps(q->f[2]);
        __m128 px=_mm_fmsub_ps(DY,f2,_mm_mul_ps(DZ,f1)),py=_mm_fmsub_ps(DZ,f0,_mm_mul_ps(DX,f2)),pz=_mm_fmsub_ps(DX,f1,_mm_mul_ps(DY,f0)); __m128 de=_mm_fmadd_ps(e0,px,_mm_fmadd_ps(e1,py,_mm_mul_ps(e2,pz))),iv=_mm_div_ps(UN,de);
        __m128 tx=_mm_sub_ps(OX,_mm_load_ps(q->v[0])),ty=_mm_sub_ps(OY,_mm_load_ps(q->v[1])),tz=_mm_sub_ps(OZ,_mm_load_ps(q->v[2])); __m128 u=_mm_mul_ps(_mm_fmadd_ps(tx,px,_mm_fmadd_ps(ty,py,_mm_mul_ps(tz,pz))),iv);
        __m128 qx=_mm_fmsub_ps(ty,e2,_mm_mul_ps(tz,e1)),qy=_mm_fmsub_ps(tz,e0,_mm_mul_ps(tx,e2)),qz=_mm_fmsub_ps(tx,e1,_mm_mul_ps(ty,e0)); __m128 v=_mm_mul_ps(_mm_fmadd_ps(DX,qx,_mm_fmadd_ps(DY,qy,_mm_mul_ps(DZ,qz))),iv),tt=_mm_mul_ps(_mm_fmadd_ps(f0,qx,_mm_fmadd_ps(f1,qy,_mm_mul_ps(f2,qz))),iv);
        __m128 ok=_mm_and_ps(_mm_and_ps(_mm_cmpge_ps(u,CE),_mm_cmpge_ps(v,CE)),_mm_and_ps(_mm_cmple_ps(_mm_add_ps(u,v),UN),_mm_and_ps(_mm_cmpgt_ps(tt,T0),_mm_cmplt_ps(tt,_mm_set1_ps(t))))); ok=_mm_and_ps(ok,_mm_cmpneq_ps(de,CE)); int m=_mm_movemask_ps(ok);
        if(m){ float ts[4]; _mm_storeu_ps(ts,tt); while(m){int k=__builtin_ctz(m);m&=m-1; if(q->id[k]>=0&&ts[k]<t){t=ts[k];*id=q->id[k];hit=1;}} if(hit&&cualquiera){*tm=t;return 1;} } } }
    do{ if(!sp){*tm=t;return hit;} sp--; c=pi[sp]; }while(pt_[sp]>t); } }
typedef struct{int h,id,hb,jb;float t,tb;}Pre;                                                        /* lo primero que toca un rayo de la cámara: en lo opaco y en lo que brilla */
static void primeros(const Arbol*S,const Arbol*B,int m,const v3*o,const v3*d,Pre*P){
  struct{int fl;unsigned ra;void*cx,*fi,*in;float mi;}ar={1<<16,0xffffffffu,0,0,0,0}; RayoG4 q; int va[4] __attribute__((aligned(16))); for(int j=0;j<4;j++){int k=j<m?j:0; va[j]=j<m?-1:0; q.ox[j]=o[k].x;q.oy[j]=o[k].y;q.oz[j]=o[k].z;q.t0[j]=1e-4f;q.dx[j]=d[k].x;q.dy[j]=d[k].y;q.dz[j]=d[k].z;q.ti[j]=0;q.tf[j]=1e9f;q.ma[j]=0xffffffffu;q.id[j]=0;q.fl[j]=0;q.pr[j]=q.ge[j]=0xffffffffu;} for(int j=0;j<32;j++) q.in[j]=0xffffffffu;
  for(int j=0;j<m;j++){P[j].h=P[j].hb=0;P[j].t=1e9f;P[j].id=P[j].jb=-1;}
  if(S->nn){ eRayo4(va,S->es,&q,&ar); for(int j=0;j<m;j++) if(q.ge[j]!=0xffffffffu){P[j].h=1;P[j].t=q.tf[j];P[j].id=(int)q.pr[j];} }
  if(B->nn){ for(int j=0;j<4;j++) q.pr[j]=q.ge[j]=0xffffffffu; eRayo4(va,B->es,&q,&ar); for(int j=0;j<m;j++) if(q.ge[j]!=0xffffffffu){P[j].hb=1;P[j].tb=q.tf[j];P[j].jb=(int)q.pr[j];} } }
/* ------------------------------------------------ azar bien repartido: Sobol de dos en dos, barajado */
static inline uint32_t rev(uint32_t x){x=((x>>1)&0x55555555u)|((x&0x55555555u)<<1);x=((x>>2)&0x33333333u)|((x&0x33333333u)<<2);x=((x>>4)&0x0f0f0f0fu)|((x&0x0f0f0f0fu)<<4);return __builtin_bswap32(x);}
static inline uint32_t lk(uint32_t x,uint32_t s){x+=s;x^=x*0x6c50b47cu;x^=x*0xb82f1e52u;x^=x*0xc7afe638u;x^=x*0x8d22f6e6u;return x;}
static inline uint32_t owen(uint32_t x,uint32_t s){return rev(lk(rev(x),s));}
static inline uint32_t h32(uint32_t x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
typedef struct{uint32_t p,i,d;}Azar;
static uint32_t SOB[4][256]; static int sob_listo=0;                                                 /* la segunda cuenta de Sobol, ya al revés y por tabla: da lo mismo que ir bit por bit y cuesta la quinta parte */
static void sob_arma(void){ if(sob_listo) return; uint32_t c=1u<<31,q[32]; for(int b=0;b<32;b++){q[b]=c;c^=c>>1;} for(int t=0;t<4;t++) for(int v=0;v<256;v++){uint32_t y=0;for(int b=0;b<8;b++) if(v>>b&1) y^=q[t*8+b]; SOB[t][v]=rev(y);} sob_listo=1; }
static inline void dos(Azar*g,float*u,float*v){ uint32_t s=h32(g->p+0x9e3779b9u*(++g->d)),i=rev(lk(rev(g->i),s)); uint32_t x=rev(lk(i,h32(s^0x51633e2du))),y=rev(lk(SOB[0][i&255]^SOB[1][i>>8&255]^SOB[2][i>>16&255]^SOB[3][i>>24],h32(s^0x68bc21ebu))); *u=(x>>8)*5.9604645e-8f; *v=(y>>8)*5.9604645e-8f; }
static float hsh(int x,int y,int z){uint32_t h=h32((uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u*3u);return (h&0xffffff)/16777215.0f;}
static float ru3(v3 p){ float fi=floorf(p.x),fj=floorf(p.y),fk=floorf(p.z),u=p.x-fi,v=p.y-fj,w=p.z-fk; u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
  const uint32_t A=374761393u,B=668265263u,C=2147483647u*3u; uint32_t b0=(uint32_t)(int)fi*A+(uint32_t)(int)fj*B+(uint32_t)(int)fk*C;                /* las ocho esquinas de una vez */
  __m256i x=_mm256_add_epi32(_mm256_set1_epi32((int)b0),_mm256_setr_epi32(0,(int)A,(int)B,(int)(A+B),(int)C,(int)(C+A),(int)(C+B),(int)(C+A+B)));
  x=_mm256_xor_si256(x,_mm256_srli_epi32(x,16)); x=_mm256_mullo_epi32(x,_mm256_set1_epi32(0x7feb352d)); x=_mm256_xor_si256(x,_mm256_srli_epi32(x,15)); x=_mm256_mullo_epi32(x,_mm256_set1_epi32((int)0x846ca68bu)); x=_mm256_xor_si256(x,_mm256_srli_epi32(x,16));
  __m256 q=_mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_and_si256(x,_mm256_set1_epi32(0xffffff))),_mm256_set1_ps(1/16777215.0f)); __m128 z0=_mm256_castps256_ps128(q),z1=_mm256_extractf128_ps(q,1),y=_mm_add_ps(_mm_mul_ps(z0,_mm_set1_ps(1-w)),_mm_mul_ps(z1,_mm_set1_ps(w)));
  __m128 a=_mm_add_ps(_mm_mul_ps(y,_mm_set1_ps(1-v)),_mm_mul_ps(_mm_movehl_ps(y,y),_mm_set1_ps(v))); float r[4]; _mm_storeu_ps(r,a); return r[0]*(1-u)+r[1]*u; }
/* ------------------------------------------------ materiales, luces y ambiente */
typedef struct{float rug,metal,capa,rcapa,espec,felpa,mojado,grano,gfre,paso,r0,r1;}Mat;               /* capa: barniz; felpa: borde suave del pelo; mojado: charcos; grano: variación de color; paso: luz que lo atraviesa (papel, oreja) */
typedef struct{float tipo,x,y,z,r,cr,cg,cb;}Luz;                                                      /* tipo 0: lejana (x,y,z = hacia ella, r = seno de su radio); 1: esfera (x,y,z = centro, r = radio, color = lo que alumbra a un bloque) */
typedef struct{ const Arbol*S,*B; const float*N,*C,*E,*NB_,*EB; const int*M; const Mat*mt; const Luz*lz; int nl; const float*am; int maxd; float recorta; const Arbol*F; const float*EF; float kf; int nm; const float*ma; int nf,ne; int cu[72]; float lx[72],ly[72],lz_[72],lr[72],le[72]; }Esc;
/* las luces, ordenadas: primero las lejanas y después las esferas, en columnas para pesarlas de a ocho */
static void ordena(Esc*S){ int nl=S->nl>64?64:S->nl,n=0; for(int v=0;v<2;v++){ for(int i=0;i<nl;i++){ const Luz*L=S->lz+i; if((L->tipo<.5f)!=(v==0)) continue; S->cu[n]=i;S->lx[n]=L->x;S->ly[n]=L->y;S->lz_[n]=L->z;S->lr[n]=L->r;S->le[n]=.2126f*L->cr+.7152f*L->cg+.0722f*L->cb;n++; } if(v==0) S->nf=n; } S->ne=n; for(int i=n;i<72;i++){S->lx[i]=S->ly[i]=S->lz_[i]=1e6f;S->lr[i]=.01f;S->le[i]=0;S->cu[i]=0;} }
/* marcas del piso: 12 números cada una: tipo, x, z, dx, dz, a, b, lleno, cuánto, r, g, b. tipo 0 círculo (a = radio), 1 franja (a = largo, b = medio ancho), 2 rayos (dx = giro, dz = desde, a = hasta, b = medio ancho, 8), 3 aro (de b a a), 4 abanico (a = radio, b = medio ángulo) */
static inline float ba(float x,float w){ return cl(.5f+x/w); }
static v3 marcas(const Esc*S,v3 p){ v3 s=V(0,0,0); for(int i=0;i<S->nm;i++){ const float*m=S->ma+i*12; if(m[8]<=0) continue; float x=p.x-m[1],z=p.z-m[2],r=sqrtf(x*x+z*z),in=0,bo=0,ll=0; int t=(int)m[0]; const float g=.030f,f=.012f;
    if(t==0){ if(r>m[5]+.05f) continue; in=ba(m[5]-r,f); bo=in*ba(r-m[5]+g,f); ll=in*ba(m[5]*m[7]-r,f*2); }
    else if(t==3){ if(r>m[5]+.05f) continue; in=ba(m[5]-r,f)*ba(r-m[6],f); bo=in*mx(ba(r-m[5]+g,f),ba(m[6]+g-r,f)); ll=in*ba(m[6]+(m[5]-m[6])*m[7]-r,f*2); }
    else { float d=0,w=0,L=m[5],b=m[6],l0=0;
      if(t==1){ d=x*m[3]+z*m[4]; w=fabsf(x*m[4]-z*m[3]); }
      else if(t==2){ float a=atan2f(x,z)-m[3],q=.78539816f; a-=q*roundf(a/q); d=r*cosf(a); w=fabsf(r*sinf(a)); l0=m[4]; b=m[6]*(1-.55f*cl((d-l0)/(L-l0))); }
      else { float a=fabsf(atan2f(x*m[4]-z*m[3],x*m[3]+z*m[4])); d=r; w=r*a; b=r*m[6]; if(a>m[6]+.3f) continue; }
      if(d<l0-.05f||d>L+.05f||w>b+.05f) continue; in=ba(L-d,f)*ba(d-l0,f)*ba(b-w,f); bo=in*mx(ba(w-b+g,f),mx(ba(d-L+g,f),ba(l0+g-d,f))); ll=in*ba(l0+(L-l0)*m[7]-d,f*2); }
    float v=m[8]*(bo*1.15f+(in-bo)*(.16f+.34f*ll)); s=mas(s,por(V(m[9],m[10],m[11]),v)); } return s; }
/* ambiente: 0-2 arriba, 3-5 horizonte, 6-8 abajo, 9-11 hacia dónde está lo encendido, 12-14 su color, 15 qué tan cerrado, 16-18 neblina, 19 cuánta, 20 desde dónde */
static v3 aire(const Esc*S,v3 d){ const float*a=S->am; float y=d.y; v3 c; if(y>=0){float t=powf(y,.6f);c=mez(V(a[3],a[4],a[5]),V(a[0],a[1],a[2]),t);} else {float t=powf(-y,.5f);c=mez(V(a[3],a[4],a[5]),V(a[6],a[7],a[8]),t);} float g=mx(0,d.x*a[9]+d.y*a[10]+d.z*a[11]); return mas(c,por(V(a[12],a[13],a[14]),powf(g,a[15]))); }
static inline void base(v3 n,v3*a,v3*b){ float s=n.z>=0?1.0f:-1.0f,q=-1.0f/(s+n.z),r=n.x*n.y*q; *a=V(1+s*n.x*n.x*q,s*r,-s*n.x); *b=V(r,s+n.y*n.y*q,-n.y); }
static inline v3 coseno(v3 n,float u,float v){ float r=sqrtf(u),f=6.2831853f*v; v3 a,b; base(n,&a,&b); return uni(mas(mas(por(a,r*cosf(f)),por(b,r*sinf(f))),por(n,sqrtf(mx(0,1-u))))); }
static v3 brillo_h(v3 n,v3 w,float al,float u,float v){                                                /* normal de microcara a la vista (Heitz) */
  v3 a,b; base(n,&a,&b); v3 V_=V(pt(w,a),pt(w,b),pt(w,n)); v3 Vh=uni(V(al*V_.x,al*V_.y,V_.z)); float l=Vh.x*Vh.x+Vh.y*Vh.y; v3 T1=l>1e-9f?por(V(-Vh.y,Vh.x,0),1/sqrtf(l)):V(1,0,0),T2=cruz(Vh,T1);
  float r=sqrtf(u),f=6.2831853f*v,t1=r*cosf(f),t2=r*sinf(f),s=.5f*(1+Vh.z); t2=(1-s)*sqrtf(mx(0,1-t1*t1))+s*t2; v3 Nh=mas(mas(por(T1,t1),por(T2,t2)),por(Vh,sqrtf(mx(0,1-t1*t1-t2*t2)))); v3 H=uni(V(al*Nh.x,al*Nh.y,mx(1e-6f,Nh.z))); return uni(mas(mas(por(a,H.x),por(b,H.y)),por(n,H.z))); }
static inline float G1(float c,float al){ float a2=al*al; return 2*c/(c+sqrtf(a2+(1-a2)*c*c)+1e-9f); }
static v3 directa(const Esc*S,Azar*g,v3 p,v3 n,int cu,float paso){                                       /* lo que llega de las luces, sin el color de la cosa */
  float w[80] __attribute__((aligned(32))),tot=0; int nl=S->ne; for(int i=0;i<S->nf;i++){ float c=S->lx[i]*n.x+S->ly[i]*n.y+S->lz_[i]*n.z; c=paso>0?mx(c,-c*paso):c; w[i]=S->le[i]*mx(0,c*.92f+.08f+S->lr[i]*.5f); tot+=w[i]; }
  { __m256 PX=_mm256_set1_ps(p.x),PY=_mm256_set1_ps(p.y),PZ=_mm256_set1_ps(p.z),NX=_mm256_set1_ps(n.x),NY=_mm256_set1_ps(n.y),NZ=_mm256_set1_ps(n.z),CE=_mm256_setzero_ps(),MP=_mm256_set1_ps(-paso),A=_mm256_set1_ps(.92f),B=_mm256_set1_ps(.08f),ME=_mm256_set1_ps(.5f),UN=_mm256_set1_ps(1),EP=_mm256_set1_ps(1e-9f);
    for(int i=S->nf;i<nl;i+=8){ __m256 x=_mm256_sub_ps(_mm256_loadu_ps(S->lx+i),PX),y=_mm256_sub_ps(_mm256_loadu_ps(S->ly+i),PY),z=_mm256_sub_ps(_mm256_loadu_ps(S->lz_+i),PZ),r=_mm256_loadu_ps(S->lr+i),d2=_mm256_fmadd_ps(x,x,_mm256_fmadd_ps(y,y,_mm256_mul_ps(z,z)));
      __m256 c=_mm256_div_ps(_mm256_fmadd_ps(x,NX,_mm256_fmadd_ps(y,NY,_mm256_mul_ps(z,NZ))),_mm256_sqrt_ps(_mm256_add_ps(d2,EP))),k=_mm256_div_ps(UN,_mm256_max_ps(d2,_mm256_mul_ps(r,r))); if(paso>0) c=_mm256_max_ps(c,_mm256_mul_ps(c,MP));
      __m256 v=_mm256_mul_ps(_mm256_mul_ps(_mm256_loadu_ps(S->le+i),k),_mm256_max_ps(CE,_mm256_fmadd_ps(c,A,_mm256_fmadd_ps(_mm256_mul_ps(r,_mm256_sqrt_ps(k)),ME,B)))); _mm256_storeu_ps(w+i,v); } for(int i=S->nf;i<nl;i++) tot+=w[i]; }
  v3 s=V(0,0,0); if(tot<=1e-9f) return s;
  for(int m=0;m<cu;m++){ float a,b,c,d; dos(g,&a,&b); dos(g,&c,&d); float x=(a+m)/cu*tot; int i=0; while(i<nl-1&&x>=w[i]){x-=w[i];i++;} if(w[i]<=0) continue; const Luz*L=S->lz+S->cu[i]; float pr=w[i]/tot*cu; v3 dl; float far=1e6f,k;
    if(L->tipo<.5f){ v3 u,v,q=V(L->x,L->y,L->z); base(q,&u,&v); float r=L->r*sqrtf(c),f=6.2831853f*d; dl=uni(mas(q,mas(por(u,r*cosf(f)),por(v,r*sinf(f))))); k=1; }
    else { v3 q=V(L->x-p.x,L->y-p.y,L->z-p.z); float d2=pt(q,q),di=sqrtf(d2); v3 z=por(q,1/di),u,v; base(z,&u,&v); float r=L->r*sqrtf(c),f=6.2831853f*d; v3 o=mas(q,mas(por(u,r*cosf(f)),por(v,r*sinf(f)))); far=sqrtf(pt(o,o)); dl=por(o,1/far); far-=1e-3f; k=1/mx(d2,L->r*L->r*.5f); }
    float co=pt(dl,n); float f=1; if(co<=0){ if(paso<=0) continue; co=-co; f=paso; }
    v3 o=mas(p,por(n,(pt(dl,n)>0?1:-1)*1.2e-3f)); int id; float t=far; if(traza(S->S,o,dl,1e-4f,&t,&id,1)) continue; s=mas(s,por(V(L->cr,L->cg,L->cb),k*co*f/pr)); }
  return s; }
static v3 luces_vistas(const Esc*S,v3 d,float al){                                                      /* las luces lejanas, en un reflejo: un disco de borde blando */
  v3 s=V(0,0,0); for(int i=0;i<S->nl;i++){ const Luz*L=S->lz+i; if(L->tipo>.5f) continue; float c=L->x*d.x+L->y*d.y+L->z*d.z; if(c<=0) continue; float se=sqrtf(mx(0,1-c*c)),r=L->r+.02f+al*.25f; float k=cl((r-se)/(r*.45f)); if(k>0) s=mas(s,por(V(L->cr,L->cg,L->cb),k*k*(3-2*k)*mn(9.0f,.30f/(r*r)))); } return s; }
typedef struct{v3 dif,esp,emi,alb,nor;float z,alfa;int id;}Muestra;
static void camino(const Esc*S,Azar*g,v3 o,v3 d,Muestra*R,int solo,const Pre*pre){
  memset(R,0,sizeof *R); v3 be=V(1,1,1); int modo=0; float al_=0; const float*am=S->am;                 /* modo 0: directo a la cámara; 1: llegó por brillo; 2: por rebote difuso */
  v3 L=V(0,0,0); int lob=0; v3 alb0=V(1,1,1); float fe=1;
  for(int k=0;;k++){
    float t=1e9f,t2; int id=-1,j=-1,h,hb=0; if(k==0&&pre){ h=pre->h;t=pre->t;id=pre->id;hb=pre->hb;t2=pre->tb;j=pre->jb; } else { h=traza(S->S,o,d,1e-4f,&t,&id,0); if(modo<2&&S->B->nn){ t2=t; hb=traza(S->B,o,d,1e-4f,&t2,&j,0); } } if(hb){ { v3 e=V(S->EB[j*3],S->EB[j*3+1],S->EB[j*3+2]);
        if(k==0){ float ne=exp2f(-mx(0,t2-am[20])*am[19]); R->emi=mas(por(e,ne),por(V(am[16],am[17],am[18]),1-ne)); R->alfa=1;R->z=t2;R->nor=V(S->NB_[j*3],S->NB_[j*3+1],S->NB_[j*3+2]);R->id=-2-j;return; } L=mas(L,mul(be,e)); break; } }
    if(!h){ if(k==0){R->alfa=0;R->z=1e9f;return;} v3 a; float t3=1e9f; int j3; if(modo==1&&S->F&&S->F->nn&&traza(S->F,o,d,1e-3f,&t3,&j3,0)) a=por(V(S->EF[j3*3],S->EF[j3*3+1],S->EF[j3*3+2]),S->kf); else a=aire(S,d); if(modo==1) a=mas(a,luces_vistas(S,d,al_)); L=mas(L,mul(be,a)); break; }
    v3 p=mas(o,por(d,t)),n=V(S->N[id*3],S->N[id*3+1],S->N[id*3+2]); if(pt(n,d)>0) n=por(n,-1); const Mat*m=S->mt+S->M[id]; v3 a=V(S->C[id*3],S->C[id*3+1],S->C[id*3+2]),e=V(S->E[id*3],S->E[id*3+1],S->E[id*3+2]); float ru=m->rug,ca=m->capa,rc=m->rcapa;
    if(m->grano>0){ float q=ru3(por(p,m->gfre))*.6f+ru3(por(p,m->gfre*2.7f))*.4f-.5f; a=por(a,1+m->grano*2*q); }
    if(m->mojado>0&&n.y>.5f){ float q=ru3(V(p.x*1.7f+3,p.y*3,p.z*1.7f))*.60f+ru3(V(p.x*4.6f,7,p.z*4.6f+9))*.28f+ru3(V(p.x*13,3,p.z*13))*.12f; float w=cl((q-.60f+m->mojado*.34f)*5.5f); w=w*w*(3-2*w); a=por(a,1-.42f*w); ca=mx(ca,w); rc=.05f+.22f*(1-w); ru=mn(ru,.75f-.25f*w); float s=(1-w)*.05f+.006f; v3 q3=V(ru3(V(p.x*21,1,p.z*21))-.5f,0,ru3(V(p.x*21+50,9,p.z*21))-.5f); n=uni(mas(n,por(q3,s))); }
    v3 w=por(d,-1); float nv=mn(1,mx(1e-3f,pt(n,w))); if(m->felpa>0){ float q=mx(0,1-nv); q=q*q*sqrtf(q); a=mas(a,por(V(.30f,.33f,.52f),m->felpa*q)); }
    if(S->nm&&n.y>.5f&&p.y<.014f&&modo<2) e=mas(e,marcas(S,p));
    if(k==0){ fe=exp2f(-mx(0,t-am[20])*am[19]); R->alfa=1;R->z=t;R->nor=n;R->id=id;R->alb=a; R->emi=mas(por(e,fe),por(V(am[16],am[17],am[18]),1-fe)); if(solo) return; }
    else if(e.x+e.y+e.z>0) L=mas(L,mul(be,modo==2?por(e,.6f):e));
    float f5=1-nv; f5=f5*f5*f5*f5*f5; float Fc=ca*(.045f+.955f*f5),Fs=m->espec*(.04f+.96f*f5*(1-ru)); v3 F0=mas(a,por(men(V(1,1,1),a),f5)); float wc=Fc,wm=(1-Fc)*m->metal*lum(F0),ws=(1-Fc)*(1-m->metal)*Fs,wd=(1-Fc)*(1-m->metal)*(1-Fs)*mx(.05f,lum(a)); float su=wc+wm+ws+wd; if(su<1e-6f) break;
    float pc=wc/su,pm=wm/su,ps=ws/su,pd=wd/su; if(k==0&&pd>0){ float mi=.10f; if(wc>0) pc=mx(pc,mi+.12f); if(wm>0) pm=mx(pm,mi); if(ws>.004f) ps=mx(ps,mi); pd=mx(pd,.35f); float z=1/(pc+pm+ps+pd); pc*=z;pm*=z;ps*=z;pd*=z; }
    float u,v,x,y; dos(g,&u,&v); dos(g,&x,&y); int q=u<pc?0:u<pc+pm?1:u<pc+pm+ps?2:3; if(k==0) lob=q==3?1:2;
    if(q==3){ v3 ka=por(a,(1-Fc)*(1-m->metal)*(1-Fs)/pd); if(k==0){ alb0=a; be=V((1-Fc)*(1-m->metal)*(1-Fs)/pd,(1-Fc)*(1-m->metal)*(1-Fs)/pd,(1-Fc)*(1-m->metal)*(1-Fs)/pd); } else be=mul(be,ka);
      L=mas(L,mul(be,directa(S,g,p,n,k==0?2:1,m->paso))); v3 nn=n; if(m->paso>0&&v<m->paso*.5f) nn=por(n,-1); d=coseno(nn,x,y); o=mas(p,por(nn,1.2e-3f)); modo=2; al_=1; }
    else { float r=q==0?rc:ru; float al=mx(.0015f,r*r); if(modo==2) al=mx(al,.12f); v3 H=brillo_h(n,w,al,x,y); v3 r_=men(por(H,2*pt(w,H)),w); if(pt(r_,n)<=1e-3f) break; float wh=mx(0,pt(w,H)),fh=1-wh; fh=fh*fh*fh*fh*fh; float G=G1(pt(r_,n),al); v3 F;
      if(q==0) F=por(V(1,1,1),ca*(.045f+.955f*fh)*G/pc); else if(q==1) F=por(mas(a,por(men(V(1,1,1),a),fh)),(1-Fc)*m->metal*G/pm); else F=por(V(1,1,1),(1-Fc)*(1-m->metal)*m->espec*(.04f+.96f*fh*(1-ru))*G/ps); be=mul(be,F); d=r_; o=mas(p,por(n,1.2e-3f)); if(modo<2) modo=1; al_=al; }
    if(k+1>=S->maxd) break; if(k>=1){ float z=mn(.95f,mx(be.x,mx(be.y,be.z))); float a1,b1; dos(g,&a1,&b1); if(a1>=z) break; be=por(be,1/z); } }
  if(!(L.x>=0&&L.x<1e8f&&L.y>=0&&L.y<1e8f&&L.z>=0&&L.z<1e8f)) return; float mm=mx(L.x,mx(L.y,L.z)); if(mm>S->recorta) L=por(L,S->recorta/mm); L=por(L,fe); if(lob==1) R->dif=L; else R->esp=L; }
/* cámara: 0-2 lugar, 3-5 derecha, 6-8 arriba, 9-11 adelante, 12 foco en puntos, 13 lente, 14 a qué distancia enfoca */
void rayos(int W,int H,int spp,const float*C,void*sol,void*bri,const float*N,const float*CO,const float*EM,const int*MA,const float*mats,const float*NB_,const float*EB,int nl,const float*lz,const float*am,int maxd,float recorta,int semilla,
           float*Dif,float*Esp,float*Emi,float*Alb,float*Nor,float*Z,float*Al,float*Var,void*cie,const float*EF,float kf,int npc,int desde,int nm,const float*ma){
  Esc S={sol,bri,N,CO,EM,NB_,EB,MA,(const Mat*)mats,(const Luz*)lz,nl,am,maxd,recorta,cie,EF,kf,nm,ma}; ordena(&S); sob_arma(); unsigned mx_=_mm_getcsr(); if(npc<=0||npc>spp) npc=spp; v3 o0=V(C[0],C[1],C[2]),r=V(C[3],C[4],C[5]),u=V(C[6],C[7],C[8]),f=V(C[9],C[10],C[11]);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<H;y++){ _mm_setcsr(mx_|0x8040); for(int x=0;x<W;x++){ int k=y*W+x; v3 D=V(0,0,0),E=V(0,0,0),M=V(0,0,0),A=V(0,0,0),n=V(0,0,0); float z=0,al=0,s1=0,s2=0; int nd=0;
    for(int i0=0;i0<spp;i0+=4){ int m=spp-i0<4?spp-i0:4; Azar gg[4]; v3 oo[4],dd[4]; Pre pp[4]; for(int j=0;j<m;j++){ int i=i0+j; Azar g={h32(k*2654435761u^semilla),(uint32_t)(i+desde),0}; float a,b,c,e; dos(&g,&a,&b); dos(&g,&c,&e);
      float fx=a<.5f?sqrtf(2*a)-1:1-sqrtf(2-2*a),fy=b<.5f?sqrtf(2*b)-1:1-sqrtf(2-2*b); float px=(x+.5f+fx*.85f-W*.5f)/C[12],py=-(y+.5f+fy*.85f-H*.5f)/C[12]; v3 d=mas(f,mas(por(r,px),por(u,py))); v3 o=o0;
      if(C[13]>0){ float q=sqrtf(c)*C[13],w=6.2831853f*e; v3 l=mas(por(r,q*cosf(w)),por(u,q*sinf(w))); o=mas(o0,l); d=men(por(d,C[14]),l); } gg[j]=g; oo[j]=o; dd[j]=uni(d); }
      if(eD) primeros(sol,bri,m,oo,dd,pp);
      for(int j=0;j<m;j++){ int i=i0+j; Muestra R; camino(&S,gg+j,oo[j],dd[j],&R,i>=npc,eD?pp+j:0);
      if(i<npc){D=mas(D,R.dif);E=mas(E,R.esp); if(R.alfa>0&&R.id>=0) nd++;}M=mas(M,R.emi);A=mas(A,R.alb);n=mas(n,R.nor); al+=R.alfa; if(R.alfa>0) z+=R.z; if(i<npc){float q=lum(R.dif)+lum(R.esp); s1+=q;s2+=q*q;} } }
    float iv=1.0f/spp,ic=1.0f/npc,id=nd?1.0f/nd:0; float*p; p=Dif+k*3;p[0]=D.x*id;p[1]=D.y*id;p[2]=D.z*id; p=Esp+k*3;p[0]=E.x*ic;p[1]=E.y*ic;p[2]=E.z*ic; p=Emi+k*3;p[0]=M.x*iv;p[1]=M.y*iv;p[2]=M.z*iv; p=Alb+k*3;p[0]=A.x*iv;p[1]=A.y*iv;p[2]=A.z*iv; p=Nor+k*3;p[0]=n.x*iv;p[1]=n.y*iv;p[2]=n.z*iv;
    Z[k]=al>0?z/al:1e9f; Al[k]=al*iv; Var[k]=nd||al<=0?(npc>1?mx(0,s2*ic-s1*ic*s1*ic)*ic+(npc<4?.02f*s1*ic*s1*ic:0):s1*s1*.5f):-1; } _mm_setcsr(mx_); } }
/* e a la menos x, con cuatro cifras, de a ocho */
static inline __m256 exm(__m256 x){ __m256 y=_mm256_mul_ps(x,_mm256_set1_ps(-1.44269504f)); __m256i i=_mm256_cvttps_epi32(_mm256_sub_ps(y,_mm256_set1_ps(1))); __m256 f=_mm256_sub_ps(y,_mm256_cvtepi32_ps(i)),k=_mm256_castsi256_ps(_mm256_slli_epi32(_mm256_add_epi32(i,_mm256_set1_epi32(127)),23));
  return _mm256_mul_ps(k,_mm256_fmadd_ps(f,_mm256_fmadd_ps(f,_mm256_fmadd_ps(f,_mm256_set1_ps(.07809985f),_mm256_set1_ps(.22606716f)),_mm256_set1_ps(.69583282f)),_mm256_set1_ps(1))); }
/* limpia el grano: promedia con los vecinos de la misma cara y la misma profundidad, cada vez más lejos. De a ocho puntos, con un margen vacío alrededor para no preguntar por los bordes */
void limpia(int W,int H,int vueltas,const float*Nor,const float*Z,const float*Al,float*I,float*Var,float*T,float*TV,float sl,float sn){
  static const float h[3]={.375f,.25f,.0625f}; const int M=(2<<vueltas)+8,P=W+2*M,Q=H+2*M; const size_t n=(size_t)P*Q; float*B=malloc(sizeof(float)*n*10),*Lu=B,*R=B+n,*G=B+2*n,*A=B+3*n,*X=B+4*n,*Y=B+5*n,*N=B+6*n,*D=B+7*n,*L=B+8*n,*U=B+9*n; memset(B,0,sizeof(float)*n*10); for(size_t k=0;k<n;k++) U[k]=-1;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ int k=y*W+x; size_t q=(size_t)(y+M)*P+x+M; X[q]=Nor[k*3];Y[q]=Nor[k*3+1];N[q]=Nor[k*3+2];D[q]=Z[k];L[q]=Al[k]; }
  const __m256 CE=_mm256_setzero_ps(),SG=_mm256_set1_ps(-0.0f),UN=_mm256_set1_ps(1),SN=_mm256_set1_ps(sn),CU=_mm256_set1_ps(4),NU=_mm256_set1_ps(9);
  #define AB(x) _mm256_andnot_ps(SG,x)
  #define LE(p) _mm256_loadu_ps(p)
  for(int v=0;v<vueltas;v++){ int s=1<<v;
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++) for(int x=0;x<W;x++){ int k=y*W+x; size_t q=(size_t)(y+M)*P+x+M; R[q]=I[k*3];G[q]=I[k*3+1];A[q]=I[k*3+2];U[q]=Var[k];Lu[q]=.2126f*I[k*3]+.7152f*I[k*3+1]+.0722f*I[k*3+2]; }
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++) for(int x=0;x<W;x+=8){ size_t k=(size_t)(y+M)*P+x+M; __m256 al=LE(L+k),vi=_mm256_cmp_ps(al,CE,_CMP_GT_OQ); int m=_mm256_movemask_ps(vi),nn=W-x<8?W-x:8; float o[5][8];
      __m256 r=LE(R+k),g=LE(G+k),a=LE(A+k),u=LE(U+k),c0=r,c1=g,c2=a,cv=u;
      if(m){ __m256 va=CE,wv=CE; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ __m256 q=LE(U+k+j*P+i),w=_mm256_and_ps(_mm256_cmp_ps(q,CE,_CMP_GE_OQ),_mm256_set1_ps((i?1:2)*(j?1:2))); va=_mm256_fmadd_ps(q,w,va); wv=_mm256_add_ps(wv,w); } va=_mm256_and_ps(_mm256_cmp_ps(wv,CE,_CMP_GT_OQ),_mm256_div_ps(va,_mm256_max_ps(wv,UN)));
        __m256 li=LE(Lu+k),il=_mm256_and_ps(_mm256_cmp_ps(u,CE,_CMP_GE_OQ),_mm256_div_ps(UN,_mm256_fmadd_ps(_mm256_set1_ps(sl),_mm256_sqrt_ps(_mm256_max_ps(va,CE)),_mm256_fmadd_ps(_mm256_set1_ps(.01f),li,_mm256_set1_ps(1e-4f)))));
        __m256 z=LE(D+k),nx=LE(X+k),ny=LE(Y+k),nz=LE(N+k),gz=_mm256_fmadd_ps(_mm256_set1_ps(.004f),z,_mm256_set1_ps(1e-4f)); { const int ve[4]={-1,1,-P,P}; for(int e=0;e<4;e++) gz=_mm256_max_ps(gz,_mm256_and_ps(_mm256_cmp_ps(LE(L+k+ve[e]),_mm256_set1_ps(.99f),_CMP_GT_OQ),_mm256_min_ps(_mm256_set1_ps(.05f),AB(_mm256_sub_ps(LE(D+k+ve[e]),z))))); } gz=_mm256_div_ps(UN,_mm256_mul_ps(gz,_mm256_set1_ps(s*1.5f)));
        __m256 sw=CE,sv=CE; c0=c1=c2=CE; for(int j=-2;j<=2;j++) for(int i=-2;i<=2;i++){ size_t q=k+(ptrdiff_t)j*s*P+i*s; __m256 aq=LE(L+q),uq=LE(U+q),ok=_mm256_and_ps(_mm256_cmp_ps(aq,CE,_CMP_GT_OQ),_mm256_cmp_ps(uq,CE,_CMP_GE_OQ)),w=_mm256_set1_ps(h[abs(i)]*h[abs(j)]);
          if(i||j){ __m256 dx=_mm256_sub_ps(nx,LE(X+q)),dy=_mm256_sub_ps(ny,LE(Y+q)),dz=_mm256_sub_ps(nz,LE(N+q)),dn=_mm256_fmadd_ps(dx,dx,_mm256_fmadd_ps(dy,dy,_mm256_mul_ps(dz,dz))); __m256 ex=_mm256_fmadd_ps(dn,SN,_mm256_mul_ps(AB(_mm256_sub_ps(LE(D+q),z)),_mm256_mul_ps(gz,_mm256_set1_ps(1.0f/(abs(i)+abs(j)))))); ex=_mm256_fmadd_ps(AB(_mm256_sub_ps(LE(Lu+q),li)),il,ex); ex=_mm256_fmadd_ps(AB(_mm256_sub_ps(aq,al)),CU,ex); ok=_mm256_and_ps(ok,_mm256_cmp_ps(ex,NU,_CMP_LE_OQ)); w=_mm256_mul_ps(w,exm(_mm256_min_ps(ex,NU))); }
          w=_mm256_and_ps(w,ok); c0=_mm256_fmadd_ps(LE(R+q),w,c0);c1=_mm256_fmadd_ps(LE(G+q),w,c1);c2=_mm256_fmadd_ps(LE(A+q),w,c2); sw=_mm256_add_ps(sw,w); sv=_mm256_fmadd_ps(_mm256_mul_ps(uq,w),w,sv); }
        __m256 si=_mm256_and_ps(vi,_mm256_cmp_ps(sw,_mm256_set1_ps(1e-6f),_CMP_GT_OQ)),iv=_mm256_div_ps(UN,_mm256_max_ps(sw,_mm256_set1_ps(1e-9f))); c0=_mm256_blendv_ps(r,_mm256_mul_ps(c0,iv),si);c1=_mm256_blendv_ps(g,_mm256_mul_ps(c1,iv),si);c2=_mm256_blendv_ps(a,_mm256_mul_ps(c2,iv),si);cv=_mm256_blendv_ps(u,_mm256_mul_ps(sv,_mm256_mul_ps(iv,iv)),si); }
      _mm256_storeu_ps(o[0],c0);_mm256_storeu_ps(o[1],c1);_mm256_storeu_ps(o[2],c2);_mm256_storeu_ps(o[3],cv); size_t t=(size_t)y*W+x; for(int e=0;e<nn;e++){ T[(t+e)*3]=o[0][e];T[(t+e)*3+1]=o[1][e];T[(t+e)*3+2]=o[2][e];TV[t+e]=o[3][e]; } }
    memcpy(I,T,sizeof(float)*3*W*H); memcpy(Var,TV,sizeof(float)*W*H); } free(B); }
/* para filmar: dónde estaba en el cuadro anterior lo que se ve en cada punto. MV: x, y, z de antes, normal de antes y cuánto giró */
void movim(int W,int H,const float*C,const float*Q,void*sol,void*bri,const float*T,const float*P,float*MV){ v3 o=V(C[0],C[1],C[2]),r=V(C[3],C[4],C[5]),u=V(C[6],C[7],C[8]),f=V(C[9],C[10],C[11]),qo=V(Q[0],Q[1],Q[2]),qr=V(Q[3],Q[4],Q[5]),qu=V(Q[6],Q[7],Q[8]),qf=V(Q[9],Q[10],Q[11]);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ float*m=MV+(y*W+x)*7; m[0]=-1e9f; v3 d=uni(mas(f,mas(por(r,(x+.5f-W*.5f)/C[12]),por(u,-(y+.5f-H*.5f)/C[12])))); float t=1e9f,t2;int i=-1,j; if(!traza(sol,o,d,1e-3f,&t,&i,0)) continue; t2=t; if(((Arbol*)bri)->nn&&traza(bri,o,d,1e-3f,&t2,&j,0)) continue;
    const float*a=T+i*9,*b=P+i*9; v3 v0=V(a[0],a[1],a[2]),e1=men(V(a[3],a[4],a[5]),v0),e2=men(V(a[6],a[7],a[8]),v0),w=men(mas(o,por(d,t)),v0),n=cruz(e1,e2); float nn=pt(n,n); if(nn<1e-20f) continue; float bu=pt(cruz(w,e2),n)/nn,bv=pt(cruz(e1,w),n)/nn;
    v3 p0=V(b[0],b[1],b[2]),f1=men(V(b[3],b[4],b[5]),p0),f2=men(V(b[6],b[7],b[8]),p0),p=mas(p0,mas(por(f1,bu),por(f2,bv))),pn=uni(cruz(f1,f2)),cn=uni(n); if(pt(cn,d)>0){cn=por(cn,-1);pn=por(pn,-1);} v3 q=men(p,qo); float z=pt(q,qf); if(z<.05f) continue;
    m[0]=pt(q,qr)/z*Q[12]+W*.5f; m[1]=-pt(q,qu)/z*Q[12]+H*.5f; m[2]=sqrtf(pt(q,q)); m[3]=pn.x;m[4]=pn.y;m[5]=pn.z; m[6]=1-pt(cn,pn); } }
/* junta la luz de este cuadro con la que ya se había juntado: ad y as = cuánto manda lo nuevo en lo mate y en los brillos */
void junta_luz(int W,int H,const float*MV,const float*D,const float*S,const float*Va,const float*Dh,const float*Sh,const float*Vh,const float*Nh,const float*Zh,const float*Lh,float*Do,float*So,float*Vo,float*Lo,float ad,float as,float maxl){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ int k=y*W+x; const float*m=MV+k*7; float hd[3]={0,0,0},hs[3]={0,0,0},hv=0,hl=0,sw=0; if(m[0]>-1e8f){ float fx=m[0]-.5f,fy=m[1]-.5f; int ix=(int)floorf(fx),iy=(int)floorf(fy); fx-=ix;fy-=iy;
      for(int j=0;j<2;j++) for(int i=0;i<2;i++){ int X=ix+i,Y=iy+j; if(X<0||Y<0||X>=W||Y>=H) continue; int q=Y*W+X; if(Lh[q]<=0||fabsf(Zh[q]-m[2])>.012f*m[2]+.01f) continue; const float*n=Nh+q*3; float nn=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-6f; if((n[0]*m[3]+n[1]*m[4]+n[2]*m[5])/nn<.90f) continue; float w=(i?fx:1-fx)*(j?fy:1-fy)+1e-3f; sw+=w; hv+=Vh[q]*w; hl+=Lh[q]*w; for(int c=0;c<3;c++){hd[c]+=Dh[q*3+c]*w;hs[c]+=Sh[q*3+c]*w;} } }
    int mal=Va[k]<0; if(sw<.02f){ for(int c=0;c<3;c++){Do[k*3+c]=D[k*3+c];So[k*3+c]=S[k*3+c];} Vo[k]=Va[k];Lo[k]=mal?0:1; continue; }
    float iw=1/sw; hv*=iw;hl*=iw; float L=mn(hl+1,maxl),g=mx(0,m[6])*26,a=mal?0:mn(1,mx(1/L,ad)+g),b=mal?0:mn(1,mx(1/L,as)+g); for(int c=0;c<3;c++){Do[k*3+c]=D[k*3+c]*a+hd[c]*iw*(1-a);So[k*3+c]=S[k*3+c]*b+hs[c]*iw*(1-b);} Vo[k]=mal?hv:Va[k]*a*a+hv*(1-a)*(1-a); Lo[k]=mal?hl:g>.3f?1/a:L; } }
/* un pedazo de cielo, desenrollado: azimut a lo ancho, altura a lo alto */
void panorama(int W,int H,float a0,float a1,float e0,float e1,void*ci,const float*EC,float*O){
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ float s[3]={0,0,0}; for(int j=0;j<2;j++) for(int i=0;i<2;i++){ float a=a0+(a1-a0)*(x+(i+.5f)/2)/W,e=e1+(e0-e1)*(y+(j+.5f)/2)/H; v3 d=V(sinf(a)*cosf(e),sinf(e),cosf(a)*cosf(e)); float t=1e9f;int id; if(traza(ci,V(0,0,0),d,1e-3f,&t,&id,0)){s[0]+=EC[id*3];s[1]+=EC[id*3+1];s[2]+=EC[id*3+2];} } for(int q=0;q<3;q++) O[(y*W+x)*3+q]=s[q]*.25f; } }
/* el cielo: triángulos con luz propia, sin sombra ni rebote, con bordes suaves */
void fondo(int W,int H,int n_,const float*C,void*ci,const float*EC,float*O){ v3 o=V(C[0],C[1],C[2]),r=V(C[3],C[4],C[5]),u=V(C[6],C[7],C[8]),f=V(C[9],C[10],C[11]);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ float s[3]={0,0,0}; for(int j=0;j<n_;j++) for(int i=0;i<n_;i++){ float px=(x+(i+.5f)/n_-W*.5f)/C[12],py=-(y+(j+.5f)/n_-H*.5f)/C[12]; v3 d=uni(mas(f,mas(por(r,px),por(u,py)))); float t=1e9f;int id; if(traza(ci,o,d,1e-3f,&t,&id,0)){s[0]+=EC[id*3];s[1]+=EC[id*3+1];s[2]+=EC[id*3+2];} } for(int q=0;q<3;q++) O[(y*W+x)*3+q]=s[q]/(n_*n_); } }
/* revelado: contraste de película, sin quemar los colores vivos */
static inline float pel(float x){ x=mx(0,x); return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f); }
void revela(int n,const float*I,float ex,float sat,float mezcla,unsigned char*U,const unsigned char*LUT){
  #pragma omp parallel for schedule(static)
  for(int k=0;k<n;k++){ v3 c; {float t[3]; for(int q=0;q<3;q++){float x=I[k*3+q]; t[q]=x>0&&x<1e6f?x*ex:0;} c=V(t[0],t[1],t[2]);} float l=lum(c); c=V(mx(0,l+(c.x-l)*sat),mx(0,l+(c.y-l)*sat),mx(0,l+(c.z-l)*sat)); float m=mx(c.x,mx(c.y,c.z)); float f=m>1e-6f?pel(m*.72f)/m:0; v3 a=por(c,f),b=V(pel(c.x*.72f),pel(c.y*.72f),pel(c.z*.72f)); a=mez(b,a,mezcla);
    U[k*3]=LUT[(int)(cl(a.x)*4095)];U[k*3+1]=LUT[(int)(cl(a.y)*4095)];U[k*3+2]=LUT[(int)(cl(a.z)*4095)]; } }
'''
MOTOR = ['']
def _embree():
    """El motor de rayos de Intel, si alguien lo instaló (pip install embreex). Es opcional: sin él se usa el árbol propio, unas dos veces más lento."""
    if os.environ.get('SIN_EMBREE'): return None
    try: import embreex, glob; L = glob.glob(os.path.join(os.path.dirname(os.path.dirname(embreex.__file__)), 'embreex.libs', 'libembree4*')); return L[0] if L else None
    except ImportError: return None
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'pantera_luz_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'; subprocess.run(['gcc', '-O3', '-march=native', '-fno-math-errno', '-fno-trapping-math', '-ffp-contract=fast', '-fopenmp', '-shared', '-fPIC', '-o', t, f + '.c', '-lm', '-ldl'], check=True); os.replace(t, f + '.so')
        L = ctypes.CDLL(f + '.so'); L.embree.argtypes = [ctypes.c_char_p]; q = _embree(); MOTOR[0] = 'Embree' if q and L.embree(q.encode()) else 'propio'; p, i, r = ctypes.c_void_p, ctypes.c_int, ctypes.c_float; L.arbol.argtypes = [i, p]; L.arbol.restype = p; L.suelta.argtypes = [p]
        L.rayos.argtypes = [i, i, i, p, p, p, p, p, p, p, p, p, p, i, p, p, i, r, i] + [p]*10 + [r, i, i, i, p]; L.movim.argtypes = [i, i] + [p]*7; L.junta_luz.argtypes = [i, i] + [p]*14 + [r]*3; L.panorama.argtypes = [i, i, r, r, r, r, p, p, p]; L.limpia.argtypes = [i, i, i] + [p]*7 + [r, r]; L.fondo.argtypes = [i, i, i, p, p, p, p]; L.revela.argtypes = [i, p, r, r, r, p, p]; _lib.x = L
    return _lib.x
_lib.x = None
f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32)); ptr = lambda a: a.ctypes.data
_LUT = (lambda x: (np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4) - .055)*255 + .5).astype(np.uint8))(np.arange(4096)/4095)
def _normales(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n/np.maximum(1e-12, np.linalg.norm(n, axis=1, keepdims=True))

# ------------------------------------------------------------------------------ materiales: cómo le pega la luz a cada cosa
#                  rug  metal capa rcapa espec felpa mojado grano gfre paso
MATERIALES = dict(
    Pelo=         (.74, 0, 0,   .3,  .55, .95, 0, .03, 9, 0),   Piel=       (.55, 0, .10, .35, .8, 0,  0, .03, 9, 0),   Tela=     (.92, 0, 0,   .3, .15, .25, 0, .05, 30, 0),
    Saten=        (.38, 0, .35, .22, .9, .10, 0, 0,   1, 0),    Cuerda=     (.90, 0, 0,   .3, .15, .15, 0, .06, 40, 0), Oro=      (.34, .88, .12, .14, 1, 0, 0, .03, 14, 0),
    Metal=        (.36, .9, .10, .14, 1,  0,  0, .04, 14, 0),   Ojo=        (.30, 0, 1.0, .03, 1,  0,  0, 0,   1, 0),   Iris=     (.30, 0, 1.0, .03, 1,  0,  0, 0,   1, 0),
    Tinta=        (.40, 0, .80, .05, 1,   0,  0, 0,   1, 0),    Marfil=     (.35, 0, .55, .12, 1,  0,  0, .03, 9, 0),   Piedra=   (.80, 0, 0,   .3, .5, 0,   0, .10, 5, 0),
    Mojado=       (.62, 0, .12, .30, .8,  0,  .62, .12, 5, 0),  Madera=     (.62, 0, .12, .30, .8, 0,  .55, .12, 6, 0), Hoja=     (.50, 0, .18, .25, .9, 0,  0, .08, 7, .35),
    Nariz=        (.42, 0, .55, .16, .9,  0,  0, .04, 20, 0),   Tatuaje=    (.42, .30, .15, .2, 1, 0,  0, .04, 20, 0),   Corteza=  (.92, 0, 0,   .3, .25, 0,   0, .16, 7, 0),
    Papel=        (.90, 0, 0,   .3, .2,   0,  0, 0,   1, .6),   Gema=       (.10, 0, 1.0, .02, 1,  0,  0, 0,   1, 0),   Base=     (.80, 0, 0,   .3, .4, 0,   0, .04, 8, 0),
    Laca=         (.24, .45, 1.0, .04, 1, 0,  0, .02, 10, 0),   Charco=   (.10, 0, 1.0, .03, 1,  0,  .9, .02, 3, 0))
APAGA = dict(Iris=.80, IrisB=.42, Ojo=.55)          # lo que en el juego brilla para verse de lejos, aquí recibe luz como lo demás
PARECIDO = dict(Oro2='Oro', OroMate='Metal', IrisB='Iris', Brillo='Ojo', Piedra2='Piedra', Raya='Pelo', Seda='Saten', OroMojado='Laca', FxTinta='Laca', FxTintaB='Laca', FxTintaO='Laca', FxNegra='Laca', FxMag='Laca', FxVio='Laca')          # nombres de materiales de prismas que se portan igual que otro
def _fila(n):
    q = MATERIALES.get(n) or MATERIALES.get(PARECIDO.get(n, ''), None)
    if q is None: q = next((v for k, v in MATERIALES.items() if n.startswith(k)), MATERIALES['Base'])
    return tuple(q) + (0, 0)

class Cosas:
    """Un montón de triángulos con su color, su luz propia y su material (por nombre)."""
    Tp = None          # dónde estaba cada triángulo en el cuadro anterior (para filmar); None = no se movió
    def __init__(s, T, C, E, M, nombres): s.T, s.C, s.E, s.M, s.nombres = f32(T).reshape(-1, 3, 3), f32(C).reshape(-1, 3), f32(E).reshape(-1, 3), np.asarray(M, np.int32), list(nombres)
    def __len__(s): return len(s.T)
    def corrida(s, d=(0, 0, 0), R=None, k=1.0): T = s.T*k if R is None else (s.T*k) @ f32(R).T; return Cosas(T + f32(d), s.C, s.E, s.M, s.nombres)
    def tenue(s, k): return Cosas(s.T, s.C*k, s.E*k, s.M, s.nombres)

_CACHE = {}
def _partes(esc):
    """Los triángulos de una Escena, por hueso, con el número de su material."""
    k = id(esc)
    if k in _CACHE: return _CACHE[k][1]
    import blando
    st = type('E', (), {})(); st.cache = {}; j = esc.j; viejos = [dict(m) for m in j['materials']]; idx = {}
    # blando._partes guarda el «metal» de cada cara: por un rato ahí va el número del material
    for i, m in enumerate(j['materials']): pb = dict(m.get('pbrMetallicRoughness', {})); pb['metallicFactor'] = .30 + i*.0005; j['materials'][i] = dict(m, pbrMetallicRoughness=pb)
    try: R = blando._partes(st, esc) if j.get('skins') else ([(i, P, c, e, me) for i, P, c, e, me in blando._pieza0(st, esc)], [])
    finally: j['materials'][:] = viejos
    num = lambda me: np.clip(np.round((np.asarray(me)/2.2 - .30)/.0005).astype(np.int32), 0, len(viejos) - 1); r = ([(i, f32(P), f32(c), f32(e), num(me)) for i, P, c, e, me in R[0]], [(X, J, W, jo, F, f32(c), f32(e), num(me)) for X, J, W, jo, F, c, e, me in R[1]]); _CACHE[k] = (esc, r); return r
def de_modelo(esc, mundo, ocultar=(), ganancia=2.0, emision=1.0, antes=None):
    """Un .glb hecho con prismas, en la postura «mundo» (esc.pose(clip, t)). antes: la postura del cuadro anterior, para filmar."""
    rig, bla = _partes(esc); L = []; A = []; nom = [m.get('name', f'm{i}') for i, m in enumerate(esc.j['materials'])]
    for i, P, c, e, me in rig:
        m = mundo[i]
        if esc.nodos[i]['name'] in ocultar or np.linalg.norm(m[:3, :3], axis=0).min() < 8e-3: continue
        L.append((P @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32), c*ganancia, e*emision, me))
        if antes is not None: q = antes[i]; q = m if np.linalg.norm(q[:3, :3], axis=0).min() < 8e-3 else q; A.append(P @ q[:3, :3].T.astype(np.float32) + q[:3, 3].astype(np.float32))
    for X, J, W, jo, F, c, e, me in bla:
        M = np.array([mundo[int(k)][:3] for k in jo]); Y_ = np.einsum('vkij,vkj->vki', M[J][:, :, :, :3], X) + M[J][:, :, :, 3]; Y_ = (Y_*W[:, :, None]).sum(1); T_ = Y_[F]; ok = np.abs(T_ - T_[:, :1]).max((1, 2)) > 2e-5
        if not ok.any(): continue
        L.append((T_[ok], c[ok]*ganancia, e[ok]*emision, me[ok]))
        if antes is not None: M = np.array([antes[int(k)][:3] for k in jo]); Y_ = np.einsum('vkij,vkj->vki', M[J][:, :, :, :3], X) + M[J][:, :, :, 3]; A.append((Y_*W[:, :, None]).sum(1)[F][ok])
    q = Cosas(*(np.concatenate(x) for x in zip(*L)), nom); q.Tp = f32(np.concatenate(A)) if antes is not None else None; return q
def de_mundo(m, k=2.0):
    """Las caras de un prismas.Modelo sin hornear (el ring, los faroles): color por ganancia y material por nombre."""
    T, C, E, M = [], [], [], []; nom = list(m.mats); nu = {n: i for i, n in enumerate(nom)}
    for n in m.orden:
        if m.piezas[n]['escala'] < .5: continue
        for p, nor, c, mt in m.piezas[n]['caras']:
            q = m.mats[mt]; b = np.asarray(c)*np.asarray(q['base'])*k; e = np.asarray(q['emis'] if q['emis'] is not None else (0, 0, 0), float)*q['fuerza']
            for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1])); C.append(b); E.append(e); M.append(nu[mt])
    return Cosas(np.array(T, float).reshape(-1, 3, 3), np.array(C, float).reshape(-1, 3), np.array(E, float).reshape(-1, 3), M, nom)
def de_colores(q, material='Base'): T, C, E = q[:3]; return Cosas(T, C, E, np.zeros(len(T), np.int32), [material])

# ------------------------------------------------------------------------------ luces y ambiente
def sol(az, alto, color, radio=6.0): d = dire(az, alto); return (0.0, *d, math.sin(math.radians(radio)), *(color if not isinstance(color, str) else hx(color)))          # lejana; radio en grados: más grande, sombra más blanda
def farol(p, color, r=.12): return (1.0, *p, r, *(color if not isinstance(color, str) else hx(color)))          # esfera; color = lo que alumbra a un bloque de distancia
def ambiente(arriba, horizonte, abajo, hacia=(180, 10), prendido=(0, 0, 0), cerrado=6.0, neblina=(0, 0, 0), cuanta=0.0, desde=5.0): return f32(np.concatenate([arriba, horizonte, abajo, dire(*hacia), prendido, [cerrado], neblina, [cuanta, desde]]))

# ------------------------------------------------------------------------------ polvo y humo
def nubes(P, sem=3):
    """Para foto(extra=...): bocanadas blandas que se meten entre las cosas. P = [(centro, radio en bloques, color, cuánto tapa)]"""
    az = np.random.default_rng(sem); ru = sum(cv2.resize(az.random((4*2**i, 4*2**i)).astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC)*.5**i for i in range(5)); ru = np.clip((ru - ru.mean())/ru.std()*.26 + .5, 0, 1); gi = [az.uniform(0, 360) for _ in P]
    def pon(im, Z, CA):
        h, w = Z.shape; pos, r, u, f, foc = CA[:3], CA[3:6], CA[6:9], CA[9:12], CA[12]; im = im.copy()
        for i in sorted(range(len(P)), key=lambda i: -float((np.asarray(P[i][0], float) - pos) @ f)):
            c, ra, co, al = P[i]; q = np.asarray(c, float) - pos; z = float(q @ f); co = hx(co) if isinstance(co, str) else np.asarray(co, float)
            if z < .3: continue
            x, y, R = w/2 + float(q @ r)/z*foc, h/2 - float(q @ u)/z*foc, ra/z*foc; x0, x1, y0, y1 = max(0, int(x - R)), min(w, int(x + R) + 2), max(0, int(y - R)), min(h, int(y + R) + 2)
            if x1 <= x0 or y1 <= y0: continue
            X_, Y_ = np.meshgrid((np.arange(x0, x1) - x)/R, (np.arange(y0, y1) - y)/R); t = math.radians(gi[i]); n = cv2.remap(ru, ((X_*math.cos(t) - Y_*math.sin(t))*70 + 128).astype(np.float32), ((X_*math.sin(t) + Y_*math.cos(t))*70 + 128).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            d = np.hypot(X_, Y_); a = np.clip(1 - d, 0, 1)**1.2*np.clip(n*2.1 - .45 + .5*(1 - d), 0, 1)*al*np.clip((Z[y0:y1, x0:x1] - z)/(ra*.7) + .5, 0, 1); luz = (.72 - .42*Y_ + .35*(n - .5))[..., None]; v = im[y0:y1, x0:x1]; v[:] = v*(1 - a[..., None]) + np.asarray(co, np.float32)*luz*a[..., None]
        return im
    return pon

# ------------------------------------------------------------------------------ la foto
def _disco(im, r):
    """Desenfoque de lente: un disco, no una mancha."""
    if r < .6: return im
    k = int(math.ceil(r))*2 + 1; y, x = np.mgrid[:k, :k] - k//2; d = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return cv2.filter2D(im, -1, d/d.sum(), borderType=cv2.BORDER_REPLICATE)
def rayos_de_luz(im, centro, cuanto, largo=.55, n=40):
    """Los haces que deja la luna entre las ramas: lo claro del fondo, estirado desde su centro."""
    h, w = im.shape[:2]; q = cv2.resize(im, (w//4, h//4), interpolation=cv2.INTER_AREA); s = np.zeros_like(q); c = (centro[0]/4, centro[1]/4)
    for i in range(n): e = 1 + largo*i/n; s += cv2.warpAffine(q, np.float32([[e, 0, c[0]*(1 - e)], [0, e, c[1]*(1 - e)]]), (w//4, h//4), flags=cv2.INTER_LINEAR)*(1 - i/n)**1.4
    return cv2.resize(cv2.GaussianBlur(s/n, (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR)*cuanto
def _acaba(w, h, im, I, Z, CA, F_, extra, resplandor, vineta):
    """Polvo, resplandor y viñeta."""
    if extra is not None: im = extra(im, Z, CA)
    if resplandor:          # lo encendido se derrama un poco
        q = cv2.resize(I + np.maximum(0, im - 1.1)*.35 + (0 if F_ is None else F_), (max(1, w//2), max(1, h//2)), interpolation=cv2.INTER_AREA); k = h/1000; g = lambda im_, s: cv2.GaussianBlur(im_, (0, 0), max(.5, s*k)); q4 = cv2.resize(q, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        b = g(q, 2.2)*.20 + g(q, 7)*.13 + cv2.resize(g(q4, 6)*.10 + g(q4, 16)*.075, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); im = im + cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)*resplandor
    if vineta: y, x = np.mgrid[:h, :w].astype(np.float32); im = im*(1 - vineta*(((x + .5)/w - .5)**2 + ((y + .5)/h - .5)**2)*1.7)[..., None]
    return im
def _cosas_a_mallas(cosas, encendido):
    """Todo junto, separado en lo que tapa la luz y lo que brilla solo."""
    nom, filas, X = {}, [], []
    for q in cosas:
        mp = np.zeros(len(q.nombres), np.int32)
        for i, n in enumerate(q.nombres):
            if n not in nom: nom[n] = len(filas); filas.append(_fila(n))
            mp[i] = nom[n]
        X.append((q.T, q.C, q.E*f32([APAGA.get(n, 1.0) for n in q.nombres])[q.M][:, None], mp[q.M], q.T if q.Tp is None else q.Tp))
    T, C, E, M, P = (np.concatenate(x) for x in zip(*X)); br = E.max(1) > encendido; so = ~br; return f32(T[so]), f32(np.clip(C[so], .0015, .93)), f32(E[so]), np.ascontiguousarray(M[so]), f32(P[so]), f32(T[br]), f32(E[br]), f32(filas)
def foto(w, h, cosas, cam, fov=30.0, luces=(), amb=None, muestras=48, enfoque=None, lente=0.0, cielo=None, desenfoque=0.0, maxd=4, exposicion=1.0, saturacion=1.06, mezcla=.55, resplandor=1.0, vineta=.25, luna=None, haces=0.0, encendido=.30, vueltas=5, capas=False, extra=None, espejo_cielo=1.25, nitidez=.45, marcas=()):
    """cosas: lista de Cosas. cielo: Cosas que solo se ven de fondo (luna, montes). Lo que tiene luz propia y pasa de «encendido» se ve pero no tapa: alumbra con «luces».
    lente: medio ancho de la lente en bloques (0 = todo nítido); enfoque: a qué distancia. desenfoque: radio en puntos del fondo, por cada 1000 de alto. extra(imagen lineal, z) para agregar partículas. espejo_cielo: cuánto brilla el cielo en los charcos."""
    L = _lib(); pos, r, u, f = (np.asarray(q, float) for q in cam); foc = (h/2)/math.tan(math.radians(fov)/2); CA = f32(np.concatenate([pos, r, u, f, [foc, lente, enfoque or 5.0]]))
    nom, filas, Ts, Cs, Es, Ms = {}, [], [], [], [], []
    for q in cosas:
        mp = np.zeros(len(q.nombres), np.int32)
        for i, n in enumerate(q.nombres):
            if n not in nom: nom[n] = len(filas); filas.append(_fila(n))
            mp[i] = nom[n]
        ap = f32([APAGA.get(n, 1.0) for n in q.nombres])[q.M][:, None]; Ts.append(q.T); Cs.append(q.C); Es.append(q.E*ap); Ms.append(mp[q.M])
    T, C, E, M = (np.concatenate(x) for x in (Ts, Cs, Es, Ms)); br = E.max(1) > encendido; so = ~br; T1, C1, E1, M1 = f32(T[so]), f32(np.clip(C[so], .0015, .93)), f32(E[so]), np.ascontiguousarray(M[so]); T2, E2 = f32(T[br]), f32(E[br]); N1, N2 = f32(_normales(T1)), f32(_normales(T2)) if len(T2) else np.zeros((1, 3), np.float32)
    TC, EC = (f32(cielo.T), f32(cielo.E)) if cielo is not None and len(cielo) else (None, None); ac = None if TC is None else L.arbol(len(TC), ptr(TC))          # el cielo: se ve de fondo y en los reflejos
    MR = f32(marcas) if len(marcas) else None
    a1, a2 = L.arbol(len(T1), ptr(T1)), L.arbol(len(T2), ptr(T2)) if len(T2) else L.arbol(0, None); mt, lz = f32(filas), f32(list(luces) or [(0, 0, 1, 0, .1, 0, 0, 0)]); amb = amb if amb is not None else ambiente((.2, .25, .4), (.3, .35, .45), (.1, .1, .12))
    z3 = lambda: np.zeros((h, w, 3), np.float32); z1 = lambda: np.zeros((h, w), np.float32); D, S, I, A, N, Z, Al, V = z3(), z3(), z3(), z3(), z3(), z1(), z1(), z1()
    L.rayos(w, h, muestras, ptr(CA), a1, a2, ptr(N1), ptr(C1), ptr(E1), ptr(M1), ptr(mt), ptr(N2), ptr(E2) if len(E2) else ptr(N2), len(lz), ptr(lz), ptr(amb), maxd, 14.0, 7, ptr(D), ptr(S), ptr(I), ptr(A), ptr(N), ptr(Z), ptr(Al), ptr(V), ac, None if EC is None else ptr(EC), espejo_cielo, 0, 0, len(marcas), ptr(MR) if len(marcas) else None); L.suelta(a1); L.suelta(a2)
    for q in (D, S, I, A, N, V): np.nan_to_num(q, copy=False, nan=0.0, posinf=0.0, neginf=0.0)          # una cuenta mala no puede manchar a las vecinas
    t3, tv = z3(), z1(); V2 = V.copy()
    if vueltas: L.limpia(w, h, vueltas, ptr(N), ptr(Z), ptr(Al), ptr(D), ptr(V), ptr(t3), ptr(tv), 2.6, 26.0); L.limpia(w, h, max(1, vueltas - 1), ptr(N), ptr(Z), ptr(Al), ptr(S), ptr(V2), ptr(t3), ptr(tv), 1.6, 40.0)
    im = A*D + S + I
    if ac is not None:
        F = z3(); L.fondo(w, h, 3, ptr(CA), ac, ptr(EC), ptr(F)); L.suelta(ac); F = _disco(F, desenfoque*h/1000); ha = None
        if haces and luna is not None:
            p = np.asarray(luna, float); x_, y_, z_ = p @ r, p @ u, p @ f; ha = rayos_de_luz(np.maximum(0, F - .10)*(1 - Al[..., None]), (w/2 + x_/z_*foc, h/2 - y_/z_*foc), haces)
        im = im + F*(1 - Al[..., None])
        if ha is not None: im = im + ha
    F_ = None if ac is None else np.maximum(0, F - .45)*(1 - Al[..., None])*.5; im = _acaba(w, h, im, I, Z, CA, F_, extra, resplandor, vineta)
    im = f32(im); U = np.zeros((h, w, 3), np.uint8); L.revela(w*h, ptr(im), exposicion, saturacion, mezcla, ptr(U), ptr(_LUT)); U = cv2.addWeighted(U, 1 + nitidez, cv2.GaussianBlur(U, (0, 0), 1.0), -nitidez, 0) if nitidez else U; return (U, dict(D=D, S=S, I=I, A=A, N=N, Z=Z, Al=Al)) if capas else U

# ------------------------------------------------------------------------------ para filmar
ROJO = (1.15, .055, .03)
def circulo(p, r, u=0.0, a=1.0, col=ROJO): return (0, p[0], p[-1], 0, 0, r, 0, u, a, *col)          # u: cuánto se llenó (0 a 1); a: cuánto se ve
def franja(p, hacia, largo, medio, u=0.0, a=1.0, col=ROJO): n = math.hypot(hacia[0], hacia[-1]); return (1, p[0], p[-1], hacia[0]/n, hacia[-1]/n, largo, medio, u, a, *col)
def rayos8(p, gira, desde, hasta, medio, u=0.0, a=1.0, col=ROJO): return (2, p[0], p[-1], math.radians(gira), desde, hasta, medio, u, a, *col)
def aro_piso(p, r0, r1, u=0.0, a=1.0, col=ROJO): return (3, p[0], p[-1], 0, 0, r1, r0, u, a, *col)
def abanico(p, hacia, radio, medio, u=0.0, a=1.0, col=ROJO): n = math.hypot(hacia[0], hacia[-1]); return (4, p[0], p[-1], hacia[0]/n, hacia[-1]/n, radio, math.radians(medio), u, a, *col)
class Filma:
    """Como foto(), pero cuadro tras cuadro: la luz ya calculada sigue pegada a cada cosa, aunque se mueva, y en cada cuadro solo se agrega un poco nueva. Con dos caminos por punto queda como con treinta.

        F = Filma(1280, 720, cielo=S.cielo(...), mira=azimut)
        im = F.cuadro([de_modelo(e, ahora, antes=antes), ring], camara(...), fov=30, luces=..., amb=...)      # F.corta() al cambiar de toma
    """
    def __init__(s, w, h, cielo=None, mira=180.0, muestras=4, caminos=2, maxd=3, vueltas=3, desenfoque=1.4, ad=.15, as_=.24):
        s.w, s.h, s.sp, s.ca, s.maxd, s.vu, s.ad, s.as_ = w, h, muestras, caminos, maxd, vueltas, ad, as_; s.n = 0; s.H = None; s.cielo = None; L = _lib()
        if cielo is not None:
            s.TC, s.EC = f32(cielo.T), f32(cielo.E); s.cielo = L.arbol(len(s.TC), ptr(s.TC)); W_, H_ = int(3.1*h), int(2.1*h); s.a = (math.radians(mira - 56), math.radians(mira + 56)); s.e = (math.radians(-18), math.radians(58)); F = np.zeros((H_, W_, 3), np.float32); L.panorama(W_, H_, *s.a, *s.e, s.cielo, ptr(s.EC), ptr(F)); s.pa = _disco(F, desenfoque*h/1000)
    def corta(s): s.H = None
    def suelta(s): s.cielo is not None and _lib().suelta(s.cielo); s.cielo = None
    def fondo(s, CA):
        """El cielo visto desde esta cámara, sacado del panorama."""
        w, h = s.w//8 + 1, s.h//8 + 1; x, y = np.meshgrid((np.arange(w)*8 + .5 - s.w/2)/CA[12], -(np.arange(h)*8 + .5 - s.h/2)/CA[12]); d = CA[9:12] + x[..., None]*CA[3:6] + y[..., None]*CA[6:9]; az = np.arctan2(d[..., 0], d[..., 2]); el = np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])); me = (s.a[0] + s.a[1])/2; az = (az - me + math.pi) % (2*math.pi) - math.pi + me; H_, W_ = s.pa.shape[:2]
        u = (az - s.a[0])/(s.a[1] - s.a[0])*W_ - .5; v = (s.e[1] - el)/(s.e[1] - s.e[0])*H_ - .5; M = np.float32([[8, 0, 0], [0, 8, 0]]); g = lambda q: cv2.warpAffine(q.astype(np.float32), M, (s.w, s.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.remap(s.pa, g(u), g(v), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def cuadro(s, cosas, cam, fov=30.0, luces=(), amb=None, marcas=(), extra=None, fresco=0.0, exposicion=1.0, saturacion=1.06, mezcla=.55, resplandor=1.0, vineta=.25, encendido=.30, espejo_cielo=1.25, nitidez=.45, recorta=9.0):
        """fresco: 0 a 1, cuando la luz cambia de golpe (un estallido): manda más lo nuevo."""
        L = _lib(); w, h = s.w, s.h; pos, r, u, f = (np.asarray(q, float) for q in cam); CA = f32(np.concatenate([pos, r, u, f, [(h/2)/math.tan(math.radians(fov)/2), 0.0, 5.0]])); T1, C1, E1, M1, P1, T2, E2, mt = _cosas_a_mallas(cosas, encendido); N1, N2 = f32(_normales(T1)), f32(_normales(T2)) if len(T2) else np.zeros((1, 3), np.float32); MR = f32(marcas) if len(marcas) else None
        L.rapido(1); a1, a2 = L.arbol(len(T1), ptr(T1)), L.arbol(len(T2), ptr(T2)) if len(T2) else L.arbol(0, None); L.rapido(0); lz = f32(list(luces) or [(0, 0, 1, 0, .1, 0, 0, 0)]); z3 = lambda: np.zeros((h, w, 3), np.float32); z1 = lambda: np.zeros((h, w), np.float32); D, S, I, A, N, Z, Al, V = z3(), z3(), z3(), z3(), z3(), z1(), z1(), z1(); sp, ca = (s.sp, s.ca) if s.H else (max(8, s.sp), 8)
        L.rayos(w, h, sp, ptr(CA), a1, a2, ptr(N1), ptr(C1), ptr(E1), ptr(M1), ptr(mt), ptr(N2), ptr(E2) if len(E2) else ptr(N2), len(lz), ptr(lz), ptr(amb), s.maxd, recorta, 7, ptr(D), ptr(S), ptr(I), ptr(A), ptr(N), ptr(Z), ptr(Al), ptr(V), s.cielo, None if s.cielo is None else ptr(s.EC), espejo_cielo, ca, (s.n*8) % 65536, len(marcas), ptr(MR) if MR is not None else None); s.n += 1
        for q in (D, S, I, A, N): np.nan_to_num(q, copy=False, nan=0.0, posinf=0.0, neginf=0.0)
        if s.H: Dh, Sh, Vh, Nh, Zh, Lh, CP = s.H; MV = np.zeros((h, w, 7), np.float32); L.movim(w, h, ptr(CA), ptr(CP), a1, a2, ptr(T1), ptr(P1), ptr(MV)); Do, So, Vo, Lo = z3(), z3(), z1(), z1(); L.junta_luz(w, h, *(ptr(q) for q in (MV, D, S, V, Dh, Sh, Vh, Nh, Zh, Lh, Do, So, Vo, Lo)), s.ad + (.55 - s.ad)*fresco, s.as_ + (.6 - s.as_)*fresco, 48.0)
        else: Do, So, Vo, Lo = D, S, V, np.where(V >= 0, 4.0, 0).astype(np.float32)
        L.suelta(a1); L.suelta(a2); s.H = (Do, So, Vo, N, Z, Lo, CA); D, S, V = Do.copy(), So.copy(), Vo.copy(); V2 = V.copy(); t3, tv = z3(), z1(); L.limpia(w, h, s.vu, ptr(N), ptr(Z), ptr(Al), ptr(D), ptr(V), ptr(t3), ptr(tv), 2.4, 26.0); L.limpia(w, h, max(1, s.vu - 1), ptr(N), ptr(Z), ptr(Al), ptr(S), ptr(V2), ptr(t3), ptr(tv), 1.5, 40.0)
        im = A*D + S + I; F_ = None
        if s.cielo is not None: F = s.fondo(CA)*(1 - Al[..., None]); im += F; F_ = np.maximum(0, F - .45)*.5
        im = f32(_acaba(w, h, im, I, Z, CA, F_, extra, resplandor, vineta)); U = np.zeros((h, w, 3), np.uint8); L.revela(w*h, ptr(im), exposicion, saturacion, mezcla, ptr(U), ptr(_LUT)); return cv2.addWeighted(U, 1 + nitidez, cv2.GaussianBlur(U, (0, 0), 1.0), -nitidez, 0) if nitidez else U
