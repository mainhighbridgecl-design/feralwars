"""Simplificador de mallas propio, para aligerar modelos sin instalar nada (solo hace falta gcc, como en aligerar.py).

    import simplifica; simplifica.usar()          # si no está meshoptimizer, prismas.py usa este en su lugar

Junta puntos vecinos de a uno, siempre el que menos se nota (métrica cuadrática de error), hasta el error pedido en bloques. Respeta los bordes
(ahí cambia el color o la pieza), no da vuelta caras y no inventa puntos: los que quedan son de los originales.
"""
import ctypes, hashlib, os, subprocess, sys, tempfile, types
import numpy as np

_C = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { double a00,a11,a22,a10,a20,a21,b0,b1,b2,c,w; } Q;
typedef struct { unsigned a,b; float e; } E;
static void plano(Q*q,double x,double y,double z,double d,double w){ q->a00+=w*x*x; q->a11+=w*y*y; q->a22+=w*z*z; q->a10+=w*x*y; q->a20+=w*x*z; q->a21+=w*y*z; q->b0+=w*x*d; q->b1+=w*y*d; q->b2+=w*z*d; q->c+=w*d*d; q->w+=w; }
static void suma(Q*q,const Q*r){ double*x=(double*)q; const double*y=(const double*)r; for(int i=0;i<11;i++) x[i]+=y[i]; }
static double error(const Q*q,const float*v){ double x=v[0],y=v[1],z=v[2]; double r=q->a00*x*x+q->a11*y*y+q->a22*z*z+2*(q->a10*x*y+q->a20*x*z+q->a21*y*z)+2*(q->b0*x+q->b1*y+q->b2*z)+q->c; return q->w>0?fabs(r)/q->w:0; }
static void normal(const float*a,const float*b,const float*c,double*n){ double x1=b[0]-a[0],y1=b[1]-a[1],z1=b[2]-a[2],x2=c[0]-a[0],y2=c[1]-a[1],z2=c[2]-a[2]; n[0]=y1*z2-z1*y2; n[1]=z1*x2-x1*z2; n[2]=x1*y2-y1*x2; }
static int cmp(const void*x,const void*y){ float a=((const E*)x)->e,b=((const E*)y)->e; return a<b?-1:a>b; }
/* I: n índices (se reescribe); P: nv*3; limite: error máximo; devuelve cuántos índices quedan */
int simplificar(unsigned*I,int n,const float*P,int nv,float limite){
  Q*q=calloc(nv,sizeof(Q)); double lim2=(double)limite*limite; unsigned*ini=malloc((nv+1)*4),*ady=malloc((n+1)*4),*a_=malloc(nv*4); unsigned char*borde=malloc(nv),*tocado=malloc(nv); unsigned*sig=malloc(nv*4),*ant=malloc(nv*4); E*ed=malloc(sizeof(E)*(n+1)); int primera=1;
  for(;;){
    memset(ini,0,(nv+1)*4); for(int i=0;i<n;i++) ini[I[i]+1]++; for(int v=0;v<nv;v++) ini[v+1]+=ini[v]; unsigned*pos=malloc(nv*4); memcpy(pos,ini,nv*4); for(int i=0;i<n;i++) ady[pos[I[i]]++]=i; free(pos);
    /* bordes: la arista a->b que no tiene su b->a. 0 = adentro, 1 = en un borde simple, 2 = esquina (no se mueve) */
    memset(borde,0,nv); for(int v=0;v<nv;v++) sig[v]=ant[v]=~0u;
    for(int i=0;i<n;i++){ unsigned a=I[i],b=I[i%3==2?i-2:i+1]; int hay=0; for(unsigned k=ini[b];k<ini[b+1]&&!hay;k++){ unsigned j=ady[k]; hay=I[j%3==2?j-2:j+1]==a; }
      if(!hay){ borde[a]=(borde[a]&&sig[a]!=~0u)?2:(borde[a]==2?2:1); borde[b]=(borde[b]&&ant[b]!=~0u)?2:(borde[b]==2?2:1); if(sig[a]==~0u) sig[a]=b; if(ant[b]==~0u) ant[b]=a;
        if(primera){ const float*x=P+a*3,*y=P+b*3; double u[3]={y[0]-x[0],y[1]-x[1],y[2]-x[2]},l=sqrt(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]); if(l>1e-12){ int t=i-i%3; double m[3]; normal(P+I[t]*3,P+I[t+1]*3,P+I[t+2]*3,m); double c[3]={u[1]*m[2]-u[2]*m[1],u[2]*m[0]-u[0]*m[2],u[0]*m[1]-u[1]*m[0]},k=sqrt(c[0]*c[0]+c[1]*c[1]+c[2]*c[2]); if(k>1e-16){ for(int j=0;j<3;j++) c[j]/=k; double d=-(c[0]*x[0]+c[1]*x[1]+c[2]*x[2]); Q e; memset(&e,0,sizeof e); plano(&e,c[0],c[1],c[2],d,l*l*4); e.w*=.25; suma(q+a,&e); suma(q+b,&e); } } } } }
    if(primera){ for(int t=0;t<n;t+=3){ double m[3]; const float*x=P+I[t]*3; normal(x,P+I[t+1]*3,P+I[t+2]*3,m); double k=sqrt(m[0]*m[0]+m[1]*m[1]+m[2]*m[2]); if(k<1e-16) continue; for(int j=0;j<3;j++) m[j]/=k; Q e; memset(&e,0,sizeof e); plano(&e,m[0],m[1],m[2],-(m[0]*x[0]+m[1]*x[1]+m[2]*x[2]),k*.5); for(int j=0;j<3;j++) suma(q+I[t+j],&e); } primera=0; }
    int ne=0; for(int i=0;i<n;i++){ unsigned a=I[i],b=I[i%3==2?i-2:i+1]; int en_borde=(sig[a]==b||ant[a]==b||sig[b]==a||ant[b]==a); if(a>b&&!en_borde){ int hay=0; for(unsigned k=ini[b];k<ini[b+1]&&!hay;k++){ unsigned j=ady[k]; hay=I[j%3==2?j-2:j+1]==a; } if(hay) continue; }
      int va=borde[a]==0||(borde[a]==1&&en_borde&&(sig[a]==b||ant[a]==b)),vb=borde[b]==0||(borde[b]==1&&en_borde&&(sig[b]==a||ant[b]==a)); if(!va&&!vb) continue; double ea=va?error(q+a,P+b*3):1e30,eb=vb?error(q+b,P+a*3):1e30; E x; if(ea<=eb){ x.a=a; x.b=b; x.e=ea; } else { x.a=b; x.b=a; x.e=eb; } if(x.e<=lim2) ed[ne++]=x; }
    if(!ne) break; qsort(ed,ne,sizeof(E),cmp); for(int v=0;v<nv;v++) a_[v]=v; memset(tocado,0,nv); int hechos=0; float corte=ed[ne/3].e*1.5f+1e-14f;
    for(int i=0;i<ne;i++){ unsigned a=ed[i].a,b=ed[i].b; if(ed[i].e>corte&&hechos) break; if(tocado[a]||tocado[b]) continue; int mal=0;
      for(unsigned k=ini[a];k<ini[a+1]&&!mal;k++){ unsigned j=ady[k],t=j-j%3,x=a_[I[t+(j%3+1)%3]],y=a_[I[t+(j%3+2)%3]]; if(x==b||y==b||x==y) continue; double m[3],o[3]; normal(P+a*3,P+x*3,P+y*3,m); normal(P+b*3,P+x*3,P+y*3,o); double d=m[0]*o[0]+m[1]*o[1]+m[2]*o[2],l=sqrt((m[0]*m[0]+m[1]*m[1]+m[2]*m[2])*(o[0]*o[0]+o[1]*o[1]+o[2]*o[2])); mal=d<=.25*l; }
      if(mal) continue; a_[a]=b; suma(q+b,q+a); tocado[a]=tocado[b]=1; hechos++; }
    if(!hechos) break; int m=0; for(int t=0;t<n;t+=3){ unsigned a=a_[I[t]],b=a_[I[t+1]],c=a_[I[t+2]]; if(a!=b&&b!=c&&a!=c){ I[m]=a; I[m+1]=b; I[m+2]=c; m+=3; } } n=m; if(!n) break;
  }
  free(q); free(ini); free(ady); free(a_); free(borde); free(tocado); free(sig); free(ant); free(ed); return n; }
'''


def _lib():
    f = os.path.join(tempfile.gettempdir(), 'simplifica_' + hashlib.md5(_C.encode()).hexdigest()[:10])
    if not os.path.exists(f + '.so'):
        open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'; subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', t, f + '.c', '-lm'], check=True); os.replace(t, f + '.so')
    L = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int; L.simplificar.argtypes = [p, i, p, i, ctypes.c_float]; L.simplificar.restype = i; return L

SIMPLIFY_ERROR_ABSOLUTE = 4
def simplify(destino, indices, puntos, target_index_count=0, target_error=.01, options=0):
    """La misma llamada que hace prismas.py con meshoptimizer: escribe en `destino` y devuelve cuántos índices quedaron."""
    P = np.ascontiguousarray(puntos, np.float32); I = np.ascontiguousarray(indices, np.uint32).copy(); n = simplify.lib.simplificar(I.ctypes.data, len(I), P.ctypes.data, len(P), float(target_error)); destino[:n] = I[:n]; return n


def usar():
    """Que `import meshoptimizer` funcione aunque no esté instalado."""
    try: import meshoptimizer
    except ImportError:
        if not hasattr(simplify, 'lib'): simplify.lib = _lib()
        m = types.ModuleType('meshoptimizer'); m.simplify = simplify; m.SIMPLIFY_ERROR_ABSOLUTE = SIMPLIFY_ERROR_ABSOLUTE; sys.modules['meshoptimizer'] = m


if __name__ == '__main__':                                                          # prueba: una esfera
    usar(); import meshoptimizer as mo; k = 64; a = np.linspace(0, np.pi, k); b = np.linspace(0, 2*np.pi, k, endpoint=False); P = np.array([(np.sin(x)*np.cos(y), np.cos(x), np.sin(x)*np.sin(y)) for x in a for y in b], np.float32)
    I = np.array([q for i in range(k - 1) for j in range(k) for q in ((i*k + j, i*k + (j + 1) % k, (i + 1)*k + j), (i*k + (j + 1) % k, (i + 1)*k + (j + 1) % k, (i + 1)*k + j))], np.uint32); u, v = np.unique(np.round(P, 5), axis=0, return_inverse=True); I = v.reshape(-1)[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])].reshape(-1).astype(np.uint32)
    for e in (.001, .005, .02, .1): d = np.zeros(len(I), np.uint32); n = mo.simplify(d, I, u.astype(np.float32), 0, e, 4); print(e, len(I)//3, '->', n//3, 'radio mínimo', round(float(np.linalg.norm(u[d[:n]].reshape(-1, 3, 3).mean(1), axis=1).min()), 4))
