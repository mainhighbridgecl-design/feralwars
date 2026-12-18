shader_type spatial;
// Hoja de libro que se da vuelta. La malla es un plano en XZ con x de 0 (lomo) a ancho (borde).
// giro: 0 = acostada a la derecha, PI = acostada a la izquierda. curva: cuánto se comba al pasar.
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D frente : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D dorso : source_color, filter_linear_mipmap, repeat_disable;
uniform float giro = 0.0;
uniform float curva = 0.85;
uniform float ancho = 1.0;
uniform float alto_reposo = 0.0;
uniform float lomo = 0.12;        // sombra del pliegue del lomo
uniform vec3 tinte = vec3(1.0);   // para atenuar las hojas de abajo
uniform float brillo_borde = 0.0; // para la tapa: el borde dorado brilla un poco

varying float v_s;

void vertex() {
	float s = clamp(VERTEX.x, 0.0, ancho);
	v_s = s / ancho;
	float a = giro;
	float c = curva * sin(a) / ancho;
	float x;
	float y;
	float th = a + c * s;
	if (abs(c) < 0.0005) {
		x = s * cos(a);
		y = s * sin(a);
	} else {
		x = (sin(th) - sin(a)) / c;
		y = (cos(a) - cos(th)) / c;
	}
	VERTEX = vec3(x, y + alto_reposo, VERTEX.z);
	NORMAL = vec3(-sin(th), cos(th), 0.0);
	TANGENT = vec3(cos(th), sin(th), 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec4 col;
	if (FRONT_FACING) {
		col = texture(frente, UV);
	} else {
		col = texture(dorso, vec2(1.0 - UV.x, UV.y));
	}
	// sombra del lomo: más honda cuando la hoja está acostada
	float acostada = abs(cos(giro));
	float sombra = mix(1.0, smoothstep(0.0, lomo, v_s) * 0.55 + 0.45, acostada);
	// la hoja que pasa se oscurece un poco en la parte que mira lejos de la vela
	float pasa = sin(giro) * 0.18;
	vec3 c3 = col.rgb * tinte * sombra * (1.0 - pasa * (1.0 - v_s));
	ALBEDO = c3;
	ROUGHNESS = 0.86;
	SPECULAR = 0.25;
	EMISSION = col.rgb * brillo_borde;
}
