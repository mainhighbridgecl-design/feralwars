extends Node3D
## Vitrina del Beagle y su arma que cambia de forma (dic 2026), para verla y aprobarla: abrir pruebas/beagle_armas.tscn
## y darle a "Ejecutar escena actual" (F6). Se repite sola, rama por rama:
##   1) el arma toma la forma de la rama y hace 3 ataques básicos (escopeta en cono, dos Desert Eagle, fusil),
##   2) lanza una por una las 5 activas de la rama (con su nombre y lo que hace arriba a la izquierda).
## Los muñecos no se mueren (vida enorme) y el maná se rellena. Teclas: P = pausa, N = siguiente.
## FOTOGRAMAS=carpeta guarda una captura de cada habilidad a la mitad.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Lanzador := preload("res://juego3d/habilidades/lanzador.gd")
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")

## [rama, forma del arma, activas en el orden del árbol]
const RAMAS := [
	["Escopeta", "", ["beagle__virote_certero", "beagle__rafaga", "beagle__disparo_doble", "beagle__virote_perforante",
			"beagle__disparo_de_caceria"]],
	["Pistolas", "pistolas", ["beagle__cepo", "beagle__red", "beagle__boleadora", "beagle__trampa_de_humo",
			"beagle__campo_minado"]],
	["Francotirador", "rifle", ["beagle__marcar_presa", "beagle__aullido_de_caceria", "beagle__mordisco",
			"beagle__persecucion_salvaje", "beagle__jauria"]],
]
## Muñecos: un grupo cerca (para ver el cono de la escopeta), uno a media distancia y uno lejos (fusil).
const PUESTOS := [Vector3(0, 0, -3.0), Vector3(-1.3, 0, -3.4), Vector3(1.3, 0, -3.4), Vector3(0.4, 0, 1.5), Vector3(-0.3, 0, 7.0)]
const DESDE := Vector3(0, 0, -6.5)

var cam := Camera3D.new()
var actor: Node3D
var lz: Lanzador
var p: Progresion
var titulo := Label.new()
var texto := Label.new()
var mobs: Array = []
var _saltar := false
var _carpeta := ""


func _ready() -> void:
	_carpeta = OS.get_environment("FOTOGRAMAS")
	_armar_escena()
	p = Progresion.nueva("perro_beagle")
	p.nivel = 80
	for r in RAMAS:
		for id in r[2]:
			p.rangos[id] = 1
	p.activas = ["", "", "", ""]
	actor = Actor.instantiate()
	add_child(actor)
	actor.poner_raza("perro_beagle")
	actor.progreso = p
	actor.poner_equipo({"arma": "epico", "armadura": "superior", "pantalones": "superior", "zapatos": "superior", "casco": "superior"})
	lz = Lanzador.new()
	lz.jugador = actor
	lz.progreso = p
	actor.lanzador = lz
	add_child(lz)
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
	for pos in PUESTOS:
		var mob := Monstruo.new()
		add_child(mob)
		mob.jugador = actor
		mob.mundo = self
		mob.preparar(fichas["carnero_rayo"], pos)
		mob.vida_max = 9999999.0
		mob.vida = mob.vida_max
		mob.poner_calidad(2)
		mob._modelo.rotation.y = PI                 # mirando al Beagle
		mob.set_process(false)                       # quieto: es un muñeco
		mobs.append(mob)
	await get_tree().process_frame
	await get_tree().process_frame
	while true:
		for r in RAMAS:
			await _rama(r)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_P:
			Engine.time_scale = 1.0 if Engine.time_scale == 0.0 else 0.0
		elif e.keycode == KEY_N:
			_saltar = true


func _rama(r: Array) -> void:
	_a_su_puesto()
	actor.poner_modo_arma(str(r[1]))
	_poner_texto("%s — ataque básico" % r[0], {"": "Escopeta: 4,5 bloques, pega en cono a todos por igual (×1,5).",
			"pistolas": "Dos Desert Eagle: 7,5 bloques, una bala por mano, ritmo normal.",
			"rifle": "Fusil de francotirador: 13 bloques, ×2,3 de daño, ataca casi el doble de lento."}[str(r[1])])
	await _esperar(1.0)
	for i in 3:
		actor.atacar()
		await _esperar(maxf(1.0, actor.enfriamiento_ataque()) + 0.2)
	await _esperar(0.8)
	for id in r[2]:
		await _habilidad(str(id), str(r[0]))


func _habilidad(id: String, rama: String) -> void:
	_a_su_puesto()
	var h := p.habilidad(id)
	_poner_texto("%s — %s" % [rama, h.get("nombre", id)], str(h.get("texto", "")))
	await _esperar(1.2)
	p.activas[0] = id
	lz.enfriamientos.clear()
	lz.mana = lz.mana_max()
	if not lz.lanzar_slot(0):
		push_warning("no se pudo lanzar " + id)
	var dur := 2.6 + float(h.get("mecanica", {}).get("casteo", 0.0)) + float(h.get("mecanica", {}).get("golpes", 1)) * 0.2
	await _esperar(dur * 0.5)
	if _carpeta != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(_carpeta + "/" + id.get_slice("__", 1) + ".png")
	await _esperar(dur * 0.5)


func _a_su_puesto() -> void:
	actor.colocar(DESDE)
	actor._angulo = 0.0
	actor.modelo.rotation.y = 0.0
	for m in mobs:
		if is_instance_valid(m):
			m.vida = m.vida_max


func _esperar(s: float) -> void:
	var t := 0.0
	_saltar = false
	while t < s and not _saltar:
		await get_tree().process_frame
		t += get_process_delta_time()
	if _saltar:
		lz.enfriamientos.clear()


func _poner_texto(t: String, sub: String) -> void:
	titulo.text = t
	texto.text = sub
	print(t, ": ", sub)


func _process(_d: float) -> void:
	if actor == null:
		return
	# cámara de costado: se ve al Beagle a la izquierda y los muñecos hasta el más lejano
	cam.position = Vector3(9.5, 5.2, -0.6)
	cam.look_at(Vector3(0, 0.9, -0.6))


## Un plano con la cuadrícula del juego, para que el muñeco tenga suelo (monstruo3d pide celda y superficie al mundo).
func celda_de(pos: Vector3) -> Vector2i:
	return Vector2i(floori(pos.x), floori(pos.z))


func superficie(_c: Vector2i) -> float:
	return 0.0


func es_agua_o_lava(_c: Vector2i) -> bool:
	return false


func _armar_escena() -> void:
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("1a2638")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("ced6f0")
	ambiente.environment.ambient_light_energy = 0.5
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-54, -32, 0)
	sol.light_energy = 0.85
	sol.shadow_enabled = true
	add_child(sol)
	# suelo en cuadros, como el juego
	var malla := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var caja := BoxMesh.new()
	caja.size = Vector3(1, 1, 1)
	mm.mesh = caja
	mm.instance_count = 24 * 24
	var k := 0
	for x in range(-12, 12):
		for z in range(-12, 12):
			mm.set_instance_transform(k, Transform3D(Basis(), Vector3(x + 0.5, -0.5, z + 0.5)))
			mm.set_instance_color(k, Color("4d6b3c") if (x + z) % 2 == 0 else Color("557542"))
			k += 1
	malla.multimesh = mm
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	malla.material_override = mat
	add_child(malla)
	var col := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var bc := BoxShape3D.new()
	bc.size = Vector3(24, 1, 24)
	forma.shape = bc
	forma.position.y = -0.5
	col.add_child(forma)
	add_child(col)
	add_child(cam)
	cam.fov = 50
	cam.current = true
	var capa := CanvasLayer.new()
	add_child(capa)
	for l in [titulo, texto]:
		(l as Label).add_theme_constant_override("outline_size", 8)
		(l as Label).add_theme_color_override("font_outline_color", Color.BLACK)
		capa.add_child(l)
	titulo.add_theme_font_size_override("font_size", 34)
	titulo.position = Vector2(28, 18)
	texto.add_theme_font_size_override("font_size", 22)
	texto.position = Vector2(30, 66)
	var ayuda := Label.new()
	ayuda.text = "P: pausa   ·   N: siguiente"
	ayuda.add_theme_font_size_override("font_size", 16)
	ayuda.add_theme_constant_override("outline_size", 6)
	ayuda.add_theme_color_override("font_outline_color", Color.BLACK)
	ayuda.position = Vector2(30, 104)
	capa.add_child(ayuda)
