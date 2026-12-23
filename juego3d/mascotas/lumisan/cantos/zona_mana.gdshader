// Canto de Maná, el suelo: una laguna de luz. El agua está quieta en el mundo: si Lumisán se mueve, la zona la va descubriendo.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
#include "pentagrama.gdshaderinc"
uniform sampler2D agua : filter_linear_mipmap, repeat_enable;
varying vec2 p;
varying vec2 pm;
void vertex() {
	p = VERTEX.xz * radio;
	pm = p + centro.xz;
	VERTEX = vec3(p.x, relieve(p) + 0.028, p.y);
}
float gota(vec2 q, float t) {                               // onda chica de una gota que cayó en q hace t (0 a 1)
	float d = length(p - q);
	return exp(-pow((d - t * 0.75) / 0.045, 2.0)) * (1.0 - t) * smoothstep(0.0, 0.08, t);
}
void fragment() {
	float r = length(p) / radio;
	vec2 mueve = vec2(sin(pm.y * 1.7 + TIME * 1.1), cos(pm.x * 1.5 - TIME * 0.9)) * 0.045;
	float on = onda_pulso(r, 0.070);
	float on2 = onda_pulso(r + 0.13, 0.045) + onda_pulso(r + 0.24, 0.035) * 0.6;
	vec2 q = pm * 0.30 + mueve + normalize(p + 0.0001) * (on + on2 * 0.5) * 0.05;
	float red = min(texture(agua, q + vec2(TIME * 0.021, TIME * 0.013)).r, texture(agua, q * 1.13 + vec2(-TIME * 0.017, TIME * 0.024) + 0.37).r);
	red = min(1.0, red * 1.9);
	float ancha = texture(agua, q * 0.55 - vec2(TIME * 0.012, 0.0)).g;
	float cae = 0.0;
	for (int i = 0; i < 5; i++) {                           // cinco gotas que caen cada una en su lugar
		float fi = float(i);
		float ti = TIME * 0.62 + fi * 0.37;
		vec2 az = vec2(ruidito(vec2(floor(ti), fi)), ruidito(vec2(fi + 7.0, floor(ti)))) * 2.0 - 1.0;
		cae += gota(az * radio * 0.62, fract(ti));
	}
	float fondo = smoothstep(0.0, 0.95, r);
	float tapa = mix(0.82, 0.72, fondo);
	vec3 c = mix(mix(color, hondo, 0.45), hondo, smoothstep(0.0, 0.65, r)) * tapa;
	c += color * (0.16 * ancha + 0.10) + mix(color, claro, 0.65) * red * (0.42 + 0.20 * sin(TIME * 0.7 + pm.x));
	float ola = clamp(on * 0.72 + on2 * 0.42 + cae * 0.50, 0.0, 0.85);
	c = mix(c, mix(color, claro, 0.35 + 0.50 * ola), ola);
	tapa = clamp(max(tapa + red * 0.18, ola), 0.0, 0.94);
	vec4 b = pentagrama(p);
	c = c * (1.0 - b.a) + b.rgb;
	tapa = tapa * (1.0 - b.a) + b.a;
	float ve = 1.0 - smoothstep(abre - 0.05 * (1.0 - smoothstep(0.90, 1.0, abre)), abre + 0.003, r);  // ya abierta, el borde queda entero y nítido
	float frente = exp(-pow((r - abre) / 0.045, 2.0)) * (1.0 - smoothstep(0.96, 1.0, abre));
	c = c * ve + claro * frente * 0.95 * step(r, 1.0);
	tapa = max(tapa * ve, frente * 0.6 * step(r, 1.0));
	float z = 1.0 - fin;
	ALBEDO = c * z;
	ALPHA = clamp(tapa * z, 0.0, 1.0);
}
