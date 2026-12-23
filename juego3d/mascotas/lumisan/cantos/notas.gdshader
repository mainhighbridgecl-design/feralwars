// Las notas de la melodía, puestas en el pentagrama del borde en el lugar y a la altura en que suenan de verdad.
// salta = false: la nota escrita en el suelo · salta = true: la misma nota cuando la aguja la toca, que salta y se va al aire.
// INSTANCE_CUSTOM = (en qué parte de la vuelta suena, línea de 0 a 4, figura de 0 a 3, largo)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
uniform sampler2D dibujo : source_color, filter_linear_mipmap, repeat_disable;
uniform bool salta = false;
varying float ve;
varying float luz;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float an = angulo0 + k.x * VUELTA;
	vec2 af = vec2(cos(an), sin(an));
	vec2 la = vec2(-af.y, af.x);
	float r = radio - (0.185 + 0.125 * (4.0 - k.y));
	float t = edad - k.x * dura;
	float gordo = radio >= 2.5 ? 1.0 : max(radio / 2.5, 0.5);
	UV = vec2((UV.x + k.z) * 0.25, UV.y);
	float pa = step(k.x - 0.02, abre * 1.1);
	vec3 w;
	if (!salta) {
		float s = 0.29 * gordo * (1.0 + 0.55 * exp(-pow((t - 0.06) / 0.09, 2.0)));
		float da = k.y >= 2.0 ? -1.0 : 1.0;                 // las agudas con el palito hacia adentro, como se escriben
		vec2 v = VERTEX.xy * 2.0 + vec2(0.12, 0.48);        // la cabeza de la nota queda sobre su línea
		vec2 q = af * (r + v.y * s * da) + la * v.x * s * da;
		w = vec3(q.x, relieve(q) + 0.045, q.y);
		luz = mix(0.66, 1.0, smoothstep(-0.04, 0.02, t));
		ve = smoothstep(0.0, 0.30, abre - 0.70) * luz;
	} else {
		float u = clamp(t / 1.15, 0.0, 1.0);
		float s = 0.34 * gordo * min(1.0, u * 7.0) * (1.0 - 0.35 * u);
		vec2 q = af * (r - 0.30 * u) + la * 0.22 * sin(u * 7.0 + k.x * 40.0);
		vec3 c = centro + vec3(q.x, relieve(q) + 0.12 + 1.55 * u - 0.55 * u * u, q.y);
		float gi = 0.35 * sin(u * 8.0 + k.x * 31.0);
		vec2 e = mat2(vec2(cos(gi), sin(gi)), vec2(-sin(gi), cos(gi))) * VERTEX.xy * 2.0 * s;
		w = c + INV_VIEW_MATRIX[0].xyz * e.x + INV_VIEW_MATRIX[1].xyz * e.y - centro;
		luz = 1.0;
		ve = step(0.0, t) * step(t, 1.15) * (1.0 - smoothstep(0.55, 1.0, u));
	}
	ve *= 1.0 - fin;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(centro + w * step(0.003, ve), 1.0)).xyz;
}
void fragment() {
	vec4 t = texture(dibujo, UV);
	float a = clamp(t.a * ve, 0.0, 1.0);
	float dentro = smoothstep(0.86, 0.99, t.r);
	ALBEDO = mix(color, mix(claro, vec3(1.0), 0.35), dentro) * a * mix(0.8, 1.05, luz);
	ALPHA = a * mix(0.40, 0.95, dentro);
}
