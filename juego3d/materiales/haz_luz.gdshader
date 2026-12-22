// Haz o columna de luz: un cilindro con el centro blanco y los bordes que se pierden. UV.y = a lo largo.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
uniform vec3 color : source_color = vec3(1.0, 0.62, 0.22);
uniform vec3 nucleo : source_color = vec3(1.0, 0.95, 0.80);
uniform float alfa : hint_range(0.0, 2.0) = 1.0;
uniform float tapa : hint_range(0.0, 1.0) = 0.6;
uniform float filo = 1.6;                                // más alto = más fino
uniform float corre = 6.0;                               // qué tan rápido bajan las vetas
uniform float vetas : hint_range(0.0, 1.0) = 0.35;
uniform float desvanece : hint_range(0.0, 0.5) = 0.0;    // se pierde hacia la punta de arriba
varying vec3 pm;
float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(azar(i), azar(i + vec2(1, 0)), f.x), mix(azar(i + vec2(0, 1)), azar(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	pm = VERTEX;
}
void fragment() {
	float f = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	float v = ruido(vec2(atan(pm.x, pm.z) * 5.0, UV.y * 7.0 - TIME * corre));
	float a = pow(f, filo) * (1.0 - vetas + vetas * v * 1.6);
	a *= 1.0 - smoothstep(1.0 - desvanece, 1.0, 1.0 - UV.y) * step(0.001, desvanece);
	a = clamp(a * alfa, 0.0, 1.0);
	ALBEDO = mix(color, nucleo, pow(f, filo * 3.0)) * a;
	ALPHA = a * tapa;
}
