// La cuerda de luz de la Cordada (juego3d/habilidades/recetas_paladin.gd): dos hebras trenzadas, y un tirón brillante que la recorre cuando le pegan al que está atado.
// UV.x = bloques a lo largo · UV.y = de un canto al otro.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.62, 0.18);
uniform vec3 nucleo : source_color = vec3(1.0, 0.96, 0.80);
uniform float alfa : hint_range(0.0, 1.0) = 1.0;
uniform float tiron = -9.0;                                 // por dónde va el tirón, en bloques

void fragment() {
	float y = UV.y * 2.0 - 1.0;
	float w = sin(UV.x * 15.0);
	float una = 1.0 - smoothstep(0.10, 0.34, abs(y - 0.34 * w));
	float otra = 1.0 - smoothstep(0.10, 0.34, abs(y + 0.34 * w));
	float hebras = max(una * (0.72 + 0.28 * cos(UV.x * 15.0)), otra * (0.72 - 0.28 * cos(UV.x * 15.0)));
	float halo = pow(1.0 - abs(y), 2.0) * 0.40;
	float va = exp(-pow((UV.x - tiron) * 2.4, 2.0));
	float a = clamp((hebras + halo + va * (1.0 - abs(y)) * 1.6) * alfa, 0.0, 1.0);
	ALBEDO = mix(color, nucleo, clamp(hebras * 0.55 + va, 0.0, 1.0)) * a;
	ALPHA = a * 0.70;
}
