// Relámpagos y grietas encendidas (juego3d/combate/rayos_vivos.gd): tiras que miran a la cámara, con el centro casi blanco y un halo de su color.
// UV.y = de un borde al otro · COLOR = color del halo y cuánto se ve.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 nucleo : source_color = vec4(0.94, 0.98, 1.0, 1.0);
uniform float tapa : hint_range(0.0, 1.0) = 0.40;
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float centro = 1.0 - smoothstep(0.10, 0.28, d);
	float halo = pow(1.0 - d, 2.4);
	ALBEDO = (COLOR.rgb * halo + nucleo.rgb * centro) * COLOR.a;
	ALPHA = clamp(halo * 0.5 + centro, 0.0, 1.0) * COLOR.a * tapa;
}
