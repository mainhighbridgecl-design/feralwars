shader_type spatial;
render_mode unshaded, cull_front, fog_disabled;
uniform bool lunar = true;
void fragment() {
	vec3 dir = normalize(mat3(INV_VIEW_MATRIX)*(-VIEW));
	float alto = smoothstep(-0.14,0.52,dir.y);
	vec3 horizonte = lunar ? vec3(0.77,0.60,0.86) : vec3(1.0,0.76,0.54);
	vec3 cenit = lunar ? vec3(0.14,0.18,0.46) : vec3(0.36,0.57,0.78);
	vec3 cielo = mix(horizonte,cenit,alto);
	float d = distance(dir,normalize(vec3(-0.51,0.22,-1.0)));
	vec3 luz = lunar ? vec3(0.94,0.98,1.0) : vec3(1.0,0.91,0.63);
	cielo = mix(cielo,luz,0.28*exp(-9.0*d));
	cielo = mix(cielo,luz,1.0-smoothstep(0.069,0.072,d));
	if (lunar && dir.y>0.0 && d>0.09) {
		vec2 p = vec2(atan(dir.x,dir.z),dir.y)*73.0;
		float h = fract(sin(dot(floor(p),vec2(71.7,31.1)))*482.7);
		vec2 f = abs(fract(p)-vec2(0.5));
		if(h>0.965 && max(f.x,f.y)<0.09) {
			cielo = mix(cielo,luz,0.86);
		}
	}
	ALBEDO = cielo;
}
