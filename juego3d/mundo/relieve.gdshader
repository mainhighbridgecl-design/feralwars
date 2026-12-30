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
	if(zona<2.5){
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
	ALBEDO=mix(roca,techo,cap)*UV.y*COLOR.rgb;
	ROUGHNESS=.88;
	SPECULAR=.12;
	EMISSION=brillo;
	if(clase<-.5){
		ALBEDO=COLOR.rgb;
		ROUGHNESS=.95;
		SPECULAR=.07;
		BACKLIGHT=COLOR.rgb*.18;
	}
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
