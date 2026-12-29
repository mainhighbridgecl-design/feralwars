extends RefCounted
## Las habilidades del Chamán nuevo que faltaba mostrar: tótem de tormenta, Gran espíritu, ballena con amigos, las maldiciones y las pasivas. Solo para el video: nada de esto está en el juego.
## Lo llama previa_chaman.gd con las órdenes que no conoce. Los modelos los hace herramientas/chaman_maldiciones.py.

const P1 := preload("res://herramientas/mastin_tibetano_pelicula/previa_chaman.gd")
const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Kit := preload("res://juego3d/habilidades/kit.gd")
const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")
const UP := Vector3.UP
const MORADO := Color(0.86, 0.22, 0.86)
const ROSA := Color(1.0, 0.72, 1.0)
const VERDE := Color(0.62, 1.0, 0.52)
const BRUMA := [[0.0, Color(0.72, 0.36, 0.86, 0.0)], [0.12, Color(0.80, 0.46, 0.92, 0.95)], [0.55, Color(0.58, 0.26, 0.72, 0.72)], [1.0, Color(0.36, 0.12, 0.48, 0.0)]]
const CHISPA_M := [[0.0, Color(1.0, 0.92, 1.0, 1.0)], [0.4, Color(1.0, 0.48, 0.96, 1.0)], [1.0, Color(0.6, 0.05, 0.7, 0.0)]]
const LLAMA_M := [[0.0, Color(1.0, 0.86, 1.0, 0.0)], [0.12, Color(1.0, 0.60, 0.98, 0.9)], [0.5, Color(0.86, 0.18, 0.90, 0.75)], [1.0, Color(0.35, 0.02, 0.50, 0.0)]]

static var cuervos := {}
static var ratones := {}
static var clavados := {}


static func haz(p, c: Array) -> void:
	match str(c[2]):
		"lugar": P1.lugar = P1._suelo(p, p.j.global_position + _al(p, float(c[4]) if c.size() > 4 else 0.0) * float(c[3]))
		"limpio": _limpio()
		"truenos": truenos(p, float(c[3]), int(c[4]))
		"cura": cura(p, float(c[3]))
		"protege": protege(p, float(c[3]))
		"contra": contra(p, str(c[3]), str(c[4]))
		"nocae": nocae(p, str(c[3]), str(c[4]))
		"espera": _espera(p)
		"persigue": persigue(p, float(c[3]))
		"cuervo": cuervo(p, str(c[3]), float(c[4]), float(c[5]), float(c[6]) if c.size() > 6 else 0.75)
		"ataca": ataca(p, str(c[3]), str(c[4]) if c.size() > 4 else "")
		"pica": pica(p, str(c[3]), str(c[4]), float(c[5]) if c.size() > 5 else 1.0)
		"raton": raton(p, str(c[3]), float(c[4]))
		"patea": patea(p, str(c[3]))
		"clava": clava(p, str(c[3]), float(c[4]), float(c[5]))
		"huye": huye(p, str(c[3]), float(c[4]), float(c[5]))
		"lechuza": lechuza(p, c[3])
		"alma": alma(p, float(c[3]))
		"luz": luz(p, float(c[3]), float(c[4]))
		"letra": letrero(p, _coronilla_de(p.bichos.get(str(c[3]), p.amigos.get(str(c[3]), p.j))), str(c[4]), ROSA, float(c[5]) if c.size() > 5 else 1.0)
		_: push_error("previa: no conozco «%s»" % str(c[2]))


static func _limpio() -> void:
	cuervos.clear()
	ratones.clear()
	clavados.clear()


## Hacia dónde mira él, más esos grados.
static func _al(p, grados: float) -> Vector3:
	var a: float = p.j._angulo + deg_to_rad(grados)
	return Vector3(sin(a), 0, cos(a))


static func _coronilla_de(o) -> Vector3:
	return Leon._pecho_de(o, 1.12)


# ------------------------------------------------------------------ piezas

## Un ser de los de chaman_maldiciones.py. de_luz: lo pinta de maldición; si no, va con sus colores.
static func ser(nombre: String, esc: float, clip: String, de_luz := true, color := Color(0.40, 0.10, 0.58), cuerpo := 0.92) -> Dictionary:
	var g := (load(P1.ANIMAL % nombre) as PackedScene).instantiate() as Node3D
	var m: ShaderMaterial = null
	if de_luz:
		m = A.de_luz(color, Color(1.0, 0.70, 1.0), 0.97, 0.60)
		m.set_shader_parameter("cuerpo", cuerpo)
	var planos := {"Ojo": Color(1, 1, 1), "Iris": Color(1.0, 0.80, 0.16), "Pupila": Color(0.07, 0.01, 0.12), "Negro": Color(0.03, 0.03, 0.05), "Runa": Color(1.0, 0.45, 0.95)}
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		mi.lod_bias = 128.0
		if de_luz:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var mt := mi.mesh.surface_get_material(i)
			var n := "" if mt == null else mt.resource_name
			if planos.has(n):
				var s := StandardMaterial3D.new()
				s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				s.albedo_color = planos[n]
				mi.set_surface_override_material(i, s)
			else:
				mi.set_surface_override_material(i, m if de_luz else Leon.mate())
	g.scale = Vector3.ONE * esc
	var ap := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		for n in ap.get_animation_list():
			if n in ["Vuela", "Posa", "Tiembla", "Bola"]:
				ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
		ap.play(clip)
	return {"n": g, "ap": ap, "m": m}


## Un número o una palabra que salta y se va, siempre de cara a la cámara.
static func letrero(p, donde: Vector3, texto: String, color: Color, tam := 1.0, dur := 1.15) -> void:
	var l := Label3D.new()
	var f := FontVariation.new()
	f.base_font = load("res://juego/fuentes/Montserrat.ttf")
	f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 900}
	l.font = f
	l.text = texto
	l.font_size = 120
	l.outline_size = 34
	l.pixel_size = 0.0042 * tam
	l.modulate = color
	l.outline_modulate = Color(0.12, 0.05, 0.18)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.render_priority = 20
	l.outline_render_priority = 19
	var n := Kit.animado(p.w, donde, dur)
	n.add_child(l)
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var u := minf(1.0, x.t / 0.16)
		l.scale = Vector3.ONE * maxf(0.01, u * (1.0 + 0.45 * sin(PI * u)))
		x.global_position = donde + UP * (0.55 * (1.0 - pow(1.0 - minf(1.0, x.t / dur), 2.0)))
		var a := 1.0 - smoothstep(dur - 0.3, dur, x.t)
		l.modulate.a = a
		l.outline_modulate.a = a
	n.paso.call(n, 0.0, 0.0)


static func _nube(w: Node, c: Vector3, n := 46, r := 0.6, tam := 1.0) -> void:
	Luz.soltar(w, c, {"tex": "humo", "tapa": 0.95, "n": n, "vida": 0.85, "color": BRUMA, "tam": [0.8 * tam, 1.7 * tam], "curva": "crece", "forma": "esfera", "r": r, "afuera": true, "alza": 0.4, "vel": [0.8, 2.6], "freno": 2.6})
	Leon.chispas(w, c, int(n * 0.7), 6.5, CHISPA_M)


# ------------------------------------------------------------------ tótem de tormenta: la nube les tira a todos, uno por uno

static func truenos(p, cada: float, veces: int) -> void:
	var c := P1.lugar
	var bs := P1._todos(p, P1.R + 0.6)
	for i in veces:
		P1._en(p, cada * i + 0.01, func() -> void:
			var b = bs[i % bs.size()]
			if not is_instance_valid(b):
				return
			var q: Vector3 = b.global_position
			P1.rayo(p.w, c + UP * 3.0, q + UP * 0.1, 0.30, 0.075)
			Luz.destello(p.w, Leon._pecho_de(b), 2.6, 0.26, Color(1.0, 0.97, 0.70, 1.0))
			Luz.relampago(p.w, q + UP, Color(1.0, 0.88, 0.40), 4.0, 6.0, 0.25)
			Luz.onda(p.w, q + UP * 0.07, 0.2, 1.3, 0.35, Color(1.0, 0.90, 0.35, 1.0))
			Leon.chispas(p.w, q + UP * 0.4, 18, 6.5, P1.RAMPA["rayo"])
			Son.ef("valkiria_rayo", q, -2.0, 1.15)
			b.recibir_golpe(12))


# ------------------------------------------------------------------ los amigos

static func _cerca(p, r: float, c: Vector3) -> Array:
	return p.amigos.values().filter(func(o) -> bool: return is_instance_valid(o) and (o as Node3D).global_position.distance_to(c) < r)


static func cura(p, r: float) -> void:
	for o: Node3D in _cerca(p, r, P1.lugar):
		A.cura(p.w, o, 1.2)
		letrero(p, _coronilla_de(o), "+120", VERDE, 0.95)
	Son.ef("hab_curar", P1.lugar, 1.0)


## Mientras dura, a los suyos nadie los puede tirar: un aro en el suelo y la luz que les sube.
static func protege(p, dur: float) -> void:
	for o: Node3D in _cerca(p, 9.0, p.j.global_position) + [p.j]:
		var c := o.global_position + UP * 0.06
		Luz.marca(o, c, 1.05, dur, Color(0.42, 1.0, 0.46, 0.95), "runas", 0.5)
		Luz.marca(o, c + UP * 0.01, 1.10, dur, Color(0.80, 1.0, 0.70, 0.9), "anillo", 0.0)
		Luz.soltar(o, c, {"tex": "destello", "tapa": 0.25, "n": 22, "vida": 1.0, "dura": dur, "color": A.SAVIA, "tam": [0.10, 0.24], "forma": "anillo", "r": 0.95, "dir": UP, "abre": 6.0, "vel": [1.0, 2.2]})


## Ese bicho se la agarra con ese amigo.
static func contra(p, k: String, a: String) -> void:
	var b = p.bichos[k]
	b.jugador = p.amigos[a]
	b._enfriamiento = 999.0
	b._empezar_caza()


static func nocae(p, k: String, a: String) -> void:
	var b = p.bichos[k]
	var o: Node3D = p.amigos[a]
	b._atacar()
	b._enfriamiento = 999.0
	P1._en(p, float(b._dur_telegr) * 0.60, func() -> void:
		var c := Leon._pecho_de(o, 0.5)
		var d: Vector3 = (b.global_position - o.global_position).normalized()
		Luz.aro(p.w, c + d * 0.55, d, 0.25, 1.25, 0.45, Color(0.70, 1.0, 0.60, 1.0))
		Luz.destello(p.w, c + d * 0.5, 2.6, 0.28, Color(0.90, 1.0, 0.75, 1.0))
		Leon.chispas(p.w, c + d * 0.5, 18, 5.0, A.SAVIA)
		letrero(p, _coronilla_de(o), "¡No cae!", VERDE, 0.85, 1.3)
		Son.ef("hab_escudo", c, 1.0))


# ------------------------------------------------------------------ maldición: el cuervo en la cabeza

## Nadie ataca hasta que se lo pidan (hay que recordárselo a cada rato: después del susto, el oso vuelve a contar).
static func _espera(p) -> void:
	var n := Kit.animado(p.w, p.j.global_position, 60.0)
	n.paso = func(_x: Kit.Animado, _f: float, _dt: float) -> void:
		for b in p.bichos.values():
			if is_instance_valid(b):
				b._enfriamiento = 9999.0
				if b._kit != null and b._kit.get("_pausa") != null:
					b._kit._pausa = 9999.0


## Lo persiguen corriendo, sin pegarle.
static func persigue(p, rapidez: float) -> void:
	var i := 0
	for b in p.bichos.values():
		b.set_meta("v", rapidez - 0.28 * i)                  # cada uno a lo suyo: si no, terminan los tres en el mismo lugar
		i += 1
		b._empezar_caza()
		if b._kit != null:
			b._kit._estado = "caza"


## La coronilla, siguiendo lo que hace su cabeza. alto, dz: dónde queda en reposo, en las medidas del modelo.
static func _cabeza(b: Node3D, alto: float, dz: float) -> Vector3:
	var k = b._kit
	if k == null or k.esq == null or int(k._cabeza) < 0:
		return Leon._pecho_de(b, 1.0)
	var e: Skeleton3D = k.esq
	var r := e.get_bone_global_rest(k._cabeza)
	return e.global_transform * (e.get_bone_global_pose(k._cabeza) * (r.affine_inverse() * Vector3(r.origin.x, alto, r.origin.z + dz)))


static func cuervo(p, k: String, alto: float, dz: float, llega := 0.75) -> void:
	var b: Node3D = p.bichos[k]
	var q := ser("cuervo", 1.45, "Vuela")
	var de: Vector3 = p.j.vivo.lugar("FarolT").origin
	var lado := _al(p, 90.0)
	var n := Kit.animado(p.w, de, 60.0)
	n.add_child(q["n"])
	var s := [de, false]
	Luz.destello(p.w, de, 1.8, 0.3, Color(ROSA, 1.0))
	_nube(p.w, de, 14, 0.2, 0.4)
	Son.ef("cuervo_agorero_graznido", de, 1.0)
	Son.ef("cuervo_agorero_aletazo", de, 0.0, 1.1)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "suave", "tapa": 0.6, "n": 26, "vida": 0.5, "dura": llega, "color": BRUMA, "tam": [0.15, 0.35], "forma": "esfera", "r": 0.12, "vel": [0.0, 0.3]})
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(b):
			x.queue_free()
			return
		var fin := _cabeza(b, alto, dz)
		if x.t < llega:
			var u := x.t / llega
			var v := 1.0 - pow(1.0 - u, 1.7)
			var pos := de.lerp(fin, v) + UP * 1.35 * sin(PI * v) + lado * 1.0 * sin(PI * v)
			var d: Vector3 = pos - (s[0] as Vector3)
			s[0] = pos
			x.global_position = pos
			if d.length() > 0.003:
				d.y *= 0.5
				x.basis = P1._mira(d)
			return
		if not s[1]:
			s[1] = true
			(q["ap"] as AnimationPlayer).play("Posa")
			Luz.destello(p.w, fin + UP * 0.2, 1.8, 0.25, Color(ROSA, 1.0))
			Leon.chispas(p.w, fin, 14, 3.5, CHISPA_M)
			Son.ef("cuervo_agorero_aletazo", fin, -2.0, 1.3)
		x.global_position = fin
		x.basis = Basis(UP, float(b._modelo.global_rotation.y) + 0.25)
	cuervos[k] = {"n": n, "q": q, "alto": alto, "dz": dz}


static func pica(p, k: String, texto: String, tam := 1.0) -> void:
	if not cuervos.has(k):
		return
	var q: Dictionary = cuervos[k]["q"]
	var ap: AnimationPlayer = q["ap"]
	ap.play("Pica")
	ap.queue("Posa")
	var b = p.bichos[k]
	Son.ef("cuervo_agorero_picotazo", b.global_position, 3.0)
	for i in 2:
		P1._en(p, 0.17 + 0.16 * i, func() -> void:
			if is_instance_valid(b):
				var c := _cabeza(b, cuervos[k]["alto"], cuervos[k]["dz"])
				Luz.destello(p.w, c + UP * 0.05, 1.5 + 0.4 * tam, 0.2, Color(1.0, 0.90, 1.0, 1.0))
				Leon.chispas(p.w, c, 12, 4.5, CHISPA_M))
	P1._en(p, 0.18, func() -> void:
		if is_instance_valid(b):
			b.recibir_golpe(int(8 * tam))
			if texto != "":
				letrero(p, _cabeza(b, cuervos[k]["alto"], cuervos[k]["dz"]) + UP * 0.75, texto, ROSA, tam))


## Pega su golpe de siempre, y si lleva el cuervo encima, el cuervo lo pica.
static func ataca(p, k: String, texto: String) -> void:
	var b = p.bichos[k]
	b._atacar()
	b._enfriamiento = 9999.0
	P1._en(p, 0.30, func() -> void: pica(p, k, texto))


# ------------------------------------------------------------------ maldición: vuélvete ratón

static func raton(p, k: String, esc: float) -> void:
	var b = p.bichos[k]
	var w: Node = p.w
	var de: Vector3 = A.palma(p.j)
	var fin := Leon._pecho_de(b)
	var cin := [Luz.cinta(w, false, 0.30, 0.26, Color(MORADO, 0.95))]        # en una lista: se borran solas
	var n := Kit.animado(w, de, 0.36)
	Son.ef("cuervo_agorero_maleficio", de, 2.0)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": 40, "vida": 0.45, "dura": 0.34, "color": CHISPA_M, "tam": [0.12, 0.30], "forma": "esfera", "r": 0.15, "vel": [0.2, 1.0]})
	n.paso = func(x: Kit.Animado, f: float, _dt: float) -> void:
		var a := f * 9.0
		x.global_position = de.lerp(fin, f) + (UP * cos(a) + _al(p, 90.0) * sin(a)) * 0.35 * sin(PI * f)
		if is_instance_valid(cin[0]):
			cin[0].agregar(x.global_position)
	n.tree_exiting.connect(func() -> void:
		if is_instance_valid(cin[0]):
			cin[0].sigue = false)
	P1._en(p, 0.36, func() -> void:
		var c: Vector3 = b.global_position
		Luz.destello(w, fin, 5.0, 0.30, Color(1.0, 0.88, 1.0, 1.0))
		Luz.relampago(w, fin, MORADO, 5.0, 8.0, 0.4)
		_nube(w, c + UP * 0.9, 60, 0.9, 1.15)
		Luz.onda(w, c + UP * 0.07, 0.3, 2.4, 0.5, Color(MORADO, 1.0))
		Son.ef("raton_bomba", c, 2.0)
		b._modelo.visible = false
		var q := ser("ratoncito", esc, "Mira", false)
		var r := Kit.animado(w, c, 60.0)
		r.add_child(q["n"])
		var ojo: Vector3 = p.libre.global_position - c
		var hacia_el: Vector3 = p.j.global_position - c
		r.rotation.y = lerp_angle(atan2(ojo.x, ojo.z), atan2(hacia_el.x, hacia_el.z), 0.42)
		r.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
			var u := minf(1.0, x.t / 0.22)
			(q["n"] as Node3D).scale = Vector3.ONE * esc * maxf(0.01, u * (1.0 + 0.5 * sin(PI * u)))
		(q["ap"] as AnimationPlayer).queue("Tiembla")
		P1._en(p, 0.25, func() -> void: Son.ef("raton_herido_2", c, 3.0, 1.35))
		ratones[k] = {"n": r, "q": q, "b": b})


## Sale volando como pelota, hasta que se pierde de vista.
static func patea(p, k: String) -> void:
	var r: Kit.Animado = ratones[k]["n"]
	var q: Dictionary = ratones[k]["q"]
	var de := r.global_position
	var d := A.frente(p.j)
	var ojo: Vector3 = (de - p.libre.global_position)
	ojo.y = 0.0
	var v := d * 3.5 + ojo.normalized() * 15.0 + UP * 11.5                 # hacia adelante y al fondo, para que se lo vea irse
	var t0 := r.t
	(q["ap"] as AnimationPlayer).play("Bola")
	Luz.destello(p.w, de + UP * 0.4, 4.2, 0.25, Color(1.0, 1.0, 0.92, 1.0))
	Luz.onda(p.w, de + UP * 0.07, 0.3, 2.2, 0.4, Color(1.0, 0.95, 0.75, 1.0))
	Leon.chispas(p.w, de + UP * 0.4, 26, 8.0, Luz.CHISPA)
	Son.ef("impacto_contundente", de, 3.0)
	Son.ef("raton_herido_3", de, 4.0, 1.4)
	Son.ef("raton_voltereta", de, 2.0, 1.2)
	var cin := [Luz.cinta(p.w, false, 0.45, 0.22, Color(1.0, 0.92, 0.98, 0.85))]
	var fin := [false]
	r.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var s := x.t - t0
		if s > 1.45:
			if not fin[0]:
				fin[0] = true
				(q["n"] as Node3D).visible = false
				if is_instance_valid(cin[0]):
					cin[0].sigue = false
				Luz.destello(p.w, x.global_position, 9.0, 0.55, Color(1.0, 1.0, 1.0, 1.0))
				Son.ef("hab_luz", p.j.global_position, 2.0, 1.6)
			return
		x.global_position = de + UP * 0.3 + v * s - UP * 4.6 * s * s
		x.basis = Basis(Vector3(d.z, 0.2, -d.x).normalized(), -s * 17.0)
		(q["n"] as Node3D).scale = Vector3.ONE * float(1.3 + 1.6 * s)         # un poco más grande mientras se aleja: si no, se pierde
		if is_instance_valid(cin[0]):
			cin[0].agregar(x.global_position)


# ------------------------------------------------------------------ maldición: la sombra clavada

static func _liso(c: Color) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.albedo_color = c
	s.disable_fog = true
	return s


static func clava(p, k: String, grados: float, dur: float) -> void:
	var b: Node3D = p.bichos[k]
	var w: Node = p.w
	var f0 := b.global_position
	var s := _al(p, grados)
	var largo := 1.9 if float(b.datos["alto"]) < 1.2 else 2.7
	var clavada := f0 + s * largo * 0.70
	var g := (load(P1.ANIMAL % "sombra") as PackedScene).instantiate() as Node3D
	var fondo := _liso(Color(0.05, 0.0, 0.09, 0.0))
	var borde := _liso(Color(1.0, 0.30, 0.90, 0.0))
	borde.render_priority = -1
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			mi.set_surface_override_material(i, borde if mi.mesh.surface_get_material(i).resource_name == "Borde" else fondo)
	var n := Kit.animado(w, f0, dur)
	n.add_child(g)
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(b):
			x.queue_free()
			return
		var f := P1._suelo(p, b.global_position)
		var eje := clavada - f
		eje.y = 0.0
		var z := maxf(0.05, eje.length()) / 0.70
		var sale := smoothstep(0.0, 0.22, x.t)
		var ancho := largo * pow(largo / z, 0.60) * lerpf(0.4, 1.0, sale)
		var dir := eje.normalized()
		x.global_transform = Transform3D(Basis(UP.cross(dir) * ancho, UP, dir * z), f + UP * 0.045)
		var a := sale * (1.0 - smoothstep(dur - 0.3, dur, x.t))
		fondo.albedo_color.a = 0.86 * a
		borde.albedo_color.a = (0.80 + 0.20 * sin(x.t * 7.0)) * a
	n.paso.call(n, 0.0, 0.0)
	Son.ef("cuervo_agorero_maleficio", f0, 0.0, 0.9)
	var mano: Vector3 = A.palma(p.j)
	var der := UP.cross(s)
	var L := []
	for i in 3:
		var pos: Vector3 = clavada + s * largo * (0.02 if i == 0 else -0.16) + der * largo * (0.0 if i == 0 else 0.36 if i == 1 else -0.36)
		var q := ser("clavo", 1.15, "", false)
		var c := Kit.animado(w, mano, dur - 0.05 * i)
		c.add_child(q["n"])
		var sal := 0.10 + 0.13 * i
		var vuela := 0.24
		var cae := [false]
		var tuerce := Basis(Vector3(cos(i * 2.1), 0, sin(i * 2.1)), 0.20)
		var cin := [Luz.cinta(w, false, 0.18, 0.14, Color(MORADO, 0.9))]
		c.visible = false
		c.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
			var t := x.t - sal
			if t < 0.0:
				return
			x.visible = true
			if t < vuela:
				var u := t / vuela
				x.global_position = mano.lerp(pos + UP * 1.6, minf(1.0, u * 1.6)) if u < 0.625 else (pos + UP * 1.6).lerp(pos, (u - 0.625) / 0.375)
				x.basis = tuerce
				if is_instance_valid(cin[0]):
					cin[0].agregar(x.global_position + UP * 0.5)
				return
			if not cae[0]:
				cae[0] = true
				if is_instance_valid(cin[0]):
					cin[0].sigue = false
				Leon.polvo(w, pos, 0.35, 6, 0.3, 0.4)
				Leon.chispas(w, pos + UP * 0.2, 14, 5.0, CHISPA_M)
				Luz.onda(w, pos + UP * 0.08, 0.1, 0.9, 0.35, Color(MORADO, 1.0))
				Luz.destello(w, pos + UP * 0.8, 1.5, 0.22, Color(ROSA, 1.0))
				Son.ef("mt_toc", pos, 3.0, 1.1 + 0.1 * i)
			var z := t - vuela
			x.global_position = pos - UP * 0.16
			x.basis = tuerce * Basis(Vector3(1, 0, 0), 0.22 * exp(-z * 9.0) * sin(z * 55.0))
			(q["n"] as Node3D).scale = Vector3.ONE * 1.15 * (1.0 - smoothstep(dur - 0.25 - sal, dur - 0.05 - sal, t))
		L.append(c)
	clavados[k] = {"n": n, "clavos": L}


## Sale corriendo, la sombra se estira como elástico y lo trae de vuelta.
static func huye(p, k: String, grados: float, hasta: float) -> void:
	var b = p.bichos[k]
	var f0: Vector3 = b.global_position
	var u := _al(p, grados)
	var n := Kit.animado(p.w, f0, 1.75)
	var s := [0.0, false, false]
	Son.ef("raton_alerta", f0, 2.0)
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(b):
			return
		var t := x.t
		var e := 0.0
		if t < 0.50:
			e = hasta * (1.0 - pow(1.0 - t / 0.50, 2.0))
		elif t < 1.10:
			e = hasta + 0.05 * sin(t * 47.0) + 0.10 * (t - 0.50)
		elif t < 1.27:
			e = lerpf(hasta, -0.25, pow((t - 1.10) / 0.17, 1.5))
		else:
			e = lerpf(-0.25, 0.0, minf(1.0, (t - 1.27) / 0.30))
		b.global_position = P1._suelo(p, f0 + u * e) + UP * (0.55 * sin(PI * clampf((t - 1.10) / 0.40, 0.0, 1.0)))
		if t < 1.10:
			b._angulo = atan2(u.x, u.z)
			b._modelo.rotation.y = lerp_angle(b._modelo.rotation.y, b._angulo, 0.45)
			if b._kit != null:
				b._kit._v = 3.4
				b._kit._antes = b.global_position
			if t > float(s[0]):
				s[0] = t + 0.07
				Leon.polvo(p.w, b.global_position - u * 0.25, 0.18, 2, 0.22, 0.35)
			if t > 0.52 and not s[2]:
				s[2] = true
				Son.ef("mt_cruje", b.global_position, 1.0, 1.4)
		elif not s[1]:
			s[1] = true
			Son.ef("ardilla_resorterazo", b.global_position, 3.0, 0.9)
			Son.ef("raton_herido_1", b.global_position, 2.0)
			P1._en(p, 0.38, func() -> void:
				if is_instance_valid(b):
					Leon.polvo(p.w, b.global_position, 0.5, 10, 0.35, 0.5)
					Son.ef("impacto_contundente", b.global_position, -4.0, 1.3)
					Estados.de(b).aplicar("aturdido", 0.7))


# ------------------------------------------------------------------ definitiva: los ojos de la lechuza

## Del tótem sale la lechuza, abre las alas, abre los ojos, y todo lo que está maldito revienta. L: [[bicho, cuántas maldiciones lleva], …]
static func lechuza(p, L: Array) -> void:
	var j: Node3D = p.j
	var w: Node = p.w
	var d := A.frente(j)
	var q := ser("lechuza", 1.0, "Abre", true, Color(0.44, 0.14, 0.72), 0.74)
	var boca: Vector3 = j.vivo.lugar("FarolT").origin - UP * 0.35
	if is_instance_valid(P1.totem):
		boca = P1.lugar + UP * 1.25
	var ojo: Vector3 = p.libre.global_position - j.global_position
	var rumbo := lerp_angle(atan2(d.x, d.z), atan2(ojo.x, ojo.z), 0.40)                   # hacia ellos, pero que se le vea la cara
	var fin := j.global_position - d * 1.3 + UP * 3.55
	var n := Kit.animado(w, boca, 2.75)
	n.add_child(q["n"])
	n.rotation.y = rumbo
	Luz.destello(w, boca, 2.6, 0.35, Color(ROSA, 1.0))
	Son.ef("buho_despega", boca, 3.0, 0.8)
	Son.ef("mt_espiritu", boca, 0.0)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": 46, "vida": 0.9, "dura": 1.9, "color": CHISPA_M, "tam": [0.10, 0.26], "forma": "caja", "caja": Vector3(2.2, 0.9, 0.3), "dir": -UP, "abre": 30.0, "vel": [0.2, 1.2]})
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var u := 1.0 - pow(1.0 - clampf(x.t / 0.46, 0.0, 1.0), 2.4)
		x.global_position = boca.lerp(fin, u) + UP * 0.10 * sin(x.t * 3.0)
		(q["n"] as Node3D).scale = Vector3.ONE * lerpf(0.10, 1.0, u)
		P1._deshace(q["m"], (x.t - 2.25) / 0.48)
		for mi: MeshInstance3D in (q["n"] as Node3D).find_children("*", "MeshInstance3D", true, false) if x.t > 2.35 else []:
			if String(mi.name).begins_with("Ojo") or String(mi.name).begins_with("Pupila"):
				mi.visible = false
	var ojos := func() -> Array:
		var o := []
		for l in ["D", "I"]:
			var m := (q["n"] as Node3D).find_child("Pupila" + l, true, false) as Node3D
			o.append(m.global_position)
		return o
	P1._en(p, 0.58, func() -> void:                                          # abre los ojos
		Son.ef("buho_eclipse", fin, 3.0)
		Luz.relampago(w, fin + _al(p, 0.0), Color(1.0, 0.80, 0.40), 5.0, 14.0, 0.7)
		for o: Vector3 in ojos.call():
			Luz.destello(w, o, 2.6, 0.40, Color(1.0, 0.94, 0.62, 1.0)))
	P1._en(p, 1.27, func() -> void:                                          # y los clava en cada uno
		Son.ef("buho_rayo", fin, 3.0)
		Son.ef("valkiria_rayo", fin, 0.0, 0.7)
		for o: Vector3 in ojos.call():
			Luz.destello(w, o, 4.4, 0.35, Color(1.0, 0.96, 0.75, 1.0))
		for i in L.size():
			var b = p.bichos.get(str(L[i][0]))
			if not is_instance_valid(b):
				continue
			var h := Luz.Haz.new(MORADO, Color(1.0, 0.95, 0.80))
			var a := Kit.animado(w, fin, 0.34)
			a.add_child(h)
			a.paso = func(x: Kit.Animado, f: float, _dt: float) -> void:
				if is_instance_valid(b) and is_instance_valid(q["n"]):
					h.apuntar(ojos.call()[i % 2], Leon._pecho_de(b), 0.10 * (1.0 - 0.6 * f), 1.0 - smoothstep(0.6, 1.0, f))
			P1._en(p, 0.10 + 0.07 * i, func() -> void: _estalla(p, str(L[i][0]), int(L[i][1]))))


static func _estalla(p, k: String, veces: int) -> void:
	var b = p.bichos[k]
	if not is_instance_valid(b):
		return
	var w: Node = p.w
	var c: Vector3 = b.global_position
	var h := Leon._pecho_de(b)
	Luz.destello(w, h, 2.8 + 1.5 * veces, 0.30, Color(1.0, 0.90, 1.0, 1.0))
	Luz.destello(w, h, 2.2 + 1.2 * veces, 0.50, Color(MORADO, 0.9), "suave")
	Luz.relampago(w, h, MORADO, 3.0 + veces, 7.0, 0.45)
	for i in veces:
		Luz.onda(w, c + UP * (0.07 + 0.01 * i), 0.3, 1.5 + 0.9 * i, 0.45 + 0.10 * i, Color(1.0, 0.45 + 0.15 * i, 1.0, 1.0))
	Luz.soltar(w, h, {"tex": "llama", "n": 26 * veces, "vida": 0.7, "color": LLAMA_M, "tam": [0.4, 0.8 + 0.25 * veces], "curva": "llama", "forma": "esfera", "r": 0.35, "afuera": true, "alza": 0.9, "vel": [1.5, 3.0 + 1.6 * veces], "freno": 3.0})
	Leon.chispas(w, h, 18 * veces, 6.0 + veces, CHISPA_M)
	Son.ef("mt_cae_cumbre" if veces >= 3 else "impacto_magia", c, 1.0, 1.2)
	b.recibir_golpe(14 * veces)
	if veces >= 3:
		Estados.de(b).aplicar("elevado", 1.0, 1.7)
	letrero(p, _coronilla_de(b) + UP * 0.25, "x%d" % veces, ROSA if veces < 3 else Color(1.0, 0.86, 0.30), 0.9 + 0.55 * (veces - 1), 1.5)
	if cuervos.has(k):
		var q: Dictionary = cuervos[k]["q"]
		var n: Kit.Animado = cuervos[k]["n"]
		cuervos.erase(k)
		(q["ap"] as AnimationPlayer).play("Vuela")
		var t0 := n.t
		var de := n.global_position
		n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
			var s := x.t - t0
			x.global_position = de + UP * 3.2 * s + _al(p, 60.0) * 2.0 * s
			P1._deshace(q["m"], s / 0.55)
			if s > 0.6:
				x.queue_free()
	if clavados.has(k):
		for cl: Kit.Animado in clavados[k]["clavos"]:
			if is_instance_valid(cl):
				var de := cl.global_position
				var t0 := cl.t
				var v := UP * randf_range(5.0, 7.0) + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
				cl.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
					var s := x.t - t0
					x.global_position = de + v * s - UP * 9.0 * s * s
					x.rotation.x = s * 14.0
					if s > 0.8:
						x.queue_free()
		if is_instance_valid(clavados[k]["n"]):
			clavados[k]["n"].queue_free()
		clavados.erase(k)


# ------------------------------------------------------------------ pasivas

## Cayó: su espíritu se asoma, y el tótem lo manda de vuelta.
static func alma(p, dur: float) -> void:
	var j: Node3D = p.j
	var m := A.de_luz(Color(0.46, 0.90, 1.0), Color(1.0, 1.0, 1.0), 0.0, 0.95)
	m.set_shader_parameter("cuerpo", 0.50)
	m.set_shader_parameter("realce", 1.6)
	var s: Node3D = j.vivo.silueta(m)
	var a := Kit.animado(j, j.global_position, dur)
	a.add_child(s)
	var c := j.global_position
	Son.ef("mt_espiritu", c, 0.0, 1.25)
	Luz.marca(p.w, c + UP * 0.06, 1.7, dur + 0.3, Color(0.45, 0.86, 1.0, 0.9), "runas", 0.4)
	Luz.soltar(p.w, c + UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 60, "vida": 1.1, "dura": dur, "color": Luz.LUZ_AGUA, "tam": [0.10, 0.26], "forma": "anillo", "r": 1.3, "dir": UP, "abre": 8.0, "vel": [1.0, 2.6]})
	a.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(j.get("vivo")):
			return
		var t := x.t / dur
		var h := 1.55 * smoothstep(0.0, 0.45, t) * (1.0 - pow(clampf((t - 0.70) / 0.30, 0.0, 1.0), 2.2))
		j.vivo.acomoda(s, c, 1.03, UP * (h + 0.06 * sin(x.t * 4.0)))
		m.set_shader_parameter("alfa", 0.92 * smoothstep(0.0, 0.15, t))
	a.paso.call(a, 0.0, 0.0)
	P1._en(p, dur, func() -> void:
		Luz.destello(p.w, c + UP * 0.7, 6.0, 0.35, Color(0.92, 1.0, 1.0, 1.0))
		Luz.columna(p.w, c, 1.2, 5.0, 1.0, Color(0.36, 0.84, 1.0, 0.6), Color(0.95, 1.0, 1.0))
		Luz.onda(p.w, c + UP * 0.07, 0.4, 4.0, 0.6, Color(0.60, 0.94, 1.0, 1.0))
		Leon.chispas(p.w, c + UP * 0.5, 40, 8.0, Luz.LUZ_AGUA)
		Son.ef("hab_luz", c, 3.0)
		for b in p.bichos.values():
			if is_instance_valid(b) and b.global_position.distance_to(c) < 4.0:
				Estados.de(b).aplicar("empujado", 0.5, 1.6, c)
				b.recibir_golpe(4))


## Con poca vida se vuelve luz: corre más rápido, y nadie lo toca.
static func luz(p, dur: float, rapido: float) -> void:
	var j: Node3D = p.j
	var m := A.de_luz(Color(0.50, 0.92, 1.0), Color(1.0, 1.0, 1.0), 0.97, 0.90)
	m.set_shader_parameter("cuerpo", 0.60)
	m.set_shader_parameter("realce", 1.9)
	var s: Node3D = j.vivo.silueta(m)
	var a := Kit.animado(j, j.global_position, dur)
	a.add_child(s)
	var suyas := {}
	for k: int in j.vivo._mallas.size():
		for mi: MeshInstance3D in j.vivo._mallas[k].values():
			suyas[mi] = mi.layers
			mi.layers = 0
	var c := j.global_position
	Luz.destello(p.w, c + UP * 1.0, 5.0, 0.30, Color(0.92, 1.0, 1.0, 1.0))
	Luz.onda(p.w, c + UP * 0.07, 0.3, 3.2, 0.5, Color(0.60, 0.94, 1.0, 1.0))
	Leon.chispas(p.w, c + UP * 1.0, 40, 7.0, Luz.LUZ_AGUA)
	Son.ef("hab_luz", c, 2.0, 1.2)
	Son.ef("hab_viento", c, 1.0, 1.2)
	var cin := []
	for i in 5:
		cin.append(Luz.cinta(p.w, false, 0.55, 0.20 + 0.05 * (i % 2), Color(0.45, 0.88, 1.0, 0.85)))
	Luz.soltar_en(a, UP * 0.9, {"tex": "destello", "tapa": 0.25, "n": 70, "vida": 0.8, "dura": dur, "color": Luz.LUZ_AGUA, "tam": [0.10, 0.28], "forma": "esfera", "r": 0.6, "vel": [0.1, 0.7]})
	a.paso = func(_x: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(j.get("vivo")):
			return
		j.vivo.acomoda(s, j.global_position, 1.0)
		j.mult_estados = rapido
		for i in 5:
			if is_instance_valid(cin[i]):
				cin[i].agregar(j.vivo.lugar(["Cabeza", "ManoD", "ManoI", "Pecho", "Cadera"][i]).origin)
	a.paso.call(a, 0.0, 0.0)
	a.tree_exiting.connect(func() -> void:
		j.mult_estados = 1.0
		for mi in suyas:
			if is_instance_valid(mi):
				mi.layers = suyas[mi]
		for k in cin:
			if is_instance_valid(k):
				k.sigue = false)
