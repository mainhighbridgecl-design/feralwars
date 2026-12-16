// Jefes elementales (juego3d/jefes/jefe_elemental.gd). Mismo look vóxel que voxel.gdshader (borde por cara, sombreado
// cálido/frío, rim) y además:
//   - anima cada parte en el propio vértice (aleteo, onda, giro, flota, cabeceo, llama, pulso, balanceo), con el
//     pivote y el eje que calcula herramientas/exportar_jefes.py
//   - los vóxeles muy brillantes y saturados (lava, ojos, runas, rayos, cristales) emiten luz y laten
//   - aparición: el jefe se materializa de abajo hacia arriba con un borde encendido del color de su elemento
//   - destello al recibir un golpe y "furia" (más brillo y todo se mueve más rápido)
//   - calidad: 0 = todo · 1 = menos pulso · 2 = menos rim y brillo · 3 = quieto y casi plano
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;

const float ANCHO_BORDE = 0.045;
// TAU ya viene en el lenguaje de shaders de Godot 4 (definirla otra vez no compila).

uniform int calidad = 0;
// --- animación de la parte
uniform int tipo = 0;                 // 0 quieto · 1 aleteo · 2 onda · 3 giro · 4 flota · 5 cabeceo · 6 llama · 7 pulso · 8 balanceo · 9 parpadeo
uniform vec3 pivote = vec3(0.0);
uniform vec3 eje = vec3(0.0, 1.0, 0.0);
uniform vec3 hacia = vec3(0.0, 1.0, 0.0);
uniform float largo = 1.0;
uniform float amp = 0.0;
uniform float frec = 0.0;
uniform float vel = 0.0;
uniform float fase = 0.0;
uniform float ritmo = 1.0;            // el script lo sube con la furia
uniform float tiempo = 0.0;           // reloj propio del jefe (así la furia acelera sin saltos)
uniform float fuerza_anim = 1.0;      // 0 = quieto (calidad 3, aparición)
// --- luz
uniform vec3 color_elemento : source_color = vec3(1.0, 0.6, 0.2);
uniform float brillo = 2.2;           // cuánto emiten los vóxeles encendidos
uniform float brillo_parte = 0.0;     // emisión pareja de toda la parte (llamas, rayos)
uniform float fuerza_rim : hint_range(0.0, 2.0) = 0.7;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float furia : hint_range(0.0, 1.0) = 0.0;
// --- aparición
uniform float aparicion : hint_range(0.0, 1.0) = 1.0;
uniform float alto_total = 4.0;

uniform vec3 luz_calida : source_color = vec3(1.10, 0.97, 0.82);
uniform vec3 sombra_fria : source_color = vec3(0.70, 0.84, 0.98);
uniform float saturacion : hint_range(0.0, 2.0) = 1.14;
uniform float contraste : hint_range(0.5, 1.8) = 1.08;
uniform float fuerza_borde : hint_range(0.0, 1.0) = 0.2;

varying vec3 normal_mundo;
varying vec3 pos_mundo;
varying vec3 pos_base;

vec3 rotar(vec3 v, vec3 k, float a) {
	float c = cos(a);
	float s = sin(a);
	return v * c + cross(k, v) * s + k * dot(k, v) * (1.0 - c);
}

float azar(vec3 p) {
	return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void vertex() {
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	pos_base = VERTEX;
	if (calidad < 3 && fuerza_anim > 0.001 && tipo != 0) {
		vec3 k = normalize(eje);
		vec3 rel = p - pivote;
		float d = clamp(dot(rel, normalize(hacia)) / max(largo, 0.01), 0.0, 1.0);
		float t = tiempo * ritmo;
		float onda = sin(t * frec * TAU + fase);
		float a_amp = amp * fuerza_anim * (1.0 + furia * 0.6);
		if (tipo == 1) {                                  // aleteo: la punta se dobla más que la raíz
			float a = a_amp * onda * (0.35 + 0.65 * d);
			p = pivote + rotar(rel, k, a);
			n = rotar(n, k, a);
		} else if (tipo == 8) {                           // balanceo rígido (brazos, guadaña, farol)
			float a = a_amp * onda;
			p = pivote + rotar(rel, k, a);
			n = rotar(n, k, a);
		} else if (tipo == 5) {                           // cabeceo: asiente y mira a los lados
			float a = a_amp * onda;
			float b = a_amp * 0.9 * sin(t * frec * TAU * 0.53 + fase + 1.3);
			vec3 r = rotar(rel, k, a);
			p = pivote + rotar(r, vec3(0.0, 1.0, 0.0), b);
			n = rotar(rotar(n, k, a), vec3(0.0, 1.0, 0.0), b);
		} else if (tipo == 2) {                           // onda que viaja de la raíz a la punta
			float w = sin(t * frec * TAU + fase - d * 4.0) * a_amp * largo * pow(d, 1.4);
			vec3 k2 = normalize(cross(normalize(hacia), k) + vec3(0.0001));
			float w2 = cos(t * frec * TAU * 0.7 + fase - d * 3.0) * a_amp * largo * pow(d, 1.6) * 0.5;
			p += k * w + k2 * w2;
		} else if (tipo == 3) {                           // giro continuo alrededor del eje
			float a = t * vel * fuerza_anim + fase;
			p = pivote + rotar(rel, k, a);
			n = rotar(n, k, a);
		} else if (tipo == 4) {                           // flota (cada trozo un poco desfasado)
			p.y += a_amp * sin(t * frec * TAU + fase + (pos_base.x + pos_base.z) * 0.9);
			p.x += a_amp * 0.4 * cos(t * frec * TAU * 0.7 + fase + pos_base.y * 0.7);
		} else if (tipo == 6) {                           // llama: tiembla y se estira
			float f = sin(t * frec * TAU * 3.0 + pos_base.y * 9.0 + pos_base.x * 5.0) * 0.5
					+ sin(t * frec * TAU * 5.1 + pos_base.z * 7.0) * 0.5;
			p += (k * f + vec3(0.0, abs(f) * 0.6, 0.0)) * a_amp * largo * (0.2 + d);
		} else if (tipo == 9) {                           // parpadeo: abierto casi siempre, se cierra rápido
			float periodo = 1.0 / max(frec, 0.01);
			float vuelta = t * frec + fase;
			float s_ = fract(vuelta) * periodo;
			float b = 1.0 - smoothstep(0.0, 0.11, abs(s_ - 0.3));
			if (mod(floor(vuelta), 3.0) == 1.0) {          // a veces parpadea dos veces seguidas
				b = max(b, 1.0 - smoothstep(0.0, 0.1, abs(s_ - 0.62)));
			}
			float a = amp * b;                            // sin fuerza_anim: el ojo parpadea siempre
			p = pivote + rotar(rel, k, a);
			n = rotar(n, k, a);
		} else if (tipo == 7) {                           // pulso: se ensancha y se encoge (campana de medusa)
			float s = onda * a_amp;
			p = pivote + rel * vec3(1.0 + s, 1.0 - s * 1.3, 1.0 + s);
		}
	}
	VERTEX = p;
	NORMAL = n;
	normal_mundo = normalize((MODEL_MATRIX * vec4(n, 0.0)).xyz);
	pos_mundo = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}

vec3 ajustar_color(vec3 c) {
	float lum = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(lum), c, saturacion);
	c = (c - 0.5) * contraste + 0.5;
	return clamp(c, 0.0, 1.0);
}

void fragment() {
	// --- aparición de abajo hacia arriba, vóxel por vóxel
	float borde_ap = 0.0;
	if (aparicion < 0.999) {
		vec3 celda = floor(pos_base * 14.0 + 0.001);
		float h = pos_base.y / max(alto_total, 0.1) + (azar(celda) - 0.5) * 0.14;
		float umbral = aparicion * 1.16 - 0.08;
		if (h > umbral) {
			discard;
		}
		borde_ap = 1.0 - smoothstep(0.0, 0.07, umbral - h);
	}

	vec3 n = normalize(normal_mundo);
	float arriba = clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 tono = mix(sombra_fria, luz_calida, arriba);
	vec3 c = COLOR.rgb * tono;

	vec2 f = fract(UV);
	vec2 e = min(f, 1.0 - f);
	float d = min(e.x, e.y);
	float fw = fwidth(d);
	float borde = 1.0 - smoothstep(ANCHO_BORDE - fw, ANCHO_BORDE + fw, d);
	c *= mix(1.0, 0.78, borde * fuerza_borde * (calidad >= 3 ? 0.45 : 1.0));
	c = ajustar_color(c);
	ALBEDO = c;
	ROUGHNESS = calidad >= 2 ? 0.9 : 0.7;
	SPECULAR = calidad >= 2 ? 0.12 : 0.3;

	// --- rim del color del elemento: el jefe se recorta del fondo
	float rim = pow(1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0), 2.2);
	float rim_mul = fuerza_rim * (calidad == 1 ? 0.8 : (calidad == 2 ? 0.5 : (calidad >= 3 ? 0.0 : 1.0)));
	vec3 emis = color_elemento * rim * rim_mul * (1.0 + furia * 0.8);

	// --- vóxeles encendidos
	float mx = max(COLOR.r, max(COLOR.g, COLOR.b));
	float mn = min(COLOR.r, min(COLOR.g, COLOR.b));
	float sat = (mx - mn) / max(mx, 0.001);
	float enc = smoothstep(0.82, 0.95, mx) * smoothstep(0.28, 0.5, sat) + smoothstep(0.93, 0.99, mn) * 0.5;
	enc = max(enc, brillo_parte);
	if (enc > 0.001 && calidad < 3) {
		float pulso = 1.0;
		if (calidad == 0) {
			pulso = 0.78 + 0.22 * sin(tiempo * ritmo * 2.6 + pos_base.y * 3.0 + pos_base.x * 1.7);
		}
		float b = brillo * (calidad == 2 ? 0.6 : 1.0) * (1.0 + furia * 0.9);
		emis += COLOR.rgb * enc * b * pulso;
	}
	// --- borde de la aparición
	emis += color_elemento * borde_ap * 5.0 + vec3(1.0) * borde_ap * borde_ap * 2.0;
	// --- golpe
	if (flash_blanco > 0.001) {
		ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco);
		emis += vec3(1.0) * flash_blanco * 1.8;
	}
	EMISSION = emis;
}
