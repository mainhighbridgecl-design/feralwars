// Los seis remolinos del Viento: duermen bajitos y cada uno se levanta con su pulso. INSTANCE_CUSTOM = (azar, orden 1 a 6, 0, 0)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
uniform sampler2D viento : filter_linear_mipmap, repeat_enable;
varying float ve;
varying float g;
varying float em;                                           // 1 = el embudo, 0 = las cintas que lo envuelven
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float t = edad - k.y * dura / 6.0;
	float ab = t < 0.0 ? 0.34 : 0.34 + 0.66 * (1.0 - exp(-t * 7.0));
	float recien = t < 0.0 ? 0.0 : exp(-t * 2.2);
	float gi = TIME * (t < 0.0 ? 3.4 : 7.0) + k.x * 6.3;
	mat2 m = mat2(vec2(cos(gi), sin(gi)), vec2(-sin(gi), cos(gi)));
	vec3 v = VERTEX;
	NORMAL.xz = m * NORMAL.xz;
	em = UV2.y;
	v.xz = m * v.xz * mix(0.70, 1.0, ab) * (1.0 + 0.35 * recien) + vec2(sin(TIME * 2.3 + k.x * 9.0), cos(TIME * 1.9 + k.x * 9.0)) * 0.05 * v.y;
	v.y *= ab * (1.0 + 0.25 * recien);
	vec2 q = MODEL_MATRIX[3].xz - centro.xz;
	v.y += relieve(q) / max(length(MODEL_MATRIX[1].xyz), 0.01);
	VERTEX = v * smoothstep(0.55, 0.85, abre);
	ve = (0.46 + 0.42 * ab + 0.6 * recien) * (1.0 - fin);
	g = k.x;
}
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float he;
	float a;
	if (em > 0.5) {
		he = texture(viento, vec2(UV.y * 2.0 + UV.x * 0.9 - TIME * 0.6 + g, UV.x * 0.60 + g)).r;
		float orilla = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 1.8);      // un embudo de aire se ve por sus costados
		a = (0.14 + 0.62 * he + 0.46 * orilla) * smoothstep(0.0, 0.10, UV.x) * smoothstep(1.0, 0.62, UV.x);
	} else {
		he = texture(viento, vec2(UV.x * 1.1 - TIME * 1.1 + g, UV.y * 0.30 + g)).r * 0.7 + 0.3 * exp(-d * d * 9.0);
		a = 0.95 * exp(-d * d * 3.0) * smoothstep(0.0, 0.10, UV.x) * smoothstep(1.0, 0.72, UV.x) * (1.0 - smoothstep(0.82, 1.0, d));
	}
	a = clamp(ve * a, 0.0, 1.0);
	ALBEDO = mix(color, claro, 0.10 + 0.70 * he) * a;
	ALPHA = a * 0.90;
}
