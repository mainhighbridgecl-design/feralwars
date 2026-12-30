shader_type spatial;
render_mode cull_disabled, world_vertex_coords, diffuse_lambert;
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
varying vec3 p;
varying flat float tipo;
void vertex(){
	p=VERTEX;
	tipo=UV.x;
	if(tipo>6.5){
		float onda=TIME*2.17+1.6*p.x-p.y*2.62;
		VERTEX.x+=UV.y*(0.21+0.15*sin(onda)+0.044*cos(onda*1.82));
		VERTEX.z+=UV.y*(0.093+0.098*cos(onda));
		VERTEX.y+=0.048*UV.y*sin(onda);
	} else if(tipo>3.5){
		float fase=TIME*1.42-dot(p.xz,vec2(0.72,0.36));
		float soplo=0.68+0.32*sin(0.59*TIME-0.17*p.z-0.12*p.x);
		VERTEX+=vec3(0.107*sin(fase),0.028*sin(fase*2.3+p.y),0.049*sin(fase+0.35))*UV.y*soplo;
	}
}
void fragment(){
	vec3 tinta=COLOR.rgb;
	ROUGHNESS=0.91;
	SPECULAR=0.071;
	if(tipo<0.5){
		vec2 plano=vec2(p.z-0.84*p.x,p.y+0.17*p.x+0.19*p.z);
		vec3 gr=texture(grano,plano*0.414).rgb;
		float sal=texture(grano,plano*0.137).r;
		float onda=sin(6.1*p.y-0.59*p.x-0.72*p.z+1.9*sal+0.62*gr.r);
		float musgo=smoothstep(0.46,0.76,0.68*sal+0.32*gr.r+0.09*onda)*UV.y;
		tinta*=1.0+0.38*(gr.r-0.5)+0.47*(sal-0.5)+0.043*onda;
		tinta=mix(tinta,vec3(0.37,0.52,0.204)*(0.39+gr.r),musgo*0.94);
		float agua=1.0-smoothstep(3.22,4.96,p.y+0.91*(gr.r-0.5)+1.48*(sal-0.5));
		tinta*=mix(vec3(1.0),vec3(0.41,0.62,0.75),agua);
		tinta+=agua*vec3(0.043,0.13,0.14)*smoothstep(0.68,1.0,sin(2.1*p.z+4.07*p.y+TIME*1.9+gr.r*4.2));
		ROUGHNESS-=0.55*agua;
		SPECULAR+=0.21*agua;
	} else if(tipo>3.5){
		if(!FRONT_FACING){NORMAL=-NORMAL;}
		BACKLIGHT=tinta*0.22;
	} else if(tipo>2.5){
		EMISSION=tinta*1.07;
	} else if(tipo>1.5){
		ROUGHNESS=0.41;
		SPECULAR=0.51;
	}
	if(p.z>524.4 && p.z<540.6 && p.y>14.1 && tipo<2.5){
		vec3 dif=vec3(p.x-142.53,p.y-16.25,abs(p.z-532.5)-4.86);
		EMISSION=tinta*vec3(0.92,0.51,0.15)*0.47/(1.0+dot(dif,dif)*2.0);
	}
	if(p.y<22.0 && p.z>578.0 && p.z<592.0 && abs(p.x-157.35)<7.0){
		vec3 d=p-vec3(157.35,15.86,585.56);
		float pulso=0.969+0.046*sin(2.68*TIME)+0.024*cos(4.77*TIME);
		if(tipo>2.5 && tipo<3.5){EMISSION*=pulso;}
		else {EMISSION+=vec3(1.0,0.51,0.16)*tinta*1.54*pulso/(1.0+0.54*dot(d,d));}
	}
	ALBEDO=tinta;
}
