// La burbuja de moco de la siesta.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float tensa = 0.0;                                  // cerca de reventar
varying vec3 lu;
varying vec3 nm;
void vertex() {
	VERTEX *= 1.0 + 0.035 * sin(VERTEX.y * 4.0 + TIME * 6.0) + 0.025 * sin(VERTEX.x * 5.0 - TIME * 5.0);
	lu = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - lu);
	vec3 n = normalize(nm);
	float f = 1.0 - max(dot(n, v), 0.0);
	vec3 r = reflect(-v, n);
	vec3 c = mix(vec3(0.36, 0.80, 0.58), vec3(0.80, 1.0, 0.88), pow(f, 1.4));
	float a = 0.10 + 0.80 * pow(f, 2.6);
	float br = smoothstep(0.93, 0.965, dot(r, normalize(vec3(0.45, 0.80, -0.35)))) + 0.55 * smoothstep(0.965, 0.985, dot(r, normalize(vec3(-0.6, 0.25, 0.4))));
	c = mix(c, vec3(1.0), clamp(br + tensa * 0.25, 0.0, 1.0));
	a = max(a, br);
	ALBEDO = c * a;
	ALPHA = a;
}
