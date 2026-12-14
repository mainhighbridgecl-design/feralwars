extends SceneTree
## Arte de los bandos para la web (servidor/web/img/bandos/gatos.webp y perros.webp, fondo transparente): las 7 razas
## de cada bando en formación, con su mejor equipo, desde abajo como un cartel de pelea. El líder adelante en pose de
## ataque (Maine Coon / Rottweiler) y el resto escalonado detrás. Luz cálida de frente y contraluz del color del bando.
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s herramientas/bandos_web.gd

const Razas := preload("res://juego3d/jugador/razas.gd")
const ANCHO := 2400
const ALTO := 1500
const LEG := {"arma": "legendario", "armadura": "legendario", "casco": "legendario", "pantalones": "legendario", "zapatos": "legendario"}
const EPI := {"arma": "epico", "armadura": "epico", "casco": "epico", "pantalones": "epico", "zapatos": "epico"}
const SIN_CASCO := {"arma": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior"}
const NOR := {"arma": "normal", "armadura": "normal", "casco": "normal", "pantalones": "normal", "zapatos": "normal"}

# [raza, equipo, x, z, giro extra, cuadro]  (x a la derecha, z hacia atrás; el líder en 0,0)
const GATOS := [
	["gato_maine_coon", EPI, 0.0, 0.0, 0.0, 3],
	["gato_gato_rubio", NOR, -1.35, 1.9, 0.15, 0],
	["gato_esfinge", SIN_CASCO, 1.35, 1.8, -0.15, 3],
	["gato_gato_negro", NOR, -2.5, 3.6, 0.25, 0],
	["gato_mau_egipcio", SIN_CASCO, 2.5, 3.5, -0.25, 0],
	["gato_siames", SIN_CASCO, -0.75, 4.2, 0.05, 0],
	["gato_angora", SIN_CASCO, 0.8, 4.3, -0.05, 0],
]
const PERROS := [
	["perro_rottweiler", EPI, 0.0, 0.0, 0.0, 3],
	["perro_husky_siberiano", NOR, -1.35, 1.9, 0.15, 3],
	["perro_pastor_aleman", NOR, 1.35, 1.8, -0.15, 0],
	["perro_mastin_tibetano", NOR, -2.5, 3.6, 0.25, 0],
	["perro_labrador", SIN_CASCO, 2.5, 3.5, -0.25, 0],
	["perro_beagle", SIN_CASCO, -0.75, 4.2, 0.05, 0],
	["perro_golden_retriever", SIN_CASCO, 0.8, 4.3, -0.05, 0],
]


func _initialize() -> void:
	correr.call_deferred()


func correr() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://servidor/web/img/bandos"))
	await foto("gatos", GATOS, Color(1.0, 0.55, 0.2), 1.0)
	await foto("perros", PERROS, Color(0.3, 0.55, 1.0), -1.0)
	quit()


func foto(nombre: String, lista: Array, contraluz: Color, lado: float) -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(ANCHO, ALTO)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.78, 0.74, 0.82)
	env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var sol := DirectionalLight3D.new()                     # luz principal cálida, de frente y desde arriba
	sol.rotation = Vector3(-0.65, 0.35 * lado, 0)
	sol.light_energy = 0.85
	sol.light_color = Color(1.0, 0.94, 0.84)
	sol.shadow_enabled = true
	vp.add_child(sol)
	var atras := DirectionalLight3D.new()                   # contraluz del color del bando (recorta las siluetas)
	atras.rotation = Vector3(-0.35, PI + 0.5 * lado, 0)
	atras.light_energy = 1.3
	atras.light_color = contraluz
	vp.add_child(atras)
	var grupo := Node3D.new()
	grupo.rotation.y = 0.22 * lado                          # el grupo mira un poco hacia el centro de la web
	vp.add_child(grupo)
	for f in lista:
		var raiz := Node3D.new()
		grupo.add_child(raiz)
		raiz.position = Vector3(float(f[2]), 0, -float(f[3]))
		raiz.rotation.y = float(f[4])
		var modelos := Razas.cargar_modelos_equipo(str(f[0]), raiz, f[1])
		for i in modelos.size():
			modelos[i].visible = i == int(f[5])
		if f == lista[0]:
			raiz.scale = Vector3.ONE * 1.12                 # el líder, un poco más grande
	var cam := Camera3D.new()
	cam.fov = 40.0
	vp.add_child(cam)
	cam.position = Vector3(0, 2.1, 6.4)                     # un poco desde arriba: se ve la formación entera
	cam.look_at(Vector3(0, 1.0, -1.8))
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	var usado := img.get_used_rect()
	img = img.get_region(usado.grow(10).intersection(Rect2i(Vector2i.ZERO, img.get_size())))
	var ruta := ProjectSettings.globalize_path("res://servidor/web/img/bandos/%s.webp" % nombre)
	img.save_webp(ruta, false, 0.9)
	print("[bando] ", nombre, " ", img.get_size())
	vp.queue_free()
	await process_frame
