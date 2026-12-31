// El dragón de la ulti del Tigre y de la Pantera Muay Thai (arte3d/monstruos/tigre_muay_thai/dragon.glb): de fuego o de rayo, con luz propia.
// Los colores ya vienen para una pantalla sin resplandor: el más claro es el blanco. Salen de RAMPAS en herramientas/muay_thai_dragon_juego.py.
// UV = (dónde queda a lo largo del cuerpo, cuánto ondea) · COLOR = (calor en fuego, calor en rayo, qué parte es, su momento propio).
// Qué parte es: 0 escama · 0,25 cuerpo · 0,5 cresta y melena · 1 ojos, dientes y boca (ésos no cambian).
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform float rayo : hint_range(0.0, 1.0) = 0.0;
uniform float piso = -10000.0;                            // lo que queda más abajo que esto no se dibuja: se mete en la tierra
uniform float desde = -100.0;                             // lo que todavía no salió (más atrás que esto en el cuerpo) no se dibuja
uniform float deshace : hint_range(0.0, 1.0) = 0.0;       // 1 = ya no queda nada

varying float alto;

vec3 de_fuego(float x) {
	vec3 c = vec3(0.0685, 0.0033, 0.0018);
	c = mix(c, vec3(0.2051, 0.0080, 0.0024), clamp((x - 0.00) / 0.12, 0.0, 1.0));
	c = mix(c, vec3(0.5395, 0.0284, 0.0030), clamp((x - 0.12) / 0.14, 0.0, 1.0));
	c = mix(c, vec3(0.8550, 0.1274, 0.0060), clamp((x - 0.26) / 0.16, 0.0, 1.0));
	c = mix(c, vec3(1.0000, 0.3231, 0.0176), clamp((x - 0.42) / 0.18, 0.0, 1.0));
	c = mix(c, vec3(1.0000, 0.5647, 0.0685), clamp((x - 0.60) / 0.20, 0.0, 1.0));
	c = mix(c, vec3(1.0000, 0.8148, 0.2961), clamp((x - 0.80) / 0.20, 0.0, 1.0));
	c = mix(c, vec3(1.0000, 0.9647, 0.7913), clamp((x - 1.00) / 0.30, 0.0, 1.0));
	return c;
}

vec3 de_rayo(float x) {
	vec3 c = vec3(0.0033, 0.0052, 0.0648);
	c = mix(c, vec3(0.0065, 0.0176, 0.2086), clamp((x - 0.00) / 0.12, 0.0, 1.0));
	c = mix(c, vec3(0.0103, 0.0704, 0.5520), clamp((x - 0.12) / 0.14, 0.0, 1.0));
	c = mix(c, vec3(0.0232, 0.2384, 0.8714), clamp((x - 0.26) / 0.16, 0.0, 1.0));
	c = mix(c, vec3(0.0976, 0.4793, 1.0000), clamp((x - 0.42) / 0.18, 0.0, 1.0));
	c = mix(c, vec3(0.3050, 0.7157, 1.0000), clamp((x - 0.60) / 0.20, 0.0, 1.0));
	c = mix(c, vec3(0.6445, 0.8879, 1.0000), clamp((x - 0.80) / 0.20, 0.0, 1.0));
	c = mix(c, vec3(1.0000, 1.0000, 1.0000), clamp((x - 1.00) / 0.30, 0.0, 1.0));
	return c;
}

float azar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void vertex() {
	// las llamas del lomo, la melena y los bigotes serpentean
	VERTEX += UV.y * vec3(sin(TIME * 9.0 + UV.x * 3.1) * 0.55, cos(TIME * 8.0 + UV.x * 2.6) * 0.60, sin(TIME * 7.0 + UV.x * 2.1) * 0.25);
	alto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

void fragment() {
	if (alto < piso || UV.x < desde || azar(vec2(COLOR.a, 3.7)) < deshace) {
		discard;
	}
	float z = UV.x;
	float cambia = COLOR.b > 0.8 ? 0.0 : 0.11;
	float corre = sin(z * 2.3 + TIME * 13.0) * 0.5 + sin(z * 5.1 + TIME * 21.0) * 0.3 + sin(z * 0.9 + TIME * 7.0) * 0.35;      // el calor va de la cabeza a la cola
	float x = mix(COLOR.r, COLOR.g, rayo) * 1.3 + corre * cambia;
	if (COLOR.b < 0.1) {
		x += 0.34 * pow(1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0), 2.2);      // de costado los bordes arden más
		float salta = floor(TIME * 22.0);
		x += rayo * 0.55 * step(0.965, azar(vec2(COLOR.a, salta * 0.137)));      // escamas que se encienden solas
	}
	float q = (z + fract(TIME * 1.9) * 13.0) / 0.45;
	x += rayo * 0.40 * exp(-q * q) * step(0.01, cambia);      // y una descarga que lo recorre
	ALBEDO = mix(de_fuego(x), de_rayo(x), rayo);
}
