// El rayo del prisma, sobre un tubo de largo 1 hacia +Z (UV = vuelta, a lo largo). modo: 0 = el chorro de todos los colores · 1 = el corazón blanco ·
// 2, 3 y 4 = las tres hebras, roja, celeste y amarilla, que lo trenzan · 5 = un hilo de luz de un solo color
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float largo = 4.0;
uniform float radio = 0.2;
uniform float avance = 1.0;                                 // hasta dónde llegó, de 0 a 1
uniform float fuerza = 1.0;
uniform vec3 comba = vec3(0.0);                             // cuánto se arquea en el medio, en bloques y en los ejes del tubo
uniform vec3 color : source_color = vec3(1.0);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
varying vec3 nn;
varying vec3 pp;
vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }
void vertex() {
	float w = UV.y;
	float z = w * largo;
	vec3 c = vec3(sin(UV.x * 6.28318), cos(UV.x * 6.28318), 0.0);
	float R = radio;
	vec3 o = vec3(0.0, 0.0, z);
	if (modo == 0) { R *= smoothstep(0.0, 0.10, w) * 0.75 + 0.25; R *= 1.0 + 0.13 * sin(z * 5.0 - t * 34.0) + 0.10 * (texture(ruido, vec2(UV.x, z * 0.2 - t * 1.5)).r - 0.5); }
	else if (modo == 1) { R *= 0.8 + 0.2 * smoothstep(0.0, 0.1, w); R *= 1.0 + 0.10 * sin(z * 8.0 - t * 47.0); }
	else if (modo < 5) {
		float f = z * 2.7 - t * 15.0 + float(modo) * 2.0944;
		float H = radio * 7.5 * smoothstep(0.0, 0.14, w) * (0.80 + 0.20 * sin(z * 1.1 - t * 6.0)) * mix(1.0, 0.25, smoothstep(0.80, 1.0, w));
		o += vec3(sin(f), cos(f), 0.0) * H;
	}
	o += comba * 4.0 * w * (1.0 - w);
	VERTEX = o + c * R;
	nn = normalize(mat3(MODEL_MATRIX) * c);
	pp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float de = abs(dot(normalize(INV_VIEW_MATRIX[3].xyz - pp), normalize(nn)));
	float w = UV.y;
	float z = w * largo;
	float hay = smoothstep(avance + 0.004, avance - 0.02, w) * smoothstep(0.0, 0.02, w);
	vec3 c;
	float a;
	if (modo == 0) {
		float n = texture(ruido, vec2(UV.x * 2.0, z * 0.16 - t * 2.2)).g;
		float n2 = texture(ruido, vec2(UV.x * 3.0 + 0.4, z * 0.32 - t * 3.6)).b;
		vec3 ar = tono(z * 0.34 - t * 1.9 + UV.x);
		a = pow(de, 1.3) * (0.30 + 0.75 * n) + smoothstep(0.62, 0.95, n2) * de * 0.6;
		c = mix(ar, vec3(1.0), smoothstep(0.70, 1.0, n2) * 0.6);
		a *= 0.85;
	} else if (modo == 1) { a = pow(de, 0.8); c = vec3(1.0, 1.0, 0.98); }
	else {
		a = pow(de, 1.4) * (0.75 + 0.25 * sin(z * 9.0 - t * 40.0));
		c = mix(color, vec3(1.0), pow(de, 7.0) * 0.55);
	}
	a = clamp(a * hay * fuerza, 0.0, 1.0);
	ALBEDO = c * a;
	ALPHA = a * (modo == 0 ? 0.55 : 0.75);
}
