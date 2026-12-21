shader_type canvas_item;
// Barra de vida del rival: líquido rojo que corre dentro de un tubo de cristal, con la herida reciente en dorado,
// el escudo en blanco dorado, marcas cada 10 % y pulso rojo con poca vida.
uniform float vida : hint_range(0.0, 1.0) = 1.0;
uniform float rastro : hint_range(0.0, 1.0) = 0.0;
uniform float escudo : hint_range(0.0, 1.0) = 0.0;
uniform float golpe : hint_range(0.0, 1.0) = 0.0;
uniform float baja : hint_range(0.0, 1.0) = 0.0;
uniform vec2 tam = vec2(506.0, 36.0);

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

void fragment() {
	vec2 px = UV * tam;
	float r = tam.y * 0.5;
	vec2 q = abs(px - tam * 0.5) - (tam * 0.5 - vec2(r));
	float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
	float m = smoothstep(1.0, -1.0, d);
	float t = TIME;
	float u = UV.x;
	float v = UV.y * 2.0 - 1.0;
	float k = tam.x / tam.y;   // para que el ruido no se estire
	float borde = vida + 0.006 * sin(v * 9.0 + t * 3.0) * step(0.001, vida) * step(vida, 0.999);
	float dentro = smoothstep(-0.0025, 0.0025, borde - u);
	vec2 w = vec2(fbm(vec2(u * k * 0.25, v) + vec2(0.0, t * 0.15)), fbm(vec2(u * k * 0.25 + 5.2, v) - vec2(0.0, t * 0.15)));
	float n = fbm(vec2(u * k * 0.45 - t * 0.6, v * 1.2) + 1.5 * w);
	float r2 = fbm(vec2(u * k * 0.8 - t * 0.9, v * 1.8) - 1.3 * w.yx);
	float vena = pow(1.0 - abs(2.0 * r2 - 1.0), 7.0);
	vec3 c = mix(vec3(0.22, 0.0, 0.03), vec3(0.8, 0.05, 0.07), smoothstep(0.25, 0.68, n));
	c += vec3(1.0, 0.42, 0.22) * smoothstep(0.6, 0.82, n) * 0.7 + vec3(1.0, 0.8, 0.55) * vena * 0.4;
	c *= 1.0 + baja * (0.35 + 0.35 * sin(t * 7.0));
	c = c * (1.0 + golpe * 0.7) + vec3(1.0, 0.3, 0.15) * golpe * 0.3;
	vec3 vacio = vec3(0.05, 0.02, 0.04) * (0.7 + 0.6 * fbm(vec2(u * k * 0.3, v) + t * 0.05));
	vec3 col = mix(vacio, c, dentro);
	if (rastro > vida + 0.001) {
		float f = step(u, rastro) * (1.0 - dentro);
		col = mix(col, vec3(1.0, 0.62, 0.18) * (0.6 + 0.5 * n), f * 0.9);
	}
	if (escudo > 0.001) {
		float f = step(vida - 0.002, u) * step(u, vida + escudo) * (1.0 - dentro * 0.0);
		float rayas = 0.8 + 0.2 * sin((u * k * 6.0 + v * 2.0 - t * 2.0));
		col = mix(col, vec3(1.0, 0.93, 0.7) * rayas, f * 0.75);
	}
	col += vec3(1.0, 0.85, 0.65) * exp(-pow((u - borde) * tam.x / 2.0, 2.0)) * 0.9 * step(0.001, vida) * step(vida, 0.999);
	// marcas cada 10 %
	float marca = 1.0 - smoothstep(0.6, 1.4, abs(fract(u * 10.0 + 0.5) - 0.5) * tam.x / 10.0);
	marca *= step(0.05, u) * step(u, 0.95);
	col = mix(col, vec3(0.02, 0.02, 0.05), marca * 0.55);
	// cristal: sombra abajo, brillo arriba
	col *= 1.0 - 0.45 * v * v;
	col += vec3(1.0) * exp(-pow((v + 0.55) / 0.14, 2.0)) * 0.28;
	COLOR = vec4(col, m);
}
