// Canto de Vida, el suelo: un prado que brota. Hojas de luz que salen del centro, con la savia corriendo por sus nervios hacia el borde.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
#include "pentagrama.gdshaderinc"
varying vec2 p;
void vertex() {
	p = VERTEX.xz * radio;
	VERTEX = vec3(p.x, relieve(p) + 0.028, p.y);
}
float hoja(float r, float s, float r0, float r1, float gordo) {     // s: 0 en el nervio, 1 entre hoja y hoja
	float u = clamp((r - r0) / (r1 - r0), 0.0, 1.0);
	float w = pow(sin(3.14159 * pow(u, 0.82)), 0.85) * gordo;
	return smoothstep(w + 0.05, w - 0.03, s) * step(r0, r) * step(r, r1);
}
void fragment() {
	float r = length(p) / radio;
	float a = atan(p.y, p.x) + 0.05 * TIME;
	float s = abs(fract(a / VUELTA * 8.0) - 0.5) * 2.0;
	float s2 = abs(fract(a / VUELTA * 8.0 + 0.5) - 0.5) * 2.0;
	float h1 = hoja(r, s, 0.07, 0.80, 0.80);
	float h2 = hoja(r, s2, 0.30, 0.82, 0.60) * (1.0 - h1);
	float nervio = exp(-pow(s / 0.045, 2.0)) * h1 + exp(-pow(s2 / 0.05, 2.0)) * h2;
	float lado = pow(0.5 + 0.5 * cos((r * 17.0 - s * 2.4) * VUELTA * 0.5), 8.0) * h1 * smoothstep(0.02, 0.2, s);
	float savia = exp(-pow((fract(r * 1.5 - TIME * 0.55) - 0.5) / 0.13, 2.0));
	float filo1 = h1 * smoothstep(0.0, 0.10, s - (pow(sin(3.14159 * pow(clamp((r - 0.07) / 0.73, 0.0, 1.0), 0.82)), 0.85) * 0.80 - 0.16));
	float on = onda_pulso(r, 0.075);
	float tapa = mix(0.30, 0.44, smoothstep(0.1, 0.9, r)) + 0.16 * h1 + 0.08 * h2;
	vec3 c = hondo * tapa * 1.05;
	c += color * (h1 * 0.20 + h2 * 0.11 + lado * 0.16 + filo1 * 0.34);
	c += mix(color, claro, 0.55) * nervio * (0.22 + 0.62 * savia) * (1.0 - 0.7 * on);
	c = mix(c, mix(color, claro, 0.30 + 0.45 * on) * 1.02, on * 0.74);   // la onda tapa en vez de sumarse: sobre arena clara no se quema
	vec4 b = pentagrama(p);
	c = c * (1.0 - b.a) + b.rgb;
	tapa = max(tapa * (1.0 - b.a) + b.a, on * 0.74);
	float ve = 1.0 - smoothstep(abre - 0.05 * (1.0 - smoothstep(0.90, 1.0, abre)), abre + 0.003, r);  // ya abierta, el borde queda entero y nítido
	float frente = exp(-pow((r - abre) / 0.045, 2.0)) * (1.0 - smoothstep(0.96, 1.0, abre));
	c = c * ve + claro * frente * 0.9 * step(r, 1.0);
	tapa = max(tapa * ve, frente * 0.6 * step(r, 1.0));
	float q = 1.0 - fin;
	ALBEDO = c * q;
	ALPHA = clamp(tapa * q, 0.0, 1.0);
}
