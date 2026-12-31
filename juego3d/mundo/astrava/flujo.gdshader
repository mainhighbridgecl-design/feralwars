shader_type spatial;
render_mode world_vertex_coords,cull_disabled;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
varying vec3 sitio;
varying flat float fx;
void vertex(){
 fx=UV2.x;
 float fase=UV2.y;
 if(fx==1.0){
  float paso=UV.y-TIME;
  VERTEX+=NORMAL*(0.037*sin(paso*6.5+UV.x*4.0)+0.022*sin(paso*15.4-UV.x*3.2))*smoothstep(0.02,0.5,UV.y);
 }else if(fx==3.0 || fx==4.0){
  float vida=fract(fase+TIME*(fx==3.0?1.47:0.63));
  VERTEX+=vec3(cos(fase*85.0)*vida*UV.x,4.0*vida*(1.0-vida)*UV.y,sin(fase*85.0)*vida*UV.x);
 }else if(fx==9.0){
  float altura=8.6+14.9*fract(fase*24.361);
  float radio=6.3+7.96*fract(fase*41.334);
  float vida=fract(fase+TIME/sqrt(8.*altura/13.));
  float h=max(.0,vida-UV.y*.082);
  vec3 dir=vec3(cos(fase*53.),.0,sin(fase*53.));
  vec3 eje=dir*radio+vec3(0.,4.*altura*(1.-2.*h),0.);
  vec3 lado=normalize(cross(eje,CAMERA_POSITION_WORLD-VERTEX)+vec3(.00001));
  float grosor=(1.-.98*UV.y)*smoothstep(.0,.08,vida)*(1.-smoothstep(.6,.95,vida));
  VERTEX-=vec3(UV,0.);
  VERTEX+=dir*h*radio+vec3(0.,4.*altura*h*(1.-h),0.)+lado*UV.x*grosor;
 }else if(fx==6.0){
  VERTEX+=vec3(sin(fase+TIME*0.71),cos(fase+TIME),sin(fase*7.0+TIME*0.55))*0.38;
 }else if(fx==8.0){
  VERTEX.x+=sin(TIME*31.0+VERTEX.y+fase)*0.072;
 }
 sitio=VERTEX;
}
void fragment(){
 vec3 c=COLOR.rgb;
 float luz=0.22;
 float t=UV.y-TIME;
 if(fx==1.0){
  vec2 coord=vec2(UV.x,t);
  float hilo=texture(grano,coord*vec2(0.62,0.74)).r;
  float banda=texture(grano,coord*vec2(1.39,1.03)+hilo*0.142).r;
  float velo=texture(grano,coord*vec2(3.33,1.46)+banda*0.17).r;
  float espuma=smoothstep(0.46,0.76,hilo*0.34+banda*0.29+velo*0.37);
  float brillo=pow(0.5+0.5*sin(29.7*UV.x+hilo*4.1+banda*2.3),7.0);
  c=mix(c,vec3(0.84,1.0,1.0),min(1.0,espuma+brillo*0.29+smoothstep(0.82,1.21,UV.y)*0.61));
  luz=0.18+espuma*0.29;
 }else if(fx==2.0){
  float v=texture(grano,sitio.xz*0.73+sin(TIME*2.0+sitio.z)*0.14).r;
  if(v<0.29+UV.y*0.22){discard;}
  c=mix(c,vec3(1.0),v*0.52);
 }else if(fx==9.0){
  luz=1.93-UV.y*1.7;
 }else if(fx==4.0){
  luz=1.61;
 }else if(fx==5.0){
  float veta=texture(grano,vec2(UV.x,UV.y-TIME*0.23)*0.14).r;
  float rios=texture(grano,vec2(UV.x*0.54,t*0.33)+veta*0.07).r;
  float costra=smoothstep(0.52,0.73,veta*0.43+rios*0.57);
  c=mix(vec3(1.0,0.14,0.012),c,rios);
  c=mix(c,vec3(0.21,0.042,0.017),costra);
  luz=1.41-costra;
 }else if(fx==8.0){
  float reloj=fract((TIME-1.7)/5.0);
  if(reloj>0.123 || (reloj>0.041 && reloj<0.052)){discard;}
  luz=1.8;
 }else{luz=0.56+0.24*sin(TIME*2.3+UV2.y*7.0);}
 ALBEDO=c;
 EMISSION=c*luz;
 ROUGHNESS=0.34;
 SPECULAR=0.24;
}
