shader_type spatial;
// Una bocanada de humo facetada (las del Husky siberiano): los bordes se deshacen, para que se lea como humo y no como piedra. Los colores vienen en la malla.
render_mode blend_mix, cull_back, depth_draw_never, shadows_disabled, specular_disabled;

uniform float opaco : hint_range(0.0, 1.0) = 0.86;
uniform float brilla : hint_range(0.0, 1.0) = 0.30;      // la luz que se le queda adentro: así la cara en sombra no se pone negra
uniform vec4 tinte = vec4(0.0);                         // el alfa dice cuánto se aclara hacia ese color
varying float canto;

void vertex() {
	vec3 hacia = normalize(VERTEX * vec3(1.0, 1.35, 1.0));
	vec3 n = normalize((MODELVIEW_MATRIX * vec4(hacia, 0.0)).xyz);
	vec3 v = normalize((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	canto = clamp(dot(n, -v), 0.0, 1.0);
}

void fragment() {
	vec3 c = mix(COLOR.rgb, tinte.rgb, tinte.a);
	ALBEDO = c;
	EMISSION = c * brilla;
	ROUGHNESS = 1.0;
	ALPHA = smoothstep(0.02, 0.62, canto) * opaco;
}
