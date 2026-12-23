// Hielo facetado: el copo gigante (modo 0) y las esquirlas que saltan (modo 1; INSTANCE_CUSTOM = velocidad en el mundo y azar).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_back, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 0.8;
uniform float gravedad = 9.0;
uniform float piso = -1000.0;
uniform float brillo = 0.0;
uniform float disuelve = 0.0;
uniform vec3 hondo : source_color = vec3(0.06, 0.28, 0.86);
uniform vec3 color : source_color = vec3(0.34, 0.74, 1.0);
uniform vec3 claro : source_color = vec3(0.95, 1.0, 1.0);
varying vec3 nm;
varying vec3 lu;
varying vec3 su;
varying float vi;
mat3 giro3(vec3 e, float a) { float c = cos(a); float s = sin(a); float k = 1.0 - c; return mat3(vec3(c + e.x * e.x * k, e.y * e.x * k + e.z * s, e.z * e.x * k - e.y * s), vec3(e.x * e.y * k - e.z * s, c + e.y * e.y * k, e.z * e.y * k + e.x * s), vec3(e.x * e.z * k + e.y * s, e.y * e.z * k - e.x * s, c + e.z * e.z * k)); }
void vertex() {
	su = VERTEX;
	vi = 1.0;
	if (modo == 1) {
		vec4 k = INSTANCE_CUSTOM;
		float d = vida * mix(0.65, 1.0, fract(k.w * 7.7));
		float s = min(t, d);
		vec3 o = MODEL_MATRIX[3].xyz;
		vec3 c = o + k.xyz * s * (1.0 - 0.25 * s) + vec3(0.0, -0.5 * gravedad * s * s, 0.0);
		c.y = max(c.y, piso + 0.03);
		mat3 g = giro3(normalize(vec3(fract(k.w * 3.1) - 0.5, fract(k.w * 5.7) - 0.5, fract(k.w * 9.3) - 0.5) + 0.01), s * (6.0 + 9.0 * fract(k.w * 11.0)));
		mat3 b = mat3(MODEL_MATRIX);
		float e = 1.0 - smoothstep(d * 0.65, d, t);
		vec3 w = c + g * (b * VERTEX) * e;
		vec3 n = normalize(g * (b * NORMAL));
		nm = n;
		lu = w;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
		NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * n);
	} else {
		nm = normalize(mat3(MODEL_MATRIX) * NORMAL);
		lu = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	}
}
void fragment() {
	vec3 n = normalize(nm);
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - lu);
	float f = 1.0 - abs(dot(n, v));
	float l = dot(n, normalize(vec3(0.6, 0.75, -0.4))) * 0.5 + 0.5;
	vec3 r = reflect(-v, n);
	float veta = 0.5 + 0.5 * sin(dot(su, vec3(17.0, 29.0, 13.0)) + r.x * 5.0 + r.y * 7.0);
	vec3 c = mix(hondo, color, smoothstep(0.15, 0.80, l * 0.75 + veta * 0.25));
	c = mix(c, claro, clamp(pow(f, 2.2) * 0.85 + pow(max(r.y, 0.0), 5.0) * 0.75 + smoothstep(0.86, 1.0, l) * 0.5, 0.0, 1.0));
	c += claro * pow(max(dot(r, normalize(vec3(0.6, 0.75, -0.4))), 0.0), 40.0) * 0.9;
	c = mix(c, vec3(1.0), clamp(brillo, 0.0, 1.0) * 0.6);
	float a = mix(0.80, 0.97, clamp(f + l * 0.4, 0.0, 1.0)) * (1.0 - disuelve);
	ALBEDO = c * a;
	ALPHA = a;
}
