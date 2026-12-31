shader_type spatial;
render_mode cull_disabled,world_vertex_coords,diffuse_lambert;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
varying vec3 sitio;
varying vec3 norma;
varying flat float tipo;
void vertex(){
 tipo=UV2.x;
 if(tipo==3.0 || tipo==7.0){
  vec3 viento=soplo_mira(VERTEX.xz,TIME,clima_mira);
  float peso=UV2.y*(tipo==3.0?0.085:0.28);
  float onda=sin(TIME*2.55+VERTEX.y*1.17+VERTEX.x*0.88);
  VERTEX.xz+=peso*viento.z*(viento.xy*(1.0+0.47*onda)+vec2(0.18,0.71)*onda);
  VERTEX.y+=peso*viento.z*onda*0.22;
 }
 sitio=VERTEX;
 norma=NORMAL;
}
void fragment(){
 vec3 c=COLOR.rgb;
 vec3 n=normalize(norma);
 vec2 pl=mix(vec2(sitio.x+sitio.z*0.68,sitio.y+sitio.z*0.26),sitio.xz,smoothstep(0.63,0.93,abs(n.y)));
 float tono=texture(grano,pl*vec2(0.134,0.32)).r-0.5;
 float trazo=texture(grano,pl*vec2(0.33,1.6)+tono*0.15).r-0.5;
 float veta=texture(grano,pl*vec2(0.89,6.5)+tono*0.28).r-0.5;
 c*=1.0+0.42*tono+0.27*trazo+0.17*veta;
 vec3 vista=normalize(CAMERA_POSITION_WORLD-sitio);
 float borde=1.0-abs(dot(vista,n));
 ROUGHNESS=0.94;
 SPECULAR=0.03;
 if(tipo==13.0){
  float corteza=texture(grano,vec2((sitio.x+sitio.z*.61)*1.73,sitio.y*.31+tono*.23)).r;
  float humedad=clamp((n.y*.31+.68*corteza+.33*tono)*1.76-.52,.0,.94);
  c=mix(c*(.48+1.12*corteza),vec3(.236,.405,.10)*(.72+.61*veta+.49*tono),humedad);
  SPECULAR=.14;
  ROUGHNESS=.67;
 }else if(tipo==10.0){
  float vetas=texture(grano,vec2((sitio.x+sitio.z*.7)*2.35,sitio.y*.34+tono*.09)).r;
  c*=.47+vetas*.83+veta*.26;
  c+=vec3(.088,.042,.023)*pow(borde,3.)*(1.+trazo);
 }else if(tipo==11.0){
  float fuego=.51+.43*sin(TIME*1.8+UV2.y+sitio.y*1.3+veta*1.4);
  EMISSION=c*max(.1,fuego*1.38+.13);
 }else if(tipo==12.){
  EMISSION=c*(.37+.12*sin(TIME+sitio.y));
  ROUGHNESS=.53;
 }else if(tipo==1.0){
  c*=1.13+0.22*trazo;
  SPECULAR=0.62;
  ROUGHNESS=0.34;
  EMISSION=c*(0.09+0.34*borde*borde);
 }else if(tipo==2.0){
  EMISSION=c*(0.83+0.13*sin(TIME*1.77+sitio.y));
 }else if(tipo==3.0){
  BACKLIGHT=c*0.34;
 }else if(tipo==4.0){
  float h=clamp(UV.y,.0,1.);
  float filo=1.-smoothstep(.0,.013,min(UV.x,1.-UV.x));
  vec3 R=reflect(-vista,n);
  float giro=dot(R,vec3(.64,.32,-.54));
  float u=UV.x+.19*giro+.043*tono;
  float corte=h*2.9+u*.38+UV2.y*.63+.21*giro+.013*trazo;
  float faceta=abs(fract(corte)-.5);
  float atrapa=1.-smoothstep(.001,.012,faceta);
  float prisma=clamp(.5+giro*.49+.13*cos(7.72*corte),.0,1.);
  float vena=sin(7.9*h+UV2.y*2.26+sitio.y*.057+giro+TIME*.35);
  float luminancia=clamp(.4+.42*dot(n,normalize(vec3(-.4,.71,.62)))+.11*tono,.1,1.);
  vec3 profundo=mix(vec3(.078,.029,.246),vec3(.24,.056,.49),prisma);
  vec3 amatista=mix(profundo,c,clamp(.22+.39*h+.19*vena+.105*faceta,.0,.92));
  vec3 luz=mix(vec3(.18,.67,1.),vec3(1.,.46,.96),.5+.5*sin(UV2.y*1.43+3.*h+1.21*giro));
  c=mix(amatista,luz,.041+.28*prisma*prisma+.35*smoothstep(.71,1.,h));
  float glint=pow(clamp(dot(R,vec3(-.418,.837,.35)),.0,1.),38.);
  float velo=1.-smoothstep(.0,.35,abs(fract(.26*corte+.05*TIME)-.5));
  vec3 perfil=vec3(.62,.91,1.)*(.47*filo+.17*atrapa+.041*(1.-smoothstep(.0,.05,abs(fract(corte*3.)-.5)))+.126*borde*borde);
  EMISSION=c*(.24+.39*h+.13*velo)*luminancia+luz*(.58*pow(h,6.)+.061*velo+.32*glint)+perfil;
  SPECULAR=.47;
  ROUGHNESS=.19;
 }else if(tipo==5.0){
  float calor=smoothstep(0.01,0.55,UV.y+tono*0.18);
  EMISSION=vec3(1.0,0.21,0.015)*calor*calor*(0.18+0.05*sin(TIME*3.4+sitio.x));
 }
 if(tipo==0.0 && abs(sitio.x-1236.)<96. && abs(sitio.z-306.)<99.){
  vec3 foco=sitio-vec3(1236.,23.4,323.7);
  EMISSION+=vec3(.42,.17,1.)*((.22+.33*smoothstep(.0,.31,tono+trazo*.37))*(exp(-.07*dot(foco,foco))+.13));
 }
 ALBEDO=c;
}
