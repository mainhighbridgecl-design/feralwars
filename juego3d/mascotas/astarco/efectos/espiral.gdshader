// Las cintas que se enroscan por donde pasó la flecha grande y se van abriendo. La malla trae UV = (a lo largo, a lo ancho).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 a = vec3(0.0);
uniform vec3 b = vec3(0.0, 0.0, 5.0);
uniform float t = 0.0;
uniform float dura = 0.35;                                  // cuánto tarda la punta en ir de a hasta b
uniform float dentro = 4.0;                                 // cuán rápido se apagan
uniform float radio = 0.25;
uniform float vueltas = 3.0;
uniform float fase = 0.0;
uniform float ancho = 0.10;
uniform vec3 color : source_color = vec3(1.0, 0.36, 0.28);
uniform vec3 claro : source_color = vec3(1.0, 0.92, 0.70);
varying float edad;
vec3 lugar(float u) {
	vec3 d = normalize(b - a);
	vec3 x = normalize(cross(d, vec3(0.0, 1.0, 0.01)));
	vec3 y = cross(x, d);
	float e = max(t - u * dura, 0.0);
	float g = fase + u * vueltas * 6.28318 - e * 6.0;
	return mix(a, b, u) + (x * cos(g) + y * sin(g)) * radio * (0.30 + 1.9 * (1.0 - exp(-e * 3.2))) * smoothstep(0.0, 0.08, u);
}
void vertex() {
	float u = UV.x;
	vec3 c = lugar(u);
	vec3 va = lugar(min(u + 0.01, 1.0)) - lugar(max(u - 0.01, 0.0));
	edad = t - u * dura;
	vec3 la = cross(va + vec3(0.00001), INV_VIEW_MATRIX[3].xyz - c);
	vec3 w = c + la / max(length(la), 0.00001) * (UV.y - 0.5) * ancho * (1.0 + edad * 1.2);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float d = abs(UV.y - 0.5) * 2.0;
	float q = step(0.0, edad) * exp(-max(edad, 0.0) * dentro) * smoothstep(0.0, 0.03, UV.x) * smoothstep(1.0, 0.96, UV.x);
	float al = smoothstep(1.0, 0.35, d) * q;
	ALBEDO = mix(color, claro, smoothstep(0.55, 0.0, d) * (0.35 + 0.65 * exp(-max(edad, 0.0) * 6.0))) * al;
	ALPHA = al * 0.80;
}
