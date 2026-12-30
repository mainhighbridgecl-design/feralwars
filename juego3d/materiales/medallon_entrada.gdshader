shader_type canvas_item;

// Medallón circular para la cámara del personaje y los retratos cuadrados de las monturas.
void fragment() {
	vec4 pixel = texture(TEXTURE, UV);
	vec2 p = (UV - 0.5) * vec2(TEXTURE_PIXEL_SIZE.y / TEXTURE_PIXEL_SIZE.x, 1.0);
	float d = length(p);
	float r = 0.427;
	float suavizado = max(0.001, fwidth(d));
	vec3 dorado = mix(vec3(0.75, 0.51, 0.24), vec3(1.0, 0.92, 0.66), smoothstep(-0.39, 0.39, -p.y + 0.10 * p.x));
	vec3 fondo = mix(vec3(0.05, 0.13, 0.23),vec3(0.30, 0.56, 0.64), 1.0 - smoothstep(0.0, 0.56, length(p + vec2(0.06,0.08))));
	vec3 col = mix(fondo, pixel.rgb, pixel.a);
	col = mix(col,dorado,smoothstep(r - 0.007, r - 0.007 + suavizado,d));
	col = mix(col,vec3(0.04,0.10,0.17),smoothstep(r, r + suavizado,d));
	col = mix(col,dorado,smoothstep(r + 0.007,r + 0.007 + suavizado,d));
	COLOR = vec4(col, 1.0-smoothstep(r + 0.010, r + 0.010 + suavizado,d));
}
