// Un dibujo suelto: rosetas en el suelo, o notas y símbolos que miran a la cámara (mira = true). franja: qué parte del dibujo se usa (x, ancho).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D textura : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 color : source_color = vec4(1.0);
uniform vec3 claro : source_color = vec3(1.0);
uniform vec2 franja = vec2(0.0, 1.0);
uniform float tapa : hint_range(0.0, 1.0) = 0.6;
uniform bool mira = false;
uniform float giro = 0.0;
void vertex() {
	UV = vec2(franja.x + UV.x * franja.y, UV.y);
	if (mira) {
		float s = length(MODEL_MATRIX[0].xyz);
		vec2 e = mat2(vec2(cos(giro), sin(giro)), vec2(-sin(giro), cos(giro))) * VERTEX.xy * s;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(MODEL_MATRIX[3].xyz + INV_VIEW_MATRIX[0].xyz * e.x + INV_VIEW_MATRIX[1].xyz * e.y, 1.0)).xyz;
	}
}
void fragment() {
	vec4 t = texture(textura, UV);
	float a = clamp(color.a * t.a, 0.0, 1.0);
	ALBEDO = mix(color.rgb, claro, smoothstep(0.80, 0.98, t.r)) * a;
	ALPHA = a * tapa;
}
