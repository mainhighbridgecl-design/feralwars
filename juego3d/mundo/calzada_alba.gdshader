shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
uniform float noche = 0.;
varying vec2 piedra;
varying flat float sector;

void vertex(){
	piedra=VERTEX.xz;
	sector=UV.x;
}

// La cobertura de cada filete depende de su anchura en pantalla.
float filo(float x,float r,float pixel){
	return 1.-smoothstep(r-pixel,r+pixel,abs(x));
}
float azulejo(vec2 celda){
	vec3 q=fract(celda.xyx*vec3(.1031,.11369,.13787));
	q+=dot(q,q.yzx+19.19);
	return fract((q.x+q.y)*q.z);
}
void fragment(){
	vec2 q=UV2;
	vec3 marfil=vec3(.878,.79,.657);
	vec3 cobre=vec3(.703,.397,.132);
	vec3 oro=vec3(1.,.79,.338);
	vec3 pizarra=vec3(.229,.252,.319);
	vec3 azul=vec3(.13,.245,.313);
	float veta=texture(grano,piedra*.437).r;
	float mancha=texture(grano,piedra*2.62).r;
	vec3 tinte=COLOR.rgb;
	vec3 base=marfil;
	float metal=0.;
	float luz=0.;
	float px=clamp(max(fwidth(q.x),fwidth(q.y))*.56,.003,.127);
	vec2 losa;
	if(sector>3.5){
		// Articulación radial de las piedras y rosa de 16 puntas.
		float r=length(q);
		float ang=atan(q.y,q.x+.00001);
		float octavo=ang*2.54647909;
		float j=round(octavo);
		float a=(octavo-j)*.39269908;
		float paso=mod(j,2.);
		float t=abs(a)*r;
		vec3 color_ruta=abs(q.x)>abs(q.y)?(q.x>0.?vec3(.651,.184,.22):vec3(.106,.413,.358)):(q.y>0.?vec3(.42,.215,.53):vec3(.075,.401,.5));
		losa=vec2(ang*mix(13.369015,19.098593,step(13.98,r)),(r-9.5)*1.55);
		base=mix(marfil,vec3(.715,.66,.574),step(14.,r));
		float anillo=filo(r-13.53,.542,px);
		float exterior=filo(r-17.52,.66,px);
		base=mix(base,azul,anillo);
		base=mix(base,pizarra,exterior);
		base=mix(base,azul,filo(r-10.,.66,px));
		float corte=filo(r-11.18,.594,px);
		base=mix(base,vec3(.79,.488,.332),corte);
		base=mix(base,cobre,filo(r-18.375,.129,px));
		base=mix(base,pizarra,filo(r-18.668,.089,px));
		base=mix(base,color_ruta,exterior*filo(r-17.52,.476,px));
		// Dovelas alternadas entre las puntas de la rosa.
		float cuna=abs(fract(octavo*2.)-.5);
		float greca=filo(abs(r-17.52)-(.445-.88*cuna),.048,px);
		metal=max(metal,greca*exterior);
		float diam=abs(r-13.53)+t*.64;
		float res=filo(diam,.877,px);
		base=mix(base,pizarra,res);
		metal=max(metal,filo(diam-.704,.084,px));
		base=mix(base,color_ruta,filo(diam,.55,px));
		luz=filo(diam,.251,px);
		float largo=mix(3.41,2.27,paso);
		float flecha=t*.98+abs(r-13.53)/largo;
		float extremo=smoothstep(.36,.97,abs(r-13.53));
		base=mix(base,azul,filo(flecha,1.,px)*extremo);
		base=mix(base,mix(cobre,oro,step(0.,a)),filo(flecha,.791,px)*extremo);
		metal=max(metal,filo(flecha,.79,px)*extremo*.32);
		float borde=max(filo(abs(r-13.53)-.419,.049,px),filo(abs(r-17.52)-.564,.054,px));
		metal=max(metal,borde*(1.-res));
		metal=max(metal,filo(r-10.455,.087,px));
		metal=max(metal,filo(r-11.792,.077,px));
		// Lámparas de suelo de la antigua corona exterior.
		float gema=abs(fract(ang*3.81971863+.5)-.5)*4.55+abs(r-17.52);
		base=mix(base,pizarra,filo(gema,.545,px));
		metal=mix(metal,filo(gema,.407,px),filo(gema,.531,px));
		luz=max(luz,filo(gema,.223,px));
		base=mix(base,vec3(.096,.09,.121),.59*(1.-smoothstep(9.5,10.62,r)));
	}else{
		// Cada vía lleva el esmalte de su portón. En el ramal ancho
		// cambia la escala de las losas, no la de los bordes de latón.
		float x=abs(q.x);
		float p=clamp(fwidth(q.x)*.55,.004,.122);
		float ancho=sector<.5 || (sector>1.5 && sector<2.5)?1.:3.;
		losa=vec2(q.x*ancho,q.y*1.77);
		float franja=filo(x-.743,.139,p);
		base=mix(base,pizarra,smoothstep(.863-p,.863+p,x));
		base=mix(base,tinte,franja);
		metal=max(filo(x-.904,.024,p),filo(x-.558,.028,p));
		float y=abs(fract(q.y/4.42)-.5)*4.42;
		float joya=x+y*.64;
		base=mix(base,pizarra,filo(joya,.596,p));
		base=mix(base,tinte,filo(joya,.44,p));
		metal=max(metal,filo(joya-.469,.047,p));
		luz=filo(joya,.164,p);
		float folio=abs(fract(q.y/1.105)-.5)*1.105;
		metal=max(metal,filo(abs(x-.743)+folio*.387,.078,p));
	}
	losa.x+=.5*mod(floor(losa.y),2.);
	vec2 j=abs(fract(losa)-.5);
	float esquina=max(j.x,j.y);
	float piedra_viva=azulejo(floor(losa));
	float detalle=1.-smoothstep(.029,.107,px);
	base*=.889+.147*piedra_viva+.127*veta;
	base*=1.-.54*smoothstep(.466,.498,esquina)*detalle;
	base+=vec3(.092)*filo(esquina-.442,.011,.009)*detalle;
	base=mix(base,mix(cobre,oro,.416+.455*veta),metal);
	base=mix(base,oro,luz);
	ALBEDO=base*(.872+.195*mancha+.069*veta);
	SPECULAR=.135+metal*.293;
	ROUGHNESS=.853-.379*metal;
	EMISSION=oro*(luz*(.097+1.12*noche)+.112*metal*noche);
}
