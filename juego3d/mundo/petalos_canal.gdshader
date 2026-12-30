shader_type spatial;
render_mode world_vertex_coords, cull_disabled, specular_disabled;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
void vertex() {
	vec3 inicio = MODEL_MATRIX[3].xyz;
	float t = fract(TIME * (0.064 + INSTANCE_CUSTOM.w * 0.018) + INSTANCE_CUSTOM.x);
	float cae = min(t / 0.48, 1.0);
	float flota = max(t - 0.48, 0.0) / 0.52;
	float lado = INSTANCE_CUSTOM.y;
	float fase = 6.28318 * INSTANCE_CUSTOM.z;
	float escala = smoothstep(0.0,0.05,t) * (1.0-smoothstep(0.91,1.0,t));
	vec3 local = (VERTEX-inicio)*escala;
	float giro = sin(t*41.0+fase)*1.4*(1.0-smoothstep(0.38,0.48,t));
	local.yz = mat2(vec2(cos(giro),sin(giro)),vec2(-sin(giro),cos(giro)))*local.yz;
	vec3 p = inicio;
	// Arrastre en el aire. Al tocar el agua manda la corriente del canal.
	vec3 viento=soplo_mira(inicio.xz,TIME,clima_mira);
	vec2 empuje=viento.xy*viento.z;
	p.x+=empuje.x*(1.13*sin(PI*cae)+0.32*cae);
	p.x += 0.36*sin(t*22.0+fase) + 1.6*flota;
	p.z = mix(inicio.z,532.5+lado*(2.0+INSTANCE_CUSTOM.z),smoothstep(0.0,0.83,cae));
	p.z += 0.23*sin(t*17.0+fase)-lado*flota*1.8;
	p.z+=empuje.y*(0.48*sin(PI*cae)+0.11*cae);
	p.y = mix(inicio.y,14.022,cae) + 0.009*sin(t*32.0+fase)*flota;
	p.y+=0.28*viento.z*sin(PI*cae);
	VERTEX = p+local;
}
void fragment(){
	ALBEDO = COLOR.rgb;
	EMISSION = COLOR.rgb*0.18;
}
