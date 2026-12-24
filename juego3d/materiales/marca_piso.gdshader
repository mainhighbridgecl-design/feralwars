// Marca que avisa dónde va a caer un golpe (juego3d/combate/marca_piso.gd): borde nítido, relleno tenue y, encima, lo que ya se llenó.
// El relleno sale del centro (o del comienzo, en la franja) y cuando llega al borde, pega: así se sabe cuánto queda para salirse.
shader_type spatial;
render_mode blend_mix, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform int forma = 0;                                      // 0 círculo · 1 franja · 2 abanico
uniform vec4 color : source_color = vec4(1.0, 0.30, 0.18, 1.0);
uniform vec2 mide = vec2(1.0, 1.0);                         // círculo: radio · franja: medio ancho, largo · abanico: hasta dónde llega, radianes a cada lado
uniform vec2 rumbo = vec2(0.0, 1.0);                        // hacia dónde va la franja o el abanico (x, z)
uniform float avance = 0.0;
uniform float alfa = 1.0;
varying vec2 p;

void vertex() {
	p = VERTEX.xz;
}

void fragment() {
	vec2 q = vec2(dot(p, vec2(rumbo.y, -rumbo.x)), dot(p, rumbo));
	float d;                                                // bloques que faltan hasta el borde
	float u;                                                // 0 donde empieza a llenarse, 1 donde termina
	if (forma == 1) {
		d = min(mide.x - abs(q.x), min(q.y, mide.y - q.y));
		u = q.y / mide.y;
	} else {
		float r = length(q);
		d = mide.x - r;
		u = r / mide.x;
		if (forma == 2) {
			d = min(d, (mide.y - abs(atan(q.x, q.y + 0.0001))) * r);
		}
	}
	float fino = max(fwidth(d), 0.004);
	float dentro = smoothstep(0.0, fino, d);
	float borde = dentro * (1.0 - smoothstep(0.075, 0.075 + fino * 1.5, d));
	float lleno = dentro * (1.0 - step(avance, u));
	float frente = lleno * smoothstep(avance - 0.14, avance, u);
	ALBEDO = mix(color.rgb, vec3(1.0, 0.82, 0.55), frente * 0.45);
	ALPHA = clamp(alfa * color.a * (borde * 0.95 + dentro * 0.16 + lleno * 0.22 + frente * 0.30), 0.0, 1.0);
}
