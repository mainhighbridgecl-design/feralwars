// El alcance del canto: un pentagrama que corre por dentro del borde. La orilla de afuera de la línea gruesa es el límite exacto.
// La melodía se toca a lo largo del anillo: la aguja da una vuelta completa en lo que dura el canto, así el borde también dice cuánto queda.
const float BANDA = 0.80;                                   // bloques que ocupa hacia adentro

float filo(float d, float ancho, float f) { return 1.0 - smoothstep(ancho, ancho + f, abs(d)); }

// p: punto en bloques desde el centro. Devuelve luz ya multiplicada (rgb) y cobertura (a).
vec4 pentagrama(vec2 p) {
	float r = length(p);
	float d = radio - r;                                    // hacia adentro del borde
	float f = max(fwidth(r) * 1.3, 0.004);
	float a = atan(p.y, p.x);
	float av = fract((a - angulo0) / VUELTA);
	float va = clamp(edad / dura, 0.0, 1.0);
	float hace = va - av;                                   // vueltas desde que pasó la aguja
	float tocado = smoothstep(-0.0015, 0.0015, hace);
	float cola = tocado * exp(-max(hace, 0.0) * 10.0);
	float en = smoothstep(0.0, f, d + 0.0005);
	// fondo: tinta honda para que las líneas se lean sobre cualquier suelo
	float banda = en * smoothstep(BANDA + 0.22, BANDA - 0.10, d);
	float tapa = banda * mix(0.50, 0.62, tocado);
	vec3 c = hondo * tapa * 0.95 + color * banda * (0.05 + 0.10 * tocado + 0.34 * cola);
	// las cinco líneas: vibran como cuerdas donde se acaba de tocar
	float tiembla = 0.022 * sin(a * radio * 9.0 - TIME * 34.0) * nota * exp(-abs(hace) * 22.0);
	float l = 0.0;
	for (int i = 0; i < 5; i++) {
		l = max(l, filo(d - (0.185 + 0.125 * float(i)) + tiembla, 0.0085, f));
	}
	float viva = mix(0.52, 0.96, tocado) + 0.55 * cola;
	c = mix(c, mix(color, claro, 0.35 + 0.5 * cola) * viva, l * en * 0.92);
	tapa = max(tapa, l * en * 0.80);
	// compases: seis barras, una por pulso
	float bk = av * 6.0;
	float bd = abs(bk - floor(bk + 0.5)) / 6.0 * VUELTA * r;
	float b = filo(bd, 0.013, f) * step(0.16, d) * step(d, 0.71);
	c = mix(c, claro * viva, b * 0.85);
	tapa = max(tapa, b * 0.7);
	// la aguja y su estela
	float ag = exp(-pow(hace * VUELTA * r / 0.055, 2.0)) * smoothstep(BANDA + 0.06, BANDA - 0.04, d) * en;
	c += claro * ag * 0.95;
	tapa = max(tapa, ag * 0.75);
	// el borde exacto
	float borde = en * (1.0 - smoothstep(0.052, 0.052 + f, d));
	float halo = en * exp(-max(d - 0.05, 0.0) * 11.0);
	c += color * halo * 0.42;
	c = mix(c, mix(color, claro, 0.55 + 0.35 * nota * exp(-abs(hace) * 6.0)) * 1.04, borde);
	tapa = max(tapa, max(borde * 0.95, halo * 0.35));
	return vec4(c, tapa);
}
