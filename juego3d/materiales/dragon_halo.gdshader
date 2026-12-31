// El resplandor del dragón de la ulti: un tubo liso alrededor del cuerpo. En el celular no hay resplandor de verdad. Se dibuja solo la cara de atrás:
// así queda alrededor y no le tapa las escamas.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
uniform vec4 color : source_color = vec4(1.0, 0.45, 0.10, 1.0);
uniform float fuerza = 1.0;
uniform float piso = -10000.0;
uniform float desde = -100.0;
varying float alto;
void vertex() {
	alto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}
void fragment() {
	float f = pow(clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0), 1.8) * fuerza * color.a * smoothstep(0.0, 0.5, alto - piso) * smoothstep(0.0, 0.8, UV.x - desde);
	ALBEDO = color.rgb * f;
	ALPHA = f * 0.30;
}
