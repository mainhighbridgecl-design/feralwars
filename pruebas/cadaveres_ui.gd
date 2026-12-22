extends Node3D

const Monstruos := preload("res://juego3d/combate/monstruos.gd")
const Recoleccion := preload("res://juego3d/combate/recoleccion.gd")
class MundoPrueba extends Node:
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(p.x,p.z)
	func superficie(_c: Vector2i) -> float:
		return 0.0
class JugadorPrueba extends Node3D:
	var ko := false

var total := 0
var errores := 0
func comprobar(ok: bool, mensaje: String) -> void:
	total+=1
	if not ok:
		push_error(mensaje)
		errores+=1

func _ready() -> void:
	Red.en_mundo=false
	Red.sin_conexion=true
	Red.progreso=Progresion.nueva("gato_maine_coon")
	var p:=JugadorPrueba.new()
	add_child(p)
	var m:=MundoPrueba.new()
	add_child(m)
	var capa:=Control.new()
	add_child(capa)
	var c:=Recoleccion.new()
	c.jugador=p
	c.mundo=m
	c.capa=capa
	c.fichas={"raton_ladron":{"id":"raton_ladron","radio":0.5,"escala":1.0}}
	c.vivos={}
	add_child(c)
	c.set_process(false)
	var id: String=str(Progresion.forja()["materiales"][0].id)
	var ficha: Dictionary=c.fichas["raton_ladron"]
	c.depositar_local(ficha,Vector3(1,0,0),{})
	comprobar(c.registros.is_empty(),"sin botín, sin cadáver")
	c.depositar_local(ficha,Vector3(1,0,0),{id:2})
	comprobar(c.registros.size()==1 and Red.progreso.cuantos(id)==0,"hay cadáver, todavía no hay botín")
	c._abrir_cercano()
	comprobar(c.panel.visible and "×2" in c.listado.text,"registro muestra contenido")
	c._recoger_seleccionado()
	comprobar(c.registros.is_empty() and Red.progreso.cuantos(id)==2,"recoge y desaparece")
	c._recoger_seleccionado()
	comprobar(Red.progreso.cuantos(id)==2,"sin duplicación")
	c.depositar_local(ficha,Vector3(8,0,0),{id:2})
	c._abrir_cercano()
	comprobar(not c.panel.visible,"fuera de alcance manual")
	c._alternar()
	comprobar(c.activa and is_instance_valid(c.pet),"mascota gratuita")
	c._recoger(c._cercano(10.0),true)
	comprobar(Red.progreso.cuantos(id)==4,"mascota recoge")
	c.depositar_local(ficha,Vector3(1,0,0),{id:1})
	var k:=c._cercano(5.0)
	c.registros[k].segundos=0.01
	c._process(0.1)
	comprobar(c.registros.is_empty(),"cadáver expira")
	c._alternar()
	comprobar(not c.activa,"pausar mascota")
	var gestor:=Monstruos.new()
	gestor.mundo=m
	gestor.jugador=p
	gestor.capa=capa
	add_child(gestor)
	gestor.set_process(false)
	comprobar(is_instance_valid(gestor.recoleccion),"gestor de fauna integra el registro")
	Red.sin_conexion=false
	Red.progreso=null
	print("CADAVERES UI: %d/%d" % [total-errores,total])
	get_tree().quit(1 if errores else 0)
