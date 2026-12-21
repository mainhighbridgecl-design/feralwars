shader_type canvas_item;
// Anillo morado de experiencia alrededor del retrato: se llena desde abajo, en el sentido del reloj.
uniform float lleno : hint_range(0.0, 1.0) = 0.0;
uniform float radio = 99.0;      // centro del anillo, en px del dibujo
uniform float media = 3.6;       // medio ancho
uniform float lado = 208.0;      // lado del cuadro del shader, en px del dibujo

void fragment() {
	vec2 p = (UV - 0.5) * lado;
	float r = length(p);
	float a = mod(degrees(atan(p.x, -p.y)) + 360.0 - 180.0, 360.0) / 360.0;
	float anillo = smoothstep(1.2, -1.2, abs(r - radio) - media);
	float hecho = step(a, lleno);
	vec3 col = mix(vec3(0.05, 0.04, 0.03), vec3(0.8, 0.55, 1.0), hecho);
	float brillo = hecho * smoothstep(media + 6.0, media, abs(r - radio)) * 0.5;
	COLOR = vec4(col + vec3(0.7, 0.45, 1.0) * brillo, max(anillo * (0.9 + 0.1 * hecho), brillo * 0.6));
}
