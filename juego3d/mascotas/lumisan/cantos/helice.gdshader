// Lo que recibe un aliado: cintas que le suben girando por el cuerpo (Vida y Maná) o que le dan vueltas a los pies (Viento).
// La malla trae UV = (a lo largo, a lo ancho) y COLOR.r = cuál de las cintas es.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t : hint_range(0.0, 1.0) = 0.0;
uniform float alto = 1.7;
uniform float ancho = 0.075;
uniform float r0 = 0.62;
uniform float r1 = 0.36;
uniform float vueltas = 1.35;
uniform bool pies = false;
uniform vec3 color : source_color = vec3(0.13, 0.85, 0.42);
uniform vec3 claro : source_color = vec3(0.80, 1.0, 0.78);
varying float ve;
void vertex() {
	float u = UV.x;
	float an = (COLOR.r + u * vueltas + t * (pies ? 1.4 : 0.55)) * 6.28318;
	float r = mix(r0, r1, u);
	float ca = t * 1.55;                                    // la punta de la cinta
	float w = ancho * sin(3.14159 * clamp(u * 0.96 + 0.02, 0.0, 1.0));
	float y = pies ? 0.07 + 0.30 * u + 0.05 * sin(an * 2.0) : alto * u;
	VERTEX = vec3(cos(an) * r, y + (UV.y - 0.5) * 2.0 * w, sin(an) * r);
	ve = smoothstep(ca - 0.62, ca - 0.12, u) * (1.0 - smoothstep(ca - 0.03, ca, u)) * (1.0 - smoothstep(0.72, 1.0, t));
}
void fragment() {
	float d = abs(UV.y * 2.0 - 1.0);
	float cu = exp(-d * d * 3.0) * (1.0 - smoothstep(0.75, 1.0, d));
	float nu = exp(-d * d * 22.0);
	float a = clamp(ve * (cu * 0.95 + nu * 0.60), 0.0, 1.0);
	ALBEDO = mix(color, claro, 0.25 + 0.7 * nu) * a;
	ALPHA = a * 0.70;
}
