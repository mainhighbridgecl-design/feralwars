// Lo que Astarco deja en el suelo, sobre un disco que sigue el relieve (UV de -1 a 1).
// dibujo: 0 = dónde va a llover (un aro que se cierra hasta que caen las plumas) · 1 = el pasto que florece, desde el centro hacia afuera ·
// 2 = pétalos que corren hacia afuera en ronda
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int dibujo = 0;
uniform float t = 0.0;
uniform float vida = 2.0;
uniform float radio = 1.0;
uniform float tarda = 0.4;
uniform float giro = 0.0;
uniform float fuerza = 1.0;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
const vec3 ORO = vec3(1.0, 0.66, 0.13);
const vec3 CREMA = vec3(1.0, 0.90, 0.62);
const vec3 CORAL = vec3(1.0, 0.16, 0.10);
const vec3 OSCURO = vec3(0.05, 0.13, 0.07);
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
mat2 rot(float a) { return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); }
void vertex() { UV = VERTEX.xz; VERTEX = vec3(VERTEX.x * radio, VERTEX.y, VERTEX.z * radio); }
void fragment() {
	vec2 p = rot(giro) * UV;
	float r = length(p);
	float an = atan(p.x, p.y);
	float f = fwidth(r) + 0.002;
	vec3 c = vec3(0.0);
	float a = 0.0;
	float queda = 1.0 - smoothstep(vida - 0.45, vida, t);
	if (dibujo == 0) {
		float en = smoothstep(0.0, 0.22, t);
		float R = 0.92 * (0.75 + 0.25 * en);
		float raya = smoothstep(0.028 + f, 0.028 - f, abs(r - R)) * smoothstep(0.10, 0.16, abs(fract((an + t * 0.7) / 6.28318 * 18.0) - 0.5));
		float fino = smoothstep(0.012 + f, 0.012 - f, abs(r - R + 0.095));
		float cierra = mix(R - 0.10, 0.06, clamp(t / tarda, 0.0, 1.0));
		float cu = smoothstep(0.022 + f, 0.022 - f, abs(r - cierra)) * step(t, tarda + 0.05);
		float w = fract((an - t * 0.5) / 6.28318 * 6.0) - 0.5;      // seis plumas que apuntan al centro
		float x = w * 6.28318 / 6.0 * r;
		float y = (r - 0.50) / 0.26;
		float pl = smoothstep(f, -f, abs(x) - 0.062 * pow(sin(clamp(0.5 - y * 0.5, 0.0, 1.0) * 3.1416), 0.8)) * step(abs(y), 1.0);
		pl *= mix(0.55, 1.0, smoothstep(0.006, 0.013, abs(x))) * (0.80 + 0.20 * step(0.35, fract((abs(x) * 1.5 + r) * 26.0)));      // con su cañón y sus barbas
		float luz = clamp(raya + fino * 0.8 + cu + pl * 0.85, 0.0, 1.0);
		float som = smoothstep(0.10, 0.02, abs(r - R)) * 0.45 + smoothstep(1.0, 0.0, r) * 0.10 * step(r, R);
		float pulso = 0.85 + 0.15 * sin(t * 16.0);
		a = clamp(luz + som, 0.0, 1.0) * en * queda;
		c = mix(OSCURO * som, mix(ORO, CREMA, clamp(cu + raya * 0.35 + pl * 0.55, 0.0, 1.0)) * pulso, luz) * en * queda;
		a *= mix(0.90, 0.62, luz);
	} else if (dibujo == 1) {
		float en = 1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.2);
		float n = texture(ruido, p * 0.8 + 0.3).b;
		float fr = en * 1.02;
		float ya = smoothstep(fr + 0.02, fr - 0.16, r + 0.12 * (n - 0.5));
		float bor = smoothstep(1.0, 0.72, r + 0.16 * (n - 0.5));
		float nuevo = exp(-max(fr - r, 0.0) * 6.0) * (1.0 - smoothstep(tarda * 0.8, tarda * 1.7, t));
		float pasto = ya * bor * queda * (0.30 + 0.25 * texture(ruido, p * radio * 1.3).g);
		c = mix(vec3(0.16, 0.42, 0.10), vec3(0.62, 0.90, 0.20), nuevo) * pasto + mix(ORO, CREMA, 0.5) * nuevo * ya * bor * 0.55;
		a = pasto * 0.75 + nuevo * ya * bor * 0.35;
		for (int j = 0; j < 2; j++) {                              // florcitas dibujadas en el pasto, dos rejillas corridas
			vec2 q = p * radio * (2.6 + 0.9 * float(j)) + vec2(float(j) * 0.37, float(j) * 0.71);
			vec2 id = floor(q);
			float z = azar(id + float(j) * 7.0);
			vec2 h = fract(q) - 0.5 - (vec2(azar(id + 1.3), azar(id + 4.1)) - 0.5) * 0.36;
			float rc = length(id + 0.5 - vec2(float(j) * 0.37, float(j) * 0.71)) / (radio * (2.6 + 0.9 * float(j)));
			float nace = clamp((fr - rc) * 7.0, 0.0, 1.0);
			nace = nace * (1.0 + 0.6 * nace * (1.0 - nace)) * (1.0 - smoothstep(vida * (0.60 + 0.25 * z), vida * (0.72 + 0.28 * z), t));
			float ta = mix(0.15, 0.27, azar(id + 8.8)) * nace * step(0.30, z) * smoothstep(1.0, 0.85, rc);
			h = rot(z * 40.0) * h;
			float rr = length(h) / max(ta, 0.001);
			float fo = 0.62 + 0.38 * abs(cos(atan(h.x, h.y) * 2.5));
			float hay = smoothstep(fo + 0.06, fo - 0.06, rr) * step(0.012, ta);
			vec3 co = z < 0.55 ? CORAL : (z < 0.75 ? vec3(1.0, 0.72, 0.70) : (z < 0.90 ? CREMA : vec3(0.50, 0.24, 0.95)));
			co = mix(vec3(1.0, 0.62, 0.05), co * (0.72 + 0.34 * rr), smoothstep(0.22, 0.34, rr));
			c = mix(c, co * 0.92, hay);
			a = mix(a, 0.96, hay);
		}
	} else {
		float en = 1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.4);
		float R = mix(0.10, 0.90, en);
		float N = 17.0;
		float w = fract((an + t * 1.6) / 6.28318 * N);
		float id = floor((an + t * 1.6) / 6.28318 * N);
		float x = (w - 0.5) * 6.28318 / N * max(r, 0.12);
		float y = (r - R - 0.05 * (azar(vec2(id, 2.0)) - 0.5)) / 0.105;
		float pe = smoothstep(0.012, -0.004, abs(x) - 0.050 * sqrt(max(0.0, 1.0 - y * y)) * (0.7 + 0.3 * y)) * step(abs(y), 1.0);
		float ar = exp(-abs(r - R + 0.10) * 18.0) * 0.55 * step(r, R + 0.05);
		float q = (1.0 - smoothstep(0.55, 1.0, t / vida)) * fuerza;
		c = (mix(CORAL, CREMA, clamp(0.35 - y * 0.35, 0.0, 1.0)) * pe + mix(ORO, CREMA, 0.4) * ar * (1.0 - pe)) * q;
		a = clamp(pe + ar * 0.7, 0.0, 1.0) * q * 0.92;
	}
	ALBEDO = c * fuerza;
	ALPHA = clamp(a, 0.0, 1.0);
}
