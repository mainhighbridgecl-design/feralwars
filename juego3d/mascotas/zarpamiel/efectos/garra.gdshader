// Los zarpazos de Zarpamiel: cuatro garras parejas que pasan. calor: 0 = garras peladas, color marfil · 1 = miel encendida.
// modo: 0 = en el aire, sobre una banda curva (UV: a lo largo, a lo ancho de la zarpa) · 1 = la marca que deja en el enemigo, mirando a la cámara
//       2 = el aro del molinete, sobre una falda redonda: dos zarpas y su cola
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 0.3;
uniform float calor : hint_range(0.0, 1.0) = 0.5;
uniform float semilla = 0.0;
uniform float cuantas = 4.0;
uniform float rodar = 0.0;                                  // la marca: hacia dónde va el corte
uniform float adelante = 0.40;                              // la marca se acerca a la cámara para que el cuerpo no la tape
uniform float fase = 0.0;                                   // el aro: por dónde va la primera zarpa
uniform float fuerza = 1.0;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
const vec3 HONDO = vec3(0.060, 0.012, 0.006);
const vec3 MARFIL = vec3(1.0, 0.66, 0.27);
const vec3 COLOR_ = vec3(1.0, 0.300, 0.006);
const vec3 CLARO = vec3(1.0, 0.86, 0.36);

float azar(float n) { return fract(sin(n * 127.1 + semilla * 3.7) * 43758.5453); }

void vertex() {
	if (modo == 1) {
		vec3 o = MODEL_MATRIX[3].xyz;
		float e = length(MODEL_MATRIX[0].xyz);
		vec3 w = o + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * e + normalize(INV_VIEW_MATRIX[3].xyz - o) * adelante;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	} else if (modo == 2) { UV = vec2(atan(VERTEX.x, VERTEX.z), UV.y); }
}

// q: a lo largo y a lo ancho · ca, co: por dónde van la punta y la cola · flaca: cuánto se cerró. Devuelve (cuerpo, corazón, halo)
vec3 garras(vec2 q, float ca, float co, float flaca) {
	float k = q.y * cuantas;
	float i = floor(k);
	float medio = 1.0 - abs(i - (cuantas - 1.0) * 0.5) / max(cuantas * 0.5, 1.0);          // las del medio son más largas
	float x = (q.x - 0.5 - (azar(i) - 0.5) * 0.13) / mix(0.70, 1.0, medio) + 0.5;
	float y = fract(k) - 0.5 + (texture(ruido, vec2(q.x * 0.40 + i * 0.31 + semilla, i * 0.17)).r - 0.5) * 0.10;
	float n = texture(ruido, vec2(q.x * 1.3 - t * 1.2, q.y * 2.6 + semilla)).g;
	float hay = smoothstep(ca + 0.004, ca - 0.035, x) * smoothstep(co - 0.20, co + 0.10, x + (n - 0.5) * 0.35) * step(0.0, x) * step(x, 1.0);
	float xx = clamp(x, 0.0, 1.0);
	float pu = pow(xx, 0.62) * pow(1.0 - xx, 0.95) * 1.92;     // entra gruesa y sale en punta, como un corte
	float w = 0.36 * pu * mix(0.80, 1.08, azar(i + 7.0)) * hay * flaca;
	float d = abs(y);
	return vec3(smoothstep(w, w * 0.72, d), smoothstep(w * 0.66, w * 0.14, d), clamp(1.0 - (d - w) / 0.26, 0.0, 1.0) * hay * min(pu, 1.0) * flaca) * step(0.004, w);
}

void fragment() {
	float u = clamp(t / vida, 0.0, 1.0);
	vec3 g;
	float aire = 0.0;
	if (modo == 0) {
		float ca = 1.08 * (1.0 - pow(1.0 - min(u * 2.5, 1.0), 2.0));
		float co = smoothstep(0.20, 1.0, u) * 1.25 - 0.05;
		g = garras(UV, ca, co, 1.0 - 0.6 * smoothstep(0.4, 1.0, u));
		float n = texture(ruido, vec2(UV.y * 1.7 + semilla, UV.x * 0.35 - t * 1.4)).g;
		aire = smoothstep(0.52, 0.86, n) * smoothstep(ca, ca - 0.10, UV.x) * smoothstep(co - 0.1, co + 0.35, UV.x) * smoothstep(0.0, 0.16, UV.y) * smoothstep(1.0, 0.84, UV.y) * (1.0 - u) * 0.55;
	} else if (modo == 1) {
		vec2 p = UV * 2.0 - 1.0;
		p = mat2(vec2(cos(rodar), sin(rodar)), vec2(-sin(rodar), cos(rodar))) * p;
		p.y += p.x * p.x * 0.13;                              // el corte viene en curva, y las garras se abren un poco
		vec2 q = vec2(p.x * 0.5 + 0.5, p.y * 0.5 / (0.50 + 0.07 * p.x) + 0.5);
		if (q.y < 0.0 || q.y > 1.0) { discard; }
		float ca = 1.1 * (1.0 - pow(1.0 - min(t / 0.075, 1.0), 2.0));
		g = garras(q, ca, -0.4, 1.0 - smoothstep(0.42, 1.0, u));
		g.z *= 1.0 - smoothstep(0.35, 0.9, u);
	} else {
		float an = UV.x;                                       // la vuelta; UV.y, de adentro hacia afuera
		float v = fract((fase - an) / 3.14159);                // 0 en la zarpa, 1 cuando llega la otra
		float w = pow(1.0 - v, 1.1);
		float i = floor(UV.y * cuantas);
		float d = abs(fract(UV.y * cuantas) - 0.5 + (texture(ruido, vec2(an * 0.16 + i * 0.3, i * 0.2)).r - 0.5) * 0.12);
		float la = 0.40 * w * smoothstep(0.0, 0.030, v);
		g = vec3(smoothstep(la, la * 0.70, d), smoothstep(la * 0.62, la * 0.12, d), clamp(1.0 - (d - la) / 0.26, 0.0, 1.0) * w) * step(0.01, la);
		aire = smoothstep(0.48, 0.80, texture(ruido, vec2(UV.y * 1.3, (an - fase * 0.55) * 0.3183)).g) * w * 0.60 * smoothstep(0.0, 0.15, UV.y) * smoothstep(1.0, 0.85, UV.y);
		g *= fuerza;
		aire *= fuerza;
	}
	// el halo oscurece el fondo claro (así se lee sobre el pasto) y de a poco se vuelve luz con la rabia
	vec3 c = mix(HONDO, COLOR_, calor * 0.75) * g.z * 0.55;
	float a = g.z * 0.55 * mix(0.95, 0.70, calor);
	vec3 aw = mix(vec3(1.0, 0.97, 0.90), vec3(1.0, 0.70, 0.28), calor);
	c = mix(c, aw, aire);
	a = max(a, aire * 0.85);
	vec3 cu = mix(mix(MARFIL, COLOR_ * 1.02, calor), mix(vec3(1.0, 0.97, 0.90), CLARO, calor * 0.85), g.y);
	cu = mix(cu, vec3(1.0, 0.98, 0.88), g.y * g.y * 0.75 * (1.0 - u));
	c = mix(c, cu, g.x);
	a = max(a, g.x);
	ALBEDO = c * fuerza;
	ALPHA = clamp(a, 0.0, 1.0) * fuerza;
}
