// El fuego con cuerpo. modo: 0 = la bola que escupe, una gota de llamas (UV = vuelta, de la cabeza 0 a la cola 1) · 1 = el estallido, una esfera que crece y se deshace
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int modo = 0;
uniform float t = 0.0;
uniform float vida = 0.5;
uniform vec2 corre = vec2(0.2, 1.2);
uniform float fuerza = 1.0;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec3 blanco : source_color = vec3(1.0, 0.97, 0.76);
uniform vec3 claro : source_color = vec3(1.0, 0.76, 0.22);
uniform vec3 medio : source_color = vec3(1.0, 0.36, 0.06);
uniform vec3 hondo : source_color = vec3(0.62, 0.07, 0.05);
varying float n0;
varying vec3 su;
void vertex() {
	if (modo == 0) {
		float n = texture(ruido, vec2(UV.x * 2.0, UV.y * 0.7 - t * 2.6)).r - 0.5;
		n0 = n;
		VERTEX += NORMAL * n * (0.10 + 0.42 * UV.y);
		VERTEX.x += sin(UV.y * 7.0 - t * 26.0) * 0.13 * UV.y;
		VERTEX.y += cos(UV.y * 6.0 - t * 22.0) * 0.10 * UV.y;
	} else {
		float u = clamp(t / vida, 0.0, 1.0);
		float n = texture(ruido, VERTEX.xz * 0.35 + VERTEX.y * 0.21 + vec2(0.0, -t * 0.5)).r - 0.5;
		n0 = n;
		su = VERTEX;
		VERTEX = VERTEX * mix(corre.x, corre.y, 1.0 - pow(1.0 - u, 3.0)) * (1.0 + n * 0.45);
	}
}
vec3 rampa(float h) { return h > 0.75 ? mix(claro, blanco, (h - 0.75) * 4.0) : (h > 0.42 ? mix(medio, claro, (h - 0.42) * 3.03) : mix(hondo, medio, clamp(h * 2.4, 0.0, 1.0))); }
void fragment() {
	float de = abs(dot(normalize(VIEW), normalize(NORMAL)));
	float h;
	float a;
	if (modo == 0) {
		float n = texture(ruido, vec2(UV.x * 2.0 + 0.2, UV.y * 0.9 - t * 3.1)).b * 0.65 + texture(ruido, vec2(UV.x * 4.0, UV.y * 1.7 - t * 4.4)).g * 0.35;
		h = clamp((1.0 - UV.y) * 0.98 + (n - 0.5) * 0.95 + de * 0.30 - 0.12, 0.0, 1.0);
		a = smoothstep(0.10, 0.36, h) * smoothstep(0.0, 0.32, de + (1.0 - UV.y) * 0.10) * smoothstep(1.0, 0.86, UV.y);
	} else {
		float u = clamp(t / vida, 0.0, 1.0);
		vec3 ab = abs(su); ab = pow(ab, vec3(4.0)); ab /= ab.x + ab.y + ab.z;
		float n = dot(vec3(texture(ruido, su.zy * 0.7 + vec2(t * 0.6)).r, texture(ruido, su.xz * 0.7 + vec2(0.3, -t * 0.7)).r, texture(ruido, su.xy * 0.7 + vec2(0.7, -t * 0.8)).r), ab);
		n = n * 0.7 + 0.3 * dot(vec3(texture(ruido, su.zy * 1.9).b, texture(ruido, su.xz * 1.9).b, texture(ruido, su.xy * 1.9).b), ab);
		h = clamp(0.80 - u * 0.95 + (n - 0.5) * 1.5, 0.0, 1.0);
		a = smoothstep(u * 1.15 - 0.10, u * 1.15 + 0.16, n + 0.10) * mix(1.0, pow(1.0 - de, 0.7), smoothstep(0.1, 0.6, u));
	}
	a = clamp(a * fuerza, 0.0, 1.0);
	ALBEDO = rampa(h) * a;
	ALPHA = a * 0.72;
}
