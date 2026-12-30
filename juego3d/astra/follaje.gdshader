shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform vec3 jugador;
uniform float viento = 0.35;
uniform bool junco = false;
void vertex() {
	vec3 p = MODEL_MATRIX[3].xyz;
	float altura = smoothstep(0.0, junco ? 1.7 : 4.4, VERTEX.y);
	vec2 empuje = hierba_mira(p,TIME)*(0.135+0.11*viento);
	if (junco) {
		vec2 d = p.xz - jugador.xz;
		empuje += d * (1.0 - smoothstep(0.3, 1.55, length(d))) * 0.85;
	}
	VERTEX += (transpose(mat3(MODEL_MATRIX)) * vec3(empuje.x, 0.0, empuje.y)) * altura;
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
