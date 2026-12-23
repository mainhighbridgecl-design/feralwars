// Lo que empuja por delante cuando embiste: una proa de aire y oro. UV = (vuelta, de la punta hacia atrás)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float fuerza : hint_range(0.0, 1.0) = 0.0;
uniform vec3 color : source_color = vec3(1.0, 0.58, 0.12);
uniform vec3 claro : source_color = vec3(1.0, 0.93, 0.70);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void vertex() { VERTEX.xy *= 0.94 + 0.05 * sin(TIME * 31.0 + UV.y * 5.0); }
void fragment() {
	float n = texture(ruido, vec2(UV.x * 3.0, UV.y * 0.35 - TIME * 2.6)).g;
	float m = texture(ruido, vec2(UV.x * 7.0 + 0.4, UV.y * 0.6 - TIME * 3.7)).g;
	float orilla = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 1.6);
	float cae = smoothstep(0.0, 0.10, UV.y) * pow(1.0 - UV.y, 0.9);
	float hebra = smoothstep(0.42, 0.95, n * 0.65 + m * 0.55);
	float punta = exp(-UV.y * 7.0);
	float a = clamp((0.16 * orilla + 0.85 * hebra * (0.35 + 0.65 * orilla) + 0.65 * punta) * (cae + punta * 0.4) * fuerza, 0.0, 1.0);
	ALBEDO = mix(color, claro, clamp(punta + hebra * 0.55, 0.0, 1.0)) * a;
	ALPHA = a * 0.72;
}
