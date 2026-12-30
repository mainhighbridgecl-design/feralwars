shader_type spatial;
render_mode diffuse_lambert, specular_disabled, world_vertex_coords;
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
varying vec3 lugar;
void vertex(){
	lugar=VERTEX;
}
void fragment(){
	// Proyección oblicua continua en las dos caras de cada esquina.
	vec2 p=lugar.xz+vec2(0.58,0.86)*lugar.y;
	vec3 d=texture(grano,p*0.26).rgb;
	float mancha=texture(grano,p*0.056).r-0.5;
	float veta=clamp((d.r-0.51)*0.27+mancha*0.32,-0.265,0.18);
	float base=1.0-smoothstep(14.92,16.05,lugar.y+0.7*mancha);
	vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
	float pie=base*(1.0-abs(n.y));
	vec3 c=COLOR.rgb*(1.0+veta);
	c*=mix(vec3(1.0),vec3(0.72,0.79,0.75),pie);
	vec3 relieve=vec3(d.g-0.5,0.0,d.b-0.5);
	NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*(relieve-n*dot(n,relieve))*0.23);
	ALBEDO=c;
	ROUGHNESS=0.96;
}
