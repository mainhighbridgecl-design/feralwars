// Partícula con textura que mira a la cámara y gira (fuego, humo, destellos). Es luz y a la vez tapa lo de atrás:
// tapa = 0 suma pura (se pierde sobre un suelo claro) · 1 = pintura (humo, polvo) · en el medio, fuego que conserva su color
// tanto sobre la arena al sol como de noche.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D textura : source_color, filter_linear_mipmap, repeat_disable;
uniform float tapa : hint_range(0.0, 1.0) = 0.5;
void vertex() {
	float c = cos(INSTANCE_CUSTOM.x);
	float s = sin(INSTANCE_CUSTOM.x);
	mat4 m = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	float t = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * m * mat4(vec4(c * t, -s * t, 0.0, 0.0), vec4(s * t, c * t, 0.0, 0.0), vec4(0.0, 0.0, t, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
}
void fragment() {
	vec4 t = texture(textura, UV);
	float a = clamp(COLOR.a * t.a, 0.0, 1.0);
	ALBEDO = COLOR.rgb * t.rgb * a;
	ALPHA = a * tapa;
}
