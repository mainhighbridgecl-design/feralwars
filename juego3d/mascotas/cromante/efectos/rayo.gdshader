// Un rayo entre a y b (lugares del mundo): una cinta quebrada que mira a la cámara y cambia de forma 20 veces por segundo.
// INSTANCE_CUSTOM = (dónde nace la rama, 0 = es el tronco · hacia dónde x, y · largo). La malla trae UV = (a lo largo, a lo ancho).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 a = vec3(0.0);
uniform vec3 b = vec3(0.0, 0.0, 1.0);
uniform float t = 0.0;
uniform float vida = 0.3;
uniform float ancho = 0.10;
uniform float quiebre = 0.13;                               // cuánto se tuerce, en partes de su largo
uniform float comba = 0.0;                                  // cuánto sube en el medio
uniform float semilla = 0.0;
uniform float fuerza = 1.0;
uniform vec3 color : source_color = vec3(1.0, 0.62, 0.04);
uniform vec3 claro : source_color = vec3(1.0, 0.98, 0.72);
varying float raya;
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
vec2 quiebra(float u, float f, float s) { float i = floor(u * f); float k = fract(u * f); vec2 x = vec2(azar(vec2(i, s)), azar(vec2(i, s + 9.0))); vec2 y = vec2(azar(vec2(i + 1.0, s)), azar(vec2(i + 1.0, s + 9.0))); return mix(x, y, k) - 0.5; }
vec3 lugar(float u, vec3 p, vec3 q, float s, vec3 e1, vec3 e2, float am) {
	float L = distance(p, q);
	vec2 d = quiebra(u, 6.0, s) * 1.0 + quiebra(u, 15.0, s + 3.0) * 0.50 + quiebra(u, 37.0, s + 7.0) * 0.20;
	d *= am * L * min(1.0, min(u, 1.0 - u) * 7.0);
	return mix(p, q, u) + e1 * d.x * 2.0 + e2 * d.y * 2.0 + vec3(0.0, comba * 4.0 * u * (1.0 - u), 0.0);
}
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float id = float(INSTANCE_ID);
	float s = semilla + floor(t * 20.0) * 1.7 + id * 13.0;
	vec3 d = normalize(b - a + vec3(0.0001));
	vec3 e1 = normalize(cross(d, abs(d.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)));
	vec3 e2 = cross(d, e1);
	vec3 p; vec3 q;
	float w = ancho;
	if (k.x <= 0.0) {
		float am = quiebre * (id < 0.5 ? 1.0 : 1.7);
		p = lugar(UV.x, a, b, s, e1, e2, am);
		q = lugar(UV.x + 0.012, a, b, s, e1, e2, am);
		w *= id < 0.5 ? 1.0 : 0.45;
		w *= smoothstep(0.0, 0.03, UV.x) * smoothstep(1.0, 0.97, UV.x) * 0.7 + 0.3;
	} else {
		float s0 = semilla + floor(t * 20.0) * 1.7;
		vec3 o = lugar(k.x, a, b, s0, e1, e2, quiebre);
		vec3 f = o + normalize(d * 0.8 + e1 * k.y + e2 * k.z) * k.w;
		p = lugar(UV.x, o, f, s, e1, e2, 0.22);
		q = lugar(UV.x + 0.012, o, f, s, e1, e2, 0.22);
		w *= 0.5 * (1.0 - UV.x * 0.8) * step(0.25, azar(vec2(id, floor(t * 20.0))));
	}
	vec3 si = normalize(cross(q - p + vec3(0.00001), INV_VIEW_MATRIX[3].xyz - p));
	vec3 m = p + si * (UV.y - 0.5) * 2.0 * w * 2.4;
	raya = azar(vec2(floor(t * 27.0), id));
	VERTEX = (inverse(MODEL_MATRIX) * vec4(m, 1.0)).xyz;
}
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float u = clamp(t / vida, 0.0, 1.0);
	float q = (1.0 - smoothstep(0.45, 1.0, u)) * (0.55 + 0.45 * raya) * fuerza;
	float nu = exp(-pow(d / 0.16, 2.0));
	float g = clamp((nu + 0.80 * exp(-pow(d / 0.46, 2.0)) * (1.0 - d)) * q, 0.0, 1.0);
	ALBEDO = mix(color, claro, clamp(nu * 1.1, 0.0, 1.0)) * g;
	ALPHA = g * 0.72;
}
