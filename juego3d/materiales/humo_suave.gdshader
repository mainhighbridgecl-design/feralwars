// El humo del gato negro (juego3d/habilidades/recetas_negro.gd). Cada bocanada son bolas facetadas: con la luz de siempre parecían piedras o uvas. Aquí todas las caras
// reciben casi la misma luz, como si miraran para arriba: así se juntan en una sola nube.
shader_type spatial;
render_mode cull_back, diffuse_lambert_wrap, specular_disabled;

uniform vec3 tinte = vec3(1.0);
uniform vec3 propia = vec3(0.0);                            // la luz que da sola

void fragment() {
	vec3 arriba = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 c = COLOR.rgb * tinte;
	float g = dot(c, vec3(0.30, 0.55, 0.15));
	c *= mix(1.0, dot(tinte, vec3(0.30, 0.55, 0.15)) * 0.30 / max(g, 0.01), 0.55);      // menos diferencia entre lo claro y lo oscuro
	NORMAL = normalize(mix(normalize(NORMAL), arriba, 0.82));
	ALBEDO = c;
	ROUGHNESS = 1.0;
	EMISSION = propia + c * 0.18;
}
