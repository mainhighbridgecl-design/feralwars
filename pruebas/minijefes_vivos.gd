extends Node3D
## Galería de los minijefes animales vivos (parpadean, respiran, orejas, cola, ruidos).
## Abrir pruebas/minijefes_vivos.tscn y darle F6.
##   ← / →  anterior / siguiente     1-6  pose (quieto, camina1, camina2, carga, golpe, especial)
##   Espacio  hace su ruido          W  camina (sí / no)
##   Arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
const VIDA := preload("res://juego3d/combate/vida_animal.gd")
const LISTA := ["aguila_cumbres", "hiena_carronera", "armadillo_acorazado", "cangrejo_ermitano", "pantera_selva",
	"lince_salvaje", "lobo_alfa", "jabali_bravo"]
const POSES := ["quieto", "camina1", "camina2", "carga", "golpe", "especial"]

var cam := Camera3D.new()
var raiz: Node3D = null
var cuadros := {}
var vida: RefCounted = null
var indice := 0
var pose := "quieto"
var anda := false
var t := 0.0
var ang := 0.7
var alt := 0.3
var dist := 7.0
var arrastrando := false
var info := Label.new()
var mat: ShaderMaterial


func _ready() -> void:
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("cfd8e0")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("ffffff")
	e.ambient_light_energy = 0.6
	amb.environment = e
	add_child(amb)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-50, -35, 0)
	sol.shadow_enabled = true
	add_child(sol)
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(30, 30)
	piso.mesh = plano
	var mp := StandardMaterial3D.new()
	mp.albedo_color = Color("7a8a5a")
	piso.material_override = mp
	add_child(piso)
	add_child(cam)
	mat = ShaderMaterial.new()
	mat.shader = load("res://juego3d/materiales/voxel.gdshader")
	info.position = Vector2(16, 12)
	var capa := CanvasLayer.new()
	capa.add_child(info)
	add_child(capa)
	_cargar()


func _cargar() -> void:
	if raiz != null:
		raiz.queue_free()
	raiz = Node3D.new()
	raiz.scale = Vector3.ONE * 1.7
	add_child(raiz)
	cuadros.clear()
	var id: String = LISTA[indice]
	for p in POSES:
		var ruta := "res://arte3d/monstruos/%s/%s.glb" % [id, "modelo" if p == "quieto" else p]
		if not ResourceLoader.exists(ruta):
			continue
		var n: Node3D = (load(ruta) as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = mat
		n.visible = p == "quieto"
		raiz.add_child(n)
		cuadros[p] = n
	vida = VIDA.new()
	if not vida.preparar(id, cuadros):
		vida = null
	_poner_pose("quieto")
	if vida != null:
		vida.ruido_ya(raiz)


func _poner_pose(p: String) -> void:
	if not cuadros.has(p):
		return
	pose = p
	for k in cuadros:
		cuadros[k].visible = k == p


func _process(delta: float) -> void:
	t += delta
	if anda:
		_poner_pose(["camina1", "quieto", "camina2", "quieto"][int(t * 5.0) % 4])
	if vida != null and cuadros.has(pose):
		vida.vivir(delta, cuadros[pose], anda, raiz)
	cam.position = Vector3(sin(ang) * cos(alt), sin(alt), cos(ang) * cos(alt)) * dist + Vector3(0, 1.2, 0)
	cam.look_at(Vector3(0, 1.0, 0))
	info.text = "%s  ·  %s%s\n← → animal · 1-6 pose · W caminar · Espacio ruido" % [LISTA[indice], pose, "  (sin partes)" if vida == null else ""]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_RIGHT:
				indice = (indice + 1) % LISTA.size()
				_cargar()
			KEY_LEFT:
				indice = (indice - 1 + LISTA.size()) % LISTA.size()
				_cargar()
			KEY_W:
				anda = not anda
				if not anda:
					_poner_pose("quieto")
			KEY_SPACE:
				if vida != null:
					vida.ruido_ya(raiz)
			_:
				var k: int = ev.keycode - KEY_1
				if k >= 0 and k < POSES.size():
					anda = false
					_poner_pose(POSES[k])
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			arrastrando = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(3.0, dist - 0.5)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(20.0, dist + 0.5)
	elif ev is InputEventMouseMotion and arrastrando:
		ang -= ev.relative.x * 0.01
		alt = clampf(alt + ev.relative.y * 0.01, 0.05, 1.3)
