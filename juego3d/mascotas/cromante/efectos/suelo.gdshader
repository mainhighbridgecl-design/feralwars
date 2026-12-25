// Lo que los hechizos de Cromante dejan en el suelo, sobre un disco que sigue el relieve. UV = de -1 a 1 en el disco.
// dibujo: 0 = tierra quemada con las grietas al rojo · 1 = un aro que corre · 2 = escarcha que crece como helecho · 3 = un salpicón de pintura
//         4 = la rueda de colores bajo sus pies · 5 = descarga eléctrica
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int dibujo = 1;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform float radio = 1.0;                                  // el del disco, en bloques
uniform vec2 corre = vec2(0.2, 1.0);                        // el aro: de qué radio a qué radio...
uniform float tarda = 0.4;                                  // ...y en cuánto
uniform float ancho = 0.16;
uniform float fuerza = 1.0;
uniform float al_reves = 0.0;                               // la pintura vuelve al centro
uniform float giro = 0.0;
uniform vec3 color : source_color = vec3(1.0, 0.5, 0.2);
uniform vec3 claro : source_color = vec3(1.0, 0.9, 0.6);
uniform vec3 tinta[6];
uniform sampler2D mapa : filter_linear_mipmap, repeat_disable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform sampler2D celdas : filter_linear_mipmap, repeat_enable;

vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void vertex() { UV = VERTEX.xz; VERTEX = vec3(VERTEX.x * radio, VERTEX.y, VERTEX.z * radio); }

void fragment() {
	vec2 p = UV;
	if (giro != 0.0) { p = mat2(vec2(cos(giro), sin(giro)), vec2(-sin(giro), cos(giro))) * p; }
	float r = length(p);
	float an = atan(p.x, p.y);
	vec3 c = vec3(0.0);
	float a = 0.0;
	if (dibujo == 0) {
		float n = texture(ruido, p * 0.45 + 0.3).r * 0.6 + texture(ruido, p * 1.1).b * 0.4;
		float R = (0.56 + 0.42 * n) * mix(0.35, 1.0, 1.0 - pow(1.0 - clamp(t / 0.20, 0.0, 1.0), 2.0));
		float den = smoothstep(R, R - 0.20, r);
		float calor = exp(-t * 1.15);
		float queda = 1.0 - smoothstep(vida * 0.62, vida, t);
		float grieta = 1.0 - smoothstep(0.04, 0.30, texture(celdas, p * 0.75).g);
		float g = clamp(grieta * den * calor * (0.75 + 0.35 * sin(t * 9.0 + n * 22.0)) + exp(-pow((r - R + 0.08) / 0.055, 2.0)) * calor * 0.9 + den * exp(-t * 5.0) * 0.8, 0.0, 1.0) * queda;
		a = den * 0.62 * queda;
		c = vec3(0.085, 0.045, 0.060) * a;
		c = mix(c, mix(color, claro, g * calor), g);
		a = max(a, g * 0.75);
	} else if (dibujo == 1) {
		float u = clamp(t / tarda, 0.0, 1.0);
		float f = mix(corre.x, corre.y, 1.0 - (1.0 - u) * (1.0 - u));
		float n = texture(ruido, vec2(an * 0.9549, r * radio * 0.35 - t * 0.6)).r;
		float d = (f - r * radio) / ancho;
		float cola = smoothstep(-0.10, 0.02, d) * exp(-max(d, 0.0) * 2.1) * (0.45 + 0.75 * n);
		float filo = exp(-pow(d / 0.16, 2.0));
		float q = (1.0 - smoothstep(vida * 0.35, vida, t)) * fuerza;
		a = clamp((cola * 0.75 + filo) * q, 0.0, 1.0);
		c = mix(color, claro, clamp(filo * 0.9, 0.0, 1.0)) * a;
		a *= 0.80;
	} else if (dibujo == 2) {
		vec4 m = texture(mapa, p * 0.5 + 0.5);
		float f = (1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.0)) * 1.12;
		float hay = smoothstep(m.a - 0.02, m.a + 0.08, f);
		float der = smoothstep(vida * 0.60, vida, t) * 1.15;
		float queda = smoothstep(der - 0.12, der + 0.02, m.b + 0.02);
		float cr = m.r * hay * queda;
		float su = m.g * hay * queda * 0.50;
		float filo = exp(-pow((r - f) / 0.05, 2.0)) * (1.0 - smoothstep(tarda * 0.8, tarda * 1.15, t));
		float chis = step(0.975, azar(floor(p * 26.0) + floor(TIME * 3.0))) * m.g * hay * queda;
		a = clamp(cr * 0.95 + su + filo * 0.6 + chis, 0.0, 1.0) * fuerza;
		c = mix(color, claro, clamp(cr + filo + chis, 0.0, 1.0)) * a;
		a *= 0.86;
	} else if (dibujo == 3) {
		float s = al_reves > 0.5 ? vida - t : t;
		vec2 q = p * 0.5 + 0.5;
		vec4 m = texture(mapa, q);
		float um = mix(1.02, 0.5, smoothstep(0.0, 0.16, s - m.a * 0.14));
		um = mix(um, 1.02, smoothstep(vida * 0.45, vida * 0.98, s + 0.10 * vida * (m.a - 0.5)));
		float al = smoothstep(um - 0.05, um + 0.05, m.r);
		float h = texture(mapa, q + vec2(0.012, 0.0)).b - texture(mapa, q - vec2(0.012, 0.0)).b;
		float v = texture(mapa, q + vec2(0.0, 0.012)).b - texture(mapa, q - vec2(0.0, 0.012)).b;
		vec3 n = normalize(vec3(-h * 2.2, 1.0, -v * 2.2));
		int i = int(clamp(floor(m.g * 5.99), 0.0, 5.0));
		float luz = 0.62 + 0.46 * dot(n, normalize(vec3(0.6, 0.7, -0.4)));
		float br = pow(max(dot(n, normalize(vec3(0.35, 0.85, -0.25))), 0.0), 60.0) * smoothstep(0.15, 0.6, m.b) * (1.0 - smoothstep(0.75, 1.0, n.y)) * 1.0;
		a = al * 0.96 * fuerza;
		c = (tinta[i] * luz + vec3(br) * 0.8) * a;
	} else if (dibujo == 4) {
		float u = clamp(t / vida, 0.0, 1.0);
		float en = smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(0.86, 1.0, u));
		float R = mix(0.35, 0.90, 1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.0));
		float ce = texture(celdas, p * 0.9).g;
		float ban = smoothstep(R - 0.34, R - 0.12, r) * smoothstep(R, R - 0.04, r);
		float fil = exp(-pow((r - R + 0.02) / 0.022, 2.0)) + 0.7 * exp(-pow((r - R + 0.33) / 0.016, 2.0));
		float ray = pow(0.5 + 0.5 * cos(an * 12.0 + t * 5.0), 8.0) * smoothstep(R, 0.2, r) * smoothstep(0.10, 0.45, r);
		float q = clamp(ban * (0.25 + 0.75 * ce) * 0.85 + fil + ray * 0.35, 0.0, 1.0) * en * fuerza;
		vec3 ar = tono(an / 6.28318 * 2.0 - t * 0.55 + r * 0.5);
		a = q;
		c = mix(ar, vec3(1.0), clamp(fil * 0.45, 0.0, 1.0)) * q;
		a *= 0.72;
	} else {
		float u = clamp(t / vida, 0.0, 1.0);
		float paso = floor(t * 24.0);
		float k = an / 6.28318 * 9.0;
		float i = floor(k);
		float z = r * 7.0;
		float jag = mix(azar(vec2(floor(z) + i * 7.0, paso)), azar(vec2(floor(z) + 1.0 + i * 7.0, paso)), fract(z)) - 0.5;
		float d = abs(fract(k) - 0.5 - jag * 0.75) / 9.0 * 6.28318 * r;
		float lar = 0.55 + 0.45 * azar(vec2(i, floor(paso * 0.5)));
		float lin = (exp(-pow(d / 0.016, 2.0)) + 0.35 * exp(-pow(d / 0.06, 2.0))) * smoothstep(lar, lar - 0.12, r);
		float q = clamp(lin, 0.0, 1.0) * (1.0 - smoothstep(0.35, 1.0, u)) * (0.6 + 0.4 * azar(vec2(paso, i))) * fuerza;
		float cen = exp(-r * r * 9.0) * (1.0 - smoothstep(0.0, 0.7, u)) * 0.7 * fuerza;
		a = clamp(q + cen, 0.0, 1.0);
		c = mix(color, claro, clamp(q, 0.0, 1.0)) * a;
		a *= 0.55;
	}
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0);
}
