extends Node3D
## Prueba de los minijefes de las monturas (lobo alfa y jabalí bravo; el lince es ahora el Lince Comando, ver tecnicas.gd) en un prado plano:
## caminan con sus poses, atacan (pose de carga y golpe) y hacen su especial (salto, aullido, embestida).
## Con FOTOGRAMAS=<carpeta> guarda cuadros PNG para mirar la animación.
## xvfb-run godot --path . --fixed-fps 30 res://pruebas/minijefes.tscn
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const RADIO := 14.0

class Prado extends Node3D:
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(floori(p.x), floori(p.z))
	func superficie(_c: Vector2i) -> float:
		return 0.0
	func es_agua_o_lava(c: Vector2i) -> bool:
		return absf(c.x) > 14 or absf(c.y) > 14

var cam := Camera3D.new()
var carpeta := ""
var cuadro := 0
var titulo := Label.new()
var fallos := 0


func _ok(cond: bool, que: String) -> void:
	if not cond:
		fallos += 1
		push_error("FALLA: " + que)


func _ready() -> void:
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("9cc7e8")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("e6eef8")
	ambiente.environment.ambient_light_energy = 0.55
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-50, -35, 0)
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 30
	sol.light_color = Color("fff0d8")
	sol.light_energy = 0.9
	add_child(sol)
	add_child(cam)
	cam.fov = 50
	titulo.add_theme_font_size_override("font_size", 34)
	titulo.add_theme_constant_override("outline_size", 8)
	titulo.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	titulo.position = Vector2(24, 18)
	add_child(titulo)
	carpeta = OS.get_environment("FOTOGRAMAS")
	var fichas := {}
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[f.id] = f
	for id in ["lobo_alfa", "jabali_bravo"]:
		await _probar(fichas[id])
	if fallos > 0:
		print("FALLARON %d comprobaciones" % fallos)
		get_tree().quit(1)
		return
	print("OK minijefes: poses al caminar, carga y golpe, aullido con furia y embestida")
	get_tree().quit()


func _prado() -> Prado:
	var p := Prado.new()
	add_child(p)
	var suelo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(RADIO * 2.0, 1, RADIO * 2.0)
	forma.shape = caja
	suelo.add_child(forma)
	suelo.position.y = -0.5
	p.add_child(suelo)
	var malla := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = caja.size
	malla.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("6fa45a")
	malla.material_override = mat
	suelo.add_child(malla)
	return p


func _foto(etiqueta: String) -> void:
	titulo.text = etiqueta
	if carpeta.is_empty():
		await get_tree().process_frame
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta + "/%04d.png" % cuadro)
	cuadro += 1


func _mirar(m: Node3D, lado: float, dist: float, alto: float) -> void:
	var c := m.global_position
	cam.position = c + Vector3(cos(lado) * dist, alto, sin(lado) * dist)
	cam.look_at(c + Vector3(0, 0.9, 0))


func _probar(d: Dictionary) -> void:
	var prado := _prado()
	var actor := Actor.instantiate()
	prado.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.vida = 100000
	actor.colocar(Vector3(0, 0, 12))
	var m := Monstruo.new()
	prado.add_child(m)
	m.mundo = prado
	m.jugador = actor
	m.preparar(d, Vector3.ZERO)
	m.poner_calidad(0)
	_ok(m._cuadros.size() == 6, "faltan poses de " + d.id)
	_ok(m._especial != null and m._especial.tipo == d.especial, "sin especial")
	# 1) paseo: alterna las poses de caminar
	m._estado = "paseo"
	m._espera = 0.0
	m._destino = Vector3(-6, 0, 0)
	var vistos := {}
	for k in 36:
		_mirar(m, PI * 0.5, 7.5, 2.4)
		await _foto("%s: camina" % d.nombre)
		vistos[m._cuadro] = true
	_ok(vistos.has("camina1") and vistos.has("camina2"), "no anduvo con sus poses")
	# 2) golpe normal: carga y golpe
	m.global_position = Vector3.ZERO
	m._destino = Vector3.ZERO
	actor.colocar(Vector3(0, 0, float(d.alcance) * 0.8))
	m._empezar_caza()
	m._especial._enfriamiento = 99.0
	m._enfriamiento = 0.0
	var vida0: float = actor.vida
	vistos.clear()
	for k in 30:
		_mirar(m, 0.35, 7.0, 2.6)
		await _foto("%s: ataque normal" % d.nombre)
		vistos[m._cuadro] = true
	_ok(vistos.has("carga") and vistos.has("golpe"), "el ataque no usó sus poses")
	_ok(actor.vida < vida0, "el golpe normal no llegó")
	# 3) especial
	m._estado = "caza"
	m._especial._enfriamiento = 0.0
	m._enfriamiento = 2.0
	m.global_position = Vector3.ZERO
	match str(d.especial):
		"aullido":
			m.vida = m.vida_max * 0.5
			actor.colocar(Vector3(0, 0, 4.0))
		_:
			actor.colocar(Vector3(0, 0, 6.0))
	var inicio := m.global_position
	var lejos := 0.0
	var empezo := false
	var frenado := false
	vida0 = actor.vida
	for k in 75:
		_mirar(m, 0.0 if d.especial != "aullido" else 0.6, 9.5, 3.4)
		await _foto("%s: %s" % [d.nombre, d.especial])
		empezo = empezo or m._especial.ocupado()
		frenado = frenado or Estados.de(actor).tiene("frenado")
		if m._especial.ocupado():                 # solo lo que avanza el especial (después vuelve a perseguir)
			lejos = maxf(lejos, Vector2(m.global_position.x - inicio.x, m.global_position.z - inicio.z).length())
	_ok(empezo, "no hizo su especial")
	_ok(actor.vida < vida0, "el especial no hizo daño")
	var tope := float(d.velocidad) * 1.8 + 0.45
	match str(d.especial):
		"salto", "embestida":
			_ok(lejos > 2.0 and lejos <= tope, "desplazamiento del especial fuera de rango: %.2f" % lejos)
		"aullido":
			_ok(m.mult_furia > 1.0, "el lobo no entró en furia")
			_ok(frenado, "el aullido no frenó")
	print("%s: %s ok (se movió %.2f de %.2f permitidos)" % [d.id, d.especial, lejos, tope])
	prado.queue_free()
	await get_tree().process_frame
