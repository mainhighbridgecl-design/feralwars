// Lo que deja ver a través en las criaturas facetadas (el soplido del Lobo feroz, el resplandor del escudo del Gallo espartano): la malla
// "PielVelos" que escribe herramientas/prismas.py (escribir_juego con velos). El color y cuánto tapa vienen en el vértice. No recibe luz ni
// hace sombra; de canto se nota un poco más que de frente, y así se lee la forma.
shader_type spatial;
render_mode blend_mix, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float cuanto : hint_range(0.0, 2.0) = 1.0;
uniform float cerca = 0.0;                                  // lo que queda a menos de estos bloques de la cámara se va borrando (0 = nada)

void fragment() {
	float canto = 1.0 - abs(dot(normalize(VIEW), normalize(NORMAL)));
	ALBEDO = COLOR.rgb;
	ALPHA = clamp(COLOR.a * cuanto * mix(0.65, 1.5, canto * canto), 0.0, 1.0);
	if (cerca > 0.0) {
		ALPHA *= smoothstep(0.55, 1.0, length(VERTEX) / cerca);
	}
}
