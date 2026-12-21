// Rasterizador simple: triángulos de color plano con z-buffer. Coordenadas ya en píxeles.
#include <math.h>
#include <stddef.h>
static inline float mn3(float a,float b,float c){float m=a<b?a:b;return m<c?m:c;}
static inline float mx3(float a,float b,float c){float m=a>b?a:b;return m>c?m:c;}
void raster(int W,int H,int n,const float* T,const float* C,float* Z,float* IMG,float* EMI){
  for(int t=0;t<n;t++){
    const float* v=T+t*9; const float* c=C+t*6;
    float x0=v[0],y0=v[1],z0=v[2],x1=v[3],y1=v[4],z1=v[5],x2=v[6],y2=v[7],z2=v[8];
    if(z0<=0||z1<=0||z2<=0) continue;
    int minx=(int)floorf(mn3(x0,x1,x2)),maxx=(int)ceilf(mx3(x0,x1,x2));
    int miny=(int)floorf(mn3(y0,y1,y2)),maxy=(int)ceilf(mx3(y0,y1,y2));
    if(maxx<0||maxy<0||minx>=W||miny>=H) continue;
    if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>W-1)maxx=W-1; if(maxy>H-1)maxy=H-1;
    float area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);
    if(fabsf(area)<1e-9f) continue;
    float ia=1.0f/area;
    for(int y=miny;y<=maxy;y++){
      float py=y+0.5f;
      for(int x=minx;x<=maxx;x++){
        float px=x+0.5f;
        float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*ia;
        float w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*ia;
        float w2=1.0f-w0-w1;
        if(w0<0||w1<0||w2<0) continue;
        float z=w0*z0+w1*z1+w2*z2;
        int k=y*W+x;
        if(z<Z[k]){Z[k]=z; IMG[k*3]=c[0];IMG[k*3+1]=c[1];IMG[k*3+2]=c[2]; EMI[k*3]=c[3];EMI[k*3+1]=c[4];EMI[k*3+2]=c[5];}
      }
    }
  }
}

// Triángulos translúcidos: se mezclan sobre lo ya dibujado si están delante (no escriben profundidad).
void raster_alfa(int W,int H,int n,const float* T,const float* C,const float* A,const float* Z,float* IMG,float* EMI,float* COB){
  for(int t=0;t<n;t++){
    const float* v=T+t*9; const float* c=C+t*6; float a=A[t];
    float x0=v[0],y0=v[1],z0=v[2],x1=v[3],y1=v[4],z1=v[5],x2=v[6],y2=v[7],z2=v[8];
    if(z0<=0||z1<=0||z2<=0) continue;
    int minx=(int)floorf(mn3(x0,x1,x2)),maxx=(int)ceilf(mx3(x0,x1,x2));
    int miny=(int)floorf(mn3(y0,y1,y2)),maxy=(int)ceilf(mx3(y0,y1,y2));
    if(maxx<0||maxy<0||minx>=W||miny>=H) continue;
    if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>W-1)maxx=W-1; if(maxy>H-1)maxy=H-1;
    float area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);
    if(fabsf(area)<1e-9f) continue;
    float ia=1.0f/area;
    for(int y=miny;y<=maxy;y++){
      float py=y+0.5f;
      for(int x=minx;x<=maxx;x++){
        float px=x+0.5f;
        float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*ia;
        float w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*ia;
        float w2=1.0f-w0-w1;
        if(w0<0||w1<0||w2<0) continue;
        float z=w0*z0+w1*z1+w2*z2;
        int k=y*W+x;
        if(z<Z[k]){
          IMG[k*3]=IMG[k*3]*(1-a)+c[0]*a; IMG[k*3+1]=IMG[k*3+1]*(1-a)+c[1]*a; IMG[k*3+2]=IMG[k*3+2]*(1-a)+c[2]*a;
          COB[k]=COB[k]+a*(1-COB[k]);
          EMI[k*3]+=c[3]*a; EMI[k*3+1]+=c[4]*a; EMI[k*3+2]+=c[5]*a;
        }
      }
    }
  }
}

// Partículas: sprites mirando a la cámara con textura (RGBA, TSxTS), mezcla aditiva o alfa, con borde suave contra la geometría.
// S por sprite (12 floats): sx, sy, z, radio_px, giro, textura, r, g, b, a, aditivo, suave(metros)
static inline void muestra(const float* T,int TS,float u,float v,float* o){
  if(u<0)u=0; if(v<0)v=0; if(u>TS-1.001f)u=TS-1.001f; if(v>TS-1.001f)v=TS-1.001f;
  int x0=(int)u,y0=(int)v; float fx=u-x0,fy=v-y0;
  const float* p00=T+(y0*TS+x0)*4; const float* p10=p00+4; const float* p01=p00+TS*4; const float* p11=p01+4;
  for(int c=0;c<4;c++) o[c]=(p00[c]*(1-fx)+p10[c]*fx)*(1-fy)+(p01[c]*(1-fx)+p11[c]*fx)*fy;
}
void sprites(int W,int H,int n,const float* S,const float* Z,float* ADD,float* IMT,float* COB,const float* TEX,int TS){
  for(int i=0;i<n;i++){
    const float* s=S+i*13;
    float sx=s[0],sy=s[1],z=s[2],rad=s[3],rot=s[4]; int tex=(int)s[5];
    float cr=s[6],cg=s[7],cb=s[8],ca=s[9]; int add=s[10]>0.5f; float suave=s[11]; float est=s[12]; if(est<1.0f) est=1.0f;
    if(z<=0||rad<0.5f||ca<=0.001f) continue;
    float ext=rad*est*1.42f;
    int x0=(int)floorf(sx-ext),x1=(int)ceilf(sx+ext),y0=(int)floorf(sy-ext),y1=(int)ceilf(sy+ext);
    if(x1<0||y1<0||x0>=W||y0>=H) continue;
    if(x0<0)x0=0; if(y0<0)y0=0; if(x1>W-1)x1=W-1; if(y1>H-1)y1=H-1;
    float cs=cosf(rot),sn=sinf(rot); const float* T=TEX+(size_t)tex*TS*TS*4;
    for(int y=y0;y<=y1;y++){
      float dy=(y+0.5f-sy)/rad;
      for(int x=x0;x<=x1;x++){
        float dx=(x+0.5f-sx)/rad;
        float u= (cs*dx+sn*dy)/est, v= -sn*dx+cs*dy;   // giro en pantalla; u se estira a lo largo del movimiento
        if(u<-1||u>1||v<-1||v>1) continue;
        int k=y*W+x;
        float f=1.0f;
        if(Z[k]<1e8f){ float dz=Z[k]-z; if(dz<=0) continue; if(suave>0){ f=dz/suave; if(f>1)f=1; } }
        float t[4]; muestra(T,TS,(u*0.5f+0.5f)*(TS-1),(v*0.5f+0.5f)*(TS-1),t);
        float a=t[3]*ca*f; if(a<=0.0005f) continue;
        if(add){ ADD[k*3]+=cr*t[0]*a; ADD[k*3+1]+=cg*t[1]*a; ADD[k*3+2]+=cb*t[2]*a; }
        else { if(a>1)a=1; IMT[k*3]=IMT[k*3]*(1-a)+cr*t[0]*a; IMT[k*3+1]=IMT[k*3+1]*(1-a)+cg*t[1]*a; IMT[k*3+2]=IMT[k*3+2]*(1-a)+cb*t[2]*a; COB[k]=COB[k]+a*(1-COB[k]); }
      }
    }
  }
}
// Cuadros planos (ondas en el suelo, sellos): Q por cuadro = 4 esquinas (sx,sy,z,u,v) = 20 floats + textura,r,g,b,a,aditivo = 26
void quads(int W,int H,int n,const float* Q,const float* Z,float* ADD,float* IMT,float* COB,const float* TEX,int TS){
  for(int i=0;i<n;i++){
    const float* q=Q+i*26; int tex=(int)q[20]; float cr=q[21],cg=q[22],cb=q[23],ca=q[24]; int add=q[25]>0.5f;
    const float* T=TEX+(size_t)tex*TS*TS*4;
    for(int tr=0;tr<2;tr++){
      int ia=0, ib=tr==0?1:2, ic=tr==0?2:3;
      const float *A=q+ia*5,*B=q+ib*5,*C=q+ic*5;
      if(A[2]<=0||B[2]<=0||C[2]<=0) continue;
      int minx=(int)floorf(mn3(A[0],B[0],C[0])),maxx=(int)ceilf(mx3(A[0],B[0],C[0]));
      int miny=(int)floorf(mn3(A[1],B[1],C[1])),maxy=(int)ceilf(mx3(A[1],B[1],C[1]));
      if(maxx<0||maxy<0||minx>=W||miny>=H) continue;
      if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>W-1)maxx=W-1; if(maxy>H-1)maxy=H-1;
      float area=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]); if(fabsf(area)<1e-9f) continue; float ia_=1.0f/area;
      for(int y=miny;y<=maxy;y++) for(int x=minx;x<=maxx;x++){
        float px=x+0.5f,py=y+0.5f;
        float w0=((B[0]-px)*(C[1]-py)-(C[0]-px)*(B[1]-py))*ia_;
        float w1=((C[0]-px)*(A[1]-py)-(A[0]-px)*(C[1]-py))*ia_;
        float w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
        float z=w0*A[2]+w1*B[2]+w2*C[2]; int k=y*W+x; if(z>=Z[k]) continue;
        float u=w0*A[3]+w1*B[3]+w2*C[3], v=w0*A[4]+w1*B[4]+w2*C[4];
        float t[4]; muestra(T,TS,u*(TS-1),v*(TS-1),t); float a=t[3]*ca; if(a<=0.0005f) continue;
        if(add){ ADD[k*3]+=cr*t[0]*a; ADD[k*3+1]+=cg*t[1]*a; ADD[k*3+2]+=cb*t[2]*a; }
        else { if(a>1)a=1; IMT[k*3]=IMT[k*3]*(1-a)+cr*t[0]*a; IMT[k*3+1]=IMT[k*3+1]*(1-a)+cg*t[1]*a; IMT[k*3+2]=IMT[k*3+2]*(1-a)+cb*t[2]*a; COB[k]=COB[k]+a*(1-COB[k]); }
      }
    }
  }
}
