// Criaturas facetadas de alta calidad (León del Alba y las que vengan). Las escribe herramientas/prismas.py (escribir_juego):
// una sola malla con esqueleto, el color de cada cara en el vértice y, en el alfa, de qué es la cara:
//   1 = pelo o piel · 0.8 = metal · menos de 0.55 = brilla (alfa / 0.4 = fuerza)
// Usa los mismos nombres que voxel.gdshader (calidad, brillo_extra, flash_blanco, fuerza_rim, luz_calida), así monstruo3d.gd
// la maneja igual que a los demás. Los colores ya vienen medidos para la luz del juego (el sol multiplica por 2 lo que ilumina).
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform int calidad = 0;
uniform vec3 luz_calida = vec3(1.0);                        // tinte de todo el cuerpo (furia, variantes)
uniform float fuerza_rim : hint_range(0.0, 1.5) = 0.30;
uniform vec3 rim_color : source_color = vec3(1.0, 0.80, 0.50);
uniform vec3 rebote : source_color = vec3(1.0, 0.86, 0.66);   // luz tibia que devuelve el suelo: sin ella el pelaje en sombra se ve gris
uniform float fuerza_rebote : hint_range(0.0, 1.0) = 0.62;  // en lo que mira al suelo o al costado; lo que mira al cielo recibe un tercio
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;    // aviso de ataque
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;    // destello al recibir un golpe
uniform float fuerza_luz : hint_range(0.0, 3.0) = 1.0;      // lo que brilla: late, sube al atacar, se apaga al morir
uniform float calor : hint_range(0.0, 1.0) = 0.0;           // envuelto en fuego (embestida)
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;        // al morir se deshace en luz, de abajo hacia arriba
uniform float piedra : hint_range(0.0, 1.0) = 0.0;          // petrificado: gris y sin luz
uniform float piso = 0.0;                                   // altura del suelo donde murió
uniform float cerca = 0.0;                                  // lo que queda a menos de estos bloques de la cámara se deshace en puntitos (0 = nada): los efectos que le saltan encima al jugador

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

void vertex() {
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
	float rim = pow(1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0), 2.5);
	METALLIC = 0.0;
	SPECULAR = calidad >= 2 ? 0.15 : 0.4;
	if (a < 0.55) {                                         // luz: casi nada de color propio, todo en la emisión
		ALBEDO = COLOR.rgb * 0.17;
		ROUGHNESS = 0.8;
		EMISSION = COLOR.rgb * (a / 0.4) * fuerza_luz;
	} else {
		ALBEDO = COLOR.rgb * luz_calida;
		ROUGHNESS = a < 0.9 ? 0.38 : 0.8;
		METALLIC = a < 0.9 ? 0.35 : 0.0;
		EMISSION = rim_color * rim * (calidad >= 3 ? 0.0 : fuerza_rim * 0.45) + ALBEDO * rebote * fuerza_rebote * mix(1.0, 0.33, smoothstep(-0.2, 0.9, mira_arriba));
	}
	if (calor > 0.001) {
		float llama = ruido(pos_mundo * 3.2 - vec3(0.0, TIME * 5.0, 0.0));
		EMISSION += vec3(1.0, 0.34, 0.05) * calor * (rim * 0.9 + 0.35 * llama * llama);
	}
	if (brillo_extra > 0.001) {
		EMISSION += mix(ALBEDO, vec3(1.0, 0.72, 0.32), 0.45) * brillo_extra * 0.55;
	}
	if (flash_blanco > 0.001) {
		ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.55);          // sin borrar el dibujo: a un jefe le pegan todo el tiempo
		EMISSION += vec3(1.0, 0.94, 0.84) * flash_blanco * 0.42;
	}
	if (piedra > 0.001) {
		float g = dot(COLOR.rgb, vec3(0.30, 0.55, 0.15));
		ALBEDO = mix(ALBEDO, vec3(0.10 + 0.30 * g), piedra);
		EMISSION *= 1.0 - 0.9 * piedra;
		ROUGHNESS = mix(ROUGHNESS, 0.95, piedra);
		METALLIC *= 1.0 - piedra;
	}
	if (disuelve > 0.001) {
		float corte = ruido(pos_mundo * 5.0) * 0.55 + ruido(pos_mundo * 14.0) * 0.20 + 0.25 * clamp((pos_mundo.y - piso) / 1.6, 0.0, 1.0);
		float d = disuelve * 1.08 - corte;
		if (d > 0.0) {
			discard;
		}
		EMISSION += vec3(1.0, 0.70, 0.28) * smoothstep(-0.10, 0.0, d) * 1.6;
	}
}
