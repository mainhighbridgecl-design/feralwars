shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
varying flat float tipo;
varying flat float sello_oeste;
varying float pliegue;
uniform float noche = 0.0;
void vertex(){
	tipo=UV2.x;
	vec3 pos=MODEL_MATRIX[3].xyz;
	sello_oeste=1.0-step(0.075,distance(pos,vec3(143.19,20.14,499.5)));
	float fase=TIME*2.06+dot(pos.xz,vec2(0.48,0.19));
	float t=UV.x;
	float y=UV.y;
	float onda=sin(fase-6.0*t+1.7*y)+0.31*sin(fase*1.73-13.0*t-2.9*y);
	vec3 aire=soplo_mira(pos.xz,TIME,clima_mira);
	onda=(onda*0.94+0.29*dot(aire.xy,normalize(MODEL_MATRIX[2].xz+vec2(0.0001))))*aire.z;
	pliegue=1.0;
	if (tipo>0.5 && tipo<2.5){
		float libre=tipo<1.5 ? y*y : t;
		VERTEX.z+=onda*libre*(tipo<1.5 ? 0.086 : 0.158);
		VERTEX.y+=0.034*aire.z*libre*sin(fase*0.87+6.0*t);
		pliegue+=0.092*onda*libre;
	}
	if(tipo>2.5 && tipo<3.5){
		float falda=smoothstep(0.375,0.5,abs(UV.y-0.5));
		VERTEX.z+=0.018*falda*onda;
		VERTEX.y+=0.018*aire.z*falda*sin(fase+UV.x*13.0);
	}
}
void fragment(){
	vec3 color=COLOR.rgb;
	if (tipo>0.5 && tipo<2.5) {
		vec2 p=UV-vec2(0.5,0.46);
		if(tipo<1.5)p.y-=0.18*abs(2.0*p.x)*UV.y;
		p.y*=tipo<1.5 ? 2.37 : 0.73;
		float radio=tipo<1.5 ? 0.315 : 0.228;
		float borde=min(min(UV.x,1.0-UV.x),min(UV.y,1.0-UV.y));
		float aa=clamp(0.51*max(fwidth(p.x),fwidth(p.y)),0.002,0.035);
		float hilo=1.0-smoothstep(0.008,0.008+aa*0.64,abs(borde-0.053));
		float luna=max(length(p)-radio,radio*0.91-length(p-vec2(0.095,-0.054)));
		vec2 q=abs(p-vec2(0.079,-0.034));
		float estrella=pow(sqrt(q.x)+sqrt(q.y),2.0)-0.113;
		float dibujo=1.0-smoothstep(-aa,aa,min(estrella,luna));
		color=mix(color,vec3(1.0,0.742,0.34),max(hilo,dibujo));
	} else if(tipo>2.5 && tipo<3.5) {
		float banda=mod(floor(min(0.9999,UV.x)*5.0),2.0);
		float cenefa=1.0-smoothstep(0.006,0.016,abs(abs(UV.y-0.5)-0.474));
		color=mix(color,vec3(1.0,0.90,0.69)*pliegue,banda);
		color=mix(color,vec3(0.93,0.56,0.195),cenefa);
	}
	ALBEDO=color*pliegue;
	ROUGHNESS=0.87;
	BACKLIGHT=color*0.14;
	EMISSION=color*(tipo>3.5 ? 0.54+0.64*noche : 0.065+0.12*noche);
	EMISSION+=vec3(1.0,0.69,0.26)*sello_oeste*noche*smoothstep(0.59,0.92,color.r)*0.56;
}
