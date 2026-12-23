// Las cosas de verdad que sueltan: la flecha de pluma, las que caen del cielo y las matas que brotan. Reciben la luz del juego.
// modo 0 = la mueve su nodo · 1 = lluvia, INSTANCE_CUSTOM = (cuándo cae, desde cuántos largos más arriba, azar, cuánto se queda clavada)
// 2 = brota, (cuándo, cuánto dura, azar, 0) · COLOR.a: 0.9 pluma, 0.8 oro, 0.7 hojas, 0.6 flor · UV.x: 0 en la cola o el pie, 1 en la punta
shader_type spatial;
render_mode cull_disabled, shadows_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 1.0;
uniform float cae = 0.20;
uniform float brillo = 0.0;
uniform vec3 luz_c : source_color = vec3(1.0, 0.80, 0.34);
varying float arriba;
varying float enc;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	vec3 v = VERTEX;
	enc = brillo;
	if (modo == 1) {
		float s = t - k.x;
		float u = clamp(s / cae, 0.0, 1.0);
		float q = max(s - cae, 0.0);
		float a = 0.30 * exp(-q * 8.0) * sin(q * 46.0);
		v = vec3(v.x, v.y * cos(a) - v.z * sin(a), v.y * sin(a) + v.z * cos(a));
		v.z -= k.y * (1.0 - u);
		v *= step(0.0, s) * (1.0 - smoothstep(k.w, k.w + 0.28, q));
		enc = brillo + 0.9 * (1.0 - step(1.0, u)) + 1.3 * exp(-q * 7.0);
	} else if (modo == 2) {
		float s = t - k.x;
		float x = clamp(s / 0.40, 0.0, 1.0) - 1.0;
		float w = smoothstep(0.0, 0.34, s - k.y);
		v *= (1.0 + 2.9 * x * x * x + 1.9 * x * x) * (1.0 - w) * step(0.0, s);
		v.xz += vec2(sin(TIME * 2.2 + k.z * 20.0), cos(TIME * 1.8 + k.z * 33.0)) * 0.06 * v.y * v.y;
		enc = brillo + 1.1 * exp(-max(s - 0.10, 0.0) * 4.0);
	}
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	VERTEX = v;
}
void fragment() {
	vec3 c = COLOR.rgb;
	float cielo = smoothstep(-0.5, 0.9, arriba);
	bool oro = COLOR.a > 0.75 && COLOR.a < 0.85;
	bool flor = COLOR.a < 0.65;
	ALBEDO = c;
	ROUGHNESS = oro ? 0.30 : 0.62;
	SPECULAR = oro ? 0.6 : 0.2;
	EMISSION = c * mix(vec3(0.44, 0.46, 0.56), vec3(0.24, 0.25, 0.30), cielo) + (flor ? c * 0.34 : vec3(0.0)) + (oro ? c * 0.35 : vec3(0.0)) + luz_c * enc * (0.14 + 0.16 * UV.x);
}
