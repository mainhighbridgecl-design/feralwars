// La estela de algo que gira muy rápido, sobre un disco. modo: 0 = el copo (seis puntas corridas) · 1 = destello de rayos parejos, mirando a la cámara
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float fase = 0.0;
uniform float fuerza = 1.0;
uniform float tapa = 0.45;
uniform vec3 color : source_color = vec3(0.36, 0.76, 1.0);
uniform vec3 claro : source_color = vec3(1.0);
uniform float arco = 0.0;                                   // 1 = todos los colores
vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }
void vertex() {
	if (modo == 0) { UV = VERTEX.xz; }
	else {
		UV = VERTEX.xy * 2.0;
		vec3 o = MODEL_MATRIX[3].xyz;
		float e = length(MODEL_MATRIX[0].xyz);
		vec3 w = o + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * e;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	}
}
void fragment() {
	float r = length(UV);
	float an = atan(UV.x, UV.y);
	float a;
	float nu;
	if (modo == 0) {
		float g = fract((an - fase) / 6.28318 * 6.0);
		float cola = pow(g, 2.4);
		nu = cola * smoothstep(0.55, 0.92, r) * smoothstep(1.0, 0.94, r);
		a = (cola * 0.55 * smoothstep(0.10, 0.80, r) + nu * 0.7) * smoothstep(1.0, 0.95, r);
	} else {
		float ra = pow(0.5 + 0.5 * cos(an * 7.0 + fase), 6.0) * 0.6 + pow(0.5 + 0.5 * cos(an * 11.0 - fase * 1.7), 9.0) * 0.6;
		nu = exp(-r * r * 26.0);
		a = nu + ra * exp(-r * 3.4) * smoothstep(1.0, 0.55, r) + 0.35 * exp(-r * r * 7.0) * smoothstep(1.0, 0.6, r);
	}
	a = clamp(a * fuerza, 0.0, 1.0);
	vec3 c = mix(color, tono(an / 6.28318 + fase * 0.05 + r * 0.6), arco);
	ALBEDO = mix(c, claro, clamp(nu, 0.0, 1.0)) * a;
	ALPHA = a * tapa;
}
