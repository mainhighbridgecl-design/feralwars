// Lo que Zarpamiel le hace al suelo, sobre un disco que sigue el relieve (UV de -1 a 1).
// dibujo: 0 = el hoyo, con su borde de tierra · 1 = las garras del molinete, rasguños en espiral · 2 = panal encendido, que crece desde él
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int dibujo = 0;
uniform float t = 0.0;
uniform float vida = 2.0;
uniform float radio = 1.0;
uniform float tarda = 0.4;
uniform float giro = 0.0;
uniform float fuerza = 1.0;
uniform vec2 corre = vec2(0.0, 1.0);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
const vec3 MIEL0 = vec3(0.90, 0.17, 0.004);
const vec3 MIEL1 = vec3(1.0, 0.66, 0.14);
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { UV = VERTEX.xz; VERTEX = vec3(VERTEX.x * radio, VERTEX.y, VERTEX.z * radio); }
void fragment() {
	vec2 p = UV;
	if (giro != 0.0) { p = mat2(vec2(cos(giro), sin(giro)), vec2(-sin(giro), cos(giro))) * p; }
	float r = length(p);
	float an = atan(p.x, p.y);
	vec3 c = vec3(0.0);
	float a = 0.0;
	float queda = 1.0 - smoothstep(vida * 0.70, vida, t);
	float en = 1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.0);
	if (dibujo == 0) {
		float n = texture(ruido, p * 0.60 + 0.2).b;
		float m = texture(ruido, p * 1.7 + 0.6).b;
		float R = 0.62 * en * mix(0.6, 1.0, queda) * (0.86 + 0.30 * n);
		float hoyo = smoothstep(R, R - 0.10, r);
		float bo = smoothstep(R + 0.30 * m + 0.06, R + 0.02, r) * smoothstep(R - 0.14, R - 0.03, r);
		float miga = step(0.62, m) * smoothstep(0.98, 0.70, r) * smoothstep(R, R + 0.1, r) * 0.8;
		a = max(max(hoyo, bo), miga) * queda * step(0.02, en);
		c = mix(mix(vec3(0.150, 0.075, 0.034), vec3(0.260, 0.140, 0.066), m), vec3(0.016, 0.008, 0.005), hoyo * smoothstep(R * 1.02, R * 0.55, r + (p.y - p.x) * 0.12)) * a;
	} else if (dibujo == 1) {
		float k = (r - 0.40) / 0.52 * 5.0;
		float i = floor(k);
		float az = azar(vec2(i, 3.0));
		float v = fract((an / 6.28318 + az) * 2.0) * 0.5 * 2.0;
		float la = mix(0.26, 0.52, azar(vec2(i, 9.0)));
		float y = abs(fract(k) - 0.5 + (texture(ruido, vec2(an * 0.16, i * 0.3)).r - 0.5) * 0.40 + (v - 0.5) * 0.55);
		float w = 0.24 * smoothstep(0.0, 0.10, v) * smoothstep(la * en, la * en - 0.22, v) * step(0.0, k) * step(k, 5.0);
		float s = smoothstep(w, w * 0.5, y) * step(0.004, w);
		float br = exp(-t * 2.4);
		a = s * queda * 0.80;
		c = mix(vec3(0.105, 0.055, 0.025), mix(MIEL0, MIEL1, br), br * 0.95) * a;
	} else {
		vec2 q = p * radio * 3.4;                              // panal: la celda más cercana de dos rejillas corridas
		vec2 s = vec2(1.0, 1.7320508);
		vec2 h1 = mod(q, s) - s * 0.5;
		vec2 h2 = mod(q - s * 0.5, s) - s * 0.5;
		vec2 h = dot(h1, h1) < dot(h2, h2) ? h1 : h2;
		vec2 id = q - h;
		vec2 ah = abs(h);
		float bo = 0.5 - max(dot(ah, normalize(s)), ah.x);      // 0 en el borde de la celda
		float rc = length(id) / (radio * 3.4);
		float z = azar(id + 0.5);
		float fr = mix(corre.x, corre.y, en);
		float ya = smoothstep(fr + 0.02, fr - 0.10, rc + z * 0.10);
		float nue = exp(-max(fr - rc, 0.0) * 5.0) * (1.0 - smoothstep(tarda * 0.8, tarda * 1.6, t));
		float li = smoothstep(0.085, 0.030, bo);
		float vive = 0.55 + 0.45 * sin(t * (3.0 + 4.0 * z) + z * 30.0);
		float ll = smoothstep(0.10, 0.20, bo) * step(0.42, z) * (0.35 + 0.65 * vive);
		float fin = smoothstep(1.0, 0.72, rc) * (1.0 - smoothstep(vida * (0.45 + 0.35 * z), vida * (0.62 + 0.38 * z), t));
		float f = clamp((li * 0.95 + ll * 0.55 + nue * 0.6 * smoothstep(0.05, 0.12, bo)) * ya * fin, 0.0, 1.0) * fuerza;
		a = f;
		c = mix(MIEL0, MIEL1, clamp(li * 0.75 + nue * 0.7 + ll * vive * 0.35, 0.0, 1.0)) * f;
		a *= 0.72;
	}
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0);
}
