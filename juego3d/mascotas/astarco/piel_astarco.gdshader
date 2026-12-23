// La piel de Astarco y de Saeta: pelaje canela con pintas, crema por abajo, astas de madera por donde sube la savia, copihues y plumas.
// El modelo lo escribe herramientas/astarco.py; el dibujo del pelo es el mismo de Zarpamiel:
//   COLOR.a: 1 = pelo y plumas · 0.9 = mojado (ojos, boca, nariz) · 0.8 = pezuña, pico, dientes · 0.7 = madera, hojas, cuero · 0.6 = flor y cuerda · menos de 0.55 = brilla
//   COLOR   en el pelo: r = la sombra, 1 - g/r = cuánto chocolate, 1 - b/r = si puede llevar pintas; en lo demás, el color
//   UV      lugar en el dibujo del pelo · en el ojo, el lugar dentro del iris
//   UV2     (madera, cuerda y flor: recorrido, de la base a la punta · ojo: 0 el de él, 1 el de ella,
//            -1 a 1 distancia al borde de lo crema · 1 a 2 mechón canela, 2 a 3 mechón crema, 3 ojo, 4 madera, 5 cuerda, 6 flor, 7 lo demás, 8 a 9 plumas)
shader_type spatial;
render_mode cull_back;

uniform int calidad = 0;
uniform sampler2D pelo : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float savia : hint_range(0.0, 1.2) = 0.0;           // hasta dónde sube la luz por las astas (0 a 1): apunta
uniform float savia_f : hint_range(0.0, 2.0) = 0.0;         // y con cuánta fuerza
uniform float cuerda_luz : hint_range(0.0, 2.0) = 0.25;
uniform float flor_luz : hint_range(0.0, 1.5) = 0.0;        // los copihues encendidos: los ocho abiertos
uniform float pupila : hint_range(0.1, 1.2) = 0.70;
uniform float ojo_luz : hint_range(0.0, 1.5) = 0.0;
uniform float erizo : hint_range(0.0, 1.6) = 0.0;
uniform vec3 golpe = vec3(0.0);
uniform float golpe_f : hint_range(0.0, 1.5) = 0.0;
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;

varying float arriba;
varying vec3 lugar;
varying flat float duro;
varying vec3 hilo;
varying float seda;

const vec3 CAN0 = vec3(0.205, 0.074, 0.0260);
const vec3 CAN1 = vec3(0.590, 0.275, 0.1080);
const vec3 CHO0 = vec3(0.042, 0.0165, 0.0110);
const vec3 CHO1 = vec3(0.165, 0.0720, 0.0400);
const vec3 CRE0 = vec3(0.400, 0.290, 0.190);
const vec3 CRE1 = vec3(0.790, 0.670, 0.500);
const vec3 SAVIA = vec3(1.0, 0.640, 0.130);

void vertex() {
	float g = UV2.y;
	if (g >= 1.0 && g < 2.98 && COLOR.a > 0.95) {
		float h = fract(g) / 0.9;
		VERTEX += NORMAL * h * h * erizo * 0.024;
		if (calidad < 2) { VERTEX += vec3(1.0, 0.25, 0.4) * sin(TIME * 1.8 + VERTEX.z * 7.0 + VERTEX.x * 5.0) * h * h * 0.0022; }
	}
	if (g > 5.5 && g < 6.5 && calidad < 2) { VERTEX.xz += vec2(sin(TIME * 1.7 + VERTEX.x * 9.0), cos(TIME * 1.3 + VERTEX.z * 9.0)) * UV2.x * 0.0018; }
	lugar = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	duro = COLOR.a > 0.95 ? 0.0 : (COLOR.a > 0.85 ? 0.3 : (COLOR.a > 0.75 ? 0.6 : 0.45));
}

float azar2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

// Las pintas: filas ordenadas a los dos lados del lomo, cada una un poco corrida. p: x = a lo largo, y = desde el lomo, en bloques.
float pintas(vec2 p, float fino) {
	vec2 q = vec2(p.x / 0.082, abs(p.y) / 0.056 - 0.30);
	float fila = floor(q.y);
	q.x += 0.5 * mod(fila, 2.0) + 7.0 * step(0.0, p.y);
	vec2 id = vec2(floor(q.x), fila + 11.0 * step(0.0, p.y));
	vec2 c = fract(q) - 0.5 - (vec2(azar2(id), azar2(id + 3.7)) - 0.5) * 0.34;
	c *= vec2(0.082, 0.056);
	float r = mix(0.0115, 0.0205, azar2(id + 9.1)) * step(0.14, azar2(id + 5.3)) * step(0.0, q.y);
	return 1.0 - smoothstep(r - 0.0035 - fino, r + 0.0035 + fino, length(c * vec2(0.80, 1.0)));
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
	} else if (a < 0.65) {                                      // copihue y cuerda: la luz los traspasa
		if (grupo > 5.5) {
			// seis pétalos: raya oscura donde se juntan, nervios a lo largo y, adentro, las pintitas claras del copihue
			float junta = 1.0 - smoothstep(0.0, 0.16, UV.x);
			float veta = (0.93 + 0.09 * sin(UV.x * 21.0)) * (1.0 - 0.34 * junta * smoothstep(0.10, 0.5, L));
			vec2 pq = vec2(UV.x * 5.0, L * 9.0);
			float pinta = (1.0 - smoothstep(0.10, 0.20, length(fract(pq) - 0.5))) * step(0.45, azar2(floor(pq))) * UV.y;
			c = mix(c * veta, vec3(1.0, 0.86, 0.62), pinta * 0.55);
			ALBEDO = c * 0.55;
			ROUGHNESS = 0.30;
			SPECULAR = 0.5;
			EMISSION = c * (0.40 + 0.35 * L) + c * pow(borde, 1.6) * 0.30 + mix(c, vec3(1.0, 0.55, 0.22), 0.45) * flor_luz * (0.45 + 0.75 * (1.0 - L));
		} else {
			float corre = exp(-pow((fract(TIME * 0.9) * 1.6 - 0.3 - L) / 0.12, 2.0));
			ALBEDO = c * 0.30;
			ROUGHNESS = 0.35;
			EMISSION = c * (0.42 + 0.55 * cuerda_luz) + SAVIA * cuerda_luz * (0.55 + 0.75 * L + 0.40 * corre);
		}
	} else if (a < 0.75) {                                      // madera, musgo, hojas, cuero
		ALBEDO = c;
		ROUGHNESS = 0.72;
		SPECULAR = 0.22;
		if (grupo > 3.5 && grupo < 4.5) {
			vec4 q = texture(pelo, vec2(UV.x * 1.1, UV.y * 5.0));
			ALBEDO = c * mix(0.66, 1.22, q.r * 0.7 + q.b * 0.3);
		}
		EMISSION = ALBEDO * mix(vec3(0.50, 0.44, 0.46), vec3(0.24, 0.23, 0.25), cielo) + vec3(0.62, 0.66, 0.56) * pow(borde, 3.5) * (calidad < 3 ? 0.07 : 0.0);
		if (grupo > 3.5 && grupo < 4.5 && savia_f > 0.001) {      // la savia: sube por las vetas de la madera
			vec4 q = texture(pelo, vec2(UV.x * 0.9, UV.y * 7.0));
			float sube = smoothstep(savia + 0.02, savia - 0.10, L + (q.g - 0.5) * 0.10);
			float punta = exp(-pow((L - savia) / 0.07, 2.0));
			float v = smoothstep(0.42, 0.75, q.r) * sube + punta * 0.9;
			ALBEDO *= 1.0 - 0.6 * clamp(v * savia_f, 0.0, 1.0);
			EMISSION += SAVIA * v * savia_f * 0.95 + SAVIA * sube * savia_f * 0.16;
		}
	} else if (a < 0.85) {
		ALBEDO = c;
		ROUGHNESS = 0.30;
		SPECULAR = 0.55;
		EMISSION = c * 0.52;
	} else if (a < 0.95) {
		ALBEDO = c;
		ROUGHNESS = 0.13;
		SPECULAR = 0.6;
		EMISSION = c * 0.55;
		if (grupo > 2.5 && grupo < 3.5) {                           // los ojos: verdes los de él, amarillos los de ella
			float r = length(UV);
			float an = atan(UV.y, UV.x);
			float f = fwidth(r) + 0.004;
			float ella = step(0.5, L);
			float ri = mix(0.92, 0.86, ella);
			float pu = 0.60 * mix(pupila, 0.42 + 0.30 * pupila, ella);
			float rr = mix(length(UV * vec2(0.90, 1.0)), r, ella);
			float ra = 0.5 + 0.5 * sin(an * 26.0 + 2.0 * sin(an * 7.0));
			vec3 iris = mix(mix(vec3(0.010, 0.145, 0.085), vec3(0.160, 0.720, 0.330), clamp(0.55 - UV.y * 0.95, 0.0, 1.0)), mix(vec3(0.80, 0.34, 0.02), vec3(1.0, 0.76, 0.12), clamp(0.55 - UV.y, 0.0, 1.0)), ella);
			iris = mix(iris, mix(vec3(0.62, 0.95, 0.42), vec3(1.0, 0.92, 0.42), ella), (1.0 - smoothstep(pu, pu + 0.16, rr)) * 0.45);
			iris *= 0.86 + 0.20 * ra * smoothstep(pu, pu + 0.2, rr);
			iris = mix(iris, mix(vec3(0.006, 0.040, 0.034), vec3(0.10, 0.03, 0.01), ella), smoothstep(ri - 0.17, ri - 0.01, r));
			vec3 ojo = mix(iris, mix(vec3(0.090, 0.050, 0.040), vec3(0.62, 0.55, 0.47), ella), smoothstep(ri - f, ri + f, r));
			ojo = mix(vec3(0.006, 0.005, 0.008), ojo, smoothstep(pu - f, pu + f, rr));
			float vivo = (1.0 - smoothstep(ri - 0.12, ri, r)) * smoothstep(pu - f, pu + f, rr);
			ALBEDO = ojo * 0.62;
			EMISSION = ojo * 0.62 + mix(vec3(0.45, 1.0, 0.45), SAVIA, 0.55) * vivo * ojo_luz * 0.9 * (0.3 + ojo);
			ROUGHNESS = 0.06;
		}
	} else if (grupo > 7.5) {                                   // las plumas de Saeta: barbas en diagonal y un velo celeste en la sombra
		float h = clamp((grupo - 8.0) / 0.9, 0.0, 1.0);
		float fino = clamp(0.0040 / max(fwidth(UV.x) * 2.0, 0.00001), 0.0, 1.0);
		bool liso = L > 0.25 && L < 1.5;
		float barba = liso ? mix(0.5, texture(pelo, vec2(UV.x * 1.6, UV.y * 2.2)).b, 0.6) : mix(0.5, texture(pelo, vec2(UV.y * 1.3, UV.x * 4.0)).r, 0.25 + 0.75 * fino);
		vec3 col = c * mix(0.88, 1.09, barba) * (liso ? 1.0 : mix(0.90, 1.05, h));
		ALBEDO = col;
		ROUGHNESS = 0.62;
		SPECULAR = 0.18;
		EMISSION = col * mix(vec3(0.36, 0.42, 0.56), vec3(0.18, 0.20, 0.25), cielo) + vec3(0.62, 0.70, 0.85) * pow(borde, 2.6) * (calidad < 3 ? 0.10 : 0.0);
		if (L > 1.5) { EMISSION += SAVIA * savia_f * (0.18 + 0.5 * h); }      // la flecha en la cuerda se carga con él
	} else {                                                    // el pelo
		float sombra = clamp(c.r / 0.448, 0.0, 1.25);
		float osc = clamp(1.0 - c.g / max(c.r, 0.001), 0.0, 1.0);
		float man = clamp(1.0 - c.b / max(c.r, 0.001), 0.0, 1.0);
		float m = grupo;
		float h = 0.0;
		if (grupo >= 1.0) { h = clamp(fract(grupo) / 0.9, 0.0, 1.0); m = grupo < 2.0 ? -1.0 : 1.0; }
		float fino = clamp(0.0030 / max(fwidth(UV.y) * 2.0, 0.00001), 0.0, 1.0);
		if (h > 0.30 && calidad < 3) {                              // la punta de cada mechón termina en hebras de distinto largo
			float corta = mix(0.80, 0.56 + 0.38 * azar, fino);
			if (h > corta) { discard; }
		}
		float hebra = mix(0.47, p.r, 0.35 + 0.65 * fino);
		float claro = grupo >= 1.0 ? step(0.0, m) : smoothstep(-0.012, 0.012, m + (azar - 0.5) * 0.050 * fino);
		float luces = hebra * 0.72 + p.b * 0.28;
		vec3 col = mix(CAN0, CAN1, smoothstep(0.05, 0.90, luces));
		col = mix(col, mix(CHO0, CHO1, luces * luces), smoothstep(0.15, 0.85, osc + (azar - 0.5) * 0.45 * fino));
		vec3 cre = mix(CRE0, CRE1, smoothstep(0.05, 0.80, luces));
		if (man > 0.02 && grupo < 1.0) {
			float pi = pintas(vec2(UV.x + (azar - 0.5) * 0.010 * fino, UV.y - 0.50 + (p.b - 0.5) * 0.004), fwidth(UV.y) * 0.5);
			col = mix(col, cre * 1.04, pi * smoothstep(0.35, 0.65, man));
		}
		col = mix(col, cre, claro) * sombra * (grupo >= 1.0 ? mix(0.74, 1.12, h) : 1.0);
		ALBEDO = col;
		ROUGHNESS = 0.68;
		SPECULAR = 0.12;
		float pelusa = pow(borde, 2.2) * (0.25 + 0.95 * hebra);
		EMISSION = col * mix(vec3(0.66, 0.56, 0.62), vec3(0.27, 0.25, 0.28), cielo);
		if (calidad < 3) { EMISSION += mix(vec3(0.200, 0.140, 0.120), vec3(0.24, 0.22, 0.22), claro) * pelusa; }
		if (calidad < 2) {
			vec3 t = (VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, -0.45, -1.0, 0.0)).xyz;
			vec3 nn = normalize(NORMAL);
			hilo = normalize(t - nn * dot(t, nn) + vec3(0.00001)) + nn * (hebra - 0.42) * 0.55;
			seda = 0.062 * (0.30 + 0.95 * hebra) * sombra;
		}
	}
	if (golpe_f > 0.001) { float d = distance(lugar, golpe) / 0.30; EMISSION += vec3(1.0, 0.95, 0.9) * golpe_f * exp(-d * d) * 0.8; }
	if (brillo_extra > 0.001) { EMISSION += mix(c, vec3(1.0, 0.95, 0.90), 0.5) * brillo_extra * 0.5; }
	if (flash_blanco > 0.001) { ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.45); EMISSION += vec3(1.0, 0.93, 0.86) * flash_blanco * 0.36; }
	if (disuelve > 0.001) {
		float azar3 = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
		if (azar3 < disuelve) { discard; }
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
		SPECULAR_LIGHT += mix(vec3(1.0, 0.93, 0.84), ALBEDO * 2.6, 0.62) * (pow(s, 26.0) * 0.45 + pow(s, 110.0)) * seda * smoothstep(-0.15, 0.45, nl) * LIGHT_COLOR * ATTENUATION;
	} else if (nl > 0.0) {
		float nv = max(dot(NORMAL, VIEW), 0.001);
		float a = ROUGHNESS * ROUGHNESS;
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float q = nh * nh * (a * a - 1.0) + 1.0;
		float brillo = a * a / (PI * q * q) * 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 0.001);
		SPECULAR_LIGHT += vec3(ROUGHNESS < 0.2 ? 0.058 : 0.028) * brillo * nl * smoothstep(0.0, 0.25, nl) * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
	}
}
