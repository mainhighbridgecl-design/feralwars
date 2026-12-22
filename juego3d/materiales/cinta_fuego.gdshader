// Barrida de fuego (la cola del León del Alba, el piso quemado): una cinta con llamas que se deshilachan al envejecer.
// UV.x = edad · UV.y = de adentro hacia afuera · COLOR.a = transparencia.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 claro : source_color = vec3(1.0, 0.86, 0.45);
uniform vec3 medio : source_color = vec3(1.0, 0.42, 0.07);
uniform vec3 oscuro : source_color = vec3(0.80, 0.09, 0.02);
uniform float escala = 1.0;
uniform float tapa : hint_range(0.0, 1.0) = 0.75;
uniform float viva : hint_range(0.0, 1.0) = 0.0;          // 1 = llamas sueltas desde el principio (una cinta angosta); 0 = pareja y se deshilacha después
varying vec3 pm;
float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(azar(i), azar(i + vec2(1, 0)), f.x), mix(azar(i + vec2(0, 1)), azar(i + vec2(1, 1)), f.x), f.y);
}
void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 q = vec2((pm.x + pm.z) * 1.3 * escala, pm.y * 1.3 * escala - TIME * 3.2);
	float n = ruido(q) * 0.55 + ruido(q * 2.3 + 7.0) * 0.30 + ruido(q * 5.1 - 3.0) * 0.15;
	float borde = smoothstep(0.0, 0.22, UV.y) * (1.0 - smoothstep(0.62, 1.0, UV.y));
	float lengua = smoothstep(0.30, 0.95, UV.y);                 // hacia afuera las llamas se abren en lenguas
	float f = borde * (1.30 - 0.10 * viva - UV.x * 1.10) - n * (0.30 + 0.55 * viva + 0.70 * UV.x + (0.75 + 0.60 * viva) * lengua);
	float calor = clamp(f * (1.6 - 0.55 * viva), 0.0, 1.0);
	float a = clamp(smoothstep(0.0, 0.30, f) * COLOR.a, 0.0, 1.0);
	ALBEDO = mix(mix(oscuro, medio, smoothstep(0.0, 0.45, calor)), claro, smoothstep(0.45, 1.0, calor)) * a;
	ALPHA = a * tapa;
}
