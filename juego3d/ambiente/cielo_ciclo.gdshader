shader_type sky;

uniform vec3 hacia_sol = vec3(0.596, 0.375, -0.710);
uniform vec4 tinte_solar : source_color = vec4(1.0, 0.98, 0.94, 1.0);
uniform float velo_estacional : hint_range(0.0, 1.0) = 0.0;

// El controlador del punto 1 envía una vuelta de viento entre 0 y 1.
uniform float fase_viento = 0.0;
uniform bool mostrar_nubes = true;

float cielo_semilla(vec2 p) {
	vec3 h = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

// Ruido continuo que se repite cada 32 celdas.
// Así el viento puede completar una vuelta sin que las nubes salten.
float cielo_ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = cielo_semilla(mod(i, 32.0));
	float b = cielo_semilla(mod(i + vec2(1.0, 0.0), 32.0));
	float c = cielo_semilla(mod(i + vec2(0.0, 1.0), 32.0));
	float d = cielo_semilla(mod(i + vec2(1.0, 1.0), 32.0));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

vec3 cielo_nocturno(vec3 fondo, vec3 vista, vec3 sol_dir, float viento) {
	// Coordenadas de la bóveda, no de la pantalla: sin costura al girar 360°.
	vec2 q = 92.0 * vista.xz / (1.0 + max(vista.y, 0.0));
	vec2 huella = fwidth(q);
	float aa = clamp(0.5 * max(huella.x, huella.y), 0.025, 0.24);

	float penumbra = 1.0 - smoothstep(-0.04, 0.12, sol_dir.y);
	if (vista.y <= 0.0 || penumbra <= 0.0) {
		return fondo;
	}

	float altura = smoothstep(0.015, 0.17, vista.y);
	float noche = 1.0 - smoothstep(-0.20, -0.025, sol_dir.y);
	float hacia_luna = dot(vista, -sol_dir);

	// Pocas estrellas, con tamaños distintos y un centelleo tenue.
	vec2 celda = floor(q);
	float semilla = cielo_semilla(celda);
	if (semilla > 0.91 && noche > 0.0) {
		vec2 centro = 0.32 + 0.36 * vec2(
			cielo_semilla(celda + vec2(23.0, 4.0)),
			cielo_semilla(celda + vec2(9.0, 37.0))
		);
		float radio = mix(0.075, 0.16, (semilla - 0.91) / 0.09);
		float distancia = length(fract(q) - centro);
		float punto = 1.0 - smoothstep(max(0.0, radio - aa), radio + aa, distancia);
		float pulso = 0.94 + 0.06 * sin(TAU * (64.0 * viento + 9.0 * semilla));

		// En torno al disco lunar el resplandor borra las estrellas.
		float fuera_del_halo = 1.0 - smoothstep(0.986, 0.997, hacia_luna);
		fondo += vec3(0.66, 0.76, 0.92) * punto * pulso
		       * noche * altura * fuera_del_halo;
	}

	if (mostrar_nubes) {
		// La perspectiva comprime las nubes lejanas hacia el horizonte.
		vec2 p = vista.xz / (0.22 + vista.y) * vec2(2.6, 3.8);
		p += vec2(32.0 * viento, 7.5);
		float forma = 0.70 * cielo_ruido(p)
		            + 0.30 * cielo_ruido(2.0 * p + vec2(8.4, 3.1));
		float densidad = smoothstep(0.47, 0.72, forma);
		float luz_lunar = smoothstep(0.78, 0.998, hacia_luna);
		vec3 nube = mix(vec3(0.060, 0.074, 0.115),
		                vec3(0.20, 0.24, 0.32), luz_lunar);
		// El borde fino recoge más plata que el centro de la nube.
		nube += vec3(0.07, 0.08, 0.10) * luz_lunar * (1.0 - densidad);
		fondo = mix(fondo, nube, 0.88 * densidad * altura * penumbra);
	}
	return fondo;
}

// Sol y luna de bloques, como el resto del mundo: cuadrados de 8 x 8 píxeles
// que miran siempre hacia quien los ve y cruzan el cielo de este a oeste.
const float TAM_SOL = 0.052;    // medio lado del cuadrado, en radianes de cielo
const float TAM_LUNA = 0.044;

// Coordenadas sobre el cuadrado del astro: de -1 a 1 dentro de él.
vec2 plano_del_astro(vec3 v, vec3 dir, float tam) {
	vec3 derecha = normalize(cross(vec3(0.0, 1.0, 0.0), dir));
	vec3 arriba = cross(dir, derecha);
	return vec2(dot(v, derecha), dot(v, arriba)) / tam;
}

// 1 dentro del cuadrado, 0 fuera, con el borde apenas suavizado (cerca de un píxel de pantalla).
float cuadrado(vec2 p, float lado) {
	float d = max(abs(p.x), abs(p.y));
	return 1.0 - smoothstep(lado - 0.035, lado + 0.035, d);
}

// Distancia en píxeles del astro (0 al centro, 3 en el borde) para el sombreado de bloques.
float anillo_pixel(vec2 celda) {
	vec2 c = abs(celda - vec2(3.5));
	return max(c.x, c.y) - 0.5;
}

bool es_crater(vec2 celda) {
	int x = int(celda.x);
	int y = int(celda.y);
	return (x == 1 && y == 5) || (x == 2 && y == 5) || (x == 2 && y == 6)
	    || (x == 5 && y == 2) || (x == 5 && y == 3) || (x == 6 && y == 3)
	    || (x == 4 && y == 5) || (x == 1 && y == 1) || (x == 6 && y == 6);
}

void sky() {
	vec3 v = normalize(EYEDIR);
	vec3 s = normalize(hacia_sol);
	vec3 luna = -s;

	float dia = smoothstep(-0.13, 0.21, s.y);
	float ocaso = 1.0 - smoothstep(0.015, 0.22, abs(s.y));
	float altura = pow(clamp(v.y, 0.0, 1.0), 0.48);

	vec3 cenit = mix(vec3(0.025, 0.043, 0.110),
	                 vec3(0.20, 0.37, 0.43), dia);
	vec3 horizonte = mix(vec3(0.105, 0.145, 0.235),
	                     vec3(0.82, 0.70, 0.51), dia);

	// El último resplandor queda hacia el sol, no en todo el horizonte.
	float gris_dia = velo_estacional * dia;
	cenit = mix(cenit, vec3(0.39, 0.43, 0.48), gris_dia);
	horizonte = mix(horizonte, vec3(0.64, 0.66, 0.68), gris_dia);

	float oeste = smoothstep(-0.20, 0.95, dot(v, s));
	horizonte = mix(horizonte, vec3(0.92, 0.40, 0.19),
	                ocaso * (0.16 + 0.65 * oeste));
	// Al salir y al ponerse el sol, el horizonte del lado contrario se tiñe de rosa.
	float contrario = smoothstep(0.20, 1.0, -dot(v, s));
	horizonte = mix(horizonte, vec3(0.74, 0.50, 0.58), ocaso * 0.35 * contrario);

	vec3 fondo = mix(horizonte, cenit, altura);
	if (v.y < 0.0) {
		vec3 bajo = mix(vec3(0.035, 0.050, 0.075),
		                vec3(0.17, 0.22, 0.19), dia);
		fondo = mix(horizonte, bajo, smoothstep(0.0, 0.32, -v.y));
	}

	// Los reflejos reciben los colores del cielo, no discos brillantes.
	if (!AT_CUBEMAP_PASS && v.y > 0.0) {
		float ds = dot(v, s);
		float brillo = 1.0 - 0.35 * velo_estacional;
		// Resplandor redondo y suave alrededor del sol.
		fondo += tinte_solar.rgb * brillo * 0.20 * smoothstep(0.983, 1.0, ds);
		if (ds > 0.99) {
			vec2 p = plano_del_astro(v, s, TAM_SOL);
			// Aureola cuadrada tenue, y el sol de bloques encima: centro blanco, borde dorado.
			float aureola = cuadrado(p, 1.55) * (1.0 - cuadrado(p, 1.0));
			fondo += tinte_solar.rgb * brillo * 0.45 * aureola;
			vec2 celda = clamp(floor((p * 0.5 + 0.5) * 8.0), vec2(0.0), vec2(7.0));
			float borde = smoothstep(1.0, 3.0, anillo_pixel(celda));
			vec3 bloque = mix(vec3(1.0, 0.98, 0.86), vec3(1.0, 0.80, 0.36), borde);
			// Muy brillante a propósito: así atraviesa la bruma del día y deja un halo.
			vec3 sol_bloques = bloque * mix(vec3(1.0), tinte_solar.rgb, 0.6) * 3.2 * brillo;
			fondo = mix(fondo, sol_bloques, cuadrado(p, 1.0));
		}

		float dl = dot(v, luna);
		float salida = smoothstep(-0.025, 0.045, luna.y);
		if (dl > 0.984 && salida > 0.0) {
			vec2 p = plano_del_astro(v, luna, TAM_LUNA);
			float r = length(p);
			float halo = 1.0 - smoothstep(0.9, 4.0, r);
			fondo += vec3(0.075, 0.105, 0.17) * halo * halo * salida;

			// Luna de bloques: píxeles plateados, el borde un poco más oscuro y cráteres grises.
			vec2 celda = clamp(floor((p * 0.5 + 0.5) * 8.0), vec2(0.0), vec2(7.0));
			float sombra = 0.10 * smoothstep(2.0, 3.0, anillo_pixel(celda));
			float marca = es_crater(celda) ? 0.24 : 0.0;
			vec3 plata = vec3(0.86, 0.91, 1.0) * (1.0 - sombra - marca) * 1.25;
			fondo = mix(fondo, plata, cuadrado(p, 1.0) * salida);
		}
	}
	if (!AT_CUBEMAP_PASS) {
		fondo = cielo_nocturno(fondo, v, s, fase_viento);
	}
	COLOR = fondo;
}
