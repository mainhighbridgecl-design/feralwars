// Un ser de luz que se deja ver a través (el león que ruge en juego3d/habilidades/recetas_leon.gd): caras planas con su color en el vértice, el canto encendido,
// y vetas de luz que suben. Lo primero que se dibuja (el cráneo) tapa lo que queda detrás: no se le ven las tripas.
// COLOR.a: 1 = cuerpo · menos de .55 = lo que brilla (ojos, dientes no).
shader_type spatial;
render_mode blend_mix, unshaded, cull_back, depth_draw_always, shadows_disabled, fog_disabled;

uniform vec3 tinte : source_color = vec3(1.0, 0.72, 0.26);
uniform vec3 borde : source_color = vec3(1.0, 0.93, 0.62);
uniform float alfa : hint_range(0.0, 1.0) = 0.9;
uniform float pinta : hint_range(0.0, 1.0) = 0.35;           // cuánto manda el tinte sobre el color de la pieza
uniform float cuerpo : hint_range(0.0, 1.0) = 0.70;         // qué tan tapado se ve de frente: 1 = macizo
uniform float realce : hint_range(0.5, 3.0) = 1.0;          // para las piezas oscuras (los tablones), que de luz se verían café
uniform float abre : hint_range(0.0, 1.0) = 0.0;            // se deshace: 1 = ya no queda nada

varying vec3 pm;

float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void vertex() {
	pm = VERTEX;
	VERTEX += NORMAL * abre * abre * 0.35;
}

void fragment() {
	float canto = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	float vetas = 0.5 + 0.5 * sin(pm.y * 13.0 - TIME * 9.0 + sin(pm.x * 7.0) * 1.3);
	vec3 c = COLOR.rgb;
	if (COLOR.a < 0.55) {
		float k = clamp(pinta * 2.0 - 1.0, 0.0, 1.0);            // con mucho tinte, también lo que brilla
		ALBEDO = mix(c * 1.6, tinte * dot(c, vec3(0.45, 0.45, 0.2)) * 0.95, k);
		ALPHA = alfa * (1.0 - abre);
	} else {
		c = mix(c, tinte * dot(c, vec3(0.45, 0.45, 0.2)) * 1.5, pinta);
		ALBEDO = c * realce * (0.80 + 0.22 * vetas) + borde * pow(canto, 2.2) * 0.85;
		ALPHA = clamp(alfa * mix(cuerpo, 1.0, canto), 0.0, 1.0);
		if (abre > 0.001 && azar(floor(pm.xy * 11.0) + floor(pm.zz * 11.0)) < abre * 1.15) {
			discard;
		}
	}
}
