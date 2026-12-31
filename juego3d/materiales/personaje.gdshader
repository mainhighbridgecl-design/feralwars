// Personajes jugables facetados (juego3d/jugador/personaje_vivo.gd; los escribe herramientas/maine_coon_juego.py).
// Igual que facetado.gdshader: el color de cada cara en el vértice y, en el alfa, de qué es (1 = pelo o piel · 0.8 = metal · menos de 0.55 = brilla).
// Además, lo que se equipa trae en UV.x de qué está hecha cada cara (1 acero, 2 oro, 3 tela, 4 cuero, 5 hoja, 6 filo; en octavos) y en UV.y qué tan
// clara es respecto de las demás de su clase: con eso se vuelve a pintar en los colores de cada rareza sin otra malla.
// Y el pelo, los ojos y las almohadillas traen en UV2 de qué es cada cara (herramientas/maine_coon_tonos.py): así se pintan con lo que el jugador
// eligió al crear su personaje. Sin elegir nada (pintado = false) queda el color de siempre, tal cual.
// Las razas que traen sus colores en datos.json (por_clase; empezó con el Esfinge, herramientas/esfinge_juego.py) usan lo mismo para todo: UV.x es la clase de la cara
// (1 a 4 la ropa · 5 piel · 6 tinta · 7 rosado · 8 ojos · 9 borla de la cola), UV.y qué tan clara es entre las suyas, y UV2.y en qué parte del cuerpo está (la tinta: 1 cara,
// 2 torso, 3 brazos, 4 piernas, 5 cola; lo rosado: 1 la nariz; los ojos: 8 el izquierdo). UV2.x = 1 en la tinta, que se enciende con la magia.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform int calidad = 0;
uniform int rareza = 1;                                     // 0 normal · 1 superior (los colores del modelo) · 2 épico · 3 legendario
uniform bool equipo = false;
uniform int traje = 0;                                      // sus otras clases (herramientas/maine_coon_clases.py): 1 samurái · 2 monje · 3 y 4, los de ella
uniform vec3 luz_calida = vec3(1.0);
uniform float fuerza_rim : hint_range(0.0, 1.5) = 0.34;
uniform vec3 rim_color : source_color = vec3(1.0, 0.84, 0.58);
uniform vec3 rebote : source_color = vec3(1.0, 0.88, 0.70);
uniform float fuerza_rebote : hint_range(0.0, 1.0) = 0.72;
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;    // el arma, mientras se prepara el golpe
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;    // le pegaron
uniform float fuerza_luz : hint_range(0.0, 3.0) = 1.0;
uniform float calor : hint_range(0.0, 1.0) = 0.0;           // Furia del bosque
uniform float piedra : hint_range(0.0, 1.0) = 0.0;          // petrificado
uniform float hielo : hint_range(0.0, 1.0) = 0.0;           // congelado
uniform float nevado : hint_range(0.0, 1.0) = 0.0;          // la nieve que se junta en lo que mira para arriba (Pelaje de nieve, del Mastín tibetano)
uniform bool pintado = false;                               // el jugador le cambió algún color o el modelo de las rayas
uniform int dibujo = 0;                                     // modelo de las rayas
// 0-5 pelaje, de la punta a la raíz · 6-9 lo claro · 10-12 el lado de adentro de las orejas · 13-15 rayas · 16-18 y 19-21 los ojos · 22-24 nariz y almohadillas ·
// 25-28 pecho · 29-32 guantes · 33-36 calcetines
uniform vec3 paleta[37];
// Los que traen sus propios colores para cada rareza (el Golden Retriever: herramientas/golden_retriever_juego.py, datos.json «rampas»). UV.x dice la familia (1 acero · 2 oro · 3 tela ·
// 4 ribete · 5 hojas · 6 azul · 7 pañuelo · 8 gema) y UV.y qué tan oscura es dentro de ella; cada familia son cinco tonos, del más claro al más oscuro
uniform bool rampas = false;
uniform vec3 rampa_antes[40];                               // los de la superior: los del modelo
uniform vec3 rampa[40];                                     // los de esta rareza
uniform ivec4 zonas = ivec4(0);                             // pecho, guantes, calcetines y nariz: 1 = usa los suyos; 0 = como el resto del pelaje

uniform bool por_clase = false;
uniform int cambia = 0;                                     // qué clases se vuelven a pintar, un bit para cada una (el 10, la nariz)
uniform vec3 tonos_clase[22];                               // de cada clase, el tono del medio y el de los cantos claros
uniform vec3 iris[6];                                       // luz, medio y borde del derecho y del izquierdo
uniform int lleva_tinta = 62;                               // en qué partes del cuerpo lleva tinta, un bit para cada una
uniform vec3 sin_tinta = vec3(0.65, 0.47, 0.44);            // el color de la piel donde no la lleva
uniform vec3 prende = vec3(0.0);                            // la tinta encendida, del color de la magia
uniform bool brasas = false;                                // el que lleva pelo de fuego (el Rottweiler: herramientas/rottweiler_juego.py): UV2.x = 1 en ese pelo, y prende dice cuánto le arde

varying float mira_arriba;
varying vec3 pos_mundo;

// los dos tonos de cada material por rareza: el del medio y el de los cantos claros
void tonos(int rol, out vec3 medio, out vec3 claro) {
	if (rareza == 0) {                                      // hierro viejo, cuero y bronce sin brillo
		if (rol == 1) { medio = vec3(0.255, 0.265, 0.285); claro = vec3(0.60, 0.62, 0.65); }
		else if (rol == 2) { medio = vec3(0.35, 0.245, 0.145); claro = vec3(0.66, 0.51, 0.33); }
		else if (rol == 3) { medio = vec3(0.105, 0.075, 0.052); claro = vec3(0.34, 0.26, 0.18); }
		else if (rol == 5) { medio = vec3(0.60, 0.62, 0.64); claro = vec3(0.90, 0.91, 0.93); }
		else { medio = vec3(0.70, 0.72, 0.75); claro = vec3(0.92, 0.94, 0.96); }
	} else if (rareza == 2) {                               // acero morado de amatista
		if (rol == 1) { medio = vec3(0.285, 0.145, 0.50); claro = vec3(0.70, 0.50, 0.98); }
		else if (rol == 2) { medio = vec3(0.66, 0.44, 0.13); claro = vec3(1.0, 0.84, 0.40); }
		else if (rol == 3) { medio = vec3(0.115, 0.035, 0.175); claro = vec3(0.46, 0.20, 0.66); }
		else if (rol == 5) { medio = vec3(0.66, 0.50, 0.93); claro = vec3(0.97, 0.90, 1.0); }
		else { medio = vec3(0.80, 0.38, 1.0); claro = vec3(0.96, 0.74, 1.0); }
	} else {                                                // marfil y oro de rey, con tela carmesí
		if (rol == 1) { medio = vec3(0.60, 0.565, 0.485); claro = vec3(1.0, 0.98, 0.91); }
		else if (rol == 2) { medio = vec3(0.80, 0.54, 0.12); claro = vec3(1.0, 0.90, 0.44); }
		else if (rol == 3) { medio = vec3(0.30, 0.030, 0.040); claro = vec3(0.82, 0.17, 0.12); }
		else if (rol == 5) { medio = vec3(0.90, 0.72, 0.34); claro = vec3(1.0, 0.97, 0.82); }
		else { medio = vec3(1.0, 0.72, 0.24); claro = vec3(1.0, 0.92, 0.62); }
	}
}

// los de sus otras clases: laca roja y tela oscura el samurái, túnica naranja y faja café el monje. En épico y legendario manda la rareza, salvo la tela.
void tonos_traje(int rol, out vec3 medio, out vec3 claro) {
	bool monje = traje == 2 || traje == 4;
	if (rareza >= 2 && rol != 3) {
		tonos(rol, medio, claro);
	} else if (rol == 1) {
		if (traje == 1) { medio = vec3(0.40, 0.030, 0.035); claro = vec3(0.90, 0.20, 0.13); }
		else if (traje == 2) { medio = vec3(0.55, 0.175, 0.020); claro = vec3(0.98, 0.49, 0.085); }
		else if (traje == 3) { medio = vec3(0.44, 0.035, 0.115); claro = vec3(0.95, 0.27, 0.33); }
		else { medio = vec3(0.60, 0.13, 0.27); claro = vec3(1.0, 0.47, 0.60); }
	} else if (rol == 2) {
		medio = vec3(0.62, 0.40, 0.11); claro = vec3(1.0, 0.82, 0.36);
	} else if (rol == 3) {
		if (monje) { medio = vec3(0.150, 0.070, 0.040); claro = vec3(0.46, 0.25, 0.14); }
		else { medio = vec3(0.045, 0.040, 0.065); claro = vec3(0.17, 0.155, 0.22); }
	} else if (rol == 5) {
		if (monje) { medio = vec3(0.27, 0.40, 0.60); claro = vec3(0.70, 0.88, 1.0); }
		else { medio = vec3(0.50, 0.55, 0.62); claro = vec3(0.93, 0.96, 1.0); }
	} else {
		medio = vec3(0.62, 0.82, 0.95); claro = vec3(0.92, 0.98, 1.0);
	}
	if (rareza == 0) {                                      // gastado: lo mismo, un poco apagado
		medio = mix(vec3(dot(medio, vec3(0.30, 0.55, 0.15))), medio, 0.78) * 0.86;
		claro = mix(vec3(dot(claro, vec3(0.30, 0.55, 0.15))), claro, 0.74) * 0.84;
	}
}

vec3 grada(int de, int cuantos, float t) {
	float x = clamp(t, 0.0, 1.0) * float(cuantos - 1);
	int i = min(int(x), cuantos - 2);
	return mix(paleta[de + i], paleta[de + i + 1], x - float(i));
}

void vertex() {
	if (pintado) {
		int d = int(UV2.y + 0.5);
		int clase = (d >> 16) & 7;                          // 1 pelo · 2 piel · 3 y 4 los ojos · 0 lo que no cambia
		if (clase > 0) {
			int papeles = int(UV2.x + 0.5);
			int zona = (papeles >> 18) & 3;                 // en el pelo: 1 pecho · 2 guantes · 3 calcetines; en la piel: 1 nariz y almohadillas
			float t = float(d & 255) / 255.0;               // 0 la punta del mechón, 1 la raíz
			vec3 c;
			if (clase == 1) {
				int papel = (papeles >> (dibujo * 2)) & 3;  // 1 pelaje · 2 raya · 3 claro
				if (zona > 0 && zonas[zona - 1] > 0) {
					c = mix(grada(0, 6, t), grada(21 + zona * 4, 4, t), float((d >> 19) & 15) / 15.0);
				} else if (papel == 2) {
					c = grada(13, 3, t);
				} else {
					c = grada(0, 6, (papeles & 3) == 2 ? 0.10 + 0.60 * t : t);      // era raya en el modelo de siempre: su degradado es más hondo
					if (papel == 3) {
						c = mix(c, grada(6, 4, t), float((d >> 19) & 15) / 15.0);
					}
				}
			} else {
				c = grada(clase == 2 ? (zona > 0 && zonas.w > 0 ? 22 : 10) : (clase == 3 ? 16 : 19), 3, t);
			}
			COLOR.rgb = c * float((d >> 8) & 255) / 127.5;  // la sombra de los rincones y el tono propio de cada cara, los de siempre
		}
	}
	int familia = rampas ? int(UV.x * 8.0 + 0.5) : 0;
	if (familia > 0) {
		float x = clamp(UV.y, 0.0, 1.0) * 4.0;
		int i = min(int(x), 3);
		int k = (familia - 1) * 5 + i;
		vec3 antes = mix(rampa_antes[k], rampa_antes[k + 1], x - float(i));
		float sombra = dot(COLOR.rgb, vec3(0.30, 0.55, 0.15)) / max(dot(antes, vec3(0.30, 0.55, 0.15)), 0.004);      // la de los rincones, que ya viene en el color
		COLOR.rgb = mix(rampa[k], rampa[k + 1], x - float(i)) * clamp(sombra, 0.0, 2.2);
	}
	pos_mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	mira_arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	float a = COLOR.a;
	vec3 col = COLOR.rgb;
	int rol = equipo && !por_clase ? int(UV.x * 8.0 + 0.5) : 0;
	float tinta = 0.0;
	if (por_clase) {
		int clase = int(UV.x * 8.0 + 0.5);
		int zona = int(UV2.y * 8.0 + 0.5);
		float k = UV.y * 2.6;
		tinta = UV2.x;
		if (clase == 7 && zona == 1 && (cambia & 1024) != 0) {
			clase = 10;
		}
		if (clase == 6 && zona > 0 && (lleva_tinta & (1 << zona)) == 0) {
			col = sin_tinta * clamp(k, 0.88, 1.10);
			tinta = 0.0;
		} else if (clase == 8 && (cambia & 256) != 0) {
			col = iris[2 - min(int(k / 1.3 + 0.5), 2) + (zona == 8 ? 3 : 0)];
			a = 0.42;
		} else if (clase > 0 && (cambia & (1 << clase)) != 0) {
			vec3 medio = tonos_clase[clase * 2];
			vec3 claro = tonos_clase[clase * 2 + 1];
			col = k < 1.0 ? medio * k : mix(medio, claro, clamp((k - 1.0) / (clase < 5 ? 1.1 : 0.55), 0.0, 1.0));
		}
	}
	if (equipo && !rampas && !por_clase && (rareza != 1 || traje > 0) && rol > 0 && rol != 4) {
		vec3 medio;
		vec3 claro;
		if (traje > 0) {
			tonos_traje(rol, medio, claro);
			if (rol == 1 && (traje == 2 || traje == 4)) {
				a = 1.0;                                    // la túnica es tela: sin brillo de metal
			}
		} else {
			tonos(rol, medio, claro);
		}
		float k = UV.y * 2.6;
		col = k < 1.0 ? medio * k : mix(medio, claro, clamp((k - 1.0) / 1.1, 0.0, 1.0));
		if (rol == 6 && rareza == 0) {
			a = 0.8;                                        // el filo de hierro no brilla solo
		}
	} else if (traje == 1 && equipo && !por_clase && rol == 0 && min(col.g, col.b) > col.r * 1.35) {
		col = vec3(col.g * 0.95, col.g * 0.10, col.g * 0.13);      // la mantita turquesa de cuando era gatito, teñida del rojo de su armadura
	}
	float rim = pow(1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0), 2.5);
	METALLIC = 0.0;
	SPECULAR = calidad >= 2 ? 0.15 : 0.4;
	if (a < 0.55) {
		ALBEDO = col * 0.17;
		ROUGHNESS = 0.8;
		EMISSION = col * (a / 0.4) * fuerza_luz;
	} else {
		ALBEDO = col * luz_calida;
		ROUGHNESS = a < 0.9 ? 0.38 : 0.8;
		METALLIC = a < 0.9 ? 0.35 : 0.0;
		EMISSION = rim_color * rim * (calidad >= 3 ? 0.0 : fuerza_rim * 0.45) + ALBEDO * rebote * fuerza_rebote * mix(1.0, 0.33, smoothstep(-0.2, 0.9, mira_arriba));
	}
	if (calor > 0.001) {
		EMISSION += vec3(1.0, 0.36, 0.06) * calor * (rim * 0.55 + 0.10);
	}
	if (brillo_extra > 0.001 && (rol == 5 || rol == 6)) {
		EMISSION += col * brillo_extra * (rol == 6 ? 0.55 : 0.30);
	}
	if (por_clase) {
		EMISSION += prende * tinta * fuerza_luz;
		if (brillo_extra > 0.001 && a < 0.55) {
			EMISSION += col * brillo_extra * 0.5;
		}
	}
	if (brasas && UV2.x > 0.01) {                           // cada mechón late a su tiempo
		float azar = fract(sin(dot(floor(COLOR.rgb * 255.0 + 0.5), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
		EMISSION += prende * UV2.x * fuerza_luz * (0.55 + 0.45 * azar + 0.25 * sin(TIME * (3.0 + 4.0 * azar) + azar * 40.0));
	}
	if (flash_blanco > 0.001) {
		ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.45);
		EMISSION += vec3(1.0, 0.90, 0.82) * flash_blanco * 0.30;
	}
	if (nevado > 0.001) {
		float azar = fract(sin(dot(floor(COLOR.rgb * 255.0 + 0.5), vec3(12.9898, 78.233, 37.719))) * 43758.5453);      // cada cara, a su tiempo
		float s = smoothstep(0.0, 0.14, mira_arriba + 0.34 * azar - mix(1.36, 0.36, nevado));
		vec3 nieve = mix(vec3(0.56, 0.71, 0.95), vec3(0.93, 0.97, 1.0), clamp(mira_arriba * 1.1, 0.0, 1.0));
		ALBEDO = mix(ALBEDO, nieve, s);
		EMISSION = mix(EMISSION, nieve * (0.20 + 0.30 * rim), s);
		METALLIC *= 1.0 - s;
		ROUGHNESS = mix(ROUGHNESS, 0.92, s);
	}
	if (hielo > 0.001) {
		float g = dot(col, vec3(0.30, 0.55, 0.15));
		ALBEDO = mix(ALBEDO, vec3(0.42, 0.72, 0.95) * (0.35 + 0.75 * g), hielo * 0.75);
		EMISSION = mix(EMISSION, vec3(0.30, 0.62, 0.95) * (0.10 + rim * 0.7), hielo * 0.7);
	}
	if (piedra > 0.001) {
		float g = dot(col, vec3(0.30, 0.55, 0.15));
		ALBEDO = mix(ALBEDO, vec3(0.30, 0.295, 0.31) * (0.55 + 1.05 * g), piedra);
		EMISSION = mix(EMISSION, ALBEDO * (0.30 + 0.35 * rim), piedra);
		ROUGHNESS = mix(ROUGHNESS, 0.95, piedra);
		METALLIC *= 1.0 - piedra;
	}
}
