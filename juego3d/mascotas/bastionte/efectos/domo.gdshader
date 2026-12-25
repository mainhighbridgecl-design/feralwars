// La luz que une las losas del escudo: un cuarto de cúpula con juntas en panal. UV = (giro, altura) en radianes sobre la esfera.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float vida = 1.1;
uniform float sale = 0.80;                                  // desde cuándo se apaga
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.13);
uniform vec3 claro : source_color = vec3(1.0, 0.90, 0.60);
uniform vec3 golpe = vec3(0.0);
uniform float golpe_f = 0.0;
varying vec3 lugar;
float panal(vec2 p) {                                       // distancia al borde de la celda, 0 en la junta
	const vec2 s = vec2(1.0, 1.7320508);
	vec2 a = mod(p, s) - s * 0.5;
	vec2 b = mod(p - s * 0.5, s) - s * 0.5;
	vec2 g = abs(dot(a, a) < dot(b, b) ? a : b);
	return 0.5 - max(g.x, dot(g, s * 0.5));
}
void vertex() { lugar = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float d = length(vec2(UV.x * cos(UV.y), UV.y - 0.35));
	float frente = t * 9.0;                                 // se cierra desde el medio hacia los bordes
	float hay = smoothstep(frente, frente - 0.35, d);
	float on = exp(-pow((d - frente) / 0.16, 2.0));
	float e = panal(vec2(UV.x * cos(UV.y * 0.7), UV.y) * 2.35 + vec2(0.0, 0.35));
	float junta = smoothstep(0.055, 0.015, e) + 0.35 * smoothstep(0.20, 0.0, e);
	float orilla = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 2.2);
	float fin = 1.0 - smoothstep(sale, vida, t + d * 0.06);
	float marco = smoothstep(1.30, 1.50, abs(UV.x)) + smoothstep(1.20, 1.38, UV.y);
	float g = distance(lugar, golpe);
	float on2 = golpe_f * (exp(-pow((g - (1.0 - golpe_f) * 1.3) / 0.13, 2.0)) + exp(-g * g / 0.05));
	float a = clamp((0.07 + 0.42 * junta + 0.42 * orilla + 0.50 * marco * 0.6) * hay * fin * (0.90 + 0.10 * sin(TIME * 7.0 + UV.y * 6.0)) + (on * 0.6 * fin + on2) * (0.35 + 0.65 * junta), 0.0, 1.0);
	a *= smoothstep(-0.57, -0.40, UV.y);
	ALBEDO = mix(color, claro, clamp(junta * 0.45 + on + on2, 0.0, 1.0)) * a;
	ALPHA = a * 0.74;
}
