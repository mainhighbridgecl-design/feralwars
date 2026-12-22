// Dibujo de luz plano: marcas y ondas en el suelo, o fogonazos que miran a la cámara (mira = true). tapa: ver particula_luz.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D textura : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 color : source_color = vec4(1.0);
uniform float tapa : hint_range(0.0, 1.0) = 0.7;
uniform bool mira = false;
void vertex() {
	if (mira) {
		float t = length(MODEL_MATRIX[0].xyz);
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(normalize(INV_VIEW_MATRIX[0]) * t, normalize(INV_VIEW_MATRIX[1]) * t, normalize(INV_VIEW_MATRIX[2]) * t, MODEL_MATRIX[3]);
	}
}
void fragment() {
	vec4 t = texture(textura, UV);
	float a = clamp(color.a * t.a, 0.0, 1.0);
	ALBEDO = color.rgb * t.rgb * a;
	ALPHA = a * tapa;
}
