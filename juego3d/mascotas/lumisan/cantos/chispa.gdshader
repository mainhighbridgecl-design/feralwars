// Partículas de CPUParticles3D: miran a la cámara y giran; con larga > 0 se estiran hacia donde van (align_y).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D textura : source_color, filter_linear_mipmap, repeat_disable;
uniform float tapa : hint_range(0.0, 1.0) = 0.5;
uniform float larga = 0.0;
void vertex() {
	float t = length(MODEL_MATRIX[0].xyz);
	vec3 c = MODEL_MATRIX[3].xyz;
	vec3 w;
	if (larga > 0.0) {
		vec3 d = normalize(MODEL_MATRIX[1].xyz);
		vec3 s = normalize(cross(d, INV_VIEW_MATRIX[3].xyz - c));
		w = c + s * VERTEX.x * t + d * VERTEX.y * t * larga;
	} else {
		float co = cos(INSTANCE_CUSTOM.x);
		float se = sin(INSTANCE_CUSTOM.x);
		vec2 e = vec2(VERTEX.x * co - VERTEX.y * se, VERTEX.x * se + VERTEX.y * co) * t;
		w = c + INV_VIEW_MATRIX[0].xyz * e.x + INV_VIEW_MATRIX[1].xyz * e.y;
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	vec4 t = texture(textura, UV);
	float a = clamp(COLOR.a * t.a, 0.0, 1.0);
	ALBEDO = COLOR.rgb * t.rgb * a;
	ALPHA = a * tapa;
}
