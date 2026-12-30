shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"

uniform vec2 historia_mira[9];
uniform float resto_mira = -1.0;

vec2 clima_previo(float edad) {
	if(resto_mira<0.){return clima_mira;}
	if(edad<=resto_mira){return mix(clima_mira,historia_mira[0],edad/max(resto_mira,0.00001));}
	float f=clamp(2.*(edad-resto_mira),0.,8.);
	int i=min(7,int(f));
	return mix(historia_mira[i],historia_mira[i+1],f-float(i));
}

mat2 giro_flor(float a) {
	float s=sin(a);
	float c=cos(a);
	return mat2(vec2(c,s),vec2(-s,c));
}

void vertex(){
	vec3 inicio=MODEL_MATRIX[3].xyz;
	if(INSTANCE_CUSTOM.w>1.5){
		// Decidir en el instante de salida. Una ráfaga que se aleja no
		// retira los pétalos que ya han emprendido el vuelo.
		float fase=INSTANCE_CUSTOM.y;
		float altura=INSTANCE_CUSTOM.z;
		float edad=fract(TIME*0.25+fase)*4.;
		float salida=TIME-edad;
		vec2 clima=clima_previo(edad);
		vec3 impulso=soplo_mira(inicio.xz,salida,clima);
		float umbral=INSTANCE_CUSTOM.w-2.;
		float nace=smoothstep(umbral,umbral+0.078,impulso.z);
		float variacion=fract(13.31*fase+7.7*umbral);
		float duracion=clamp(1.21+0.294*altura+0.7*variacion+0.44*impulso.z,2.1,3.96);
		float a=edad/duracion;
		float escala=nace*smoothstep(0.,0.09,edad)*(1.-smoothstep(0.83,1.,a));
		if(escala<=0.){
			VERTEX=inicio;
		}else{
			vec3 raiz=inicio+curva_mira(inicio,altura,0.,0.,salida,clima);
			vec2 v0=impulso.xy*impulso.z;
			float velocidad=1.85+1.04*variacion;
			// Integramos tres tramos de vuelo. Un cambio de dirección
			// modifica el recorrido restante sin deshacer la distancia ganada.
			float paso1=min(edad,0.85);
			float paso2=clamp(edad-0.85,0.,1.05);
			float paso3=max(0.,edad-1.90);
			vec2 avance=v0*paso1;
			if(paso2>0.){
				vec3 medio=soplo_mira(raiz.xz+avance*velocidad,salida+0.85,clima_previo(edad-0.85));
				vec2 v1=mix(v0,medio.xy*medio.z,0.72);
				avance+=v1*paso2;
				if(paso3>0.){
					vec3 fin=soplo_mira(raiz.xz+avance*velocidad,salida+1.9,clima_previo(edad-1.9));
					avance+=mix(v1,fin.xy*fin.z,0.72)*paso3;
				}
			}
			float giro=TAU*fase+edad*(3.2+variacion*3.2);
			float remolino=sin(PI*a);
			float giro_lento=TAU*variacion+edad*(1.93+umbral);
			vec3 centro=raiz;
			centro.xz+=avance*velocidad;
			centro.xz+=remolino*(vec2(-impulso.y,impulso.x)*(0.18+0.39*variacion)*sin(giro_lento)+impulso.xy*0.13*cos(giro));
			centro.y-=(altura-0.05)*(a*(0.54+0.46*a));
			centro.y+=remolino*(0.13*sin(giro)+0.51*impulso.z);
			// Desvanecer por tamaño antes de tapar el objetivo de la cámara.
			escala*=smoothstep(0.32,0.96,distance(centro,CAMERA_POSITION_WORLD));
			vec3 petalo=(VERTEX-inicio)*escala;
			mat2 cabeceo=giro_flor(1.17*sin(giro)+0.34);
			mat2 rotacion=giro_flor(giro_lento+0.46*sin(giro));
			petalo.xy=cabeceo*petalo.xy;
			petalo.xz=rotacion*petalo.xz;
			NORMAL.xy=cabeceo*NORMAL.xy;
			NORMAL.xz=rotacion*NORMAL.xz;
			VERTEX=centro+petalo;
		}
	}else{
		// Los sueltos en el camino apenas saltan cuando pasa la cresta.
		vec3 soplo=soplo_mira(inicio.xz,TIME,clima_mira);
		float pulso=smoothstep(0.56,1.19,soplo.z);
		float salto=pulso*(0.5+0.5*sin(5.23598776*TIME+dot(inicio.xz,vec2(15.1,3.7))));
		VERTEX.xz+=soplo.xy*(0.084*salto);
		VERTEX.y+=salto*(0.056+0.042*UV.x);
	}
}
void fragment(){
	ALBEDO=mix(COLOR.rgb*vec3(1.,0.45,0.59),COLOR.rgb,smoothstep(0.,0.72,UV.x));
	float nervio=0.5+0.5*cos(27.*(UV.y-0.5)/(UV.x+0.22));
	ALBEDO*=0.905+0.095*nervio;
	ALBEDO+=vec3(0.08,0.074,0.066)*smoothstep(0.59,1.,UV.x);
	EMISSION=COLOR.rgb*0.19;
	BACKLIGHT=COLOR.rgb*0.29;
	ROUGHNESS=0.86;
}
