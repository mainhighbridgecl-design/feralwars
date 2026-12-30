shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_lambert;
uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
varying vec3 posicion;
varying flat float clase;
void vertex(){
	clase=COLOR.r;
	if(clase>0.8){
		float h=UV.y;
		float ciclo=sqrt(8.0*h/9.8);
		float t=fract(TIME/ciclo+COLOR.g)*ciclo;
		VERTEX.y+=4.9*t*(ciclo-t);
		VERTEX.xz+=vec2(cos(UV.x),-sin(UV.x))*t*1.34;
	} else if(clase>0.4){
		VERTEX.y+=0.102*sin(TIME*5.74+UV.x+VERTEX.x*2.1+VERTEX.z)*COLOR.g;
	} else if(clase>0.1){
		float paso=UV.y-TIME;
		float onda=0.048*sin(UV.x*12.5+paso*5.4)+0.075*sin(UV.x*6.9+paso*9.6);
		VERTEX+=NORMAL*onda*smoothstep(0.0,0.6,UV.y);
	}
	posicion=VERTEX;
}
void fragment(){
	float u=UV.x;
	float t=UV.y-TIME;
	float reguero=texture(grano,vec2(u*0.34,t*0.37)).r;
	float hilo=texture(grano,vec2(u*1.48+0.09*reguero,t*0.81)).r;
	float brillo=texture(grano,vec2(u*3.6+0.25*hilo,t*1.47)).r;
	float borde=COLOR.g;
	vec3 blanco=vec3(0.88,0.998,1.0);
	vec3 tinta;
	float luz=0.0;
	ROUGHNESS=0.56;
	SPECULAR=0.31;
	if(clase<0.13){
		vec2 p=posicion.xz;
		float remolino=sin(1.7*p.y+2.1*p.x+reguero*5.0-TIME*1.8);
		float olas=texture(grano,p*0.34+TIME*vec2(0.14,-0.18)).r;
		vec3 agua=mix(vec3(0.07,0.28,0.39),vec3(0.16,0.62,0.64),0.23+0.41*olas+0.095*remolino+0.22*reguero);
		float espuma=smoothstep(-0.77,-0.035,UV.y)*smoothstep(0.37,0.81,0.59*hilo+0.41*brillo);
		espuma+=smoothstep(0.53,0.77,hilo*0.47+olas*0.53)*borde;
		espuma+=0.44*smoothstep(0.59,0.84,olas+remolino*0.073);
		espuma+=0.34*(1.0-smoothstep(0.0,0.094,abs(borde-0.55-0.29*hilo)));
		espuma+=0.41*smoothstep(0.73,0.88,hilo+0.072*remolino);
		tinta=mix(agua,blanco,clamp(espuma,0.0,0.89));
		luz=0.052+0.12*espuma;
		ROUGHNESS=0.21;
	} else if(clase<0.4){
		float corte=smoothstep(0.0,0.13,UV.y);
		float caida=smoothstep(0.32,1.45,UV.y);
		float veta=0.5+0.5*sin(17.8*u+reguero*4.0+2.7*hilo);
		float mancha=clamp(0.57*COLOR.b+0.68*(reguero-0.36)+0.185*veta,0.0,1.0);
		vec3 agua=mix(vec3(0.055,0.40,0.54),vec3(0.39,0.87,0.93),mancha);
		float espuma=0.48*borde+0.23*(1.0-corte)+0.32*caida;
		espuma+=0.69*smoothstep(0.51,0.75,hilo*0.46+reguero*0.25+brillo*0.19+0.1*veta);
		espuma+=0.72*smoothstep(0.74,1.0,COLOR.b)*veta;
		espuma+=0.48*smoothstep(1.31,1.56,UV.y);
		tinta=mix(agua,blanco,clamp(espuma,0.0,0.98));
		luz=0.13+0.16*espuma;
	} else {
		float burbuja=texture(grano,vec2(posicion.x+posicion.z*0.31,posicion.z+posicion.y)*1.34-vec2(0.18,0.27)*TIME).r;
		tinta=mix(vec3(0.39,0.79,0.88),blanco,clamp(burbuja*0.89+borde*0.54+step(0.8,clase),0.0,1.0));
		luz=0.21;
	}
	// La vertiente de Bastión usa el mismo tiempo de vuelo y espuma más fina.
	if(COLOR.a<.75 && clase<.4){
		float pulso=texture(grano,vec2(.72*u+.11*hilo,1.48*t+.13*reguero)).r;
		float alto=smoothstep(.03,1.51,UV.y);
		float gasa=smoothstep(.37,.77,.35*hilo+.38*reguero+.27*pulso);
		float hebra=sin(u*28.7+4.6*reguero+pulso*1.55);
		float reflejo=smoothstep(.73,.98,hebra)*(.18+.56*brillo);
		vec3 agua=mix(vec3(.049,.313,.409),vec3(.309,.71,.735),.42*reguero+.36*hilo+.22*COLOR.b);
		float velo=.14*alto+.52*gasa+.31*borde+.33*reflejo;
		velo+=smoothstep(1.11,1.59,UV.y)*(.17+.43*pulso)+.17*(1.-smoothstep(.02,.2,UV.y));
		velo+=.24*smoothstep(.78,.98,COLOR.b);
		tinta=mix(agua,vec3(.846,.975,.996),clamp(velo,.0,.97));
		luz=.069+.108*velo;
	}
	ALBEDO=tinta;
	EMISSION=tinta*luz;
}
