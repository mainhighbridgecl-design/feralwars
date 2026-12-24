// Piel de una burbuja de pantano: casi nada al medio, verde claro en el borde y un reflejo que se pasea. La usa cocodrilo_tirano.gd.
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled;

uniform vec3 medio : source_color = vec3(0.56, 0.74, 0.42);
uniform vec3 borde : source_color = vec3(0.88, 1.0, 0.70);

void fragment() {
	float canto = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.4);
	float baile = 0.5 + 0.5 * sin(NORMAL.y * 7.0 + NORMAL.x * 4.0 + TIME * 1.7);
	ALBEDO = mix(medio, borde, clamp(canto + baile * 0.18, 0.0, 1.0));
	ALPHA = clamp(0.13 + 0.62 * canto + 0.05 * baile, 0.0, 0.85);
}
