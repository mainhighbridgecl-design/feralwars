extends "res://pruebas/estatua.gd"
## Graba, dentro del mundo del juego, la película de una criatura que todavía no está en el juego. El guion es un .json que escribe el
## <criatura>_video.py: escenas con su clip, su cámara, su hora y su letrero. El fuego, el humo y las chispas son partículas que nacen de las piezas Fx del modelo.
##   graba_godot.py video pruebas/pelicula_criatura.tscn salida.avi 1280x720 MUNDO=1 QUIEN=salamandra_lava LUGAR=3 MODELO=/x.glb RIVAL=/r.glb GUION=/guion.json [ESCENAS=0,3]
##   graba_godot.py fotos pruebas/pelicula_criatura.tscn 1280x720 ... FOTOS=/carpeta "CUADROS=escena@segundo,..."       (cuadros sueltos, para revisar antes de grabar)

const SHADER_P := """shader_type spatial;
render_mode unshaded, skip_vertex_transform, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable;
uniform float aviva = 1.0;          // de noche el juego baja los colores a la mitad: el fuego se manda más encendido para que no salga pálido
varying flat vec2 celda;
varying flat float tapa;
void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	vec2 q = VERTEX.xy * vec2(1.0 + INSTANCE_CUSTOM.y, 1.0);
	float a = INSTANCE_CUSTOM.x;
	q = vec2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a));
	vec4 c = VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	VERTEX = c.xyz + vec3(q * s, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
	celda = vec2(mod(INSTANCE_CUSTOM.z, 4.0), floor(INSTANCE_CUSTOM.z / 4.0));
	tapa = INSTANCE_CUSTOM.w;
}
void fragment() {
	// medido: lo que sale de acá llega tal cual a la pantalla, así que los colores van como se ven y ya pesados por su transparencia
	float m = texture(atlas, (UV + celda) / 4.0).r;
	if (tapa > 1.5) {          // fuego: COLOR = (calor, cuánto se ha deshilachado, fuerza, cuánto se ve)
		float q = smoothstep(COLOR.g, COLOR.g + 0.46, m);
		float h = q * COLOR.r;
		vec3 c = mix(vec3(0.56, 0.05, 0.03), vec3(1.0, 0.33, 0.03), smoothstep(0.04, 0.40, h));
		c = mix(c, vec3(1.0, 0.70, 0.16), smoothstep(0.36, 0.78, h));
		c = mix(c, vec3(1.0, 0.96, 0.74), smoothstep(0.80, 1.22, h));
		c = clamp(mix(vec3(dot(c, vec3(0.3333))), c, aviva), 0.0, 1.0);
		float a = q * COLOR.a;
		ALBEDO = c * a * COLOR.b;
		ALPHA = a * (tapa - 2.0);
	} else {
		m *= COLOR.a;
		ALBEDO = COLOR.rgb * m;
		ALPHA = m * tapa;
	}
}
"""
const MAX := 4200
const SIN_SOMBRA := ["Fx", "Fuego", "Mecha", "LlamaAro", "FoLuz", "FoAla", "Luz"]


class Pizca:
	var p: Vector3
	var v: Vector3
	var t := 0.0
	var vida := 1.0
	var s0 := 0.1
	var s1 := 0.1
	var col := Color.WHITE
	var ramp := 0                 # 0 color fijo que se apaga, 1 fuego, 2 brasa, 3 humo (entra y sale suave)
	var giro := 0.0
	var vgiro := 0.0
	var g := 0.0
	var freno := 0.0
	var celda := 0.0
	var tapa := 0.0
	var estira := 0.0
	var turb := 0.0
	var fuerza := 1.0


var guion := {}
var rivales: Array[Node3D] = []
var relojes: Array[AnimationPlayer] = []
var sin_clip := {}
var reposos: Array[Dictionary] = []
var fx := {}                          # nombre de la pieza -> nodo (las de ella)
var carteles: Array[Node3D] = []      # palabras y señales: miran siempre a la cámara
var pizcas: Array[Pizca] = []
var azar := RandomNumberGenerator.new()
var malla := MultiMesh.new()
var antes := {}                       # lo que se veía el cuadro pasado: tamaño y lugar de cada Fx
var luces: Array[OmniLight3D] = []
var destellos := []                   # [lugar, color, fuerza, segundos que quedan]
var ciclo: Node = null
var velo := ColorRect.new()
var letra := TextureRect.new()
var titulo := TextureRect.new()
var escena := {}
var sol_base := 1.0
var reloj := 0.0
var claridad := 1.0                   # cuánta luz hay: el humo no brilla de noche


func _ready() -> void:
	azar.seed = 5
	guion = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("GUION")))
	quien = OS.get_environment("QUIEN")
	_luz()
	for n in get_children(): if n.get("_fase_fija") != null: ciclo = n
	_mundo_real()
	if OS.get_environment("ALTURAS") != "":          # alturas del terreno x0/x1/z0/z1 desde el punto del campamento
		var q := OS.get_environment("ALTURAS").split("/")
		for z in range(int(q[2]), int(q[3]) + 1):
			var fila := ""
			for x in range(int(q[0]), int(q[1]) + 1): fila += "%5.1f" % arena.superficie(arena.celda_de(centro + Vector3(x, 0, z)))
			print("%4d|" % z, fila)
		get_tree().quit()
		return
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.make_current()
	add_child(capa)
	for q: Control in [letra, titulo, velo]: capa.add_child(q)
	capa.scale = Vector2.ONE * get_viewport().get_visible_rect().size.x / 1280.0          # se dibuja como si la pantalla fuera de 1280x720
	velo.size = Vector2(1280, 720)
	velo.color = Color(0.03, 0.02, 0.05, 0.0)
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.vida = 100000000.0
	actor.mundo = arena
	estatua = _modelo(OS.get_environment("MODELO"))
	arena.add_child(estatua)
	_prepara(estatua)
	for i in int(guion.get("rivales", 0)):
		var r := _modelo(OS.get_environment("RIVAL"))
		arena.add_child(r)
		_prepara(r)
		rivales.append(r)
	for x: Node3D in estatua.find_children("*", "Node3D", true, false):
		if str(x.name).begins_with("Fx"): fx[str(x.name)] = x
	for n in guion.get("carteles", []): if fx.has(n): carteles.append(fx[n])
	_polvos()
	for i in 8:
		var l := OmniLight3D.new()
		l.shadow_enabled = false
		l.light_energy = 0.0
		l.omni_attenuation = 1.4
		add_child(l)
		luces.append(l)
	if OS.get_environment("CUADROS") != "":
		await _cuadros(OS.get_environment("FOTOS"), OS.get_environment("CUADROS"))
	else:
		var cuales := OS.get_environment("ESCENAS")
		for i in guion.escenas.size():
			if cuales == "" or str(i) in cuales.split(","): await _escena(guion.escenas[i])
	get_tree().quit()


## El mismo mundo del juego, pero sin matas ni rocas donde se filma: «despeja» = [x0, x1, z0, z1] desde el punto del campamento.
func _mundo_real() -> void:
	arena = load("res://juego3d/mundo/mundo_zonas.gd").new()
	add_child(arena)
	var k := maxi(1, int(OS.get_environment("LUGAR")))
	var puntos := []
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]: puntos += JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos
	for p in puntos:
		if p.tipo == quien:
			centro = Vector3(p.x, 0, p.z)
			k -= 1
			if k == 0: break
	var d: Array = guion.get("despeja", [])
	if d.size() == 4:
		for x in range(floori((centro.x + d[0]) / 3.0), ceili((centro.x + d[1]) / 3.0) + 1):
			for z in range(floori((centro.z + d[2]) / 3.0), ceili((centro.z + d[3]) / 3.0) + 1): arena._distribucion.reservas[Vector2i(x, z)] = true
	arena.preparar(arena.celda_de(centro))
	while not arena._pendientes.is_empty(): arena._armar_trozo(arena._pendientes.pop_front())
	arena.set_process(false)
	centro = _piso(centro)


func _prepara(n: Node3D) -> void:
	var rep := {}
	for x: Node3D in n.find_children("*", "Node3D", true, false):
		rep[x] = x.transform
		for q in SIN_SOMBRA: if str(x.name).begins_with(q):
			for m: MeshInstance3D in ([x] if x is MeshInstance3D else []) + x.find_children("*", "MeshInstance3D", true, false): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if x is MeshInstance3D:
			for i in x.mesh.get_surface_count():          # las sombras de aviso son transparentes
				var o := x.mesh.surface_get_material(i) as StandardMaterial3D
				if o and o.albedo_color.a < 0.99:
					o.vertex_color_use_as_albedo = false
					o.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
					o.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					x.set_surface_override_material(i, o)
	reposos.append(rep)
	for ap: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false): relojes.append(ap)


func _polvos() -> void:
	var im := Image.load_from_file(guion.atlas)
	im.generate_mipmaps()
	var sh := Shader.new()
	sh.code = SHADER_P
	var mt := ShaderMaterial.new()
	mt.shader = sh
	mt.set_shader_parameter("atlas", ImageTexture.create_from_image(im))
	mt.render_priority = 10
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	q.material = mt
	malla.transform_format = MultiMesh.TRANSFORM_3D
	malla.use_colors = true
	malla.use_custom_data = true
	malla.mesh = q
	malla.instance_count = MAX
	malla.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = malla
	mi.custom_aabb = AABB(Vector3(-500, -500, -500), Vector3(1000, 1000, 1000))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


# ------------------------------------------------------------------ partículas
func _pizca(p: Vector3, v: Vector3, vida: float, s0: float, s1: float, celda: float, tapa: float, ramp := 0, col := Color.WHITE) -> Pizca:
	var q := Pizca.new()
	q.p = p
	q.v = v
	q.vida = vida
	q.s0 = s0
	q.s1 = s1
	q.celda = celda
	q.tapa = tapa
	q.ramp = ramp
	q.col = col
	q.giro = azar.randf() * TAU
	if pizcas.size() < MAX - 400: pizcas.append(q)
	return q


func _al() -> Vector3:
	return Vector3(azar.randfn(), azar.randfn(), azar.randfn()).normalized()


func _llamarada(p: Vector3, s: float, v: Vector3, n: int, sube := 1.0) -> void:
	for i in n:
		var q := _pizca(p + _al() * s * 0.8 * azar.randf(), v * azar.randf_range(0.5, 1.0) + _al() * 0.35 + Vector3.UP * sube * azar.randf_range(0.4, 1.2), azar.randf_range(0.24, 0.46), s * azar.randf_range(0.65, 1.0), s * azar.randf_range(1.5, 2.3), 4 + azar.randi() % 4, 2.72, 1)
		q.vgiro = azar.randf_range(-3, 3)
		q.freno = 1.5
		q.fuerza = 0.80


## La estela de algo que arde y vuela: tan seguida que se lee como una sola cinta, que se afina y se enfría hacia atrás.
func _estela(a: Vector3, p: Vector3, r: float, vida: float, dt: float, fuerza := 0.70) -> void:
	var n := mini(40, maxi(1, ceili(a.distance_to(p) / (r * 0.55))))
	for i in n:
		var u := (i + azar.randf()) / n
		var q := _pizca(a.lerp(p, u) + _al() * r * 0.22, Vector3.UP * azar.randf_range(0.15, 0.55) + _al() * 0.10, vida * azar.randf_range(0.75, 1.15), r * azar.randf_range(1.15, 1.55), r * azar.randf_range(0.45, 0.80), 4 + azar.randi() % 4, 2.70, 1)
		q.t = (1.0 - u) * dt
		q.vgiro = azar.randf_range(-4, 4)
		q.turb = 0.5
		q.fuerza = fuerza


## Una lengua de fuego: nace ancha abajo, sube derecha y se afina.
func _lengua(p: Vector3, s: float, n: int) -> void:
	for i in n:
		var a := azar.randf() * TAU
		var r := 0.050 * s * sqrt(azar.randf())
		var q := _pizca(p + Vector3(cos(a) * r, 0.03 * s, sin(a) * r), Vector3(-cos(a) * r * 1.6, azar.randf_range(0.60, 1.45) * sqrt(s), -sin(a) * r * 1.6), azar.randf_range(0.24, 0.48), 0.066 * s * azar.randf_range(0.8, 1.25), 0.030 * s, 13 + azar.randi() % 3, 2.62, 1)
		q.estira = 0.85 / maxf(0.6, sqrt(s))
		q.turb = 0.9
		q.fuerza = 0.62


func _brasas(p: Vector3, r: float, n: int, v := 0.8, d := Vector3.UP) -> void:
	for i in n:
		var q := _pizca(p + _al() * r * azar.randf(), d * v * azar.randf_range(0.5, 1.3) + _al() * v * 0.6, azar.randf_range(0.45, 1.1), azar.randf_range(0.012, 0.024), 0.006, 2, 0.25, 2)
		q.g = 0.5
		q.freno = 0.9
		q.turb = 1.6


func _chispazo(p: Vector3, col: Color, n: int, v: float, tam := 1.0) -> void:
	for i in n:
		var q := _pizca(p, _al() * v * azar.randf_range(0.35, 1.0) + Vector3.UP * v * 0.18, azar.randf_range(0.28, 0.62), 0.030 * tam * azar.randf_range(0.7, 1.3), 0.010 * tam, 3, 0.35, 0, col.lerp(Color(1, 0.92, 0.7), azar.randf_range(0.1, 0.7)))
		q.g = -5.0
		q.freno = 1.8
		q.estira = 0.55


func _humareda(p: Vector3, s: float, v: Vector3, n: int, a := 0.21, tono := Color(0.74, 0.72, 0.74)) -> void:
	for i in n:
		var c := tono * lerpf(claridad, 1.0, 0.45)          # de noche, un humo oscuro parece mancha en el piso
		c.a = a * azar.randf_range(0.7, 1.1) * (1.0 if claridad > 0.6 else 0.6)
		var q := _pizca(p + _al() * s * 0.4 * azar.randf(), v * azar.randf_range(0.5, 1.1) + _al() * 0.18, azar.randf_range(0.55, 1.05), s * azar.randf_range(0.6, 0.9), s * azar.randf_range(1.5, 2.3), 8 + azar.randi() % 4, 1.0, 3, c)
		q.vgiro = azar.randf_range(-1.2, 1.2)
		q.freno = 2.0
		q.g = 0.25


func _anillo_polvo(p: Vector3, r: float, n: int, v: float) -> void:
	for i in n:
		var a := TAU * (i + azar.randf()) / n
		var d := Vector3(cos(a), 0.10, sin(a))
		_humareda(p + d * r, 0.13, d * v, 1, 0.22, Color(0.72, 0.62, 0.48))


## Todo lo que suelta partículas, leído de las piezas que se están viendo en este cuadro.
func _nace(dt: float) -> void:
	var base := estatua.global_transform
	var col_est: Dictionary = guion.get("colores", {})
	var luz_f := Vector3.ZERO
	var luz_n := 0.0
	for n: String in fx:
		var x: Node3D = fx[n]
		var s := x.global_basis.get_scale().x
		var p := x.global_position
		var ve := s > 0.03
		var a: Array = antes.get(n, [0.0, p])
		var nuevo: bool = ve and a[0] <= 0.03
		var v: Vector3 = (p - a[1]) / maxf(dt, 0.001) if ve and a[0] > 0.03 and p.distance_to(a[1]) < 0.42 else Vector3.ZERO          # si saltó de un lado a otro es que volvió a empezar
		antes[n] = [s if ve else 0.0, p]
		var oculto := n.begins_with("FxSoplo") or n.begins_with("FxHumo") or n.begins_with("FxFuego")
		x.visible = ve and not oculto
		if not ve: continue
		if n.begins_with("FxSoplo"):
			_llamarada(p, 0.085 * s * (1.25 if s < 3.0 else 0.85), v * 0.55, 3 if s < 3.0 else 5, 1.0 if s < 3.0 else 2.2)
			if azar.randf() < 0.16 and claridad > 0.6: _humareda(p + Vector3.UP * 0.12 * s, 0.09 * s, v * 0.35 + Vector3.UP * 0.7, 1, 0.10, Color(0.36, 0.32, 0.34))
			if azar.randf() < 0.45: _brasas(p, 0.08 * s, 1, 1.6, v.normalized() if v.length() > 0.5 else Vector3.UP)
			luz_f += p * s
			luz_n += s
		elif n.begins_with("FxFuego"):
			var q := p + Vector3.UP * 0.05 * s
			_lengua(q, s, 3)
			if azar.randf() < 0.22: _brasas(q, 0.08 * s, 1, 0.8)
			luz_f += q * s * 0.5
			luz_n += s * 0.5
		elif n.begins_with("FxHumo"):
			if nuevo: _humareda(p, 0.11 * s + 0.05, v * 0.3 + Vector3.UP * 0.25, 4)
			elif azar.randf() < 0.55: _humareda(p, 0.10 * s, v * 0.4, 1, 0.16)
		elif nuevo and (n.begins_with("FxEstV") or n.begins_with("FxGolpe")):
			var c := Color.html(col_est.get(n, "#ffc04a"))
			_chispazo(p, c, 34, 4.2, 1.1)
			for i in 2:
				var h := _pizca(p, Vector3.ZERO, 0.20 + 0.08 * i, 0.35 + 0.30 * i, 0.75 + 0.5 * i, 0 if i else 1, 0.0, 0, c.lerp(Color.WHITE, 0.45) * (0.9 - 0.45 * i))
				h.giro = azar.randf()
			destellos.append([p, c, 3.2, 0.26, 0.26])
		elif nuevo and n.begins_with("FxOnda"):
			_anillo_polvo(p + Vector3.UP * 0.05, 0.25, 16, 2.4)
		elif nuevo and n == "FxDestello":
			_chispazo(p, Color(0.8, 1.0, 0.5), 60, 6.0, 1.2)
			destellos.append([p, Color(0.95, 1.0, 0.75), 9.0, 0.55, 0.55])
		elif n == "FxDestello":
			_halo(p, 1.3 * s, Color(1.0, 1.0, 0.86) * 0.9, 0)
	# las bolas dejan una estela de fuego; todo lo que arde lleva su halo
	var i := 0
	for n in ["Bola0", "Bola1", "Bola2", "Bola3", "Bola4"]:
		var x := estatua.find_child(n, true, false) as Node3D
		i += 1
		if x == null or x.global_basis.get_scale().x < 0.05: antes.erase(n); continue
		var p := x.global_position
		var fu := estatua.find_child("Fuego%d" % (i - 1), true, false) as Node3D
		var arde: float = clampf(fu.global_basis.get_scale().x / maxf(0.01, x.global_basis.get_scale().x), 0.0, 1.0) if fu else 1.0
		var a: Vector3 = antes.get(n, p)
		var v := (p - a) / maxf(dt, 0.001)
		antes[n] = p
		if v.length() > 16.0 or arde < 0.2: continue
		var k := x.global_basis.get_scale().x
		_halo(p + Vector3.UP * 0.05, 0.20 * k * arde, Color(1.0, 0.42, 0.10) * 0.42, 0)
		if v.length() > 0.7: _estela(a + Vector3.UP * 0.02, p + Vector3.UP * 0.02, 0.076 * k * arde * float(escena.get("grueso", 1.0)), clampf(1.05 / v.length(), 0.16, 0.36) * float(escena.get("estela", 1.0)), dt)
		if azar.randf() < 0.18 * arde: _brasas(p, 0.05, 1, 0.5)
		if p.y < base.origin.y + 6.0:
			luz_f += p * 0.12
			luz_n += 0.12
	for n in ["Clava0", "Clava1", "Clava2", "Aro0", "Aro1", "Aro2", "Bombin"]:
		var x := estatua.find_child(n, true, false) as Node3D
		if x == null or x.global_basis.get_scale().x < 0.3: antes.erase(n); continue
		var c := x.global_transform * _centro_de(x)
		var a: Vector3 = antes.get(n, c)
		antes[n] = c
		var v := (c - a) / maxf(dt, 0.001)
		if v.length() < 3.2 or v.length() > 22.0: continue
		if n == "Bombin":          # el sombrero no arde: deja brillitos
			for j in 2: _halo(a.lerp(c, azar.randf()) + _al() * 0.10, azar.randf_range(0.03, 0.07), Color(1.0, 0.86, 0.42) * 0.9, 1)
		else: _estela(a, c, 0.050 * x.global_basis.get_scale().x * float(escena.get("grueso", 1.0)), clampf(1.1 / v.length(), 0.12, 0.26) * float(escena.get("estela", 1.0)), dt, 0.50 if not escena.has("grueso") else 0.80)
	var fo := estatua.find_child("FoLuz", true, false) as Node3D
	if fo:
		var s := fo.global_basis.get_scale().x
		luces[7].position = fo.global_position
		luces[7].light_color = Color(0.62, 1.0, 0.25)
		luces[7].omni_range = 2.2
		luces[7].light_energy = 0.55 * clampf((s - 0.5) * 1.6, 0.0, 1.6) * (2.0 - claridad)
		if s > 0.60: _halo(fo.global_position, 0.17 * s, Color(0.62, 1.0, 0.20) * 0.45 * clampf((s - 0.55) * 2.2, 0.0, 1.6), 0)
	luces[6].light_energy = 0.0
	for q in [["LuzV", Color(0.15, 1.0, 0.45)], ["LuzA", Color(1.0, 0.72, 0.10)], ["LuzR", Color(1.0, 0.16, 0.10)]]:
		var x := estatua.find_child(q[0], true, false) as Node3D
		if x and x.global_basis.get_scale().x > 0.3:
			_halo(x.global_position + cam.global_basis.z * 0.10, 0.26 if claridad > 0.6 else 0.42, q[1] * 0.42, 0)
			luces[6].position = x.global_position + cam.global_basis.z * 0.25
			luces[6].light_color = q[1]
			luces[6].omni_range = 4.0
			luces[6].light_energy = 0.18 if claridad > 0.6 else 2.4
	var ll: Array = escena.get("lluvia", [])
	if ll.size() == 2:
		var k := smoothstep(ll[0], ll[0] + 0.4, reloj) * (1.0 - smoothstep(ll[1] - 0.5, ll[1], reloj))
		sol.light_energy = sol_base * (1.0 - 0.55 * k)          # se nubla
		for j in int(46.0 * k):
			var p := base.origin + Vector3(azar.randf_range(-5, 5), azar.randf_range(4.2, 5.0), azar.randf_range(-5, 5))
			if Vector2(p.x - cam.global_position.x, p.z - cam.global_position.z).length() < 2.4: continue          # pegada al lente se ve como un tubo
			var q := _pizca(p, Vector3(0.5, -10.0, 0.2), 0.48, 0.021, 0.021, 3, 0.55, 0, Color(0.70, 0.86, 1.0))
			q.estira = 1.1
			q.col.a = 0.9
		for j in int(14.0 * k):
			var p := base.origin + Vector3(azar.randf_range(-4, 4), 0.03, azar.randf_range(-4, 4))
			for z in 3:
				var q := _pizca(p, Vector3(azar.randf_range(-0.7, 0.7), azar.randf_range(0.7, 1.4), azar.randf_range(-0.7, 0.7)), 0.22, 0.014, 0.008, 2, 0.4, 0, Color(0.6, 0.8, 1.0) * 0.7)
				q.g = -7.0
	# luces de verdad
	luces[0].position = luz_f / luz_n + Vector3.UP * 0.2 if luz_n > 0.3 else base.origin + Vector3.UP * 2
	luces[0].light_color = Color(1.0, 0.55, 0.22)
	luces[0].omni_range = 5.5
	luces[0].light_energy = lerpf(luces[0].light_energy, minf(3.4, 0.30 * luz_n) * (1.0 + 0.12 * azar.randfn()), 0.5)
	for k in range(1, 6):
		var l := luces[k]
		if k - 1 < destellos.size():
			var d: Array = destellos[k - 1]
			l.position = d[0]
			l.light_color = d[1]
			l.omni_range = 5.0
			l.light_energy = d[2] * pow(d[3] / d[4], 1.5)
		else: l.light_energy = 0.0


var centros := {}
func _centro_de(x: Node3D) -> Vector3:
	if not centros.has(x):
		var m: MeshInstance3D = x as MeshInstance3D if x is MeshInstance3D else null
		centros[x] = m.mesh.get_aabb().get_center() if m and m.mesh else Vector3.ZERO
	return centros[x]


var halos: Array[Pizca] = []
func _halo(p: Vector3, s: float, c: Color, celda: float) -> void:
	var q := Pizca.new()
	q.p = p
	q.s0 = s
	q.s1 = s
	q.col = c
	q.col.a = 1.0
	q.celda = celda
	halos.append(q)


func _corre(dt: float) -> void:
	var quedan: Array[Pizca] = []
	var n := 0
	var der := cam.global_basis.x
	var arr := cam.global_basis.y
	for q in halos:
		malla.set_instance_transform(n, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * q.s0), q.p))
		malla.set_instance_color(n, q.col)
		malla.set_instance_custom_data(n, Color(q.giro, 0, q.celda, q.tapa))
		n += 1
	halos.clear()
	for q in pizcas:
		q.t += dt
		if q.t >= q.vida: continue
		q.v += Vector3.UP * q.g * dt + (Vector3(azar.randfn(), azar.randfn(), azar.randfn()) * q.turb * dt * 3.0 if q.turb > 0.0 else Vector3.ZERO)
		q.v *= exp(-q.freno * dt)
		q.p += q.v * dt
		q.giro += q.vgiro * dt
		quedan.append(q)
		if n >= MAX: continue
		var u := q.t / q.vida
		var s := lerpf(q.s0, q.s1, sqrt(u))
		var c := q.col
		var es := 0.0
		var g := q.giro
		match q.ramp:
			1: c = Color(0.98 * pow(1.0 - u, 0.85) + 0.15, 0.02 + 0.66 * u * u, 1.0, q.fuerza * smoothstep(0.0, 0.10, u + 0.03) * (1.0 - smoothstep(0.72, 1.0, u)))
			2: c = Color(1.0, 0.62 - 0.35 * u, 0.22 - 0.16 * u, 1.0 - u * u)
			3: c.a *= smoothstep(0.0, 0.16, u) * pow(1.0 - u, 1.2) * smoothstep(1.2, 4.0, q.p.distance_to(cam.global_position))          # que no tape el lente
			_: c.a *= 1.0 - u * u
		if q.estira > 0.0:
			var w := Vector2(q.v.dot(der), q.v.dot(arr))
			g = w.angle()
			es = q.estira * w.length()
		malla.set_instance_transform(n, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * maxf(0.001, s)), q.p))
		malla.set_instance_color(n, c)
		malla.set_instance_custom_data(n, Color(g, es, q.celda, q.tapa))
		n += 1
	pizcas = quedan
	malla.visible_instance_count = n
	var d2 := []
	for d in destellos:
		d[3] -= dt
		if d[3] > 0.0: d2.append(d)
	destellos = d2


# ------------------------------------------------------------------ escenas
func _clave(K: Array, t: float) -> Array:
	if t <= K[0][0]: return K[0].slice(1)
	for i in K.size() - 1:
		if t < K[i + 1][0]:
			var u: float = (t - K[i][0]) / (K[i + 1][0] - K[i][0])
			if K[i + 1].size() > 9 and K[i + 1][9] == 1: return K[i].slice(1)          # corte seco
			u = u * u * (3.0 - 2.0 * u)
			var o := []
			for j in range(1, 9): o.append(lerpf(K[i][j], K[i + 1][j], u))
			return o
	return K[-1].slice(1)


func _arma(e: Dictionary) -> void:
	escena = e
	pizcas.clear()
	destellos.clear()
	antes.clear()
	if ciclo and e.has("hora") and absf(ciclo._fase_fija - float(e.hora)) > 0.0001:
		ciclo._fase_fija = float(e.hora)
		for i in 40: ciclo._actualizar()
	else: sol.light_energy = sol_base
	sol_base = sol.light_energy
	claridad = float(e.get("claridad", 1.0))
	((malla.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("aviva", 1.0 if claridad > 0.6 else 1.7)
	var lu: Array = e.get("lugar", [0, 0, 0])
	estatua.global_position = _piso(centro + Vector3(lu[0], 0, lu[1]))
	estatua.rotation.y = deg_to_rad(lu[2])
	for r in rivales: r.global_transform = estatua.global_transform
	for i in relojes.size():
		var ap := relojes[i]
		ap.stop()
		for x: Node3D in reposos[i]: x.transform = reposos[i][x]
		var c: String = e.clip if i < 2 else "%s__%d" % [e.clip, i]
		var hay := ap.has_animation(c)
		if i > 0: rivales[i - 1].visible = hay
		sin_clip[i] = not hay
		if hay:
			ap.play(c)
			ap.pause()
	var g = e.get("gato")
	if g:
		var p := estatua.global_transform * Vector3(g[0], 0, g[1])
		actor.colocar(_piso(p))
		actor._angulo = deg_to_rad(g[2]) + estatua.rotation.y
		actor.modelo.rotation.y = actor._angulo
	actor.visible = g != null
	if not g: actor.colocar(_piso(centro + Vector3(-40, 0, 0)))
	for q in [[letra, "rotulo"], [titulo, "titulo"]]:
		var im: Image = Image.load_from_file(e[q[1]]) if e.get(q[1], "") != "" else null
		q[0].texture = ImageTexture.create_from_image(im) if im else null
		q[0].stretch_mode = TextureRect.STRETCH_KEEP
		q[0].size = im.get_size() if im else Vector2.ZERO
	letra.position = Vector2(26, 720 - 26 - (letra.texture.get_height() if letra.texture else 0))
	titulo.position = Vector2(34, 610 if e.get("titulo_abajo", false) else 26)


func _cuadro(e: Dictionary, t: float, dt: float) -> void:
	reloj = t
	var vel: float = e.get("vel", 1.0)
	var tc: float = float(e.t0) + t * vel
	var largo: float = e.dura
	if e.get("avanza", 0.0) != 0.0:
		var lu: Array = e.lugar
		var d := Vector3(sin(deg_to_rad(lu[2])), 0, cos(deg_to_rad(lu[2]))) * (float(e.avanza) * (t - largo * 0.5))
		estatua.global_position = _piso(centro + Vector3(lu[0], 0, lu[1])) + d
	for i in relojes.size():
		var ap := relojes[i]
		if sin_clip.get(i, true): continue
		var a := ap.get_animation(ap.assigned_animation)
		ap.seek(fposmod(tc, a.length) if e.get("bucle", false) else minf(tc, a.length), true)
	var k := _clave(e.cam, t)
	cam.fov = k[6]
	var foco := estatua.global_transform * Vector3(k[3], k[4], k[5])
	for s in e.get("tiembla", []):
		var u: float = t - s[0]
		if u >= 0.0 and u < 0.6: foco += (cam.global_basis.x * sin(u * 71.0) + cam.global_basis.y * cos(u * 83.0)) * s[1] * exp(-7.0 * u)
	_mirar(foco, deg_to_rad(k[0]) + estatua.rotation.y, deg_to_rad(k[1]), k[2])
	# palabras y señales, de frente a la cámara
	for x in carteles:
		var s := x.global_basis.get_scale()
		if s.x < 0.03: continue
		var gz := x.basis.get_euler(EULER_ORDER_ZYX).z if x.basis.determinant() != 0 else 0.0
		x.global_basis = (cam.global_basis.orthonormalized() * Basis(Vector3(0, 0, 1), gz)).scaled_local(s)
	_nace(dt)
	_corre(dt)
	letra.modulate.a = smoothstep(0.0, 0.25, t) * (1.0 - smoothstep(largo - 0.22, largo - 0.02, t))
	titulo.modulate.a = (smoothstep(0.15, 0.55, t) if e.has("abre") else 1.0) * (1.0 - smoothstep(minf(largo, 3.4) - 0.5, minf(largo, 3.4), t))
	velo.color.a = maxf(1.0 - smoothstep(0.0, maxf(0.001, e.get("abre", 0.0)), t), smoothstep(largo - e.get("cierra", 0.0), largo - 0.03, t) if e.get("cierra", 0.0) > 0.0 else 0.0) if t < e.get("abre", 0.0) or e.get("cierra", 0.0) > 0.0 else 0.0


func _escena(e: Dictionary) -> void:
	_arma(e)
	var n := int(round(float(e.dura) * 30.0))
	for i in 10: _precalienta(e, (i - 10) / 30.0)
	for i in n:
		await get_tree().process_frame
		_cuadro(e, i / 30.0, 1.0 / 30.0)


## Unos cuadros antes de que parta, para que las bolas ya traigan su estela.
func _precalienta(e: Dictionary, t: float) -> void:
	var ap: AnimationPlayer = relojes[0] if relojes.size() > 0 else null
	if e.get("bucle", false) or ap == null or not ap.has_animation("Guardia_loop"):
		_cuadro(e, t if e.get("bucle", false) else 0.0, 1.0 / 30.0)
		return
	ap.play("Guardia_loop")          # todos los clips parten en el mismo punto de la guardia: lo de antes es la guardia
	ap.pause()
	ap.seek(fposmod(t, ap.get_animation("Guardia_loop").length), true)
	_nace(1.0 / 30.0)
	_corre(1.0 / 30.0)
	ap.play(e.clip)
	ap.pause()


func _cuadros(carpeta: String, cuales: String) -> void:
	RenderingServer.render_loop_enabled = false
	var n := 0
	var ult := -1
	for q in cuales.split(",", false):
		var i := int(q.get_slice("@", 0))
		var t := float(q.get_slice("@", 1))
		_arma(guion.escenas[i])
		for j in 14:
			_cuadro(guion.escenas[i], maxf(0.0, t - (13 - j) / 30.0), 1.0 / 30.0)
			if j % 4 == 0 or i != ult: await get_tree().process_frame
		ult = i
		_cuadro(guion.escenas[i], t, 0.0001)
		await _sacar("%s/f_%03d.png" % [carpeta, n])
		n += 1
