// Lo que brota: flores, tréboles, brotes, hiedra del borde y lotos. Cada planta está clavada en el mundo: si la zona avanza, unas nacen adelante y
// otras se guardan atrás. INSTANCE_CUSTOM = (azar, orden: 0 ninguna, 1 a 6 el pulso que la abre, ángulo o nada, brillo propio)
// UV = (altura, 1 pétalo · 0.5 centro · 0 hoja) · UV2 = (radio, alto) con la flor cerrada.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "comun.gdshaderinc"
uniform float lado = 0.0;                                   // > 0: plantas clavadas en el mundo, repartidas en un cuadro de este lado; 0: van con la zona
uniform float flota = 0.0;                                  // cuánto suben y bajan (las flores de los compases no tocan el suelo)
uniform float hasta = 0.80;                                 // hasta qué parte del radio crecen
uniform vec3 luz_petalo : source_color = vec3(1.0, 0.72, 0.84);
varying float enciende;
varying vec4 tinte;
float rebote(float x) { float y = x - 1.0; return 1.0 + 2.4 * y * y * y + 1.4 * y * y; }
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	vec3 o = MODEL_MATRIX[3].xyz;
	vec2 rel = o.xz - centro.xz;
	vec2 q = rel;
	if (lado > 0.0) { q = mod(rel - centro.xz + lado * 0.5, lado) - lado * 0.5; }
	float r = length(q) / radio;
	float dentro = lado > 0.0 ? 1.0 - smoothstep(hasta - 0.07, hasta, r) : 1.0;
	float nace = clamp((abre * 1.22 - min(r, 1.0)) / 0.20, 0.0, 1.0);
	float on = onda_pulso(r, 0.10);
	float va = smoothstep(0.0, 0.75, fin * 1.45 - k.x * 0.45);
	float tam = rebote(nace) * dentro * (1.0 - va) * (1.0 + 0.22 * on);
	float ab = 1.0;
	float recien = 0.0;
	if (k.y > 0.5) {                                        // se abre con su pulso
		float t = edad - k.y * dura / 6.0;
		ab = t < 0.0 ? 0.07 + 0.03 * sin(TIME * 3.0 + k.y) : min(1.0, rebote(clamp(t / 0.38, 0.0, 1.0)));
		recien = t < 0.0 ? 0.0 : exp(-t * 2.4);
		tam *= mix(0.80, 1.0, clamp(ab, 0.0, 1.0)) * (1.0 + 0.30 * recien);
	}
	vec3 v = VERTEX;
	if (UV.y > 0.75) {
		vec2 d = normalize(v.xz + vec2(0.00001));
		v = mix(vec3(d.x * UV2.x, UV2.y, d.y * UV2.x), v, ab);
	}
	float me = UV.x * (0.10 + 0.05 * sin(TIME * 0.7 + k.x * 9.0));
	v.x += sin(TIME * 1.9 + q.x * 1.3 + k.x * 6.3) * me + (q.x / max(length(q), 0.3)) * on * UV.x * 0.5;
	v.z += cos(TIME * 1.6 + q.y * 1.1 + k.x * 6.3) * me + (q.y / max(length(q), 0.3)) * on * UV.x * 0.5;
	v *= max(tam, 0.0);
	float s2 = max(dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz), 0.000001);
	vec3 corre = vec3(q.x - rel.x, relieve(q) + flota * (0.62 + 0.30 * sin(TIME * 1.7 + k.x * 6.3)), q.y - rel.y);
	VERTEX = v + (transpose(mat3(MODEL_MATRIX)) * corre) / s2;
	enciende = on * 0.55 + recien * 1.1 + k.w + 0.22 * nota * step(0.5, k.y);
	tinte = vec4(COLOR.rgb, UV.y);
}
void fragment() {
	float a = COLOR.a;
	vec3 c = COLOR.rgb;
	if (a < 0.55) {
		ALBEDO = c * 0.25;
		EMISSION = c * (a / 0.4) * (0.72 + 0.6 * enciende);
	} else {
		ALBEDO = c;
		ROUGHNESS = 0.75;
		EMISSION = c * mix(0.78, 0.42, tinte.a) + mix(color * 0.55, luz_petalo * 0.62, tinte.a) * (0.12 + 0.55 * enciende) * mix(0.55, 1.0, tinte.a);
	}
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
