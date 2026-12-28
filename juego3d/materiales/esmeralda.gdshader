// El Dragón Esmeralda (juego3d/combate/dragon_esmeralda.gd) y sus cristales. Es facetado.gdshader con cuatro materiales más; los mismos nombres, así
// monstruo3d.gd lo maneja igual que a los demás. El color va en el vértice y el alfa dice de qué es la cara (herramientas/dragon_esmeralda_jefe/esmeralda_juego.py):
//   1 = calcita, cuerno, boca · 0.93 = piel entre las escamas: por ahí corre su luz · 0.80 = escama · 0.70 = esmeralda · 0.58 = vitral de las alas · menos de 0.55 = brilla (alfa / 0.4 = fuerza)
// UV: en el ala, su lugar en el vitral; en lo demás, x = por dónde pasa la luz del corazón (0.1) a la boca (0.9), 0 = no pasa; y = un número al azar por pieza.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D vitral : filter_linear_mipmap, repeat_disable;
uniform int calidad = 0;
uniform vec3 luz_calida = vec3(1.0);                        // tinte de todo el cuerpo (furia, variantes)
uniform float fuerza_rim : hint_range(0.0, 1.5) = 0.30;
uniform vec3 rim_color : source_color = vec3(0.80, 0.95, 0.84);
uniform vec3 rebote : source_color = vec3(0.96, 1.0, 0.72);  // luz que devuelve el suelo
uniform float fuerza_rebote : hint_range(0.0, 1.0) = 0.62;
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;    // aviso de ataque
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;    // destello al recibir un golpe
uniform float fuerza_luz : hint_range(0.0, 3.0) = 1.0;      // lo que brilla: late, sube al atacar, se apaga al morir
uniform vec3 verde = vec3(0.10, 1.0, 0.38);                 // su luz
uniform float brasa : hint_range(0.0, 3.0) = 0.0;           // cuánto se le enciende la piel entre las escamas (furia, Corazón)
uniform float carga : hint_range(0.0, 1.2) = 0.0;           // por dónde va la luz que sube del corazón a la boca
uniform float cargando : hint_range(0.0, 3.0) = 0.0;        // y con cuánta fuerza
uniform float gema : hint_range(0.0, 1.0) = 0.0;            // se vuelve esmeralda entero (al morir)
uniform float calor : hint_range(0.0, 1.0) = 0.0;           // no lo usa: está para que monstruo3d.gd no se queje
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;        // se deshace en luz, de abajo hacia arriba
uniform float piedra : hint_range(0.0, 1.0) = 0.0;          // petrificado: gris y sin luz
uniform float piso = 0.0;
uniform float cerca = 0.0;                                  // lo que queda a menos de estos bloques de la cámara se deshace en puntitos (0 = nada)

varying vec3 pos_mundo;
varying float mira_arriba;

float azar(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float ruido(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(azar(i), azar(i + vec3(1, 0, 0)), f.x), mix(azar(i + vec3(0, 1, 0)), azar(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(azar(i + vec3(0, 0, 1)), azar(i + vec3(1, 0, 1)), f.x), mix(azar(i + vec3(0, 1, 1)), azar(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Lo que se ve adentro de una esmeralda: caras que se reflejan y cambian de lugar al moverse. n y v, en el mundo.
float jardin(vec3 n, vec3 v, float cual) {
	vec3 r = refract(-v, n, 0.64);
	float a = abs(fract(dot(r, vec3(1.9, 2.7, 1.3)) + cual) * 2.0 - 1.0);
	float b = abs(fract(dot(r, vec3(-2.3, 1.1, 3.1)) + cual * 1.7) * 2.0 - 1.0);
	return smoothstep(0.35, 0.95, a) * 0.6 + smoothstep(0.6, 1.0, b) * 0.6;
}

void vertex() {
	if (COLOR.a > 0.55 && COLOR.a < 0.62 && COLOR.g > 0.01) {      // el paño del flanco, plegado, pasa rozando el antebrazo: se adelanta un poco hacia la cámara
		vec3 ojo = (inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
		VERTEX += normalize(ojo - VERTEX) * 0.27 * COLOR.g;
	}
	pos_mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	mira_arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	if (cerca > 0.0) {
		float falta = length(VERTEX) / cerca;
		if (falta < 1.0 && fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715)))) > smoothstep(0.55, 1.0, falta)) {
			discard;
		}
	}
	float a = COLOR.a;
	vec3 n = normalize(NORMAL);
	float canto = 1.0 - clamp(dot(normalize(VIEW), n), 0.0, 1.0);
	float rim = pow(canto, 2.5) * (calidad >= 3 ? 0.0 : fuerza_rim * 0.45);
	float rb = fuerza_rebote * mix(1.0, 0.33, smoothstep(-0.2, 0.9, mira_arriba));
	float sube = cargando > 0.001 && UV.x > 0.01 && (a < 0.55 || a > 0.62) ? cargando * exp(-pow((UV.x - carga) * 7.0, 2.0)) : 0.0;
	METALLIC = 0.0;
	SPECULAR = calidad >= 2 ? 0.15 : 0.4;
	if (a < 0.55) {                                         // luz: costuras, ojos, corazón
		ALBEDO = COLOR.rgb * 0.17;
		ROUGHNESS = 0.8;
		float late = UV.x > 0.05 && UV.x < 0.2 ? 0.80 + 0.45 * pow(0.5 + 0.5 * sin(TIME * 2.6), 6.0) : 1.0;
		EMISSION = COLOR.rgb * (a / 0.4) * fuerza_luz * late * (1.0 + 0.35 * brasa) + COLOR.rgb * sube;
	} else if (a < 0.62) {                                  // vitral: deja pasar la luz del cielo
		vec3 c = texture(vitral, UV).rgb * COLOR.r;
		ALBEDO = c * luz_calida * 0.95;
		ROUGHNESS = 0.42;
		EMISSION = c * c * (0.55 + 0.9 * brasa * verde) + c * rebote * rb * 0.75 + rim_color * rim * 0.5;
	} else if (a < 0.76) {                                  // esmeralda
		vec3 v = (INV_VIEW_MATRIX * vec4(normalize(VIEW), 0.0)).xyz;
		vec3 nm = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz;
		float j = calidad >= 3 ? 0.4 : jardin(nm, v, UV.y);
		ALBEDO = COLOR.rgb * vec3(1.0, 1.0, 0.78) * luz_calida * (0.55 + 0.55 * j);
		ROUGHNESS = 0.14;
		SPECULAR = calidad >= 2 ? 0.3 : 0.75;
		EMISSION = COLOR.rgb * vec3(1.0, 1.0, 0.82) * (0.27 + 0.70 * j * j) + verde * (0.05 * j + 0.30 * brasa * (0.3 + j)) * fuerza_luz + vec3(0.62, 1.0, 0.78) * pow(canto, 3.0) * 0.40 + verde * sube * 0.5;
	} else {
		ALBEDO = COLOR.rgb * luz_calida;
		bool escama = a < 0.87;
		bool piel = !escama && a < 0.965;
		ROUGHNESS = escama ? 0.40 : (piel ? 0.55 : 0.75);
		METALLIC = escama ? 0.22 : 0.0;
		EMISSION = rim_color * rim + ALBEDO * rebote * rb;
		if (piel) {
			// corre en hilos, no en todo el fondo: parejo parecía manchas de leopardo
			float hilo = 1.0 - abs(2.0 * ruido(pos_mundo * 1.35 + vec3(0.0, -TIME * 0.35, 0.0)) - 1.0);
			EMISSION += verde * (min(brasa, 0.9) * (0.05 + 0.80 * smoothstep(0.84, 1.0, hilo)) + min(sube, 1.3) * (0.10 + 0.75 * smoothstep(0.76, 1.0, hilo)));
		} else if (sube > 0.001) {                          // la garganta se trasluce
			EMISSION += verde * sube * 0.45;
		}
		if (escama && brasa > 0.001) {                      // y las escamas de alrededor se alumbran con ellas
			float hilo = 1.0 - abs(2.0 * ruido(pos_mundo * 1.35 + vec3(0.0, -TIME * 0.35, 0.0)) - 1.0);
			EMISSION += verde * brasa * (0.05 + 0.22 * smoothstep(0.40, 0.98, hilo));
		}
	}
	float tope = max(max(EMISSION.r, EMISSION.g), EMISSION.b);      // muy fuerte se iba a celeste: se recorta sin cambiarle el color
	EMISSION *= tope > 1.12 ? 1.12 / tope : 1.0;
	if (gema > 0.001) {                                     // le entra desde el suelo y le sube por el cuerpo
		float g = smoothstep(0.0, 0.12, gema * 1.25 - ruido(pos_mundo * 1.1) * 0.25 - clamp((pos_mundo.y - piso) / 4.2, 0.0, 1.0) * 0.85);
		vec3 v = (INV_VIEW_MATRIX * vec4(normalize(VIEW), 0.0)).xyz;
		vec3 nm = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz;
		float j = jardin(nm, v, UV.y);
		vec3 e = vec3(0.05, 0.50, 0.26) * (0.55 + 0.45 * dot(COLOR.rgb, vec3(0.5)));
		ALBEDO = mix(ALBEDO, e * (0.55 + 0.55 * j), g);
		EMISSION = mix(EMISSION, e * (0.12 + 0.55 * j * j) + vec3(0.62, 1.0, 0.78) * pow(canto, 3.0) * 0.30, g) + verde * 1.6 * g * (1.0 - g) * 4.0 * 0.5;
		ROUGHNESS = mix(ROUGHNESS, 0.18, g);
		METALLIC *= 1.0 - g;
	}
	if (brillo_extra > 0.001) {
		EMISSION += mix(ALBEDO, verde, 0.35) * brillo_extra * 0.40;
	}
	if (flash_blanco > 0.001) {
		ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.45);
		EMISSION += vec3(0.86, 1.0, 0.92) * flash_blanco * 0.36;
	}
	if (piedra > 0.001) {
		float g = dot(COLOR.rgb, vec3(0.30, 0.55, 0.15));
		ALBEDO = mix(ALBEDO, vec3(0.10 + 0.30 * g), piedra);
		EMISSION *= 1.0 - 0.9 * piedra;
		ROUGHNESS = mix(ROUGHNESS, 0.95, piedra);
		METALLIC *= 1.0 - piedra;
	}
	if (disuelve > 0.001) {
		float corte = ruido(pos_mundo * 2.2) * 0.55 + ruido(pos_mundo * 7.0) * 0.20 + 0.25 * clamp((pos_mundo.y - piso) / 4.0, 0.0, 1.0);
		float d = disuelve * 1.08 - corte;
		if (d > 0.0) {
			discard;
		}
		EMISSION += verde * smoothstep(-0.10, 0.0, d) * 1.6;
	}
}
