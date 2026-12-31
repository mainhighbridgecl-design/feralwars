shader_type spatial;
render_mode world_vertex_coords,cull_disabled,unshaded,depth_draw_never,blend_mix;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
varying vec2 esquina;
varying flat float fx;
varying float semilla;
varying float peso;
void vertex(){
 fx=UV2.x;
 semilla=UV2.y;
 esquina=sign(UV);
 vec3 centro=VERTEX-vec3(UV,0.0);
 vec3 ojo=CAMERA_POSITION_WORLD-centro;
 float distancia=length(ojo);
 vec3 derecha=normalize(cross(vec3(0.0,1.0,0.0001),normalize(ojo)));
 vec3 arriba=normalize(cross(ojo,derecha));
 peso=smoothstep(0.2,0.62,distancia);
 vec2 tam=UV;
 float t=TIME+semilla*24.0;
 if(fx==12.0){
  vec3 brisa=soplo_mira(centro.xz,TIME,clima_mira);
  float edad=fract(semilla+TIME*(.13+.07*fract(semilla*71.)));
  peso*=smoothstep(.0,.15,edad)*(1.-smoothstep(.68,1.,edad))*(1.-smoothstep(14.,36.,distancia));
  centro.y+=2.4-edad*4.7+.28*cos(t*1.3);
  centro.xz+=brisa.xy*brisa.z*edad*4.5+vec2(.63*sin(t*.74),.51*sin(t*1.13));
  float giro=3.71*t;
  tam=mat2(vec2(cos(giro),sin(giro)),vec2(-sin(giro),cos(giro)))*tam;
 }else if(fx==13.0){
  vec3 brisa=soplo_mira(centro.xz,TIME,clima_mira);
  float edad=fract(semilla+TIME*.31);
  peso*=sin(PI*edad);
  centro.y+=edad*2.44;
  centro.xz+=brisa.xy*brisa.z*edad*1.9+vec2(.19,.32)*sin(t);
  tam*=.43+.75*edad;
 }else if(fx==14.0){
  vec3 brisa=soplo_mira(centro.xz,TIME,clima_mira);
  float vida=fract(semilla+TIME*.38);
  peso*=smoothstep(.0,.12,vida)*(1.-smoothstep(.26,.97,vida));
  centro.xz+=vec2(cos(semilla*32.4),.62)*vida+brisa.xy*brisa.z*vida*1.56;
  centro.y+=1.22*vida;
  tam*=.37+vida*1.18;
 }else if(fx==10.0){
  float vida=fract(TIME*.061+semilla);
  peso*=smoothstep(0.,.07,vida)*(1.-smoothstep(.62,1.,vida));
  vec3 aire=soplo_mira(vec2(1234.5,616.5),TIME,clima_mira);
  vec2 rem=vec2(cos(32.73*semilla+vida*3.5),sin(semilla*52.+vida*4.));
  centro.y+=vida*46.;
  centro.xz+=vec2(18.,-5.)*vida*vida+rem*(.82+vida*6.)+aire.xy*aire.z*vida*vida*6.5;
  tam*=.39+1.72*vida;
 }else if(fx==11.0){
  float vida=fract(TIME*.26+semilla);
  peso*=smoothstep(0.,.12,vida)*(1.-smoothstep(.29,1.,vida));
  centro.y+=vida*11.;
  centro.xz+=vec2(cos(semilla*48.),sin(semilla*48.))*vida*2.;
  tam*=.54+vida*.82;
 }else if(fx==2.0){
  centro.xz+=vec2(0.13,0.17)*sin(vec2(t,t*0.77));
  centro.y+=0.16*cos(1.1*t);
  peso*=0.69+0.30*sin(t*2.6);
 }else if(fx==3.0){
  float vida=fract(TIME*0.103+semilla);
  peso*=smoothstep(0.0,0.12,vida)*(1.0-smoothstep(0.62,1.0,vida));
  centro+=vec3(vida*vida*11.0+sin(t*0.51)*vida*1.3,vida*27.0,vida*3.4);
  vec3 aire=soplo_mira(vec2(1234.5,616.5),TIME,clima_mira);
  centro.xz+=aire.xy*aire.z*(vida*vida*2.21);
  tam*=0.28+1.26*vida;
 }else if(fx>=4.0 && fx<=6.0){
  centro.x+=sin(t*0.45)*0.56;
  centro.y+=cos(t*0.74)*0.13;
  peso*=smoothstep(0.3,abs(UV.x)*0.84+0.71,distancia);
 }else if(fx==7.0){
  float ciclo=fract(TIME*0.41+semilla);
  peso*=sin(ciclo*PI);
  centro+=vec3(sin(semilla*31.0)*ciclo*2.3,9.0*ciclo,cos(semilla*46.0)*ciclo*1.6);
 }else if(fx==8.0){
  peso*=0.42+0.43*pow(0.5+0.5*sin(TIME*1.9+semilla*48.0),4.0);
 }else if(fx==9.0){
  peso*=0.32+0.67*exp(-abs(fract((TIME-1.7)/5.0)-0.06)*28.0);
 }
 VERTEX=centro+derecha*tam.x+arriba*tam.y;
}
float remolino(vec2 a){
 vec2 uv=fract(a);
 vec2 h=floor(a);
 vec4 i=h.x+vec4(0.0,1.0,0.0,1.0);
 vec4 j=h.y+vec4(0.0,0.0,1.0,1.0);
 vec4 k=fract(i*0.12717+j*0.32179);
 k=fract(k*(k+19.19)*(k+3.71));
 uv=uv*uv*(3.0-2.0*uv);
 return mix(mix(k.x,k.y,uv.x),mix(k.z,k.w,uv.x),uv.y);
}
void fragment(){
 float r=length(esquina);
 float a=max(0.0,1.0-r);
 vec3 c=COLOR.rgb;
 float t=TIME+semilla*23.0;
 if(fx==12.0){
  a=.76*(1.-smoothstep(.24,1.,r));
 }else if(fx==1.0 || fx==8.0 || fx==9.0){
  float halo=a*a*a;
  a=0.53*halo+0.24*pow(a,13.0);
  if(fx==8.0){
   vec2 cruz=abs(esquina);
   a+=exp(-min(cruz.x,cruz.y)*182.0)*pow(1.0-min(1.0,r),2.8)+pow(halo,9.0);
   c=mix(c,vec3(1.0),halo);
  }
 }else if(fx==2.0 || fx==7.0){
  a=0.48*a*a+smoothstep(0.73,0.93,a);
  c+=vec3(0.5)*smoothstep(0.78,0.99,a);
 }else{
  vec2 q=esquina*vec2(0.83,0.69)+vec2(t*0.029,-t*0.082);
  float u=remolino(q*3.7);
  float v=remolino(q*8.4+u*1.23+vec2(-0.12*t,-0.055*t));
  float w=remolino(q*16.3+v*1.71)*0.88+0.12*texture(grano,q*0.5).r;
  float nube=u*0.52+v*0.32+w*0.16;
  float densidad=smoothstep(0.02,0.46,a+(nube-0.58)*1.06)*smoothstep(0.0,0.22,a);
  if(fx==10.0){
   float edad=fract(TIME*.061+semilla);
   vec3 luz=mix(vec3(.97,.24,.025),vec3(.23,.083,.047),smoothstep(.07,.33,edad));
   c*=.38+1.17*nube+esquina.y*.41-esquina.x*.34;
   c+=luz*(1.-smoothstep(.28,.7,edad))*(1.-esquina.y*.48);
   a=densidad*.86;
  }else if(fx==11.0){
   c=mix(vec3(.72,.06,.003),vec3(1.,.75,.14),clamp(nube*1.78-.59-esquina.y*.35,0.,1.));
   a=densidad*.71;
  }else if(fx==3.0){
   float edad=fract(TIME*0.103+semilla);
   c=mix(vec3(0.91,0.235,0.04),c,smoothstep(0.0,0.29,edad));
   c*=0.4+1.4*nube+esquina.y*0.3;
   a=densidad*0.83;
  }else if(fx==13.0 || fx==14.0){a=densidad*.19;}
  else if(fx==4.0){a=densidad*0.31;}
  else if(fx==5.0){a=densidad*0.25;}
  else{
   c*=0.26+1.08*nube+0.29*esquina.y;
   c+=vec3(0.16,0.33,0.57)*exp(-abs(fract((TIME-1.7)/5.0)-0.06)*44.0);
   a=densidad*0.94;
  }
 }
 ALBEDO=c;
 ALPHA=clamp(a*peso,0.0,1.0);
}
