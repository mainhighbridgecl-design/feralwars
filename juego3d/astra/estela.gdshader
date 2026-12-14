shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 tinte : source_color = vec3(1.0);
uniform float fase = 0.0;
uniform bool circular = false;
void fragment() {
	float eje = abs(UV.y*2.0-1.0);
	float nucleo = 1.0-smoothstep(0.0,0.18,eje);
	float halo = pow(1.0-min(eje,1.0),2.0);
	float extremos = smoothstep(0.0,0.12,UV.x)*(1.0-smoothstep(0.86,1.0,UV.x));
	float punta = circular ? 0.74+0.26*cos(UV.x*18.84956-fase*5.0) : extremos;
	ALBEDO = tinte*(halo*1.45+nucleo*0.74)+vec3(nucleo*0.38);
	ALPHA = punta*(1.0-smoothstep(0.19,1.0,fase));
}
