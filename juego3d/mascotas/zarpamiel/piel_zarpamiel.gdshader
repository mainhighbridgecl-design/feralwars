// El pelaje de Zarpamiel: negro abajo, blanco en el lomo, y la franja blanca se va llenando de miel encendida cuando se enoja.
// El modelo lo escribe herramientas/zarpamiel.py y el dibujo del pelo herramientas/zarpamiel_piel.py:
//   COLOR.a: 1 = pelo y escamas · 0.9 = mojado (ojos, boca, nariz) · 0.8 = marfil · 0.7 = tela, greda, madera · 0.6 = miel · menos de 0.55 = brilla
//   COLOR   en el pelo es solo la sombra; el color se pone acá
//   UV  = lugar en el dibujo del pelo (corre hacia +u) · en el ojo, el lugar dentro del iris
//   UV2 = (recorrido: 0 punta de la cola, 1 frente · de -1 a 1 distancia al borde de la franja, 1 a 2 mechón negro, 2 a 3 mechón blanco, 3 ojo, 4 garra, 5 miel, 6 cobra, 7 lo demás)
shader_type spatial;
render_mode cull_back;

uniform int calidad = 0;
uniform sampler2D pelo : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float furia : hint_range(0.0, 1.2) = 0.0;           // cuánto lleva llena la franja (0 a 1)
uniform float hierve : hint_range(0.0, 1.0) = 0.0;          // llena del todo: la miel hierve
uniform float erizo : hint_range(0.0, 1.6) = 0.0;           // el lomo parado
uniform float garra_luz : hint_range(0.0, 2.0) = 0.0;       // las garras encendidas
uniform float pupila : hint_range(0.1, 1.2) = 0.62;
uniform float ojo_luz : hint_range(0.0, 1.5) = 0.0;
uniform float tierra : hint_range(0.0, 1.0) = 0.0;          // sucio de cavar
uniform float untado : hint_range(0.0, 1.0) = 0.0;          // el hocico con miel
uniform vec3 golpe = vec3(0.0);
uniform float golpe_f : hint_range(0.0, 1.5) = 0.0;
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;

varying float arriba;
varying vec3 lugar;
varying vec3 suyo;
varying flat float duro;
varying vec3 hilo;                                          // hacia dónde corre el pelo, para el brillo de las hebras
varying float seda;

const vec3 MIEL0 = vec3(0.72, 0.185, 0.008);
const vec3 MIEL1 = vec3(1.0, 0.500, 0.055);

void vertex() {
	float g = UV2.y;
	if (g >= 1.0 && g < 2.98 && COLOR.a > 0.95) {
		float h = fract(g) / 0.9;
		float blanco = step(2.0, g);
		VERTEX += NORMAL * h * h * erizo * mix(0.016, 0.046, blanco);
		if (calidad < 2) { VERTEX += vec3(1.0, 0.25, 0.4) * sin(TIME * 2.1 + VERTEX.z * 7.0 + VERTEX.x * 5.0) * h * h * 0.0022; }
	}
	suyo = VERTEX;
	lugar = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	duro = COLOR.a > 0.95 ? 0.0 : (COLOR.a > 0.85 ? 0.3 : (COLOR.a > 0.75 ? 0.6 : 0.45));
}

void fragment() {
	float a = COLOR.a;
	float grupo = UV2.y;
	float L = UV2.x;
	vec3 c = COLOR.rgb;
	float borde = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	float cielo = smoothstep(-0.5, 0.9, arriba);
	METALLIC = 0.0;
	hilo = vec3(0.0);
	seda = 0.0;
	vec4 p = texture(pelo, UV * 2.0);
	float azar = p.g;
	if (a < 0.55) {                                             // los brillos del ojo
		ALBEDO = c * 0.35;
		ROUGHNESS = 0.5;
		EMISSION = c * (a / 0.4);
	} else if (a < 0.65) {                                      // miel: oscura al centro, encendida en los bordes
		float cal = clamp(furia, 0.0, 1.0);
		ALBEDO = c * mix(0.58, 0.35, cal);
		ROUGHNESS = 0.07;
		SPECULAR = 0.8;
		EMISSION = c * (0.66 + 0.30 * cal) + vec3(1.0, 0.62, 0.16) * pow(borde, 2.0) * 0.45;
	} else if (a < 0.75) {                                      // tela, greda vidriada, madera
		ALBEDO = c;
		ROUGHNESS = 0.70;
		SPECULAR = 0.22;
		EMISSION = c * mix(vec3(0.46, 0.41, 0.46), vec3(0.22, 0.21, 0.26), cielo) + vec3(0.52, 0.48, 0.80) * pow(borde, 3.5) * (calidad < 3 ? 0.08 : 0.0);
	} else if (a < 0.85) {                                      // garras y dientes
		ALBEDO = c;
		ROUGHNESS = 0.30;
		SPECULAR = 0.55;
		EMISSION = c * 0.56;
		if (grupo > 3.5 && grupo < 4.5) {
			float f = garra_luz * smoothstep(-0.10, 0.55, L);
			ALBEDO *= 1.0 - 0.75 * min(f, 1.0);
			EMISSION += mix(MIEL0, MIEL1, L) * f * 1.05 + vec3(1.0, 0.92, 0.70) * f * L * L * 0.55;
		}
	} else if (a < 0.95) {
		ALBEDO = c;
		ROUGHNESS = 0.13;
		SPECULAR = 0.6;
		EMISSION = c * 0.55;
		if (grupo > 2.5 && grupo < 3.5) {                           // el ojo
			float r = length(UV);
			float an = atan(UV.y, UV.x);
			float f = fwidth(r) + 0.004;
			float ri = 0.90;
			float pu = 0.60 * pupila;
			float ra = 0.5 + 0.5 * sin(an * 26.0 + 2.0 * sin(an * 7.0));
			vec3 iris = mix(vec3(0.46, 0.165, 0.010), vec3(1.0, 0.640, 0.110), clamp(0.55 - UV.y * 0.95, 0.0, 1.0));
			iris = mix(iris, vec3(1.0, 0.80, 0.30), (1.0 - smoothstep(pu, pu + 0.16, r)) * 0.45);
			iris *= 0.86 + 0.20 * ra * smoothstep(pu, pu + 0.2, r);
			iris = mix(iris, vec3(0.085, 0.022, 0.010), smoothstep(ri - 0.15, ri - 0.01, r));
			vec3 ojo = mix(iris, vec3(0.60, 0.53, 0.44), smoothstep(ri - f, ri + f, r));
			ojo = mix(vec3(0.006, 0.004, 0.006), ojo, smoothstep(pu - f, pu + f, r));
			float vivo = (1.0 - smoothstep(ri - 0.12, ri, r)) * smoothstep(pu - f, pu + f, r);
			ALBEDO = ojo * 0.62;
			EMISSION = ojo * 0.62 + mix(MIEL1, vec3(1.0, 0.86, 0.45), 0.4) * vivo * ojo_luz * 0.95;
			ROUGHNESS = 0.06;
		}
	} else if (grupo > 5.5) {                                   // las escamas de Bufanda
		float e = p.a;
		vec3 col = c * mix(1.0, 0.62 + 0.50 * e, 0.85);
		ALBEDO = col;
		ROUGHNESS = 0.36;
		SPECULAR = 0.45;
		EMISSION = col * mix(vec3(0.46, 0.38, 0.42), vec3(0.20, 0.18, 0.21), cielo) + vec3(1.0, 0.62, 0.50) * pow(borde, 3.0) * 0.12;
	} else {                                                    // el pelo
		float sombra = clamp(c.r / 0.448, 0.0, 1.25);
		float m = grupo;
		float h = 0.0;
		if (grupo >= 1.0) { h = clamp(fract(grupo) / 0.9, 0.0, 1.0); m = grupo < 2.0 ? -1.0 : 1.0; }
		if (h > 0.30 && calidad < 3) {                              // la punta de cada mechón termina en hebras de distinto largo
			float corta = mix(0.80, 0.56 + 0.38 * azar, clamp(0.0030 / max(fwidth(UV.y) * 2.0, 0.00001), 0.0, 1.0));
			if (h > corta) { discard; }
		}
		float hebra = p.r;
		float fino = clamp(0.0030 / max(fwidth(UV.y) * 2.0, 0.00001), 0.0, 1.0);          // de lejos las hebras se funden: si no, chispean
		hebra = mix(0.47, hebra, 0.35 + 0.65 * fino);
		float blanco = grupo >= 1.0 ? step(0.0, m) : smoothstep(-0.010, 0.010, m + (azar - 0.5) * 0.050 * fino);
		float luces = hebra * 0.75 + p.b * 0.25;
		vec3 neg = mix(vec3(0.0420, 0.0340, 0.0460), vec3(0.2050, 0.1600, 0.1760), luces * luces);
		vec3 bla = mix(vec3(0.270, 0.232, 0.222), vec3(0.660, 0.620, 0.550), smoothstep(0.05, 0.80, luces));
		bla *= 1.0 - 0.20 * exp(-suyo.x * suyo.x / 0.012) * (1.0 - h * 0.6);          // el centro del lomo, más plateado que el borde
		vec3 col = mix(neg, bla, blanco) * sombra * (grupo >= 1.0 ? mix(0.70, 1.14, h) : 1.0);
		vec3 luz = vec3(0.0);
		if (furia > 0.002) {                                        // la miel sube por la franja, hebra por hebra
			float fr = furia * 1.13 - 0.06;
			float orden = L + (azar - 0.5) * 0.060 - h * 0.030;
			float lleno = smoothstep(0.0, 0.030, fr - orden) * blanco;
			float filo = exp(-abs(fr - orden) * 34.0) * blanco * (1.0 - smoothstep(1.0, 1.06, furia));
			float ola = 0.5 + 0.5 * sin(L * 24.0 - TIME * (3.0 + 5.0 * hierve) + azar * 2.5);
			vec3 miel = mix(MIEL0, MIEL1, clamp(hebra * 0.85 + h * 0.35, 0.0, 1.0));
			col = mix(col, miel * 0.34 * sombra, lleno);
			luz = miel * lleno * sombra * (0.52 + 0.16 * ola + hierve * (0.10 + 0.30 * ola)) + vec3(1.0, 0.66, 0.22) * filo * 0.85;
			luz += vec3(1.0, 0.62, 0.20) * h * h * lleno * hierve * (0.16 + 0.26 * ola);
			luz += MIEL0 * (1.0 - blanco) * hierve * pow(borde, 2.0) * 0.55 * hebra;
		}
		if (untado > 0.001 && L > 0.99 && grupo < 0.0) {            // la cara llena de miel
			float u = smoothstep(0.0, 0.03, untado * 0.150 - UV.x + (azar - 0.5) * 0.11 + (p.b - 0.5) * 0.06);
			col = mix(col, vec3(0.50, 0.235, 0.018), u);
			luz += vec3(1.0, 0.58, 0.085) * u * 0.42;
			hebra = mix(hebra, 0.9, u);
		}
		ALBEDO = col;
		ROUGHNESS = mix(0.62, 0.74, blanco);
		SPECULAR = 0.12;
		float pelusa = pow(borde, 2.2) * (0.25 + 0.95 * hebra);
		EMISSION = col * mix(mix(vec3(1.05, 0.92, 1.12), vec3(0.62, 0.54, 0.60), blanco), mix(vec3(0.62, 0.58, 0.72), vec3(0.24, 0.23, 0.27), blanco), cielo) + luz;
		if (calidad < 3) { EMISSION += mix(vec3(0.190, 0.172, 0.245), vec3(0.26, 0.24, 0.25), blanco) * pelusa; }
		if (calidad < 2) {
			vec3 corre = abs(L - 0.5) < 0.002 ? vec3(0.0, -1.0, 0.12) : vec3(0.0, -0.30, -1.0);          // en las patas cae, en el resto va hacia atrás
			vec3 t = (VIEW_MATRIX * MODEL_MATRIX * vec4(corre, 0.0)).xyz;
			vec3 nn = normalize(NORMAL);
			hilo = normalize(t - nn * dot(t, nn) + vec3(0.00001)) + nn * (hebra - 0.42) * 0.55;
			seda = mix(0.076, 0.085, blanco) * (0.30 + 0.95 * hebra) * sombra;
		}
	}
	if (tierra > 0.001 && a > 0.65) {                           // tierra pegada
		float t = smoothstep(1.02 - tierra, 1.30 - tierra, p.b * 0.55 + azar * 0.30 + 0.28 * cielo);
		vec3 tz = mix(vec3(0.085, 0.045, 0.022), vec3(0.200, 0.120, 0.064), p.r);
		ALBEDO = mix(ALBEDO, tz, t);
		EMISSION = mix(EMISSION, tz * 0.35, t);
		ROUGHNESS = mix(ROUGHNESS, 0.95, t);
	}
	if (golpe_f > 0.001) { float d = distance(lugar, golpe) / 0.30; EMISSION += vec3(1.0, 0.95, 0.9) * golpe_f * exp(-d * d) * 0.8; }
	if (brillo_extra > 0.001) { EMISSION += mix(c, vec3(1.0, 0.95, 0.90), 0.5) * brillo_extra * 0.5; }
	if (flash_blanco > 0.001) { ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.45); EMISSION += vec3(1.0, 0.93, 0.86) * flash_blanco * 0.36; }
	if (disuelve > 0.001) {
		float azar2 = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
		if (azar2 < disuelve) { discard; }
	}
}

// La luz llega a cero sola en el borde de la sombra; en el pelo una parte se mete y no hace caso de la sombra, y cada hebra tiene su brillo.
void light() {
	float nl = dot(NORMAL, LIGHT);
	float blanda = 0.76 * max(nl + 0.06, 0.0) * smoothstep(-0.16, 0.45, nl);
	float seca = 0.72 * max(nl, 0.0) * smoothstep(-0.02, 0.26, nl);
	float entra = 0.16 * exp(-pow((nl - 0.12) / 0.30, 2.0)) * (1.0 - 0.72 * duro);
	float pasa = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, 0.75) : ATTENUATION;
	DIFFUSE_LIGHT += (vec3(mix(blanda, seca, duro) * ATTENUATION) + vec3(0.95, 0.86, 0.92) * entra * pasa) * LIGHT_COLOR / PI;
	vec3 h = normalize(VIEW + LIGHT);
	if (seda > 0.001) {
		float th = dot(normalize(hilo), h);
		float s = sqrt(max(0.0, 1.0 - th * th));
		SPECULAR_LIGHT += vec3(1.0, 0.95, 0.90) * (pow(s, 26.0) * 0.45 + pow(s, 110.0)) * seda * smoothstep(-0.15, 0.45, nl) * LIGHT_COLOR * ATTENUATION;
	} else if (nl > 0.0) {
		float nv = max(dot(NORMAL, VIEW), 0.001);
		float a = ROUGHNESS * ROUGHNESS;
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float q = nh * nh * (a * a - 1.0) + 1.0;
		float brillo = a * a / (PI * q * q) * 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 0.001);
		SPECULAR_LIGHT += vec3(ROUGHNESS < 0.2 ? 0.058 : 0.028) * brillo * nl * smoothstep(0.0, 0.25, nl) * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
	}
}
