shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 tinte : source_color;
uniform float sentido = 1.0;
void vertex(){
	float id = float(INSTANCE_ID);
	float t = fract(TIME * (0.09 + 0.045 * fract(id*0.37)) + id*0.618);
	VERTEX *= sin(t*3.14159265) * (0.8 + 0.2*sin(id+TIME*3.0));
	VERTEX.y += sentido * (t-0.5)*6.0;
	VERTEX.x += 0.34*sin(id+TIME*0.93);
}
void fragment(){
	ALBEDO = tinte;
}
