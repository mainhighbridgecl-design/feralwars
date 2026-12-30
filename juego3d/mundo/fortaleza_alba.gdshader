shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
uniform float noche = 0.0;
varying vec3 sitio;
varying flat float clase;
varying float pliegue;

void vertex(){
	clase=UV.x;
	sitio=VERTEX;
	pliegue=1.;
	if (clase>19.5 || (clase>12.5 && (clase<14.5 || (clase>15.5 && clase<18.5))) || (clase>3.5 && clase<4.5)){
		vec3 mundo=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
		vec3 aire=soplo_mira(mundo.xz,TIME,clima_mira);
		float libre=UV.y;
		float t=TIME*4.84-dot(mundo.xz,vec2(.44,.22))-6.2*libre+UV2.y*.8;
		// Transformaciones rígidas. La dirección del viento se lleva al
		// marco de cada pieza incluso en los otros tres cuadrantes.
		vec3 local=transpose(mat3(MODEL_MATRIX))*vec3(aire.x,0.,aire.y);
		float fuerza=aire.z*libre;
		if(clase>19.5){
			// El borde libre se dobla con el viento. La costura comparte posición
			// y fase en ambas caras y entre los paños de distinto color.
			VERTEX+=fuerza*(.103*local+vec3(.012*sin(t),.041*(1.+sin(t)),.067*cos(t)));
			pliegue+=.142*fuerza*sin(t);
		}else if(clase<4.5){
			VERTEX+=fuerza*(.07*local+vec3(.015,.048,.013)*sin(t));
		}else if(clase>13.5 && clase<14.5){
			if(sitio.y>14.){
				vec3 cima=vec3(0.,VERTEX.y,0.);
				vec3 rumbo=soplo_mira((MODEL_MATRIX*vec4(cima,1.)).xz,TIME,clima_mira);
				vec3 f=transpose(mat3(MODEL_MATRIX))*vec3(rumbo.x,0.,rumbo.y);
				float angulo=atan(f.z,f.x)*smoothstep(.0,.91,rumbo.z);
				mat2 giro=mat2(vec2(cos(angulo),sin(angulo)),vec2(-sin(angulo),cos(angulo)));
				VERTEX.xz=giro*VERTEX.xz;
				NORMAL.xz=giro*NORMAL.xz;
			}
			VERTEX+=fuerza*(.26*local+NORMAL*.218*sin(t+1.13*libre));
			VERTEX.y+=fuerza*(.116*sin(t*.89)+.077);
			pliegue+=sin(t)*fuerza*.18;
		}else{
			float paso=sin(t-UV2.x*3.21);
			VERTEX+=libre*fuerza*(local*.115+NORMAL*(.211+.093*paso));
			VERTEX.y+=fuerza*.062*(1.+paso);
			pliegue+=.15*paso*fuerza;
		}
	}
}

float linea(vec2 p,vec2 a,vec2 b,float r){
	vec2 d=b-a;
	float l=length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));
	return 1.-smoothstep(r-.009,r+.008,l);
}
float marca(vec2 p,float tipo){
	p.x=abs(p.x);
	if(tipo>15.5 && tipo<16.5){
		// Agujas del norte.
		float figura=linea(p,vec2(0.,-.342),vec2(.277,.078),.026);
		figura=max(figura,linea(p,vec2(0.,-.157),vec2(.257,.206),.029));
		return max(figura,linea(p,vec2(0.,-.312),vec2(0.,.334),.022));
	}
	if(tipo>17.5){
		// Espiga del camino sur.
		float espiga=linea(p,vec2(0.,.343),vec2(0.,-.291),.023);
		for(int j=0;j<3;j++){
			float y=.202-float(j)*.136;
			espiga=max(espiga,linea(p,vec2(.053,y),vec2(.184,y-.139),.043));
		}
		return max(espiga,linea(p,vec2(0.,-.179),vec2(0.,-.326),.043));
	}
	float a=atan(p.y,p.x+.0001);
	float r=length(p);
	float estrella=1.-smoothstep(.181,.206,r);
	float corona=1.-smoothstep(.218,.244+.152*pow(abs(cos(a*4.)),3.),r);
	return max(estrella,corona*smoothstep(.202,.232,r));
}

void fragment(){
	vec3 color=COLOR.rgb;
	ROUGHNESS=.79;
	SPECULAR=.117;
	if (!FRONT_FACING){NORMAL=-NORMAL;}
	if(clase>19.5){
		float hilo=texture(grano,UV2*vec2(2.65,2.11)).r;
		float costura=1.-smoothstep(.014,.032,min(UV2.x,1.-UV2.x));
		color*=pliegue*(.801+.26*hilo+.143*sin(UV2.x*3.141593)-.16*costura);
		BACKLIGHT=color*.21;
		EMISSION=color*(.06+.145*noche);
	}else if(clase>18.5){
		vec2 q=UV2;
		float r=length(q);
		float a=atan(q.y,q.x+.00001);
		float k=round(a*1.27323954);
		float h=a-k*.78539816;
		float punta=1.-.272*mod(k,2.);
		float d=r*(cos(h)/punta+abs(sin(h))*2.67);
		float aa=clamp(fwidth(d),.004,.064);
		vec3 laton=vec3(.744,.431,.156);
		vec3 sol=vec3(1.,.827,.413);
		vec3 fondo=vec3(.167,.158,.218);
		float halo=smoothstep(.923,.934,r)-smoothstep(.957,.969,r);
		color=mix(color,fondo,smoothstep(.953,.972,r));
		color=mix(color,laton,halo);
		color=mix(color,mix(laton,sol,step(h,0.)),1.-smoothstep(.858-aa,.858+aa,d));
		vec2 perla=r*vec2(cos(abs(h)-.392699),sin(abs(h)-.392699));
		color=mix(color,sol,1.-smoothstep(.044,.057,length(perla-vec2(.717,0.))));
		color=mix(color,fondo,1.-smoothstep(.194,.211,r));
		color=mix(color,sol,1.-smoothstep(.139,.155,r));
		color*=.868+.194*texture(grano,sitio.xz*1.53).r;
		ROUGHNESS=.49;
	}else if(clase>14.5 && clase<15.5){
		// Teja a matajunta. UV2.x da la fila y la segunda coordenada el vuelo.
		float v=UV2.y;
		float x=atan(sitio.z,sitio.x)*.15915494+.5;
		float franjas=48.-3.*round(UV2.x*12.);
		float u=fract(x*franjas+.5*round(12.*UV2.x));
		float borde=1.-smoothstep(.003,.029,min(u,1.-u));
		float canto=1.-smoothstep(.013,.109,v+.061*sin(3.14159*u));
		float gr=texture(grano,sitio.xz*.94+sitio.y*.61).r;
		color*=.873+.251*gr+.136*sin(u*3.14159)-.192*borde-.288*canto;
		ROUGHNESS=.62;
	}else if(clase>12.5){
		vec2 st=UV2;
		float libre=clase>13.5 && clase<14.5?1.:0.;
		float borde=min(min(st.x,1.-st.x),min(1.-st.y,mix(1.,st.y,libre)));
		float orla=max(1.-smoothstep(.035,.048,borde),1.-smoothstep(.002,.011,abs(borde-.075)));
		float recogido=1.-abs(st.x*2.-1.);
		float alto=clase<13.5 ? .26 : .182;
		float v=st.y*(1.+recogido*alto);
		float dibujo=marca(vec2(st.x-.5,(v-.684)*1.862),clase);
		color=mix(color,vec3(.991,.745,.329),max(orla,dibujo*(1.-libre)));
		color*=pliegue*(.788+.165*texture(grano,st*vec2(1.4,4.)).r+.152*sin(st.x*18.+st.y*1.674));
		BACKLIGHT=color*.26;
		EMISSION=color*(.066+.133*noche);
	}else if(clase>11.5){
		ROUGHNESS=.37;
		SPECULAR=.44;
		EMISSION=color*(.093+.71*noche);
	}else if(clase>3.5 && clase<4.5){
		BACKLIGHT=color*.25;
		color*=.794+.285*texture(grano,sitio.xy*2.).r;
	}else if(clase>2.5 && clase<3.5){
		EMISSION=color*mix(.153,1.774,noche)*(.987+.013*sin(4.21*TIME+sitio.z));
	}else if(clase>1.5 && clase<2.5){
		color*=.912+.171*texture(grano,sitio.xy+sitio.z).r;
		SPECULAR=.48;
		ROUGHNESS=.38;
	}else if(clase>.5){
		vec2 s=clase>8.5?vec2(sitio.z,sitio.x*7.1):vec2(sitio.z+sitio.x,sitio.y*4.6);
		float g=texture(grano,s*vec2(.46,1.61)).r;
		float anillo=texture(grano,s*vec2(.36,.51)+vec2(0.,.12*g)).r;
		float fase=7.73*s.y+3.37*g+2.8*anillo;
		float fino=1.-smoothstep(.57,1.85,fwidth(fase));
		color*=.656+.402*g+.284*anillo+.058*cos(fase)*fino;
	}else{
		vec2 uv=vec2(sitio.z+sitio.x,sitio.y+.367*sitio.z);
		float gr=texture(grano,uv*.583).r;
		float mancha=texture(grano,uv*2.701).r;
		color*=.751+.301*gr+.18*mancha;
		float humedad=1.-smoothstep(-1.06,-.31,sitio.y+gr*.122);
		color*=mix(vec3(1.),vec3(.37,.60,.674),humedad);
		ROUGHNESS-=.36*humedad;
	}
	ALBEDO=color;
}
