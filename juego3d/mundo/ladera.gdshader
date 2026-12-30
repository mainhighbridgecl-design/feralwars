shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
varying vec3 lugar;
void vertex(){
	lugar=VERTEX;
	if(UV.x!=0.){
		vec3 sitio=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
		VERTEX.xz+=hierba_mira(sitio,TIME)*0.19*UV.x;
	}
}
// R es la altura del grano. G y B codifican la pendiente de las cavidades.
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
void fragment(){
	vec3 tono=COLOR.rgb;
	vec2 p=(lugar.xz+vec2(0.33,0.55)*lugar.y)*0.37;
	// Cruzar planos en las caras verticales para evitar vetas estiradas.
	vec3 f=texture(grano,p).rgb;
	vec3 normal_mundo=mat3(INV_VIEW_MATRIX)*NORMAL;
	float cara=(1.0-smoothstep(0.36,0.94,abs(normal_mundo.y)))*(1.0-UV.y);
	vec2 lado=vec2(lugar.x+lugar.z*0.84,lugar.y+0.31*lugar.z);
	f=mix(f,texture(grano,lado*0.41).rgb,cara*0.77);
	float zona=1.0-UV.y;
	float detalle=(f.r-0.52)*0.78+(texture(grano,p*0.31).r-0.52)*0.60;
	tono*=1.0+zona*clamp(detalle,-0.58,0.36);
	vec3 delta=vec3(f.g-0.5,0.0,f.b-0.5);
	NORMAL=normalize(NORMAL+(mat3(VIEW_MATRIX)*delta)*zona*0.64);
	float puntas=UV.y*clamp(UV.x*3.3,0.0,1.0);
	ALBEDO=tono*(1.0+0.075*puntas);
	BACKLIGHT=tono*0.18*puntas;
	ROUGHNESS=0.97;
}
