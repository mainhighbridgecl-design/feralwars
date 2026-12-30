shader_type spatial;
render_mode cull_disabled, diffuse_lambert, world_vertex_coords;
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
varying vec3 p;
varying vec3 normal_base;
void vertex(){
	p=VERTEX;
	normal_base=NORMAL;
}
void fragment(){
	vec3 cara=normalize(cross(dFdx(p),dFdy(p)));
	if(dot(cara,normal_base)<0.)cara=-cara;
	vec3 n=normalize(mix(normal_base,cara,.29));
	vec2 eje=vec2(p.x+.66*p.z,p.y+.174*p.z-.064*p.x);
	float gr=texture(grano,eje*vec2(.054,.121)).r;
	float vena=texture(grano,eje*vec2(.106,.37)+gr*.069).r;
	float capa=texture(grano,eje*vec2(.087,.85)+.34*gr).r;
	float viento=texture(grano,vec2(p.x+.41*p.z,p.z-.41*p.x)*vec2(.026,.088)+gr*.04).r;
	float sombra=texture(grano,vec2(p.x+.57*p.z,p.y-.18*p.x)*vec2(.12,.037)).r;
	float espesor=0.92*(viento-.48)+.68*(gr-.52)+.21*(sombra-.53);
	float nieve=smoothstep(.32,.64,UV.x+espesor+.20*(vena-.5)+.085*n.y);
	nieve=max(nieve,smoothstep(.8,.995,UV.x)*.98);
	vec3 piedra=mix(vec3(.135,.173,.249),vec3(.316,.446,.54),smoothstep(.14,.82,sombra));
	vec3 hielo=mix(piedra,vec3(.28,.655,.728),smoothstep(.40,.9,gr*.74+vena*.26));
	hielo*=.88+.21*vena+.22*(capa-.48);
	hielo+=vec3(.19,.174,.14)*smoothstep(.66,.94,capa+.13*vena)*.43;
	vec3 blanco=mix(vec3(.60,.74,.86),vec3(.89,.917,.963),smoothstep(.02,.9,viento*.8+.2*gr));
	blanco*=.985+.048*vena;
	ALBEDO=mix(hielo,blanco,nieve)*UV.y*COLOR.rgb;
	ROUGHNESS=.39+.51*nieve;
	SPECULAR=.44-.34*nieve;
	if(UV.x>1.5){
		float filo=smoothstep(.42,.84,abs(dot(cara,vec3(.83,.29,.36))));
		ALBEDO=COLOR.rgb*(.61+filo*.28+vena*.13)*UV.y;
		ROUGHNESS=.19;
		SPECULAR=.52;
		EMISSION=vec3(.05,.085,.11)*(filo+.25);
	}
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
