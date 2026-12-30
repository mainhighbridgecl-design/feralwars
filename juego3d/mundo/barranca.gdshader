shader_type spatial;
render_mode cull_disabled, diffuse_lambert, world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
varying vec3 sitio;
varying vec3 guia;
void vertex(){
	if(UV2.y>10.5)VERTEX.xz+=hierba_mira(VERTEX,TIME-.21*UV.x)*.119*UV.x*UV.x;
	sitio=VERTEX;
	guia=NORMAL;
}
void fragment(){
	vec3 p=sitio;
	vec3 cara=normalize(cross(dFdx(p),dFdy(p)));
	if(dot(cara,guia)<0.)cara=-cara;
	vec3 n=normalize(mix(guia,cara,UV2.y>9.5?.52:.28));
	vec2 xz=vec2(p.x+.32*p.z,p.z-.32*p.x);
	vec2 perfil=vec2(.74*p.x+.81*p.z,p.y+.072*p.x-.045*p.z);
	float campo=texture(grano,xz*.043+perfil.y*.011).r;
	float trozo=texture(grano,xz*.181+vec2(.056,-.124)*p.y+.12*campo).r;
	float motas=texture(grano,xz*.741+vec2(.364,-.671)*p.y).r;
	float banco=perfil.y+.22*sin(perfil.x*1.38)+.18*trozo+.077*motas;
	float lineas=texture(grano,vec2(perfil.x*.124,banco*.59)).r;
	float rugoso=clamp(.64*lineas+.36*trozo+.244*(motas-.5),.0,1.);
	float matiz=clamp(.33*campo+.46*trozo+.36*motas-.057,0.,1.);
	float veta=abs(fract(banco*.82+lineas*.08)-.5);
	float surco=(1.-smoothstep(.009,.041,veta))*smoothstep(.35,.83,rugoso);
	float filo=(1.-smoothstep(.015,.06,abs(veta-.081)))*smoothstep(.48,.87,lineas);
	vec3 esquisto=mix(vec3(.143,.165,.209),vec3(.534,.537,.518),rugoso);
	vec3 humus=mix(vec3(.253,.176,.141),vec3(.537,.394,.263),rugoso);
	vec3 roca=mix(humus,esquisto,smoothstep(.21,.72,.69*campo+.31*trozo+.20));
	vec3 musgo=mix(vec3(.087,.219,.144),vec3(.577,.698,.219),smoothstep(.14,.95,matiz));
	vec3 tierra=mix(COLOR.rgb,musgo,.27)*(.65+.39*matiz+.245*motas);
	float pendiente=smoothstep(.32,.79,n.y+.37*(trozo-.5));
	float vega=smoothstep(.48,.92,UV.x+.21*(motas-.5))*pendiente;
	float verde=.58*matiz+.19*campo+.23*lineas+.15*UV.x+.274*n.y;
	float liquen=smoothstep(.628,.801,verde+.045*trozo);
	// La huella del camino se desgasta hacia las dos cunetas.
	if(p.x>=2112. && p.x<2166. && p.z>364. && p.z<380.){
		float centro=369.+6.*smoothstep(2127.,2144.,p.x)+.263*sin(p.x*.71)+.37*(campo-.5);
		float ancho=abs(p.z-centro)+.75*(motas-.57)+.63*(trozo-.47);
		float rodado=1.-smoothstep(2.11,3.07,ancho);
		float ruedas=smoothstep(.079,.36,abs(ancho-1.22));
		vec3 arena=mix(vec3(.483,.326,.19),vec3(.875,.74,.508),.38*campo+.44*trozo+.19*motas);
		tierra=mix(tierra,arena*(.88+.12*ruedas),rodado);
	}
	float mojado=1.-smoothstep(3.14,5.75,p.y+.86*trozo);
	vec3 tono=COLOR.rgb;
	if(UV2.y>6.5 && UV2.y<7.5){
		float corteza=.5+.5*sin(UV.y*39.+sin(UV.x*16.)+1.31*lineas);
		tono*=.56+.34*corteza+.26*motas;
	}else if(UV2.y>8.5 && UV2.y<9.5){
		tono=mix(tono,humus,.39)*(.82+.36*rugoso-.19*surco);
		tono=mix(tono,musgo,.43*smoothstep(.62,.79,verde));
	}else if(UV2.y<10.5){
		if(UV2.y>9.5)roca=mix(esquisto,COLOR.rgb,.31)*(.76+.44*rugoso);
		roca*=1.-.355*surco+.105*filo+.12*(motas-.5);
		tono=mix(roca,musgo*(.65+.67*motas),liquen);
		if(UV2.y<9.5)tono=mix(tono,tierra,vega);
		tono*=mix(vec3(1.),vec3(.56,.65,.73),mojado);
	}else{
		tono*=.86+.28*motas;
		BACKLIGHT=tono*.33;
	}
	ALBEDO=tono*((UV2.y>6.5 && UV2.y<7.5)?1.:UV.y);
	ROUGHNESS=.913-.53*mojado;
	SPECULAR=.11+.27*mojado;
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
