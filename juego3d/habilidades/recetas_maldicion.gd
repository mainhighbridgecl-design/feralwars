extends RefCounted
## CÓMO SE VEN las maldiciones del Chamán del Mastín tibetano: el cuervo en la cabeza, el ratón, la sombra clavada, el hilo y los ojos de la lechuza; y la gota sobre el que está mojado.
## Lo que hacen está en chaman.gd y en estados.gd.
##
## Cada una tiene dos partes: lo que vuela desde él cuando la lanza (cuervo, orbe, clavos, tira), y la Marca (marcas_maldicion.gd), que es lo que se queda en el maldito mientras le dura
## el estado: la crea Estados (marca) y la suelta con irse(). Así se ve igual en la pantalla del que la lanza, en la del que la recibe y en la de los que miran.
## Los modelos (arte3d/vivos/espiritus) los hace herramientas/chaman_maldiciones.py.

const T := preload("res://juego3d/habilidades/recetas_totem.gd")
const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Son := preload("res://juego3d/audio/son.gd")
const UP := Vector3.UP
const TIPOS := ["mojado", "cuervo", "raton", "clavado", "hilo"]
const MORADO := Color(0.86, 0.22, 0.86)
const ROSA := Color(1.0, 0.72, 1.0)
const BRUMA := [[0.0, Color(0.72, 0.36, 0.86, 0.0)], [0.12, Color(0.80, 0.46, 0.92, 0.95)], [0.55, Color(0.58, 0.26, 0.72, 0.72)], [1.0, Color(0.36, 0.12, 0.48, 0.0)]]
const CHISPA_M := [[0.0, Color(1.0, 0.92, 1.0, 1.0)], [0.4, Color(1.0, 0.48, 0.96, 1.0)], [1.0, Color(0.6, 0.05, 0.7, 0.0)]]
const LLAMA_M := [[0.0, Color(1.0, 0.86, 1.0, 0.0)], [0.12, Color(1.0, 0.60, 0.98, 0.9)], [0.5, Color(0.86, 0.18, 0.90, 0.75)], [1.0, Color(0.35, 0.02, 0.50, 0.0)]]
const LLEGA_CUERVO := 0.75
const LLEGA_ORBE := 0.36
const CLAVO := 0.13                    # cada cuánto sale un clavo, y lo que tarda en llegar
const VUELA_CLAVO := 0.24
const MIRA_LECHUZA := 1.27             # abre los ojos a los 0,58 y los clava en cada uno acá


# ------------------------------------------------------------------ piezas

## Un ser de los de chaman_maldiciones.py. de_luz: lo pinta de maldición; si no, va con sus colores.
static func ser(nombre: String, esc: float, clip: String, de_luz := true, color := Color(0.40, 0.10, 0.58), cuerpo := 0.92) -> Dictionary:
	var g := (load(T.ANIMAL % nombre) as PackedScene).instantiate() as Node3D
	var m: ShaderMaterial = null
	if de_luz:
		m = A.de_luz(color, Color(1.0, 0.70, 1.0), 0.97, 0.60)
		m.set_shader_parameter("cuerpo", cuerpo)
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		mi.lod_bias = 128.0
		if de_luz:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var mt := mi.mesh.surface_get_material(i)
			var liso := _liso("" if mt == null else mt.resource_name)
			mi.set_surface_override_material(i, liso if liso != null else (m if de_luz else Leon.mate()))
	g.scale = Vector3.ONE * esc
	var ap := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		for n in ap.get_animation_list():
			if n in ["Vuela", "Posa", "Tiembla", "Bola"]:
				ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
		if clip != "":
			ap.play(clip)
	return {"n": g, "ap": ap, "m": m}


static var _lisos := {}

static func _liso(nombre: String) -> StandardMaterial3D:
	const PLANOS := {"Ojo": Color(1, 1, 1), "Iris": Color(1.0, 0.80, 0.16), "Pupila": Color(0.07, 0.01, 0.12), "Negro": Color(0.03, 0.03, 0.05), "Runa": Color(1.0, 0.45, 0.95)}
	if not PLANOS.has(nombre):
		return null
	if not _lisos.has(nombre):
		var s := StandardMaterial3D.new()
		s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		s.albedo_color = PLANOS[nombre]
		_lisos[nombre] = s
	return _lisos[nombre]


static func _transparente(c: Color) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.albedo_color = c
	s.disable_fog = true
	return s


static func _nube(e: Node, c: Vector3, n := 46, r := 0.6, tam := 1.0) -> void:
	Luz.soltar(e, c, {"tex": "humo", "tapa": 0.95, "n": n, "vida": 0.85, "color": BRUMA, "tam": [0.8 * tam, 1.7 * tam], "curva": "crece", "forma": "esfera", "r": r, "afuera": true, "alza": 0.4, "vel": [0.8, 2.6], "freno": 2.6})
	Leon.chispas(e, c, int(n * 0.7), 6.5, CHISPA_M)


static func alto_de(o) -> float:
	return T.pecho(o, 1.0).y - (o as Node3D).global_position.y


static var _corona := {}               # por malla: dónde queda la coronilla, contando desde el hueso de la cabeza


## La coronilla, siguiendo lo que hace su cabeza.
static func coronilla(o: Node3D) -> Vector3:
	if T.con_vivo(o):
		return o.vivo.lugar("Cabeza") * Vector3(0, 0.52, -0.02)
	var k = o.get("_kit")
	var e: Skeleton3D = k.get("esq") if k != null and is_instance_valid(k) and k.get("esq") is Skeleton3D else null
	if e == null:
		return o.global_position + UP * (alto_de(o) if o.get("datos") is Dictionary else 1.95)
	var h := e.find_bone("Cabeza")
	if h < 0:
		return T.pecho(o, 1.0)
	return e.global_transform * (e.get_bone_global_pose(h) * _corona_de(e, h))


## Lo más alto de lo que se mueve con ese hueso (sin orejas ni cuernos, que tienen los suyos). Se busca una vez por modelo.
static func _corona_de(e: Skeleton3D, h: int) -> Vector3:
	var malla: MeshInstance3D = null
	for mi: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
		if mi.skin != null and (malla == null or mi.mesh.get_faces().size() > malla.mesh.get_faces().size()):
			malla = mi
	if malla == null:
		return Vector3(0, 0.3, 0)
	if _corona.has(malla.mesh):
		return _corona[malla.mesh]
	var cual := -1
	var pose := Transform3D.IDENTITY
	for i in malla.skin.get_bind_count():
		if String(malla.skin.get_bind_name(i)) == e.get_bone_name(h) or (malla.skin.get_bind_name(i) == &"" and malla.skin.get_bind_bone(i) == h):
			cual = i
			pose = malla.skin.get_bind_pose(i)
	var alto := -INF
	var L := []
	for s in malla.mesh.get_surface_count():
		var arr := malla.mesh.surface_get_arrays(s)
		var pos: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var hue: PackedInt32Array = arr[Mesh.ARRAY_BONES]
		var por := hue.size() / maxi(1, pos.size())
		for v in pos.size():
			if por > 0 and hue[v * por] == cual:
				var p := pose * pos[v]
				L.append(p)
				alto = maxf(alto, p.y)
	var r := Vector3(0, 0.3, 0)
	if not L.is_empty():
		var suma := Vector3.ZERO
		var n := 0
		for p: Vector3 in L:
			if p.y > alto - 0.12:
				suma += p
				n += 1
		r = Vector3(suma.x / n, alto - 0.03, suma.z / n)
	_corona[malla.mesh] = r
	return r


## Cuánto se dejan mandar: los que tienen esqueleto guardan su modelo en `modelo` (el jugador) o en `_modelo` (los demás).
static func modelo_de(o) -> Node3D:
	for p in ["_modelo", "modelo"]:
		if o.get(p) is Node3D:
			return o.get(p)
	return null


# ------------------------------------------------------------------ lo que se queda en el maldito

## Lo llama Estados cuando empieza uno de los suyos.
static func marca(est: Node, tipo: String) -> Node3D:
	var n = load("res://juego3d/habilidades/marcas_maldicion.gd").nueva(tipo)
	n.name = "Marca_" + tipo
	n.o = est.objetivo
	n.est = est
	n.e = est.get_tree().current_scene
	n.alto = alto_de(est.objetivo)
	n.e.add_child(n)
	n.global_position = est.objetivo.global_position
	n._sigue(0.0)
	return n


# ------------------------------------------------------------------ el cuervo en la cabeza

## Sale del farol, da la vuelta y llega a los 0,75.
static func vuela_cuervo(e: Node, q: Node3D, o: Node3D) -> void:
	var x := ser("cuervo", 1.45, "Vuela")
	var de := T.farol(q)
	var f := T.frente(q)
	var lado := Vector3(f.z, 0, -f.x)
	var n := Kit.animado(e, de, LLEGA_CUERVO)
	n.add_child(x["n"])
	Luz.destello(e, de, 1.8, 0.3, Color(ROSA, 1.0))
	_nube(e, de, T.nn(q, 14), 0.2, 0.4)
	Son.ef("cuervo_agorero_graznido", de, 0.0)
	Son.ef("cuervo_agorero_aletazo", de, -1.0, 1.1)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "suave", "tapa": 0.6, "n": T.nn(q, 26), "vida": 0.5, "dura": LLEGA_CUERVO, "color": BRUMA, "tam": [0.15, 0.35], "forma": "esfera", "r": 0.12, "vel": [0.0, 0.3]})
	var s := [de]
	var arriba := T.sigue(o, coronilla)
	n.paso = func(k: Kit.Animado, fr: float, _dt: float) -> void:
		var v := 1.0 - pow(1.0 - fr, 1.7)
		var pos := de.lerp(arriba.call(), v) + UP * 1.35 * sin(PI * v) + lado * 1.0 * sin(PI * v)
		var d: Vector3 = pos - (s[0] as Vector3)
		s[0] = pos
		k.global_position = pos
		if d.length() > 0.003:
			d.y *= 0.5
			k.basis = T.mira(d)


# ------------------------------------------------------------------ vuélvete ratón

## La luz morada que va dando vueltas desde su palma hasta el pecho del otro, en 0,36.
static func orbe(e: Node, q: Node3D, o: Node3D) -> void:
	var de := T.palma(q)
	var f := T.frente(q)
	var lado := Vector3(f.z, 0, -f.x)
	var n := Kit.animado(e, de, LLEGA_ORBE)
	var cin := [Luz.cinta(e, false, 0.30, 0.26, Color(MORADO, 0.95))]
	Son.ef("cuervo_agorero_maleficio", de, 0.0)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": T.nn(q, 40), "vida": 0.45, "dura": LLEGA_ORBE - 0.02, "color": CHISPA_M, "tam": [0.12, 0.30], "forma": "esfera", "r": 0.15, "vel": [0.2, 1.0]})
	var fin := T.sigue(o, T.pecho)
	n.paso = func(k: Kit.Animado, fr: float, _dt: float) -> void:
		var a := fr * 9.0
		k.global_position = de.lerp(fin.call(), fr) + (UP * cos(a) + lado * sin(a)) * 0.35 * sin(PI * fr)
		if is_instance_valid(cin[0]):
			cin[0].agregar(k.global_position)
	n.tree_exiting.connect(func() -> void: T.suelta_cintas(cin))


## El yak lo pateó: sale como pelota. Si con eso cayó, se pierde de vista en el cielo.
static func pelota(e: Node, q: Node3D, o: Node3D, d: Vector3, se_pierde: bool) -> void:
	var c := o.global_position
	Luz.destello(e, c + UP * 0.4, 4.2, 0.25, Color(1.0, 1.0, 0.92, 1.0))
	Luz.onda(e, c + UP * 0.07, 0.3, 2.2, 0.4, Color(1.0, 0.95, 0.75, 1.0))
	Leon.chispas(e, c + UP * 0.4, T.nn(q, 26), 8.0, Luz.CHISPA)
	Son.ef("impacto_contundente", c, 2.0)
	Son.ef("raton_herido_3", c, 2.0, 1.4)
	Son.ef("raton_voltereta", c, 1.0, 1.2)
	if not se_pierde:
		return
	var x := ser("ratoncito", 1.2, "Bola", false)
	var n := Kit.animado(e, c, 2.0)
	n.add_child(x["n"])
	var cin := [Luz.cinta(e, false, 0.45, 0.22, Color(1.0, 0.92, 0.98, 0.85))]
	var v := d * 14.0 + UP * 12.0
	var fin := [false]
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		if k.t > 1.45:
			if not fin[0]:
				fin[0] = true
				(x["n"] as Node3D).visible = false
				T.suelta_cintas(cin)
				Luz.destello(e, k.global_position, 9.0, 0.55, Color(1.0, 1.0, 1.0, 1.0))
				Son.ef("hab_luz", c, 0.0, 1.6)
			return
		k.global_position = c + UP * 0.3 + v * k.t - UP * 4.6 * k.t * k.t
		k.basis = Basis(Vector3(d.z, 0.2, -d.x).normalized(), -k.t * 17.0)
		(x["n"] as Node3D).scale = Vector3.ONE * (1.2 + 1.4 * k.t)
		if is_instance_valid(cin[0]):
			cin[0].agregar(k.global_position)
	n.tree_exiting.connect(func() -> void: T.suelta_cintas(cin))


# ------------------------------------------------------------------ la sombra clavada

static func largo_sombra(o) -> float:
	return clampf(alto_de(o) * 1.35, 1.7, 3.2)


## Los tres clavos, uno tras otro, desde la palma hasta la sombra. llega(i): se clavó.
static func clavos(e: Node, q: Node3D, o: Node3D, llega: Callable) -> void:
	var mano := T.palma(q)
	Son.ef("cuervo_agorero_maleficio", mano, -2.0, 0.9)
	var s := _hacia_la_sombra(o.global_position, q.global_position)
	var der := UP.cross(s)
	var largo := largo_sombra(o)
	for i in 3:
		var sale := 0.10 + CLAVO * i
		var x := ser("clavo", 1.15, "", false)
		var n := Kit.animado(e, mano, sale + VUELA_CLAVO)
		n.add_child(x["n"])
		n.visible = false
		var cin := [Luz.cinta(e, false, 0.18, 0.14, Color(MORADO, 0.9))]
		var pie := T.sigue(o, func(x: Node3D) -> Vector3: return _pie_del_clavo(x.global_position, s, der, largo, i))
		n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
			var u := (k.t - sale) / VUELA_CLAVO
			if u < 0.0:
				return
			k.visible = true
			var p: Vector3 = pie.call()
			k.global_position = mano.lerp(p + UP * 1.6, minf(1.0, u * 1.6)) if u < 0.625 else (p + UP * 1.6).lerp(p, (u - 0.625) / 0.375)
			if is_instance_valid(cin[0]):
				cin[0].agregar(k.global_position + UP * 0.5)
		n.al_final = func(_n) -> void: llega.call(i)
		n.tree_exiting.connect(func() -> void: T.suelta_cintas(cin))


static func _hacia_la_sombra(c: Vector3, luz: Vector3) -> Vector3:
	var s := c - luz                                         # la sombra cae hacia el otro lado del farol, un poco de costado para que se vea
	s.y = 0.0
	s = s.normalized() if s.length() > 0.2 else Vector3(0, 0, 1)
	return s.rotated(UP, -0.75)


static func _pie_del_clavo(c: Vector3, s: Vector3, der: Vector3, largo: float, i: int) -> Vector3:
	return c + s * largo * (0.72 if i == 0 else 0.54) + der * largo * (0.0 if i == 0 else 0.30 if i == 1 else -0.30)


# ------------------------------------------------------------------ el hilo maldito

## El hilo sale de su palma hacia el primero, y de ahí pasa a los otros (cada Marca dibuja su tramo).
static func tira_hilo(e: Node, q: Node3D, o: Node3D) -> void:
	var h := Luz.Haz.new(T.COL["sombra"][0], T.COL["sombra"][1])
	var de := T.palma(q)
	Son.ef("mt_espiritu", de, -2.0)
	var n := Kit.animado(e, de, 0.34)
	n.add_child(h)
	var fin := T.sigue(o, T.pecho)
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		h.apuntar(de, de.lerp(fin.call(), clampf(k.t / 0.18, 0.0, 1.0)), 0.05, 1.0 - smoothstep(0.22, 0.34, k.t))


## Lo que le hicieron a uno le llega a los otros.
static func corre_por_el_hilo(e: Node, de: Node3D, a: Node3D) -> void:
	Luz.destello(e, T.pecho(a), 1.4, 0.2, Color(ROSA, 1.0))
	Leon.chispas(e, T.pecho(a), 6, 4.0, CHISPA_M)
	var h := Luz.Haz.new(MORADO, Color(1.0, 0.95, 1.0))
	var n := Kit.animado(e, T.pecho(de), 0.16)
	n.add_child(h)
	var va := [T.sigue(de, T.pecho), T.sigue(a, T.pecho)]
	n.paso = func(_k: Kit.Animado, f: float, _dt: float) -> void:
		h.apuntar(va[0].call(), va[1].call(), 0.11 * (1.0 - f), 1.0 - f)


# ------------------------------------------------------------------ los ojos de la lechuza

## Sale del tótem (o de él), abre las alas detrás suyo, abre los ojos a los 0,58 y a los 1,27 los clava en cada uno de L.
static func lechuza(lz, q: Node3D, L: Array) -> void:
	var e: Node = lz._escena()
	var d := T.frente(q)
	var x := ser("lechuza", 1.0, "Abre", true, Color(0.44, 0.14, 0.72), 0.74)
	var boca := T.farol(q)
	if q.has_meta("totem") and is_instance_valid(q.get_meta("totem")):
		boca = (q.get_meta("totem") as Node3D).lugar + UP * 1.25
	var fin := q.global_position - d * 1.1 + UP * 3.7
	var rumbo := atan2(d.x, d.z)
	var cam := e.get_viewport().get_camera_3d()
	var otro_lado := cam != null and (cam.global_position - q.global_position).dot(d) < -0.5
	if otro_lado:                                            # el que mira está detrás de él, como quien lo juega: aparece del otro lado de los enemigos, de frente
		var medio := q.global_position + d * 4.0
		for i in L.size():
			medio = (medio if i > 0 else Vector3.ZERO) + (L[i] as Node3D).global_position * (1.0 / L.size())
		var v := medio - q.global_position
		v.y = 0.0
		var hacia := v.normalized() if v.length() > 0.3 else d
		fin = T.pisa(lz, q.global_position + hacia * clampf(v.length() + 2.8, 4.8, 11.0), q.global_position.y) + UP * 2.9
		rumbo = atan2(-hacia.x, -hacia.z)
	if cam != null:                                          # hacia ellos, pero que se le vea la cara
		var ojo := cam.global_position - fin
		rumbo = lerp_angle(rumbo, atan2(ojo.x, ojo.z), 0.40)
	var n := Kit.animado(e, boca, 2.75)
	n.add_child(x["n"])
	n.rotation.y = rumbo
	Luz.destello(e, boca, 2.6, 0.35, Color(ROSA, 1.0))
	Son.ef("buho_despega", boca, 2.0, 0.8)
	Son.ef("mt_espiritu", boca, -1.0)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": T.nn(q, 46), "vida": 0.9, "dura": 1.9, "color": CHISPA_M, "tam": [0.10, 0.26], "forma": "caja", "caja": Vector3(2.2, 0.9, 0.3), "dir": -UP, "abre": 30.0,
			"vel": [0.2, 1.2]})
	var ojos: Array[Node3D] = []
	var brillan: Array[Node3D] = []
	for mi: MeshInstance3D in (x["n"] as Node3D).find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("Pupila"):
			ojos.append(mi)
		if String(mi.name).begins_with("Pupila") or String(mi.name).begins_with("Ojo"):
			brillan.append(mi)
	var el := T.sigue(q, T.pies)
	var lugar := [fin]                                       # detrás de él, lo sigue sin apuro
	var ca := T.cal(q)
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		var u := 1.0 - pow(1.0 - clampf(k.t / 0.46, 0.0, 1.0), 2.4)
		if not otro_lado:
			lugar[0] = (lugar[0] as Vector3).lerp(el.call() - d * 1.1 + UP * 3.7, 0.08)
		k.global_position = boca.lerp(lugar[0], u) + UP * 0.10 * sin(k.t * 3.0)
		(x["n"] as Node3D).scale = Vector3.ONE * lerpf(0.10, 1.0, u)
		T.deshace(x["m"], (k.t - 2.25) / 0.48)
		if k.t > 2.35:
			for mi in brillan:
				mi.visible = false
	T._en(e, 0.58, func() -> void:
		Son.ef("buho_eclipse", lugar[0], 2.0)
		if ca < 2:
			Luz.relampago(e, (lugar[0] as Vector3) + d * (-1.0 if otro_lado else 1.0), Color(1.0, 0.80, 0.40), 5.0, 14.0, 0.7)
		for o in ojos:
			if is_instance_valid(o):
				Luz.destello(e, o.global_position, 2.6, 0.40, Color(1.0, 0.94, 0.62, 1.0)))
	T._en(e, MIRA_LECHUZA, func() -> void:
		Son.ef("buho_rayo", lugar[0], 2.0)
		Son.ef("valkiria_rayo", lugar[0], -1.0, 0.7)
		for o in ojos:
			if is_instance_valid(o):
				Luz.destello(e, o.global_position, 4.4, 0.35, Color(1.0, 0.96, 0.75, 1.0))
		for i in L.size():
			var b = L[i]
			if not is_instance_valid(b) or ojos.is_empty():
				continue
			var h := Luz.Haz.new(MORADO, Color(1.0, 0.95, 0.80))
			var a := Kit.animado(e, lugar[0], 0.34)
			a.add_child(h)
			var ojo: Node3D = ojos[i % ojos.size()]
			a.paso = func(_k: Kit.Animado, f: float, _dt: float) -> void:
				if is_instance_valid(b) and is_instance_valid(ojo):
					h.apuntar(ojo.global_position, T.pecho(b), 0.10 * (1.0 - 0.6 * f), 1.0 - smoothstep(0.6, 1.0, f)))


## Todo lo que llevaba encima revienta junto. veces: cuántas maldiciones distintas.
static func estalla(e: Node, q: Node3D, o: Node3D, veces: int) -> void:
	var c := o.global_position
	var h := T.pecho(o)
	Luz.destello(e, h, 2.8 + 1.5 * veces, 0.30, Color(1.0, 0.90, 1.0, 1.0))
	Luz.destello(e, h, 2.2 + 1.2 * veces, 0.50, Color(MORADO, 0.9), "suave")
	if T.cal(q) < 2:
		Luz.relampago(e, h, MORADO, 3.0 + veces, 7.0, 0.45)
	for i in veces:
		Luz.onda(e, c + UP * (0.07 + 0.01 * i), 0.3, 1.5 + 0.9 * i, 0.45 + 0.10 * i, Color(1.0, 0.45 + 0.15 * i, 1.0, 1.0))
	Luz.soltar(e, h, {"tex": "llama", "n": T.nn(q, 26 * veces), "vida": 0.7, "color": LLAMA_M, "tam": [0.4, 0.8 + 0.25 * veces], "curva": "llama", "forma": "esfera", "r": 0.35, "afuera": true, "alza": 0.9,
			"vel": [1.5, 3.0 + 1.6 * veces], "freno": 3.0})
	Leon.chispas(e, h, T.nn(q, 18 * veces), 6.0 + veces, CHISPA_M)
	Son.ef("mt_cae_cumbre" if veces >= 3 else "impacto_magia", c, 0.0, 1.2)
	Kit.texto(e, coronilla(o) + UP * 0.5, "x%d" % veces, ROSA if veces < 3 else Color(1.0, 0.86, 0.30), 56 + 18 * veces, 1.3)
