shader_type canvas_item;
// Colmillos de Luna: líquido vivo de la vida (colmillo izquierdo) y del maná (colmillo derecho).
// datos.png: R = colmillo izq, G = colmillo der, B = avance a lo largo del colmillo (0 base .. 1 punta).
// luz.png: R = sombra del cristal, G = brillo, B = posición de lado a lado del colmillo (0..1).
// halo.png: R = halo del colmillo izq, G = halo del der.
uniform sampler2D datos : filter_linear;
uniform sampler2D luz : filter_linear;
uniform sampler2D halo : filter_linear;
uniform float vida : hint_range(0.0, 1.0) = 0.8;
uniform float mana : hint_range(0.0, 1.0) = 0.6;
uniform float rastro : hint_range(0.0, 1.0) = 0.0;  // herida reciente (franja dorada que se vacía lento)
uniform float golpe : hint_range(0.0, 1.0) = 0.0;
uniform float cura : hint_range(0.0, 1.0) = 0.0;
uniform float baja : hint_range(0.0, 1.0) = 0.0;
uniform float sin_mana : hint_range(0.0, 1.0) = 0.0;
uniform vec2 tam = vec2(600.0, 420.0);
uniform vec2 centro = vec2(300.0, 205.0);
uniform float radio = 140.0;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), u.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) {
	float s = 0.0; float a = 0.5;
	for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + vec2(3.1, -1.7); a *= 0.5; }
	return s / 0.9375;
}

vec3 liquido(vec2 X, float u, float v, float lleno, float tr, vec3 dark, vec3 mid, vec3 bright, vec3 vein,
		vec3 vacio, float t, float semilla, float pulso, out float dentro) {
	float nivel = lleno + 0.012 * (sin(v * 7.0 + t * 2.1) + 0.6 * sin(v * 13.0 - t * 3.3));
	if (lleno <= 0.001) { nivel = -1.0; }
	if (lleno >= 0.999) { nivel = 2.0; }
	dentro = smoothstep(-0.006, 0.006, nivel - u);
	vec2 w = vec2(fbm(X * 1.6 + vec2(semilla, t * 0.12)), fbm(X * 1.6 + vec2(5.2 + semilla, -t * 0.12)));
	vec2 q = vec2(u * 5.0 - t * 0.35, v * 1.4) + 1.6 * w;
	float n = fbm(q + semilla);
	float r2 = fbm(vec2(u * 8.0 - t * 0.5, v * 2.0) - 1.3 * w.yx + semilla * 1.7);
	float vena = pow(1.0 - abs(2.0 * r2 - 1.0), 7.0);
	vec3 c = mix(dark, mid, smoothstep(0.25, 0.68, n));
	c += bright * smoothstep(0.6, 0.82, n) * 0.75;
	c += vein * vena * 0.45;
	float bajo = clamp(nivel - u, 0.0, 1.0);
	c += bright * exp(-bajo * 18.0) * 0.45;
	c *= 1.0 + pulso * 0.6;
	// chispas que suben por dentro
	for (int k = 0; k < 5; k++) {
		float p = fract(float(k) / 5.0 + t * 0.45);
		float us = p * lleno;
		c += vein * exp(-pow((u - us) * 45.0, 2.0) - pow(v * 2.2, 2.0)) * sin(3.14159 * p) * 0.9;
	}
	vec3 vac = vacio * (0.6 + 0.8 * fbm(X * 2.5 + vec2(t * 0.05, 0.0)));
	vec3 col = mix(vac, c, dentro);
	if (tr > lleno + 0.002) {
		float tl = tr + (nivel - lleno);
		float f = smoothstep(-0.006, 0.006, tl - u) * (1.0 - dentro);
		col = mix(col, vec3(1.0, 0.62, 0.18) * (0.55 + 0.55 * n), f * 0.9);
		col += vec3(1.0, 0.9, 0.6) * exp(-pow((u - tl) / 0.008, 2.0)) * 0.6 * f;
	}
	col += vein * exp(-pow((u - nivel) / 0.01, 2.0)) * 0.85 * step(0.001, lleno) * step(lleno, 0.999);
	return col;
}

void fragment() {
	vec4 d = texture(datos, UV);
	vec4 l = texture(luz, UV);
	vec4 h = texture(halo, UV);
	float t = TIME;
	vec2 P = UV * tam;
	vec2 X = (P - centro) / radio;
	float u = d.b;
	float v = l.b * 2.0 - 1.0;
	float pulso = baja * (0.6 + 0.4 * sin(t * 7.0));
	float di; float dm;
	vec3 cv = liquido(X, u, v, vida, rastro, vec3(0.22, 0.0, 0.03), vec3(0.78, 0.04, 0.07), vec3(1.0, 0.42, 0.22),
			vec3(1.0, 0.8, 0.55), vec3(0.07, 0.02, 0.04), t, 0.0, pulso, di);
	vec3 cm = liquido(X, u, v, mana, 0.0, vec3(0.01, 0.03, 0.22), vec3(0.08, 0.32, 0.95), vec3(0.45, 0.82, 1.0),
			vec3(0.85, 0.97, 1.0), vec3(0.02, 0.03, 0.08), t * 0.9, 4.0, 0.0, dm);
	cv = cv * (1.0 + golpe * 0.7) + vec3(1.0, 0.25, 0.1) * golpe * 0.35;
	cv += vec3(0.55, 1.0, 0.55) * cura * 0.35 * di;
	float sm = sin_mana * (0.5 + 0.5 * sin(t * 30.0));
	cm = cm * (1.0 - 0.5 * sm) + vec3(1.0, 0.3, 0.3) * sm * 0.5;
	float rim = pow(abs(v), 3.0);
	vec3 col = d.r > d.g ? cv : cm;
	float a = max(d.r, d.g);
	col *= l.r * 1.2;
	col *= 1.0 - 0.45 * rim;
	col += (d.r > d.g ? vec3(1.0, 0.35, 0.3) : vec3(0.4, 0.7, 1.0)) * rim * 0.4;
	col += vec3(1.0) * l.g * 0.6;
	// halos por fuera: vida baja (rojo que late), curación (verde) y sin maná (rojo rápido)
	vec3 brillo = vec3(1.0, 0.1, 0.05) * h.r * (baja * (0.55 + 0.45 * sin(t * 7.0)))
			+ vec3(0.5, 1.0, 0.45) * h.r * cura + vec3(1.0, 0.2, 0.15) * h.g * sm;
	float ab = clamp(max(max(brillo.r, brillo.g), brillo.b), 0.0, 1.0);
	vec3 fuera = ab > 0.0 ? brillo / ab : vec3(0.0);
	COLOR = vec4(mix(fuera, col, a), a + ab * (1.0 - a));
}
