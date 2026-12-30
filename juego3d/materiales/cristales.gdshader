shader_type spatial;
render_mode unshaded, cull_back;
uniform float noche : hint_range(0.0, 1.0) = 0.0;
varying float altura_vidrio;
varying flat float fase;
varying flat float intensidad;
void vertex(){
	altura_vidrio=VERTEX.y;
	vec2 casa = floor(MODEL_MATRIX[3].xz*0.5);
	fase = dot(casa,vec2(2.63,1.21));
	intensidad = 0.5+0.5*sin(fase);
}
void fragment(){
	float encendido = smoothstep(0.06+intensidad*0.25,0.83,noche);
	float pulso = 1.0+0.023*sin(3.6*TIME+fase)+0.012*sin(8.4*TIME+fase);
	vec3 calido = mix(vec3(1.0,0.38,0.095),vec3(1.0,0.69,0.31),intensidad);
	float borde=clamp(abs(altura_vidrio)*2.0,0.0,1.0);
	float luz=1.0-0.22*borde*borde-0.20*altura_vidrio;
	vec3 vidrio=mix(COLOR.rgb,vec3(0.94,0.87,0.74),0.17+0.14*intensidad);
	ALBEDO=mix(vidrio,calido,encendido*0.82)*luz;
	EMISSION = calido*encendido*mix(0.42,1.32,intensidad)*pulso*luz;
}
