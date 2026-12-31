// Llamas pegadas a un personaje (malla «furia» de herramientas/maine_coon_juego.py): se mueven con el pelo y con la hoja, y acá se alargan y se acortan.
// UV = (altura en la llama 0..1, cuánto se aparta del medio -1..1) · UV2 = (capa: 0 afuera, 1, 2 adentro · momento propio 0..1).
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

uniform float fuerza : hint_range(0.0, 1.0) = 0.0;          // 0 = apagadas
uniform bool tenidas = false;                               // de otro color que el del modelo: el fuego del Rottweiler es del color de sus hachas (recetas_yunta.gd)
uniform vec3 capas[3];
uniform vec3 punta = vec3(0.93, 0.16, 0.03);

varying float largo;

float onda(float t, float f) { return 0.5 + 0.5 * sin(t * 6.2831853 + f * 6.2831853); }

void vertex() {
	float t = TIME * (1.7 + 0.7 * fract(UV2.y * 7.31));
	largo = fuerza * (0.50 + 0.32 * onda(t, UV2.y) + 0.18 * onda(t * 2.3, UV2.y * 3.7));
	float u = UV.x;
	VERTEX += vec3(sin(TIME * 9.0 + UV2.y * 40.0 + u * 3.5), 0.0, cos(TIME * 7.7 + UV2.y * 23.0 + u * 3.0)) * 0.028 * u * u;      // la punta serpentea
}

float perfil(float x) { return clamp(0.35 + 3.4 * x, 0.0, 1.0) * pow(max(0.0, 1.0 - x), 0.75); }

void fragment() {
	float x = UV.x / max(largo, 0.001);
	if (x >= 1.0 || abs(UV.y) > perfil(x) * (0.55 + 0.45 * fuerza)) {
		discard;
	}
	vec3 c = tenidas ? capas[clamp(int(UV2.x + 0.5), 0, 2)] : COLOR.rgb;
	ALBEDO = mix(c, punta, smoothstep(0.35, 1.0, x) * (UV2.x > 1.5 ? 0.25 : 0.75)) * 1.12;
}
