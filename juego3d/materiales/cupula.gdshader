// Cúpula de placas de luz (Fortaleza del Maine Coon, juego3d/habilidades/recetas_leon.gd): cada cara se arma sola, de abajo hacia arriba, y al final se desarma.
// UV = lugar dentro de la placa (baricéntrico) · COLOR.r = cuándo le toca (0 abajo, 1 arriba) · COLOR.g = azar de cada placa.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.80, 0.36);
uniform vec3 fondo : source_color = vec3(0.42, 0.75, 0.38);
uniform float armada : hint_range(0.0, 1.0) = 1.0;          // 0 = todavía nada · 1 = entera
uniform float pulso : hint_range(0.0, 1.0) = 0.0;           // el latido con que cura
uniform float alfa : hint_range(0.0, 1.0) = 1.0;

varying float sale;

void vertex() {
	sale = smoothstep(COLOR.r * 0.75, COLOR.r * 0.75 + 0.25, armada);
	VERTEX += NORMAL * (1.0 - sale) * (0.35 + 0.5 * COLOR.g);
}

void fragment() {
	float b = min(min(UV.x, UV.y), 1.0 - UV.x - UV.y);      // qué tan lejos del borde de la placa
	float raya = 1.0 - smoothstep(0.02, 0.075, b);
	float canto = 1.0 - abs(dot(normalize(VIEW), normalize(NORMAL)));
	float ola = smoothstep(0.16, 0.0, abs(COLOR.r - fract(TIME * 0.45)));
	float a = sale * alfa * (raya * (0.50 + 0.35 * ola) + 0.11 + 0.12 * COLOR.g + canto * canto * 0.26 + pulso * 0.18);
	vec3 c = mix(fondo, color, clamp(raya + ola * 0.4, 0.0, 1.0));
	ALBEDO = c * clamp(a, 0.0, 1.0);
	ALPHA = clamp(a, 0.0, 1.0) * 0.5;
}
