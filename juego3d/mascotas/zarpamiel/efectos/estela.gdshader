// La estela que deja la punta de una garra por donde pasó de verdad. p = los últimos lugares, del más nuevo al más viejo; la cinta los une en curva y mira a la cámara.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 p[12];
uniform float n = 2.0;
uniform float t = 0.0;
uniform float ancho = 0.04;
uniform float fuerza = 1.0;
uniform float calor : hint_range(0.0, 1.0) = 0.5;
vec3 en(int i) { return p[clamp(i, 0, int(n) - 1)]; }
vec3 curva(float x) {
	int i = int(floor(x));
	float f = x - float(i);
	vec3 a = en(i - 1), b = en(i), c = en(i + 1), d = en(i + 2);
	return 0.5 * (2.0 * b + (c - a) * f + (2.0 * a - 5.0 * b + 4.0 * c - d) * f * f + (3.0 * b - a - 3.0 * c + d) * f * f * f);
}
void vertex() {
	float x = UV.x * max(n - 1.0, 0.001);
	vec3 c = curva(x);
	vec3 va = curva(min(x + 0.08, n - 1.0)) - curva(max(x - 0.08, 0.0));
	vec3 la = cross(va + vec3(0.00001), INV_VIEW_MATRIX[3].xyz - c);
	vec3 w = c + la / max(length(la), 0.00001) * VERTEX.x * ancho * (1.0 - UV.x * 0.75) * smoothstep(0.0, 0.05, UV.x + 0.012);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float d = abs(UV.y - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.55, d) * pow(1.0 - UV.x, 0.8) * fuerza;
	float nu = smoothstep(0.65, 0.05, d) * (1.0 - UV.x);
	vec3 c = mix(mix(vec3(0.84, 0.62, 0.32), vec3(1.0, 0.22, 0.006), calor), mix(vec3(1.0, 0.97, 0.88), vec3(1.0, 0.86, 0.42), calor), nu);
	ALBEDO = c * a;
	ALPHA = a * 0.85;
}
