// Una pared redonda que corre hacia afuera. dibujo: 0 = el empujón de aire y polvo del pisotón · 1 = la muralla del rugido, con sus almenas.
// La malla trae UV = (vuelta de 0 a 1, altura de 0 a 1).
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int dibujo = 0;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform vec2 corre = vec2(0.2, 2.25);
uniform float tarda = 0.55;
uniform vec2 alto = vec2(0.42, 0.16);
uniform float abre = 0.22;                                  // cuánto se inclina hacia afuera
uniform float fuerza = 1.0;
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.13);
uniform vec3 claro : source_color = vec3(1.0, 0.90, 0.60);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
void vertex() {
	float u = clamp(t / tarda, 0.0, 1.0);
	float r = mix(corre.x, corre.y, 1.0 - (1.0 - u) * (1.0 - u)) + abre * UV.y * mix(alto.x, alto.y, u);
	float a = UV.x * 6.28318;
	VERTEX = vec3(sin(a) * r, 0.03 + UV.y * mix(alto.x, alto.y, u), cos(a) * r);
}
void fragment() {
	float h = UV.y;
	float u = clamp(t / vida, 0.0, 1.0);
	float q = (1.0 - smoothstep(0.42, 1.0, u)) * smoothstep(0.0, 0.10, u) * fuerza;
	vec3 c;
	float a;
	if (dibujo == 0) {
		float n = texture(ruido, vec2(UV.x * 5.0, h * 0.45 - t * 1.1)).b * 0.6 + texture(ruido, vec2(UV.x * 11.0 + 0.3, h * 0.30 - t * 1.7)).g * 0.5;
		a = clamp(pow(1.0 - h, 1.25) * (0.30 + 1.05 * n) * q, 0.0, 1.0);
		float pie = exp(-h * 9.0) * q;
		c = mix(color, claro, clamp(pie * 1.1, 0.0, 1.0)) * a;
		a *= 0.88;
	} else {
		float v = UV.x * 20.0;
		float g = abs(fract(v) - 0.5) * 2.0;                 // 0 en el medio de la almena
		float tope = mix(0.60, 1.0, smoothstep(0.60, 0.56, g));
		float muro = smoothstep(tope, tope - 0.03, h);
		float canto = smoothstep(tope - 0.13, tope - 0.05, h) * muro;
		float lado = smoothstep(0.42, 0.52, g) * smoothstep(0.62, 0.58, g) * step(0.56, h) * muro;
		float fila = h * 5.0;                                // los ladrillos
		float junta = max(smoothstep(0.86, 0.97, fract(fila)), smoothstep(0.92, 0.98, fract(v * 2.0 + 0.5 * mod(floor(fila), 2.0))));
		float n = texture(ruido, vec2(UV.x * 6.0, h * 0.5 - t * 0.9)).b;
		float lleno = muro * (0.34 + 0.30 * n) * mix(1.0, 0.45, h) + junta * muro * 0.22;
		a = clamp(max(lleno, max(canto, lado) * 0.95) * q, 0.0, 1.0);
		c = mix(color, claro, clamp(max(canto, lado) * 0.85 + junta * 0.2, 0.0, 1.0)) * a;
		a *= 0.86;
	}
	ALBEDO = c;
	ALPHA = a;
}
