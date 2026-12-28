// Agua que corre: el fondo azul hondo, vetas claras que se mueven, el canto encendido, y espuma donde la pieza viene pintada de blanco. Es de las habilidades de agua del
// Mastín tibetano Chamán (juego3d/habilidades/ayudas_mastin.gd): el pez, las olas y, con tubo = 1, el chorro del torrente.
shader_type spatial;
render_mode blend_mix, unshaded, cull_back, depth_draw_always, shadows_disabled, fog_disabled;

uniform vec3 hondo : source_color = vec3(0.015, 0.30, 0.80);
uniform vec3 claro : source_color = vec3(0.16, 0.74, 1.0);
uniform vec3 espuma : source_color = vec3(0.93, 1.0, 1.0);
uniform float alfa : hint_range(0.0, 1.0) = 1.0;
uniform vec3 hacia = vec3(0.0, 0.0, -1.0);                  // hacia dónde corren las vetas, en las medidas de la pieza
uniform float corre = 2.6;
uniform float junta = 6.0;                                  // más alto = vetas más finas
uniform float tubo = 0.0;                                   // 1: un chorro a lo largo de +Y, de ancho0 (la boca) a ancho1
uniform float ancho0 = 0.10;
uniform float ancho1 = 0.26;
uniform float largo = 1.0;

varying vec3 pm;
varying float arriba;

float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(azar(i), azar(i + vec2(1, 0)), f.x), mix(azar(i + vec2(0, 1)), azar(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	if (tubo > 0.5) {
		float a = UV.x * 6.28318;
		float y = UV.y * largo;
		float r = mix(ancho0, ancho1, pow(UV.y, 0.55));
		r *= 1.0 + 0.15 * sin(y * 2.7 - TIME * 27.0 + sin(a * 2.0) * 0.9) + 0.11 * sin(a * 3.0 + y * 4.3 - TIME * 39.0);
		VERTEX = vec3(cos(a) * r, UV.y, sin(a) * r);
		NORMAL = vec3(cos(a), 0.0, sin(a));
	}
	pm = VERTEX;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	float canto = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	vec2 q;
	if (tubo > 0.5) {
		q = vec2(UV.x * junta * 2.0, UV.y * largo * 0.9 - TIME * corre * 4.0);
		q.x += UV.y * largo * 0.8;                              // va dando vueltas
	} else {
		vec3 h = normalize(hacia);
		vec3 l = normalize(cross(h, abs(h.y) > 0.9 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)));
		q = vec2(dot(pm, l) * junta + dot(pm, cross(h, l)) * junta * 0.6, dot(pm, h) * 1.9 - TIME * corre);
	}
	float v = ruido(q) * 0.62 + ruido(q * vec2(2.1, 1.6) + 7.0) * 0.38;
	float veta = smoothstep(0.56, 0.74, v);
	float blanca = tubo > 0.5 ? 0.0 : smoothstep(0.62, 0.86, dot(COLOR.rgb, vec3(0.30, 0.40, 0.30)));
	vec3 c = mix(hondo, claro, clamp(0.30 + 0.34 * arriba + 0.45 * v, 0.0, 1.0));
	c = mix(c, espuma, clamp(veta * 0.70 + blanca + smoothstep(0.62, 0.98, canto) * 0.65, 0.0, 1.0));
	ALBEDO = c;
	ALPHA = clamp(alfa * mix(0.80, 1.0, max(max(canto, veta), blanca)), 0.0, 1.0);
}
