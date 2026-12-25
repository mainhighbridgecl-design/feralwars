// Chispas, llamitas, copos, gotas de pintura: miran a la cámara y se mueven solos con t. INSTANCE_CUSTOM = (velocidad en el mundo, azar u orden); la escala
// de la instancia es su tamaño y COLOR su color. Con larga > 0 se estiran hacia donde van. Con orden = 1 nacen en fila: así un hechizo deja su estela.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D dibujo : source_color, filter_linear_mipmap, repeat_disable;
uniform float celda = 0.0;                                  // cuál de los 16 dibujitos; con sortea > 0, uno al azar entre los que siguen
uniform float sortea = 0.0;
uniform float t = 0.0;
uniform float vida = 0.6;
uniform float retardo = 0.0;                                // cuánto se reparten al nacer
uniform float orden = 0.0;
uniform float arrastre = 3.0;                               // el aire que las frena
uniform float gravedad = 0.0;
uniform vec2 crece = vec2(1.0, 1.0);                        // tamaño al nacer y al final
uniform vec2 aparece = vec2(0.08, 0.45);                    // parte de la vida en que entra, y desde cuándo se va
uniform float larga = 0.0;
uniform float gira = 0.0;
uniform float ladeo = 0.0;                                  // cuánto se mecen
uniform float remolino = 0.0;                               // vueltas alrededor del centro
uniform vec3 centro = vec3(0.0);
uniform float iman = 0.0;                                   // 1 = terminan en el centro
uniform float titila = 0.0;
uniform vec4 al_final : source_color = vec4(1.0, 1.0, 1.0, 0.0);      // el color con que terminan (alfa = cuánto)
uniform float tapa : hint_range(0.0, 1.0) = 0.8;            // 0 = pura luz, 1 = pintura
uniform float piso = -1000.0;
varying float ve;
varying vec3 tinte;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float az = fract(k.w * 97.13 + 0.31);
	float s = t - retardo * mix(fract(k.w * 5.13 + 0.17), k.w, orden);
	float vi = vida * mix(0.72, 1.0, fract(az * 9.7));
	float u = clamp(s / vi, 0.0, 1.0);
	vec3 o = MODEL_MATRIX[3].xyz;
	float f = arrastre > 0.01 ? (1.0 - exp(-arrastre * max(s, 0.0))) / arrastre : max(s, 0.0);
	vec3 c = o + k.xyz * f + vec3(0.0, -0.5 * gravedad * s * s, 0.0);
	vec3 va = k.xyz * exp(-arrastre * max(s, 0.0)) + vec3(0.0, -gravedad * s, 0.0);
	if (iman > 0.0) { float w = u * u * iman; c = mix(c, centro, w); va = mix(va, centro - o, w); }
	if (remolino != 0.0) {
		float g = remolino * 6.28318 * u;
		vec2 q = c.xz - centro.xz;
		c.xz = centro.xz + mat2(vec2(cos(g), sin(g)), vec2(-sin(g), cos(g))) * q;
	}
	c += vec3(sin(s * 6.0 + az * 20.0), 0.0, cos(s * 5.0 + az * 33.0)) * ladeo * u;
	c.y = max(c.y, piso + 0.02);
	float tam = length(MODEL_MATRIX[0].xyz) * mix(crece.x, crece.y, 1.0 - (1.0 - u) * (1.0 - u));
	ve = step(0.0, s) * step(s, vi) * smoothstep(0.0, max(aparece.x, 0.001), u) * (1.0 - smoothstep(aparece.y, 1.0, u));
	ve *= 1.0 - titila * (0.5 + 0.5 * sin(TIME * 31.0 + az * 60.0));
	tam *= step(0.004, ve);
	tinte = mix(COLOR.rgb, al_final.rgb, al_final.a * u);
	vec3 w;
	if (larga > 0.0) {
		vec3 d = normalize(va + vec3(0.0001));
		vec3 si = normalize(cross(d, INV_VIEW_MATRIX[3].xyz - c));
		w = c + si * VERTEX.x * tam + d * VERTEX.y * tam * larga * (0.35 + 0.65 * exp(-arrastre * 0.6 * max(s, 0.0)));
	} else {
		float g = gira * (az - 0.5) * (1.0 + 2.0 * s) * 6.28318;
		vec2 e = mat2(vec2(cos(g), sin(g)), vec2(-sin(g), cos(g))) * VERTEX.xy * tam;
		w = c + INV_VIEW_MATRIX[0].xyz * e.x + INV_VIEW_MATRIX[1].xyz * e.y;
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	float n = celda + floor(sortea * fract(az * 3.31));
	UV = (UV + vec2(mod(n, 4.0), floor(n / 4.0))) / 4.0;
}
void fragment() {
	vec4 q = texture(dibujo, UV);
	float a = clamp(q.a * COLOR.a * ve, 0.0, 1.0);
	ALBEDO = tinte * q.rgb * a;
	ALPHA = a * tapa;
}
