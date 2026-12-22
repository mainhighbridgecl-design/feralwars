// Cinta de luz (estela de los ojos, de las garras y de las lanzas): se arma en luces_suaves.gd (Cinta).
// UV.x = edad (0 recién hecha, 1 se va) · UV.y = de un borde al otro · COLOR = color y transparencia del tramo.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float nucleo : hint_range(0.0, 2.0) = 0.8;      // cuánto se blanquea al medio
uniform float tapa : hint_range(0.0, 1.0) = 0.5;
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float cuerpo = exp(-d * d * 4.5) * (1.0 - smoothstep(0.75, 1.0, d));
	float centro = exp(-d * d * 40.0);
	float a = clamp(COLOR.a * (cuerpo * 0.75 + centro * 0.5) * pow(1.0 - UV.x, 1.4), 0.0, 1.0);
	ALBEDO = (COLOR.rgb + vec3(1.0, 0.92, 0.80) * centro * nucleo * (1.0 - UV.x)) * a;
	ALPHA = a * tapa;
}
