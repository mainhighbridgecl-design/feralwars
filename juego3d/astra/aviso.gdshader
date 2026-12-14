shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;
uniform float avance;
uniform float salida;
uniform vec3 tinte : source_color;
void fragment(){
	vec2 p = UV*2.0-1.0;
	float r = length(p);
	if (r>1.0) discard;
	float a = atan(p.y,p.x+0.00001);
	float marca = step(0.62,cos(a*24.0))*step(0.88,r);
	float borde = smoothstep(0.953,0.967,r);
	float onda = 1.0-smoothstep(0.012,0.039,abs(r-avance*0.957));
	float carga = step(r,avance)*0.12;
	vec3 tono = mix(tinte,vec3(1.0,0.17,0.07),avance*avance);
	ALBEDO = mix(tono, vec3(1.0,0.93,0.72),0.75*onda+0.18*marca);
	ALPHA = (1.0-salida)*min(1.0,0.11+carga+0.9*borde+0.8*onda+0.65*marca);
}
