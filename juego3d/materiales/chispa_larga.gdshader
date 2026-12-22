// Partícula alargada que mira a la cámara y se estira hacia donde va (chispas, lluvia de luz, viento). El CPUParticles3D lleva
// particle_flag_align_y: el eje Y de cada una es su velocidad.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D textura : source_color, filter_linear_mipmap;
uniform float largo = 5.0;
uniform float tapa : hint_range(0.0, 1.0) = 0.35;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz;
	float tam = length(MODEL_MATRIX[0].xyz);
	vec3 y = normalize(MODEL_MATRIX[1].xyz + vec3(0.0, 0.00001, 0.0));
	vec3 x = normalize(cross(y, normalize(CAMERA_POSITION_WORLD - c)) + vec3(0.00001, 0.0, 0.0));
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(c + x * VERTEX.x * tam + y * VERTEX.y * tam * largo, 1.0));
}
void fragment() {
	vec4 t = texture(textura, UV);
	float a = clamp(COLOR.a * t.a, 0.0, 1.0);
	ALBEDO = COLOR.rgb * t.rgb * a;
	ALPHA = a * tapa;
}
