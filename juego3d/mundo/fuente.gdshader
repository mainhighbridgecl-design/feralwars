shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
uniform float noche = 0.0;
uniform float radio = 7.0;
void vertex(){
	if(UV2.x>2.5){
		float t=fract(TIME*1.83+UV.x);
		VERTEX.xz+=vec2(cos(UV.y),sin(UV.y))*t*0.52;
		VERTEX.y+=t*(1.0-t)*1.46;
	} else if(UV2.x>1.5){
		VERTEX+=NORMAL*0.013*sin(42.0*UV.x-TIME*32.0+UV2.y);
	}
}
void fragment(){
	float t=TIME;
	float espuma=0.0;
	vec3 color;
	if(UV2.x<1.5){
		float r=length(UV);
		float ang=atan(UV.y,UV.x+0.00001);
		// Distancia al más próximo de los ocho puntos de impacto.
		float a=mod(ang+PI*0.125,PI*0.25)-PI*0.125;
		float d=length(vec2(cos(a)*r-radio*0.766,sin(a)*r));
		if (UV2.x>0.5) d=UV2.y-r;
		float frente=sin(19.0*d-7.0*t+0.44*sin(UV.x*6.0+t));
		float onda=sin(6.0*r-t*2.6+sin(UV.x*4.7+UV.y*1.6+t));
		float reflejo=sin(12.0*UV.y+4.1*UV.x+t*1.9+1.4*onda);
		float energia=1.0-smoothstep(0.11,1.92,d);
		espuma=energia*(0.24+0.34*smoothstep(0.81,1.0,frente))+(1.0-smoothstep(0.12,0.41,d))*0.42;
		espuma+=0.35*smoothstep(0.94,1.0,reflejo)*smoothstep(0.42,0.97,onda);
		color=mix(vec3(0.024,0.22,0.356),vec3(0.094,0.634,0.579),0.38+0.18*onda+0.36*energia);
		NORMAL=normalize(mat3(VIEW_MATRIX)*vec3(0.09*onda,1.0,0.07*reflejo+0.1*frente*energia));
	} else {
		float hilo=sin(32.0*UV.x-t*32.0+UV2.y+1.85*cos(UV.y*TAU*3.0));
		espuma=UV2.x>2.5 ? 0.96 : 0.27+0.24*hilo+0.24*pow(1.0-abs(dot(NORMAL,VIEW)),2.0);
		color=vec3(0.077,0.54,0.68);
	}
	ALBEDO=mix(color,vec3(0.82,0.993,1.0),clamp(espuma,0.0,1.0));
	ROUGHNESS=0.24;
	SPECULAR=0.37;
	EMISSION=ALBEDO*(0.12+0.31*noche);
}
