// La luz de los hechizos del Esfinge (juego3d/habilidades/recetas_esfinge.gd): llamas, rayos, filos de hielo. De un solo color por pieza, sin sombra ni niebla, y con
// las caras apenas distintas según adónde miran, para que se lean las facetas.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
uniform vec3 color = vec3(1.0, 0.36, 0.03);                 // lineal, con su fuerza ya puesta
varying float faceta;
void vertex() {
	faceta = 0.88 + 0.20 * normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz + vec3(0.0001)).y;
}
void fragment() {
	ALBEDO = color * faceta;
}
