// La muda: la piel vacía que deja Cromante cuando se esconde. Se queda un rato parada en su lugar y se deshace en escamas.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_back, shadows_disabled, fog_disabled;
uniform sampler2D celdas : filter_linear_mipmap, repeat_enable;
uniform sampler2D celdas_n : filter_nearest, repeat_enable;
uniform float t = 0.0;
uniform float vida = 3.0;
varying vec3 su;
varying float arriba;
vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }
void vertex() { su = VERTEX; arriba = normalize(mat3(MODEL_MATRIX) * NORMAL).y; if (UV2.y > 7.5 && UV2.y < 8.5) { VERTEX = vec3(0.0); } }
void fragment() {
	vec2 q = vec2(UV.x, 1.0 - UV.y);
	float f = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	float id = texture(celdas_n, q).r;
	float ce = texture(celdas, q).g;
	float cae = smoothstep(vida * 0.60, vida, t) * 1.25;
	if (id * 0.7 + (1.0 - clamp(su.y / 1.2, 0.0, 1.0)) * 0.3 < cae) { discard; }
	float junta = 1.0 - smoothstep(0.03, 0.20, ce);
	float entra = smoothstep(0.0, 0.25, t);
	float ojo = COLOR.a > 0.85 && COLOR.a < 0.95 ? 1.0 : 0.0;
	vec3 c = mix(vec3(0.90, 0.92, 1.0), tono(f * 0.9 + su.y * 0.6 + id * 0.15), 0.20 + 0.40 * f) * (0.66 + 0.34 * smoothstep(-0.6, 0.8, arriba));
	c = mix(c, vec3(1.0), junta * 0.35);
	c = mix(c, vec3(0.42, 0.40, 0.55), ojo * 0.55);
	float a = clamp(0.62 + 0.34 * pow(f, 1.5) + junta * 0.20, 0.0, 0.96) * entra;
	ALBEDO = c * a;
	ALPHA = a;
}
