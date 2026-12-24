// Lo transparente de las criaturas facetadas: nubes, focos de luz, humo de colores. El color va en el vértice y, en el alfa, cuánto tapa
// (lo escribe herramientas/pulpo_juego.py, malla «PielVelos»). Más marcado en el borde, para que se lea la forma.
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, unshaded, shadows_disabled;

void fragment() {
	float rim = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	ALBEDO = COLOR.rgb * mix(1.0, 1.25, rim * rim);
	ALPHA = clamp(COLOR.a * mix(0.72, 1.25, rim), 0.0, 1.0);
}
