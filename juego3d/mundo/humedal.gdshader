shader_type spatial;
render_mode cull_disabled, diffuse_lambert,world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
varying vec3 sitio;
varying vec3 guia;
void vertex(){
	if(UV2.y>10.5)VERTEX.xz+=hierba_mira(VERTEX,TIME)*.078*UV.x*UV.x;
	sitio=VERTEX;
	guia=NORMAL;
}
void fragment(){
	vec3 p=sitio;
	vec3 cara=normalize(cross(dFdx(p),dFdy(p)));
	if(dot(cara,guia)<0.)cara=-cara;
	vec3 n=normalize(mix(guia,cara,.29));
	float tipo=UV2.y;
	vec2 plano=vec2(p.x+.41*p.z,p.z-.41*p.x);
	vec2 pared=vec2(.74*p.x+.68*p.z,p.y+.043*p.x-.029*p.z);
	float ancho=texture(grano,plano*.036+vec2(.11,.31)).r;
	float manchas=texture(grano,(plano+vec2(-.46,.66)*p.y)*.136+vec2(ancho*.1)).r;
	float grumos=texture(grano,pared*vec2(.135,.27)+manchas*.106).r;
	float detalle=texture(grano,(plano+vec2(-.64,.79)*p.y)*.75).r;
	float capa=p.y+.27*sin(p.x*.93+p.z*.37)+.21*sin(p.z*1.26-p.x*.357)+grumos*.38+detalle*.064;
	float vetas=texture(grano,vec2(pared.x*.095,capa*.65)).r;
	float mezcla=clamp(.52+.87*(manchas-.51)+.69*(ancho-.5)+.26*(detalle-.5),0.,1.);
	float granito=clamp(.52+.93*(grumos-.51)+.36*(vetas-.51)+.26*(detalle-.49),0.,1.);
	vec3 humus=mix(vec3(.211,.183,.158),vec3(.491,.381,.274),granito);
	float filo=1.-smoothstep(.05,.151,abs(fract(capa*.83+vetas*.28)-.5));
	humus*=.84+.23*vetas+.18*mezcla+.09*filo;
	vec3 piedra=mix(vec3(.167,.215,.256),vec3(.553,.554,.522),granito*.73+.27*mezcla);
	vec3 musgo=mix(vec3(.094,.265,.177),vec3(.519,.679,.312),mezcla*.82+.18*grumos)*(.82+.38*detalle);
	vec3 color=COLOR.rgb;
	if(tipo<5.5){
		float gris=smoothstep(3.15,4.36,tipo);
		float pasto=smoothstep(.45,.86,UV.x+.23*(manchas-.53)+.14*detalle+.15*n.y);
		float tierra=smoothstep(.25,.72,n.y*.86+.15*UV.x+.23*(grumos-.46));
		vec3 verde=color*(.61+.48*mezcla+.11*detalle);
		verde=mix(verde,musgo,.29+.18*ancho);
		verde=mix(verde,vec3(.58,.71,.275),.57*smoothstep(.46,.83,mezcla*.75+.25*detalle));
		float tapiz=smoothstep(.49,.77,.31*grumos+.43*manchas+.22*ancho+.093*detalle+.34*UV.x+.14*n.y);
		color=mix(humus,piedra,max(gris,smoothstep(.55,.77,.54*manchas+.31*ancho+.15*grumos))*.88);
		float quebrado=smoothstep(.133,.46,n.y+.34*(mezcla-.45)+.26*(grumos-.5));
		color=mix(color,musgo,max(tapiz,quebrado*.84));
		color=mix(color,verde,.58*quebrado);
		vec3 limo=mix(humus,musgo,.34*mezcla);
		color=mix(color,mix(verde,mix(limo,piedra,smoothstep(4.,5.,tipo)),gris),pasto*tierra);
	}else if(tipo<7.5){
		float grieta=.5+.5*sin(UV.y*39.+sin(UV.x*16.)+1.68*grumos);
		color*=.56+.29*grieta+.34*granito;
		if(tipo>7.2){
			float corte=.5+.5*sin(264.*UV.y+sin(14.*UV.x+UV.y*28.)+1.9*detalle);
			color*=.69+.22*corte+.31*grumos;
		}
	}else if(tipo<8.5){
		float anillo=.5+.5*cos(UV.x*41.+.63*sin(UV.y*19.)+1.3*grumos);
		color*=.78+.13*anillo+.17*granito;
	}else if(tipo<9.5){
		color*=.81+.12*manchas+.24*detalle;
	}else if(tipo<10.5){
		color=mix(piedra,COLOR.rgb,.36)*(.78+.31*vetas+.10*filo);
		float liquen=.29*manchas+.25*grumos+.31*detalle+.34*UV.x+.185*n.y;
		float grietas=smoothstep(.68,.87,grumos+.18*vetas)*(1.-smoothstep(.008,.052,abs(fract(.92*capa+.28*manchas)-.5)));
		color*=1.-.28*grietas;
		color=mix(color,musgo,smoothstep(.654,.813,liquen));
	}else{
		color*=.82+.28*detalle;
		BACKLIGHT=color*.29;
	}
	float mojado=1.-smoothstep(2.95,4.56,p.y+manchas*.38);
	ALBEDO=color*(tipo<5.5||tipo>9.5?UV.y:1.)*(1.-.32*mojado);
	ROUGHNESS=.91-.49*mojado;
	SPECULAR=.10+.23*mojado;
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
