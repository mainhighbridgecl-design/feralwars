// El hilo de luz que deja una flecha. p = los últimos lugares por donde pasó, del más nuevo al más viejo; la cinta los une en curva, se afina hacia atrás y mira a la cámara.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 p[12];
uniform float ancho = 0.06;
uniform float fuerza = 1.0;
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.12);
uniform vec3 claro : source_color = vec3(1.0, 0.97, 0.84);
vec3 en(int i) { return p[clamp(i, 0, 11)]; }
vec3 curva(float x) {
	int i = int(floor(x));
	float f = x - float(i);
	vec3 a = en(i - 1), b = en(i), c = en(i + 1), d = en(i + 2);
	return 0.5 * (2.0 * b + (c - a) * f + (2.0 * a - 5.0 * b + 4.0 * c - d) * f * f + (3.0 * b - a - 3.0 * c + d) * f * f * f);
}
void vertex() {
	float x = UV.x * 11.0;
	vec3 c = curva(x);
	vec3 va = curva(min(x + 0.08, 11.0)) - curva(max(x - 0.08, 0.0));
	vec3 la = cross(va + vec3(0.00001), INV_VIEW_MATRIX[3].xyz - c);
	vec3 w = c + la / max(length(la), 0.00001) * VERTEX.x * ancho * pow(1.0 - UV.x, 0.7) * smoothstep(0.0, 0.06, UV.x + 0.01);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float d = abs(UV.y - 0.5) * 2.0;
	float cola = 1.0 - UV.x;
	float halo = exp(-d * d * 5.5) * pow(cola, 1.6) * 0.50;
	float nu = smoothstep(0.30, 0.04, d) * pow(cola, 1.1) * 0.95;
	float a = clamp(max(halo, nu), 0.0, 1.0) * fuerza;
	ALBEDO = mix(color, claro, nu) * a;
	ALPHA = a * mix(0.45, 0.85, nu);
}
