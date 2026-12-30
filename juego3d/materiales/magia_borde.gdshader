// Luz que se suma según el canto: una burbuja apenas se ve de frente y brilla en el borde (Escudo de luz, Barrera sagrada, Santuario). al_medio = al revés: fuerte al medio y
// perdida hacia los lados, para el resplandor de un rayo. Los usa juego3d/habilidades/recetas_angora.gd.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 color = vec3(0.8, 0.56, 0.18);
uniform bool al_medio = false;
void fragment() {
	float de_frente = abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALBEDO = color * (al_medio ? pow(de_frente, 2.2) : 0.05 + 0.95 * pow(1.0 - de_frente, 2.6));      // en gl_compatibility esto es, tal cual, lo que se le suma a lo de atrás
}
