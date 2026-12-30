shader_type sky;
// Miraluna: texturas cilíndricas con alfa. Se conserva el cielo original fuera del valle.
uniform sampler2D sierras : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D altocumulos : source_color, repeat_enable, filter_linear_mipmap;
uniform float valle_miraluna = 0.0;
uniform float alba = 0.0;
uniform vec2 luz_lunar = vec2(0.0,1.0);
uniform float nubosidad = 0.0;
uniform bool detalle = true;
uniform float resplandor = 0.0;

uniform vec3 hacia_sol = vec3(0.596, 0.375, -0.710);
uniform vec4 tinte_solar : source_color = vec4(1.0, 0.98, 0.94, 1.0);
uniform float velo_estacional : hint_range(0.0, 1.0) = 0.0;

// Dos vueltas del frente por una de la capa lejana, sin saltos al reiniciar.
uniform float fase_estrellas = 0.0;
uniform float fase_viento = 0.0;
uniform bool mostrar_nubes = true;

float cielo_semilla(vec2 p) {
	vec3 h = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

// R: opacidad, G: luz integrada en el volumen, B: turbulencia continua.
// Muestreo circular. La capa lejana se desplaza más despacio.
uniform sampler2D cumulos : repeat_enable, filter_linear_mipmap;
vec3 estrato(vec3 cielo, vec2 uv, float fuerza, vec3 sombra, vec3 luz, float halo) {
	vec2 datos = textureLod(cumulos,vec2(uv.x,clamp(uv.y,0.01,0.99)),detalle ? 0.0 : 1.0).rg;
	float brillo = clamp(datos.g/max(0.001,datos.r),0.0,1.0);
	float borde = (1.0-datos.r)*halo;
	vec3 vapor = mix(sombra,luz,smoothstep(0.03,0.92,brillo));
	vapor += luz*(0.35*borde+0.12*halo*brillo);
	return mix(cielo,vapor,datos.r*fuerza);
}

vec3 cielo_nocturno(vec3 fondo, vec3 vista, vec3 sol_dir, float viento) {
	// Coordenadas de la bóveda, no de la pantalla: sin costura al girar 360°.
	vec2 q = 92.0 * vista.xz / (1.0 + max(vista.y, 0.0));
	vec2 huella = fwidth(q);
	float aa = clamp(0.5 * max(huella.x, huella.y), 0.025, 0.24);

	float penumbra = 1.0 - smoothstep(-0.04, 0.12, sol_dir.y);
	if (vista.y <= 0.0 || penumbra <= 0.0) {
		return fondo;
	}

	float altura = smoothstep(0.015, 0.17, vista.y);
	float noche = 1.0 - smoothstep(-0.20, -0.025, sol_dir.y);
	float hacia_luna = dot(vista, -sol_dir);

	// Pocas estrellas, con tamaños distintos y un centelleo tenue.
	vec2 celda = floor(q);
	float semilla = cielo_semilla(celda);
	if (semilla > 0.91 && noche > 0.0) {
		vec2 centro = 0.32 + 0.36 * vec2(
			cielo_semilla(celda + vec2(23.0, 4.0)),
			cielo_semilla(celda + vec2(9.0, 37.0))
		);
		float radio = mix(0.075, 0.16, (semilla - 0.91) / 0.09);
		float distancia = length(fract(q) - centro);
		float punto = 1.0 - smoothstep(max(0.0, radio - aa), radio + aa, distancia);
		float pulso = 0.80 + 0.20 * sin(TAU * ((96.0+floor(semilla*203.0))*viento + 9.0*semilla));

		// En torno al disco lunar el resplandor borra las estrellas.
		float fuera_del_halo = 1.0 - smoothstep(0.990, 0.999, hacia_luna);
		fondo += vec3(0.66, 0.76, 0.92) * punto * pulso
		       * noche * altura * fuera_del_halo;
	}

	return fondo;
}

float crater(vec2 p, vec2 centro, float radio) {
	return 1.0 - smoothstep(radio * 0.70, radio, length(p - centro));
}

// La tormenta es opaca. La luz difusa atraviesa el estrato del fondo
// y recorta el borde inferior del frente oscuro que pasa sobre el jugador.
uniform sampler2D banco_tormenta : repeat_enable, filter_linear_mipmap;

vec3 temporal(vec3 v, float dia) {
	float h = asin(clamp(v.y,0.0,1.0));
	float a = atan(v.z,v.x+0.000001)/TAU;
	float avance = a+fase_viento;
	float lod = detalle ? 0.0 : 1.0;
	vec2 polo = vec2(0.31+fase_viento,0.5)+v.xz*vec2(0.12,0.46);
	float techo = textureLod(banco_tormenta,polo,3.6+lod).r;
	vec3 grafito = vec3(0.095,0.104,0.136);
	vec3 plomo = vec3(0.325,0.35,0.412);
	vec3 alto = mix(grafito,plomo,techo*0.78);
	vec3 cielo = alto;
	if (h<0.97) {
		float onda = sin(TAU*avance*3.0+0.4);
		float relieve = textureLod(banco_tormenta,vec2(avance,0.75-h*0.69),1.85+lod*0.48).r;
		float borde = 0.32+0.096*onda+0.037*sin(TAU*avance*6.0)+0.040*(relieve-0.4);
		float d = h-borde;
		float claridad = 0.5+0.5*cos(TAU*(avance*2.0+0.13));
		vec3 perla = mix(vec3(0.60,0.65,0.755),vec3(1.0,0.88,0.75),claridad);
		vec3 fondo = mix(perla,plomo,smoothstep(0.015,0.52,h+0.06*(techo-0.4)));
		float volumen = textureLod(banco_tormenta,vec2(a+0.5*fase_viento,clamp(h*1.14,0.01,0.97)),1.22+lod*0.55).r;
		vec3 lejos = mix(vec3(0.25,0.27,0.34),vec3(0.68,0.69,0.74),volumen);
		fondo = mix(fondo,lejos,0.51*(1.0-smoothstep(0.14,0.30,h)));
		float filo = 1.0-smoothstep(0.0,0.096,abs(d+0.034));
		fondo += vec3(0.20,0.18,0.15)*filo*(0.3+claridad);
		vec3 base = mix(grafito,plomo,0.18+0.66*relieve);
		float manto = textureLod(banco_tormenta,vec2(avance+0.065,clamp(0.40-d*0.91,0.03,0.94)),1.65+lod*0.55).r;
		base += vec3(0.19,0.18,0.18)*(manto-0.3);
		base += vec3(0.085,0.084,0.10)*(1.0-smoothstep(0.0,0.09,d));
		cielo = mix(fondo,base,smoothstep(-0.081,0.059,d));
		cielo = mix(cielo,alto,smoothstep(0.52,0.96,h));
	}
	return cielo*mix(vec3(0.47,0.54,0.69),vec3(1.0),dia);
}

void sky() {
	vec3 v = normalize(EYEDIR);
	vec3 s = normalize(hacia_sol);
	vec3 luna = -s;

	float dia = smoothstep(-0.13, 0.21, s.y);
	float ocaso = 1.0 - smoothstep(0.06, 0.27, abs(s.y));
	float altura = pow(clamp(v.y, 0.0, 1.0), 0.48);

	vec3 cenit = mix(vec3(0.018, 0.030, 0.118),
	                 vec3(0.048, 0.26, 0.68), dia);
	vec3 horizonte = mix(vec3(0.105, 0.108, 0.310),
	                     vec3(0.71, 0.86, 0.96), dia);

	// El último resplandor queda hacia el sol, no en todo el horizonte.
	float gris_dia = velo_estacional * dia;
	cenit = mix(cenit, vec3(0.39, 0.43, 0.48), gris_dia);
	horizonte = mix(horizonte, vec3(0.64, 0.66, 0.68), gris_dia);

	float frente = smoothstep(-0.38, 0.94, dot(v,s));
	float luz = ocaso * (1.0 - 0.65*gris_dia);
	vec3 fuego = mix(vec3(1.20,0.31,0.035),vec3(1.28,0.55,0.69),alba);
	vec3 rosa = mix(vec3(0.78,0.113,0.062),vec3(0.64,0.33,0.68),alba);
	cenit = mix(cenit,mix(vec3(0.095,0.064,0.29),vec3(0.16,0.15,0.48),alba),luz);
	horizonte = mix(horizonte,mix(rosa,fuego,frente),luz);
	vec3 fondo = mix(horizonte,cenit,altura);
	float velo = smoothstep(0.02,0.24,v.y)*(1.0-smoothstep(0.24,0.62,v.y));
	fondo = mix(fondo,rosa,velo*luz*0.53);
	if (v.y < 0.0) {
		vec3 bajo = mix(vec3(0.035, 0.050, 0.075),
		                vec3(0.17, 0.22, 0.19), dia);
		fondo = mix(horizonte, bajo, smoothstep(0.0, 0.32, -v.y));
	}

	// Los reflejos reciben los colores del cielo, no discos brillantes.
	float cierre = smoothstep(0.48,0.88,nubosidad);
	if (cierre<1.0 && !AT_CUBEMAP_PASS && v.y > 0.0) {
		float ds = dot(v, s);
		float disco_sol = smoothstep(0.99890, 0.99913, ds);
		fondo += tinte_solar.rgb * (1.0 - 0.35 * velo_estacional)
		       * (0.16 * smoothstep(0.98, 1.0, ds) + 2.2*disco_sol);

		float dl = dot(v, luna);
		float salida = smoothstep(-0.025, 0.045, luna.y);
		if (dl > 0.978 && salida > 0.0) {
			vec3 derecha = normalize(cross(vec3(0.0, 1.0, 0.0), luna));
			vec3 arriba = cross(luna, derecha);
			vec2 p = vec2(dot(v, derecha), dot(v, arriba)) / 0.054;
			float r = length(p);
			float disco = 1.0 - smoothstep(0.94, 1.03, r);
			float halo = 1.0 - smoothstep(0.8, 3.8, r);

			float marcas = 0.16 * crater(p, vec2(-0.29, 0.20), 0.27)
			             + 0.10 * crater(p, vec2(0.25, -0.32), 0.19)
			             + 0.08 * crater(p, vec2(0.37, 0.29), 0.12);
			vec3 plata = vec3(0.83, 0.89, 1.0)
			           * (1.0 - marcas - 0.12 * smoothstep(0.66, 1.0, r));
			float hemisferio = sqrt(max(0.0,1.0-dot(p,p)));
			float iluminada = smoothstep(-0.04,0.04,dot(vec2(p.x,hemisferio),luz_lunar));
			plata = mix(fondo*0.68,plata*1.45,iluminada);
			fondo += vec3(0.075,0.105,0.17)*halo*halo*salida*(0.6+0.4*luz_lunar.y);
			fondo = mix(fondo, plata, disco * salida);
		}
	}
	if (cierre<1.0 && !AT_CUBEMAP_PASS) {
		fondo = cielo_nocturno(fondo, v, s, fase_estrellas);
	}
	float dorado = 1.0 - smoothstep(0.01, 0.26, abs(s.y));
	float franja_horizonte = 1.0 - smoothstep(0.0, 0.44, abs(v.y));
	fondo += mix(vec3(0.31,0.087,0.009),vec3(0.34,0.11,0.19),alba) * dorado * franja_horizonte * (0.55 + 0.45 * dot(v, s));
	vec3 gris = vec3(0.34, 0.43, 0.55) * mix(0.22, 1.0, smoothstep(-0.16, 0.2, s.y));
	if (cierre<1.0 && mostrar_nubes && !AT_CUBEMAP_PASS && v.y>0.0 && v.y<0.99999) {
		float rumbo = atan(v.z,v.x)/TAU;
		float a = rumbo + fase_viento;
		float elev = asin(v.y);
		float halo = smoothstep(0.68,1.0,abs(dot(v,s)));
		float sol = smoothstep(0.98,1.0,abs(dot(v,s)));
		float tormenta = smoothstep(0.04,0.98,nubosidad);
		vec3 sombra = mix(vec3(0.028,0.038,0.096),vec3(0.36,0.51,0.73),dia);
		sombra = mix(sombra,mix(vec3(0.32,0.115,0.23),vec3(0.40,0.23,0.51),alba),luz);
		vec3 cima = mix(vec3(0.10,0.145,0.27),vec3(1.02,1.03,1.05),dia);
		cima = mix(cima,fuego+vec3(0.18,0.22,0.14),luz);
		cima = mix(cima,sombra*1.32,tormenta*0.78);
		sombra *= 1.0-tormenta*0.51;
		float op = smoothstep(0.015,0.095,elev)*(1.0-0.73*sol*(1.0-tormenta));
		float velo_alto = textureLod(cumulos,vec2(rumbo+fase_viento*0.5,min(elev*1.36,0.99)),1.0).b;
		float cubierta = smoothstep(0.57-0.48*tormenta,0.94-0.29*tormenta,velo_alto);
		fondo = mix(fondo,mix(cima,sombra,tormenta),cubierta*(0.18+0.75*tormenta)*op*(1.0-smoothstep(0.52,0.73,elev)));
		if (detalle && elev<0.32) {
			vec2 lejos = vec2(rumbo*2.0+fase_viento+0.43,(elev-0.026)*4.6+0.176);
			fondo = estrato(fondo,lejos,op*0.56,mix(sombra,horizonte,0.33),cima,halo);
		}
		if (detalle && elev>0.20 && elev<1.22) {
			vec2 altas = vec2(rumbo+fase_viento*0.5+0.37,(elev-0.36-0.10*sin(TAU*(rumbo*2.0+fase_viento)))*2.4+0.176);
			float fina = (1.0-smoothstep(0.60,0.78,elev))*smoothstep(0.20,0.36,elev)*smoothstep(0.26,0.73,velo_alto);
			fondo = estrato(fondo,altas,op*fina*0.49,mix(sombra,cima,0.54),cima,halo);
		}
		float base = 0.164+0.058*sin(a*TAU*2.0);
		float altura_nube = 0.40+0.065*cos(a*TAU*2.0);
		vec2 uv = vec2(a+0.022,(elev-base)/altura_nube+0.176);
		uv += (velo_alto-0.5)*vec2(0.002,0.033);
		fondo = estrato(fondo,uv,op*0.96,sombra,cima,halo);
	}
	fondo = mix(fondo, gris, nubosidad * (0.42 + 0.21 * franja_horizonte));
	if (cierre>0.0) {
		vec3 gris_frente = vec3(0.40,0.41,0.43)*mix(0.48,1.0,dia);
		vec3 techo = AT_CUBEMAP_PASS ? gris_frente : temporal(v,dia);
		fondo = mix(fondo,techo,cierre);
		horizonte = mix(horizonte,gris_frente,cierre);
		gris = mix(gris,gris_frente,cierre);
	}
	vec3 cielo_previo = fondo;
	if (!AT_CUBEMAP_PASS && v.y < 0.20) {
		vec2 rumbo = normalize(v.xz + vec2(0.00001));
		vec2 q = rumbo;
		float h = 0.002 + 0.032*sin(q.x*14.0+q.y*8.0) + 0.023*cos(q.y*31.0-q.x*3.0) + 0.006*sin(q.x*83.0+q.y*37.0);
		h = floor(h*90.0)/90.0;
		float h2 = -0.042 + 0.038*cos(q.x*22.0+q.y*7.0) + 0.016*sin(q.x*52.0);
		vec3 roca = mix(vec3(0.035,0.065,0.16),vec3(0.20,0.36,0.45),dia);
		roca = mix(roca,vec3(0.39,0.21,0.31),ocaso*0.75);
		roca = mix(roca,gris*0.38,cierre);
		vec3 bruma = mix(horizonte,gris,nubosidad*0.7);
		float ladera = 1.0-smoothstep(h-0.009,h+0.009,v.y);
		float cerca = 1.0-smoothstep(h2-0.007,h2+0.007,v.y);
		fondo = mix(fondo,mix(roca,bruma,0.70),ladera);
		fondo = mix(fondo,mix(roca,bruma,0.34),cerca);
		fondo = mix(fondo,roca*0.42,smoothstep(0.17,0.72,-v.y));
	}
	if (!AT_CUBEMAP_PASS && valle_miraluna > 0.001 && v.y < 0.56) {
		float u = atan(v.z, v.x + 0.000001) / TAU + 0.5;
		float lat = 0.75 - asin(clamp(v.y,-1.0,1.0)) * 8.0 / TAU;
		vec2 coord = vec2(u, clamp(lat,0.004,0.996));
		vec4 sierra = textureLod(sierras, coord, detalle ? 0.0 : 1.0);
		float despejado = (1.0-cierre)*(1.0-nubosidad*0.58);
		vec3 aire = cielo_previo;
		if (mostrar_nubes && v.y > 0.09) {
			vec4 nube = textureLod(altocumulos, coord+vec2(fase_viento*0.5,0.0),detalle ? 0.0 : 1.0);
			vec3 borde = mix(nube.rgb, nube.rgb*vec3(1.15,0.67,0.5),ocaso);
			aire = mix(aire,borde,nube.a*0.68*despejado*dia*smoothstep(0.0,0.045,lat));
		}
		vec3 tintado = mix(vec3(0.085,0.14,0.29),vec3(1.0),dia);
		vec3 cerro = sierra.rgb*tintado;
		// El último plano toma el color del aire. El relieve cercano
		// conserva el contraste aun con luna y con cielo cargado.
		float cota = smoothstep(0.01,0.30,v.y);
		float calima = (0.035+0.185*cota)*(0.48+0.52*dia);
		cerro = mix(cerro,horizonte,calima);
		float borde_sol = smoothstep(0.78,1.0,dot(v,s))*ocaso*despejado;
		cerro += vec3(0.21,0.093,0.052)*borde_sol*cota;
		cerro = mix(cerro,cerro*vec3(1.12,0.69,0.71)+horizonte*0.1,ocaso*0.8);
		cerro = mix(cerro,gris*0.72,0.72*cierre + 0.15*velo_estacional);
		float fuerza = sierra.a*(1.0-smoothstep(0.78,0.99,lat)*0.8);
		vec3 valle = mix(aire,cerro,fuerza);
		fondo = mix(fondo,valle,valle_miraluna*(1.0-smoothstep(0.10,0.23,-v.y)));
	}
	COLOR = fondo + resplandor * vec3(0.27,0.36,0.54);
}
