// La piel de Cromante: cambia de color como un camaleón, celda por celda, y el cambio corre por el cuerpo.
// El modelo lo escribe herramientas/cromante.py y los dibujos herramientas/cromante_piel.py:
//   COLOR.a: 1 = piel · 0.9 = mojado (ojos, boca) · 0.8 = oro · 0.7 = tela y cuero · 0.6 = cristal · menos de 0.55 = brilla
//   UV  = lugar en el dibujo de la piel (un bloque del mundo = un cuadro entero)
//   UV2 = (recorrido: 0 en la punta de la cola, 1 en la nariz · grupo: 0 piel, 1 lo que lleva el color fuerte, 3 iris, 4 5 6 gemas, 7 estrellas, 8 luz de Chispa, 9 prisma, 10 alas)
// Cada color es una fila de datos que pone cromante.gd (COLORES): fondo, dibujo, punta y panza, y cuánto lleva de cada dibujo.
shader_type spatial;
render_mode cull_back;

uniform int calidad = 0;
uniform sampler2D dibujos : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D celdas : filter_nearest, repeat_enable;
uniform sampler2D celdas_suaves : filter_linear_mipmap, repeat_enable;
// [0] el color de antes, [1] el nuevo
uniform vec3 fondo[2];
uniform vec3 dibujo[2];
uniform vec3 punta[2];
uniform vec3 panza[2];
uniform vec4 lleva[2];                                      // cuánto de llamas, escarcha y rayas, y cuánta luz propia
uniform vec4 modo[2];                                       // ópalo, arcoíris, mate (desmayado), fuerza del dibujo
uniform float cambia : hint_range(0.0, 1.0) = 1.0;          // 0 todo de antes, 1 todo nuevo
uniform float sentido = 1.0;                                // de dónde nace: 1 la cola, -1 la boca, 2 escurre de arriba abajo, 0 por todos lados
uniform float brasa : hint_range(0.0, 2.0) = 0.0;           // cuánto se enciende todo (al cargar un hechizo)
uniform vec3 filo : source_color = vec3(1.0);               // la luz del borde que avanza
uniform vec3 gemas = vec3(0.0);                             // fuego, hielo, rayo
uniform float luci : hint_range(0.0, 2.0) = 1.0;            // Chispa
uniform float prisma_luz : hint_range(0.0, 2.0) = 0.25;
uniform vec4 prisma_color : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float camufla : hint_range(0.0, 1.0) = 0.0;         // se van apagando celdas hasta que no queda casi nada
uniform float bolsa : hint_range(0.0, 2.0) = 0.0;           // la garganta encendida por dentro
uniform vec3 golpe = vec3(0.0);
uniform float golpe_f : hint_range(0.0, 1.5) = 0.0;
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;

varying float arriba;
varying vec3 lugar;
varying vec3 suyo;                                          // en el espacio de la mascota
varying flat float duro;

vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }          // arcoíris blando

void vertex() {
	if (UV2.y > 9.5 && calidad < 3) { VERTEX += NORMAL * sin(TIME * 70.0) * 0.001; }
	suyo = VERTEX;
	lugar = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	duro = COLOR.a > 0.95 ? 0.0 : (COLOR.a > 0.85 ? 0.3 : (COLOR.a > 0.75 ? 1.0 : 0.45));
}

// Un color entero: devuelve el pigmento y deja en luz lo que brilla solo.
vec3 pigmento(int i, vec4 d, vec3 perla, float sombra, float pan, float fuerte, float L, vec4 az, float borde, out vec3 luz) {
	vec4 q = lleva[i];
	float dib = max(max(d.r * q.r, d.g * q.g), d.b * q.b);
	vec3 col = mix(fondo[i], panza[i], pan);
	float k = dib * modo[i].w * (1.0 - 0.45 * pan);
	col = mix(col, dibujo[i], smoothstep(mix(0.10, 0.02, q.g), mix(0.55, 0.42, q.g), k) * mix(1.0, 0.72, q.g));
	col = mix(col, punta[i], smoothstep(mix(0.72, 0.42, q.g), mix(0.98, 0.70, q.g), k));
	col = mix(col, mix(dibujo[i], punta[i], 0.72), fuerte * step(0.001, 1.0 - modo[i].x));
	col *= 0.90 + 0.20 * az.r;                                  // cada celda, un pelo distinta
	float late = 0.72 + 0.28 * sin(TIME * (2.2 + 3.0 * q.r + 9.0 * q.b) + az.b * 6.283 + L * 7.0);
	luz = mix(punta[i], dibujo[i], 0.35) * (smoothstep(0.55, 1.0, k) + fuerte * 0.80) * late * q.a;
	luz += fondo[i] * q.a * 0.10;
	if (q.b > 0.01) {                                           // el rayo: un pulso que corre por las rayas
		float x = fract(L * 2.3 - TIME * 1.35 + az.r * 0.10) - 0.5;
		luz += punta[i] * exp(-x * x * 60.0) * (smoothstep(0.3, 0.9, k) + 0.5 * fuerte) * 1.3 * q.a;
	}
	if (q.g > 0.01) {                                           // el hielo: el borde blanco y chispitas
		col = mix(col, vec3(0.80, 0.93, 1.0), pow(borde, 2.2) * 0.75 * q.g);
		luz += vec3(0.75, 0.92, 1.0) * step(0.965, fract(az.r * 7.0 + TIME * 0.23)) * az.g * 0.9 * q.a;
	}
	if (modo[i].y > 0.001) {                                    // todos los colores a la vez, corriendo hacia la cabeza
		vec3 ar = tono(L * 1.7 - TIME * 0.42 + az.r * 0.10);
		col = mix(col, ar * 0.62 + 0.05, modo[i].y);
		luz = mix(luz, ar * (0.34 + 0.46 * fuerte + 0.20 * d.r), modo[i].y);
	}
	if (modo[i].x > 0.001) {                                    // sin color: perla, con un arcoíris que solo asoma de costado
		vec3 ir = tono(borde * 0.95 + L * 0.8 + az.r * 0.16 + arriba * 0.18);
		vec3 op = mix(perla, perla * (0.62 + 0.62 * ir), (0.16 + 0.42 * borde) * (1.0 - 0.5 * fuerte));
		col = mix(col, op, modo[i].x);
		luz = mix(luz, ir * (0.030 + 0.12 * borde * borde), modo[i].x);
	} else { col *= sombra; }
	if (modo[i].z > 0.001) { col = mix(col, vec3(dot(col, vec3(0.30, 0.55, 0.15))), modo[i].z); luz *= 1.0 - modo[i].z; }
	return col;
}

void fragment() {
	float a = COLOR.a;
	float grupo = UV2.y;
	float L = UV2.x;
	vec3 c = COLOR.rgb;
	float borde = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	float cielo = smoothstep(-0.5, 0.9, arriba);
	METALLIC = 0.0;
	float va = cambia;
	vec2 q = vec2(UV.x, 1.0 - UV.y);
	vec3 linea_luz = vec3(0.0);
	if (a < 0.55) {                                             // los brillos del ojo
		ALBEDO = c * 0.35;
		ROUGHNESS = 0.5;
		EMISSION = c * (a / 0.4);
	} else if (a < 0.65) {                                      // cristal: gemas, frascos, el prisma, la panza de Chispa
		ALBEDO = c;
		ROUGHNESS = 0.12;
		SPECULAR = 0.7;
		EMISSION = c * 0.40;
		if (grupo > 3.5 && grupo < 6.5) {
			float g = grupo < 4.5 ? gemas.x : (grupo < 5.5 ? gemas.y : gemas.z);
			ALBEDO = mix(c * 0.55, c * 0.25, g);
			EMISSION = c * (0.22 + 1.05 * g) + vec3(1.0) * pow(borde, 3.0) * 0.20 * g;
		} else if (grupo > 7.5 && grupo < 8.5) {
			ALBEDO = c * 0.25;
			EMISSION = c * (0.25 + 0.95 * luci) * (1.05 - 0.35 * borde);
		} else if (grupo > 8.5 && grupo < 9.5) {                    // el prisma: cada cara junta otro color
			vec3 ir = tono(borde * 1.4 + arriba * 0.35 + suyo.y * 1.8 + TIME * 0.07);
			ALBEDO = mix(c * 0.45, ir * 0.30, 0.5);
			EMISSION = mix(ir, vec3(1.0), 0.45) * (0.30 + 0.85 * prisma_luz) + vec3(1.0) * pow(borde, 2.0) * 0.28;
			EMISSION = mix(EMISSION, prisma_color.rgb * (0.45 + 0.95 * prisma_luz), prisma_color.a);
		} else if (grupo > 9.5) { EMISSION = c * 0.55; }
	} else if (a < 0.75) {                                      // tela, cuero, papel, corcho
		ALBEDO = c;
		ROUGHNESS = 0.72;
		SPECULAR = 0.20;
		EMISSION = c * mix(vec3(0.46, 0.40, 0.46), vec3(0.22, 0.21, 0.26), cielo) + vec3(0.45, 0.42, 0.85) * pow(borde, 3.5) * (calidad < 3 ? 0.10 : 0.0);
	} else if (a < 0.85) {                                      // oro
		ALBEDO = c;
		ROUGHNESS = 0.33;
		METALLIC = 0.55;
		SPECULAR = 0.6;
		EMISSION = c * 0.44;
		if (grupo > 6.5) { EMISSION = c * (0.52 + 0.30 * sin(TIME * 2.1 + UV2.x * 40.0 + suyo.x * 30.0 + suyo.y * 21.0) + 0.50 * max(gemas.x * gemas.y * gemas.z, 0.0)); }
	} else if (a < 0.95) {
		ALBEDO = c;
		ROUGHNESS = 0.10;
		SPECULAR = 0.6;
		EMISSION = c * 0.62;
		if (grupo > 2.5 && grupo < 3.5) {                           // el iris toma el color del hechizo
			float iris = smoothstep(0.10, 0.45, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)));
			vec3 p = mix(punta[0], punta[1], smoothstep(0.70, 0.95, va));
			float op = mix(modo[0].x + modo[0].y, modo[1].x + modo[1].y, smoothstep(0.70, 0.95, va));
			vec3 col = mix(p * (0.55 + 0.5 * dot(c, vec3(0.5))), c, clamp(op, 0.0, 1.0));
			ALBEDO = mix(c, col * 0.6, iris);
			EMISSION = mix(c * 0.62, col * (0.72 + 0.75 * brasa), iris);
		}
	} else {                                                    // la piel
		vec4 d = texture(dibujos, q);
		vec4 az = vec4(0.5, 1.0, 0.5, 1.0);
		if (calidad < 3) { vec4 n = texture(celdas, q); az = vec4(n.r, texture(celdas_suaves, q).g, n.b, 1.0); }
		float sombra = clamp(dot(c, vec3(0.34)) / 0.50, 0.0, 1.12);     // lo que horneó el modelo: rincones y volumen
		float pan = smoothstep(0.10, -0.75, arriba * 0.0 + (c.b - c.r) * -9.0 - 0.10);
		float fuerte = clamp(grupo, 0.0, 1.0);
		float orden = sentido > 1.5 ? 1.0 - clamp(suyo.y / 1.15, 0.0, 1.0) : (sentido < -0.5 ? 1.0 - L : (sentido > 0.5 ? L : az.b));
		orden = orden * 0.86 + az.r * 0.14;
		float frente = va * 1.16 - 0.08;
		vec3 luz; vec3 col;
		if (va >= 0.999) { col = pigmento(1, d, c, sombra, pan, fuerte, L, az, borde, luz); }
		else if (va <= 0.001) { col = pigmento(0, d, c, sombra, pan, fuerte, L, az, borde, luz); }
		else {
			vec3 l0; vec3 l1;
			vec3 c0 = pigmento(0, d, c, sombra, pan, fuerte, L, az, borde, l0);
			vec3 c1 = pigmento(1, d, c, sombra, pan, fuerte, L, az, borde, l1);
			float crece = smoothstep(0.0, 0.05, frente - orden);          // cada celda se llena desde el centro
			float on = smoothstep(1.02 - crece * 1.10, 1.10 - crece * 1.10, az.g);
			col = mix(c0, c1, on);
			luz = mix(l0, l1, on);
			float f = exp(-abs(frente - orden) * 26.0);
			linea_luz = filo * f * (0.35 + 0.85 * az.g) * 0.95;
		}
		// escamas: relieve de verdad, y el surco un poco más oscuro
		float e = d.a;
		if (calidad < 2) {
			vec3 px = dFdx(VERTEX); vec3 py = dFdy(VERTEX);
			vec3 r1 = cross(py, NORMAL); vec3 r2 = cross(NORMAL, px);
			float det = dot(px, r1);
			float fino = clamp(0.0016 / max(length(px), 0.00001) - 0.25, 0.0, 1.0);          // de lejos no se ven: si no, chispean
			vec3 g = sign(det) * (dFdx(e) * r1 + dFdy(e) * r2);
			NORMAL = normalize(mix(NORMAL, normalize(abs(det) * NORMAL - 0.0030 * g), fino * (1.0 - fuerte * 0.7)));
			col *= mix(1.0, 0.80 + 0.24 * e, fino * 0.8 * (1.0 - fuerte));
		}
		float mate = mix(modo[0].z, modo[1].z, va);
		ALBEDO = col;
		ROUGHNESS = mix(0.44, 0.85, mate);
		SPECULAR = (calidad >= 2 ? 0.20 : 0.42) * (1.0 - 0.8 * mate);
		EMISSION = col * mix(vec3(0.46, 0.40, 0.50), vec3(0.18, 0.17, 0.22), cielo) + luz * (0.55 + 1.25 * brasa) + linea_luz;
		if (calidad < 3) { EMISSION += mix(vec3(0.62, 0.56, 0.95), filo, 0.3) * pow(borde, 3.0) * 0.15 * (1.0 - mate); }
		if (brasa > 0.001) { ALBEDO *= 1.0 - 0.35 * min(brasa, 1.0); }
		if (bolsa > 0.001) { vec3 v = (suyo - vec3(0.0, 0.50, 0.56)) / vec3(0.20, 0.13, 0.22); float k = exp(-dot(v, v)) * bolsa; EMISSION += mix(punta[1], vec3(1.0), 0.25) * k * 0.9; ALBEDO *= 1.0 - 0.6 * min(k, 1.0); }
	}
	if (golpe_f > 0.001) { float d = distance(lugar, golpe) / 0.30; EMISSION += vec3(1.0, 0.95, 0.9) * golpe_f * exp(-d * d) * 0.8; }
	if (brillo_extra > 0.001) { EMISSION += mix(c, vec3(1.0, 0.95, 0.90), 0.5) * brillo_extra * 0.5; }
	if (flash_blanco > 0.001) { ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.55); EMISSION += vec3(1.0, 0.95, 0.95) * flash_blanco * 0.40; }
	if (camufla > 0.001 && grupo < 2.9) {                      // se borra por celdas; queda el borde, como agua (los ojos y Chispa no saben esconderse)
		float az2 = texture(celdas, a > 0.95 ? q : vec2(suyo.z + suyo.x * 0.5, suyo.y) * 1.3).r;
		if (a < 0.86 || a > 0.95 || UV2.y < 0.5) {
			float queda = 1.02 - camufla * (1.02 - 0.05 - 0.40 * pow(borde, 2.5));
			if (az2 > queda) { discard; }
			EMISSION += vec3(0.75, 0.95, 0.90) * camufla * 0.30 * smoothstep(queda - 0.20, queda, az2);
		}
	}
	if (disuelve > 0.001) {
		float azar = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
		if (azar < disuelve) { discard; }
	}
}

// La luz directa llega a cero sola en el borde de la sombra, y en la piel una parte se mete y no hace caso de la sombra.
void light() {
	float nl = dot(NORMAL, LIGHT);
	float blanda = 0.74 * max(nl, 0.0) * smoothstep(-0.10, 0.45, nl);
	float seca = 0.72 * max(nl, 0.0) * smoothstep(-0.02, 0.26, nl);
	float entra = 0.17 * exp(-pow((nl - 0.12) / 0.30, 2.0)) * (1.0 - 0.72 * duro);
	float pasa = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, 0.75) : ATTENUATION;
	DIFFUSE_LIGHT += (vec3(mix(blanda, seca, duro) * ATTENUATION) + vec3(0.92, 0.84, 1.0) * entra * pasa) * LIGHT_COLOR / PI;
	if (nl > 0.0) {
		vec3 h = normalize(VIEW + LIGHT);
		float nv = max(dot(NORMAL, VIEW), 0.001);
		float a = ROUGHNESS * ROUGHNESS;
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float q = nh * nh * (a * a - 1.0) + 1.0;
		float brillo = a * a / (PI * q * q) * 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 0.001);
		vec3 f0 = mix(vec3(ROUGHNESS < 0.2 ? 0.058 : 0.028), ALBEDO, METALLIC);
		SPECULAR_LIGHT += f0 * brillo * nl * smoothstep(0.0, 0.25, nl) * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
	}
}
