// Miel espesa, con luz propia. modo: 0 = goterones que saltan, se estiran al volar y se aplastan en el suelo (INSTANCE_CUSTOM = velocidad en el mundo y azar)
//                                    1 = la corona del salpicón: una pared redonda con dedos (UV = vuelta, altura)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 1.4;
uniform float gravedad = 9.5;
uniform float piso = -1000.0;
uniform vec2 corre = vec2(0.35, 1.5);
uniform float alto = 1.0;
uniform float dedos = 13.0;
uniform float semilla = 0.0;
const vec3 HONDO = vec3(0.86, 0.270, 0.006);
const vec3 MEDIO = vec3(1.0, 0.580, 0.045);
const vec3 CLARO = vec3(1.0, 0.90, 0.42);
varying vec3 lu;
varying vec3 nm;
varying float ex;
float azar(float n) { return fract(sin(n * 91.7 + semilla) * 43758.5453); }
// La corona: una pared gruesa (sube por afuera y baja por adentro) que termina en dedos con una bolita en la punta.
vec3 corona(float u, float w, float s) {
	float an = u * 6.28318;
	float k = u * dedos;
	float i = floor(k);
	float fr = fract(k) - 0.5;
	float d = pow(max(cos(fr * 3.14159), 0.0), 1.3);
	float h = 1.0 - abs(2.0 * w - 1.0);
	float lado = w < 0.5 ? 1.0 : -1.0;
	float su = pow(s, 0.60);
	float sube = 4.0 * su * (1.0 - su);
	float al = (0.30 + mix(0.30, 0.95, azar(i)) * d) * alto * sube;
	float bola = smoothstep(0.74, 0.90, h) * d;
	float gr = (mix(0.115, 0.034, h) + 0.052 * bola * sqrt(max(1.0 - pow((h - 0.90) / 0.16, 2.0), 0.0))) * alto * (0.35 + 0.65 * sube);
	float r = mix(corre.x, corre.y, 1.0 - (1.0 - s) * (1.0 - s)) + al * (0.22 * h + 0.36 * h * h);
	float ju = fr * 6.28318 / dedos;                          // los dedos se angostan hacia arriba
	float an2 = an - ju * smoothstep(0.22, 0.80, h) * mix(0.80, 0.52, bola);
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
		float es = 1.0 + 0.13 * length(va) * vuela;
		q *= 1.0 + 0.10 * vuela * sin(t * 26.0 + k.w * 40.0);
		float al = dot(q, e);
		q = (q - e * al) / sqrt(es) + e * al * es * (al < 0.0 ? 1.35 : 0.9);
		float pl = smoothstep(0.0, 0.09, cae);
		q *= mix(vec3(1.0), vec3(1.75, 0.26, 1.75), pl);
		n = normalize(mix(n, vec3(n.x * 0.35, abs(n.y) + 0.2, n.z * 0.35), pl));
		float fin = vida * mix(0.70, 1.0, fract(k.w * 7.7));
		q *= 1.0 - smoothstep(fin * 0.72, fin, t);
		vec3 w = c + q;
		lu = w;
		nm = n;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	} else {
		float s = clamp(t / vida, 0.0, 1.0);
		vec3 q = corona(UV.x, UV.y, s);
		vec3 n = cross(corona(UV.x, UV.y + 0.012, s) - q, corona(UV.x + 0.0015, UV.y, s) - q);
		n = length(n) > 0.0000001 ? normalize(n) : vec3(0.0, 1.0, 0.0);
		VERTEX = q;
		ex = 1.0 - abs(2.0 * UV.y - 1.0);
		lu = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		nm = normalize(mat3(MODEL_MATRIX) * n);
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
	vec3 c = mix(HONDO, MEDIO, smoothstep(0.10, 0.72, l * 0.70 + f * 0.45));
	c = mix(c, CLARO, clamp(pow(f, 2.4) * 0.80 + smoothstep(0.80, 1.0, l) * 0.35 + smoothstep(0.80, 1.0, ex) * 0.35, 0.0, 1.0));
	c += vec3(1.0, 0.95, 0.82) * (pow(max(dot(r, sol), 0.0), 46.0) * 1.1 + pow(max(dot(r, normalize(vec3(-0.5, 0.8, 0.5))), 0.0), 90.0) * 0.6);
	ALBEDO = c;
	ALPHA = 1.0;
}
