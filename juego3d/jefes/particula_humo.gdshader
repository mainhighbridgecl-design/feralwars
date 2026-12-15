// Partículas opacas (humo, hojas, nieve, gotas): cubitos que tapan, con su color y su transparencia.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

void fragment() {
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a;
}
