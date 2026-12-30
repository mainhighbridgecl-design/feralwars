shader_type sky;

// Ocaso detrás de la torre. No requiere panorámicas externas.
void sky() {
	vec3 d = EYEDIR;
	vec3 col = mix(vec3(1.0, 0.59, 0.32), vec3(0.52, 0.29, 0.42), smoothstep(-0.055, 0.11, d.y));
	col = mix(col, vec3(0.09, 0.16, 0.29), smoothstep(0.04, 0.24, d.y));
	col = mix(col, vec3(0.015, 0.035, 0.11), smoothstep(0.18, 0.55, d.y));
	col = mix(col, vec3(0.13, 0.16, 0.27), smoothstep(0.03, 0.39, -d.y));
	float r = length(d - normalize(vec3(-0.211, -0.049, -1.0)));
	col += vec3(0.62, 0.44, 0.21) * exp(-r * 6.3);
	col += vec3(1.0, 0.85, 0.64) * (1.0 - smoothstep(0.056, 0.0575, r));
	COLOR = col;
}
