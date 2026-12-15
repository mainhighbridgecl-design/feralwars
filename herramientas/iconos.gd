extends SceneTree
## Íconos de los objetos del juego, en vóxel 3D con el mismo material del juego (juego3d/materiales/voxel.gdshader):
## arte/iconos/<id>.png, 128 x 128, fondo transparente (el marco y el color de la rareza los pone la interfaz).
##   - equipo:      <slot>_<estilo>_<rareza>.png (casco/armadura/pantalones/zapatos x pesado/mago/ligero/monje)
##                  y arma_<tipo>_<rareza>.png (13 armas), sacados de los modelos que lleva puesto el personaje
##                  (arte3d/equipo/<raza>/...); el metal del tramo no cambia la forma, lo marca la interfaz.
##   - materiales:  <id>.png de forja.json "materiales" y "materiales_montura", armados aquí en vóxeles.
##   - usables:     <id>.png de las pociones, el pergamino de regreso y las pociones del Battleground.
## Las cartas de monstruo (carta_<monstruo>.png) las arma herramientas/iconos_cartas.py con los retratos.
##
## Uso: xvfb-run -a godot --path . --rendering-driver opengl3 -s herramientas/iconos.gd [-- solo_equipo|solo_cosas]

const SALIDA := "res://arte/iconos"
const TAM := 128
const RAREZAS := ["normal", "superior", "epico", "legendario"]

# Cómo se muestra cada arma en el ícono: "giro" (y) para verle la cara, "inclina" (en la pantalla) para dejarla en
# diagonal, y "dos" si el modelo trae dos piezas (una por mano: dagas, arco y flecha, arma y escudo) que se separan
# y se juntan al centro: "cruce" las cruza en X; "escudo" pone el escudo atrás y el arma en diagonal delante.
const POSE_ARMA := {
	"mandoble": {"giro": -1.57, "inclina": -0.75},
	"arco": {"giro": -1.57, "dos": "cruce"},
	"ballesta": {"giro": -0.9, "inclina": 0.25},
	"baculo": {"giro": -1.57, "inclina": -0.7},
	"baston": {"giro": -1.57, "inclina": -0.7},
	"dagas": {"giro": -1.57, "dos": "cruce"},
	"hachas": {"giro": -1.57, "dos": "cruce"},
	"garrote": {"giro": -1.57, "dos": "escudo", "invertir": true},
	"punos": {"giro": -0.5, "dos": "juntos"},
	"piolet": {"giro": -1.57, "inclina": -0.7},
	"totem": {"giro": -1.57, "inclina": -0.55},
	"lanza_escudo": {"giro": -1.57, "dos": "escudo", "invertir": true},
	"maza_escudo": {"giro": -1.57, "dos": "escudo"},
}

var vp: SubViewport
var cam: Camera3D
var shader: Shader
var raza_actual := ""


func _initialize() -> void:
	call_deferred("correr")


func correr() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SALIDA))
	vp = SubViewport.new()
	vp.size = Vector2i(512, 512)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.8, 0.6, 0)
	luz.light_energy = 1.15
	vp.add_child(luz)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.85, 0.82, 0.88)
	amb.environment.ambient_light_energy = 0.85
	vp.add_child(amb)
	# el material del juego, con un corte en x para separar las armas de a dos
	var codigo := FileAccess.get_file_as_string("res://juego3d/materiales/voxel.gdshader")
	codigo = codigo.replace("void vertex() {", "uniform float corte = 0.0;\nuniform float corte_x = 0.0;\nvarying vec3 pos_local;\nvoid vertex() {\n\tpos_local = VERTEX;")
	codigo = codigo.replace("void fragment() {", "void fragment() {\n\tif (corte != 0.0 && (pos_local.x - corte_x) * corte < 0.0) { discard; }")
	shader = Shader.new()
	shader.code = codigo
	var que := OS.get_cmdline_user_args()
	var forja = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/forja.json"))
	if not "solo_cosas" in que:
		await equipo(forja)
	if not "solo_equipo" in que:
		await cosas(forja)
	quit()


# ---------------------------------------------------------------- equipo

func carpeta_raza(raza: String) -> String:
	for pre in ["gato_", "perro_"]:
		if DirAccess.dir_exists_absolute("res://arte3d/equipo/" + pre + raza):
			return "res://arte3d/equipo/" + pre + raza
	return ""


func equipo(forja: Dictionary) -> void:
	var hechos := {}
	for p in forja["piezas"]:
		var slot := str(p["slot"])
		var clave := ""
		if slot == "arma":
			clave = "arma_" + str(p["id"]).split("_", false, 2)[2].rsplit("_", true, 1)[0]
		else:
			clave = "%s_%s" % [slot, str(p.get("estilo", ""))]
		if hechos.has(clave):
			continue
		hechos[clave] = true
		var dir := carpeta_raza(str(p["razas"][0]))
		raza_actual = dir.get_file()
		for r in RAREZAS:
			var ruta := "%s/%s_%s%s.glb" % [dir, slot, r, "" if slot == "casco" else "_quieto"]
			if not ResourceLoader.exists(ruta):
				print("[icono] falta ", ruta)
				continue
			var tipo := clave.trim_prefix("arma_")
			await foto_pieza(load(ruta), "%s_%s" % [clave, r], slot, tipo, r)


func material_pieza(rareza: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("pulso_equipo", 0.0)          # sin el latido del aura: la foto sale siempre igual
	if rareza == "legendario":
		m.set_shader_parameter("brillo_extra", 0.2)
	return m


func foto_pieza(escena: PackedScene, nombre: String, slot: String, tipo: String, rareza: String) -> void:
	var raiz := Node3D.new()
	vp.add_child(raiz)
	var pose: Dictionary = POSE_ARMA.get(tipo, {}) if slot == "arma" else {}
	var modo := str(pose.get("dos", ""))
	var giro := float(pose.get("giro", -0.4))
	if modo == "":
		var n: Node3D = escena.instantiate()
		var centro := caja_de(n).get_center()
		pieza(raiz, n, material_pieza(rareza), giro, float(pose.get("inclina", 0.0)), Vector3.ZERO, -centro)
		if slot == "arma":
			await foto(raiz, nombre)
			return
		# la ropa es una cáscara hueca: de frente y poco desde arriba, para que no se le vea el hueco
		await foto(raiz, nombre, 0.35 if slot == "casco" else 0.2)
		return
	# dos piezas: cada copia muestra una mitad (corte en x por el centro)
	var prueba: Node3D = escena.instantiate()
	var caja := caja_de(prueba)
	prueba.free()
	var cx := caja.get_center().x
	var otra: Node3D = escena.instantiate()
	var mitades := [caja_mitad(otra, cx, -1.0), caja_mitad(otra, cx, 1.0)]
	otra.free()
	var escudo := 0
	if modo == "escudo":       # el arma es larga y flaca (largo / medida del medio alto); el escudo, no
		var flaca := func(b: AABB) -> float:
			var v := [b.size.x, b.size.y, b.size.z]
			v.sort()
			return v[2] / maxf(v[1], 0.001)
		escudo = 0 if flaca.call(mitades[0]) > flaca.call(mitades[1]) else 1
		if pose.get("invertir", false):     # donde la cuenta se equivoca (el escudo se ve de canto)
			escudo = 1 - escudo
	var largo := caja.size.y
	for k in 2:
		var n: Node3D = escena.instantiate()
		var mat := material_pieza(rareza)
		mat.set_shader_parameter("corte", -1.0 if k == 0 else 1.0)
		mat.set_shader_parameter("corte_x", cx)
		var inclina := 0.0
		var corrido := Vector3.ZERO
		if modo == "cruce":
			inclina = 0.62 if k == 0 else -0.62
			corrido = Vector3(0, 0, 0.02 * k)
		elif modo == "juntos":
			corrido = Vector3((mitades[k] as AABB).size.x * (-0.6 if k == 0 else 0.6), (mitades[k] as AABB).size.y * (0.25 if k == 0 else -0.25), 0.03 * k)
			inclina = 0.3 if k == 0 else -0.3
		elif k == escudo:
			corrido = Vector3(-largo * 0.12, largo * 0.05, -0.05)
		else:
			inclina = -0.72
			corrido = Vector3(largo * 0.1, -largo * 0.02, 0.08)
		pieza(raiz, n, mat, giro, inclina, corrido, -(mitades[k] as AABB).get_center())
	await foto(raiz, nombre)


## Pone una pieza: girada en y (para verle la cara) y después inclinada en la pantalla, corrida a `corrido`.
func pieza(raiz: Node3D, n: Node3D, mat: Material, giro: float, inclina: float, corrido: Vector3, centrar: Vector3) -> void:
	var pantalla := Node3D.new()
	var cara := Node3D.new()
	raiz.add_child(pantalla)
	pantalla.add_child(cara)
	cara.add_child(n)
	n.position = centrar
	cara.rotation.y = giro
	pantalla.rotation.z = inclina
	pantalla.position = corrido
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = mat


## Caja de los vértices de un lado del corte (lado -1: x < cx; 1: x > cx), en el espacio de `n`.
func caja_mitad(n: Node3D, cx: float, lado: float) -> AABB:
	var caja := AABB()
	var primera := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var t := m.transform
		var p := m.get_parent()
		while p != n and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		for sup in m.mesh.get_surface_count():
			for v in m.mesh.surface_get_arrays(sup)[Mesh.ARRAY_VERTEX]:
				var w: Vector3 = t * v
				if (w.x - cx) * lado < 0.0:
					continue
				if primera:
					caja = AABB(w, Vector3.ZERO)
					primera = false
				else:
					caja = caja.expand(w)
	return caja


func caja_de(n: Node3D) -> AABB:
	var caja := AABB()
	var primera := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var a: AABB = m.transform * m.get_aabb()
		var p := m.get_parent()
		while p != n and p is Node3D:
			a = (p as Node3D).transform * a
			p = p.get_parent()
		caja = a if primera else caja.merge(a)
		primera = false
	return caja


func caja_mundo(raiz: Node3D) -> AABB:
	var caja := AABB()
	var primera := true
	for mi in raiz.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var a: AABB = m.global_transform * m.get_aabb()
		caja = a if primera else caja.merge(a)
		primera = false
	return caja


## Saca la foto del nodo: cámara ortográfica un poco desde arriba, encuadre justo, cuadrado de TAM con margen.
func foto(raiz: Node3D, nombre: String, alto := 0.55, encuadre := AABB()) -> void:
	await process_frame
	var caja := caja_mundo(raiz) if encuadre.size == Vector3.ZERO else encuadre
	var centro := caja.get_center()
	var lado := maxf(caja.size.y, maxf(caja.size.x, caja.size.z))
	cam.size = lado * 1.35
	cam.position = centro + Vector3(0, lado * alto, lado * 2.0 + 2.0)
	cam.look_at(centro, Vector3.UP)
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	var u := img.get_used_rect() if encuadre.size == Vector3.ZERO else Rect2i(Vector2i(64, 64), img.get_size() - Vector2i(128, 128))
	if u.size.x > 0:
		var l := int(maxi(u.size.x, u.size.y) * 1.1) + 8
		var r := Rect2i(u.get_center() - Vector2i(l, l) / 2, Vector2i(l, l))
		var dentro := r.intersection(Rect2i(Vector2i.ZERO, img.get_size()))
		var cuadro := Image.create(l, l, false, Image.FORMAT_RGBA8)
		cuadro.blit_rect(img, dentro, dentro.position - r.position)
		img = cuadro
	img.resize(TAM, TAM, Image.INTERPOLATE_LANCZOS)
	img.save_png(ProjectSettings.globalize_path(SALIDA.path_join(nombre + ".png")))
	print("[icono] ", nombre)
	raiz.queue_free()
	await process_frame


# ---------------------------------------------------------------- objetos armados en vóxeles

## Malla de vóxeles con colores por vértice y UV de 0 a 1 por cara (el borde del material del juego).
## datos: {Vector3i: Color}; alfa < 1 = brilla (como el aura del equipo).
func malla_vox(datos: Dictionary, tam := 0.1) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var caras := [
		[Vector3i(1, 0, 0), [Vector3(1, 0, 0), Vector3(1, 1, 0), Vector3(1, 1, 1), Vector3(1, 0, 1)]],
		[Vector3i(-1, 0, 0), [Vector3(0, 0, 1), Vector3(0, 1, 1), Vector3(0, 1, 0), Vector3(0, 0, 0)]],
		[Vector3i(0, 1, 0), [Vector3(0, 1, 0), Vector3(0, 1, 1), Vector3(1, 1, 1), Vector3(1, 1, 0)]],
		[Vector3i(0, -1, 0), [Vector3(0, 0, 1), Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(1, 0, 1)]],
		[Vector3i(0, 0, 1), [Vector3(1, 0, 1), Vector3(1, 1, 1), Vector3(0, 1, 1), Vector3(0, 0, 1)]],
		[Vector3i(0, 0, -1), [Vector3(0, 0, 0), Vector3(0, 1, 0), Vector3(1, 1, 0), Vector3(1, 0, 0)]],
	]
	var uvs := [Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)]
	for p in datos:
		var c: Color = datos[p]
		for cara in caras:
			if datos.has(p + cara[0]):
				continue
			var vs: Array = cara[1]
			var nrm := Vector3(cara[0])
			for i in [0, 1, 2, 0, 2, 3]:
				st.set_color(c)
				st.set_normal(nrm)
				st.set_uv(uvs[i])
				st.add_vertex((Vector3(p) + vs[i]) * tam)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("pulso_equipo", 0.0)
	m.set_shader_parameter("fuerza_rim", 0.12)          # con caras grandes la luz de borde verdosa lava el color
	m.set_shader_parameter("saturacion", 1.25)
	mi.material_override = m
	return mi


func tono(c: Color, k: float) -> Color:
	return c.lightened(k) if k > 0.0 else c.darkened(-k)


func cosa(nodo: Node3D, nombre: String, giro := -0.6, inclina := 0.0) -> void:
	var raiz := Node3D.new()
	vp.add_child(raiz)
	var s := Node3D.new()
	raiz.add_child(s)
	s.add_child(nodo)
	nodo.position = -caja_de(s).get_center()
	s.rotation = Vector3(0, giro, inclina)
	await foto(raiz, nombre)


# --- formas (todas con datos {Vector3i: Color})

func f_pepita(c: Color) -> Dictionary:
	var d := {}
	var pts := [[0,0,0],[1,0,0],[0,1,0],[-1,0,1],[0,0,1],[1,1,0],[0,1,1],[-1,0,0],[1,0,1],[0,2,0],[-1,1,0],[2,0,0],[1,0,-1],[0,0,-1]]
	for i in pts.size():
		var p: Array = pts[i]
		d[Vector3i(p[0], p[1], p[2])] = tono(c, [0.25, -0.15, 0.0, 0.1][i % 4])
	return d


func f_mineral(roca: Color, veta: Color) -> Dictionary:
	var d := {}
	for x in range(-2, 3):
		for y in range(0, 4):
			for z in range(-2, 3):
				if absi(x) + absi(z) + y <= 4 and not (absi(x) == 2 and absi(z) == 2):
					var h := (x * 7 + y * 13 + z * 5) % 5
					d[Vector3i(x, y, z)] = veta if h == 0 else tono(roca, 0.08 if h == 1 else -0.08 * (h % 2))
	return d


func f_lingote(c: Color) -> Dictionary:
	var d := {}
	for x in range(-3, 4):
		for z in range(-1, 2):
			for y in range(0, 2):
				if y == 1 and (absi(x) == 3 or absi(z) == 1) and absi(x) + absi(z) > 3:
					continue
				d[Vector3i(x, y, z)] = tono(c, 0.25 if y == 1 else -0.05)
	return d


func f_esquirla(c: Color) -> Dictionary:
	var d := {}
	for y in range(0, 7):
		var r := 1 if y < 5 else 0
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				if absi(x) + absi(z) <= r:
					d[Vector3i(x + int(y / 3), y, z)] = tono(c, 0.3 if x < 0 else -0.1)
	return d


func f_estrella(c: Color) -> Dictionary:
	var d := {}
	for i in range(-3, 4):
		d[Vector3i(i, 0, 0)] = c
		d[Vector3i(0, i, 0)] = c
	for i in range(-1, 2):
		for j in range(-1, 2):
			d[Vector3i(i, j, 0)] = tono(c, 0.3)
	d[Vector3i(0, 0, 1)] = Color(1, 1, 1, 0.85)
	d[Vector3i(0, 0, -1)] = Color(1, 1, 1, 0.85)
	for k in d:
		var v: Color = d[k]
		d[k] = Color(v.r, v.g, v.b, 0.88)
	return d


func f_cuero(c: Color, escamas := false) -> Dictionary:
	var d := {}
	# un rollo de cuero: cilindro acostado con el extremo suelto
	for x in range(-3, 4):
		for y in range(-2, 3):
			for z in range(-2, 3):
				if y * y + z * z <= 5:
					var k := 0.0
					if escamas and (x + y + z) % 2 == 0: k = 0.18
					elif y * y + z * z >= 4: k = -0.12
					d[Vector3i(x, y + 2, z)] = tono(c, k)
	for x in range(-3, 4):
		for z in range(3, 6):
			d[Vector3i(x, 0, z)] = tono(c, 0.08 if not escamas or (x + z) % 2 else 0.25)
	# cordel
	for y in range(-2, 3):
		d[Vector3i(0, y + 2, 3 if y == 0 else 2)] = Color("6b3a1e")
	return d


func f_tela(c: Color, k_borde := -0.15) -> Dictionary:
	var d := {}
	# tela doblada en capas
	for capa in 3:
		for x in range(-3, 4):
			for z in range(-3, 4):
				if capa > 0 and (absi(x) == 3 or absi(z) == 3):
					continue
				var borde := absi(x) == 3 - capa or absi(z) == 3 - capa
				d[Vector3i(x, capa, z)] = tono(c, k_borde if borde else 0.05 * capa)
	return d


func f_ovillo(c: Color) -> Dictionary:
	var d := {}
	for x in range(-2, 3):
		for y in range(-2, 3):
			for z in range(-2, 3):
				if x * x + y * y + z * z <= 6:
					d[Vector3i(x, y + 2, z)] = tono(c, 0.15 if (x + y) % 2 == 0 else -0.08)
	for i in range(3, 6):
		d[Vector3i(i, 0, 1)] = c
	return d


func f_carrete(hilo: Color) -> Dictionary:
	var d := {}
	var madera := Color("9a6a3a")
	for x in range(-2, 3):
		for z in range(-2, 3):
			if x * x + z * z <= 5:
				d[Vector3i(x, 0, z)] = madera
				d[Vector3i(x, 5, z)] = madera
	for y in range(1, 5):
		for x in range(-1, 2):
			for z in range(-1, 2):
				d[Vector3i(x, y, z)] = tono(hilo, 0.2 if (y % 2) == 0 else -0.05)
	return d


func f_esencia(c: Color) -> Dictionary:
	# una llama de energía: orbe brillante con tres lenguas que suben
	var d := {}
	for x in range(-2, 3):
		for y in range(-2, 3):
			for z in range(-2, 3):
				if x * x + y * y + z * z <= 5:
					var cc := tono(c, 0.35 if y > 0 else 0.1)
					d[Vector3i(x, y, z)] = Color(cc.r, cc.g, cc.b, 0.8)
	for p in [[0, 3, 0], [0, 4, 0], [0, 5, 0], [-1, 3, 1], [-2, 4, 1], [1, 3, -1], [2, 4, -1], [2, 5, -1], [-1, 6, 0]]:
		var cc := tono(c, 0.5)
		d[Vector3i(p[0], p[1], p[2])] = Color(cc.r, cc.g, cc.b, 0.75)
	d[Vector3i(0, 0, 3)] = Color(1, 1, 1, 0.7)
	return d


func f_nucleo(c: Color) -> Dictionary:
	var d := {}
	for y in range(-3, 4):
		var r := 3 - absi(y)
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				if absi(x) + absi(z) <= r:
					var cc := tono(c, 0.35 if y > 0 and x <= 0 else (-0.1 if y < 0 else 0.1))
					d[Vector3i(x, y, z)] = Color(cc.r, cc.g, cc.b, 0.85)
	return d


func f_pocion(c: Color, nivel: int) -> Dictionary:
	# frasco redondo de vidrio con el líquido a la vista; más grande y con más adornos según el nivel
	var d := {}
	var vidrio := Color(0.82, 0.9, 0.96)
	var r := 2 if nivel <= 3 else 3
	var alto := 2 * r + 1
	for y in range(0, alto):
		var dy := y - r
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				if x * x + dy * dy + z * z > r * r + r:
					continue
				var col := tono(c, 0.0)
				if y > alto - 2:
					col = vidrio                           # aire arriba del líquido
				elif x == -r + 1 and z >= 0 and y > 0:
					col = tono(c, 0.45)                    # reflejo
				elif y == 0 or x * x + dy * dy + z * z >= r * r:
					col = tono(c, -0.15)
				d[Vector3i(x, y, z)] = col
	for y in range(alto, alto + 2):
		d[Vector3i(0, y, 0)] = vidrio
	d[Vector3i(0, alto + 2, 0)] = Color("f2c14e") if nivel >= 6 else Color("8a5a2b")
	if nivel >= 4:                                     # cinta dorada al cuello
		for p in [Vector3i(1, alto, 0), Vector3i(-1, alto, 0), Vector3i(0, alto, 1), Vector3i(0, alto, -1)]:
			d[p] = Color("f2c14e")
	if nivel >= 7:                                     # brillo mágico
		for k in d:
			var v: Color = d[k]
			if v != vidrio and k.y < alto - 1:
				d[k] = Color(v.r, v.g, v.b, 0.9)
	return d


func f_pergamino() -> Dictionary:
	var d := {}
	for x in range(-3, 4):
		for y in range(-3, 4):
			d[Vector3i(x, y, 0)] = Color("efe0b8") if (x + y) % 3 else Color("e3cf9e")
	for y in range(-4, 5):
		for z in [-1, 0, 1]:
			d[Vector3i(-4, y, z)] = Color("b8894e")
			d[Vector3i(4, y, z)] = Color("b8894e")
	d[Vector3i(0, 0, 1)] = Color("c0392b")
	d[Vector3i(1, 0, 1)] = Color("c0392b")
	d[Vector3i(0, -1, 1)] = Color("c0392b")
	for x in range(-2, 3):                            # líneas escritas
		d[Vector3i(x, 2, 1)] = Color("7a5a3a")
	return d


func f_pluma(c: Color) -> Dictionary:
	var d := {}
	for i in 10:
		d[Vector3i(0, i, 0)] = Color("f3ecdc")
		var ancho := 0 if i < 2 else (2 if i < 8 else 1)
		for a in range(1, ancho + 1):
			d[Vector3i(a, i + 1, 0)] = tono(c, -0.1 if a == ancho else 0.05)
			d[Vector3i(-a, i + 1, 0)] = tono(c, -0.2 if a == ancho else -0.02)
	return d


func f_cresta(c: Color) -> Dictionary:
	var d := {}
	for x in range(-3, 4):
		d[Vector3i(x, 0, 0)] = tono(c, -0.15)
		d[Vector3i(x, 1, 0)] = c
	for p in [-3, -1, 1, 3]:
		var h := 4 - absi(p) / 2
		for y in range(2, 2 + h):
			d[Vector3i(p, y, 0)] = tono(c, 0.12 if y % 2 else 0.0)
			if y < 1 + h:
				d[Vector3i(p + (1 if p < 3 else -1), y, 0)] = c
	return d


func f_tinta(c: Color) -> Dictionary:
	# gota de tinta grande
	var d := {}
	for y in range(0, 7):
		var r: int = [2, 3, 3, 2, 1, 1, 0][y]
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				if x * x + z * z <= r * r + 1:
					d[Vector3i(x, y, z)] = tono(c, 0.3 if x < 0 and y > 1 else -0.05)
	return d


func f_escama(c: Color) -> Dictionary:
	var d := {}
	for y in range(0, 7):
		var r: int = [1, 2, 3, 3, 3, 2, 1][y]
		for x in range(-r, r + 1):
			d[Vector3i(x, y, 0)] = tono(c, 0.25 if absi(x) < r - 1 and y > 1 else -0.1)
			if absi(x) < r and y > 0 and y < 6:
				d[Vector3i(x, y, 1)] = tono(c, 0.1)
	return d


func nodo(d: Dictionary, tam := 0.1) -> Node3D:
	var n := Node3D.new()
	n.add_child(malla_vox(d, tam))
	return n


func cosas(forja: Dictionary) -> void:
	for m in forja["materiales"]:
		var id := str(m["id"])
		var c := Color(str(m["color"]))
		var nombre := str(m["nombre"]).to_lower()
		var d := {}
		var giro := -0.6
		var inclina := 0.0
		match str(m["clase"]):
			"esencia":
				d = f_esencia(c)
			"nucleo":
				d = f_nucleo(c)
			_:
				if "pepita" in nombre:
					d = f_pepita(c)
				elif "mineral" in nombre:
					d = f_mineral(Color("8d867e"), tono(c, 0.1))
				elif "lingote" in nombre:
					d = f_lingote(c)
				elif "esquirla" in nombre:
					d = f_esquirla(c)
				elif "fragmento" in nombre:
					d = f_estrella(c)
				elif "piel" in nombre:
					d = f_cuero(Color("7d8f74"), true)
				elif "cuero" in nombre:
					d = f_cuero(Color("a8693c") if "suave" in nombre else Color("7a4a2a"))
				elif "lana" in nombre:
					d = f_ovillo(c)
				elif "hilo" in nombre or "fibra" in nombre:
					d = f_carrete(c)
				else:                                   # seda, tela
					d = f_tela(c if not "ceniza" in nombre else Color("5a5560"))
		await cosa(nodo(d), id, giro, inclina)
	for m in forja.get("materiales_montura", []):
		var id := str(m["id"])
		var c := Color(str(m["color"]))
		var d := {}
		if "pluma" in id: d = f_pluma(c)
		elif "cresta" in id: d = f_cresta(c)
		elif "tinta" in id: d = f_tinta(c)
		else: d = f_escama(c)
		await cosa(nodo(d), id, -0.35 if "pluma" in id or "cresta" in id or "escama" in id else -0.6, -0.45 if "pluma" in id else 0.0)
	for u in forja["usables"]:
		var id := str(u["id"])
		if id.begins_with("pocion_"):
			await cosa(nodo(f_pocion(Color(str(u["color"])), int(u.get("tramo", 1)))), id)
		elif id.begins_with("pergamino"):
			await cosa(nodo(f_pergamino()), id, -0.35)
	var bg = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/battleground.json"))
	for u in bg.get("usables", []):
		var n := int(str(u["id"]).right(1))
		await cosa(nodo(f_pocion(Color(str(u["color"])), [3, 5, 7][clampi(n - 1, 0, 2)])), str(u["id"]))
