// La piel, las piedras y el oro de Bastionte.
// El modelo lo escribe herramientas/bastionte.py (piel_suave.py):
//   COLOR.a: 1 = piel · 0.9 = mojado (ojos, lengua) · 0.8 = oro · 0.7 = piedra · 0.6 = mate (marfil, plumas, tela, musgo) · menos de 0.55 = brilla
//   UV  = (largo: 0 en la nariz, 1 en la cola · cuánto se enciende: 1 en las grietas, 0.6 en los marcos)
//   UV2 = (vuela: cuánto ondea sola, en bloques · grupo: 1 grietas, 2 marcos y adornos, 3 la costura del cuerno, 5 tela y flor, 6 el vigía)
// Los nombres comunes (calidad, brillo_extra, flash_blanco, disuelve) son los de facetado.gdshader.
shader_type spatial;
render_mode cull_back;

uniform int calidad = 0;
uniform vec3 oro_vivo : source_color = vec3(1.0, 0.70, 0.20);
uniform float oro : hint_range(0.0, 1.5) = 0.0;             // el oro encendido, parejo
uniform float cuerno : hint_range(0.0, 1.5) = 0.0;          // la costura del cuerno, aparte
uniform float ola : hint_range(0.0, 1.5) = 0.0;             // una ola de luz que corre por las grietas...
uniform float ola_x = -1.0;                                 // ...y por dónde va (0 la nariz, 1 la cola)
uniform float ola_ancho = 0.10;
uniform vec3 golpe = vec3(0.0);                             // dónde le pegaron, en el mundo
uniform float golpe_f : hint_range(0.0, 1.5) = 0.0;
uniform float apagado : hint_range(0.0, 1.0) = 0.0;         // desmayado: el oro pierde la luz
uniform float ondea : hint_range(0.0, 3.0) = 1.0;           // la bandera y la flor
uniform vec3 viento = vec3(0.0);                            // hacia dónde se la lleva
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;

varying float arriba;
varying vec3 lugar;
varying flat float duro;                                    // 0 = piel, que deja pasar la luz; 1 = piedra

void vertex() {
	float v = UV2.x * ondea;
	if (v > 0.0001 && calidad < 3) {
		float f = TIME * 5.2 - VERTEX.z * -24.0;
		if (UV2.y > 4.5) { VERTEX += vec3(sin(f), 0.30 * cos(f * 0.8 + 1.0), 0.0) * v + viento * UV2.x; }
	}
	lugar = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	duro = COLOR.a > 0.95 ? 0.0 : (COLOR.a > 0.85 ? 0.3 : (COLOR.a > 0.65 ? 1.0 : 0.55));
}

void fragment() {
	float a = COLOR.a;
	float borde = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	vec3 c = COLOR.rgb;
	float k = UV.y;
	float grupo = UV2.y;
	float cielo = smoothstep(-0.5, 0.9, arriba);
	METALLIC = 0.0;
	if (a < 0.55) {                                         // los brillos del ojo
		ALBEDO = c * 0.35;
		ROUGHNESS = 0.5;
		EMISSION = c * (a / 0.4);
	} else if (a < 0.65) {                                  // marfil, plumas, tela, musgo
		ALBEDO = c;
		ROUGHNESS = 0.62;
		SPECULAR = 0.25;
		EMISSION = c * mix(vec3(0.46, 0.40, 0.42), vec3(0.20, 0.20, 0.22), cielo);
	} else if (a < 0.75) {                                  // piedra: áspera, con el canto apenas encendido por el cielo
		ALBEDO = c;
		ROUGHNESS = 0.78;
		SPECULAR = 0.22;
		EMISSION = c * mix(vec3(0.40, 0.33, 0.44), vec3(0.17, 0.17, 0.21), cielo) + vec3(0.50, 0.55, 0.85) * pow(borde, 4.0) * (calidad < 3 ? 0.10 : 0.0);
	} else if (a < 0.85) {                                  // oro
		ALBEDO = c * mix(1.0, 0.62, apagado);
		ROUGHNESS = 0.33;
		METALLIC = 0.55;
		SPECULAR = 0.6;
		EMISSION = c * mix(0.46 + 0.40 * smoothstep(0.75, 1.0, UV.y), 0.16, apagado);          // las grietas, siempre un poco más claras
	} else if (a < 0.95) {
		ALBEDO = c;
		ROUGHNESS = 0.10;
		SPECULAR = 0.6;
		EMISSION = c * 0.62;
	} else {                                                // cuero: la luz se mete un poco; en el borde, un reflejo lila
		ALBEDO = c;
		ROUGHNESS = 0.52;
		SPECULAR = calidad >= 2 ? 0.16 : 0.32;
		EMISSION = c * mix(vec3(0.50, 0.38, 0.52), vec3(0.18, 0.17, 0.22), cielo);
		if (calidad < 3) { EMISSION += vec3(0.62, 0.52, 0.95) * pow(borde, 3.0) * 0.16; }
	}
	// el oro que se enciende
	if (k > 0.001) {
		float grieta = smoothstep(0.75, 1.0, k);
		float x = (UV.x - ola_x) / ola_ancho;
		float f = oro * mix(0.42, 1.0, grieta) + ola * exp(-x * x) * mix(0.7, 1.15, grieta);
		if (grupo > 2.5 && grupo < 3.5) { f = max(f, cuerno); }
		if (golpe_f > 0.001) { float d = distance(lugar, golpe) / 0.34; f += golpe_f * exp(-d * d); }
		f *= k * (1.0 - apagado);
		float reposo = grieta * 0.16 * (0.80 + 0.20 * sin(TIME * 1.6 + UV.x * 9.0)) * (1.0 - apagado);
		float lleno = clamp(f * 1.2, 0.0, 0.94);              // lo encendido casi no lleva color propio: si no, el sol lo quema en blanco
		ALBEDO = mix(ALBEDO, oro_vivo * 0.10, lleno);
		METALLIC *= 1.0 - lleno;
		EMISSION = mix(EMISSION + oro_vivo * reposo, oro_vivo * (0.86 + 0.26 * clamp(f, 0.0, 1.4)), lleno) + vec3(0.34, 0.32, 0.22) * smoothstep(0.85, 1.6, f);
	}
	if (brillo_extra > 0.001) { EMISSION += mix(c, vec3(1.0, 0.85, 0.55), 0.5) * brillo_extra * 0.55; }
	if (flash_blanco > 0.001) { ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.55); EMISSION += vec3(1.0, 0.94, 0.90) * flash_blanco * 0.40; }
	if (disuelve > 0.001) {
		float azar = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
		if (azar < disuelve) { discard; }
	}
}

// La luz directa llega a cero sola en el borde de la sombra (con la de Godot se ven los dientes de la sombra propia), y en la piel una parte se mete y
// no hace caso de la sombra. La piedra es dura: casi nada de eso.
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
