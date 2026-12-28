// Lo que se ve a través: la escarcha del aire, el hielo que encierra y la mancha quemada que queda en el suelo.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
uniform vec4 color = vec4(0.42, 0.78, 1.0, 0.34);
void fragment() {
	ALBEDO = color.rgb;
	ALPHA = color.a;
}
