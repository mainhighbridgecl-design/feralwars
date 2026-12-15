shader_type spatial;
render_mode world_vertex_coords;

// Datos por bloque: altura de raíz, fase, altura total, tipo de movimiento.
void vertex() {
	float t = TIME;
	float fase = INSTANCE_CUSTOM.y;
	float altura = INSTANCE_CUSTOM.z;
	float tipo = INSTANCE_CUSTOM.w;
	float brisa = sin(t*1.72 + fase) + 0.35*sin(t*3.13 + fase*1.7);
	if (tipo > 1.5) {
		float caida = fract(t*0.175 + fase);
		vec3 centro = MODEL_MATRIX[3].xyz;
		VERTEX = centro + (VERTEX-centro)*smoothstep(0.0,0.09,caida)*(1.0-smoothstep(0.84,1.0,caida));
		VERTEX += vec3(0.98*caida + 0.46*brisa, -altura*caida, 0.39*cos(4.0*t+fase));
	} else {
		float h = clamp((VERTEX.y-INSTANCE_CUSTOM.x)/altura,0.0,1.0);
		float fuerza = tipo > 0.5 ? h*h*0.15 : h*0.063;
		VERTEX.xz += vec2(1.0,0.33)*fuerza*brisa;
	}
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.92;
}
