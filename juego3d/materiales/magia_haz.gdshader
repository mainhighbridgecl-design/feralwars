// Un haz de luz que se suma a lo que tapa: más fuerte abajo, y se pierde hacia arriba y hacia los bordes. La malla va de 0 a 1 de alto (alto = false: parejo, para el viento).
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 color = vec3(0.6, 0.2, 0.05);
uniform bool alto = true;
varying float h;
void vertex() {
	h = clamp(VERTEX.y, 0.0, 1.0);
}
void fragment() {
	float canto = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.3);
	vec3 suma = color * (alto ? pow(1.0 - h, 1.7) * mix(0.25, 1.0, canto) : 1.0);      // cuánto aclara lo de atrás, tal como se ve en pantalla
	ALBEDO = pow(suma, vec3(2.2));                                                     // el juego (gl_compatibility) lo pasa a pantalla antes de sumarlo
}
