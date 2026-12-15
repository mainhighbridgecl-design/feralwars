// Partículas que brillan (brasas, chispas, esporas, motas de luz, almas): cubitos que suman luz.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform float intensidad = 2.6;

void fragment() {
	ALBEDO = COLOR.rgb * intensidad;
	ALPHA = COLOR.a;
}
