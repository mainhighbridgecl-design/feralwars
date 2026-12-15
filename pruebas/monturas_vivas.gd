extends Node3D
## Prueba de las monturas vivas: respiran, parpadean, mueven las orejas y la cola y hacen su sonido;
## el Dragón Esmeralda aletea al subir y planea al soltar el botón.
## Comprueba que cada montura tiene sus partes (cabeza, orejas, párpados, cola; alas en el dragón) y que se mueven.
## Con FOTOGRAMAS=<carpeta> guarda cuadros PNG; VISTA=fotos solo saca fotos fijas (sin la secuencia larga).
## xvfb-run godot --path . --fixed-fps 30 res://pruebas/monturas_vivas.tscn
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Montura := preload("res://juego3d/jugador/montura.gd")
const RADIO := 30.0

class Prado extends Node3D:
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(floori(p.x), floori(p.z))
	func superficie(_c: Vector2i) -> float:
		return 0.0
	func es_agua_o_lava(_c: Vector2i) -> bool:
		return false

var cam := Camera3D.new()
var carpeta := ""
var vista := ""
var cuadro := 0
var titulo := Label.new()
var fallos := 0
var prado: Prado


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
	sol.directional_shadow_max_distance = 40
	sol.light_color = Color("fff0d8")
	sol.light_energy = 0.9
	add_child(sol)
	add_child(cam)
	cam.fov = 50
	titulo.add_theme_font_size_override("font_size", 30)
	titulo.add_theme_constant_override("outline_size", 8)
	titulo.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	titulo.position = Vector2(24, 18)
	add_child(titulo)
	carpeta = OS.get_environment("FOTOGRAMAS")
	vista = OS.get_environment("VISTA")
	prado = _prado()
	if vista == "fotos":
		await _fotos_fijas()
	else:
		for m in ["lince", "lobo", "jabali", "dragon_esmeralda"]:
			await _probar_quieta(m)
		await _probar_vuelo()
	if fallos > 0:
		print("FALLARON %d comprobaciones" % fallos)
		get_tree().quit(1)
		return
	print("OK monturas vivas")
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


## Cámara alrededor del jinete: `lado` 0 = detrás (como en el juego), PI/2 = costado.
func _mirar(a: Node3D, lado: float, dist: float, alto: float, mira := 1.2) -> void:
	var c := a.global_position
	var rumbo: float = a.get("_angulo") if a.get("_angulo") != null else 0.0
	var ang := rumbo + PI + lado
	cam.position = c + Vector3(sin(ang) * dist, alto, cos(ang) * dist)
	cam.look_at(c + Vector3(0, mira, 0))


func _jinete(raza: String, m: String, punto := Vector3.ZERO) -> Node3D:
	var actor := Actor.instantiate()
	prado.add_child(actor)
	actor.poner_raza(raza)
	actor.vida = 100000
	actor.colocar(punto)
	actor.montar(m)
	return actor


## Fotos para mostrar: cada montura de costado y por detrás, con un gato y con un perro.
func _fotos_fijas() -> void:
	for m in ["lince", "lobo", "jabali", "dragon_esmeralda"]:
		for raza in ["gato_maine_coon", "perro_husky_siberiano"]:
			var a := _jinete(raza, m)
			for k in 8:
				await get_tree().physics_frame
			_mirar(a, PI * 0.5, 5.0, 1.6)
			await _foto("%s · costado" % Montura.nombre(m))
			_mirar(a, 0.0, 4.2, 2.3, 1.4)
			await _foto("%s · detrás" % Montura.nombre(m))
			_mirar(a, PI * 0.8, 4.5, 2.0)
			await _foto("%s · frente" % Montura.nombre(m))
			a.queue_free()
			await get_tree().process_frame


## Quieta un rato: las partes tienen que moverse (respira, parpadea, orejas, cola).
func _probar_quieta(m: String) -> void:
	var a := _jinete("gato_maine_coon", m)
	var mo = a.get("_montura")
	_ok(mo != null, "no montó " + m)
	if mo == null:
		return
	if mo.has_method("partes"):
		var p: Dictionary = mo.partes()
		for n in ["cabeza", "oreja_a", "oreja_b", "parpados", "cola"]:
			if m == "dragon_esmeralda" and n.begins_with("oreja"):
				continue
			_ok(p.has(n), "%s sin parte %s" % [m, n])
		if m == "dragon_esmeralda":
			_ok(p.has("ala_a") and p.has("ala_b"), "dragón sin alas")
	var vio_parpadeo := false
	var giros := {}
	for k in 240:
		await get_tree().physics_frame
		if mo.has_method("partes"):
			var p: Dictionary = mo.partes()
			if p.has("parpados") and (p["parpados"] as Node3D).visible:
				vio_parpadeo = true
			for n in p:
				var nd := p[n] as Node3D
				giros[n] = maxf(float(giros.get(n, 0.0)), nd.rotation.length())
		if vista == "cerca" and k % 2 == 0 and mo.partes().has("cabeza"):
			# de cerca, mirando la cara: se ve parpadear y mover las orejas
			var cab: Vector3 = (mo.partes()["cabeza"] as Node3D).global_position
			var rumbo: float = a.get("_angulo")
			var ang := rumbo + PI * 0.28
			var frente := Vector3(sin(rumbo), 0, cos(rumbo))
			cam.position = cab + frente * 0.3 + Vector3(sin(ang) * 3.0, 0.45, cos(ang) * 3.0)
			cam.look_at(cab + frente * 0.3 + Vector3(0, 0.05, 0))
			await _foto("%s · quieta" % Montura.nombre(m))
		elif vista != "cerca" and k % 3 == 0:
			_mirar(a, PI * 0.35, 4.6, 1.5)
			await _foto("%s · quieta" % Montura.nombre(m))
	_ok(vio_parpadeo, m + " no parpadeó en 8 s")
	var jinete: Node3D = a.get("_modelos")[a.cuadro_activo]
	_ok(absf(jinete.position.y - Montura.silla(m)) < 0.06, "%s: el jinete no va en la silla (alto %.3f, silla %.3f)" % [m, jinete.position.y, Montura.silla(m)])
	for n in ["cabeza", "cola"]:
		_ok(float(giros.get(n, 0.0)) > 0.005, "%s: %s no se movió" % [m, n])
	if m != "dragon_esmeralda":
		_ok(float(giros.get("oreja_a", 0.0)) > 0.02 or float(giros.get("oreja_b", 0.0)) > 0.02, m + ": las orejas no se movieron")
	a.queue_free()
	await get_tree().process_frame


## Vuelo: despega, sube con el botón (aletea), suelta (planea), vuelve a subir y aterriza.
func _probar_vuelo() -> void:
	var a := _jinete("gato_maine_coon", "dragon_esmeralda")
	for k in 10:
		await get_tree().physics_frame          # que apoye en el suelo antes de despegar
	var mo = a.get("_montura")
	a.set("_pedir_salto", true)
	a.salto_tactil = true
	a.entrada = Vector2(0, -0.6)
	var aleteo_subiendo := 0.0
	var aleteo_planeando := 1.0
	for k in 300:
		a.salto_tactil = (k < 75) or (k >= 165 and k < 210)
		await get_tree().physics_frame
		var subiendo: bool = a.salto_tactil
		var al: float = mo.get("aleteo") if mo != null and mo.get("aleteo") != null else 0.0
		if subiendo and k > 20:
			aleteo_subiendo = maxf(aleteo_subiendo, al)
		if not subiendo and k > 100 and k < 160:
			aleteo_planeando = minf(aleteo_planeando, al)
		if k % 2 == 0:
			var lado := PI * 0.5 if k < 150 else 0.25
			if vista == "cerca":
				lado = PI * 0.3
			_mirar(a, lado, 6.0 if vista != "cerca" else 5.0, 1.2 if vista != "cerca" else 2.2, 1.0)
			await _foto("Dragón Esmeralda · " + ("sube: aletea" if subiendo else ("planea" if a.volando else "en tierra")))
	_ok(aleteo_subiendo > 0.8, "no aleteó al subir (%.2f)" % aleteo_subiendo)
	_ok(aleteo_planeando < 0.2, "siguió aleteando al planear (%.2f)" % aleteo_planeando)
	a.queue_free()
	await get_tree().process_frame
