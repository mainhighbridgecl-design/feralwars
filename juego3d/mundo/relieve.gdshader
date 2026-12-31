shader_type spatial;
render_mode cull_disabled, diffuse_lambert,world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
varying vec3 lugar;
varying vec3 guia;
void vertex(){
	if(UV2.y<-.5){VERTEX.xz+=hierba_mira(VERTEX,TIME)*.157*UV.x*UV.x;}
	lugar=VERTEX;
	guia=NORMAL;
}
void fragment(){
	vec3 p=lugar;
	vec3 cara=normalize(cross(dFdx(p),dFdy(p)));
	if(dot(cara,guia)<0.)cara=-cara;
	vec3 n=normalize(mix(guia,cara,.64));
	float zona=UV2.x;
	float clase=UV2.y;
	vec2 suelo=vec2(p.x+.46*p.z,p.z-.46*p.x);
	vec2 muro=vec2(.78*p.x+.62*p.z,.054*p.x+p.y-.039*p.z);
	float amplio=texture(grano,suelo*.024+vec2(.14,.26)).r;
	float mancha=texture(grano,muro*vec2(.063,.096)).r;
	float poro=texture(grano,(suelo+p.y*vec2(-.24,.72))*.46).r;
	float gr=texture(grano,suelo*.129+amplio*.099).r;
	float veta=texture(grano,vec2(.12*muro.x,.65*muro.y)+mancha*.087).r;
	float costra=texture(grano,muro*vec2(.32,.116)+mancha*.052).r;
	float curva=.051*p.x-.043*p.z+.54*sin(.195*p.x+.09*p.z)+.46*sin(.224*p.z-.064*p.x);
	float y=p.y+curva+.50*(mancha-.5)+.095*(veta-.5);
	float borde=texture(grano,vec2(muro.x*.087,p.y*.045+gr*.053)).r;
	float ond=.5+.5*sin(1.38*y+.72*sin(1.76*y)+1.6*borde);
	float banda=smoothstep(.18,.67,ond)*(.47+.53*borde);
	float linea=1.-smoothstep(.03,.171,abs(fract(y*.33+.3)-.5));
	float fina=1.-smoothstep(.024,.12,abs(fract(y*1.22)-.5));
	float seco=clamp(.24+.34*amplio+.27*mancha+.15*costra+.16*(veta-.5),0.,1.);
	float deposito=clamp(.54+1.1*(amplio-.5)+.62*(gr-.5)+.21*(poro-.5),0.,1.);
	float claro=smoothstep(.59,.92,costra+.29*mancha-.13);
	vec3 roca;
	vec3 techo;
	float cap=smoothstep(.29,.84,UV.x+.18*(gr-.47)+.12*n.y);
	cap*=smoothstep(-.06,.67,n.y+.32*UV.x);
	float contraste=.92+.14*mancha+.12*(veta-.49)+.14*(poro-.48);
	vec3 brillo=vec3(0.);
	if(zona>10.5){
		float bloque=smoothstep(.13,.84,.24*banda+.33*costra+.45*mancha+.1*claro);
		roca=mix(vec3(.215,.179,.164),vec3(.656,.541,.407),bloque);
		roca*=.74+.24*gr+.26*poro+.18*fina-.21*linea;
		float musgo=smoothstep(.59,.83,.41*amplio+.52*costra+.21*gr+.14*n.y);
		roca=mix(roca,vec3(.276,.344,.149)*(.52+.44*gr+.47*veta),musgo*.87);
		techo=mix(vec3(.364,.339,.212),vec3(.671,.63,.397),deposito);
		techo=mix(techo,vec3(.247,.374,.159)*(.81+gr*.51),smoothstep(.38,.82,.52*amplio+.34*gr+.23*poro+.07*mancha));
		techo*=.92+.19*poro+.09*veta;
	}else if(zona>9.5){
		float humedo=1.-smoothstep(3.,4.42,p.y+costra*.45);
		roca=mix(vec3(.114,.105,.218),vec3(.321,.28,.431),seco)*(.67+.25*costra+.16*banda+.27*gr+.09*fina);
		float musgo=smoothstep(.47,.81,.55*costra+.34*gr+.14*mancha+.23*n.y);
		roca=mix(roca,vec3(.105,.32,.29)*(.81+.23*banda+.16*poro),musgo);
		roca*=1.-humedo*.35;
		techo=mix(vec3(.158,.137,.28),vec3(.337,.247,.379),deposito);
		techo=mix(techo,vec3(.139,.317,.296),smoothstep(.33,.76,.57*amplio+.31*gr+.17*poro));
		techo*=.69+.39*gr+.24*poro+.091*banda;
		float hilera=smoothstep(.76,.91,.66*costra+.4*veta+.16*poro);
		brillo=vec3(.017,.54,.59)*(hilera*hilera)*(.33+.22*sin(TIME*.87+p.z*.32))*musgo;
	}else if(zona>8.5){
		float lavado=.7*costra+.19*gr+.11*poro;
		float capa_verde=smoothstep(.42,.74,lavado+.31*cap+.21*n.y);
		roca=mix(vec3(.16,.205,.24),vec3(.35,.415,.39),seco);
		roca=mix(roca,vec3(.22,.39,.16),capa_verde*.72);
		roca*=.78+.24*banda+.09*linea+.19*veta;
		techo=COLOR.rgb*(1.+.36*(gr-.5)+.18*(poro-.5));
	}else if(zona>7.5){
		vec2 veta_p=p.xz-vec2(1236.,306.);
		float radio=length(veta_p);
		float violeta=sin(1.34*y+amplio*6.+veta*2.2+veta_p.x*.77+veta_p.y*.21);
		roca=mix(vec3(.154,.102,.241),vec3(.48,.391,.647),clamp(contraste*.38+.18*violeta+.36*(mancha-.43)+banda*.29,.0,1.));
		float moteado=smoothstep(.29,.79,gr+.32*(mancha-.49));
		techo=mix(vec3(.241,.164,.322),vec3(.497,.367,.59),deposito)*(.81+moteado*.32);
		float flanco=exp(-.081*abs(radio-16.));
		float agua_luz=.26+.62*smoothstep(.13,.93,violeta+veta*.58);
		float pulso=.75+.25*sin(.43*TIME+amplio*11.+.7*radio);
		brillo=vec3(.51,.19,.91)*(flanco*pulso*agua_luz*.67+linea*.23*moteado*(1.-cap));
	}else if(zona<2.5){
		vec3 rojo=vec3(.62,.275,.164);
		vec3 ocre=vec3(.91,.555,.304);
		if(zona<1.5){
			rojo=vec3(.66,.344,.19);
			ocre=vec3(.951,.675,.425);
		}
		roca=mix(rojo,ocre,clamp(.1+seco*.53+.134*banda+.36*(amplio-.48)+.43*(costra-.5)+.19*sin(y*.53+borde)+.52*(borde-.51),.0,1.));
		roca+=vec3(.084,.085,.068)*(linea+.39*fina)-vec3(.092,.082,.061)*smoothstep(.7,.94,veta+mancha*.18);
		roca*=contraste*(.88+.073*banda+.18*claro+.107*borde);
		float rizo=sin(dot(suelo,vec2(6.7,9.6))+.91*sin(.89*p.x+.54*p.z)+.4*sin(3.7*p.z)+2.4*gr);
		float surco=rizo*.019+.011*sin(rizo*2.1);
		vec3 arena=mix(vec3(.845,.644,.367),vec3(1.,.895,.616),deposito);
		if(zona>=1.5){
			arena=mix(vec3(.72,.344,.197),vec3(.981,.659,.383),deposito);
			arena=mix(arena,vec3(.68,.594,.307)*(.77+.43*gr),smoothstep(.21,.89,clase)*.83);
		}
		techo=arena*(.98+surco+.09*(poro-.47));
	}else if(zona<3.5){
		float placa=texture(grano,muro*vec2(.14,.058)+vec2(.071*y,.066*costra)).r;
		roca=mix(vec3(.165,.193,.252),vec3(.55,.563,.585),smoothstep(.18,.78,placa*.6+.31*gr+.09*veta));
		roca*=contraste*(.83+.30*claro+.147*placa+.057*linea);
		techo=mix(vec3(.42,.44,.46),vec3(.683,.659,.622),deposito);
		techo=mix(techo,vec3(.855,.913,.981)*(.92+.165*gr),smoothstep(1.01,1.9,clase));
		techo=mix(techo,mix(vec3(.28,.495,.307),vec3(.636,.734,.319),deposito),smoothstep(2.2,2.9,clase));
	}else{
		roca=mix(vec3(.17,.157,.307),vec3(.45,.405,.608),smoothstep(.18,.923,.52*gr+.43*costra+mancha*.13));
		roca*=contraste*(.95+.15*claro-.23*smoothstep(.02,.38,.50-amplio));
		float filo=smoothstep(.61,.88,mancha+.24*gr);
		float inclusion=(1.-smoothstep(.014,.058,abs(costra-.51)))*filo*filo;
		brillo=vec3(.264,.156,.426)*inclusion*(1.-cap);
		techo=mix(vec3(.258,.528,.306),vec3(.643,.834,.35),deposito);
		roca=mix(roca,vec3(.237,.35,.175)*(.59+.8*gr),smoothstep(.53,.9,UV.x+.32*gr));
	}
	// El sendero, la nieve y el prado se mezclan por separado en los cruces.
	float camino=0.;
	if(zona>7.5 && (zona<8.5 || zona>9.5) && clase<5. && clase>=0.){
		float grava=texture(grano,suelo*.971+vec2(.37,.11)).r;
		float orla=.27*sin(.379*p.z+.21*p.x+1.6*amplio)+.24*sin(.24*p.z-.26*p.x+3.*mancha);
		float erosion=.72*(gr-.5)+.49*(poro-.5)+.27*(grava-.5)+.35*orla;
		float ancho=COLOR.r+erosion*min(1.,3.7*COLOR.r);
		camino=smoothstep(.43,.77,ancho);
		float borde_vivo=smoothstep(.19,.56,ancho)*(1.-smoothstep(.52,.88,ancho));
		float polvo=clamp(.26*amplio+.27*costra+.23*gr+.19*poro+.17*grava,0.,1.);
		vec3 arena=mix(vec3(.504,.345,.231),vec3(.951,.794,.542),polvo);
		if(zona<8.5)arena=mix(vec3(.37,.247,.43),vec3(.687,.52,.604),deposito);
		else if(zona<10.5)arena=mix(vec3(.257,.205,.32),vec3(.59,.371,.418),deposito);
		if(zona>10.5){
			techo=mix(techo,vec3(.29,.494,.25)*(.76+.48*gr),smoothstep(.19,.79,COLOR.b));
			techo=mix(techo,vec3(.264,.44,.126)*(.77+.49*gr+.11*veta),borde_vivo*.65);
			float sierra=smoothstep(.012,.47,COLOR.g+min(COLOR.g,.11)*erosion);
			vec3 pizarra=mix(vec3(.124,.177,.26),vec3(.457,.496,.548),.38*costra+.52*gr+.26*banda);
			pizarra*=.78+.42*mancha+.24*poro;
			float piso_frio=guia.y*.55+n.y*.06;
			float helado=smoothstep(.41,.68,piso_frio+.36*(gr-.5)+.32*(costra-.46)+.29*smoothstep(29.,75.,p.y));
			n=normalize(mix(n,guia,sierra*.86));
			vec3 hielo=mix(vec3(.593,.749,.89),vec3(1.,.998,.993),clamp(.49*amplio+.61*gr+.36*poro,0.,1.));
			vec3 capa_hielo=mix(pizarra,hielo,helado);
			roca=mix(roca,capa_hielo,sierra);
			techo=mix(techo,capa_hielo,sierra);
		}
		techo=mix(techo,arena*(.73+.21*gr+.19*poro+.14*grava),camino);
	}
	ALBEDO=mix(roca,techo,cap)*UV.y*(zona>7.5?vec3(1.):COLOR.rgb);
	ROUGHNESS=.88;
	SPECULAR=.12;
	EMISSION=brillo;
	// La cota de deshielo atraviesa grava, roca y pastizal. El lado
	// soleado retiene menos nieve. Los surcos acumulan lenguas irregulares.
	bool ladera=zona>10.5 && clase>=0. && clase<5. && COLOR.a<.99999;
	if(ladera || (clase>26.5 && clase<29.5)){
		float oeste=ladera ? 1.-COLOR.a : 1.;
		float sendero=ladera ? COLOR.r : 0.;
		float mineral=ladera ? 0. : 1.;
		float sustrato=COLOR.g;
		vec3 superficie=normalize(mix(guia,cara,ladera ? .14+.32*sendero : .655));
		n=normalize(mix(n,superficie,oeste));
		float cielo=clamp(superficie.y,.0,1.);
		float sombra_luz=dot(superficie.xz,vec2(-.73,-.47));
		vec2 veta_p=vec2(.71*p.x-.43*p.z+.28*p.y, p.y+.22*p.x-.17*p.z);
		// Mezclar las proyecciones antes de calcular la línea de nieve.
		vec3 ejes=superficie*superficie;
		vec2 fondo_x=vec2(p.z+.18*p.y,p.y-.18*p.z);
		vec2 fondo_z=vec2(p.x-.32*p.y,p.y+.32*p.x);
		float banco=dot(ejes,vec3(texture(grano,fondo_x*.025).r,texture(grano,suelo*.023).r,texture(grano,fondo_z*.026).r));
		float pliegue=dot(ejes,vec3(texture(grano,fondo_x*.085).r,texture(grano,suelo*.076).r,texture(grano,fondo_z*.091).r));
		float junta=texture(grano,veta_p*vec2(.049,.223)+.044*banco).r;
		float estria=texture(grano,veta_p*vec2(.166,.732)).r;
		float polvillo=texture(grano,(suelo+vec2(.32,.023)*p.y)*.547).r;
		float masas=.48*(banco-.5)+.32*(amplio-.49)+.2*(mancha-.48);
		float mechon=.16*(poro-.48)+.54*(pliegue-.5)+.19*(junta-.46)+.11*(polvillo-.48);
		float franja=smoothstep(17.2,37.5,p.y+masas*25.+mechon*6.+sombra_luz*1.8);
		float frio=clamp(.19*sustrato+.80*franja+.06*sombra_luz+.083*masas,0.,1.);
		float tinte=ladera ? .46 : COLOR.r;
		float trozo=smoothstep(.23,.84,.27*mancha+.31*junta+.28*pliegue+.19*tinte+.13*masas);
		vec3 pardo=mix(vec3(.165,.145,.151),vec3(.636,.539,.416),trozo);
		vec3 azul=mix(vec3(.092,.122,.205),vec3(.528,.591,.641),trozo);
		vec3 base=mix(pardo,azul,smoothstep(.1,.72,frio+.145*mineral));
		float filo=smoothstep(.76,.9,junta+.19*estria);
		float junta_oscura=1.-smoothstep(.23,.385,junta+.135*(pliegue-.35));
		base*=.73+.34*estria+.23*poro+.14*polvillo+.18*filo-.30*junta_oscura;
		float manto=smoothstep(.48,.798,cielo+mechon*.29+masas*.48-.18*mineral-.26*frio);
		float seco_alto=smoothstep(.12,.86,frio+.19*mineral+.31*(banco-.45));
		vec3 prado=mix(vec3(.158,.316,.155),vec3(.573,.673,.249),smoothstep(.15,.878,.26+.48*banco+mechon*.833+masas*.58));
		prado=mix(prado,vec3(.518,.526,.324)*(.62+.28*pliegue+.42*amplio),seco_alto*.74);
		base=mix(base,prado*(.851+.23*poro+.081*polvillo),manto);
		float orilla=smoothstep(.29,.83,sendero+mechon*.64+masas*.44);
		float piso=orilla*smoothstep(.49,.83,cielo+.20*mechon);
		vec3 arena=mix(vec3(.391,.294,.209),vec3(.911,.771,.546),clamp(.54+masas*.88+mechon*.57,0.,1.));
		base=mix(base,arena*(.742+.21*pliegue+.12*poro+.177*polvillo+.041*estria),piso);
		if(clase>28.5){
			vec3 grava=mix(vec3(.263,.213,.196),vec3(.871,.766,.622),clamp(tinte+.36*masas+.27*mechon,0.,1.));
			base=mix(base,grava*(.63+.43*junta+.33*polvillo-.243*junta_oscura+.091*filo),.71);
		}
		float fondo=frio+.62*(cielo-.79)+.79*masas+.419*mechon-.34*sendero;
		float capa=smoothstep(.403,.634,fondo)*smoothstep(.18,.60,cielo+mechon*.42);
		if(clase>27.5 && clase<28.5)capa=max(capa,smoothstep(.04,.43,cielo+.18));
		float aureola=smoothstep(.29,.49,fondo)*smoothstep(.31,.61,cielo);
		// Humedad de fusión antes del borde blanco y reflejo de cielo en el hielo.
		base=mix(base,base*vec3(.68,.78,.89),aureola);
		vec3 nieve=mix(vec3(.258,.449,.688),vec3(.898,.951,.996),smoothstep(.26,.89,.152+.249*cielo+.22*pliegue+.177*amplio+.11*poro+.19*(fondo-.6)));
		ALBEDO=mix(ALBEDO,mix(base,nieve,capa)*UV.y,oeste);
		EMISSION+=vec3(.09,.14,.205)*capa*oeste*.49;
		ROUGHNESS=mix(ROUGHNESS,.928-.165*capa,oeste);
		SPECULAR=mix(SPECULAR,.097+.116*capa,oeste);
	}else if(clase>22.5 && clase<23.5 || clase>25.5){
		vec3 v=normalize(CAMERA_POSITION_WORLD-p);
		float filo=pow(1.-abs(clamp(dot(n,v),-1.,1.)),2.45);
		vec3 reflejo=reflect(-v,n);
		float fres=clamp(.43+.47*reflejo.y+.22*reflejo.x+.15*reflejo.z,0.,1.);
		float agujas=abs(fract(y*.53+.53*costra+.74*gr+.18*mancha)-.5);
		float veta_hielo=(1.-smoothstep(.002,.051,agujas))*smoothstep(.46,.69,poro+.21*amplio);
		float escarcha=smoothstep(.48,.82,n.y+.24*gr+.23*(mancha-.47));
		vec3 glaciar=mix(vec3(.035,.131,.363),COLOR.rgb,.22+.41*fres+.27*UV.x);
		float estria=texture(grano,vec2(.2*suelo.x,p.y*.031)+.044*costra).r;
		glaciar*=.7+.43*estria+.16*mancha+.15*fract(suelo.x*.23);
		ALBEDO=mix(glaciar,vec3(.867,.962,1.)*(.89+.28*gr),escarcha);
		EMISSION=vec3(.21,.56,.82)*(.13+.24*filo+.28*fres*fres+.36*veta_hielo+(clase>25.5?.21:.0));
		SPECULAR=.54;
		ROUGHNESS=.29;
	}else if(clase>23.5 && clase<24.5){
		vec2 uv=vec2((p.x-1057.5)/1.94,(p.y-32.71)/2.86);
		float polar=length(uv);
		float aurora=texture(grano,vec2(uv.x*.152,uv.y*.04+TIME*.025)+vec2(.039*sin(uv.y*3.8+TIME*.43),.027*amplio)).r;
		float cintas=smoothstep(.31,.85,aurora+.23*mancha-.12*poro);
		float orilla=smoothstep(.34,1.02,polar);
		float estrellas=smoothstep(.88,.946,texture(grano,uv*vec2(1.26,2.1)).r);
		vec3 noche=mix(vec3(.027,.038,.137),vec3(.15,.051,.378),cintas);
		ALBEDO=noche;
		EMISSION=noche+mix(vec3(.11,.249,.714),vec3(.193,.898,1.),cintas)*(.094+cintas*orilla*.92)+vec3(.31,.67,1.)*estrellas;
		ROUGHNESS=.47;
	}else if(clase>24.5 && clase<25.5){
		ALBEDO=COLOR.rgb*.73;
		EMISSION=COLOR.rgb*(1.06+.16*sin(TIME*1.33));
	}else if(clase>21.5 && clase<22.5){
		ALBEDO=COLOR.rgb*(.56+.29*veta+.24*poro+.26*mancha)*UV.y;
		EMISSION=vec3(0.);
	}else if(clase>19.5 && clase<21.5){
		// Un pliegue ancho y vetas pequeñas a lo largo de la pendiente.
		vec2 plano=vec2(.58*p.x-.72*p.z-.27*p.y,.12*p.y+.13*p.z);
		float bloque=texture(grano,plano*.19+vec2(.05*mancha,.1*gr)).r;
		float vena=texture(grano,plano*.57+costra*.127).r;
		float fractura=texture(grano,plano*vec2(1.46,1.04)+vena*.077).r;
		float tono=clamp(.29*bloque+.37*vena+.31*COLOR.r+.18*fractura+.11*gr-.1,0.,1.);
		float grieta=1.-smoothstep(.18,.36,vena+.12*(costra-.52));
		float altura=clamp(UV.x,0.,1.);
		float saliente=smoothstep(-.05,.79,n.y);
		if(clase<20.5){
			vec3 granito=mix(vec3(.088,.102,.191),vec3(.531,.598,.684),smoothstep(.29,.82,tono));
			granito*=.71+.4*mancha+.22*poro-.33*grieta;
			float frio=altura*.31+.32*smoothstep(34.,86.,p.y)+.52*saliente+.32*(bloque-.5)+.21*(vena-.5)+.16*COLOR.g;
			float deposito_hielo=smoothstep(.585,.75,frio);
			vec3 nieve=mix(vec3(.398,.572,.78),vec3(.998,.986,.985),smoothstep(.21,.87,.17+.62*tono+.18*saliente+.25*bloque));
			ALBEDO=mix(granito,nieve,deposito_hielo)*UV.y;
			ROUGHNESS=.91-.24*deposito_hielo;
			EMISSION=vec3(.11,.19,.38)*deposito_hielo*.37;
		}else{
			vec3 basalto=mix(vec3(.107,.073,.175),vec3(.565,.414,.687),smoothstep(.29,.89,tono));
			ALBEDO=basalto*(.72+.46*gr+.17*saliente-.37*grieta)*UV.y;
			float refraccion=abs(fract(.115*plano.x+.065*p.y+.19*vena+.25*gr)-.5);
			float luz=(1.-smoothstep(.0,.022,refraccion))*smoothstep(.54,.87,bloque+.23*COLOR.g);
			EMISSION=vec3(.63,.178,.948)*luz*(.56+.37*sin(TIME*.62+amplio*7.3));
		}
	}else if(clase>13.5 && clase<14.5){
		float cubierta=smoothstep(.08,.83,n.y+.29*(gr-.41)+.18*costra);
		ALBEDO=mix(roca,techo,cubierta*.72)*UV.y*(.81+.28*mancha+.11*linea);
		if(zona<8.5){
			float fisura=abs(fract(y*.135+.26*costra+.1*veta)-.5);
			float veta_luz=(1.-smoothstep(.003,.022,fisura))*smoothstep(.26,.68,amplio+.19*gr)*.49;
			EMISSION+=vec3(.51,.15,.87)*veta_luz*(.77+.23*sin(TIME*.61+mancha*12.));
		}
	}else if(clase>14.5 && clase<15.5){
		vec3 v=normalize(CAMERA_POSITION_WORLD-p);
		vec3 espejo=reflect(-v,n);
		float altura=clamp(UV.x,.0,1.);
		float filo=pow(1.-clamp(abs(dot(v,n)),.0,1.),3.);
		float faceta=clamp(.46+.41*espejo.y+.29*espejo.x+.18*espejo.z,.0,1.);
		float iris=sin(altura*7.81+faceta*3.57+p.z*.24+veta*.55);
		float linea_luz=1.-smoothstep(.014,.049,abs(fract(altura*2.44+iris*.093+espejo.x*.31)-.5));
		vec3 matiz=mix(vec3(.15,.055,.397),COLOR.rgb,.34+.44*altura+.16*iris);
		vec3 cielo=mix(vec3(.51,.247,.87),vec3(.52,.897,1.),faceta);
		ALBEDO=mix(matiz,cielo,.13+.39*faceta*faceta+.28*pow(altura,5.));
		EMISSION=ALBEDO*(.13+.26*altura)+cielo*(.17*linea_luz+.62*filo+.49*pow(altura,7.));
		SPECULAR=.47;
		ROUGHNESS=.2;
	}else if(clase>15.5 && clase<18.5){
		float marcas=.73+.2*gr+.14*poro+.18*veta-.12*linea;
		ALBEDO=COLOR.rgb*marcas;
		if(clase<16.5){
			float musgo=smoothstep(.69,.88,.53*mancha+.19*costra+.41*amplio+.25*n.y);
			ALBEDO=mix(ALBEDO,vec3(.259,.393,.121)*(.63+.57*poro+.14*gr),musgo*.88);
		}else{
			SPECULAR=.54;
			ROUGHNESS=.37;
			EMISSION=COLOR.rgb*(clase<17.5?.21:.126);
		}
	}else if(clase>18.5){
		ALBEDO=COLOR.rgb;
		float nervios=.71+.29*cos(13.*p.x+16.*p.z+2.7*veta);
		float pulso=.82+.18*sin(TIME*1.7+amplio*36.+p.y);
		EMISSION=COLOR.rgb*(.091+1.16*smoothstep(.42,.84,COLOR.g)*pulso*nervios);
		ROUGHNESS=.47;
	}else if(clase<-.5){
		ALBEDO=COLOR.rgb;
		ROUGHNESS=.95;
		SPECULAR=.07;
		BACKLIGHT=COLOR.rgb*.18;
		if(clase< -2.5)EMISSION=COLOR.rgb*(clase< -3.5?.37:.044);
	}
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
