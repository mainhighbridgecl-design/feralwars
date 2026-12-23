// La estela que dejan las tres estrellas del mareo al dar vueltas. UV.x = la vuelta, de 0 a 1.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float fase = 0.0;
uniform float radio = 0.28;
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.13);
uniform vec3 claro : source_color = vec3(1.0, 0.92, 0.66);
varying float at;
void vertex() {
	float a = UV.x * 6.28318;
	VERTEX = vec3(sin(a) * radio, 0.035 * sin(a * 1.8) * 0.0 + (UV.y - 0.5) * 0.085, cos(a) * radio * 0.64);
	at = UV.x;
}
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float g = fract((fase / 6.28318 - at) * 3.0) / 3.0 * 6.28318;      // cuánto hace que pasó una estrella por acá
	float cola = exp(-g * 1.9) * smoothstep(0.0, 0.05, g);
	float a = clamp(cola * exp(-d * d * 3.4) * (1.0 - smoothstep(0.75, 1.0, d)), 0.0, 1.0);
	ALBEDO = mix(color, claro, cola * exp(-d * d * 12.0)) * a;
	ALPHA = a * 0.62;
}
