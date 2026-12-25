// Los golpes de cuerno. forma: 0 = el barrido, una medialuna que cruza · 1 = la estocada, una punta que atraviesa · 2 = el aro del choque, mirando adelante.
// UV = (a lo largo, a lo ancho), de 0 a 1.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int forma = 0;
uniform float t = 0.0;
uniform float vida = 0.30;
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.13);
uniform vec3 claro : source_color = vec3(1.0, 0.95, 0.80);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void fragment() {
	float u = clamp(t / vida, 0.0, 1.0);
	float a = 0.0;
	float nu = 0.0;
	if (forma == 0) {
		float ca = 1.0 - pow(1.0 - min(u * 2.0, 1.0), 2.2);  // la punta de la medialuna
		float at = ca * 1.14 - UV.x;
		float he = texture(ruido, vec2(UV.y * 0.9, UV.x * 0.40 - t * 0.8)).g;
		float cola = smoothstep(-0.02, 0.03, at) * exp(-max(at, 0.0) * mix(0.9, 6.0, smoothstep(0.38, 1.0, u)));
		float cuerpo = smoothstep(0.0, 0.42, UV.y) * smoothstep(1.0, 0.90, UV.y);
		float queda = 1.0 - smoothstep(0.50, 1.0, u);
		nu = clamp(exp(-pow((UV.y - 0.86) / 0.10, 2.0)) * 1.15 + smoothstep(0.55, 0.95, he) * UV.y * 0.7, 0.0, 1.0) * cola * queda;
		a = cola * cuerpo * (0.42 + 0.75 * he) * queda + nu * 0.8;
	} else if (forma == 1) {
		float d = abs(UV.y * 2.0 - 1.0);
		float ca = 1.0 - pow(1.0 - min(u * 2.6, 1.0), 3.0);
		float w = (1.0 - UV.x) * 0.95 * smoothstep(0.0, 0.25, UV.x) + 0.02;
		float he = texture(ruido, vec2(UV.y * 1.2, UV.x * 0.5 - t * 2.2)).g;
		float hay = smoothstep(ca + 0.02, ca - 0.10, UV.x) * smoothstep(ca - 1.25 + u * 0.9, ca - 0.5 + u * 0.9, UV.x);
		nu = exp(-pow(d / (w * 0.30 + 0.02), 2.0)) * hay * (1.0 - smoothstep(0.50, 1.0, u));
		a = nu + smoothstep(w, w * 0.4, d) * hay * (0.25 + 0.7 * he) * (1.0 - smoothstep(0.35, 0.95, u));
	} else {
		vec2 p = UV * 2.0 - 1.0;
		float r = length(p);
		float f = mix(0.18, 0.92, 1.0 - pow(1.0 - u, 3.0));
		float n = texture(ruido, vec2(atan(p.y, p.x) * 0.6366, r * 0.4 - t)).b;
		nu = exp(-pow((r - f) / 0.030, 2.0)) * (1.0 - smoothstep(0.35, 0.95, u));
		a = nu + smoothstep(0.0, 0.05, f - r) * exp(-(f - r) * 6.5) * (0.20 + 0.65 * n) * (1.0 - smoothstep(0.20, 0.90, u));
	}
	a = clamp(a, 0.0, 1.0);
	ALBEDO = mix(color, claro, clamp(nu * 1.1, 0.0, 1.0)) * a;
	ALPHA = a * (forma == 0 ? 0.92 : 0.82);
}
