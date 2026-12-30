extends RefCounted
## Mezclar sobre coordenadas de mundo, sin depender de qué vecinos estén cargados.
## Cada sector guarda una tabla temporal de muestras y otra de vértices compartidos.
const PALETAS:={
	"gatos":Color("72a365"),"perros":Color("a6ab56"),"neutral":Color("83a354"),
	"arena":Color("719472"),"pantano":Color("469279"),"p_cienaga":Color("549674"),
	"c_selva":Color("369055"),"c_sombra":Color("555f81"),"c_tormenta":Color("5a8294"),
	"c_ruinas":Color("9da85b"),"c_crater":Color("737599"),"p_picos":Color("78918a"),
	"montana":Color("689281"),"c_espinazo":Color("609076"),"c_glaciar":Color("94b7b6"),
	"c_islas":Color("87b95d"),"puerto":Color("94ae69"),"p_puerto":Color("acb36e"),
	"c_volcan":Color("a47e4f"),"c_desierto":Color("c4ad6c"),"c_canon":Color("b88648")
}
var base:={}
var puntos:={}
var mundo
var ruido:=FastNoiseLite.new()

func _init()->void:
	ruido.seed=29136
	ruido.frequency=.051
	ruido.fractal_octaves=2

func iniciar(m)->void:
	mundo=m
	base.clear()
	puntos.clear()

func muestra(q:Vector2i)->Color:
	if base.has(q):return base[q]
	var k:int=mundo.zona_en(q)
	var tono:=Color(0.,0.,0.,0.)
	if k>=0:
		var z:Dictionary=mundo.zonas[k]
		tono=PALETAS.get(z.id,PALETAS.get(z.bando,PALETAS.neutral))
	base[q]=tono
	return tono

func pesos(t:float)->Vector4:
	var s:=1.-t
	return Vector4(s*s*s,4.-6.*t*t+3.*t*t*t,4.-6.*s*s+3.*s*s*s,t*t*t)/6.

func color_en(pos:Vector2i)->Color:
	if puntos.has(pos):return puntos[pos]
	var mundo_xz:=Vector2(pos)
	var f:=ruido.get_noise_2dv(mundo_xz)
	var g:=ruido.get_noise_2dv(mundo_xz+Vector2(321.,182.))
	var p:=(mundo_xz+Vector2(f,g)*5.)/12.
	var a:=Vector2i(p.floor())
	var px:=pesos(p.x-a.x)
	var pz:=pesos(p.y-a.y)
	var suma:=Color(0.,0.,0.,0.)
	for j in 4:
		for i in 4:
			suma+=muestra((a+Vector2i(i-1,j-1))*12+Vector2i(6,6))*px[i]*pz[j]
	# El exterior del mundo no aporta negro en el borde.
	var tono:Color=suma/suma.a if suma.a>.01 else PALETAS.neutral
	tono.r*=1.+f*.142
	tono.g*=1.+f*.069
	tono.b*=1.+g*.17
	tono.a=1.
	puntos[pos]=tono
	return tono

func vegetacion(p:Vector3)->Color:
	var tono:=color_en(Vector2i(floori(p.x),floori(p.z)))
	return Color(clampf(.41+.91*tono.r,.64,1.),clampf(.59+.63*tono.g,.81,1.),clampf(.44+1.05*tono.b,.69,1.),1.)
