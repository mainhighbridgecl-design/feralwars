// Las piedras de los efectos: las mismas losas de su lomo, almenas que brotan, placas de suelo y cascotes. Reciben la luz del juego.
// Todo el movimiento sale de t (segundos desde que nació); por instancia solo va INSTANCE_CUSTOM:
//   modo 0 salta: (velocidad en el mundo, azar) · modo 1 se traba en su lugar: (cuándo entra, cuándo se va, azar, brillo)
//   modo 2 brota del suelo: (cuándo sale, cuánto se queda, cuánto se hunde, azar) · modo 3 no se mueve sola
// COLOR.a: 0.8 = oro, 0.7 = piedra · UV.y: cuánto se enciende
shader_type spatial;
render_mode cull_back;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform float gravedad = 11.0;
uniform float piso = 0.0;                                   // altura del suelo, en el mundo
uniform vec3 oro_vivo : source_color = vec3(1.0, 0.70, 0.20);
uniform vec3 tinte : source_color = vec3(1.0);
uniform float oro = 0.0;
uniform vec3 golpe = vec3(0.0);
uniform float golpe_f = 0.0;
varying float brilla;
varying float arriba;
varying vec3 lugar;

mat3 gira(vec3 e, float a) {
	float c = cos(a), s = sin(a), q = 1.0 - c;
	return mat3(vec3(c + e.x * e.x * q, e.x * e.y * q + e.z * s, e.x * e.z * q - e.y * s), vec3(e.x * e.y * q - e.z * s, c + e.y * e.y * q, e.y * e.z * q + e.x * s), vec3(e.x * e.z * q + e.y * s, e.y * e.z * q - e.x * s, c + e.z * e.z * q));
}
float llega(float u) { float y = u - 1.0; return 1.0 + 2.6 * y * y * y + 1.6 * y * y; }      // se pasa un poco y vuelve

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	vec3 v = VERTEX;
	vec3 mueve = vec3(0.0);
	brilla = oro;
	if (modo == 0) {
		float z = fract(k.w * 7.31);
		vec3 e = normalize(vec3(z - 0.5, k.w - 0.4, fract(k.w * 3.7) - 0.5) + 0.001);
		float y0 = MODEL_MATRIX[3].y - piso;
		float t1 = (k.y + sqrt(k.y * k.y + 2.0 * gravedad * max(y0, 0.0))) / gravedad;      // cuándo toca el suelo
		float u = max(t - t1, 0.0);
		float vb = 0.34 * (gravedad * t1 - k.y);
		float ho = min(t, t1) + 0.40 * u * exp(-u * 2.0);
		float y = t < t1 ? k.y * t - 0.5 * gravedad * t * t : -y0 + max(0.0, vb * u - 0.5 * gravedad * u * u);
		mueve = vec3(k.x * ho, y, k.z * ho);
		mat3 g = gira(e, (4.0 + 9.0 * z) * (min(t, t1) + 0.25 * u));
		v = g * v * (1.0 - smoothstep(vida * 0.62, vida, t + 0.12 * vida * z));
		NORMAL = g * NORMAL;
	} else if (modo == 1) {
		float u = clamp((t - k.x) / 0.17, 0.0, 1.0);
		float e = llega(u);
		float w = clamp((t - k.y) / 0.24, 0.0, 1.0);
		mat3 g = gira(normalize(vec3(k.z - 0.5, 0.35, 0.6 - k.z)), (1.0 - e) * 2.2 + w * w * (k.z - 0.5) * 3.0);
		v = g * v * mix(0.25, 1.0, e) * step(k.x, t) * (1.0 - w * w);
		NORMAL = g * NORMAL;
		vec3 af = normalize(MODEL_MATRIX[2].xyz);
		mueve = af * (-0.42 * (1.0 - e) + 0.26 * w) + vec3(0.0, -0.55 * (1.0 - e) - 0.10 * w * w, 0.0) + af * 0.012 * sin(TIME * 5.0 + k.z * 20.0) * u;
		brilla = max(oro, (1.25 * exp(-max(t - k.x - 0.14, 0.0) * 7.0) * step(k.x + 0.10, t) + k.w) * (1.0 - w));
	} else if (modo == 2) {
		float u = clamp((t - k.x) / 0.15, 0.0, 1.0);
		float w = smoothstep(0.0, 0.26, t - k.x - k.y);
		mueve = vec3(0.0, -k.z * (1.0 - llega(u)) - k.z * 1.05 * w * w, 0.0);
		v *= step(k.x, t);
		brilla = max(oro, 1.2 * exp(-max(t - k.x - 0.12, 0.0) * 5.0) * step(k.x, t));
	}
	vec3 m = (MODEL_MATRIX * vec4(v, 1.0)).xyz + mueve;
	lugar = m;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(m, 1.0)).xyz;
}

void fragment() {
	bool metal = COLOR.a > 0.75;
	vec3 c = COLOR.rgb * (metal ? vec3(1.0) : tinte);
	float cielo = smoothstep(-0.5, 0.9, arriba);
	ALBEDO = c;
	ROUGHNESS = metal ? 0.33 : 0.78;
	METALLIC = metal ? 0.55 : 0.0;
	SPECULAR = metal ? 0.6 : 0.22;
	EMISSION = metal ? c * (0.46 + 0.40 * smoothstep(0.75, 1.0, UV.y)) : c * mix(vec3(0.42, 0.35, 0.46), vec3(0.20, 0.20, 0.24), cielo);
	float d = distance(lugar, golpe) / 0.42;
	float f = (brilla + golpe_f * exp(-d * d)) * UV.y;
	float lleno = clamp(f * 1.2, 0.0, 0.94);                // lo encendido casi no lleva color propio: si no, el sol lo quema en blanco
	ALBEDO = mix(ALBEDO, oro_vivo * 0.10, lleno);
	METALLIC *= 1.0 - lleno;
	EMISSION = mix(EMISSION, oro_vivo * (0.86 + 0.26 * clamp(f, 0.0, 1.4)), lleno) + vec3(0.34, 0.32, 0.22) * smoothstep(0.85, 1.6, f);
	if (golpe_f > 0.01) { EMISSION += vec3(1.0, 0.86, 0.55) * golpe_f * exp(-d * d) * 0.30; }
}
