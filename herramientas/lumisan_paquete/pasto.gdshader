// El suelo de la demostración: baldosas de pasto de 3 bloques, para medir el alcance a ojo.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
varying vec3 q;
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { q = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 c = floor(q.xz);
	float grande = azar(floor(q.xz / 3.0) + 7.0);
	vec3 a = mix(vec3(0.26, 0.47, 0.33), vec3(0.29, 0.51, 0.35), azar(c));
	a = mix(a, vec3(0.38, 0.62, 0.32), step(0.80, grande) * 0.55);
	vec2 f = abs(fract(q.xz) - 0.5);
	a *= 1.0 - 0.07 * smoothstep(0.46, 0.5, max(f.x, f.y)) * smoothstep(40.0, 12.0, length(q.xz));
	ALBEDO = a * 0.92;
	ROUGHNESS = 1.0;
}
