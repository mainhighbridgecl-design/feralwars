// Pintura y agua de verdad, con volumen y brillo: es lo que escupen Cromante y Lumisán en su ataque básico.
// modo: 0 = gotas que vuelan, se estiran y se aplastan en el suelo (INSTANCE_CUSTOM = velocidad en el mundo y azar)
//       1 = la corona del salpicón: una pared redonda con dedos (UV = vuelta, altura)
//       2 = el globo que va volando: la cabeza hacia +Z y la cola atrás, tiritando
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 1.0;
uniform float gravedad = 10.0;
uniform float piso = -1000.0;
uniform vec2 corre = vec2(0.10, 0.60);
uniform float alto = 1.0;
uniform float dedos = 9.0;
uniform float semilla = 0.0;
uniform float agua : hint_range(0.0, 1.0) = 0.0;            // 0 = pintura, que tapa; 1 = agua, que deja ver y brilla en el borde
uniform float cola = 0.40;
uniform vec3 hondo : source_color = vec3(0.5, 0.05, 0.3);
uniform vec3 medio : source_color = vec3(1.0, 0.25, 0.62);
uniform vec3 claro : source_color = vec3(1.0, 0.80, 0.90);
varying vec3 lu;
varying vec3 nm;
varying float ex;
float azar(float n) { return fract(sin(n * 91.7 + semilla) * 43758.5453); }
vec3 corona(float u, float w, float s) {
	float an = u * 6.28318;
	float k = u * dedos;
	float i = floor(k);
	float fr = fract(k) - 0.5;
	float d = pow(max(cos(fr * 3.14159), 0.0), 1.3);
	float h = 1.0 - abs(2.0 * w - 1.0);
	float lado = w < 0.5 ? 1.0 : -1.0;
	float su = pow(s, 0.55);
	float sube = 4.0 * su * (1.0 - su);
	float al = (0.26 + mix(0.35, 1.05, azar(i)) * d) * alto * sube;
	float bola = smoothstep(0.74, 0.90, h) * d;
	float gr = (mix(0.120, 0.036, h) + 0.064 * bola * sqrt(max(1.0 - pow((h - 0.90) / 0.16, 2.0), 0.0))) * alto * (0.25 + 0.75 * sube);
	float r = mix(corre.x, corre.y, 1.0 - (1.0 - s) * (1.0 - s)) + al * (0.35 * h + 0.55 * h * h);
	float an2 = an - fr * 6.28318 / dedos * smoothstep(0.22, 0.80, h) * mix(0.82, 0.50, bola);
	return vec3(sin(an2) * (r + lado * gr), h * al - 0.02, cos(an2) * (r + lado * gr));
}
void vertex() {
	ex = 0.0;
	if (modo == 0) {
		vec4 k = INSTANCE_CUSTOM;
		vec3 o = MODEL_MATRIX[3].xyz;
		float y0 = max(o.y - piso, 0.0);
		float t1 = (k.y + sqrt(max(k.y * k.y + 2.0 * gravedad * y0, 0.0))) / gravedad;
		float s = min(t, t1);
		vec3 c = o + vec3(k.x * s, k.y * s - 0.5 * gravedad * s * s, k.z * s);
		vec3 va = vec3(k.x, k.y - gravedad * s, k.z);
		vec3 e = normalize(va + vec3(0.0, 0.0001, 0.0));
		mat3 b = mat3(MODEL_MATRIX);
		vec3 q = b * VERTEX;
		vec3 n = normalize(b * NORMAL);
		float cae = max(t - t1, 0.0);
		float vuela = 1.0 - smoothstep(0.0, 0.05, cae);
		float es = 1.0 + 0.15 * length(va) * vuela;
		q *= 1.0 + 0.12 * vuela * sin(t * 30.0 + k.w * 40.0);
		float al = dot(q, e);
		q = (q - e * al) / sqrt(es) + e * al * es * (al < 0.0 ? 1.4 : 0.9);
		float pl = smoothstep(0.0, 0.08, cae);
		q *= mix(vec3(1.0), vec3(1.9, 0.22, 1.9), pl);
		n = normalize(mix(n, vec3(n.x * 0.35, abs(n.y) + 0.2, n.z * 0.35), pl));
		float fin = vida * mix(0.70, 1.0, fract(k.w * 7.7));
		q *= 1.0 - smoothstep(fin * 0.72, fin, t);
		vec3 w = c + q;
		lu = w;
		nm = n;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	} else if (modo == 1) {
		float s = clamp(t / vida, 0.0, 1.0);
		vec3 q = corona(UV.x, UV.y, s);
		vec3 n = cross(corona(UV.x, UV.y + 0.012, s) - q, corona(UV.x + 0.0015, UV.y, s) - q);
		n = length(n) > 0.0000001 ? normalize(n) : vec3(0.0, 1.0, 0.0);
		VERTEX = q;
		ex = 1.0 - abs(2.0 * UV.y - 1.0);
		lu = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		nm = normalize(mat3(MODEL_MATRIX) * n);
	} else {
		vec3 q = VERTEX;
		float atras = max(-q.z, 0.0);
		q.z = q.z > 0.0 ? q.z : q.z * cola;
		q.xy *= 1.0 + 0.13 * sin(t * 38.0 + q.z * 3.4 + semilla) - 0.05 * atras * cola;
		q.x += 0.10 * sin(t * 30.0 - atras * 2.2) * atras * cola;
		q.y += 0.08 * cos(t * 26.0 - atras * 2.0) * atras * cola;
		q.z *= 1.0 - 0.10 * sin(t * 38.0 + semilla);
		VERTEX = q;
		lu = (MODEL_MATRIX * vec4(q, 1.0)).xyz;
		nm = normalize(mat3(MODEL_MATRIX) * NORMAL);
	}
}
void fragment() {
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - lu);
	vec3 n = normalize(nm);
	if (dot(n, v) < 0.0) { n = -n; }
	vec3 sol = normalize(vec3(0.6, 0.75, -0.4));
	float f = 1.0 - max(dot(n, v), 0.0);
	float l = dot(n, sol) * 0.5 + 0.5;
	vec3 r = reflect(-v, n);
	// pintura: sombra honda abajo, color lleno arriba y un filo claro · agua: al revés, se enciende por el borde y por donde sale la luz
	vec3 pi = mix(hondo, medio, smoothstep(0.12, 0.62, l + 0.10 * f));
	pi = mix(pi, claro, clamp(pow(f, 3.0) * 0.45 + smoothstep(0.86, 1.0, l) * 0.30, 0.0, 1.0));
	vec3 ag = mix(medio, hondo, smoothstep(0.15, 0.85, l) * 0.55);
	ag = mix(ag, claro, clamp(pow(f, 1.8) * 0.95 + smoothstep(0.42, 0.10, l) * 0.35 + smoothstep(0.80, 1.0, ex) * 0.45, 0.0, 1.0));
	vec3 c = mix(pi, ag, agua);
	float br = pow(max(dot(r, sol), 0.0), 40.0) * 1.15 + pow(max(dot(r, normalize(vec3(-0.5, 0.8, 0.5))), 0.0), 80.0) * 0.65;
	float a = mix(1.0, clamp(0.55 + 0.50 * pow(f, 1.4) + br, 0.0, 1.0), agua);
	ALBEDO = c * a + vec3(1.0, 0.99, 0.96) * br;
	ALPHA = a;
}
