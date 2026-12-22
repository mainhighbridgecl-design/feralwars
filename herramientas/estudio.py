"""Estudio: dibuja modelos por piezas (GLB) sin Godot, con sombras proyectadas, oro que refleja, cielo y piso.

Usa la escena, las texturas y las partículas de espectro_elementos/ (vista.py, rast.c) y agrega un sombreado por píxel:
luz principal con mapa de sombras suave, relleno, sol de contraluz, luces de punto, reflejo del cielo en el metal, piso de
piedra con un sol de oro incrustado y cielo de amanecer.

    st = Estudio(1280, 720)
    im = st.dibujar(st.triangulos(esc, mundo), camara(...), fov=32, luces=[(pos, color, fuerza, alcance)], particulas=P, planos=Q)
"""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'espectro_elementos'))
import vista
from vista import Escena, camara, srgb2lin

_C = r'''
#include <math.h>
#include <stdlib.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
static inline float cl(float x){return x<0?0:(x>1?1:x);} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline void nor(float*a){float l=1.0f/sqrtf(dot(a,a)+1e-12f);a[0]*=l;a[1]*=l;a[2]*=l;}
#define CAJA \
    int x0=(int)floorf(mn(v[0],mn(v[3],v[6]))),x1=(int)ceilf(mx(v[0],mx(v[3],v[6]))); \
    int y0=(int)floorf(mn(v[1],mn(v[4],v[7]))),y1=(int)ceilf(mx(v[1],mx(v[4],v[7]))); \
    if(x1<0||y1<0||x0>=W||y0>=H) continue; if(x0<0)x0=0; if(y0<0)y0=0; if(x1>W-1)x1=W-1; if(y1>H-1)y1=H-1; \
    float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar;
/* mapa de sombras: profundidad desde la luz (ortografica) */
void mapa(int W,int n,const float*T,float*Z){ int H=W;
  for(int t=0;t<n;t++){ const float*v=T+t*9; CAJA
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f;
      float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue;
      float z=a*v[2]+b*v[5]+c*v[8]; int k=y*W+x; if(z<Z[k]) Z[k]=z; } } }
/* que triangulo se ve en cada pixel (1/z) */
void ids(int W,int H,int n,const float*T,float*IZ,int*ID){
  for(int t=0;t<n;t++){ const float*v=T+t*9; if(v[2]<=.02f||v[5]<=.02f||v[8]<=.02f) continue; CAJA
    float i0=1/v[2],i1=1/v[5],i2=1/v[8];
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f;
      float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue;
      float z=a*i0+b*i1+c*i2; int k=y*W+x; if(z>IZ[k]){IZ[k]=z;ID[k]=t;} } } }
static float hsh(int x,int y){ unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)/16777215.0f; }
static float rui(float x,float y){ int i=(int)floorf(x),j=(int)floorf(y); float u=x-i,v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v);
  return (hsh(i,j)*(1-u)+hsh(i+1,j)*u)*(1-v)+(hsh(i,j+1)*(1-u)+hsh(i+1,j+1)*u)*v; }
/* E: 0-2 horizonte, 3-5 bajo, 6-8 medio, 9-11 alto, 12-14 dir del sol, 15-17 color del sol, 18 nubes, 19 estrellas, 20-22 horizonte lejos del sol */
static void cielo(const float*d,const float*E,float*o,int fino){
  float e=d[1]; float a=ss(-.02f,.13f,e),b=ss(.10f,.38f,e),c=ss(.32f,.85f,e);
  float ha=(d[0]*E[12]+d[2]*E[14])/sqrtf((d[0]*d[0]+d[2]*d[2])*(E[12]*E[12]+E[14]*E[14])+1e-6f); ha=ss(.10f,1.0f,ha); ha=ha*ha*.55f+ha*.45f;
  for(int k=0;k<3;k++){ float hz=E[20+k]*(1-ha)+E[k]*ha,ba=(E[6+k]*.75f+E[20+k]*.25f)*(1-ha)+E[3+k]*ha; float h=hz*(1-a)+ba*a; h=h*(1-b)+E[6+k]*b; o[k]=h*(1-c)+E[9+k]*c; }
  float s=mx(0,dot(d,E+12)); float g=powf(s,7)*.11f+powf(s,34)*.34f+powf(s,260)*1.0f; if(fino) g+=ss(.9990f,.9994f,s)*5.0f;
  if(fino&&E[18]>0&&e>-.02f){ float n=0,am=.5f,fx=d[0]/(e+.14f)*1.05f+13,fy=d[2]/(e+.14f)*1.05f+7; for(int k=0;k<5;k++){ n+=am*rui(fx+k*17.3f,fy+k*9.1f); fx*=2.03f; fy*=2.1f; am*=.5f; }
    float q=ss(.50f,.74f,n)*E[18]*ss(.0f,.07f,e)*(1-ss(.40f,.75f,e)); float lz=.35f+1.3f*powf(s,3);
    o[0]=o[0]*(1-q)+q*(E[0]*.55f+E[15]*.30f*lz); o[1]=o[1]*(1-q)+q*(E[1]*.55f+E[16]*.24f*lz); o[2]=o[2]*(1-q)+q*(E[2]*.60f+E[17]*.24f*lz); }
  if(fino&&E[19]>0&&e>.22f){ float az=atan2f(d[0],d[2])*70,el=e*70; int i=(int)floorf(az),j=(int)floorf(el); float r=hsh(i+7,j+3); if(r>.965f){ float x=az-i-.5f-(hsh(i,j)-.5f)*.6f,y=el-j-.5f-(hsh(j,i)-.5f)*.6f;
      float q=expf(-(x*x+y*y)*70)*(r-.965f)*28*E[19]*ss(.22f,.55f,e); o[0]+=q;o[1]+=q;o[2]+=q*1.1f; } }
  for(int k=0;k<3;k++) o[k]+=E[15+k]*g; }
static float sombra(const float*SM,int R,const float*M,const float*p,float bias,int n,float paso){
  float u=M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],v=M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],d=M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11]-bias; float s=0,w=0;
  if(n>1){ int c=0; float e=n*paso; for(int q=0;q<9;q++){ int x=(int)(u+(q%3-1)*e),y=(int)(v+(q/3-1)*e); c+=(x<0||y<0||x>=R||y>=R||SM[y*R+x]>=d); } if(c==9) return 1; if(c==0) return 0; }
  for(int j=-n;j<=n;j++) for(int i=-n;i<=n;i++){ float q=1-(i*i+j*j)/(float)(2*n*n+1.5f); int x=(int)(u+i*paso),y=(int)(v+j*paso); w+=q; if(x<0||y<0||x>=R||y>=R||SM[y*R+x]>=d) s+=q; } return s/w; }
/* L: 0-2 dir clave,3-5 color; 6-8 dir relleno,9-11 color; 12-14 dir contraluz,15-17 color; 18-20 amb cielo; 21-23 amb suelo; 24-26 borde
   G: 0-2 piedra, 3-5 junta, 6-8 oro, 9 corrimiento x, 10 z, 11 emblema, 12 reflejo, 13 niebla, 14 baldosa */
typedef struct{ int W,H,R,nl; const float*TR,*NO,*CO,*EM,*ME,*C,*L,*SM,*M,*PL,*E,*G; } Esc;
static void punto(const Esc*Q,float fx_,float fy_,int id,float*o,float*oe,float*zb){
  const float*TR=Q->TR,*NO=Q->NO,*CO=Q->CO,*EM=Q->EM,*ME=Q->ME,*C=Q->C,*L=Q->L,*SM=Q->SM,*M=Q->M,*PL=Q->PL,*E=Q->E,*G=Q->G; int R=Q->R,nl=Q->nl;
  const float*cam=C,*r=C+3,*u=C+6,*f=C+9; float foc=C[12];
    float a=(fx_-Q->W*.5f)/foc,b=-(fy_-Q->H*.5f)/foc; float d[3],dn[3]; for(int q=0;q<3;q++) dn[q]=d[q]=f[q]+r[q]*a+u[q]*b; nor(dn);
    oe[0]=oe[1]=oe[2]=0;
    if(id>=0){ const float*p0=TR+id*9,*A=CO+id*3,*e=EM+id*3; float n[3]={NO[id*3],NO[id*3+1],NO[id*3+2]}; float w[3]={p0[0]-cam[0],p0[1]-cam[1],p0[2]-cam[2]}; float dd=dot(d,n);
      float t=fabsf(dd)>1e-6f?dot(w,n)/dd:0; float p[3]={cam[0]+d[0]*t,cam[1]+d[1]*t,cam[2]+d[2]*t}; *zb=t; float v[3]={-dn[0],-dn[1],-dn[2]}; if(dot(n,v)<0){n[0]=-n[0];n[1]=-n[1];n[2]=-n[2];}
      float nl_=mx(0,dot(n,L)),sh=0; if(nl_>0){ float q[3]={p[0]+n[0]*.018f,p[1]+n[1]*.018f,p[2]+n[2]*.018f}; sh=sombra(SM,R,M,q,.012f,1,1.4f); }
      float nf=mx(0,dot(n,L+6)),nc=mx(0,dot(n,L+12)),h=.5f+.5f*n[1],nv=mx(0,dot(n,v)),fr=powf(1-nv,3)*(.45f+.55f*h); float me=ME[id];
      float hv[3]={L[0]+v[0],L[1]+v[1],L[2]+v[2]}; nor(hv); float es=powf(mx(0,dot(n,hv)),me>0?34:14)*sh*(me>0?1.1f:.05f); float rr[3]={2*nv*n[0]-v[0],2*nv*n[1]-v[1],2*nv*n[2]-v[2]},ev[3]; if(me>0) cielo(rr,E,ev,0);
      float lp[3]={0,0,0}; for(int q=0;q<nl;q++){ const float*P=PL+q*7; float z[3]={P[0]-p[0],P[1]-p[1],P[2]-p[2]}; float D=sqrtf(dot(z,z)); if(D>P[6]) continue; float at=1-D/P[6]; at*=at; float c=mx(0,dot(n,z)/D)*.85f+.15f; for(int s=0;s<3;s++) lp[s]+=P[3+s]*at*c; }
      for(int q=0;q<3;q++){ float lz=L[18+q]*h+L[21+q]*(1-h)+L[3+q]*nl_*sh+L[9+q]*nf+L[15+q]*nc+lp[q]; float c=A[q]*lz; if(me>0) c=c*(1-me*.55f)+A[q]*(ev[q]*1.35f+.10f)*me*.75f; c+=(me>0?A[q]*1.3f:1)*es*L[3+q]+fr*L[24+q]*(.35f+.65f*A[q]); o[q]=c+e[q]; oe[q]=e[q]; }
      return; }
    cielo(dn,E,o,1); *zb=1e9f;
    if(d[1]<-1e-4f){ float t=-cam[1]/d[1]; float px=cam[0]+d[0]*t,pz=cam[2]+d[2]*t; float ds=sqrtf(px*px+pz*pz); float fo=expf(-powf(ds/G[13],2.2f)); if(fo<.004f) return; *zb=t;
      float pw=t/foc*(1/mx(.10f,-dn[1]))*.5f; float gx=px+G[9],gz=pz+G[10],B=G[14]; float fx=gx/B-floorf(gx/B),fz=gz/B-floorf(gz/B); float jx=mn(fx,1-fx)*B,jz=mn(fz,1-fz)*B;
      float ju=1-ss(.014f,.014f+pw+.008f,mn(jx,jz)); float to=.90f+.20f*hsh((int)floorf(gx/B)+31,(int)floorf(gz/B)+77)+.05f*(rui(gx*5,gz*5)-.5f); float ba[3]; for(int q=0;q<3;q++) ba[q]=(G[q]*to)*(1-ju)+G[3+q]*ju; float oro=0;
      if(G[11]>0){ float ra=sqrtf(px*px+pz*pz),an=atan2f(px,pz); float em=ra<4.35f?1:0; if(em>0){ for(int q=0;q<3;q++) ba[q]=G[q]*(ra<2.55f?.92f:(ra<3.95f?1.06f:.86f)); }
        float rs[5]={2.55f,2.72f,3.95f,4.10f,4.35f},gr[5]={.050f,.016f,.016f,.046f,.014f}; for(int q=0;q<5;q++) oro=mx(oro,1-ss(gr[q],gr[q]+pw+.004f,fabsf(ra-rs[q])));
        float se=an*24/6.2831853f; float fr_=fabsf(se-roundf(se))*6.2831853f/24*ra; int par=((int)roundf(se))&1; float r0=2.80f,r1=par?3.40f:3.86f; if(ra>r0&&ra<r1){ float w_=(par?.075f:.120f)*(1-(ra-r0)/(r1-r0)); oro=mx(oro,1-ss(w_,w_+pw+.004f,fr_)); }
        oro*=G[11]; }
      for(int q=0;q<3;q++) ba[q]=ba[q]*(1-oro)+G[6+q]*oro;
      float p[3]={px,0,pz}; float sh=sombra(SM,R,M,p,.01f,3,2.6f); float lp[3]={0,0,0}; for(int q=0;q<nl;q++){ const float*P=PL+q*7; float z[3]={P[0]-px,P[1],P[2]-pz}; float D=sqrtf(dot(z,z)); if(D>P[6]) continue; float at=1-D/P[6]; at*=at; float c=P[1]/D*.8f+.2f; for(int s=0;s<3;s++) lp[s]+=P[3+s]*at*c; }
      float rf[3]={dn[0],-dn[1],dn[2]},ev[3]; cielo(rf,E,ev,0); float fr=G[12]*(.12f+.88f*powf(1+dn[1],4))+oro*.30f;
      for(int q=0;q<3;q++){ float c=ba[q]*(L[18+q]*.9f+L[3+q]*mx(0,L[1])*(.12f+.88f*sh)+L[15+q]*mx(0,L[13])+lp[q])+ev[q]*fr*(q==0?1:1)*(.55f+.45f*sh); o[q]=o[q]*(1-fo)+c*fo; } } }
/* una sola cuenta por pixel de salida cuando las muestras caen en la misma cara (o en el fondo); en los bordes, todas */
void sombrear(int W,int H,const int*ID,const float*TR,const float*NO,const float*CO,const float*EM,const float*ME,const float*C,const float*L,int R,const float*SM,const float*M,
              int nl,const float*PL,const float*E,const float*G,float*OUT,float*OE,float*ZB,int S){
  Esc Q={W,H,R,nl,TR,NO,CO,EM,ME,C,L,SM,M,PL,E,G};
  for(int y=0;y+S<=H;y+=S) for(int x=0;x+S<=W;x+=S){ int id=ID[y*W+x],ig=1; for(int j=0;j<S&&ig;j++) for(int i=0;i<S;i++) if(ID[(y+j)*W+x+i]!=id){ig=0;break;}
    if(ig){ float o[3],e[3],z; punto(&Q,x+S*.5f,y+S*.5f,id,o,e,&z); for(int j=0;j<S;j++) for(int i=0;i<S;i++){ int k=(y+j)*W+x+i; for(int q=0;q<3;q++){OUT[k*3+q]=o[q];OE[k*3+q]=e[q];} ZB[k]=z; } }
    else for(int j=0;j<S;j++) for(int i=0;i<S;i++){ int k=(y+j)*W+x+i; punto(&Q,x+i+.5f,y+j+.5f,ID[k],OUT+k*3,OE+k*3,ZB+k); } } }
static inline float tn(float x){ return x/(1+x*.42f)*1.25f; }
void salida(int W,int H,int ss_,const float*OUT,const float*IMT,const float*COB,const float*SUM,const float*BL,int bw,int bh,float br,float vin,float cons,unsigned char*U,const unsigned char*LUT){
  int w=W/ss_,h=H/ss_; float iv=1.0f/(ss_*ss_);
  for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float bx=mx(0,mn(bw-1.001f,(x+.5f)/w*bw-.5f)),by=mx(0,mn(bh-1.001f,(y+.5f)/h*bh-.5f)); int i=(int)bx,j=(int)by; float u=bx-i,v=by-j; float b[3];
    for(int q=0;q<3;q++) b[q]=(BL[(j*bw+i)*3+q]*(1-u)+BL[(j*bw+i+1)*3+q]*u)*(1-v)+(BL[((j+1)*bw+i)*3+q]*(1-u)+BL[((j+1)*bw+i+1)*3+q]*u)*v;
    float vx=(x+.5f)/w-.5f,vy=(y+.5f)/h-.5f; float vg=1-vin*(vx*vx+vy*vy)*1.6f; float a[3]={0,0,0};
    for(int sy=0;sy<ss_;sy++) for(int sx=0;sx<ss_;sx++){ int k=(y*ss_+sy)*W+x*ss_+sx; float c[3]; for(int q=0;q<3;q++) c[q]=mx(0,(OUT[k*3+q]*(1-COB[k])+IMT[k*3+q]+SUM[k*3+q]+b[q])*vg*br);
      float m=mx(c[0],mx(c[1],c[2])),f=m>1e-6f?tn(m)/m:0; for(int q=0;q<3;q++) a[q]+=mn(1,cons*c[q]*f+(1-cons)*tn(c[q])); }
    for(int q=0;q<3;q++) U[(y*w+x)*3+q]=LUT[(int)(mn(1,a[q]*iv)*4095)]; } }
'''


def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'estudio_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'):
            open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'
            subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', t, f + '.c', '-lm'], check=True); os.replace(t, f + '.so')
        L = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int
        L.mapa.argtypes = [i, i, p, p]; L.ids.argtypes = [i, i, i, p, p, p]; L.sombrear.argtypes = [i, i] + [p]*8 + [i, p, p, i, p, p, p, p, p, p, i]
        fl = ctypes.c_float; L.salida.argtypes = [i, i, i, p, p, p, p, p, i, i, fl, fl, fl, p, p]; _lib.x = L
    return _lib.x
_lib.x = None

def hx(h): return srgb2lin(np.array([int(h.lstrip('#')[i:i + 2], 16)/255 for i in (0, 2, 4)]))
def dire(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])

# ambientes: luz, cielo y piso
def alba(sol=168.0, alto=5.0, clave=-34.0):
    """Amanecer: el sol a "sol" grados (180 = detrás del modelo), la luz clave desde "clave"."""
    return dict(clave=(dire(clave, 48), hx('fff0dc')*1.60), relleno=(dire(clave + 105, 20), hx('a99bff')*.36), contraluz=(dire(sol, 22), hx('ffad62')*1.45), amb=(hx('b9b0ea')*.50, hx('b9826c')*.26), borde=hx('ffbe72')*.55,
                cielo=(hx('f08a58')*.52, hx('a0467a')*.34, hx('38306e')*.28, hx('0f1539')*.34), lejos=hx('4a3a72')*.34, sol=(dire(sol, alto), np.array([1.0, .54, .22])*.90), nubes=.85, estrellas=1.0,
                piso=dict(piedra=hx('625a82')*.36, junta=hx('241f3c')*.50, oro=hx('eaa730')*.60, emblema=1.0, reflejo=.55, niebla=18.0, baldosa=1.5))
ALBA = alba()
ESTUDIO_LISO = dict(clave=(dire(-34, 50), hx('fff4e4')*1.7), relleno=(dire(70, 22), hx('b9c4ff')*.38), contraluz=(dire(165, 30), hx('ffd9a8')*.9), amb=(hx('cfd2ea')*.52, hx('b9a08e')*.28), borde=hx('ffffff')*.30,
                    cielo=(hx('5a5276'), hx('564e72'), hx('48415f'), hx('3a344e')), lejos=hx('5a5276'), sol=(dire(180, -60), np.zeros(3)), nubes=0.0, estrellas=0.0,
                    piso=dict(piedra=hx('5c5478')*.78, junta=hx('5c5478')*.78, oro=hx('5c5478'), emblema=0.0, reflejo=.05, niebla=13.0, baldosa=50.0))


class Estudio:
    def __init__(s, W, H, ss=2, R=2048): s.W, s.H, s.ss, s.R = W, H, ss, R; s.cache = {}; s.sin_sombra = None          # lo que brilla más que esto no hace sombra (estelas, estrellas)

    def _pieza(s, esc):
        """Triángulos de cada pieza en su espacio (una vez por escena)."""
        k = id(esc)
        if k not in s.cache:
            L = []; mats = esc.j['materials']
            for i, n in enumerate(esc.nodos):
                if 'mesh' not in n: continue
                P_, C_, E_, M_ = [], [], [], []
                for P, idx, C, mat in esc.prims[n['mesh']]:
                    md = mats[mat] if mat is not None else {}; pb = md.get('pbrMetallicRoughness', {}); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])
                    em = np.array(md.get('emissiveFactor', [0, 0, 0]), float)*md.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1.0)
                    c = np.ones((len(P), 3)) if C is None else (C if C.max() <= 1.5 else srgb2lin(C/(65535.0 if C.max() > 255 else 255.0)))
                    P_.append(P[idx]); C_.append((c*base)[idx].mean(1)); E_.append(np.repeat(em[None], len(idx), 0)); M_.append(np.full(len(idx), min(1.0, pb.get('metallicFactor', 0)*2.2) if pb.get('metallicFactor', 0) >= .3 else 0.0))
                L.append((i, np.concatenate(P_), np.concatenate(C_), np.concatenate(E_), np.concatenate(M_)))
            s.cache[k] = L
        return s.cache[k]

    def triangulos(s, esc, mundo, ocultar=(), tinte=None, ganancia=1.0, emision=.22):
        """ganancia y emision: 2 y 1 para los modelos hechos a la medida de la luz del juego (prismas.py); 1 y .22 para el resto."""
        T, C, E, M = [], [], [], []
        for i, P, c, e, me in s._pieza(esc):
            m = mundo[i]
            if esc.nodos[i]['name'] in ocultar or np.linalg.norm(m[:3, :3], axis=0).min() < 8e-3: continue
            T.append(P @ m[:3, :3].T + m[:3, 3]); C.append(c*ganancia if tinte is None else c*ganancia*tinte); E.append(e*emision); M.append(me)
        return np.concatenate(T), np.concatenate(C), np.concatenate(E), np.concatenate(M)

    @staticmethod
    def sobre_piso(tris, y=0.0):
        """Corta lo que queda bajo el piso (lo enterrado no se ve)."""
        T, C, E, M = tris; b = T[:, :, 1] < y; n = b.sum(1)
        if not n.any(): return tris
        sal = [(T[n == 0], C[n == 0], E[n == 0], M[n == 0])]
        for k in (1, 2):
            q = np.where(n == k)[0]
            if not len(q): continue
            i = np.argmax(b[q] if k == 1 else ~b[q], 1); r = np.arange(len(q)); A, B, D = T[q][r, i], T[q][r, (i + 1) % 3], T[q][r, (i + 2) % 3]          # A: el vértice distinto a los otros dos
            c = lambda P, Q: P + (Q - P)*((y - P[:, 1])/(Q[:, 1] - P[:, 1]))[:, None]; ab, ad = c(A, B), c(A, D)
            for t in ([np.stack([A, ab, ad], 1)] if k == 2 else [np.stack([ab, B, D], 1), np.stack([ab, D, ad], 1)]): sal.append((t, C[q], E[q], M[q]))
        return tuple(np.concatenate(x) for x in zip(*sal))

    def dibujar(s, tris, cam, fov=32.0, amb=ALBA, luces=(), particulas=None, planos=None, glow=1.0, corre=(0, 0), centro=(0, 1.8, 0), radio=5.2, brillo=1.0, emblema=None, vineta=.55):
        L_ = _lib(); W, H, R = s.W*s.ss, s.H*s.ss, s.R; f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32)); ptr = lambda a: a.ctypes.data
        if isinstance(tris, list): tris = tuple(np.concatenate(q) for q in zip(*tris))
        T, C, E, M = tris; pos, r, u, f = cam; foc = (H/2)/math.tan(math.radians(fov)/2)
        N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))
        rel = T.reshape(-1, 3) - pos; zc = rel @ f; z2 = np.maximum(zc, 1e-6); S = f32(np.stack([W/2 + (rel @ r)/z2*foc, H/2 - (rel @ u)/z2*foc, zc], -1).reshape(-1, 9))
        IZ = np.zeros((H, W), np.float32); ID = np.full((H, W), -1, np.int32); L_.ids(W, H, len(S), ptr(S), ptr(IZ), ptr(ID))
        # mapa de sombras desde la luz clave
        d = amb['clave'][0]; a1 = np.cross([0, 1, 0], d); a1 /= np.linalg.norm(a1); a2 = np.cross(d, a1); c = np.asarray(centro, float); k = R/(2*radio)
        MM = np.array([[*(a1*k), R/2 - np.dot(a1, c)*k], [*(a2*k), R/2 - np.dot(a2, c)*k], [*(-d), 60 + np.dot(d, c)]]); q = T.reshape(-1, 3) @ MM[:, :3].T + MM[:, 3]
        SM = np.full((R, R), 1e9, np.float32); Q = f32(q.reshape(-1, 9) if s.sin_sombra is None else q.reshape(-1, 9)[E.max(1) < s.sin_sombra]); L_.mapa(R, len(Q), ptr(Q), ptr(SM))
        luz = f32(np.concatenate([d, amb['clave'][1], amb['relleno'][0], amb['relleno'][1], amb['contraluz'][0], amb['contraluz'][1], amb['amb'][0], amb['amb'][1], amb['borde']]))
        env = f32(np.concatenate([*amb['cielo'], amb['sol'][0], amb['sol'][1], [amb['nubes'], amb['estrellas']], amb['lejos']])); g = amb['piso']
        gr = f32(np.concatenate([g['piedra'], g['junta'], g['oro'], [corre[0], corre[1], g['emblema'] if emblema is None else emblema, g['reflejo'], g['niebla'], g['baldosa']]]))
        PL = f32(np.array([[*p, *(np.asarray(c_, float)*e_), al] for p, c_, e_, al in luces]).reshape(-1, 7)) if len(luces) else np.zeros((1, 7), np.float32)
        out, emi, zb = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); CA = f32(np.concatenate([pos, r, u, f, [foc]]))
        TT, NN, CC, EE, ME, MF = f32(T.reshape(-1, 9)), f32(N), f32(C), f32(E), f32(M), f32(MM.reshape(-1))
        L_.sombrear(W, H, ptr(ID), ptr(TT), ptr(NN), ptr(CC), ptr(EE), ptr(ME), ptr(CA), ptr(luz), R, ptr(SM), ptr(MF), len(luces), ptr(PL), ptr(env), ptr(gr), ptr(out), ptr(emi), ptr(zb), s.ss)
        suma, imt, cob = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); s._particulas(particulas, planos, pos, r, u, f, foc, W, H, zb, suma, imt, cob)
        ss = s.ss*s.H/720; q = cv2.resize(emi, (W//4, H//4), interpolation=cv2.INTER_AREA)*.5 + cv2.resize(suma, (W//4, H//4), interpolation=cv2.INTER_AREA)*.55
        g1, g2, g3 = (cv2.GaussianBlur(q, (0, 0), x*ss) for x in (1.8, 6.0, 15.0)); bl = f32((g1*.50 + g2*.40 + g3*.30)*glow); U = np.zeros((s.H, s.W, 3), np.uint8)
        x = np.arange(4096)/4095; lut = (np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4) - .055)*255 + .5).astype(np.uint8)
        L_.salida(W, H, s.ss, ptr(out), ptr(imt), ptr(cob), ptr(suma), ptr(bl), bl.shape[1], bl.shape[0], brillo, vineta, .72, ptr(U), ptr(lut)); return U

    @staticmethod
    def _particulas(P, planos, pos, r, u, f, foc, W, H, zb, suma, imt, cob):
        TX = vista._texturas(); TS = TX.shape[1]
        def proj(p): rel = np.asarray(p, float) - pos; z = rel @ f; z2 = np.maximum(z, 1e-6); return W/2 + (rel @ r)/z2*foc, H/2 - (rel @ u)/z2*foc, z
        if planos:
            Q = []
            for esq, tex, colr, ad in planos:
                E = np.asarray(esq, float); nd = 1 if max(np.linalg.norm(E[1] - E[0]), np.linalg.norm(E[3] - E[0])) < .25 else 6
                for i in range(nd):
                    for k in range(nd):
                        us, vs = [i/nd, (i + 1)/nd, (i + 1)/nd, i/nd], [k/nd, k/nd, (k + 1)/nd, (k + 1)/nd]; sx, sy, z = proj(np.array([E[0]*(1 - a)*(1 - b) + E[1]*a*(1 - b) + E[2]*a*b + E[3]*(1 - a)*b for a, b in zip(us, vs)])); fila = []
                        for m in range(4): fila += [sx[m], sy[m], z[m] - .02, us[m], vs[m]]
                        Q.append(fila + [tex] + list(colr) + [1.0 if ad else 0.0])
            Q = np.ascontiguousarray(np.array(Q, np.float32)).reshape(-1); vista._lib.quads(W, H, len(Q)//26, Q.ctypes.data, zb.ctypes.data, suma.ctypes.data, imt.ctypes.data, cob.ctypes.data, TX.ctypes.data, TS)
        if P is not None and len(P['pos']):
            sx, sy, z = proj(P['pos']); rad = P['tam']*.5/np.maximum(z, 1e-3)*foc; rot = np.asarray(P['rot'], float).copy(); est = np.asarray(P['estira'], float); al = est > 1.001
            if al.any(): x2, y2, _ = proj(P['pos'][al] + np.asarray(P['dir'], float)[al]*.05); rot[al] = np.arctan2(y2 - sy[al], x2 - sx[al])
            S = np.stack([sx, sy, z, rad, rot, P['tex'], P['col'][:, 0], P['col'][:, 1], P['col'][:, 2], P['col'][:, 3], P['add'].astype(np.float32), P['suave'], est], 1).astype(np.float32)
            ok = (z > .05) & (P['col'][:, 3] > .002); S = S[ok]; add = P['add'][ok]; mz_ = S[~add]; mz_ = mz_[np.argsort(-mz_[:, 2])]; S = np.ascontiguousarray(np.concatenate([mz_, S[add]]))
            vista._lib.sprites(W, H, len(S), S.ctypes.data, zb.ctypes.data, suma.ctypes.data, imt.ctypes.data, cob.ctypes.data, TX.ctypes.data, TS)
