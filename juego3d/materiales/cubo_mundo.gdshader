shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

// Coordenadas absolutas para que el color continúe entre trozos, cubos y losas.
// UV2.x: 0 sólido, 1 agua, 2 lava, 3 adorno, 4 pradera, 5 tierra.
uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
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

// Cada semilla puede extenderse una casilla en X, en Z o en ambas.
// Se consultan las vecinas en coordenadas globales para cruzar las costuras.
float parches(vec2 p) {
	vec2 celda = floor(p);
	float h = hash21(celda);
	float izquierda = hash21(celda - vec2(1.0, 0.0));
	float atras = hash21(celda - vec2(0.0, 1.0));
	float activo = max(1.0 - step(0.135, h), 1.0 - step(0.085, izquierda));
	activo = max(activo, step(0.045, atras) * (1.0 - step(0.12, atras)));

	vec2 local = fract(p) - 0.5;
	vec2 ancho = vec2(0.44, 0.39) + 0.038 * fract(h * vec2(31.0, 59.0));
	vec2 borde = abs(local) - ancho;
	float d = max(borde.x, borde.y);
	float aa = clamp(max(fwidth(p.x), fwidth(p.y)) * 0.52, 0.006, 0.18);
	float interior = 1.0 - smoothstep(-aa, aa, d);
	float canto = smoothstep(-aa, aa, d) - smoothstep(0.022-aa, 0.022+aa, d);
	float relieve = (borde.x > borde.y ? local.x : local.y) * 1.5;
	return activo * (interior * (0.72 + 0.45 * fract(h * 47.0)) - canto * relieve);
}

void fragment() {
	vec3 c = COLOR.rgb;
	if (clase > 3.5) {
		vec2 p = pos_mundo.xz;
		if (clase < 4.5) {
			float onda = sin(dot(p, vec2(0.16, 0.21))) * sin(dot(p, vec2(-0.32, 0.13)));
			c *= 1.0 + 0.045 * onda;
		}
		vec3 tono = clase < 4.5 ? vec3(0.083, 0.069, 0.006) : -0.16 * c;
		c += tono * parches(p);
	} else if (clase > 1.5 && clase < 2.5) {
		EMISSION = c * 1.75;
	}
	// Pinceladas en coordenadas del mundo. Las paredes usan la altura
	// real para que los estratos continúen a través de los cortes de sector.
	if (clase < 0.5 || clase > 3.5) {
		vec3 n = abs(mat3(INV_VIEW_MATRIX) * NORMAL);
		vec2 cara = vec2(pos_mundo.x + pos_mundo.z, pos_mundo.y);
		vec2 uv = mix(cara * vec2(0.072,0.346),pos_mundo.xz * 0.109,n.y);
		float campo = texture(grano, (pos_mundo.xz+pos_mundo.y*0.24)*0.026).r-0.52;
		float veta = texture(grano, uv+campo*0.32).r-0.52;
		float pincel = texture(grano,uv*vec2(2.17,5.3)+0.14*veta).r-0.52;
		float roca = 1.0-n.y;
		float surco = smoothstep(0.12,0.3,-veta-0.31*pincel)*roca;
		c *= 1.0+campo*0.23+veta*(0.18+roca*0.12)+pincel*0.108;
		c *= mix(vec3(1.0),vec3(0.78,0.83,0.92),surco);
	}
	float distancia = min(min(bordes.x, bordes.y), min(bordes.z, bordes.w));
	float contacto = 1.0 - smoothstep(0.0, 0.65, distancia);
	ALBEDO = c * mix(vec3(1.0), vec3(0.71, 0.78, 0.88), contacto * contacto);
	ROUGHNESS = 1.0;
}
