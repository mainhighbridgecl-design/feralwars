extends RefCounted
## Las quince habilidades del Golden Retriever chamán cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd): las mismas medidas y los mismos tiempos que
## las de recetas_perros.gd, dibujadas con luz, agua y piezas de caras planas en vez de cubitos. Las llama Recetas.dibujar, en la pantalla de cada uno.
##
## Todo sale de él: el tótem es su bastón en grande, el espíritu que aúlla tiene su misma cabeza, el roble que cae es una pata de perro hecha de madera, y las piedras del
## círculo llevan su huella, una hoja, una gota y el sol. Las piezas (arte3d/vivos/perro_golden_retriever/efectos.glb) las hace herramientas/golden_retriever_efectos.py.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")      # el polvo, las grietas y las cuentas de siempre
const ESPIRITU := preload("res://juego3d/materiales/espiritu.gdshader")
const PERSONAJE := preload("res://juego3d/materiales/personaje.gdshader")
const PIEZAS := "res://arte3d/vivos/perro_golden_retriever/efectos.glb"

const VERDE := Color(0.50, 1.0, 0.42)
const VERDE_SUAVE := Color(0.50, 1.0, 0.42, 0.55)
const RIO := Color(0.42, 0.80, 1.0)
const ORO := Color(1.0, 0.80, 0.36)
const SAVIA := [[0.0, Color(0.85, 1.0, 0.55, 0.0)], [0.2, Color(0.70, 1.0, 0.42, 0.95)], [1.0, Color(0.15, 0.70, 0.20, 0.0)]]
const ESPUMA := [[0.0, Color(0.92, 0.98, 1.0, 0.0)], [0.10, Color(0.92, 0.98, 1.0, 0.85)], [1.0, Color(0.70, 0.90, 1.0, 0.0)]]

static var _mallas := {}
static var _mate: ShaderMaterial = null


static func tiene(id: String) -> bool:
	return id.begins_with("golden_retriever__") and id.get_slice("__", 1) in ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu",
			"espiritu_del_rio", "lluvia_sanadora", "ola", "torrente", "tormenta_del_espiritu", "raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"]


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ piezas

static func malla(nombre: String) -> Mesh:
	if _mallas.is_empty():
		var g: Node = (load(PIEZAS) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			_mallas[String(mi.name)] = mi.mesh
		g.free()
	return _mallas.get(nombre)


static func mate() -> ShaderMaterial:
	if _mate == null:
		_mate = ShaderMaterial.new()
		_mate.shader = PERSONAJE
	return _mate


static func pieza(nombre: String, mat: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = malla(nombre)
	mi.material_override = mat if mat != null else mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Un ser de luz: se deja ver a través.
static func luz_de(tinte: Color, borde: Color) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = ESPIRITU
	m.set_shader_parameter("tinte", tinte)
	m.set_shader_parameter("borde", borde)
	return m


## Kit.animado, pero escondido hasta que le toca su primer paso: si no, en el cuadro en que nace se ve la pieza entera y quieta en el suelo.
static func anima(padre: Node, pos: Vector3, dur: float) -> Kit.Animado:
	var a := Kit.animado(padre, pos, dur)
	if a.is_inside_tree():
		a.visible = false
		a.get_tree().process_frame.connect(a.show, CONNECT_ONE_SHOT)
	return a


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borra a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable, mat: Material = null) -> Kit.Animado:
	var a := anima(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat if mat != null else mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-9, -2, -9), Vector3(18, 12, 18))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


# ------------------------------------------------------------------ ayudas

static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	Leon._tras(ctx, t, f)


static func _en_suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Vector3(p.x, ctx["lanzador"]._suelo(p, p.y), p.z)


## Cuánto lleva crecido algo que brota: se pasa un poco y vuelve, y al final se hunde.
static func _brota(t: float, dur: float, sale := 0.30, seva := 0.35) -> float:
	if t <= 0.0:
		return 0.001
	var u := clampf(t / sale, 0.0, 1.0)
	var k := 1.0 - pow(1.0 - u, 3.0) + 0.22 * sin(PI * u) * (1.0 - u) * 2.0
	return maxf(0.001, k * (1.0 - smoothstep(dur - seva, dur, t)))


static func _hoja(i: int) -> String:
	return "HojaO" if i % 4 == 3 else "Hoja"


## Hojas alrededor de alguien (o de algo): donde(i, segundos, azar) -> [lugar, tamaño].
static func hojas(padre: Node3D, pos: Vector3, n: int, dur: float, donde: Callable, nombre := "Hoja") -> Kit.Animado:
	var az := []
	for i in n:
		az.append(randf())
	return muchas(padre, pos, nombre, n, dur, func(i: int, t: float) -> Transform3D:
		var r: Array = donde.call(i, t, az[i])
		var g := t * (2.6 + 2.0 * float(az[i])) + i * 1.7
		return Transform3D(Basis.from_euler(Vector3(g, g * 0.7 + i, sin(g) * 0.8)) * Basis.from_scale(Vector3.ONE * maxf(0.001, float(r[1]))), r[0]))


## Un puñado de hojas que salta de un punto y cae planeando.
static func hojarasca(padre: Node, p: Vector3, n: int, r: float, sube := 1.4, dur := 1.5) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.7
		v.append([Vector3(cos(a), 0, sin(a)) * r * randf_range(0.5, 1.1), sube * randf_range(0.6, 1.2), randf() * TAU])
	for k in 2:
		var de := k
		hojas(padre as Node3D, p, n / 2, dur, func(i: int, t: float, z: float) -> Array:
			var q: Array = v[i * 2 + de]
			var u := t / dur
			var s := 1.0 - pow(1.0 - minf(1.0, u * 1.6), 2.0)
			return [(q[0] as Vector3) * s + Vector3(0.18 * sin(t * 4.0 + float(q[2])), float(q[1]) * 4.0 * minf(u * 1.4, 1.0) * (1.0 - 0.75 * minf(u * 1.4, 1.0)) * (1.0 - u) + 0.05, 0.18 * cos(t * 3.4 + float(q[2]))),
					0.24 * (0.8 + 0.5 * z) * minf(1.0, t * 14.0) * (1.0 - smoothstep(0.75, 1.0, u))], "Hoja" if k == 0 else "HojaO")


## Terrones que saltan, y rebotan una vez.
static func terrones(padre: Node, centro: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, dur := 1.05) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.25, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.7, 1.25), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 13.0), tam * randf_range(0.45, 1.0)])
	muchas(padre, centro, "Terron%d" % (randi() % 3), n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var cae := 2.0 * v0.y / 15.0
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.4)
		p.y = v0.y * t - 7.5 * t * t if t < cae else maxf(0.0, v0.y * 0.30 * (t - cae) - 7.5 * (t - cae) * (t - cae))
		var e: float = float(q[4]) * (1.0 - smoothstep(0.72, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * Basis.from_scale(Vector3.ONE * maxf(0.001, e)), p + Vector3.UP * e * 0.3))


## Gotas de agua, apuntando hacia donde van. verdes: las que curan.
static func gotas(padre: Node, p: Vector3, n: int, rapidez: float, tam := 0.16, hacia := Vector3.ZERO, alza := 1.0, dur := 0.8, verdes := false) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.6
		v.append([(Vector3(cos(a), 0, sin(a)) * randf_range(0.3, 1.0) + hacia + Vector3.UP * alza * randf_range(0.6, 1.3)) * rapidez, tam * randf_range(0.5, 1.15)])
	muchas(padre, p, "GotaV" if verdes else "Gota", n, dur, func(i: int, t: float) -> Transform3D:
		var v0: Vector3 = v[i][0]
		var va := v0 + Vector3.DOWN * 11.0 * t
		var e := float(v[i][1]) * (1.0 - smoothstep(0.65, 1.0, t / dur))
		return Transform3D(_cola_atras(va) * Basis.from_scale(Vector3(1.0, 1.35, 1.0) * maxf(0.001, e)), v0 * t + Vector3.DOWN * 5.5 * t * t))


## La punta de la gota queda del lado de donde viene.
static func _cola_atras(v: Vector3) -> Basis:
	var y := -v.normalized() if v.length() > 0.01 else Vector3.UP
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	return Basis(x, y, x.cross(y))


static func salpica(padre: Node, p: Vector3, r: float, n := 16) -> void:
	Luz.soltar(padre, p, {"tex": "salpica", "tapa": 1.0, "n": n, "vida": 0.55, "color": Luz.AGUA, "tam": [0.35 * r, 0.75 * r], "curva": "crece", "forma": "anillo", "r": 0.25 * r, "afuera": true, "alza": 1.0, "vel": [1.6 * r, 3.2 * r], "grav": Vector3(0, -6.5, 0)})
	Luz.soltar(padre, p, {"tex": "humo", "tapa": 0.9, "n": n / 2, "vida": 0.7, "color": ESPUMA, "tam": [0.4 * r, 0.8 * r], "curva": "crece", "forma": "anillo", "r": 0.3 * r, "afuera": true, "alza": 0.35, "vel": [1.0 * r, 2.2 * r], "freno": 2.0 * r})


## Lo que se ve donde cura: destellos de savia que suben.
static func savia(padre: Node3D, p: Vector3, r: float, n: int, dura := 0.0) -> void:
	Luz.soltar(padre, p, {"tex": "destello", "tapa": 0.2, "n": n, "vida": 0.95, "dura": dura, "color": SAVIA, "tam": [0.08, 0.19], "forma": "anillo", "r": r, "hueco": 0.2, "dir": Vector3.UP, "abre": 8.0, "vel": [0.9, 1.9]})


static func _palma(q: Node3D) -> Vector3:
	return q.vivo.lugar("DedosD").origin if is_instance_valid(q.vivo) else Leon._pecho_de(q)


static func _baston(q: Node3D) -> Vector3:
	return q.vivo.punta_arma() if is_instance_valid(q.vivo) else Leon._pecho_de(q, 0.9)


# ------------------------------------------------------------------ curar

## Su bastón en grande brota del suelo, con raíces. Los ojos se le encienden con cada latido, y donde pasa el latido salen flores.
func totem_de_vida(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var r := float(ctx["mec"].get("radio", 4))
	var mira: Vector3 = -(ctx["dir"] as Vector3)
	_tras(ctx, 0.18, func() -> void:
		var a := anima(e, p, dur)
		var to := pieza("Totem")
		a.add_child(to)
		to.rotation.y = atan2(mira.x, mira.z)
		var latidos := [0]
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var k := _brota(t, dur, 0.34, 0.40)
			var u := fmod(t, 1.0)
			var late := 0.07 * exp(-u * 6.0) * sin(u * 26.0) if t > 0.9 else 0.0
			to.scale = Vector3(1.0 - late * 0.6, 1.0 + late, 1.0 - late * 0.6) * k * 1.18
			to.position.y = -0.55 * (1.0 - minf(1.0, k))
			to.rotation.z = 0.035 * sin(t * 2.1)
			if int(t) > latidos[0]:
				latidos[0] = int(t)
				if t < dur - 0.5:
					Luz.onda(e, p + Vector3.UP * 0.06, 0.4, r, 0.85, VERDE_SUAVE)
					Luz.destello(e, p + Vector3.UP * 1.28 + mira * 0.32, 0.75, 0.35, Color(0.62, 1.0, 0.5, 0.9))
					savia(e, p + Vector3.UP * 0.1, r * 0.8, 9)
		terrones(e, p, 12, 4.4, 0.20)
		Leon.polvo(e, p, 1.2, 12, 0.5, 0.5)
		hojarasca(e, p + Vector3.UP * 0.2, 14, 1.4)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.7, VERDE)
		if Leon._calidad(ctx["quien"]) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.2, Color(0.5, 1.0, 0.4), 1.8, 5.0, 0.6))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur + 0.15, Color(0.45, 0.95, 0.38, 0.40), "anillo", 0.12)
	# las flores que deja el primer latido, y que se van con el tótem
	var L := []
	for i in 11:
		var g := i * 2.39996
		var d := r * 0.92 * sqrt((i + 1.0) / 11.0)
		L.append([_en_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * d) - p, d, randf_range(0.26, 0.40)])
	for c in 3:
		muchas(e, p, "Flor%d" % c, 4, dur, func(i: int, t: float) -> Transform3D:
			var j: int = i * 3 + c
			if j >= L.size():
				return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)
			var k := _brota(t - 0.35 - 0.16 * float(L[j][1]), dur - 0.35 - 0.16 * float(L[j][1]), 0.35, 0.5) * float(L[j][2])
			return Transform3D(Basis(Vector3.UP, j * 1.3 + 0.10 * sin(t * 1.6 + j)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), (L[j][0] as Vector3) + Vector3.UP * (0.02 + 0.22 * k)))
	hojas(e as Node3D, p, 12, dur, func(i: int, t: float, z: float) -> Array:
		var u := fposmod(t * (0.22 + 0.08 * z) + z * 3.0, 1.0)
		var g := TAU * i / 12.0 + t * 1.1
		return [Vector3(cos(g), 0, sin(g)) * (0.75 - 0.25 * u) + Vector3.UP * (0.2 + 1.7 * u), 0.17 * sin(PI * u) * smoothstep(0.6, 1.2, t) * (1.0 - smoothstep(dur - 0.6, dur, t))])


## Alarga la patita, y la huella de luz vuela hasta el amigo y se le posa en el pecho.
func toque_sanador(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.17, func() -> void:
		if not is_instance_valid(o):
			return
		var de := _palma(q) + Leon._frente(q) * 0.15
		var va := 0.12 if o == q else clampf(de.distance_to(Leon._pecho_de(o)) / 11.0, 0.14, 0.55)
		var a := anima(e, de, va)
		var pata := pieza("Patita")
		a.add_child(pata)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var h := Leon._pecho_de(o)
			n.global_position = de.lerp(h, f) + Vector3.UP * 0.35 * sin(PI * f)
			_de_cara(pata)
			pata.scale = Vector3.ONE * lerpf(0.45, 0.85, f)
			pata.rotate_object_local(Vector3.BACK, 0.25 * sin(f * 9.0))
		_tras(ctx, va, func() -> void:
			if is_instance_valid(o):
				_posa(e, o)))


## La huella se apoya, late y se deshace en hojas.
static func _posa(e: Node, o: Node3D) -> void:
	var p: Vector3 = Leon._pecho_de(o)
	var a := anima(o, p, 0.95)
	var pata := pieza("Patita")
	a.add_child(pata)
	var al: float = p.y - o.global_position.y
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.95
		n.global_position = o.global_position + Vector3.UP * (al + 0.35 * f)
		_de_cara(pata)
		pata.position = pata.global_basis.z * 0.55
		pata.scale = Vector3.ONE * maxf(0.001, (1.05 + 0.35 * exp(-t * 7.0) * cos(t * 22.0)) * minf(1.0, t * 12.0) * (1.0 - smoothstep(0.62, 0.95, t)))
	Luz.destello(e, p, 1.9, 0.45, Color(0.62, 1.0, 0.45, 0.85), "suave")
	Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 1.7, 0.55, VERDE)
	savia(o, o.global_position + Vector3.UP * 0.2, 0.6, 18, 0.5)
	var h := hojas(o, o.global_position, 16, 1.3, func(i: int, t: float, z: float) -> Array:
		var u := clampf((t - 0.02 * i) / 0.95, 0.0, 1.0)
		var g := TAU * (i / 16.0) * 2.0 + t * 5.0
		return [Vector3(cos(g), 0, sin(g)) * lerpf(0.95, 0.45, u) + Vector3.UP * (0.1 + 1.9 * u), 0.26 * sin(PI * u) * (0.7 + 0.5 * z)])
	h.position = Vector3.ZERO


## Mirando a la cámara, derecha.
static func _de_cara(n: Node3D) -> void:
	var cam := n.get_viewport().get_camera_3d()
	if cam != null:
		n.global_basis = Basis(cam.global_basis.x, cam.global_basis.y, cam.global_basis.z)


## Le tira la semilla por abajo, fácil de atajar. Le brota en la cabeza, florece, y la flor se deshace en luz sobre él.
func semilla_de_vida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.19, func() -> void:
		if not is_instance_valid(o):
			return
		var de := _palma(q) + Vector3.UP * 0.12
		var arriba := func() -> Vector3: return o.global_position + Vector3.UP * _coronilla(o)
		var va := clampf(de.distance_to(arriba.call()) / 9.0, 0.34, 0.62)
		var a := anima(e, de, va)
		var s := pieza("Semilla")
		a.add_child(s)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var h: Vector3 = arriba.call()
			n.global_position = de.lerp(h, f) + Vector3.UP * (0.9 + 0.12 * de.distance_to(h)) * sin(PI * f)
			s.rotation = Vector3(f * 9.0, f * 4.0, 0.0)
			s.scale = Vector3.ONE * 1.15
		Luz.soltar_en(a, Vector3.ZERO, {"tex": "destello", "tapa": 0.2, "n": 18, "vida": 0.45, "dura": va, "color": Luz.ORO, "tam": [0.06, 0.15], "r": 0.05, "vel": [0.1, 0.5]})
		_tras(ctx, va, func() -> void:
			if is_instance_valid(o):
				_florece(e, o)))


static func _coronilla(o: Node3D) -> float:
	var v = o.get("vivo")
	if v != null and is_instance_valid(v):
		return float(v._alto) * float(v.porte) * 0.98
	return Leon._pecho_de(o, 1.0).y - o.global_position.y


static func _florece(e: Node, o: Node3D) -> void:
	var al := _coronilla(o)
	var dur := 2.3
	var a := anima(o, o.global_position, dur)
	var pl := pieza("Planta")
	a.add_child(pl)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		n.global_position = o.global_position + Vector3.UP * (al - 0.03)
		pl.scale = Vector3.ONE * _brota(t, dur, 0.42, 0.25) * 1.05
		pl.rotation = Vector3(0.10 * sin(t * 4.3), t * 0.8, 0.13 * sin(t * 5.2))
	var c := o.global_position + Vector3.UP * al
	Luz.destello(e, c, 1.2, 0.35, Color(0.75, 1.0, 0.5, 0.9))
	var tree := o.get_tree()
	tree.create_timer(0.45).timeout.connect(func() -> void:
		if is_instance_valid(o) and is_instance_valid(e):
			Luz.destello(e, o.global_position + Vector3.UP * (al + 0.5), 1.3, 0.4, Color(1.0, 0.86, 0.72, 0.9))
			Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 1.5, 0.6, VERDE)
			savia(o, o.global_position + Vector3.UP * 0.2, 0.6, 16, 0.7)
			var h := hojas(o, o.global_position, 12, 1.5, func(i: int, t: float, z: float) -> Array:      # los pétalos le llueven encima
				var u := clampf((t - 0.05 * i) / 1.0, 0.0, 1.0)
				var g := TAU * i / 12.0 + t * 2.0
				return [Vector3(cos(g), 0, sin(g)) * (0.15 + 0.60 * sin(PI * 0.5 * u)) + Vector3.UP * (al + 0.35) * (1.0 - u * 0.9), 0.17 * sin(PI * minf(1.0, u * 1.02)) * (0.8 + 0.5 * z)], "Flor1")
			h.position = Vector3.ZERO)


## Las piedras se levantan una por una, en el orden en que las fue dibujando, y cada segundo laten juntas.
func circulo_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 6)) + 0.3
	var r := float(ctx["mec"].get("radio", 4))
	var f0 := Leon._frente(q)
	var g0 := atan2(f0.x, f0.z)
	var a := anima(e, p, dur)
	var L := []
	for i in 8:
		var g := g0 + PI + TAU * i / 8.0
		var d := Vector3(sin(g), 0, cos(g))
		var ru := pieza("Runa%d" % (i % 4))
		a.add_child(ru)
		var s := _en_suelo(ctx, p + d * (r - 0.35)) - p
		ru.position = s
		ru.rotation.y = atan2(-d.x, -d.z)
		L.append([ru, s, 0.05 + 0.055 * i])
	var latidos := [0]
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		for c in L:
			var s: float = t - float(c[2])
			var k := _brota(s, dur - float(c[2]), 0.28, 0.35)
			var u := fmod(t, 1.0)
			(c[0] as Node3D).scale = Vector3.ONE * k * 1.35
			(c[0] as Node3D).position = (c[1] as Vector3) + Vector3.UP * ((0.16 * maxf(0.0, sin(minf(PI, u * 9.0))) if t > 0.9 and t < dur - 0.4 else 0.0) - 0.5 * (1.0 - minf(1.0, k)))
		if int(t) > latidos[0]:
			latidos[0] = int(t)
			if t < dur - 0.4:
				Luz.onda(e, p + Vector3.UP * 0.07, r, 0.6, 0.75, VERDE_SUAVE)
				savia(e, p + Vector3.UP * 0.1, r * 0.7, 14)
	for c in L:
		var de: Vector3 = p + (c[1] as Vector3)
		_tras(ctx, float(c[2]) + 0.05, func() -> void:
			terrones(e, de, 4, 3.0, 0.13)
			Luz.destello(e, de + Vector3.UP * 0.5, 0.9, 0.35, Color(0.62, 1.0, 0.5, 0.85)))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(0.50, 1.0, 0.42, 0.60), "runas", 0.22)
	Luz.marca(e, p + Vector3.UP * 0.045, r * 0.98, dur, Color(0.40, 0.90, 0.35, 0.45), "anillo", -0.15)
	hojas(e as Node3D, p, 18, dur, func(i: int, t: float, z: float) -> Array:
		var u := fposmod(t * (0.24 + 0.08 * z) + z * 5.0, 1.0)
		var g := TAU * i / 18.0 + t * 0.7
		return [Vector3(cos(g), 0, sin(g)) * r * (0.35 + 0.55 * z) + Vector3.UP * (0.1 + 1.5 * u), 0.20 * sin(PI * u) * smoothstep(0.4, 1.0, t) * (1.0 - smoothstep(dur - 0.7, dur, t))])


## Aúlla, y arriba de él aúlla otro como él, enorme y de luz. A los que estaban en el suelo les llega el aullido.
func gran_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := Leon._porte(q)
	var fr: Vector3 = Leon._frente(q)
	_tras(ctx, 0.20, func() -> void:
		var m := luz_de(Color(0.55, 1.0, 0.50), Color(0.92, 1.0, 0.66))
		var dur := 2.5
		var c: Vector3 = q.global_position + (Vector3.UP * 2.75 - fr * 0.55) * k0
		var a := anima(e, c, dur)
		var gi := Node3D.new()
		a.add_child(gi)
		var es := pieza("Espiritu", m)
		gi.add_child(es)
		gi.rotation.y = atan2(fr.x, fr.z)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var sale := 1.0 - pow(1.0 - minf(1.0, t / 0.42), 3.0)
			es.scale = Vector3.ONE * (0.6 + 1.75 * sale + 0.03 * sin(t * 24.0) * smoothstep(0.35, 0.6, t)) * k0
			es.rotation.x = lerpf(0.35, -0.62, smoothstep(0.10, 0.50, t)) + 0.03 * sin(t * 17.0)
			n.global_position = c + Vector3.UP * (-0.7 * (1.0 - sale) + 0.25 * f) * k0
			m.set_shader_parameter("alfa", 0.86 * minf(1.0, t * 5.0))
			m.set_shader_parameter("abre", smoothstep(dur - 0.75, dur, t))
		for k in 5:
			_tras(ctx, 0.42 + 0.24 * k, func() -> void:
				var al := (Vector3.UP * 0.85 + fr * 0.55).normalized()
				Luz.aro(e, c + (al * 1.25 + Vector3.UP * 0.15) * k0, al, 0.25, 1.9 + 0.2 * k, 0.55, Color(0.72, 1.0, 0.55, 0.85))
				Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, 6.2, 0.85, VERDE_SUAVE))
		Luz.soltar(e, c, {"tex": "destello", "tapa": 0.2, "n": 34, "vida": 1.2, "dura": 1.6, "color": SAVIA, "tam": [0.10, 0.26], "forma": "bola", "r": 0.95 * k0, "dir": Vector3.UP, "abre": 40.0, "vel": [0.5, 1.6]})
		hojarasca(e, q.global_position + Vector3.UP * 0.3, 20, 2.6, 1.8, 1.8)
		if Leon._calidad(q) < 2:
			Luz.relampago(e, c, Color(0.55, 1.0, 0.45), 2.6, 8.0, 1.6)
		for g in ["aliado_combate", "jugador"]:
			for o in q.get_tree().get_nodes_in_group(g):
				if o != q and o is Node3D and o.get("ko") == true and (o as Node3D).global_position.distance_to(q.global_position) < 8.0:
					var po: Vector3 = (o as Node3D).global_position
					_tras(ctx, 0.35, func() -> void:
						Luz.columna(e, po, 0.75, 7.0, 1.2, Color(0.45, 1.0, 0.40), Color(0.95, 1.0, 0.75))
						Luz.onda(e, po + Vector3.UP * 0.07, 0.3, 2.0, 0.8, VERDE)
						savia(e as Node3D, po + Vector3.UP * 0.1, 0.7, 20, 0.7)))


# ------------------------------------------------------------------ río

## De la punta del bastón salta un pez viejo del río, con sus bigotes. Va nadando por el aire y le da un topón.
func espiritu_del_rio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _baston(q)
	var h: Vector3 = ctx["punto"] + Vector3.UP * 0.85
	var va := maxf(0.10, (ctx["desde"] as Vector3).distance_to(ctx["punto"]) / Lanzador.VEL_PROYECTIL)
	_pez(e, de, h, va, 1.0, 0.45)
	gotas(e, de, 9, 3.4, 0.15, (h - de).normalized() * 0.7, 0.8)
	Luz.destello(e, de, 1.0, 0.25, Color(0.70, 0.92, 1.0, 0.9))
	_tras(ctx, va, func() -> void:
		salpica(e, h - Vector3.UP * 0.2, 1.15, 18)
		gotas(e, h, 18, 4.6, 0.20, (h - de).normalized() * 0.35)
		Luz.aro(e, h, (h - de).normalized(), 0.2, 1.35, 0.38, Color(0.70, 0.93, 1.0, 0.95))
		Luz.onda(e, (ctx["punto"] as Vector3) + Vector3.UP * 0.06, 0.2, 1.7, 0.45, Color(0.62, 0.90, 1.0, 0.9))
		Luz.mancha(e, (ctx["punto"] as Vector3) + Vector3.UP * 0.03, 0.9, 1.6, Color(0.16, 0.30, 0.42, 0.45)))


## El pez, de `de` a `a`: colea, sube y baja como si nadara, y deja agua.
static func _pez(e: Node, de: Vector3, a_: Vector3, dur: float, tam: float, salto: float) -> void:
	var a := anima(e, de, dur)
	var pez := pieza("Pez")
	var cola := pieza("PezCola")
	pez.add_child(cola)
	cola.position = Vector3(0, 0.02, -0.40)
	a.add_child(pez)
	var antes := [de]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var p := de.lerp(a_, f) + Vector3.UP * salto * sin(PI * f)
		n.global_position = p
		var v: Vector3 = p - antes[0]
		if v.length() > 0.004:
			pez.basis = Basis.looking_at(-v.normalized(), Vector3.UP) * Basis(Vector3.BACK, 0.35 * sin(f * dur * 11.0)) * Basis(Vector3.UP, 0.22 * sin(f * dur * 30.0))
		antes[0] = p
		pez.scale = Vector3.ONE * tam * (0.35 + 0.65 * minf(1.0, f * dur * 9.0))
		cola.rotation.y = 0.75 * sin(f * dur * 30.0 - 1.2)
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "n": 34, "vida": 0.42, "dura": dur, "color": Luz.GOTA, "tam": [0.10, 0.24], "r": 0.16 * tam, "vel": [0.3, 1.2], "grav": Vector3(0, -5.0, 0)})
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.85, "n": 22, "vida": 0.40, "dura": dur, "color": ESPUMA, "tam": [0.25 * tam, 0.55 * tam], "curva": "crece", "r": 0.10, "vel": [0.0, 0.4]})


## Una nube con cara de perro dormido, que llueve tranquila. A los amigos les caen gotas verdes.
func lluvia_sanadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 5))
	var r := float(ctx["mec"].get("radio", 3))
	var alto := 4.3
	var fr := Leon._frente(q)
	var a := anima(e, p, dur + 0.5)
	var nu := pieza("Nube")
	a.add_child(nu)
	nu.rotation.y = atan2(-fr.x, -fr.z) + 0.35                        # mira al que la llamó
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * (dur + 0.5)
		var k := _brota(t, dur + 0.5, 0.45, 0.55) * 1.55
		var b := 0.045 * sin(t * 2.6)
		nu.scale = Vector3(1.0 + b, 1.0 - b, 1.0 + b) * maxf(0.001, k)
		nu.position = Vector3(0.12 * sin(t * 0.9), alto + 0.10 * sin(t * 1.7), 0.0)
		nu.rotation.z = 0.05 * sin(t * 1.3)
	Luz.soltar(e, p + Vector3.UP * (alto - 0.1), {"tex": "humo", "tapa": 0.8, "n": 26, "vida": 1.6, "dura": dur - 0.6, "color": [[0.0, Color(0.80, 0.90, 1.0, 0.0)], [0.3, Color(0.80, 0.90, 1.0, 0.42)], [1.0, Color(0.90, 0.96, 1.0, 0.0)]], "tam": [0.9, 1.7], "curva": "crece",
			"forma": "anillo", "r": 1.5, "hueco": 0.3, "vel": [0.05, 0.25]})
	var L := []
	for i in 44:
		var g := i * 2.39996
		L.append([Vector3(cos(g), 0, sin(g)) * r * 0.95 * sqrt((i + 0.5) / 44.0), randf()])
	muchas(e, p, "Gota", 44, dur + 0.4, func(i: int, t: float) -> Transform3D:
		var u := fposmod(t * 1.75 + float(L[i][1]), 1.0)
		var k := 0.115 * smoothstep(0.35, 0.7, t) * (1.0 if t < dur - 0.25 else 0.0) * smoothstep(0.0, 0.10, u)
		return Transform3D(Basis.from_scale(Vector3(0.8, 1.9, 0.8) * maxf(0.001, k)), (L[i][0] as Vector3) * (0.72 + 0.28 * u) + Vector3.UP * (alto - 0.4) * (1.0 - u)))
	Luz.soltar(e, p + Vector3.UP * 0.06, {"tex": "salpica2", "tapa": 1.0, "n": 34, "vida": 0.32, "dura": dur - 0.3, "color": Luz.AGUA, "tam": [0.16, 0.30], "curva": "crece", "forma": "anillo", "r": r * 0.92, "hueco": 0.02, "dir": Vector3.UP, "vel": [0.1, 0.5], "rueda": false})
	Luz.mancha(e, p + Vector3.UP * 0.03, r, dur + 0.6, Color(0.14, 0.28, 0.40, 0.42))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(0.45, 0.82, 1.0, 0.45), "anillo", 0.1)
	for g in ["aliado_combate", "jugador"]:
		for o in q.get_tree().get_nodes_in_group(g):
			if o is Node3D and is_instance_valid(o) and o.get("ko") != true and (o as Node3D).global_position.distance_to(p) < r + 0.6:
				var v := muchas(o, (o as Node3D).global_position, "GotaV", 9, dur, func(i: int, t: float) -> Transform3D:
					var u := fposmod(t * 1.5 + i * 0.373, 1.0)
					var c: float = i * 2.39996
					return Transform3D(Basis.from_scale(Vector3(0.8, 1.8, 0.8) * maxf(0.001, 0.12 * smoothstep(0.4, 0.8, t) * smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.92, 1.0, u)))), Vector3(cos(c), 0, sin(c)) * 0.55 * sqrt((i + 0.5) / 9.0) + Vector3.UP * lerpf(3.6, 0.3, u)))
				v.position = Vector3.ZERO
				savia(o, (o as Node3D).global_position + Vector3.UP * 0.1, 0.55, 10, dur - 0.8)
	_tras(ctx, dur * 0.55, func() -> void: _arcoiris(e, p, fr, r))


## Un arcoíris chico que sale mientras todavía llueve.
static func _arcoiris(e: Node, p: Vector3, fr: Vector3, r: float) -> void:
	var a := anima(e, p - fr * -0.4, 2.0)
	var mats := []
	var CO := [Color(1.0, 0.36, 0.34), Color(1.0, 0.66, 0.28), Color(1.0, 0.92, 0.38), Color(0.46, 0.92, 0.46), Color(0.40, 0.72, 1.0)]
	for k in 5:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in 25:
			var g := PI * i / 24.0
			for l in 2:
				var rr := r * 0.78 - 0.085 * (k + l)
				st.add_vertex(Vector3(cos(g) * rr, sin(g) * rr * 0.82, 0.0))
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		var m := Kit.mat_propio(Color(CO[k], 0.0))
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mats.append(m)
		a.add_child(mi)
	a.rotation.y = atan2(fr.x, fr.z)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for m in mats:
			m.albedo_color.a = 0.42 * smoothstep(0.0, 0.25, f) * (1.0 - smoothstep(0.65, 1.0, f))


## Cinco olas hombro con hombro que corren, se encrespan y rompen.
func ola(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 4))
	var o: Vector3 = q.global_position
	var dur := 0.72
	for k in 5:
		var ang := (k - 2) * 0.33
		var x := d.rotated(Vector3.UP, ang)
		var a := anima(e, o + x * 0.8, dur)
		var w := pieza("Ola")
		a.add_child(w)
		w.rotation.y = atan2(x.x, x.z)
		var fuerza := 1.0 - 0.12 * absf(k - 2)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var va := 1.0 - pow(1.0 - minf(1.0, f / 0.72), 1.7)
			var p := o + x * lerpf(0.75, largo + 0.15, va)
			n.global_position = Vector3(p.x, ctx["lanzador"]._suelo(p, o.y) - 0.04, p.z)
			var s := smoothstep(0.0, 0.22, f) * (1.0 - smoothstep(0.74, 1.0, f))
			w.scale = Vector3(lerpf(0.75, 1.62, va), maxf(0.02, 1.30 * s * fuerza), lerpf(0.8, 1.15, va) * (1.0 + 0.5 * smoothstep(0.74, 1.0, f)))
		Luz.soltar_en(a, Vector3(0, 0.55, 0) + x * 0.25, {"tex": "humo", "tapa": 0.9, "n": 16, "vida": 0.45, "dura": dur * 0.7, "color": ESPUMA, "tam": [0.28, 0.55], "curva": "crece", "forma": "caja", "caja": Vector3(0.45, 0.10, 0.45), "dir": x + Vector3.UP * 0.6, "abre": 30.0, "vel": [0.8, 2.0], "grav": Vector3(0, -3.0, 0)})
		_tras(ctx, dur * 0.70, func() -> void:
			var p := o + x * (largo + 0.1)
			p.y = ctx["lanzador"]._suelo(p, o.y)
			salpica(e, p + Vector3.UP * 0.25, 0.85, 9)
			gotas(e, p + Vector3.UP * 0.4, 6, 3.6, 0.17, x * 0.6)
			Luz.mancha(e, p - x * 0.6 + Vector3.UP * 0.03, 1.1, 1.6, Color(0.16, 0.30, 0.42, 0.42)))
	Luz.franja(e, o + d * 0.6 + Vector3.UP * 0.04, o + d * largo + Vector3.UP * 0.04, 1.6, 0.8, Color(0.55, 0.86, 1.0, 0.5))


## El río entero, derecho hacia adelante: un chorro grueso con espuma, y el pez viejo que va adentro.
func torrente(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 8))
	var dur := 0.78
	var de := _baston(q)
	var alto := 0.85
	var hasta: Vector3 = q.global_position + d * largo + Vector3.UP * alto
	var a := anima(e, de, dur)
	var haz := Luz.Haz.new(Color(0.22, 0.60, 1.0), Color(0.80, 0.96, 1.0))
	a.add_child(haz)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var de2 := _baston(q) if is_instance_valid(q) else de
		var va := minf(1.0, f / 0.22)
		haz.apuntar(de2.lerp(hasta, smoothstep(0.82, 1.0, f)), de2.lerp(hasta, va), 0.42 * (1.0 + 0.10 * sin(f * 60.0)) * (1.0 - smoothstep(0.82, 1.0, f)) + 0.02, 0.92 * (1.0 - smoothstep(0.88, 1.0, f)))
	var x := d.cross(Vector3.UP).normalized()
	muchas(e, de, "Gota", 46, dur + 0.12, func(i: int, t: float) -> Transform3D:      # el agua que corre, en espiral alrededor del chorro
		var u := t / 0.17 - i * 0.075
		if u < 0.0 or (u > 1.0 and t > dur - 0.12):
			return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)
		u = fposmod(u, 1.0)
		var g := i * 1.9 + t * 14.0
		var r := 0.20 + 0.16 * u + 0.05 * sin(i * 2.3)
		return Transform3D(_cola_atras(d) * Basis.from_scale(Vector3(0.9, 1.9, 0.9) * (0.17 + 0.07 * sin(i * 1.7)) * (1.0 - smoothstep(dur - 0.1, dur + 0.1, t))), (hasta - de) * u + (x * cos(g) + Vector3.UP * sin(g)) * r))
	_tras(ctx, 0.05, func() -> void: _pez(e, de, hasta, 0.42, 0.95, 0.05))
	Luz.soltar(e, de, {"tex": "humo", "tapa": 0.9, "n": 40, "vida": 0.40, "dura": dur - 0.15, "color": ESPUMA, "tam": [0.30, 0.62], "curva": "crece", "r": 0.16, "dir": d, "abre": 9.0, "vel": [9.0, 17.0]})
	for k in 5:
		_tras(ctx, 0.05 + 0.030 * k, func() -> void:
			var p := q.global_position + d * (1.6 + 1.5 * k)
			p.y = ctx["lanzador"]._suelo(p, q.global_position.y)
			Luz.aro(e, p + Vector3.UP * alto, d, 0.25, 0.95, 0.35, Color(0.72, 0.94, 1.0, 0.85))
			Luz.mancha(e, p + Vector3.UP * 0.03, 0.85, 1.6, Color(0.16, 0.30, 0.42, 0.40))
			gotas(e, p + Vector3.UP * alto, 5, 2.8, 0.15))
	_tras(ctx, 0.20, func() -> void:
		salpica(e, hasta, 1.3, 16)
		gotas(e, hasta, 14, 4.4, 0.20, -d * 0.2))


## El agua se junta en un remolino que se levanta como una muralla. Del medio salta el pez viejo, y con él se cae todo encima.
func tormenta_del_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.35, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	var a := anima(e, p, ti + 0.42)
	var L := []
	for i in 9:
		var w := pieza("Ola")
		a.add_child(w)
		L.append(w)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * (ti + 0.42)
		var sube := smoothstep(0.0, ti * 0.92, t)
		var cae := smoothstep(ti, ti + 0.40, t)
		for i in 9:
			var g := TAU * i / 9.0 + 3.4 * t + 2.2 * t * t
			var rr := lerpf(r * 1.05, r * 0.74, sube) + 1.35 * cae
			var w: Node3D = L[i]
			w.position = Vector3(sin(g) * rr, -0.06, cos(g) * rr)
			w.rotation = Vector3(0.0, g + (PI if t < ti else 0.0), 0.0)      # hacia adentro mientras sube; al caer rompe hacia afuera
			w.scale = Vector3(1.25 + 0.5 * cae, maxf(0.02, (0.35 + 2.35 * sube) * (1.0 - cae)), 1.05)
	Luz.marca(e, p + Vector3.UP * 0.05, r, ti + 0.05, Color(0.45, 0.82, 1.0, 0.7), "anillo", 2.5)
	Luz.soltar(e, p + Vector3.UP * 0.4, {"tex": "humo", "tapa": 0.9, "n": 44, "vida": 0.6, "dura": ti, "color": ESPUMA, "tam": [0.4, 0.8], "curva": "crece", "forma": "anillo", "r": r * 0.85, "dir": Vector3.UP, "abre": 20.0, "vel": [1.0, 3.2]})
	_tras(ctx, maxf(0.0, ti - 0.42), func() -> void: _pez(e, p - Vector3.UP * 0.6 + Leon._frente(q) * -0.5, p + Leon._frente(q) * 0.4 - Vector3.UP * 0.3, 0.72, 2.1, 3.1))
	_tras(ctx, ti, func() -> void:
		salpica(e, p + Vector3.UP * 0.3, 2.4, 30)
		gotas(e, p + Vector3.UP * 0.4, 34, 6.4, 0.30, Vector3.ZERO, 1.3, 1.1)
		gotas(e, p + Vector3.UP * 0.4, 10, 5.2, 0.24, Vector3.ZERO, 1.5, 1.1, true)
		for k in 3:
			_tras(ctx, 0.07 * k, func() -> void: Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * k), 0.5, r + 1.3 - 0.5 * k, 0.6, Color(0.66, 0.92, 1.0, 0.95)))
		Luz.destello(e, p + Vector3.UP * 0.9, 3.4, 0.30, Color(0.80, 0.95, 1.0, 0.9))
		Luz.mancha(e, p + Vector3.UP * 0.03, r * 1.1, 2.4, Color(0.14, 0.28, 0.40, 0.45))
		if Leon._calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.0, Color(0.50, 0.85, 1.0), 2.4, 7.0, 0.4))


# ------------------------------------------------------------------ bosque

## La tierra se hincha en un surco que va hasta el otro, y ahí salen las raíces, se enroscan y no sueltan.
func raices_atrapantes(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.12, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 2.5))
	var o: Vector3 = q.global_position + (ctx["dir"] as Vector3) * 0.8
	var n := maxi(3, int(o.distance_to(p) / 0.42))
	for i in n:
		var u := float(i) / n
		var s := _en_suelo(ctx, o.lerp(p, u) + Vector3(randf() - 0.5, 0, randf() - 0.5) * 0.22)
		_tras(ctx, ti * 0.95 * u, func() -> void:
			terrones(e, s, 3, 2.3, 0.22, Vector3.ZERO, 0.7)
			Luz.soltar(e, s + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 3, "vida": 0.6, "color": Leon.TIERRA, "tam": [0.3, 0.55], "curva": "crece", "dir": Vector3.UP, "abre": 40.0, "vel": [0.5, 1.2]}))
	_tras(ctx, ti, func() -> void:
		var L := []
		for i in 13:
			var g := i * 2.39996
			L.append([_en_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.92 * sqrt((i + 0.4) / 13.0)) - p, randf_range(0.85, 1.3), 0.012 * i, randf() * TAU])
		for en in (ctx["lanzador"] as Lanzador).en_circulo(p, r, q):      # a cada uno lo agarran tres
			for k in 3:
				var g := TAU * k / 3.0 + 0.4
				L.append([(en as Node3D).global_position + Vector3(cos(g), 0, sin(g)) * 0.48 - p, 1.5, 0.02 * k, -g + PI])
		for c in 3:
			var suyas := []
			for i in L.size():
				if i % 3 == c:
					suyas.append(L[i])
			muchas(e, p, "Raiz%d" % c, suyas.size(), 2.35, func(i: int, t: float) -> Transform3D:
				var w: Array = suyas[i]
				var k := _brota(t - float(w[2]), 2.35 - float(w[2]), 0.20, 0.40) * float(w[1])
				var ap := 0.10 * sin(t * 7.0 + i * 2.0) * exp(-t * 0.8)
				return Transform3D(Basis(Vector3.UP, float(w[3]) + 0.7 * minf(1.0, t * 4.0)) * Basis(Vector3.RIGHT, ap) * Basis.from_scale(Vector3(k, k, k)), (w[0] as Vector3) + Vector3.UP * -0.06))
		terrones(e, p, 18, 4.6, 0.24)
		Leon.polvo(e, p, r * 0.8, 18, 0.5, 0.6)
		Leon.grietas(e, p, r * 0.95, 8, Color(0.55, 1.0, 0.40, 1.0), 1.6)
		hojarasca(e, p + Vector3.UP * 0.2, 14, r * 0.8)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r + 0.3, 0.45, VERDE))


## La corteza le llega volando de todos lados y se queda girando a su alrededor.
func piel_de_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	var k0: float = Leon._porte(o) if o.get("vivo") != null and is_instance_valid(o.vivo) else 1.0
	var a := muchas(o, o.global_position, "Placa", 14, dur, func(i: int, t: float) -> Transform3D:
		var fila := i % 2
		var g := TAU * (i / 2) / 7.0 + (0.45 if fila == 0 else 0.0) + t * (0.55 if fila == 0 else -0.45)
		var s := t - 0.16 - 0.022 * i
		var llega := clampf(s / 0.22, 0.0, 1.0)
		var va := smoothstep(dur - 0.45, dur, t)
		var r := (lerpf(2.6, 0.72, 1.0 - pow(1.0 - llega, 2.0)) - 0.05 * sin(minf(PI, maxf(0.0, s - 0.22) * 18.0)) + 0.7 * va) * k0
		var y := (0.58 if fila == 0 else 1.08) + 0.05 * sin(t * 1.9 + i)
		return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, 0.10 if fila == 0 else -0.10) * Basis.from_scale(Vector3.ONE * maxf(0.001, minf(1.0, maxf(0.0, s) * 9.0) * (1.0 - va) * 1.12 * k0)), Vector3(sin(g) * r, (y - 0.8 * va * va) * k0, cos(g) * r)))
	a.position = Vector3.ZERO
	var h := hojas(o, o.global_position, 12, dur, func(i: int, t: float, z: float) -> Array:
		var u := fposmod(t * (0.30 + 0.10 * z) + z * 3.0, 1.0)
		var g := TAU * i / 12.0 - t * 1.2
		return [Vector3(cos(g), 0, sin(g)) * 0.92 * k0 + Vector3.UP * (0.1 + 1.8 * u) * k0, 0.19 * sin(PI * u) * smoothstep(0.4, 0.9, t) * (1.0 - smoothstep(dur - 0.6, dur, t))])
	h.position = Vector3.ZERO
	_tras(ctx, 0.36, func() -> void:
		if is_instance_valid(o):
			Leon.polvo(e, o.global_position, 1.3, 12, 0.35, 0.5)
			hojarasca(e, o.global_position + Vector3.UP * 0.6, 14, 1.3)
			Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 2.0, 0.5, Color(0.95, 0.78, 0.45, 0.95))
			Luz.destello(e, o.global_position + Vector3.UP * k0, 1.8, 0.35, Color(1.0, 0.86, 0.52, 0.85), "suave"))


## Da vuelta la llave en la tierra, y del centro hacia afuera se abre un zarzal.
func espinas_del_bosque(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var r := float(ctx["mec"].get("radio", 2))
	var L := []
	for i in 12:
		var g := i * 2.39996
		var d := r * 0.95 * sqrt((i + 0.3) / 12.0)
		L.append([_en_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * d) - p, 0.045 * d, randf_range(0.80, 1.25) * (1.25 - 0.18 * d), Vector3(cos(g), 0, sin(g))])
	muchas(e, p, "Espina", 12, 1.5, func(i: int, t: float) -> Transform3D:
		var w: Array = L[i]
		var k := _brota(t - float(w[1]), 1.5 - float(w[1]), 0.12, 0.32) * float(w[2])
		var d: Vector3 = w[3]
		return Transform3D(Basis(Vector3(d.z, 0, -d.x).normalized(), 0.38) * Basis.from_scale(Vector3(minf(1.0, k * 1.6), k, minf(1.0, k * 1.6)) * 1.05), w[0]))
	for c in 2:
		var de := c
		muchas(e, p, "Zarza%d" % c, 4, 1.75, func(i: int, t: float) -> Transform3D:
			var g := TAU * (i * 2 + de) / 8.0 + 0.2
			var k := _brota(t - 0.05 - 0.02 * i, 1.70 - 0.02 * i, 0.20, 0.35)
			var s: Vector3 = Vector3(cos(g), 0, sin(g)) * r * 0.55
			return Transform3D(Basis(Vector3.UP, -g + PI * 0.5 + 0.3 * sin(i * 3.0)) * Basis.from_scale(Vector3(1.25, 1.15, 1.25) * k), s))
	terrones(e, p, 14, 4.2, 0.20)
	Leon.polvo(e, p, r * 0.7, 14, 0.45, 0.55)
	hojarasca(e, p + Vector3.UP * 0.2, 12, r * 0.8)
	Luz.onda(e, p + Vector3.UP * 0.06, 0.2, r + 0.25, 0.40, VERDE)


## Baja del cielo una pata de perro hecha de roble, y el suelo se acuerda.
func furia_del_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var ti := maxf(0.15, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	var c := _en_suelo(ctx, q.global_position + d * 1.75)
	var dur := ti + 1.05
	var a := anima(e, c, dur)
	var pa := pieza("Pata")
	a.add_child(pa)
	pa.rotation.y = atan2(d.x, d.z)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := clampf((t - ti + 0.24) / 0.24, 0.0, 1.0)
		var s := t - ti
		var sube := smoothstep(0.55, 1.0, s)
		pa.visible = t > ti - 0.24
		pa.position = Vector3(0, 7.5 * (1.0 - u * u) + 2.2 * sube * sube, 0) - d * 1.2 * (1.0 - u)
		pa.rotation.x = -0.22 * (1.0 - u)
		var ap := 0.16 * exp(-maxf(0.0, s) * 9.0) if s > 0.0 else 0.0
		pa.scale = Vector3(1.0 + ap, 1.0 - ap * 1.2, 1.0 + ap) * maxf(0.001, 1.0 - sube)
	Luz.marca(e, c + Vector3.UP * 0.05, 1.2, ti, Color(0.10, 0.12, 0.05, 0.75), "suave")
	Luz.marca(e, q.global_position + Vector3.UP * 0.045, r, ti, Color(0.75, 0.95, 0.35, 0.55), "anillo", 0.6)
	_tras(ctx, ti, func() -> void:
		Leon.grietas(e, c, r * 0.9, 10, Color(0.80, 1.0, 0.40, 1.0), 1.8)
		terrones(e, c, 26, 6.6, 0.30)
		Leon.polvo(e, c, r * 0.95, 26, 0.5, 0.85)
		hojarasca(e, c + Vector3.UP * 0.5, 26, r * 0.95, 2.4, 2.0)
		for k in 2:
			_tras(ctx, 0.08 * k, func() -> void: Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, r + 0.4, 0.50, Color(0.92, 1.0, 0.55, 0.95)))
		Luz.destello(e, c + Vector3.UP * 0.4, 2.8, 0.25, Color(1.0, 0.92, 0.55, 0.95))
		if Leon._calidad(q) < 2:
			Luz.relampago(e, c + Vector3.UP * 0.8, Color(0.90, 0.95, 0.45), 2.2, 6.0, 0.3))


## Cuatro arbolitos con cara de pocos amigos salen a defenderlo: cada segundo, puñetazo.
func bosque_vivo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := float(ctx["mec"].get("retraso", 0.6))
	var dur := float(ctx["mec"].get("duracion", 6)) + ti
	var r := float(ctx["mec"].get("radio", 3))
	var B := []
	var fr := Leon._frente(q)
	for i in 4:
		var g := atan2(fr.x, fr.z) + PI * 0.25 + TAU * i / 4.0
		var d := Vector3(sin(g), 0, cos(g))
		var s := _en_suelo(ctx, p + d * r * 0.62)
		var a := anima(e, s, dur)
		var ar := pieza("Arbol")
		a.add_child(ar)
		ar.rotation.y = atan2(-d.x, -d.z)
		var brazos := []
		for l in 2:
			var giro := Node3D.new()
			giro.position = Vector3(0.12 * (1 - 2 * l), 0.72, 0.04)
			var ra := pieza("Rama")
			if l == 1:
				ra.rotation.y = PI
			giro.add_child(ra)
			ar.add_child(giro)
			brazos.append(giro)
		var suyo := {"golpe": -9.0, "lado": i % 2}
		B.append(suyo)
		var cada := [0]
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var k := _brota(t - 0.10 - 0.07 * i, dur - 0.10 - 0.07 * i, 0.42, 0.45)
			ar.scale = Vector3.ONE * k * (1.12 + 0.10 * sin(i * 2.4))
			ar.position.y = -0.3 * (1.0 - minf(1.0, k))
			if t > ti and int(t - ti) + 1 > cada[0] and t < dur - 0.4:
				cada[0] = int(t - ti) + 1
				suyo["golpe"] = t
				suyo["lado"] = 1 - int(suyo["lado"])
			var u := clampf((t - float(suyo["golpe"])) / 0.55, 0.0, 1.0)
			var pega := sin(PI * minf(1.0, u * 1.6)) if u < 0.625 else 0.0
			ar.rotation.x = 0.30 * pega + 0.03 * sin(t * 2.0 + i)
			ar.rotation.z = 0.05 * sin(t * 1.7 + i * 2.0)
			for l in 2:
				var sg := 1.0 - 2.0 * l
				var mio := pega if l == int(suyo["lado"]) else 0.0
				var br: Node3D = brazos[l]
				br.rotation = Vector3(0.0, -sg * 1.75 * mio, sg * (0.35 + 0.12 * sin(t * 2.3 + i + l) - 0.45 * mio))
		_tras(ctx, 0.12 + 0.07 * i, func() -> void:
			terrones(e, s, 9, 3.8, 0.20)
			hojarasca(e, s + Vector3.UP * 0.5, 10, 1.0))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur, Color(0.45, 0.92, 0.36, 0.45), "anillo", 0.12)
	Luz.onda(e, p + Vector3.UP * 0.07, 0.4, r + 0.3, 0.8, VERDE)
	var fl := []
	for i in 12:
		var g := i * 2.39996 + 0.7
		fl.append(_en_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.9 * sqrt((i + 0.5) / 12.0)) - p)
	muchas(e, p, "Planta", 12, dur, func(i: int, t: float) -> Transform3D:
		var k := _brota(t - 0.2 - 0.03 * i, dur - 0.2 - 0.03 * i, 0.4, 0.4) * (0.55 + 0.25 * sin(i * 1.9))
		return Transform3D(Basis(Vector3.UP, i * 1.1) * Basis(Vector3.RIGHT, 0.08 * sin(t * 2.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), fl[i]))
	ctx["al_golpe"] = func(o: Node3D) -> void:                      # al que le pega: hojas y polvo donde le dio
		if is_instance_valid(o) and is_instance_valid(e):
			hojarasca(e, Leon._pecho_de(o), 8, 0.8, 0.8, 0.9)
			Luz.destello(e, Leon._pecho_de(o), 1.1, 0.18, Color(0.90, 1.0, 0.55, 0.9))
