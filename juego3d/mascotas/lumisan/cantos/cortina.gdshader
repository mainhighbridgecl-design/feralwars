// El borde visto desde el costado: una cortina baja y translúcida justo sobre el límite. Vida: rayos de luz · Maná: oleaje con cresta de espuma ·
// Viento: hebras que pasan volando. Así el alcance se entiende también con la cámara a ras de suelo, detrás del jugador.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "comun.gdshaderinc"
uniform int canto = 0;                                      // 0 Vida · 1 Maná · 2 Viento
uniform float alto = 0.62;
uniform sampler2D dibujo : filter_linear_mipmap, repeat_enable;
varying float h;
varying float v;
void vertex() {
	v = UV.x;
	h = UV.y;
	vec2 q = VERTEX.xz * radio * smoothstep(0.0, 1.0, abre);
	VERTEX = vec3(q.x, relieve(q) + 0.02 + h * alto, q.y);
}
void fragment() {
	float av = fract(v - angulo0 / VUELTA);
	float hace = clamp(edad / dura, 0.0, 1.0) - av;
	float cola = smoothstep(-0.006, 0.004, hace) * exp(-max(hace, 0.0) * 9.0);
	float aguja = exp(-pow(hace * VUELTA * radio / 0.050, 2.0)) * pow(1.0 - h, 0.45) + exp(-pow(hace * VUELTA * radio / 0.22, 2.0)) * (1.0 - h) * 0.35;
	float on = exp(-pow((pulso_t - 0.80) / 0.13, 2.0));     // el pulso llega al borde
	float th = v * VUELTA;                                  // las ondas dan un número entero de vueltas: si no, se ve un corte donde se juntan las puntas
	vec3 c = vec3(0.0);
	float t = 0.0;
	if (canto == 0) {
		float rayo = 0.5 + 0.5 * sin(th * round(radio * 2.3) + sin(th * round(radio * 0.9) + TIME * 0.5) * 2.0 + TIME * 0.7);
		rayo *= 0.5 + 0.5 * sin(th * round(radio * 5.1) - TIME * 0.9);
		float cae = pow(1.0 - h, 1.7);
		float luz = cae * clamp(0.18 + 0.40 * rayo + 0.45 * on + 0.45 * cola, 0.0, 1.0);
		c = mix(color, claro, 0.35 * cae) * luz;
		t = luz * 0.72;
	} else if (canto == 1) {
		float cresta = 0.40 + 0.10 * sin(th * round(radio * 1.9) + TIME * 2.3) + 0.075 * sin(th * round(radio * 3.7) - TIME * 3.1) + 0.04 * sin(th * round(radio * 7.3) + TIME * 4.0) + 0.42 * on + 0.22 * cola;
		float dentro = smoothstep(cresta + 0.02, cresta - 0.02, h);
		float red = texture(dibujo, vec2(v * round(VUELTA * radio * 0.30), h * 0.28 - TIME * 0.05)).r;
		float espuma = exp(-pow((h - cresta) / 0.045, 2.0));
		c = mix(hondo, color, 0.35 + 0.65 * h / max(cresta, 0.1)) * dentro * 0.66 + color * red * dentro * 0.35;
		c = mix(c, claro, min(1.0, espuma * 0.95));
		t = max(dentro * 0.66, espuma * 0.90);
	} else {
		float g1 = texture(dibujo, vec2(v * 7.0 - TIME * 0.75 + h * 0.35, h * 0.55 + 0.1)).r;
		float g2 = texture(dibujo, vec2(v * 5.0 - TIME * 0.50 + h * 0.20, h * 0.80 + 0.5)).r;
		float cae = pow(1.0 - h, 0.75);
		float hebra = clamp((g1 * 0.95 + g2 * 0.55) * cae * (0.85 + 0.6 * on + 0.6 * cola), 0.0, 1.0);
		float bajo = pow(1.0 - h, 2.6) * 0.42;
		c = mix(color, claro, 0.20 + 0.45 * hebra) * hebra + color * bajo * (1.0 - hebra);
		t = max(hebra * 0.86, bajo);
	}
	c += claro * aguja * 0.95;                              // la aguja, parada sobre el borde
	t = max(t, aguja * 0.65);
	float q = (1.0 - fin) * smoothstep(0.0, 0.25, abre);
	ALBEDO = c * q;
	ALPHA = clamp(t * q, 0.0, 1.0);
}
