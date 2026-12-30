shader_type spatial;
// Una sombra con cuerpo (los clones del Husky siberiano): su misma figura, de noche, con el contorno encendido. Se deshace de los pies hacia arriba.
render_mode blend_mix, unshaded, cull_back, depth_prepass_alpha, shadows_disabled, fog_disabled;

uniform vec3 noche : source_color = vec3(0.10, 0.12, 0.30);
uniform vec3 borde : source_color = vec3(0.30, 1.0, 0.62);
uniform float alfa : hint_range(0.0, 1.0) = 1.0;
uniform float suyo : hint_range(0.0, 1.0) = 0.35;           // cuánto se le ven sus colores (la bufanda, la cara blanca)
uniform float abre : hint_range(0.0, 1.0) = 0.0;            // 1 = ya no queda nada

varying vec3 pm;
varying float arriba;

float azar(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }

void vertex() {
	pm = VERTEX;
	arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	float canto = 1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0);
	vec3 c = mix(noche, COLOR.rgb * 0.80, suyo) * (0.78 + 0.34 * arriba);
	ALBEDO = c + borde * (pow(canto, 2.4) * 0.80 + 0.05);
	ALPHA = alfa;
	if (abre > 0.001) {
		float queda = azar(floor(pm * 10.0)) * 0.55 + clamp(pm.y / 1.75, 0.0, 1.0) * 0.45;
		if (queda < abre * 1.02) {
			discard;
		}
		ALBEDO += borde * smoothstep(0.12, 0.0, queda - abre) * 0.8;
	}
}
