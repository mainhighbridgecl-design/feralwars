shader_type spatial;
render_mode world_vertex_coords,cull_disabled,diffuse_lambert;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
varying vec3 lugar;
varying vec3 normal_mundo;
void vertex(){
 lugar=VERTEX;
 normal_mundo=NORMAL;
}
// Las dos placas más cercanas trazan una fisura móvil.
float placas(vec2 a){
 vec2 u=floor(a);
 vec2 v=a-u;
 float m=8.0;
 float k=8.0;
 for(int j=-1;j<2;j++){
  for(int i=-1;i<2;i++){
   vec2 b=vec2(float(i),float(j));
   vec2 h=fract((u+b)*vec2(.3121,.1734)+vec2(.1382,.5932));
   h=fract((h.yx+3.36)*(h+13.75)*(h+2.1));
   vec2 r=b+.015+.97*h-v;
   float d=dot(r,r);
   k=min(k,max(d,m));
   m=min(m,d);
  }
 }
 return sqrt(k)-sqrt(m);
}
void fragment(){
 vec3 n=normalize(normal_mundo);
 vec2 p=UV;
 vec2 roca=p+vec2(0.39,0.61)*lugar.y;
 float ancho=UV2.x;
 float canal=UV2.y;
 float tono=texture(grano,roca*0.086).r;
 float veta=texture(grano,vec2(roca.x*.29,lugar.y*1.11+roca.y*.17+tono*.38)).r;
 float granito=texture(grano,roca*.77+veta*.12).r;
 float aspereza=texture(grano,roca*2.21).r;
 float rotura=(granito-.5)*.13+(tono-.5)*.23+(aspereza-.5)*.05;
 float dist=ancho+rotura;
 float activo=smoothstep(-.12,.08,dist);
 float borde=exp(-max(-dist,0.)*1.56);
 float cerro=texture(grano,p*.021+vec2(lugar.y*.014,.0)).r;
 float estrato=sin(lugar.y*1.04+tono*5.1+roca.x*1.26+roca.y*.94+veta*1.35+cerro*17.);
 float escoria=smoothstep(.17,.78,estrato);
 vec3 c=mix(vec3(.96,.94,.97),vec3(1.08,1.06,1.04),escoria)*COLOR.rgb*(.11+tono*.62+veta*.27+granito*.35+aspereza*.13+cerro*.54);
 float brillo=exp(-max(-dist,0.)*.53)*(.77-.5*n.y+veta*.25);
 float halo=(.39*brillo+.42*borde)*(.42+veta*1.15+tono*.21);
 EMISSION=vec3(1.,.164,.022)*(halo+.26*exp(-abs(canal+2.85)*.59));
 if(dist<-.05 && dist>-5.85 && canal>1.1 && COLOR.a>.002){
  vec2 corte=p*.89+vec2(tono*.59+veta*.18,granito*.24+lugar.y*.32);
  float falla=placas(corte);
  float grieta=1.-smoothstep(.008,.058,falla);
  float grieton=1.-smoothstep(.015,.18,falla);
  float intensidad=COLOR.a*(1.-smoothstep(.37,5.8,-dist))*smoothstep(.34,.67,tono*.47+veta*.53);
  float pulso=.7+.23*sin(2.2*TIME+dot(corte,vec2(.7,1.2)));
  EMISSION+=vec3(1.,.135,.006)*intensidad*(grieta*.98+grieton*.37)*pulso;
  c*=1.-.51*grieton*intensidad;
 }
 ALBEDO=c;
 if(dist>-.13){
  float lago=1.-smoothstep(-5.2,-2.0,canal);
  float ond=texture(grano,p*.078+vec2(.04,-.032)*TIME).r;
  vec2 cauce=vec2(ancho*.32+ond*.7+tono*.21,length(p)*.24-TIME*.28);
  vec2 costra=mix(cauce,p*.24+vec2(.04,.018)*TIME,lago);
  float veta1=texture(grano,costra*.59+vec2(veta,ond)*.07).r;
  float veta2=texture(grano,costra*1.16+vec2(veta1,tono)*.17).r;
  float veta3=texture(grano,costra*2.81+vec2(veta2,granito)*.19).r;
  float n1=veta1*.54+veta2*.35+veta3*.11;
  vec2 turbulencia=vec2(tono,ond)-vec2(.5);
  vec2 erosion=vec2(sin(p.y*.77+p.x*.23+TIME*.3),cos(p.x*.65-p.y*.36-TIME*.28));
  vec2 arrastre=vec2(ancho*.49+tono*.31,length(p)*.22-TIME*.43);
  vec2 remolino=mat2(vec2(.84,-.54),vec2(.54,.84))*p*.36+TIME*vec2(.041,-.069);
  float roturas=placas(mix(arrastre,remolino,lago)+turbulencia*.37+erosion*.162);
  float zonas=texture(grano,costra*.126+erosion*.024).r;
  roturas=clamp(roturas*.82+(zonas-.47)*.44+(veta1-.47)*.175,.0,.86);
  float piel=smoothstep(.072,.212,roturas)*smoothstep(.378,.55,n1*.45+zonas*.55+.13*(1.-smoothstep(.0,.39,dist)));
  float hilo=1.-smoothstep(.0,.083,roturas);
  float centro=clamp(.34+.35*smoothstep(.06,1.08,dist)+.184*hilo+.068*sin(1.16*TIME+length(p)*.69)+.8*(.5-n1)+.58*(.53-zonas)+.16*(veta3-.52),0.,1.);
  vec3 fundida=mix(vec3(.59,.026,.002),vec3(1.,.19,.006),smoothstep(.08,.61,centro));
  fundida=mix(fundida,vec3(1.,.69,.126),smoothstep(.64,1.,centro));
  fundida*=1.0-.958*piel;
  EMISSION=mix(EMISSION,fundida*1.58+vec3(.42,.14,.017)*hilo,activo);
  ALBEDO=mix(c,fundida*.6+c*.37,activo);
 }
 ROUGHNESS=mix(.96,.52,activo);
 SPECULAR=.048;
}
