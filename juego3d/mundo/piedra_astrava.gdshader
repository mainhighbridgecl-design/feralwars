shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
varying vec3 local;
void vertex() {
	local = VERTEX;
}
void fragment() {
	vec2 roca = vec2(local.x + local.z*.61, local.y + local.z*.37 - local.x*.16);
	float poro = texture(grano,roca*.58).r;
	float patina = texture(grano,roca*.092).r;
	float desgaste = .76 + .23*poro + .19*patina;
	float brillo = UV.x;
	float pulso = .90 + .10*sin(2.4*TIME - 2.1*local.y + local.x);
	vec3 tono = COLOR.rgb*desgaste*mix(.82,1.,smoothstep(.0,.75,local.y));
	ALBEDO = tono*(1.-.71*min(brillo,1.));
	ROUGHNESS = mix(.84,.28,clamp(brillo*2.,0.,1.));
	SPECULAR = .28;
	EMISSION = COLOR.rgb*brillo*pulso;
}
