// Lo que pasa en el suelo, sobre un disco que sigue el relieve. dibujo: 0 = el piso roto en placas y pegado con oro (pisotón) · 1 = un aro que corre ·
// 2 = flechas hacia adentro («mírenme a mí») · 3 = hilos de oro que vuelven a él. UV = de -1 a 1 en el disco.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform int dibujo = 1;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform float radio = 2.3;                                  // el del disco, en bloques
uniform vec2 corre = vec2(0.2, 2.25);                       // de qué radio a qué radio va el frente...
uniform float tarda = 0.55;                                 // ...y en cuánto
uniform float ancho = 0.16;
uniform float frente = -2.0;                                // > -1: solo la parte de adelante (coseno del ángulo)
uniform float fuerza = 1.0;
uniform vec3 color : source_color = vec3(1.0, 0.60, 0.13);
uniform vec3 claro : source_color = vec3(1.0, 0.90, 0.60);
uniform vec3 hondo : source_color = vec3(0.17, 0.10, 0.18);
uniform sampler2D mapa : filter_linear_mipmap, repeat_disable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;

float va(float s) { float u = clamp(s / tarda, 0.0, 1.0); return mix(corre.x, corre.y, 1.0 - (1.0 - u) * (1.0 - u)); }

void vertex() { UV = VERTEX.xz; VERTEX = vec3(VERTEX.x * radio, VERTEX.y, VERTEX.z * radio); }

void fragment() {
	float r = length(UV) * radio;
	float an = atan(UV.x, UV.y);
	vec2 af = UV / max(length(UV), 0.0001);
	vec3 c = vec3(0.0);
	float a = 0.0;
	if (dibujo == 0) {
		vec4 m = texture(mapa, UV * 0.5 + 0.5);
		float cu = m.a * radio;
		float abre = smoothstep(cu - 0.02, cu + 0.10, va(t));
		float llena = smoothstep(cu - 0.02, cu + 0.16, va(t - 0.085));
		float calor = exp(-max(va(t - 0.085) - cu, 0.0) * 0.75) * exp(-max(t - 0.50, 0.0) * 2.4);
		float queda = 1.0 - smoothstep(vida * 0.50, vida * 0.86, t + 0.22 * vida * m.b);
		float rota = m.g * abre * queda;
		float placa = step(0.02, m.b) * abre * queda * (0.07 + 0.15 * m.b);
		a = clamp(rota * 0.80 + placa, 0.0, 1.0);
		c = hondo * a;
		float o = m.r * llena * queda;
		vec3 tono = mix(color * 0.85, mix(color, claro, 0.80), clamp(calor * 1.5, 0.0, 1.0));
		float halo = m.g * (1.0 - m.r) * llena * queda * calor * 0.8;
		c = mix(c, tono, clamp(o + halo * 0.55, 0.0, 1.0));
		a = max(a, max(o, halo * 0.6));
		float on = exp(-pow((r - va(t)) / 0.12, 2.0)) * (1.0 - smoothstep(tarda * 0.75, tarda * 1.05, t));      // la cresta que va abriendo
		c += claro * on * 0.40; a = max(a, on * 0.35);
	} else if (dibujo == 1) {
		float f = va(t);
		float n = texture(ruido, vec2(an * 0.9549, r * 0.35 - t * 0.6)).r;
		float d = (f - r) / ancho;
		float cola = smoothstep(-0.10, 0.02, d) * exp(-max(d, 0.0) * 2.1) * (0.45 + 0.75 * n);
		float filo = exp(-pow(d / 0.16, 2.0));
		float q = (1.0 - smoothstep(vida * 0.35, vida, t)) * smoothstep(frente - 0.25, frente + 0.15, af.y) * fuerza;
		a = clamp((cola * 0.75 + filo) * q, 0.0, 1.0);
		c = mix(color, claro, clamp(filo * 0.9, 0.0, 1.0)) * a;
		a *= 0.80;
	} else if (dibujo == 2) {
		float n = 12.0;                                      // doce filas de flechas que corren hacia él
		float g = fract(an / 6.28318 * n + 0.5) - 0.5;
		float w = g / n * 6.28318 * r;
		float u = t / vida;
		float s = (r + abs(w) * 0.9 + t * 2.3) / 0.46;
		float punta = smoothstep(0.10, 0.17, fract(s)) * smoothstep(0.56, 0.49, fract(s)) * smoothstep(0.17, 0.13, abs(w));
		float don = smoothstep(corre.y, corre.y - 0.45, r) * smoothstep(0.70, 1.05, r);
		float q = smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.55, 1.0, u)) * fuerza;
		a = clamp(punta * don * q, 0.0, 1.0);
		c = mix(color, claro, 0.35) * a;
		a *= 0.85;
	} else {
		float u = clamp(t / vida, 0.0, 1.0);                 // espirales de oro que se cierran sobre sus pies
		float s = fract(an / 6.28318 * 5.0 + r * 0.55 + t * 0.9);
		float hilo = exp(-pow((s - 0.5) / (0.045 + 0.05 * texture(ruido, UV * 0.8).r), 2.0));
		float lim = mix(corre.y * 1.15, corre.x, u * u);
		float don = smoothstep(lim, lim - 0.55, r) * smoothstep(0.12, 0.40, r);
		a = clamp(hilo * don * smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.70, 1.0, u)) * fuerza, 0.0, 1.0);
		c = mix(color, claro, 0.5) * a;
		a *= 0.75;
	}
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0);
}
