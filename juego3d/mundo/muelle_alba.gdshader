shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
uniform float noche = 0.0;
varying vec3 sitio;
varying flat float clase;
varying flat float sur;
varying float fibra;

// Balanceo rígido en torno a la línea de flotación, con fases distintas.
// Los dos extremos del aparejo reciben exactamente el peso de su amarre.
void vertex(){
	sitio=VERTEX;
	clase=UV.x;
	vec2 puerto=MODEL_MATRIX[3].xz;
	sur=step(430.,puerto.y);
	bool pano=clase>5.5 && clase<8.5;
	float ancla=pano ? 1. : UV2.x;
	fibra=1.;
	if(clase>12.5){
		vec3 rafaga=soplo_mira(puerto+VERTEX.xz,TIME,clima_mira);
		float paso=TIME*3.2-UV.y*5.+UV2.x*3.;
		float libre=UV.y*UV.y*rafaga.z;
		VERTEX.x-=libre*(.148+.126*sin(paso));
		VERTEX.z+=libre*(.099*rafaga.y+.074*sin(1.77*paso));
		VERTEX.y+=libre*.04*cos(paso);
	}else if(ancla>0.){
		vec3 viento=soplo_mira(puerto,TIME,clima_mira);
		float t=TIME+sur*1.73;
		float a=sin(1.21*t)+.37*sin(2.33*t+.38);
		float b=sin(1.69*t+.8)+.29*sin(2.81*t);
		if(pano){
			float ondeo=sin(TIME*5.91-8.4*UV2.x+1.12*UV2.y);
			vec2 delta=clase>7.5 ? vec2(.02,.18*ondeo+.07) : vec2(.163,.084+.036*ondeo);
			VERTEX.xz+=UV.y*viento.z*(delta+viento.xy*.092);
			VERTEX.y+=UV.y*viento.z*(clase>7.5?.071*ondeo:.025*(ondeo+1.));
			fibra+=UV.y*viento.z*.146*ondeo;
		}
		float roll=.027*b+.036*viento.z;
		float pitch=.017*a+.012*viento.z;
		mat2 r=mat2(vec2(cos(roll),sin(roll)),vec2(-sin(roll),cos(roll)));
		mat2 p=mat2(vec2(cos(pitch),sin(pitch)),vec2(-sin(pitch),cos(pitch)));
		vec3 q=VERTEX+vec3(0.,1.,0.);
		q.yz=r*q.yz;
		q.xy=p*q.xy;
		q+=vec3(.035*b,-1.+.049*a+.014*b,.044*b);
		VERTEX=mix(VERTEX,q,ancla);
		NORMAL.yz=r*NORMAL.yz;
		NORMAL.xy=p*NORMAL.xy;
	}
}

float sello(vec2 q,vec2 o,vec2 r){
	float d=length((q-o)/r);
	return 1.-smoothstep(.865,1.01,d);
}
void fragment(){
	vec3 color=COLOR.rgb;
	ROUGHNESS=.82;
	SPECULAR=.105;
	if (!FRONT_FACING){NORMAL=-NORMAL;}
	if(clase>12.5){
		float borde=min(min(UV2.x,1.-UV2.x),1.-UV2.y);
		float canto=1.-smoothstep(.038,.047,borde);
		float linea=1.-smoothstep(.003,.012,abs(borde-.075));
		color=mix(color,vec3(.977,.698,.279),max(canto,linea));
		color*=.86+.216*texture(grano,UV2*vec2(1.4,4.)).r;
	}else if(clase>11.5){
		ROUGHNESS=.39;
		SPECULAR=.44;
		EMISSION=color*(.071+.76*noche);
	}else if(clase>5.5 && clase<8.5){
		vec2 st=UV2;
		vec2 orla=min(st,1.-st);
		float margen=min(orla.x,orla.y);
		vec3 ribete=mix(vec3(.66,.088,.105),vec3(.985,.698,.249),sur);
		float banda=1.-smoothstep(.031,.04,margen);
		float hilo=1.-smoothstep(.003,.009,abs(margen-.058));
		color=mix(color,ribete,max(banda,hilo));
		if(clase<6.5){
			// Medallón del Alba pintado directamente en las franjas de la vela.
			vec2 q=(st-vec2(.5,.451))*vec2(1.-.472*(st.y-.451),1.39);
			float radio=length(q);
			float aro=1.-smoothstep(.005,.013,abs(radio-.206));
			float rayos=1.-smoothstep(.225,.259+.032*cos(16.*atan(q.y,q.x)),radio);
			vec2 u=vec2(abs(q.x),q.y);
			float huella=sello(u,vec2(0.,-.05),vec2(.083,.056));
			huella=max(huella,sello(u,vec2(.061,-.081),vec2(.045,.039)));
			huella=max(huella,sello(u,vec2(.036,.076),vec2(.033,.052)));
			huella=max(huella,sello(u,vec2(.107,.025),vec2(.029,.043)));
			color=mix(color,ribete,rayos);
			color=mix(color,vec3(.38,.044,.055),1.-smoothstep(.18,.193,radio));
			color=mix(color,vec3(1.,.828,.404),max(huella,aro));
		}
		float costura=1.-smoothstep(.0,.032,abs(fract(st.x*6.+.5)-.5));
		color*=fibra*(.963+.064*texture(grano,st*3.).r+.041*cos(st.x*37.699)-.115*costura);
		BACKLIGHT=.33*color;
		EMISSION=color*.042;
	}else if(clase>2.5 && clase<3.5){
		EMISSION=color*mix(.19,1.62,noche)*(.985+.015*sin(TIME*4.21+sitio.z));
	}else if(clase>1.5 && clase<2.5){
		SPECULAR=.55;
		ROUGHNESS=.36;
		color*=.921+.119*texture(grano,sitio.xy+sitio.z).r;
	}else if(clase>9.5 && clase<10.5){
		color*=.882+.118*sin(123.*UV.y+sitio.y*6.);
	}else{
		vec2 s=vec2(sitio.x+sitio.z,(sitio.y+.37*sitio.z)*5.);
		if(clase>8.5 && clase<9.5){
			s=vec2(sitio.z,sitio.x*8.);
		}else if(clase>10.5){
			s=vec2(sitio.x,sitio.y*5.);
		}
		float veta=texture(grano,s*vec2(.54,1.73)).r;
		float tono=texture(grano,s*.36+vec2(0.,veta*.027)).r;
		color*=.7+.326*veta+.284*tono-.082*abs(sin(s.y*12.17+veta*5.));
		float humedad=1.-smoothstep(-1.02,-.42,sitio.y+.093*veta);
		color*=mix(vec3(1.),vec3(.42,.63,.69),humedad);
		ROUGHNESS-=.52*humedad;
	}
	ALBEDO=color;
}
