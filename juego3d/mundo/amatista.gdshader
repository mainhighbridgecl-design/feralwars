shader_type spatial;
render_mode cull_disabled,world_vertex_coords;
varying vec3 p;
varying vec3 cara;
void vertex(){
	p=VERTEX;
	cara=NORMAL;
}
void fragment(){
	float x=UV.x;
	float a=clamp(UV.y,0.,1.);
	float filo=1.-smoothstep(.008,.053,min(x,1.-x));
	float cresta=smoothstep(.67,.84,a);
	float vivo=.5+.5*sin(TIME*1.61-.96*p.y+.16*p.z);
	float luz=pow(.5+.5*cos(dot(p,vec3(2.1,-1.81,2.26))),8.);
	float faceta=dot(normalize(cara),vec3(.58,.64,.5))*.39+.71;
	vec3 base=mix(COLOR.rgb*vec3(.58,.47,.75),COLOR.rgb*1.14,a);
	vec3 color=mix(base,vec3(.79,.74,1.),.14*luz+.44*cresta);
	ALBEDO=color*(.65+.35*faceta);
	EMISSION=color*(.12+.25*a+.12*vivo)*faceta+vec3(.85,.65,1.)*(filo*.26+.14*cresta+.22*pow(a,12.));
	ROUGHNESS=.21;
	SPECULAR=.53;
}
