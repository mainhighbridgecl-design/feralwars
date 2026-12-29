// La cruz de luz del Paladín en el suelo (juego3d/habilidades/recetas_paladin.gd, gran_cruz): los cuatro brazos crecen desde él, con el canto encendido y rombos que corren hacia
// las puntas. Va en un plano de `lado` x 2 bloques; las medidas son las de la habilidad: lo que se ve es donde pega.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.62, 0.16);
uniform vec3 nucleo : source_color = vec3(1.0, 0.95, 0.76);
uniform float alcance = 5.0;                                // de su centro a la punta de cada brazo
uniform float ancho = 2.2;
uniform float lado = 6.0;                                   // medio plano
uniform float avance : hint_range(0.0, 1.0) = 1.0;
uniform float late : hint_range(0.0, 1.0) = 0.0;            // el latido de cada golpe
uniform float alfa : hint_range(0.0, 1.0) = 1.0;

float caja(vec2 p, vec2 b) {
	vec2 d = abs(p) - b;
	return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0 * lado;
	float h = ancho * 0.5;
	float largo = max(h, alcance * avance);
	float d = min(caja(p, vec2(h, largo)), caja(p, vec2(largo, h)));
	float dentro = 1.0 - smoothstep(-0.03, 0.03, d);
	float canto = exp(-abs(d) * 9.0);
	float hilo = exp(-abs(d + 0.24) * 26.0);
	vec2 q = abs(p.x) > abs(p.y) ? p.yx : p;                  // q.y: a lo largo del brazo
	float r = abs(q.y);
	float brazo = smoothstep(h * 1.02, h * 1.3, r) * dentro;
	float paso = fract((r - TIME * 1.7) / 1.25);
	float rombo = abs(abs(q.x) / (h * 0.62) + abs(paso - 0.5) * 2.0 - 0.92);
	float dibujo = (1.0 - smoothstep(0.03, 0.13, rombo)) * brazo;
	float rueda = exp(-abs(length(p) - h * 0.80) * 20.0) + 0.7 * exp(-abs(length(p) - h * 0.46) * 24.0);
	float rayos = smoothstep(0.55, 1.0, cos(atan(p.y, p.x) * 8.0)) * smoothstep(h * 0.46, h * 0.52, length(p)) * (1.0 - smoothstep(h * 0.72, h * 0.80, length(p)));
	float luz = dentro * (0.20 + 0.42 * late) + canto * (0.75 + 0.60 * late) + hilo * 0.55 + dibujo * 0.55 + rueda * 0.75 + rayos * 0.6;
	luz *= 1.0 - 0.45 * smoothstep(largo * 0.70, largo, r);
	float a = clamp(luz * alfa, 0.0, 1.0);
	ALBEDO = mix(color, nucleo, clamp(canto * 0.75 + dibujo * 0.4 + rueda * 0.6 + late * 0.35, 0.0, 1.0)) * a;
	ALPHA = a * 0.72;
}
