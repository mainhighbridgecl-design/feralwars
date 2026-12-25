// El rastro que deja el cuerno. UV = (hace cuánto pasó, de 0 a 1 · de la base a la punta)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 color : source_color = vec3(1.0, 0.56, 0.10);
uniform vec3 claro : source_color = vec3(1.0, 0.95, 0.80);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void fragment() {
	float n = texture(ruido, vec2(UV.y * 0.8, UV.x * 0.5 - TIME * 0.9)).g;
	float filo = exp(-pow((UV.y - 0.93) / 0.07, 2.0));
	float a = clamp(COLOR.a * pow(1.0 - UV.x, 1.5) * (smoothstep(0.10, 0.75, UV.y) * (0.35 + 0.75 * n) + filo) * smoothstep(1.0, 0.98, UV.y), 0.0, 1.0);
	ALBEDO = mix(color, claro, clamp(filo + (1.0 - UV.x) * 0.35, 0.0, 1.0)) * a;
	ALPHA = a * 0.75;
}
