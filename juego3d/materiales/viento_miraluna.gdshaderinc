// x = multiplicador de viento, y = nubosidad suavizada por el ciclo del cielo.
uniform vec2 clima_mira = vec2(1.0,0.0);

// El frente cruza el mapa a 7,7 unidades/s. Toda la vegetación consulta
// el mismo campo en coordenadas mundiales, incluso al recargar un sector.
// xy = dirección unitaria en el plano XZ, z = intensidad local.
vec3 soplo_mira(vec2 sitio, float t, vec2 clima) {
	vec2 avance=vec2(0.92,0.39191836);
	vec2 lado=vec2(-avance.y,avance.x);
	vec2 distancia=sitio-vec2(115.5,346.5);
	float ancho=dot(distancia,lado);
	float paso=t-dot(distancia,avance)/7.7;
	float ola=(paso-2.85)*0.62831853 + 0.53*sin(paso*0.2617994+ancho*0.053);
	float frente=smoothstep(0.005,0.992,cos(ola));
	float rizo=sin(paso*1.57079633+ancho*0.175);
	float brisa=0.07+0.038*rizo;
	float fuerza=brisa+frente*(0.90+0.074*rizo)+clima.y*(0.15+0.23*frente);
	vec2 rumbo=normalize(avance+lado*(0.24*sin(paso*0.31415927+ancho*0.028)+0.095*rizo));
	return vec3(rumbo,clamp(clima.x*fuerza,0.,1.25));
}

// Deflexión continua de la madera. Las puntas de las hojas vibran sobre
// ese arco y el final de cada cortina del sauce responde con más retardo.
vec3 curva_mira(vec3 p, float altura, float flex, float tira, float t, vec2 clima) {
	float arco=smoothstep(0.68,6.45,altura);
	float u=t-0.24*arco-0.41*tira;
	vec3 aire=soplo_mira(p.xz,u,clima);
	vec2 lateral=vec2(-aire.y,aire.x);
	float fase=2.0943951*u-dot(p.xz,vec2(0.27,0.144));
	float hoja=flex*sin(8.37758*t+altura*3.2-dot(p.xz,vec2(2.63,1.64)));
	float peso=arco*(0.26+0.74*arco);
	float arco_x=peso*(0.55+0.092*sin(fase));
	float fleco=tira*(0.63+0.156*sin(fase*2.-1.2*tira));
	float sesgo=(0.09*peso+0.135*tira)*sin(fase+1.42)+0.044*hoja;
	vec2 d=aire.xy*(arco_x+fleco+0.037*hoja)+lateral*sesgo;
	float dy=0.037*hoja+0.156*tira*aire.z-0.057*peso*aire.z;
	return vec3(d.x,dy,d.y)*aire.z*smoothstep(0.56,1.05,altura);
}

vec2 hierba_mira(vec3 p, float t) {
	vec3 aire=soplo_mira(p.xz,t,clima_mira);
	float onda=sin(4.1887902*t-dot(p.xz,vec2(0.75,0.39))+p.y*0.54);
	return (aire.xy*(0.83+0.17*onda)+vec2(-aire.y,aire.x)*(0.19*onda))*aire.z;
}
