// El bramido: un cono de ondas que sale de la boca. UV = (vuelta, 0 en la boca y 1 a lo lejos)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform float largo = 2.6;
uniform float abre = 1.15;
uniform float fuerza = 1.0;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void vertex() {
	float h = UV.y;
	float an = UV.x * 6.28318;
	float l = 1.0 - pow(1.0 - clamp(t / 0.22, 0.0, 1.0), 2.0);
	float r = 0.10 + abre * pow(h, 0.85) * (1.0 + 0.055 * sin(h * 26.0 - t * 46.0));
	VERTEX = vec3(sin(an) * r, cos(an) * r, h * largo * l);
}
void fragment() {
	float u = clamp(t / vida, 0.0, 1.0);
	float h = UV.y;
	float n = texture(ruido, vec2(UV.x * 3.0, h * 0.35 - t * 1.6)).g;
	float m = texture(ruido, vec2(UV.x * 2.0 + 0.4, h * 0.8 - t * 2.2)).b;
	float on = pow(0.5 + 0.5 * sin(h * 26.0 - t * 46.0 + (m - 0.5) * 3.0), 3.0);
	float a = (on * (0.35 + 0.75 * m) + smoothstep(0.62, 0.90, n) * 0.55) * smoothstep(0.0, 0.12, h) * pow(1.0 - h, 0.9) * (1.0 - smoothstep(0.45, 1.0, u)) * smoothstep(0.0, 0.08, u) * fuerza;
	a = clamp(a * 1.35, 0.0, 1.0) * 0.92;
	ALBEDO = mix(vec3(1.0, 0.40, 0.03), vec3(1.0, 0.90, 0.56), clamp(on * on, 0.0, 1.0)) * a;
	ALPHA = a * 0.80;
}
