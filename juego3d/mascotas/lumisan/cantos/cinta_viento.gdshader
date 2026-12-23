// Cintas de aire que dan vueltas a la zona a distintas alturas. INSTANCE_CUSTOM = (de dónde parte, parte del radio, altura, velocidad)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
uniform float ancho = 0.085;
uniform float largo = 1.35;                                 // cuánto abarca cada cinta, en radianes
varying float ve;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float an = k.x * VUELTA + TIME * k.w + UV.x * largo;
	float on = exp(-pow((k.y - pulso_t * PASO_PULSO) / 0.12, 2.0)) * step(pulso_t, 0.95);
	float r = radio * k.y * (1.0 - 0.07 * (1.0 - UV.x)) * smoothstep(0.0, 1.0, abre) + 0.10 * on;
	vec2 q = vec2(cos(an), sin(an)) * r;
	float w = ancho * sin(3.14159 * pow(UV.x, 0.72)) * (1.0 + 0.8 * on);
	float y = k.z + 0.09 * sin(an * 2.0 + k.x * 20.0) + (UV.y - 0.5) * 2.0 * w + relieve(q);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(centro + vec3(q.x, y, q.y), 1.0)).xyz;
	ve = sin(3.14159 * pow(UV.x, 1.6)) * (0.72 + 0.6 * on) * (1.0 - fin) * smoothstep(0.35, 0.9, abre);
}
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float cu = exp(-d * d * 3.2) * (1.0 - smoothstep(0.7, 1.0, d));
	float nu = exp(-d * d * 26.0);
	float a = clamp(ve * (cu * 0.62 + nu * 0.5), 0.0, 1.0);
	ALBEDO = mix(color, claro, 0.18 + 0.65 * nu) * a;
	ALPHA = a * 0.80;
}
