// Agua del mundo (clase 1): malla propia, separada de los cubos sólidos.
// Opaca a propósito: sin transparencia ni lectura de profundidad, barata en GL Compatibility (Android).
// Avance 9D: suma reflejo falso del sol, brillos largos y fresnel suave para acercarse al concept art.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;

#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
varying vec2 brisa_superficie;
uniform vec3 tinte_pantano : source_color = vec3(0.18, 0.34, 0.28);
uniform float mezcla_pantano : hint_range(0.0, 1.0) = 0.30;
uniform vec3 color_espuma : source_color = vec3(0.80, 0.90, 0.78);
uniform float velocidad = 0.6;
uniform float escala_ondas = 0.9;
uniform float fuerza_ondas = 0.10;
uniform float fuerza_espuma = 0.14;
uniform float relieve_normal = 3.0;
uniform float brillo = 0.06;
uniform float oscuro_lados = 0.68;

// Dirección del sol del nodo Sol en principal3d.tscn, aproximada.
// Si cambias la rotación del Sol, ajusta este vector.
uniform vec3 dir_sol = vec3(0.596, 0.375, -0.71);
uniform vec3 color_reflejo : source_color = vec3(1.0, 0.72, 0.36);
uniform vec3 color_luna : source_color = vec3(0.74, 0.84, 0.98);
uniform float fuerza_reflejo : hint_range(0.0, 2.0) = 0.75;
uniform float ancho_reflejo : hint_range(0.02, 0.5) = 0.16;
uniform float largo_reflejo : hint_range(0.1, 3.0) = 1.4;
uniform float fuerza_fresnel : hint_range(0.0, 1.0) = 0.22;

varying vec3 pos_mundo;
varying vec3 normal_mundo;

// Distancia a cada borde activo en unidades de mundo. Interpolar las
// cuatro por separado evita diagonales falsas cuando hay dos orillas.
varying vec4 bordes;
varying flat float tipo_agua;
varying vec2 bajos;

void vertex() {
	tipo_agua = UV2.x;
	float codigo = floor(UV2.y + 0.5);
	float ancho = floor(codigo / 16.0);
	vec4 mascara = mod(floor(codigo / vec4(1.0, 2.0, 4.0, 8.0)), 2.0);
	// En los humedales la esquina de 0 o 3 lleva además dos pesos de 0 a 1.
	vec2 cara = (tipo_agua==15.||tipo_agua==16.) ? 3.*step(vec2(2.),UV) : UV;
	bajos=UV-cara;
	bordes = vec4(cara.x, ancho - cara.x, cara.y, ancho - cara.y) + (1.0 - mascara) * 64.0;
	pos_mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 aire = soplo_mira(pos_mundo.xz,TIME,clima_mira);
	brisa_superficie = aire.xy*aire.z;
	normal_mundo = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float ondas(vec2 p, float t) {
	float a = sin(p.x * escala_ondas + t * 1.3);
	float b = sin((p.x * 0.6 + p.y) * escala_ondas * 1.4 - t * 1.1);
	float c = sin(p.y * escala_ondas * 0.8 + t * 0.7);
	return (a + b + c) / 3.0;
}

float rayas_reflejo(vec2 p, float t) {
	// Rayas alargadas, rotadas en la dirección horizontal del sol.
	vec2 s = normalize(vec2(dir_sol.x, dir_sol.z) + vec2(0.001, 0.0));
	vec2 q = vec2(dot(p, s), dot(p, vec2(-s.y, s.x)));
	float largo = sin(q.x * 0.55 + t * 0.9) * 0.5 + 0.5;
	float fino = sin(q.y * 8.0 + sin(q.x * 0.25 + t) * 1.2) * 0.5 + 0.5;
	float corte = smoothstep(1.0 - ancho_reflejo, 1.0, fino);
	return corte * mix(0.45, 1.0, largo);
}

// Dos bandas ortográficas de las orillas, vistas desde el agua.
uniform sampler2D riberas : source_color, filter_linear_mipmap, repeat_disable;
uniform float corriente_canal = 0.32;
uniform float reflejo_canal = 0.52;

vec3 miraluna(vec3 pos, vec3 camara, vec3 vista, float segundos, vec3 sol, out vec3 normal_canal, out float chispa, out vec3 luz_ribera){
	vec2 p=pos.xz-vec2(144.0,528.0);
	float d=min(p.y,9.0-p.y);
	float tiempo=segundos*corriente_canal;
	vec2 q=p-vec2(tiempo,0.0);
	float ola=sin(q.x*2.15+q.y*1.51+sin(p.y*1.32+tiempo));
	float corta=sin(q.x*5.2-q.y*3.2+ola*1.65-tiempo*1.3);
	float rizo=sin(q.x*13.1+p.y*5.8+2.4*corta+ola);
	float detalle=1.0-smoothstep(14.0,39.0,length(pos-camara));
	float vena=sin(q.x*1.55+q.y*14.0+2.1*ola+0.75*corta+tiempo);
	float deriva=sin(q.x*3.3+q.y*27.0+1.8*vena+2.2*corta);
	float orilla=1.0-smoothstep(0.1,1.65,d);
	float fino=sin(31.0*q.x+8.4*q.y+2.1*rizo+vena+tiempo*2.7)*detalle;
	float retorno=sin(21.0*d-tiempo*5.4+corta+0.5*ola);
	vec2 pendiente=vec2(0.031*ola+0.015*corta+0.011*rizo*detalle+0.004*fino,
		0.029*vena+0.016*deriva*detalle+0.014*ola+0.024*orilla*retorno+0.005*fino);
	normal_canal=normalize(vec3(pendiente.x,1.0,pendiente.y));
	vec3 r=reflect(-vista,normal_canal);
	float lado=smoothstep(-0.05,0.05,r.z);
	float tramo=mix(p.y,9.0-p.y,lado)/max(abs(r.z),0.015);
	float altura=tramo*r.y;
	float u=(p.x+r.x*tramo)/150.0;
	float v=0.5*step(0.0,r.z)+clamp(0.5-altura/24.0,0.012,0.488);
	float valido=(1.0-smoothstep(8.0,11.0,altura))*(1.0-smoothstep(17.0,29.0,tramo));
	valido*=smoothstep(0.0,0.04,u)*(1.0-smoothstep(0.96,1.0,u));
	vec3 cielo=mix(vec3(0.26,0.56,0.69),vec3(0.52,0.77,0.89),1.0-abs(r.y));
	vec3 imagen=textureLod(riberas,vec2(u,v),1.17+0.055*min(30.0,tramo)).rgb;
	vec3 entorno=mix(cielo,imagen,valido);
	float fresnel=pow(1.0-clamp(dot(vista,normal_canal),0.0,1.0),3.0);
	vec3 agua=mix(vec3(0.012,0.18,0.274),vec3(0.048,0.48,0.45),orilla);
	agua*=1.0+0.075*ola+0.05*corta+0.025*deriva;
	vec3 tono=mix(agua,entorno,clamp(reflejo_canal*(0.61+0.75*fresnel),0.0,0.84));
	// Contacto con los sillares y dos líneas de espuma interrumpidas.
	float arco=0.16+0.048*ola+0.019*corta;
	float espuma=1.0-smoothstep(0.012,0.052,abs(d-arco));
	espuma+=0.51*(1.0-smoothstep(0.007,0.031,abs(d-arco*2.17)))*smoothstep(-0.4,0.86,rizo);
	tono*=mix(0.55,1.0,smoothstep(0.08,0.62,d));
	float hilo=smoothstep(0.92,0.999,deriva)*smoothstep(0.55,0.94,corta)*smoothstep(0.22,0.9,vena);
	float brillo_ola=smoothstep(0.955,1.0,rizo)*smoothstep(0.58,0.99,ola)*smoothstep(0.22,0.95,vena);
	tono=mix(tono,vec3(0.72,0.95,0.91),clamp(espuma*(0.34+0.26*corta)+detalle*(hilo*0.48+brillo_ola*0.72),0.0,0.83));
	// Sombra suave junto a los estribos de los tres puentes.
	float estribo=min(abs(abs(pos.x-219.0)-9.0),abs(abs(pos.x-219.0)-42.0));
	estribo=min(estribo,abs(abs(pos.x-219.0)-51.0));
	tono*=0.72+0.28*smoothstep(0.0,1.25,estribo);
	vec3 astro=sol.y>0.0 ? sol : -sol;
	chispa=pow(max(0.0,dot(r,astro)),145.0)*smoothstep(0.0,0.13,astro.y);
	// Intersección del rayo reflejado con el plano de las lámparas.
	luz_ribera=vec3(0.0);
	float noche=1.0-smoothstep(0.04,0.88,smoothstep(-0.13,0.21,sol.y));
	if(noche>0.001 && pos.x>=228.0 && pos.x<=261.0){
		vec2 golpe=pos.xz+1.91*r.xz/max(r.y,0.044);
		float farol=clamp(floor((golpe.x-228.5)/8.0+0.5),0.0,4.0);
		float x_luz=228.5+farol*8.0+0.2*(step(3.5,farol)-step(farol,0.5));
		vec2 delta=vec2(golpe.x-x_luz,abs(golpe.y-532.5)-4.5);
		vec2 eje=normalize(r.xz+vec2(0.0001,0.0));
		float ancho=dot(delta,vec2(-eje.y,eje.x));
		float largo=dot(delta,eje);
		float halo=1.0/(1.0+ancho*ancho*7.0+largo*largo*0.83);
		float raya=1.0/(1.0+ancho*ancho*56.0+largo*largo*2.5);
		float eco=halo*(0.36+0.13*rizo)+raya*(1.20+0.34*vena);
		float ventana=smoothstep(0.52,0.86,imagen.r)*smoothstep(0.12,0.32,imagen.r-imagen.b)*valido;
		luz_ribera=noche*(vec3(1.0,0.456,0.116)*eco+vec3(0.42,0.226,0.077)*ventana);
	}
	return tono;
}

// Lectura de pendiente, remolinos y espuma rota sobre el labio. La fase
// depende del mundo, de modo que se conserva al recargar la misma zona.
uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
vec3 corriente_oeste(vec3 pos, vec3 pendiente, vec2 costa, float roca, vec3 camara, vec3 vista, out vec3 n, out vec3 luz) {
	vec2 p = pos.xz-vec2(135.0,450.0);
	float ribera = costa.x;
	float salto = costa.y;
	float detalle = 1.0-smoothstep(17.0,40.0,length(pos-camara));
	float t = TIME;
	float y = length(vec2(p.y-8.0,3.0));
	// Las bandas avanzan por la pendiente, con una deriva suave en el remanso.
	float fase = y*2.05-(pos.y-14.0)*3.7-t*1.26;
	float onda = sin(fase+1.45*sin(p.x*2.1+0.68*p.y+t*0.47));
	float eco = sin(3.5*p.x+1.15*p.y-1.54*t+onda);
	float remolino = sin(8.3*p.x-2.17*p.y+2.16*eco+t*0.93);
	float rizo = sin(2.7*fase+0.64*eco+1.32*remolino);
	float fino = sin(16.8*p.x+6.3*y-3.3*t+2.2*rizo+onda)*detalle;
	// La textura se estira a lo largo de la caída. En la curva cambian
	// el eje de avance y la longitud de los filamentos de espuma.
	float labio = smoothstep(12.6,15.8,y);
	float curso = mix(p.x-0.7*y,y,labio);
	float transversal = mix(p.y,p.x,labio);
	float bajada = curso-(pos.y-14.0)*1.38;
	vec2 hilo = vec2(transversal+0.064*eco+0.029*rizo,bajada-t*1.63);
	float golpe = texture(grano,hilo*vec2(0.44,0.136)).r;
	float celdas = texture(grano,vec2(p.x+0.07*onda,y-0.56*t)*0.36).r;
	float remanso = 1.0-smoothstep(0.03,1.63,ribera);
	vec2 relieve = vec2(eco+0.44*remolino,onda+0.62*rizo+0.19*fino);
	n = normalize(pendiente+vec3(relieve.x,0.0,relieve.y)*(0.037+0.064*salto));
	vec3 r = reflect(-vista,n);
	float fresnel = pow(1.0-clamp(dot(vista,n),0.0,1.0),3.0);
	vec3 sol = normalize(dir_sol);
	float dia = smoothstep(-0.12,0.18,sol.y);
	vec3 reflejo = mix(vec3(0.18,0.42,0.61),vec3(0.72,0.89,0.95),1.0-clamp(r.y,0.0,1.0));
	float muro = smoothstep(0.05,0.76,r.x)*(1.0-smoothstep(0.04,0.72,r.y*(9.0-p.x)*0.26));
	reflejo = mix(reflejo,vec3(0.36,0.34,0.42)+0.072*eco,muro);
	vec3 fondo = mix(vec3(0.025,0.305,0.385),vec3(0.056,0.53,0.48),remanso);
	fondo *= 1.0+0.09*onda+0.048*eco+0.027*rizo;
	vec3 color = mix(fondo,reflejo,0.16+0.43*fresnel);
	color *= mix(0.63,1.0,smoothstep(-0.04,0.48,ribera));
	// La contracorriente avanza pegada a la base de piedra.
	float orla = abs(ribera-0.151-0.058*onda-0.033*eco);
	float torre = smoothstep(4.53,6.92,p.x);
	float contra = abs(ribera-0.34-0.14*eco-0.09*rizo);
	color *= 1.0-0.24*torre*(1.0-smoothstep(0.0,1.48,ribera));
	float vena = smoothstep(0.59,0.96,remolino*0.55+rizo*0.45);
	float espuma = (1.0-smoothstep(0.015,0.084,orla))*(0.37+0.27*remolino);
	float trazo = smoothstep(0.49,0.74,golpe+0.12*celdas);
	espuma += (0.16+0.31*celdas)*torre*(1.0-smoothstep(0.02,0.12,contra))*smoothstep(-0.25,0.87,onda);
	espuma += salto*(0.15+0.52*trazo+0.26*vena);
	espuma += roca*(0.16+0.67*smoothstep(0.38,0.67,celdas+0.11*rizo));
	espuma += 0.54*detalle*vena*smoothstep(0.42,0.94,onda+0.47*fino)*smoothstep(0.29,0.6,celdas);
	color *= 1.0+0.25*(celdas-0.5)+0.32*salto*(golpe-0.5);
	color = mix(color,vec3(0.78,0.97,0.925),clamp(espuma,0.0,0.97));
	vec3 astro = sol.y>=0.0 ? sol : -sol;
	float destello = pow(max(0.0,dot(astro,r)),104.0)*smoothstep(0.0,0.16,astro.y);
	luz = color*mix(0.024,0.068,dia)+mix(color_luna,color_reflejo,dia)*destello*fuerza_reflejo;
	// Reflejo roto de los dos faroles al norte del tablero.
	if(pos.z>485.0 && dia<0.99){
		vec2 fuente=vec2(pos.x<138.2?135.0:141.4,495.1);
		vec2 punto=pos.xz+r.xz*(16.514-pos.y)/max(0.14,r.y);
		vec2 dif=(punto-fuente)*vec2(1.5,0.47);
		float fuego=1.0-smoothstep(0.03,1.32,dot(dif,dif));
		float halo=1.0-smoothstep(0.02,3.3,distance(fuente,pos.xz));
		luz+=vec3(1.0,0.53,0.17)*(fuego*(0.24+0.58*celdas)+0.12*halo)*(1.0-dia)*smoothstep(485.0,487.5,pos.z);
	}
	return color;
}

// Distancia al pie del cantil. En la zona de rompiente, las ondas respetan
// el giro de la costa y el ancho de cada cortina al entrar en el lago.
float distancia_tramo(vec2 p,vec2 a,vec2 b){
	vec2 d=b-a;
	return length(p-(a+d*clamp(dot(p-a,d)/dot(d,d),0.0,1.0)));
}
vec3 bahia(vec3 pos,vec3 ojo,vec3 sol,out vec3 nor,out vec3 luz){
	vec2 p=pos.xz;
	float z=p.y;
	float x=96.0+3.0*(1.0-smoothstep(418.0,425.0,z))+3.0*smoothstep(448.0,454.0,z)
		+clamp((z-479.62)*0.99,0.0,9.0)
		+clamp((z-488.73)*2.13,0.0,12.65)
		+clamp((z-494.66)*0.836,0.0,10.62)
		+clamp((z-507.4)*0.88,0.0,12.12)
		-1.98*smoothstep(540.0,546.0,z)*(1.0-smoothstep(550.0,555.0,z));
	float diagonal=smoothstep(475.0,485.0,z)*(1.0-smoothstep(513.0,524.0,z));
	if(z<360.0){x=clamp(96.0+0.92*(z-357.3),68.0,99.0);}
	float distancia=(x-p.x)*(1.0-diagonal*0.32);
	float impacto=min(distancia_tramo(p,vec2(132.68,514.71),vec2(141.68,523.61)),
		distancia_tramo(p,vec2(141.1,528.17),vec2(140.83,536.49)));
	if(p.y>560.0){
		float costa=575.5+10.6*smoothstep(149.5,172.9,p.x)
			+3.3*smoothstep(195.8,201.7,p.x)+5.7*smoothstep(202.8,210.5,p.x)
			+5.9*smoothstep(215.66,226.55,p.x);
		costa+=3.36*smoothstep(231.1,237.4,p.x)+5.71*smoothstep(240.0,251.4,p.x)+6.0*smoothstep(252.2,264.5,p.x)+12.6*smoothstep(265.,279.9,p.x);
		float cabo=length(p-vec2(157.35,585.56))-4.06;
		float esquina=length(p-vec2(145.6,572.4))-6.98;
		float playa=p.y-costa+0.37*sin(0.67*p.x);
		distancia=min(min(cabo,esquina),max(distancia,playa));
		if(p.x>230. && p.x<258.){
			float arco=min(length(p-vec2(235.42,609.24)),length(p-vec2(247.13,613.15)))-2.95;
			distancia=min(distancia,arco);
		}
		impacto=min(impacto,distancia_tramo(p,vec2(163.43,586.09),vec2(170.39,585.83)));
	}
	float t=TIME;
	vec2 eje=vec2(p.x*0.78+p.y*0.51,p.y*0.74-p.x*0.35);
	float a=texture(grano,eje*0.047+vec2(0.0,-0.042)*t).r;
	float b=texture(grano,eje*vec2(0.144,0.34)+vec2(0.032,-0.12)*t+0.27*a).r;
	float c=texture(grano,eje*vec2(0.31,0.86)+vec2(-0.025,-0.19)*t+0.29*b).r;
	float cresta=sin(4.1*eje.y+0.82*eje.x+7.0*a+4.3*b-2.37*t);
	float cruz=sin(1.71*p.x-0.85*p.y+7.0*a+2.0*c+1.2*t);
	nor=normalize(vec3(-0.092*cruz+0.22*(b-0.5),1.0,-0.13*cresta+0.19*(a-0.5)));
	float d=distancia+1.47*(a-0.6)+0.84*(b-0.53);
	float energia=1.0-smoothstep(0.71,4.92,impacto+0.44*cruz+0.11*cresta);
	float orilla=1.0-smoothstep(1.0,11.0,d);
	float oleaje=1.0-smoothstep(0.43,3.8,d-0.24*cresta);
	float marea=sin(5.19*d-2.0*t+cruz);
	float arco=sin(impacto*6.8-3.76*t+0.69*cruz+0.45*cresta);
	float celda=0.45*b+0.55*c+0.073*cresta;
	float remolino=smoothstep(0.44,0.73,celda+0.13*arco+0.052*cruz);
	float rastro=smoothstep(0.71,0.944,celda+0.086*cruz);
	float espuma=energia*(0.22+0.54*remolino+0.32*smoothstep(0.81,1.0,arco));
	espuma+=oleaje*(smoothstep(0.32,0.87,celda+0.23*marea)+0.54*smoothstep(0.91,0.99,marea)*b);
	espuma+=0.42*rastro+0.25*smoothstep(0.92,1.0,cresta)*smoothstep(0.53,0.82,c);
	vec3 fondo=mix(vec3(0.058,0.253,0.421),vec3(0.076,0.458,0.572),0.45+0.37*a+0.19*cruz);
	vec3 agua=mix(fondo,vec3(0.17,0.69,0.66),0.74*orilla+0.17*energia);
	agua*=0.94+0.19*(a-0.5)+0.16*(b-0.5)+0.041*cresta;
	float fres=pow(1.0-clamp(dot(nor,ojo),0.0,1.0),3.0);
	agua=mix(agua,vec3(0.47,0.72,0.86),0.6*fres);
	agua=mix(agua,vec3(0.86,1.0,0.974),min(0.98,espuma));
	vec3 astro=sol.y>=0.0?sol:-sol;
	float reflejo=pow(max(0.0,dot(reflect(-ojo,nor),astro)),86.0);
	luz=agua*(0.045+0.074*energia)+reflejo*mix(color_luna,color_reflejo,smoothstep(0.01,0.14,sol.y))*0.71;
	if(p.y>584.0 && abs(p.x-157.35)<32.0){
		vec3 foco=vec3(157.35,15.86,585.56);
		vec3 reflejada=normalize(foco-pos);
		vec3 r=reflect(-ojo,nor);
		float linea=pow(clamp(dot(reflejada,r),0.0,1.0),27.0);
		float rastro_lunar=mix(0.13,0.49,1.0-smoothstep(-0.02,0.21,sol.y));
		luz+=vec3(1.0,0.59,0.17)*rastro_lunar*linea*(0.34+0.63*celda);
	}
	return agua;
}

vec3 remanso(vec3 camara, out vec3 normal_agua, out vec3 luz_agua){
	// Sólo tapas naturales de Pulga y Garrapata. bajos contiene la proximidad del
	// banco y la altura vecina por vértice, continua entre sectores.
	vec2 p=pos_mundo.xz;
	float hora=TIME;
	float brisa=length(brisa_superficie);
	vec2 q=vec2(p.x*.908+p.y*.418,p.y*.908-p.x*.418);
	vec2 flujo=vec2(-.052*hora,-.013*hora)+.083*brisa_superficie;
	float a=texture(grano,q*.058+flujo*.27).r;
	float b=texture(grano,q*vec2(.089,.26)+flujo+.203*a).r;
	float c=texture(grano,q*vec2(.28,.71)+flujo*1.51+.27*b).r;
	float cizalla=sin(.76*p.y-.41*p.x+3.61*a-.45*hora);
	float ola=sin(q.y*6.2+q.x*1.85+8.*a+4.25*b+2.*cizalla-2.38*hora);
	float cruz=sin(q.x*4.1-q.y*1.9+2.32*c-1.6*hora);
	float costa=clamp(bajos.x+.44*(a-.5)+.27*(b-.5),0.,1.);
	float sombra_agua=smoothstep(.05,1.,bajos.y+.24*(a-.5)+.068*ola);
	vec3 n=normalize(vec3((a-.48)*.29+.055*cruz,1.,(b-.48)*.3+.061*ola*(.61+brisa)));
	vec3 v=normalize(camara-pos_mundo);
	vec3 s=normalize(dir_sol);
	float mirada=clamp(dot(v,n),0.,1.);
	float fres=pow(1.-mirada,2.9);
	float calado=clamp(.26+.53*a+.132*b+.078*cruz,0.,1.);
	float cienaga=step(1500.,p.x);
	vec3 profundo=mix(vec3(.046,.243,.313),vec3(.12,.493,.504),calado);
	profundo=mix(profundo,profundo*vec3(.89,1.03,.91),cienaga);
	vec3 claro=mix(vec3(.164,.518,.422),vec3(.45,.699,.471),.67*a+.33*c);
	vec3 base=mix(profundo,claro,.76*smoothstep(.27,.95,costa));
	vec3 espejo=mix(vec3(.32,.601,.69),vec3(.62,.81,.85),smoothstep(.39,.79,a+.18*b));
	base=mix(base,espejo,.74*fres);
	base=mix(base,vec3(.054,.212,.209),(.14+.69*sombra_agua)*smoothstep(.48,.95,costa));
	float pulso=sin(19.*costa+6.*b+1.7*c-2.63*hora);
	float filo=smoothstep(.48,.95,costa)*smoothstep(.57,.86,.67*c+.33*b+.128*pulso);
	float rayas=smoothstep(.854,1.,ola)*smoothstep(.57,.81,.66*c+.26*a+.08*b);
	vec3 astro=s.y>=0.?s:-s;
	float brillo_sol=pow(max(dot(astro,reflect(-v,n)),0.),65.);
	vec3 destello=mix(color_luna,color_reflejo,smoothstep(-.03,.22,s.y));
	base=mix(base,vec3(.78,.96,.862),.59*filo+rayas*(.23+.19*brisa));
	base=mix(base,destello,.59*brillo_sol);
	// Ondas que nacen en los puntos de impacto, coordinadas con vertiente.gd.
	if(p.x>2135. && p.x<2163. && p.y>377. && p.y<424.){
		float d=distancia_tramo(p,vec2(2145.13,407.14),vec2(2145.18,412.53));
		d=min(d,distance(p,vec2(2144.89,415.42)));
		d=min(d,distance(p,vec2(2155.03,386.16)));
		float fuerza=1.-smoothstep(.28,5.45,d);
		float arco=d*7.1-hora*4.9+.63*ola+3.7*a;
		float espuma=smoothstep(.46,.72,.47*b+.49*c+.15*sin(arco));
		float hilo=smoothstep(.85,.995,cos(arco))*(.3+.55*c);
		float rebote=1.-smoothstep(.46,2.24,d+.15*cruz);
		base=mix(base,vec3(.21,.69,.67),.54*fuerza);
		base=mix(base,vec3(.815,.972,.936),min(.96,fuerza*(.42*espuma+hilo)+rebote*(.2+.5*espuma)));
		n=normalize(n+vec3(sin(arco),0.,cruz)*fuerza*.126);
	}
	normal_agua=n;
	luz_agua=base*.055+destello*brillo_sol*.27;
	return base;
}

// Reflejos locales en el foso de Bastión del Alba. Las elipses siguen el
// contorno mojado de las dos quillas. El agua permanece a su cota física.
vec3 darsena(vec2 p, vec3 vista, float ribera, out vec3 pendiente, out vec3 luz){
	float lado=p.y>0.?1.:-1.;
	float hora=TIME+1.73*step(0.,p.y);
	float fuerza=length(brisa_superficie);
	float fase=sin(1.69*hora+.8)+.29*sin(2.81*hora);
	vec2 q=p-vec2(.035*fase,lado*8.45+.044*fase);
	float r=length(vec2((q.x+.08)*.248,q.y))-.714;
	float d=min(r,max(-3.56-p.x,abs(p.y-.18)-4.79));
	float ola=sin(p.y*2.77+p.x*3.67+1.11*TIME);
	float curva=sin(4.58*p.x-5.21*p.y+ola-1.33*TIME);
	float rizo=sin(10.2*p.y+1.27*curva+8.43*p.x-2.05*TIME);
	float fina=sin(19.3*p.y+3.76*ola+curva+1.72*TIME);
	float eco=sin(19.*d+1.16*ola+1.17*curva-TIME*4.2);
	float orilla=1.-smoothstep(.0,2.2,min(ribera,d));
	float a=texture(grano,p*vec2(.36,.58)+vec2(.04*TIME,ola*.07)).r;
	float b=texture(grano,p*vec2(.97,1.63)+vec2(.11*curva,.092*TIME)).r;
	float avance=sin(p.x*5.+18.*p.y+.78*rizo+1.8*curva-TIME*1.87);
	vec2 normal=vec2(ola+.56*rizo+.39*avance,curva+.48*fina+.51*eco*orilla);
	pendiente=normalize(vec3(normal.x*.043,1.,normal.y*.043)+vec3(brisa_superficie.x,0.,brisa_superficie.y)*(.154*a-.077));
	vec3 reflejo=reflect(-vista,pendiente);
	float fresnel=pow(1.-clamp(dot(vista,pendiente),0.,1.),3.);
	vec3 fondo=mix(vec3(.024,.237,.319),vec3(.073,.531,.507),clamp(a*.82+.28*orilla,0.,1.));
	vec3 cielo=mix(vec3(.24,.52,.75),vec3(.63,.83,.93),fresnel);
	float entorno=smoothstep(.0,.37,reflejo.x)*(1.-smoothstep(.31,.91,reflejo.y));
	cielo=mix(cielo,vec3(.348,.393,.456)+.062*ola,entorno);
	vec3 tono=mix(fondo,cielo,.147+.35*fresnel)*(.85+.21*b+.044*rizo);
	// Intersección de la mirada reflejada con la vela mayor de cada barco.
	float corte=reflejo.z+lado*.531*reflejo.x;
	float hasta=-(q.y+lado*.531*(q.x+.527))/(abs(corte)<.006?.006:corte);
	float h=hasta*reflejo.y;
	float u=q.x+.527+reflejo.x*hasta;
	float v=smoothstep(1.18,1.87,h)*(1.-smoothstep(4.91,5.4,h));
	v*=smoothstep(-.24,.19,u)*(1.-smoothstep(2.64-.29*(h-1.7),3.02-.29*(h-1.7),u));
	v*=step(0.,hasta)*(1.-smoothstep(8.,13.5,hasta));
	vec3 pintura=lado>0.?vec3(.625,.119,.132):vec3(.94,.789,.514);
	tono=mix(tono,pintura,.58*v*(.67+.31*avance));
	tono*=.53+.47*smoothstep(.04,.87,d);
	float pulso=.064*curva+.059*ola+.023*rizo;
	float espuma=1.-smoothstep(.016,.093,abs(d-.068-pulso));
	espuma+=.42*(1.-smoothstep(.009,.068,abs(d-.291-1.2*pulso)))*smoothstep(.31,.65,b);
	espuma+=.286*smoothstep(.87,1.,eco)*(1.-smoothstep(.22,1.84,d))*smoothstep(.42,.69,a);
	float brillo_ola=smoothstep(.91,.99,avance)*smoothstep(.2,.91,rizo)*smoothstep(.51,.77,b);
	tono=mix(tono,vec3(.72,.936,.87),clamp(espuma*(.32+.43*b)+brillo_ola*(.62+.16*fuerza),0.,.82));
	float noche=1.-smoothstep(-.11,.12,dir_sol.y);
	luz=tono*mix(.067,.021,noche);
	if(noche>.01){
		vec2 golpe=p+reflejo.xz*(2.92/max(.04,reflejo.y));
		vec2 delta=vec2(golpe.x+3.5,abs(golpe.y)-4.4);
		vec2 eje=normalize(reflejo.xz+vec2(.001,0.));
		float w=dot(delta,vec2(-eje.y,eje.x));
		float l=dot(delta,eje);
		float trazo=1.13/(1.+51.*w*w+1.73*l*l)+.38/(1.+7.*w*w+.73*l*l);
		luz+=vec3(1.,.52,.14)*noche*trazo*(.86+.223*avance);
	}
	return tono;
}

void fragment() {
	float distancia = min(min(bordes.x, bordes.y), min(bordes.z, bordes.w));
	vec3 base = mix(COLOR.rgb, tinte_pantano, mezcla_pantano);
	float t = TIME * velocidad;

	bool canal = normal_mundo.y > 0.5 && abs(pos_mundo.y-14.0)<0.03
		&& pos_mundo.x>=144.0 && pos_mundo.x<=294.0 && pos_mundo.z>=528.0 && pos_mundo.z<=537.0;
	if (tipo_agua > 24.5) {
		vec3 n;
		vec3 luz;
		base = corriente_oeste(pos_mundo,normalize(normal_mundo),UV,UV2.y,CAMERA_POSITION_WORLD,normalize(CAMERA_POSITION_WORLD-pos_mundo),n,luz);
		NORMAL = normalize((VIEW_MATRIX*vec4(n,0.0)).xyz);
		ROUGHNESS = mix(0.20,0.57,UV.y);
		SPECULAR = 0.38;
		EMISSION = luz;
	} else if (canal) {
		vec3 normal_canal;
		float chispa;
		vec3 ribera_nocturna;
		vec3 sol_canal=normalize(dir_sol);
		base=miraluna(pos_mundo,CAMERA_POSITION_WORLD,normalize(CAMERA_POSITION_WORLD-pos_mundo),TIME,sol_canal,normal_canal,chispa,ribera_nocturna);
		NORMAL=normalize((VIEW_MATRIX*vec4(normal_canal,0.0)).xyz);
		float dia_canal=smoothstep(-0.08,0.14,sol_canal.y);
		vec3 luz_canal=mix(color_luna,color_reflejo,dia_canal);
		ROUGHNESS=0.19;
		SPECULAR=0.48;
		EMISSION=ribera_nocturna+base*mix(0.025,brillo,dia_canal)+luz_canal*chispa*fuerza_reflejo*mix(0.26,0.74,dia_canal);
	} else if (normal_mundo.y > 0.5) {
		float mezcla=0.;
		if(tipo_agua==15.||tipo_agua==16.){
			vec2 p=pos_mundo.xz;
			vec2 margen=p.x<1500. ? min(p-vec2(324.,387.),vec2(648.,648.)-p) : min(p-vec2(1926.,234.),vec2(2142.,450.)-p);
			// La poza sigue en el prado y recibe la caída del foso a cota 14.
			vec2 franja=min(p-vec2(2124.,342.),vec2(2172.,438.)-p);
			float costa_prado=min(franja.x,franja.y);
			mezcla=smoothstep(.01,6.,max(min(margen.x,margen.y),costa_prado));
		}
		if(mezcla<1.){
			float o = ondas(pos_mundo.xz, t);
			base *= 1.0 + o * fuerza_ondas;

			float espuma = smoothstep(0.84, 0.98, ondas(pos_mundo.xz * 1.7 + vec2(3.1, 1.7), t * 1.4));
			base = mix(base, color_espuma, espuma * fuerza_espuma);

			// Ribera turquesa con dos frentes de espuma animados por las olas.
			float orilla = 1.0 - smoothstep(0.0, 0.92, distancia);
			// Profundidad aparente según distancia a la ribera.
			base = mix(base, vec3(0.028,0.235,0.34), (1.0-orilla)*0.32);
			base = mix(base, vec3(0.24,0.84,0.73), orilla*0.65);
			float rizo = sin(dot(pos_mundo.xz, vec2(5.3, 3.7)) + 2.0 * t + 3.0 * o);
			float frente = 0.135 + 0.065 * o + 0.028 * rizo;
			float borde = 1.0 - smoothstep(frente * 0.42, frente, distancia);
			float hilo = 1.0 - smoothstep(0.0, 0.045, abs(distancia - frente * 2.0));
			base = mix(base, color_espuma, 0.74 * borde + hilo * (0.16 + 0.13 * rizo));

			// Gradiente analítico de ondas(): evita repetir seis senos por píxel.
			vec2 p = pos_mundo.xz * escala_ondas;
			float diagonal = 1.4 * cos((p.x * 0.6 + p.y) * 1.4 - t * 1.1);
			// Pequeñas crestas discontinuas que siguen la superficie.
			float cresta = sin(p.y * 12.0 + p.x * 2.0 + 4.0 * o - t * 2.3);
			float destello = smoothstep(0.92, 1.0, cresta) * smoothstep(0.28, 0.86, rizo);
			base = mix(base, color_espuma, destello * 0.23);
			float dx = (cos(p.x + t * 1.3) + 0.6 * diagonal) * escala_ondas / 30.0;
			float dz = (0.8 * cos(p.y * 0.8 + t * 0.7) + diagonal) * escala_ondas / 30.0;
			// Las rachas rompen el reflejo y dejan trazos cortos en la ribera.
			vec2 trazo = pos_mundo.xz*vec2(0.16,0.39)-vec2(0.074,0.085)*t;
			float golpe = texture(grano,trazo+0.09*o).r-0.5;
			float pulso = length(brisa_superficie);
			vec2 pendiente = brisa_superficie*(0.135*golpe+0.034*rizo);
			dx += pendiente.x;
			dz += pendiente.y;
			base *= 1.0+golpe*(0.112+0.13*orilla);
			base = mix(base,color_espuma,smoothstep(0.20,0.41,golpe)*pulso*(0.08+0.27*orilla));
			vec3 n_mundo = normalize(vec3(-dx * relieve_normal, 1.0, -dz * relieve_normal));
			NORMAL = normalize((VIEW_MATRIX * vec4(n_mundo, 0.0)).xyz);

			vec3 v = normalize(CAMERA_POSITION_WORLD - pos_mundo);
			float fres = pow(1.0 - clamp(dot(n_mundo, v), 0.0, 1.0), 2.2) * fuerza_fresnel;

			// El cielo de Noche 1 pone la luna exactamente enfrente del sol.
			vec3 s = normalize(dir_sol);
			vec3 astro = s.y >= 0.0 ? s : -s;
			float noche = 1.0 - smoothstep(-0.04, 0.04, s.y);
			float sobre_horizonte = smoothstep(0.0, 0.12, astro.y);

			// ¿Qué parte del cielo vería la cámara reflejada en esta onda?
			vec3 espejo = reflect(-v, n_mundo);
			float alineado = max(dot(espejo, astro), 0.0);

			// Estrecha la franja a los lados, no a lo largo del agua.
			vec2 eje = astro.xz / max(length(astro.xz), 0.001);
			vec2 transversal = vec2(-eje.y, eje.x);
			float desvio = abs(dot(espejo.xz, transversal));
			float franja = pow(alineado, 18.0)
			             * (1.0 - smoothstep(0.035, 0.22, desvio));

			// Las rayas rompen la franja en destellos; fuera de ella no dan luz.
			float rayas = rayas_reflejo(pos_mundo.xz, t);
			float ondas_visibles = mix(0.38, 1.0, clamp(rayas * largo_reflejo, 0.0, 1.0));
			float reflejo = clamp(franja * ondas_visibles * sobre_horizonte
			                    * fuerza_reflejo * (1.0 + fres)
			                    * mix(1.0, 0.72, noche), 0.0, 1.0);

			vec3 color_astro = mix(color_reflejo, color_luna, noche);
			base = mix(base, color_astro, reflejo);

			ROUGHNESS = 0.22;
			SPECULAR = 0.62;
			EMISSION = base * brillo + color_astro * reflejo * 0.24;
			// El resto de ríos y el mar lejano conservan su material.
			if(abs(pos_mundo.y-3.0)<0.02 && pos_mundo.x<303.0 && pos_mundo.z>329.0 && pos_mundo.z<646.0){
				float este=smoothstep(555.0,576.0,pos_mundo.z);
				float valle=smoothstep(36.0,70.0,pos_mundo.x)*(1.0-smoothstep(156.0+125.0*este,173.0+130.0*este,pos_mundo.x));
				valle*=smoothstep(329.0,344.0,pos_mundo.z)*(1.0-smoothstep(626.0,646.0,pos_mundo.z));
				vec3 nueva;
				vec3 destellos;
				vec3 lago=bahia(pos_mundo,v,s,nueva,destellos);
				NORMAL=normalize((VIEW_MATRIX*vec4(mix(n_mundo,nueva,valle),0.0)).xyz);
				base=mix(base,lago,valle);
				EMISSION=mix(EMISSION,destellos,valle);
				SPECULAR=mix(0.62,0.32,valle);
				ROUGHNESS=mix(0.22,0.33,valle);
			}
		}
		if(mezcla>0.){
			vec3 n_estanque;
			vec3 luz_estanque;
			vec3 laguna=remanso(CAMERA_POSITION_WORLD,n_estanque,luz_estanque);
			vec3 nn=normalize((VIEW_MATRIX*vec4(n_estanque,0.)).xyz);
			if(mezcla<1.){
				NORMAL=normalize(mix(NORMAL,nn,mezcla));
				EMISSION=mix(EMISSION,luz_estanque,mezcla);
			}else{
				NORMAL=nn;
				EMISSION=luz_estanque;
			}
			base=mix(base,laguna,mezcla);
			ROUGHNESS=mix(.22,.29,mezcla);
			SPECULAR=mix(.62,.28,mezcla);
		}
	} else {
		// Caída vertical del río de la portada.
		float cauce = dot(pos_mundo.xz, vec2(1.0)) * 7.0;
		float vetas = sin(cauce + sin(cauce * 0.37) + t);
		float caida = sin(pos_mundo.y * 3.0 + t * 11.0 + vetas * 2.0);
		base *= oscuro_lados;
		base = mix(base, color_espuma, smoothstep(0.32, 1.0, vetas) * (0.19 + 0.13 * caida));
		ROUGHNESS = 1.0;
		SPECULAR = 0.0;
		EMISSION = base * brillo * 0.5;
	}

	// La transición acaba antes del nacimiento de las cascadas.
	if(normal_mundo.y>.5 && abs(pos_mundo.y-14.)<.02 && abs(pos_mundo.z-430.)<17. && abs(pos_mundo.x-2154.)<12.){
		vec2 p=pos_mundo.xz-vec2(2154.,430.);
		vec3 ojo=CAMERA_POSITION_WORLD-pos_mundo;
		float f=(1.-smoothstep(11.2,16.98,abs(p.y)))*(1.-smoothstep(42.,77.,length(ojo)));
		if(f>.001){
			vec3 pendiente;
			vec3 luz;
			vec3 puerto=darsena(p,normalize(ojo),distancia,pendiente,luz);
			base=mix(base,puerto,f);
			NORMAL=normalize(mix(NORMAL,(VIEW_MATRIX*vec4(pendiente,0.)).xyz,f));
			EMISSION=mix(EMISSION,luz,f);
			ROUGHNESS=mix(ROUGHNESS,.28,f);
			SPECULAR=mix(SPECULAR,.34,f);
		}
	}
	// Los tres pasos de Bastión. Las pequeñas ondas de contacto son locales
	// y no necesitan leer el fondo ni desplazar las celdas de la orilla.
	if(normal_mundo.y>.5 && abs(pos_mundo.y-14.)<.02){
		vec2 q=pos_mundo.xz-vec2(2234.,430.);
		bool este=q.x>69. && q.x<94. && abs(q.y)<14.;
		bool norte=q.y<0.;
		if(este || (abs(q.x)<14. && abs(q.y)>69. && abs(q.y)<94.)){
			float paso=este?q.x:abs(q.y);
			float lado=este?q.y:q.x;
			float fin=(!este && norte)?84.5:87.5;
			float canto=(este?lado>0.:lado<0.)?5.:4.67;
			float d=abs(lado)-canto;
			float tramo=(fin-75.)/((!este && norte)?3.:4.);
			float esp=(paso-75.)/tramo;
			float pilon=abs(esp-round(esp))*tramo;
			float claro=smoothstep(71.9,75.,paso)*(1.-smoothstep(fin+.61,fin+4.4,paso));
			float local=claro*(1.-smoothstep(2.2,8.9,d))*(1.-smoothstep(41.,72.,length(CAMERA_POSITION_WORLD-pos_mundo)));
			if(local>.001){
				float cuerpo=length(vec2(pilon,max(0.,d)))-.256;
				float ribera=min(d,cuerpo);
				float veta=texture(grano,pos_mundo.xz*.643+TIME*vec2(.012,.064)).r;
				float rizo=sin(17.*ribera+sin(paso*5.21+TIME)+veta*5.1-TIME*3.46);
				float onda=sin(4.64*paso+1.7*TIME+.86*rizo);
				float cresta=abs(ribera-.135+.081*onda+.052*rizo);
				float contacto=(1.-smoothstep(.012,.093,cresta))*(.39+.52*veta);
				float eco=smoothstep(.86,1.,rizo)*smoothstep(.39,.65,veta);
				vec3 agua=mix(vec3(.026,.258,.333),vec3(.106,.577,.582),veta);
				agua*=.53+.47*smoothstep(.016,.91,ribera);
				agua+=.022*onda+.025*rizo;
				agua=mix(agua,vec3(.709,.923,.852),contacto+.291*eco);
				float noche=1.-smoothstep(-.11,.12,dir_sol.y);
				float x=min(abs(paso-75.+onda*.15),abs(paso-fin+onda*.15));
				float reflejo=.693/(1.+x*x*5.37+max(0.,d)*.67);
				base=mix(base,agua,local*.84);
				EMISSION=mix(EMISSION,agua*.046+vec3(1.,.472,.111)*noche*reflejo*(.62+.36*rizo),local);
			}
		}
	}
	// La corriente del foso acelera hacia las salidas reales a cota 14.
	if(normal_mundo.y>.5 && abs(pos_mundo.y-14.)<.02 && pos_mundo.x>2144. && pos_mundo.x<2165. && pos_mundo.z>380. && pos_mundo.z<420.){
		vec2 p=pos_mundo.xz;
		float x=p.y<398.?2157.:2148.;
		float d=p.x-x;
		float costa=p.y<398.?abs(p.y-386.1)-.96:min(min(abs(p.y-407.14)-1.1,abs(p.y-410.9)-2.24),abs(p.y-415.42)-.55);
		float peso=(1.-smoothstep(.0,1.17,costa))*(1.-smoothstep(.0,5.82,abs(d)))*step(-.01,d);
		float flujo=d*.42+TIME;
		float cono=texture(grano,vec2(p.y*.54,flujo*.71)).r;
		float espuma=texture(grano,vec2(p.y*1.71+cono*.143,flujo*1.3+cono*.246)).r;
		float vena=smoothstep(.47,.73,espuma*.54+cono*.46);
		vec3 salto=mix(vec3(.058,.391,.453),vec3(.34,.714,.708),cono);
		salto=mix(salto,vec3(.812,.936,.964),clamp(.48*vena+.27*(1.-smoothstep(.0,.54,d)),0.,1.));
		base=mix(base,salto,peso);
		EMISSION=mix(EMISSION,salto*.112,peso);
	}
	ALBEDO = clamp(base, 0.0, 1.0);
}
