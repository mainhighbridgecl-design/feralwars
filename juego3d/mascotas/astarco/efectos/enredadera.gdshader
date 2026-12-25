// La enredadera que agarra al enemigo: un tallo que sale del suelo, se le enrosca y al final se seca y se suelta. La malla es un tubo con UV = (alrededor, a lo largo).
shader_type spatial;
render_mode cull_back, shadows_disabled;
uniform float t = 0.0;
uniform float vida = 2.4;
uniform float tarda = 0.36;                                 // cuánto demora en treparlo
uniform float radio = 0.34;                                 // qué tan ancho es el que agarra
uniform float lejos = 0.70;                                 // desde dónde sale del suelo
uniform float alto = 0.95;
uniform float vueltas = 1.4;
uniform float fase = 0.0;
uniform float grueso = 0.036;
varying float lo;
varying float arriba;
vec3 lugar(float u) {
	float s = smoothstep(0.0, 0.34, u);
	float g = fase + u * vueltas * 6.28318;
	float r = mix(lejos, radio, s) * (1.0 - 0.16 * smoothstep(0.65, 1.0, u)) + 0.022 * sin(u * 21.0 + fase * 3.0);
	return vec3(sin(g) * r, alto * pow(max(u, 0.0), 1.15) - 0.05 * (1.0 - s) + 0.07 * sin(min(u / 0.34, 1.0) * 3.1416), cos(g) * r);
}
void vertex() {
	float a = UV.x * 6.28318;
	float ya = 1.0 - pow(1.0 - clamp(t / tarda, 0.0, 1.0), 2.0);
	float fin = smoothstep(vida - 0.42, vida, t);
	float u = UV.y * ya;
	vec3 c = lugar(u);
	vec3 va = normalize(lugar(u + 0.01) - lugar(u - 0.01) + vec3(0.00001));
	vec3 n0 = normalize(vec3(c.x, 0.0, c.z) + vec3(0.0001));
	vec3 b0 = normalize(cross(va, n0));
	n0 = cross(b0, va);
	float aprieta = 0.05 * exp(-max(t - tarda, 0.0) * 6.0) * sin(max(t - tarda, 0.0) * 30.0);
	c.xz *= 1.0 - aprieta;
	c.y -= fin * fin * 0.5 * c.y;
	float g = grueso * (1.0 - 0.80 * UV.y * UV.y) * (1.0 + 0.22 * sin(UV.y * 46.0 + fase * 7.0)) * (1.0 - fin) * clamp(t * 14.0, 0.0, 1.0);
	vec3 n = n0 * cos(a) + b0 * sin(a);
	VERTEX = c + n * g;
	NORMAL = n;
	lo = UV.y;
	arriba = normalize((MODEL_MATRIX * vec4(n, 0.0)).xyz).y;
}
void fragment() {
	float veta = 0.5 + 0.5 * sin(UV.x * 18.85 + UV.y * 60.0);
	vec3 c = mix(vec3(0.145, 0.300, 0.110), vec3(0.420, 0.690, 0.220), clamp(lo * 0.8 + veta * 0.30, 0.0, 1.0));
	c = mix(c, vec3(0.42, 0.30, 0.16), smoothstep(vida - 0.75, vida - 0.25, t) * 0.8);
	float punta = exp(-(1.0 - lo) * 9.0) * exp(-max(t - tarda, 0.0) * 4.0);
	float cielo = smoothstep(-0.5, 0.9, arriba);
	float borde = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	ALBEDO = c;
	ROUGHNESS = 0.6;
	SPECULAR = 0.25;
	EMISSION = c * mix(vec3(0.40, 0.44, 0.50), vec3(0.20, 0.22, 0.24), cielo) + vec3(0.75, 1.0, 0.45) * pow(borde, 3.0) * 0.16 + vec3(1.0, 0.86, 0.34) * punta * 1.3;
}
