extends "res://prototipos/zancada.gd"
## Jabalí. Carrera con los apoyos agrupados y el peso sobre la cruz.
const MONTURA := preload("res://prototipos/jabali/jabali.glb")
const PASO := {
	"traI": Vector3(.024,.231,-.069), "traD":Vector3(.132,.22,.018),
	"delI": Vector3(.468,.229,.025), "delD":Vector3(.583,.223,.094)
}
var bufido := 0.

func malla_base() -> PackedScene:
	return MONTURA

func perfil_apoyo(clave:String) -> Vector3:
	return PASO[clave]

func reaccionar(gesto:String,direccion:float=-1.):
	if gesto=="bufido":
		modo=gesto
		tiempo=0.
		siguiente=2.95
		return
	super.reaccionar(gesto,direccion)

func _actualizar_gesto(dt:float):
	super._actualizar_gesto(dt)
	if automatico and not aislado and peso<.08 and _t_ruido<=.53 and _t_ruido+dt>.53:
		reaccionar("bufido")
	var carga:=smoothstep(.04,.4,tiempo)*(1.-smoothstep(.49,.68,tiempo))
	var sopla:=smoothstep(.45,.69,tiempo)*(1.-smoothstep(1.31,1.69,tiempo))
	bufido=lerpf(bufido,(sopla-.42*carga)*(1.-peso) if modo=="bufido" else 0.,1.-exp(-18.*dt))

func _columna():
	largo*=.39
	aire*=.72
	impulso*=.81
	cabeceo*=.6
	super._columna()

func _rostro():
	super._rostro()
	var orientacion:=frontal.basis*cabeza.basis
	var nuca:=frontal*cabeza.position
	nuca.y-=.061*peso+.122*bufido*-.85
	nuca.z+=.041*peso+.059*bufido
	cabeza.position=frontal.affine_inverse()*nuca
	cabeza.basis=frontal.basis.inverse()*orientacion*Basis(Vector3.RIGHT,.126*peso-.229*bufido-.127*olfatea+.019*sin(22.*_reloj)*bufido)
	nodos.mandibula.rotation.x=.023+.014*sin(_reloj*2.3)+.38*bostezo+.157*bravo+.083*fatiga+.117*maxf(0.,bufido)
	nodos.garganta.scale.y=maxf(.002,nodos.mandibula.rotation.x*.92)
	var c:=sin(16.*_reloj)
	var olf:=maxf(bufido,olfatea)
	nodos.hocico.scale=Vector3(1.+olf*(.054+.046*c),1.+olf*.082*c,1.)
	nodos.hocico.rotation.x=-.075*olf*sin(11.*_reloj)
	nodos.crin.rotation.x=-.143*peso+.134*bravo+.034*peso*sin(TAU*fase-.64)
	nodos.crin.rotation.z=.045*sin(_reloj*3.)+.098*diferencia

func _rabo(dt:float):
	var ganas:=pow(maxf(0.,sin(2.86*_reloj)),5.)+.5*agita+absf(bufido)
	var meta:=.18*sorpresa-.28*calma-.27*peso-.083*olfatea
	angulo_cola=lerpf(angulo_cola,meta,1.-exp(-13.*dt))
	for i in 4:
		var parte:Node3D=nodos[["cola","cola_media","cola_punta","borla"][i]]
		var onda:=.155*ganas*sin(_reloj*13.5-.67*i)+.104*peso*sin(TAU*fase-.56*i)
		parte.rotation=Vector3(angulo_cola/(1.+i)+.082*sin(3.1*_reloj-.46*i)+.51*onda,onda+.066*sin(2.31*_reloj-.34*i)+.1*diferencia,0.)
