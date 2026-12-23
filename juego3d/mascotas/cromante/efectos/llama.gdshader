// Llamas paradas en el suelo: cartelitos que giran hacia la cámara. INSTANCE_CUSTOM = (fase, cuándo prende, cuánto dura, ancho)
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float t = 0.0;
uniform float vida = 2.0;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec3 blanco : source_color = vec3(1.0, 0.96, 0.70);
uniform vec3 claro : source_color = vec3(1.0, 0.72, 0.18);
uniform vec3 medio : source_color = vec3(1.0, 0.32, 0.05);
uniform vec3 hondo : source_color = vec3(0.70, 0.08, 0.06);
varying vec4 k;
varying float viva;
void vertex() {
	k = INSTANCE_CUSTOM;
	float s = t - k.y;
	viva = smoothstep(0.0, 0.14, s) * (1.0 - smoothstep(k.z * 0.55, k.z, s));
	vec3 o = MODEL_MATRIX[3].xyz;
	float al = length(MODEL_MATRIX[1].xyz) * (0.35 + 0.65 * viva) * (0.88 + 0.12 * sin(t * 11.0 + k.x * 40.0));
	vec3 si = normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[3].xyz - o));
	vec3 w = o + si * VERTEX.x * al * k.w + vec3(0.0, (VERTEX.y + 0.5) * al, 0.0);
	w += si * sin(t * 7.0 + k.x * 30.0) * 0.10 * al * (VERTEX.y + 0.5);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	if (viva < 0.004) { VERTEX = vec3(0.0); }
}
void fragment() {
	float y = 1.0 - UV.y;
	float n = texture(ruido, vec2(UV.x * 0.55 + k.x, y * 0.50 - t * 1.25)).r * 0.6 + texture(ruido, vec2(UV.x * 1.3 + k.x * 3.0, y * 0.9 - t * 2.1)).b * 0.4;
	float x = abs(UV.x - 0.5 + (n - 0.5) * 0.42 * y) * 2.0;
	float w = 0.86 * sqrt(clamp(y * 5.0 + 0.10, 0.0, 1.0)) * pow(1.0 - y, 0.72);
	float d = (w - x) / 0.55 + (n - 0.55) * 0.9 * y;
	float a = smoothstep(0.0, 0.22, d) * viva * smoothstep(0.0, 0.05, y);
	float h = clamp(d * 1.05 + (1.0 - y) * 0.25, 0.0, 1.0);
	vec3 c = h > 0.75 ? mix(claro, blanco, (h - 0.75) * 4.0) : (h > 0.40 ? mix(medio, claro, (h - 0.40) * 2.86) : mix(hondo, medio, h * 2.5));
	ALBEDO = c * a;
	ALPHA = a * 0.62;
}
