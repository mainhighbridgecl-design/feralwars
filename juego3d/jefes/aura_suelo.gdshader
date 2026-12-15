// Aura en el suelo bajo el jefe: aro del color del elemento, runas que giran y ondas que salen del centro.
// Con modo_onda = true es la onda de choque del rugido (solo un aro que se desvanece).
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec3 color : source_color = vec3(1.0, 0.6, 0.2);
uniform float fuerza = 1.0;
uniform float tiempo = 0.0;
uniform bool modo_onda = false;

void fragment() {
	vec2 uv = UV * 2.0 - 1.0;
	float r = length(uv);
	if (r > 1.0) {
		discard;
	}
	float v;
	if (modo_onda) {
		v = smoothstep(0.12, 0.0, abs(r - 0.93)) * 1.8 + smoothstep(0.5, 0.0, abs(r - 0.8)) * 0.25;
	} else {
		float aro = smoothstep(0.05, 0.0, abs(r - 0.94)) * 1.4 + smoothstep(0.03, 0.0, abs(r - 0.86)) * 0.8;
		float ang = atan(uv.y, uv.x) / 6.28318;
		float runas = step(0.55, fract(ang * 28.0 + tiempo * 0.04)) * smoothstep(0.035, 0.0, abs(r - 0.9));
		float ondas = (0.5 + 0.5 * sin(r * 22.0 - tiempo * 2.4)) * pow(1.0 - r, 1.3) * 0.32;
		float centro = pow(1.0 - r, 2.5) * 0.55;
		v = aro + runas * 1.3 + ondas + centro;
	}
	ALBEDO = color * v * fuerza;
}
