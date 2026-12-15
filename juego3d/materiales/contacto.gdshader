shader_type spatial;
render_mode unshaded, blend_mix, shadows_disabled, fog_disabled, depth_draw_never;
varying vec2 local;
varying vec2 ajuste;
void vertex() {
	vec4 datos = INSTANCE_CUSTOM;
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,0.0)).xyz;
	// Las piezas móviles comparten centro incluso al cruzar dos baldosas.
	local = datos.z > 0.0 ? (p.xz+datos.xy)/datos.z : UV*2.0-1.0;
	ajuste = vec2(datos.z < 0.0 ? -datos.z : 0.0, datos.w);
	ajuste.y *= 1.0-smoothstep(23.0,40.0,distance(CAMERA_POSITION_WORLD,MODEL_MATRIX[3].xyz));
}
void fragment() {
	vec2 q = abs(local);
	float d = length(q);
	if (ajuste.x>0.0) {
		d = mix(max(q.x,q.y),d,0.13);
	}
	float sombra = 1.0-smoothstep(ajuste.x,1.0,d);
	ALBEDO = vec3(0.025,0.032,0.067);
	ALPHA = sombra*ajuste.y;
}
