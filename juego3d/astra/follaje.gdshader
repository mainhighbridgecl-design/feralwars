shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform vec3 jugador;
uniform float viento = 0.35;
uniform bool junco = false;
void vertex() {
	vec3 p = MODEL_MATRIX[3].xyz;
	float altura = smoothstep(0.0, junco ? 1.7 : 4.4, VERTEX.y);
	float fase = dot(p.xz, vec2(0.61, 0.31));
	float onda = sin(TIME * 1.9 + fase) + 0.32 * sin(TIME * 4.1 + fase * 1.7);
	vec2 empuje = vec2(0.12, 0.04) * onda * viento;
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
