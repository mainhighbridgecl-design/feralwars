// Una cáscara de luz que se infla y se va. modo: 0 = todos los colores (el final del prisma) · 1 = nácar en escamas (cuando se esconde o aparece) · 2 = un color
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 0.5;
uniform vec2 corre = vec2(0.2, 1.4);
uniform float fuerza = 1.0;
uniform vec3 color : source_color = vec3(1.0);
uniform sampler2D celdas : filter_linear_mipmap, repeat_enable;
varying vec3 su;
vec3 tono(float h) { vec3 q = 0.5 + 0.5 * cos(6.2832 * (h + vec3(0.0, 0.3333, 0.6667))); return q * q * (3.0 - 2.0 * q) * 0.94 + 0.06; }
void vertex() { su = VERTEX; float u = clamp(t / vida, 0.0, 1.0); VERTEX *= mix(corre.x, corre.y, 1.0 - pow(1.0 - u, 3.0)); }
void fragment() {
	float u = clamp(t / vida, 0.0, 1.0);
	float f = 1.0 - abs(dot(normalize(VIEW), normalize(NORMAL)));
	vec4 ce = texture(celdas, vec2(atan(su.x, su.z) * 0.32, su.y * 0.55));
	float an = atan(su.x, su.z) / 6.28318;
	float a;
	vec3 c;
	if (modo == 0) { a = (pow(f, 1.8) + 0.30 * smoothstep(0.35, 0.0, ce.g)) * (1.0 - smoothstep(0.35, 1.0, u)); c = mix(tono(su.y * 0.5 + an - t * 1.2), vec3(1.0), pow(f, 5.0) * 0.6); }
	else if (modo == 1) { a = (pow(f, 1.5) * 0.7 + 0.8 * (1.0 - smoothstep(0.02, 0.16, ce.g))) * step(u, ce.r * 0.7 + 0.3) * (1.0 - smoothstep(0.5, 1.0, u)); c = mix(vec3(0.95, 0.92, 1.0), tono(ce.r + su.y), 0.45); }
	else { a = pow(f, 2.0) * (1.0 - smoothstep(0.25, 1.0, u)); c = mix(color, vec3(1.0), pow(f, 4.0) * 0.7); }
	a = clamp(a * fuerza, 0.0, 1.0);
	ALBEDO = c * a;
	ALPHA = a * 0.5;
}
