// La flor gigante que revienta donde clava la flecha grande. Cada pétalo es una hoja de rejilla (x de -0.5 a 0.5, y de 0 a 1) que se abre doblándose.
// INSTANCE_CUSTOM = (hacia dónde mira en vueltas, fila: 0 la de afuera y 1 la de adentro, azar, cuándo empieza)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float vida = 1.6;
uniform float fuerza = 1.0;
varying vec2 lu;
varying float s_;
varying vec3 nn;
varying vec3 pp;
vec3 hoja(vec2 q, vec4 k, float e, float w) {
	float f0 = mix(-0.10, mix(1.02, 0.52, k.y), e) + 0.25 * w;
	float cu = mix(1.35, mix(1.05, 0.95, k.y), e);
	float L = mix(1.0, 1.16, k.y);
	float y = q.y;
	float rr = (cos(f0) - cos(f0 + cu * y)) / cu * L + 0.06;
	float hh = (sin(f0 + cu * y) - sin(f0)) / cu * L;
	float an = 0.60 * pow(max(sin(3.14159 * pow(0.06 + 0.94 * y, 0.80)), 0.0), 0.75);
	float x = q.x * an;
	rr -= x * x * 0.75 * (1.0 - 0.5 * e);
	float g = k.x * 6.28318 + (1.0 - e) * 0.9;
	return vec3(x * cos(g) + rr * sin(g), hh - 0.35 * w * w, -x * sin(g) + rr * cos(g));
}
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float s = max(t - k.w, 0.0);
	float e = 1.0 - exp(-s * 6.5) * cos(s * 9.5);
	float w = smoothstep(vida - 0.65, vida, t + 0.18 * k.z);
	vec2 q = VERTEX.xy;
	float ta = smoothstep(0.0, 0.16, s);
	vec3 p = hoja(q, k, e, w);
	vec3 dx = hoja(q + vec2(0.02, 0.0), k, e, w) - p;
	vec3 dy = hoja(q + vec2(0.0, 0.02), k, e, w) - p;
	VERTEX = p * ta;
	nn = normalize(mat3(MODEL_MATRIX) * cross(dx, dy) + vec3(0.00001));
	pp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lu = vec2(q.x * 2.0, q.y);
	s_ = 1.0 - w;
}
void fragment() {
	float de = abs(dot(normalize(INV_VIEW_MATRIX[3].xyz - pp), normalize(nn)));
	float y = lu.y;
	float x = abs(lu.x);
	float vena = 0.88 + 0.12 * cos(lu.x * 15.0) + 0.12 * smoothstep(0.07, 0.0, x);
	vec3 c = mix(vec3(1.0, 0.74, 0.26), vec3(1.0, 0.17, 0.11), smoothstep(0.0, 0.42, y));
	c = mix(c, vec3(1.0, 0.44, 0.34), smoothstep(0.45, 1.0, y) * 0.75);
	c = mix(c, vec3(1.0, 0.90, 0.70), smoothstep(0.80, 1.0, x) * 0.55 + smoothstep(0.90, 1.0, y) * 0.4);
	c *= vena * (0.72 + 0.34 * de);
	float nace = exp(-t * 4.5);
	c += vec3(1.0, 0.78, 0.40) * nace * 0.55;
	float a = smoothstep(1.0, 0.94, x) * s_ * fuerza * (0.90 + 0.08 * (1.0 - de));
	ALBEDO = c * a;
	ALPHA = a * 0.93;
}
