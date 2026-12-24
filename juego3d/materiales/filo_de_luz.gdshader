// La medialuna de luz de un tajo (juego3d/habilidades/recetas_leon.gd, arco): se va pintando de una punta a la otra, con el filo blanco, y se borra por la cola.
// UV.x = a lo largo (0 donde empieza) · UV.y = a lo ancho (0 adentro, 1 el filo).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color : source_color = vec3(0.55, 0.82, 1.0);
uniform vec3 nucleo : source_color = vec3(1.0);
uniform float cabeza : hint_range(0.0, 1.0) = 1.0;
uniform float cola : hint_range(0.0, 1.0) = 0.0;
uniform float alfa : hint_range(0.0, 2.0) = 1.0;
uniform float tapa : hint_range(0.0, 1.0) = 0.45;
uniform float vueltas = 0.0;                                // más de 0: da la vuelta entera, sin puntas

float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(azar(i), azar(i + vec2(1, 0)), f.x), mix(azar(i + vec2(0, 1)), azar(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	float k = clamp((UV.x - cola) / max(cabeza - cola, 0.001), 0.0, 1.0);
	float vivo = step(cola, UV.x) * step(UV.x, cabeza);
	float ancho = mix(sin(3.14159 * pow(k, 0.72)), 1.0, vueltas);
	float d = (1.0 - UV.y) / max(ancho, 0.001);
	float hebras = 0.55 + 0.75 * ruido(vec2(UV.x * 5.0 - TIME * 1.5, UV.y * 13.0));
	float cuerpo = pow(1.0 - clamp(d, 0.0, 1.0), 1.5) * hebras;
	float filo = (1.0 - smoothstep(0.05, 0.20, d)) * smoothstep(0.0, 0.05, d + 0.02);
	float a = clamp(vivo * alfa * (cuerpo * 0.85 + filo * 0.95) * mix(0.45 + 0.55 * k, 1.0, vueltas), 0.0, 1.0);
	ALBEDO = mix(color, nucleo, clamp(filo * 1.1, 0.0, 1.0)) * a;
	ALPHA = a * tapa;
}
