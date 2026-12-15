shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

// Coordenadas absolutas para que el color continúe entre trozos, cubos y losas.
// UV2.x: 0 sólido, 1 agua, 2 lava, 3 adorno, 4 pradera.
varying vec3 pos_mundo;
varying float clase;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

// Distancia a cada borde activo en unidades de mundo. Interpolar las
// cuatro por separado evita diagonales falsas cuando hay dos orillas.
varying vec4 bordes;

void vertex() {
	float codigo = floor(UV2.y + 0.5);
	float ancho = floor(codigo / 16.0);
	vec4 mascara = mod(floor(codigo / vec4(1.0, 2.0, 4.0, 8.0)), 2.0);
	bordes = vec4(UV.x, ancho - UV.x, UV.y, ancho - UV.y) + (1.0 - mascara) * 64.0;
	pos_mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	clase = UV2.x;
}

void fragment() {
	vec3 c = COLOR.rgb;
	if (clase > 3.5) {
		vec2 p = pos_mundo.xz;
		float onda = sin(dot(p, vec2(0.16, 0.21))) * sin(dot(p, vec2(-0.32, 0.13)));
		c *= 1.0 + 0.045 * onda;
		// Motas aisladas, con posición y ancho variables dentro de cada sector.
		vec2 sector = p * 0.43;
		float h = hash21(floor(sector));
		vec2 centro = 0.3 + 0.4 * fract(h * vec2(41.0, 97.0));
		vec2 d = abs(fract(sector) - centro) - vec2(0.12 + h * 0.38, 0.13);
		float mota = (1.0 - step(0.19, h)) * (1.0 - smoothstep(-0.005, 0.012, max(d.x,d.y)));
		c += vec3(0.062, 0.044, 0.006) * mota;
	} else if (clase > 1.5 && clase < 2.5) {
		EMISSION = c * 1.75;
	}
	float distancia = min(min(bordes.x, bordes.y), min(bordes.z, bordes.w));
	float contacto = 1.0 - smoothstep(0.0, 0.65, distancia);
	ALBEDO = c * mix(vec3(1.0), vec3(0.71, 0.78, 0.88), contacto * contacto);
	ROUGHNESS = 1.0;
}
