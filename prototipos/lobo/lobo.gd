extends "res://prototipos/lince/lince.gd"
## Lobo de montaña. Comparte con el Lince el apoyo y la postura del jinete.
const LOBO:=preload("res://prototipos/lobo/lobo.glb")
const PASOS_LOBO:={
	"traD":Vector3(0.,.217,-.121), "traI":Vector3(.117,.214,-.019),
	"delD":Vector3(.493,.227,.049), "delI":Vector3(.602,.219,.139)
}
const CADENA:=["cola","cola_media","cola_punta","penacho1","penacho2","penacho3","borla"]
var aullido:=0.
var cola_angulo:=0.
var guia:=0.
var cola_giro:=0.

func malla_base()->PackedScene:
	return LOBO

func perfil_apoyo(clave:String)->Vector3:
	return PASOS_LOBO[clave]

func largo_paso(v:float)->float:
	return clampf(.65+v*(5./12.),1.14,4.27)

func reaccionar(gesto:String,direccion:float=-1.):
	if gesto=="aullido":
		modo=gesto
		tiempo=0.
		siguiente=3.26
		return
	super.reaccionar(gesto,direccion)

func _actualizar_gesto(dt:float):
	super._actualizar_gesto(dt)
	# Prepara el hocico antes del sonido de montura que dispara el juego.
	# Los visores manuales y las exportaciones aisladas controlan su propio gesto.
	if automatico and not aislado and peso < .03 and _t_ruido <= .55 and _t_ruido + dt > .55:
		reaccionar("aullido")
	var meta:=0.
	if modo=="aullido" and peso<.14:
		meta=smoothstep(.07,.72,tiempo)*(1.-smoothstep(1.71,2.32,tiempo))
	aullido=lerpf(aullido,meta,1.-exp(-13.*dt))
	cerrar=maxf(cerrar,smoothstep(.62,.91,aullido))

func _columna():
	# El Lobo lleva la espalda más estable y las patas delanteras guían el galope.
	largo*=.70
	cabeceo*=.86
	aire*=.91
	super._columna()

func _rostro():
	super._rostro()
	var giro:=frontal.basis*cabeza.basis
	var alza:=.827*aullido-.046*peso+.023*sin(_reloj*7.)*aullido
	cabeza.basis=frontal.basis.inverse()*giro*Basis(Vector3.RIGHT,-alza)
	cabeza.position+=Vector3(0.,.043+.105*aullido,.034+.072*peso-.012*aullido)
	var jadear:=.059*fatiga*(.75+.25*sin(_reloj*6.5))
	nodos.mandibula.rotation.x=lerpf(nodos.mandibula.rotation.x+jadear,.418+.051*sin(tiempo*14.),aullido)
	nodos.garganta.scale.y=maxf(.002,nodos.mandibula.rotation.x*.97)
	for s in [-1.,1.]:
		var oreja:Node3D=nodos["oreja_b" if s<0. else "oreja_a"]
		oreja.rotation.x-=.22*aullido+.078*peso
		oreja.rotation.z+=s*.055*aullido

func _rabo(dt:float):
	var alza:=.041+.35*sorpresa+.207*absf(curioso)-.102*bravo-.09*calma+.143*aullido
	var carrera:=.277+.099*sin(TAU*(fase-.13))-.42*trasero.basis.get_euler().x
	cola_angulo=lerpf(cola_angulo,lerpf(alza,carrera,peso)+.155*aceleracion,1.-exp(-16.*dt))
	guia=lerpf(guia,.24*diferencia-.18*_mirada,1.-exp(-7.*dt))
	var feliz:=(.17+.12*absf(curioso)+.23*agita)*(1.-peso)
	cola_giro=lerpf(cola_giro,guia+feliz*sin(3.1*_reloj)+.09*peso*sin(TAU*(fase-.257)),1.-exp(-11.*dt))
	for i in CADENA.size():
		var t:=float(i)
		var nodo:Node3D=nodos[CADENA[i]]
		var onda:=.039*peso*sin(TAU*(fase-.212-.072*t))
		var oscilacion:=.046*peso*sin(TAU*(fase-.389-.064*t))+.051*(1.-peso)*sin(3.16*_reloj-.33*t)
		nodo.rotation=Vector3(cola_angulo if i==0 else onda-.009*peso+.021*sin(2.32*_reloj-.29*t)*(1.-peso),cola_giro if i==0 else oscilacion,0.)
