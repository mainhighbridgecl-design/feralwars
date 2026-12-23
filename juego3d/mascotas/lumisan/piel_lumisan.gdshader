// La piel de Lumisán: blanda y mojada, con la luz del canto corriéndole por el cuerpo.
// El modelo lo escribe herramientas/piel_suave.py:
//   COLOR.a: 1 = piel · 0.9 = mojado (ojos, lengua) · 0.8 = metal · menos de 0.55 = brilla (alfa / 0.4 = fuerza)
//   UV  = (largo: 0 en la nariz, 1 en la punta de la cola · canta: cuánto se enciende con el canto)
//   UV2 = (vuela: cuánto ondea sola, en bloques · par: 0 el cuerpo, 1 a 3 su par de branquias, de arriba a abajo)
// Los nombres comunes (calidad, brillo_extra, flash_blanco) son los de facetado.gdshader.
shader_type spatial;
render_mode cull_back;

uniform int calidad = 0;
uniform vec3 color_1 : source_color = vec3(0.74, 0.46, 1.0);    // el par de arriba: Viento
uniform vec3 color_2 : source_color = vec3(0.30, 0.68, 1.0);    // el del medio: Maná
uniform vec3 color_3 : source_color = vec3(0.30, 0.95, 0.55);   // el de abajo: Vida
uniform vec3 listo = vec3(1.0);                             // 1 = ese canto está listo; 0 = descansando (su perla se apaga)
uniform float canta : hint_range(0.0, 1.0) = 0.0;           // está cantando
uniform int par_canta = 0;                                  // cuál (1, 2 o 3)
uniform float nota : hint_range(0.0, 1.5) = 0.0;            // golpe de la última nota
uniform float nota_t = 9.0;                                 // segundos desde esa nota: la luz baja por el cuerpo
uniform float ondea : hint_range(0.0, 3.0) = 1.0;           // flecos y aletas
uniform vec3 viento = vec3(0.0);                            // hacia dónde se los lleva al nadar
uniform float brillo_extra : hint_range(0.0, 3.0) = 0.0;
uniform float flash_blanco : hint_range(0.0, 1.0) = 0.0;
uniform float disuelve : hint_range(0.0, 1.0) = 0.0;

varying float arriba;

vec3 del_par(float p) { return p < 1.5 ? color_1 : (p < 2.5 ? color_2 : color_3); }
float listo_par(float p) { return p < 1.5 ? listo.x : (p < 2.5 ? listo.y : listo.z); }

void vertex() {
	float v = UV2.x * ondea;
	if (v > 0.0001 && calidad < 3) {
		float f = TIME * 2.3 + UV.x * 15.0 + VERTEX.y * 5.0 + UV2.y * 1.7;
		VERTEX += vec3(sin(f), 0.45 * cos(f * 0.83 + 1.0), 0.55 * sin(f * 0.71 + VERTEX.x * 7.0)) * v + viento * UV2.x;
	}
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	float a = COLOR.a;
	float borde = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	vec3 c = COLOR.rgb;
	float k = UV.y;
	float par = UV2.y;
	METALLIC = 0.0;
	if (a < 0.55) {                                         // brillos del ojo y pecas de oro
		ALBEDO = c * 0.35;
		ROUGHNESS = 0.5;
		EMISSION = c * (a / 0.4) * (0.80 + 0.20 * sin(TIME * 1.7 + UV.x * 40.0));
	} else if (a < 0.95) {
		ALBEDO = c;
		ROUGHNESS = a < 0.85 ? 0.34 : 0.10;
		METALLIC = a < 0.85 ? 0.45 : 0.0;
		SPECULAR = 0.6;
		EMISSION = c * (a < 0.85 ? 0.42 : 0.75);
	} else {
		// piel: la luz se mete un poco y vuelve rosada; los bordes, tornasolados
		ALBEDO = c;
		ROUGHNESS = 0.46;
		SPECULAR = calidad >= 2 ? 0.2 : 0.42;
		vec3 torna = 0.5 + 0.5 * cos(6.2832 * (vec3(0.0, 0.33, 0.62) + borde * 0.75 + UV.x * 1.4));
		float fino = pow(borde, 2.6);
		EMISSION = c * vec3(1.0, 0.80, 0.84) * mix(0.52, 0.20, smoothstep(-0.3, 0.9, arriba));
		if (calidad < 3) {
			EMISSION += mix(vec3(1.0, 0.62, 0.72), torna, 0.35 + 0.45 * smoothstep(0.35, 0.9, k)) * fino * 0.34;
		}
	}
	// lo que canta
	vec3 suyo = par > 0.5 ? del_par(par) : del_par(float(par_canta));
	float es = par > 0.5 ? (int(par + 0.5) == par_canta ? 1.0 : 0.0) : 1.0;
	if (k > 0.001) {
		float perla = smoothstep(0.90, 1.0, k);
		float sube = exp(-pow((UV.x - nota_t * 1.45) / 0.085, 2.0)) * step(nota_t, 1.2);
		if (par > 0.5) {                                    // en calma cada punta guarda apenas su color
			float g = listo_par(par);
			float punta = pow(k, 5.0);
			ALBEDO = mix(ALBEDO, suyo * 0.60, punta * mix(0.15, 0.62, g));
			EMISSION += suyo * punta * 0.30 * g * (0.75 + 0.25 * sin(TIME * 1.9 + par * 2.1));
		} else if (perla > 0.0) {
			EMISSION += vec3(1.0, 0.90, 0.86) * perla * 0.16;
		}
		float f = canta * es * k * k * (par > 0.5 ? 0.85 + 0.75 * nota : 0.12 + 0.30 * nota * (1.0 - UV.x) + 1.15 * sube + 0.55 * perla);
		float lleno = clamp(f * 1.15, 0.0, 0.94);              // lo que se enciende casi no lleva color propio: si no, el sol lo quema en blanco
		ALBEDO = mix(ALBEDO, suyo * 0.10, lleno);
		EMISSION = mix(EMISSION, suyo * (0.72 + 0.26 * clamp(f, 0.0, 1.4)), lleno) + vec3(0.30, 0.34, 0.36) * smoothstep(0.95, 1.7, f);
	}
	if (brillo_extra > 0.001) { EMISSION += mix(c, vec3(0.55, 0.85, 1.0), 0.5) * brillo_extra * 0.55; }
	if (flash_blanco > 0.001) { ALBEDO = mix(ALBEDO, vec3(1.0), flash_blanco * 0.55); EMISSION += vec3(1.0, 0.92, 0.94) * flash_blanco * 0.42; }
	if (disuelve > 0.001) {
		float azar = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
		if (azar < disuelve) { discard; }
	}
}

// La luz sobre una piel blanda. Con la envolvente de Godot, la sombra propia corta la luz de golpe donde la superficie se da vuelta y se le ven los
// dientes (párpados, papada). Acá la luz directa llega a cero sola en ese borde, y lo que se mete en la piel casi no hace caso de la sombra.
void light() {
	float nl = dot(NORMAL, LIGHT);
	float directa = 0.74 * max(nl, 0.0) * smoothstep(-0.10, 0.45, nl);
	float entra = 0.20 * exp(-pow((nl - 0.12) / 0.30, 2.0));
	float pasa = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, 0.80) : ATTENUATION;
	DIFFUSE_LIGHT += (vec3(directa * ATTENUATION) + vec3(1.0, 0.86, 0.88) * entra * pasa) * LIGHT_COLOR / PI;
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
