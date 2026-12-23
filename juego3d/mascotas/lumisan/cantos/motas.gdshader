// Lo que anda en el aire de la zona: luciérnagas y pétalos (Vida), gotas que suben (Maná), pavesas de viento. Miran a la cámara y se mueven solas.
// INSTANCE_CUSTOM = (azar 1, azar 2, azar 3, tamaño)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
uniform sampler2D dibujo : source_color, filter_linear_mipmap, repeat_disable;
uniform int modo = 0;                                       // 0 sube meciéndose · 1 cae girando · 2 gotas que suben derecho · 3 corre con el viento · 4 onda en el suelo
uniform float lado = 9.0;
uniform float sube = 1.7;
uniform float ritmo = 0.32;
uniform float tapa = 0.35;
uniform vec3 tono : source_color = vec3(1.0);
varying float ve;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float t = fract(TIME * ritmo * (0.75 + 0.5 * k.y) + k.x);
	vec3 o = MODEL_MATRIX[3].xyz;
	vec2 rel = o.xz - centro.xz;
	vec2 q = mod(rel - centro.xz + lado * 0.5, lado) - lado * 0.5;
	float y = 0.0;
	float s = k.w;
	float gira = 0.0;
	float al = 1.0;
	if (modo == 0) {
		y = 0.10 + t * sube;
		q += vec2(sin(t * 7.0 + k.z * 6.3), cos(t * 5.0 + k.x * 6.3)) * 0.22;
		al = sin(3.14159 * t) * (0.62 + 0.38 * sin(TIME * 5.0 + k.z * 20.0));
	} else if (modo == 1) {
		y = 0.06 + (1.0 - t) * sube;
		q += vec2(sin(t * 9.0 + k.z * 6.3), cos(t * 6.0 + k.x * 6.3)) * 0.34;
		gira = sin(t * 10.0 + k.z * 6.3) * 1.3 + k.x * 6.3;
		al = smoothstep(0.0, 0.15, t) * smoothstep(1.0, 0.82, t);
	} else if (modo == 2) {
		y = 0.02 + t * t * sube;
		s *= smoothstep(0.0, 0.16, t) * (1.0 - 0.45 * t);
		al = smoothstep(1.0, 0.70, t);
	} else if (modo == 3) {
		float an = atan(q.y, q.x) + TIME * (1.1 + 0.8 * k.y);
		float r3 = radio * (0.25 + 0.70 * k.z);
		q = vec2(cos(an), sin(an)) * r3;
		y = 0.12 + 0.95 * k.x + 0.12 * sin(TIME * 2.0 + k.y * 9.0);
		al = 0.75;
	} else {
		y = 0.045;
		s *= 0.4 + 2.6 * t;
		al = (1.0 - t) * smoothstep(0.0, 0.05, t);
	}
	float r = length(q) / radio;
	float dentro = (1.0 - smoothstep(0.80, 0.93, r)) * smoothstep(0.0, 0.12, abre * 1.1 - r);
	ve = al * dentro * (1.0 - fin) * (modo == 1 || modo == 3 ? 1.0 : 1.0 + 0.5 * onda_pulso(r, 0.12));
	vec3 c = centro + vec3(q.x, relieve(q) + y, q.y);
	s *= step(0.004, ve);
	if (modo == 4) {
		VERTEX = (inverse(MODEL_MATRIX) * vec4(c + vec3(VERTEX.x, 0.0, -VERTEX.y) * s, 1.0)).xyz;
	} else {
		float co = cos(gira);
		float se = sin(gira);
		vec2 e = vec2(VERTEX.x * co - VERTEX.y * se, VERTEX.x * se + VERTEX.y * co) * s;
		vec3 w = c + INV_VIEW_MATRIX[0].xyz * e.x + INV_VIEW_MATRIX[1].xyz * e.y;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	}
}
void fragment() {
	vec4 t = texture(dibujo, UV);
	float a = clamp(t.a * ve, 0.0, 1.0);
	ALBEDO = mix(tono, claro, 0.25 * t.r) * t.rgb * a;
	ALPHA = a * tapa;
}
