// Rasterizador simple: triángulos de color plano con z-buffer. Coordenadas ya en píxeles.
#include <math.h>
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
