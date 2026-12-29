shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform int calidad = 0;
uniform float borde_luz = 1e8;
varying float altura;
void vertex() {
	altura = (MODEL_MATRIX * vec4(VERTEX, 1.)).y;
}
void fragment() {
	if (altura > borde_luz) discard;
	vec3 col = COLOR.rgb;
	if (OUTPUT_IS_SRGB) {
		col = pow(col, vec3(0.575)) * 0.88;
	}
	float borde = pow(1.0 - clamp(dot(normalize(VIEW), NORMAL), 0.0, 1.0),3.0);
	ALBEDO = col * vec3(1.02,0.98,0.98);
	EMISSION = col * 0.088 + (calidad < 2 ? vec3(0.098,0.069,0.042)*borde : vec3(0));
	EMISSION += vec3(1.8, 1.18, .32) * (1. - smoothstep(0., .15, borde_luz - altura));
	ROUGHNESS = 0.81;
	SPECULAR = 0.25;
}
