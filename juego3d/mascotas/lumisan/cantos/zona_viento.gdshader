// Canto del Viento, el suelo: una corriente que gira. Las hebras salen del centro en espiral y se apuran hacia el borde.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
#include "pentagrama.gdshaderinc"
uniform sampler2D viento : filter_linear_mipmap, repeat_enable;
varying vec2 p;
void vertex() {
	p = VERTEX.xz * radio;
	VERTEX = vec3(p.x, relieve(p) + 0.028, p.y);
}
void fragment() {
	float r = length(p) / radio;
	float a = atan(p.y, p.x) / VUELTA;
	float e = a + log(r + 0.16) * 0.42;                     // enroscado: lo mismo a lo largo de cada hebra
	// las coordenadas de ángulo se enteran por fuera del corte de atan: así no aparece una costura
	vec2 g1 = vec2(e * 3.0 - TIME * 0.34, r * 1.35 + e * 1.0);
	vec2 g2 = vec2(e * 2.0 - TIME * 0.21, r * 2.10 - e * 1.0 + 0.4);
	vec2 dx = vec2(dFdx(r), 0.0);
	float h1 = textureLod(viento, g1, 0.6).r;
	float h2 = textureLod(viento, g2, 0.6).r;
	float nube = textureLod(viento, vec2(e * 2.0 - TIME * 0.12, r * 0.9), 2.0).g;
	float brazo = pow(0.5 + 0.5 * cos((e * 3.0 - TIME * 0.30) * VUELTA), 3.0);
	float on = onda_pulso(r, 0.090);
	float ce = smoothstep(0.02, 0.22, r);
	float calma = smoothstep(BANDA + 0.35, BANDA - 0.10, radio - length(p));  // bajo el pentagrama las hebras se aquietan: si no, se confunden con sus líneas
	h1 *= 1.0 - 0.85 * calma;
	h2 *= 1.0 - 0.90 * calma;
	float tapa = mix(0.62, 0.52, smoothstep(0.0, 1.0, r)) + 0.14 * brazo * ce;
	vec3 c = hondo * tapa * 1.0;
	c += color * (0.16 * nube + 0.26 * brazo * ce + 0.05);
	c += mix(color, claro, 0.55) * (h1 * 0.62 + h2 * 0.40) * ce * (0.75 + 0.6 * brazo);
	float ola = on * (0.46 + 0.42 * h1);
	c = mix(c, mix(color, claro, 0.35 + 0.55 * h1), ola);
	tapa = clamp(max(tapa + (h1 + h2) * 0.20 * ce, ola), 0.0, 0.92);
	vec4 b = pentagrama(p);
	c = c * (1.0 - b.a) + b.rgb;
	tapa = tapa * (1.0 - b.a) + b.a;
	float ve = 1.0 - smoothstep(abre - 0.05 * (1.0 - smoothstep(0.90, 1.0, abre)), abre + 0.003, r);  // ya abierta, el borde queda entero y nítido
	float frente = exp(-pow((r - abre) / 0.045, 2.0)) * (1.0 - smoothstep(0.96, 1.0, abre));
	c = c * ve + claro * frente * 0.9 * step(r, 1.0);
	tapa = max(tapa * ve, frente * 0.6 * step(r, 1.0));
	float z = 1.0 - fin;
	ALBEDO = c * z;
	ALPHA = clamp(tapa * z, 0.0, 1.0);
}
