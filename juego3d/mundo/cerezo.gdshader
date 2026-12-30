shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, world_vertex_coords;
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
varying vec2 copa;
varying float velo;
void vertex(){
	vec3 p=VERTEX;
	copa=vec2(p.x+0.51*p.z,p.y-0.36*p.x+0.68*p.z);
	float altura=p.y-MODEL_MATRIX[3].y;
	float fase=TIME*1.42-dot(p.xz,vec2(0.72,0.36));
	float rafaga=0.68+0.32*sin(0.59*TIME-0.17*p.z-0.12*p.x);
	velo=smoothstep(1.85,3.3,altura)*(0.5+0.5*sin(dot(p,vec3(3.2,2.6,4.1))+0.48*sin(fase)));
	float flex=smoothstep(1.35,5.65,altura);
	float vaiven=0.122*flex*(sin(fase)+0.26*sin(1.81*fase+altura));
	VERTEX.xz+=vec2(1.0,0.44)*vaiven*rafaga;
	VERTEX+=vec3(0.024,0.013,0.014)*UV.x*sin(fase*2.4+altura*2.1)*rafaga;
}
void fragment(){
	// Manchas de luz en la masa de hojas. Se mueven con la rama
	// y desaparecen con los mipmaps sin recortar ninguna silueta.
	float hojas=texture(grano,copa*0.35).r;
	float grumo=texture(grano,copa*0.84).r;
	float luz=0.52*hojas+0.48*grumo;
	float parches=(smoothstep(0.33,0.68,luz)-0.5)*0.25;
	vec3 base=COLOR.rgb*(0.964+0.091*velo);
	ALBEDO=base*(1.0+parches*UV.y)+vec3(0.108,0.086,0.055)*smoothstep(0.615,0.755,luz)*UV.y;
	if(!FRONT_FACING){NORMAL=-NORMAL;}
	ROUGHNESS=1.0;
	BACKLIGHT=COLOR.rgb*(0.07+0.21*UV.x);
}
