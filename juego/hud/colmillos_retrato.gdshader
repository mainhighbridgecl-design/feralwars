shader_type canvas_item;
// Retrato redondo dentro del medallón de los Colmillos de Luna: fondo azul, brillo suave y borde oscurecido.
uniform vec4 fondo : source_color = vec4(0.11, 0.16, 0.27, 1.0);

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	vec4 c = texture(TEXTURE, UV);
	vec3 base = mix(fondo.rgb, vec3(0.36, 0.5, 0.74), 0.55 * exp(-dot(p - vec2(0.0, -0.1), p - vec2(0.0, -0.1)) * 1.6));
	vec3 col = mix(base, c.rgb, c.a);
	col = mix(col, vec3(0.02, 0.03, 0.08), pow(clamp(r, 0.0, 1.0), 4.0) * 0.7);
	COLOR = vec4(col, smoothstep(1.0, 0.975, r));
}
