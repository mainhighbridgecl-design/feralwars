// Plumas que se lleva la corriente. INSTANCE_CUSTOM = (de dónde parte, parte del radio, altura, velocidad)
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "comun.gdshaderinc"
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float an = k.x * VUELTA + TIME * k.w;
	float on = onda_pulso(k.y, 0.12);
	float r = radio * k.y * abre + 0.12 * sin(TIME * 1.3 + k.x * 30.0);
	vec2 q = vec2(cos(an), sin(an)) * r;
	vec3 fw = normalize(vec3(-sin(an), 0.25 * sin(TIME * 2.1 + k.x * 17.0), cos(an)));
	float ro = sin(TIME * 2.7 + k.x * 25.0) * 0.9;
	vec3 af = vec3(cos(an), 0.0, sin(an));
	vec3 si = normalize(af * cos(ro) + vec3(0.0, 1.0, 0.0) * sin(ro));
	si = normalize(si - fw * dot(si, fw));
	vec3 up = cross(fw, si);
	float s = 1.25 * (1.0 + 0.4 * on) * smoothstep(0.3, 0.9, abre) * (1.0 - smoothstep(0.0, 0.8, fin));
	vec3 w = centro + vec3(q.x, relieve(q) + k.z + 0.10 * sin(TIME * 1.9 + k.x * 11.0) + 0.7 * fin, q.y) + (si * VERTEX.x + up * VERTEX.y + fw * VERTEX.z) * s;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * up);
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.7;
	EMISSION = COLOR.rgb * 0.42 + color * 0.10;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
