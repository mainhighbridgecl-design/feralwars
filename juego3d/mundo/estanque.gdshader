shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_lambert;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
varying vec3 sitio;
varying vec3 guia;
void vertex(){
	float tipo=UV2.x;
	if(tipo>.5 && tipo<2.5){
		float b=smoothstep(3.,4.55,VERTEX.y)*smoothstep(0.,.46,UV.x);
		VERTEX.xz+=hierba_mira(VERTEX,TIME)*(.031+.116*b)*b;
	}else if(tipo>2.5){
		float t=TIME*2.12+UV2.y;
		if(tipo<5.5){
			vec2 celda=floor(VERTEX.xz/3.)*3.+vec2(1.5);
			vec3 aire=soplo_mira(celda,TIME,clima_mira);
			VERTEX.y+=(.009*sin(t)+.004*sin(t*1.67))*aire.z;
			VERTEX.xz+=aire.xy*aire.z*(.037+.014*sin(t*1.71));
		}else{
			VERTEX.xz+=UV*(.078+.071*sin(t-.62));
		}
	}
	sitio=VERTEX;
	guia=NORMAL;
}
void fragment(){
	float tipo=UV2.x;
	vec3 n=normalize(guia);
	vec3 p=sitio;
	vec3 tono=COLOR.rgb;
	if(tipo<.5){
		vec3 cara=normalize(cross(dFdx(p),dFdy(p)));
		if(dot(cara,n)<0.)cara=-cara;
		n=normalize(mix(n,cara,.45));
		vec2 q=vec2(p.x*.73+p.z*.66,p.y+.31*p.x-.19*p.z);
		vec2 alt=vec2(p.z*.73-p.x*.66,p.y-.31*p.z+.19*p.x);
		float eje=smoothstep(.13,.87,abs(dot(n.xz,vec2(.73,.66))));
		float a=mix(texture(grano,q*.182).r,texture(grano,alt*.182).r,eje);
		float b=mix(texture(grano,vec2(q.x,p.y+.37*a)*vec2(.49,1.52)).r,
			texture(grano,vec2(alt.x,p.y-.27*a)*vec2(.49,1.24)).r,eje);
		float c=texture(grano,(p.xz+vec2(.65,-.34)*p.y)*.86).r;
		float bandas=p.y+.37*(a-.5)+.19*(b-.5)+.137*sin(p.x*.87+p.z*.46);
		float pliegue=texture(grano,vec2(q.x*.13,bandas*.34)).r;
		float estrato=smoothstep(.31,.68,pliegue+.22*c-.17*b);
		float linea=abs(fract(bandas*.82+.19*b+.33*pliegue)-.5);
		float junta=(1.-smoothstep(.009,.042,linea))*smoothstep(.54,.76,a+.17*c);
		float vetas=.78+.21*estrato+.108*c-.19*junta;
		vec3 gris=mix(vec3(.168,.19,.229),vec3(.59,.547,.483),.37*a+.23*b+.09*c+.31*pliegue);
		vec3 musgo=mix(vec3(.106,.258,.149),vec3(.566,.709,.264),.73*b+.27*c);
		float liquen=smoothstep(.591,.781,.28*a+.28*b+.13*c+.31*pliegue+.21*n.y+.14*UV.x);
		tono=mix(mix(gris,tono,.31)*vetas,musgo,liquen)*(.74+.46*c);
		float seco=smoothstep(3.01,3.47,p.y+.13*b);
		tono*=.59+.41*seco;
		SPECULAR=.38-.27*seco;
		ROUGHNESS=.29+.62*seco;
	}else{
		if(tipo<1.5)tono*=.89+.15*cos(UV.y*7.9);
		else if(tipo<2.5)tono*=.72+.56*texture(grano,p.xz*2.+p.y*3.2).r;
		else if(tipo<3.5){
			float radio=length(UV);
			float angulo=atan(UV.y,UV.x+.00003);
			float nervio=1.-smoothstep(.012,.11,abs(sin(angulo*7.+.57*radio)));
			tono+=vec3(.19,.162,.047)*nervio*smoothstep(.19,.57,radio);
			tono=mix(tono,vec3(.674,.778,.327),.42*smoothstep(.94,1.,radio));
			tono*=.82+.32*texture(grano,p.xz*2.21).r;
		}else if(tipo<4.5){
			float vena=.48+.52*cos(UV.y*16.+UV.x*2.4);
			tono*=.92+.055*vena+.077*smoothstep(.28,.93,UV.x);
			tono+=.05*vec3(1.,.83,.54)*(1.-smoothstep(0.,.15,abs(UV.y)));
			EMISSION=tono*.084;
		}else if(tipo>5.5){
			float fase=TIME*2.12+UV2.y;
			float brillo=.5+.5*sin(fase+5.*UV.x-3.*UV.y);
			tono=mix(vec3(.139,.388,.406),tono,.18+.52*brillo);
			EMISSION=tono*.144;
		}
		ROUGHNESS=tipo<2.5?.74:.45;
		SPECULAR=tipo<2.5?.14:.24;
		BACKLIGHT=tono*(tipo<2.5?.26:.45);
	}
	ALBEDO=tono;
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
