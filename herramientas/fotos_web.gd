extends SceneTree
## Fotos de la web (servidor/web/img/juego/<escena>.jpg 1600x900 y <escena>_chica.jpg 800x450) armadas a mano en el
## mundo de verdad: sin HUD, sin nombres flotando, con la luz de la tarde y personajes puestos donde se ven bien.
##   xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --rendering-driver opengl3 --resolution 1600x900 \
##       -s herramientas/fotos_web.gd -- mundo_gatos
## Escenas: mundo_gatos, perros_grupo, perros_bosque, montura. Variable FOTOS_SALIDA = otra carpeta (para probar).
## Con "video" graba la portada en movimiento: usar con --write-movie /tmp/x.avi --fixed-fps 30 (ver herramientas/video_web.sh).

const Razas := preload("res://juego3d/jugador/razas.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
const LEG := {"arma": "legendario", "armadura": "legendario", "casco": "legendario", "pantalones": "legendario", "zapatos": "legendario"}
const EPI := {"arma": "epico", "armadura": "epico", "casco": "epico", "pantalones": "epico", "zapatos": "epico"}
const SUP := {"arma": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior"}

var w: Node
var j: Node3D
var figuras: Array = []          # [{raiz, modelos}]


func esperar(s: float) -> void:
	await create_timer(s).timeout


func _initialize() -> void:
	correr.call_deferred()


func correr() -> void:
	var escena := "mundo_gatos"
	for a in OS.get_cmdline_user_args():
		escena = a
	var bando := "perros" if escena.begins_with("perros") else "gatos"
	var Red = root.get_node("Red")
	Red.sin_conexion = true
	var raza := "perro_husky_siberiano" if bando == "perros" else "gato_maine_coon"
	var pr := Progresion.nueva(raza)
	Red.personaje = {"bando": bando, "raza": raza, "nivel": 40, "progreso": pr.a_diccionario(), "oro": 0}
	change_scene_to_file("res://juego3d/escenas/principal3d.tscn")
	await esperar(2.5)
	w = current_scene
	j = w.get_node("Jugador3D")
	var bots = w.get_node_or_null("Bots")
	if bots:
		bots.queue_free()
	await esperar(3.0)                                   # que carguen los trozos alrededor
	_limpiar_pantalla()
	var ciclo = w.get_node_or_null("CicloDiaNoche")
	if ciclo:
		ciclo.set("_fase_fija", 0.4)                     # media tarde: sol bajo, sombras largas, cielo claro
		ciclo.set("_densidad", float(ciclo.get("_densidad")) * 0.25)   # menos bruma: que se vea lejos
	j.visible = false
	match escena:
		"mundo_gatos", "video":
			await _mundo_gatos(escena == "video")
		"perros_grupo":
			await _perros_grupo()
		"perros_bosque":
			await _perros_bosque()
		"montura":
			await _montura()
	quit()


## Sin HUD, sin barras ni nombres (capas 2D) y sin carteles 3D.
func _limpiar_pantalla() -> void:
	for n in w.find_children("*", "CanvasLayer", true, false):
		(n as CanvasLayer).visible = false
	for n in w.find_children("*", "Label3D", true, false):
		(n as Node3D).visible = false
	for n in w.find_children("Monstruos", "", true, false):
		(n as Node3D).visible = false
		n.process_mode = Node.PROCESS_MODE_DISABLED
	var cam_juego = w.get_node_or_null("Camara")
	if cam_juego:
		cam_juego.process_mode = Node.PROCESS_MODE_DISABLED


func _suelo(p: Vector3) -> Vector3:
	var c := Vector2i(floori(p.x), floori(p.z))
	return Vector3(p.x, w.mundo.superficie(c), p.z)


## Un personaje quieto (o en pose de ataque) puesto en el mundo, mirando hacia `mira`.
func figura(raza: String, sexo: String, equipo: Dictionary, p: Vector3, mira: Vector3, cuadro := 0, montura := "") -> Node3D:
	var raiz := Node3D.new()
	w.add_child(raiz)
	raiz.global_position = _suelo(p)
	var v := mira - raiz.global_position
	raiz.rotation.y = atan2(v.x, v.z)
	var jinete := Node3D.new()
	raiz.add_child(jinete)
	if montura != "":
		var m := Montura.new()
		raiz.add_child(m)
		m.cargar(montura)
		jinete.position.y = Montura.silla(montura)
		figuras.append({"montura": m})
	var modelos := Razas.cargar_modelos_equipo(raza, jinete, equipo, null, sexo)
	for i in modelos.size():
		modelos[i].visible = i == cuadro
	figuras.append({"raiz": raiz, "modelos": modelos})
	return raiz


func camara(ojo: Vector3, mira: Vector3, fov := 50.0) -> Camera3D:
	var cam := Camera3D.new()
	cam.fov = fov
	w.add_child(cam)
	cam.global_position = ojo
	cam.look_at(mira)
	cam.current = true
	return cam


func foto(nombre: String) -> void:
	await esperar(1.2)
	await RenderingServer.frame_post_draw
	var img := root.get_viewport().get_texture().get_image()
	if img.get_width() != 1600:
		img.resize(1600, 900, Image.INTERPOLATE_LANCZOS)
	var carpeta := OS.get_environment("FOTOS_SALIDA")
	if carpeta == "":
		carpeta = ProjectSettings.globalize_path("res://servidor/web/img/juego")
	img.save_jpg(carpeta.path_join(nombre + ".jpg"), 0.86)
	var chica := img.duplicate() as Image
	chica.resize(800, 450, Image.INTERPOLATE_LANCZOS)
	chica.save_jpg(carpeta.path_join(nombre + "_chica.jpg"), 0.82)
	print("[foto] ", nombre)


## Frente: hacia dónde mira la cámara en el plano; lado: a su derecha.
func _ejes(giro_grados: float) -> Array:
	if OS.get_environment("FOTOS_GIRO") != "":
		giro_grados = float(OS.get_environment("FOTOS_GIRO"))
	var g := deg_to_rad(giro_grados)
	var f := Vector3(sin(g), 0, cos(g))
	return [f, Vector3(-f.z, 0, f.x)]


func _mundo_gatos(video: bool) -> void:
	var c := j.global_position
	var e := _ejes(215.0)
	var f: Vector3 = e[0]
	var l: Vector3 = e[1]
	var ojo := c + Vector3(0, 1.8, 0)
	var centro := c + f * 4.4
	figura("gato_maine_coon", "macho", LEG, centro, ojo, 3)
	figura("gato_esfinge", "hembra", EPI, centro + l * 1.9 + f * 1.0, ojo)
	figura("gato_gato_rubio", "macho", LEG, centro - l * 2.0 + f * 1.2, ojo, 3)
	figura("gato_siames", "hembra", SUP, centro + l * 3.6 + f * 3.0, centro)
	figura("gato_gato_negro", "macho", EPI, centro - l * 3.8 + f * 3.4, centro)
	figura("gato_mau_egipcio", "hembra", SUP, centro + f * 3.6 + l * 0.4, ojo)
	var cam := camara(ojo, centro + f * 1.2 + Vector3(0, 1.0, 0), 46.0)
	if not video:
		await foto("mundo_gatos")
		return
	# video de la portada: la cámara da media vuelta lenta alrededor del grupo, y atacan por turnos
	var t := 0.0
	var dur := 10.0
	while t < dur:
		var dt := 1.0 / 30.0
		t += dt
		var ang := deg_to_rad(215.0) + PI + lerpf(-0.45, 0.15, t / dur)
		var radio := 4.5
		var pos := centro + Vector3(sin(ang), 0, cos(ang)) * radio + Vector3(0, 1.9 + 0.3 * sin(t * 0.6), 0)
		cam.global_position = pos
		cam.look_at(centro + Vector3(0, 1.3, 0))
		for i in figuras.size():
			var fi: Dictionary = figuras[i]
			if not fi.has("modelos"):
				continue
			var fase := fmod(t + i * 0.7, 2.4)
			var cuadro := 0
			if fase > 1.8:
				cuadro = 3 if fase < 2.05 else 4
			var mods: Array = fi["modelos"]
			for k in mods.size():
				(mods[k] as Node3D).visible = k == cuadro
		await process_frame


func _perros_grupo() -> void:
	var c := j.global_position
	var e := _ejes(210.0)
	var f: Vector3 = e[0]
	var l: Vector3 = e[1]
	var ojo := c + Vector3(0, 1.8, 0)
	var centro := c + f * 4.4
	figura("perro_husky_siberiano", "macho", LEG, centro, ojo, 3)
	figura("perro_golden_retriever", "hembra", EPI, centro + l * 1.9 + f * 1.0, ojo)
	figura("perro_pastor_aleman", "macho", LEG, centro - l * 2.0 + f * 1.1, ojo)
	figura("perro_beagle", "hembra", SUP, centro + l * 3.6 + f * 3.0, centro)
	figura("perro_mastin_tibetano", "macho", EPI, centro - l * 3.8 + f * 3.4, centro)
	camara(ojo, centro + f * 1.2 + Vector3(0, 1.0, 0), 46.0)
	await foto("perros_grupo")


func _perros_bosque() -> void:
	var c := j.global_position
	var e := _ejes(210.0)
	var f: Vector3 = e[0]
	var l: Vector3 = e[1]
	var ojo := c + Vector3(0, 2.0, 0)
	var centro := c + f * 5.0
	figura("perro_labrador", "hembra", LEG, centro + l * 0.9, ojo, 3)
	figura("perro_rottweiler", "macho", EPI, centro - l * 1.2 + f * 0.8, ojo, 0)
	camara(ojo, centro + Vector3(0, 1.3, 0), 48.0)
	await foto("perros_bosque")


func _montura() -> void:
	var c := j.global_position
	var e := _ejes(210.0)
	var f: Vector3 = e[0]
	var l: Vector3 = e[1]
	var ojo := c + Vector3(0, 2.0, 0)
	var centro := c + f * 5.5
	# de tres cuartos de perfil, para que se vea el jinete sobre su montura
	var p1 := centro + f * 1.5
	var dragon := figura("gato_gato_rubio", "macho", LEG, p1, p1 - l * 3.0 - f * 2.0, 0, "dragon_esmeralda")
	dragon.global_position.y += 1.3                      # va volando
	var p2 := centro + l * 2.8 - f * 0.6
	figura("gato_siames", "hembra", EPI, p2, p2 - l * 3.0 - f * 2.4, 0, "lince")
	var p3 := centro - l * 2.9 - f * 0.4
	figura("gato_mau_egipcio", "macho", EPI, p3, p3 - l * 3.0 - f * 2.4, 0, "lobo")
	camara(ojo, centro + Vector3(0, 1.8, 0), 50.0)
	await foto("montura")
