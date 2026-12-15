// Rasterizador ortográfico simple para revisar modelos sin Godot (lo compila herramientas/pose_ociosa_vista.py).
// Entrada: triángulos (9 float + rgb + relleno). Salida: PPM. Uso: rasterizar in.bin out.ppm W H yaw pitch [escala]
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct { float p[9]; unsigned char c[3]; unsigned char pad; } Tri;
int main(int argc, char** argv){
  if(argc<7){fprintf(stderr,"uso: rast in.bin out.ppm W H yaw pitch escala\n");return 1;}
  FILE* f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f)/sizeof(Tri); fseek(f,0,SEEK_SET);
  Tri* t=malloc(n*sizeof(Tri)); if(fread(t,sizeof(Tri),n,f)!=(size_t)n){return 1;} fclose(f);
  int W=atoi(argv[3]),H=atoi(argv[4]); float yaw=atof(argv[5]),pit=atof(argv[6]); float esc=argc>7?atof(argv[7]):0;
  float cy=cosf(yaw),sy=sinf(yaw),cp=cosf(pit),sp=sinf(pit);
  // vista: rotar yaw en Y, luego pitch en X
  float* zb=malloc(W*H*sizeof(float)); unsigned char* img=malloc(W*H*3);
  for(int i=0;i<W*H;i++){zb[i]=-1e30f; img[i*3]=236;img[i*3+1]=230;img[i*3+2]=214;}
  float minx=1e9,maxx=-1e9,miny=1e9,maxy=-1e9;
  float* q=malloc(n*9*sizeof(float));
  for(long i=0;i<n;i++) for(int k=0;k<3;k++){
    float x=t[i].p[k*3],y=t[i].p[k*3+1],z=t[i].p[k*3+2];
    float x1=cy*x+sy*z, z1=-sy*x+cy*z;
    float y2=cp*y-sp*z1, z2=sp*y+cp*z1;
    q[i*9+k*3]=x1; q[i*9+k*3+1]=y2; q[i*9+k*3+2]=z2;
    if(x1<minx)minx=x1; if(x1>maxx)maxx=x1; if(y2<miny)miny=y2; if(y2>maxy)maxy=y2;
  }
  float s= esc>0?esc: 0.9f*fminf(W/(maxx-minx),H/(maxy-miny));
  float ox=W*0.5f-(minx+maxx)*0.5f*s, oy=H*0.5f+(miny+maxy)*0.5f*s;
  float L[3]={-0.45f,0.8f,0.4f}; float ln=sqrtf(L[0]*L[0]+L[1]*L[1]+L[2]*L[2]); for(int k=0;k<3;k++)L[k]/=ln;
  for(long i=0;i<n;i++){
    float* a=q+i*9; float X[3],Y[3],Z[3];
    for(int k=0;k<3;k++){X[k]=ox+a[k*3]*s; Y[k]=oy-a[k*3+1]*s; Z[k]=a[k*3+2];}
    // normal en espacio de vista
    float ux=a[3]-a[0],uy=a[4]-a[1],uz=a[5]-a[2],vx=a[6]-a[0],vy=a[7]-a[1],vz=a[8]-a[2];
    float nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx; float nl=sqrtf(nx*nx+ny*ny+nz*nz); if(nl<1e-9)continue;
    nx/=nl;ny/=nl;nz/=nl; if(nz<0){nx=-nx;ny=-ny;nz=-nz;}
    float lum=0.55f+0.45f*fmaxf(0,nx*L[0]+ny*L[1]+nz*L[2]);
    int x0=(int)fmaxf(0,floorf(fminf(X[0],fminf(X[1],X[2])))), x1=(int)fminf(W-1,ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))));
    int y0=(int)fmaxf(0,floorf(fminf(Y[0],fminf(Y[1],Y[2])))), y1=(int)fminf(H-1,ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))));
    float d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2]); if(fabsf(d)<1e-9)continue;
    for(int py=y0;py<=y1;py++) for(int px=x0;px<=x1;px++){
      float fx=px+0.5f,fy=py+0.5f;
      float w0=((Y[1]-Y[2])*(fx-X[2])+(X[2]-X[1])*(fy-Y[2]))/d;
      float w1=((Y[2]-Y[0])*(fx-X[2])+(X[0]-X[2])*(fy-Y[2]))/d;
      float w2=1-w0-w1; if(w0<-1e-4||w1<-1e-4||w2<-1e-4)continue;
      float z=w0*Z[0]+w1*Z[1]+w2*Z[2]; int id=py*W+px;
      if(z>zb[id]){zb[id]=z; for(int k=0;k<3;k++){float c=t[i].c[k]*lum; img[id*3+k]=(unsigned char)(c>255?255:c);}}
    }
  }
  FILE* o=fopen(argv[2],"wb"); fprintf(o,"P6 %d %d 255\n",W,H); fwrite(img,1,W*H*3,o); fclose(o); return 0;
}
