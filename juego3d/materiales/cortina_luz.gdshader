// La luz que se levanta del borde de la cruz del Paladín, como una cortina: hebras que suben y se apagan arriba.
// UV.x = bloques a lo largo del borde · UV.y = 0 abajo, 1 arriba · UV2.x = qué tan lejos del centro está (0 a 1): crece con la cruz.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.62, 0.16);
uniform vec3 nucleo : source_color = vec3(1.0, 0.95, 0.76);
uniform float avance : hint_range(0.0, 1.0) = 1.0;
uniform float late : hint_range(0.0, 1.0) = 0.0;
uniform float alfa : hint_range(0.0, 1.0) = 1.0;

float azar(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hebra(float x) {
	float i = floor(x);
	float f = fract(x);
	return mix(azar(i), azar(i + 1.0), f * f * (3.0 - 2.0 * f));
}

void fragment() {
	float alto = 0.35 + 0.65 * hebra(UV.x * 2.3 + 3.0) * (0.55 + 0.45 * hebra(UV.x * 6.1 - TIME * 1.3));
	float y = UV.y / max(0.05, alto * (0.40 + 0.60 * late));
	float cuerpo = pow(clamp(1.0 - y, 0.0, 1.0), 1.7);
	float vetas = 0.55 + 0.45 * hebra(UV.x * 9.0 + 7.0);
	float a = clamp(cuerpo * vetas * (0.35 + 0.65 * late) * step(UV2.x, avance) * alfa, 0.0, 1.0);
	ALBEDO = mix(color, nucleo, pow(cuerpo, 3.0)) * a;
	ALPHA = a * 0.45;
}
