// La marca de Saeta: su huella dentro de un aro que gira, encima de la cabeza del marcado. Mira siempre a la cámara.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float vida = 6.0;
uniform float tam = 0.6;
uniform float golpe = 9.0;                                  // segundos desde que le pegaron
const vec3 ORO = vec3(1.0, 0.70, 0.14);
const vec3 CREMA = vec3(1.0, 0.92, 0.66);
float raya(vec2 p, vec2 a, vec2 b, float r0, float r1) { vec2 d = b - a; float h = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0); return length(p - a - d * h) - mix(r0, r1, h); }
void vertex() {
	float u = clamp(t / 0.22, 0.0, 1.0) - 1.0;
	float s = (1.0 + 2.9 * u * u * u + 1.9 * u * u) * (1.0 - smoothstep(vida - 0.25, vida, t)) * (1.0 + 0.45 * exp(-golpe * 9.0));
	vec3 c = MODEL_MATRIX[3].xyz + vec3(0.0, 0.04 * sin(t * 3.0), 0.0);
	vec3 w = c + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * tam * s + normalize(INV_VIEW_MATRIX[3].xyz - c) * 0.25;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	float r = length(p);
	float f = fwidth(r) * 1.2 + 0.004;
	float an = atan(p.x, p.y);
	float ar = smoothstep(f, -f, abs(r - 0.82) - 0.055) * smoothstep(0.12, 0.17, abs(fract((an + t * 1.5) / 6.28318 * 3.0) - 0.5));
	float fi = smoothstep(f, -f, abs(r - 0.66) - 0.014);
	vec2 q = p * 1.12 + vec2(0.0, 0.05);
	float d = min(min(raya(q, vec2(0.0, -0.10), vec2(0.0, 0.46), 0.050, 0.034), min(raya(q, vec2(0.0, -0.10), vec2(-0.34, 0.26), 0.050, 0.030), raya(q, vec2(0.0, -0.10), vec2(0.34, 0.26), 0.050, 0.030))), raya(q, vec2(0.0, -0.10), vec2(0.0, -0.42), 0.050, 0.026));
	float hu = smoothstep(f, -f, d);
	float luz = clamp(ar + fi * 0.8 + hu, 0.0, 1.0);
	float ne = smoothstep(0.075, 0.0, max(d, 0.0)) * (1.0 - hu) + smoothstep(0.13, 0.04, abs(r - 0.82)) * (1.0 - ar);      // un borde oscuro, para que se lea sobre el pasto y sobre el cielo
	float vivo = 0.90 + 0.10 * sin(t * 7.0) + 0.6 * exp(-golpe * 8.0);
	ALBEDO = mix(vec3(0.16, 0.07, 0.02) * ne * 0.45, mix(ORO, CREMA, hu * 0.80 + 0.25) * vivo * 1.12, luz);
	ALPHA = clamp(luz * 0.80 + ne * 0.45, 0.0, 1.0);
}
