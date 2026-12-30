shader_type spatial;
render_mode cull_disabled, diffuse_lambert, world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
uniform float noche = 0.0;
varying vec3 mundo_oeste;
varying flat float pieza;

void vertex(){
	pieza=UV.x;
	mundo_oeste=VERTEX;
	if(pieza>3.5){
		vec2 d=hierba_mira(VERTEX,TIME)*UV.y;
		VERTEX.xz+=0.063*d;
		VERTEX.y+=0.014*length(d)*sin(6.2831853*TIME+VERTEX.z*3.1);
	}
}

void fragment(){
	vec3 p=mundo_oeste;
	vec3 color=COLOR.rgb;
	ROUGHNESS=0.89;
	SPECULAR=0.08;
	if(pieza<0.5){
		// Sombra húmeda, depósitos de musgo y luz del agua en la primera hilada.
		vec2 q=vec2(p.z-0.61*p.x,p.y+0.18*p.z+0.52*p.x);
		vec3 gr=texture(grano,q*0.47).rgb;
		float parche=texture(grano,q*0.154).r;
		float cota=p.y+0.33*(gr.r-0.5)+0.63*(parche-0.5);
		float agua=1.0-smoothstep(14.11,14.76,cota);
		if(p.x<134.5){agua=1.0-smoothstep(3.1,4.56,cota);}
		float verdin=(p.x<134.5?0.39:(1.0-smoothstep(14.31,15.71,cota)))*smoothstep(0.41,0.66,parche*0.58+gr.r*0.42);
		color*=0.83+gr.r*0.34+0.21*(parche-0.5);
		color=mix(color,vec3(0.23,0.39,0.22)*(0.52+gr.r),0.79*verdin);
		color*=mix(vec3(1.0),vec3(0.38,0.61,0.69),agua);
		float brillo=sin(4.5*q.x+TIME*1.34+gr.r*5.1+3.5*p.y);
		color+=vec3(0.041,0.13,0.112)*agua*smoothstep(0.62,1.0,brillo)*(1.0-noche);
		ROUGHNESS=0.94-0.55*agua;
		SPECULAR+=0.26*agua;
	} else if(pieza<1.5){
		float veta=texture(grano,vec2(p.x+p.z,p.y*6.4)*0.67).r;
		color*=0.76+0.44*veta;
		color*=mix(vec3(0.5,0.63,0.65),vec3(1.0),smoothstep(14.09,14.66,p.y+0.27*veta));
	} else if(pieza<2.5){
		color*=1.0+0.16*sin(2.1*p.y+1.29*p.x+1.47*p.z);
		ROUGHNESS=0.39;
		SPECULAR=0.56;
	} else if(pieza<3.5){
		EMISSION=color*mix(0.10,1.21,noche)*(0.98+0.02*sin(3.6*TIME+p.z));
	} else {
		BACKLIGHT=color*0.24;
		if(!FRONT_FACING){NORMAL=-NORMAL;}
	}
	ALBEDO=color;
}
