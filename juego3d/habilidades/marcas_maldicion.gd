extends RefCounted
## Lo que se queda en cada maldito del Chamán del Mastín tibetano mientras le dura la maldición: el cuervo, el ratoncito, la sombra con sus clavos, el hilo; y la gota del que está mojado.
## Las crea estados.gd (recetas_maldicion.gd, marca) y las suelta con irse(): cada una se despide a su manera.

const M := preload("res://juego3d/habilidades/recetas_maldicion.gd")
const T := preload("res://juego3d/habilidades/recetas_totem.gd")
const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Son := preload("res://juego3d/audio/son.gd")
const UP := Vector3.UP


static func nueva(tipo: String) -> Node3D:
	return {"mojado": Gota, "cuervo": Cuervo, "raton": Raton, "clavado": Sombra, "hilo": Hilo}[tipo].new()


class Marca extends Node3D:
	var o: Node3D = null
	var est: Node = null
	var e: Node = null
	var t := 0.0
	var fuera := -1.0                                        # cuándo empezó a irse
	var alto := 1.9

	## El estado se terminó: se despide.
	func irse() -> void:
		if fuera < 0.0:
			fuera = t
			_despide()

	func _despide() -> void:
		queue_free()

	func _sigue(_dt: float) -> void:
		pass

	func _process(dt: float) -> void:
		t += dt
		if fuera < 0.0 and (not is_instance_valid(o) or not o.is_inside_tree()):
			o = null
			irse()
		_sigue(dt)


class Gota extends Marca:
	var gota: MeshInstance3D
	var chorro: Node

	func _ready() -> void:
		gota = A.pieza("Gota", A.de_luz(T.COL["agua"][0], T.COL["agua"][1], 1.0, 0.9))
		add_child(gota)
		chorro = Luz.soltar(self, global_position + UP * alto * 0.6, {"tex": "gotita", "tapa": 1.0, "larga": 1.8, "n": 10, "vida": 0.45, "dura": -1.0, "color": Luz.GOTA, "tam": [0.05, 0.10], "forma": "esfera", "r": 0.32, "dir": -UP,
				"abre": 10.0, "vel": [0.6, 1.4], "grav": Vector3(0, -5, 0)})

	func _sigue(_dt: float) -> void:
		if o != null:
			global_position = o.global_position
		if gota != null:
			gota.position = UP * (alto + 0.45 + 0.07 * sin(t * 4.0))
			gota.scale = Vector3.ONE * maxf(0.001, 1.7 * minf(1.0, t / 0.18))
			gota.rotation.y = t * 1.5


class Cuervo extends Marca:
	var x := {}
	var _de := Vector3.ZERO
	var _vuela := false                                      # lo volvieron ratón: ahí no cabe, y le revolotea encima
	var _alza := 0.0

	func _ready() -> void:
		x = M.ser("cuervo", 1.45, "Posa")
		add_child(x["n"])
		if o != null:
			var c := M.coronilla(o)
			Luz.destello(e, c + UP * 0.2, 1.8, 0.25, Color(M.ROSA, 1.0))
			Leon.chispas(e, c, 14, 3.5, M.CHISPA_M)
			Son.ef("cuervo_agorero_aletazo", c, -3.0, 1.3)

	func _sigue(dt: float) -> void:
		if fuera >= 0.0:
			var s := t - fuera
			global_position = _de + UP * 3.2 * s + Vector3(1.4, 0, 1.0) * s
			T.deshace(x["m"], s / 0.55)
			if s > 0.6:
				queue_free()
			return
		if o == null:
			return
		var m := M.modelo_de(o)
		if (is_instance_valid(est) and est.tiene("raton")) != _vuela:
			_vuela = not _vuela
			(x["ap"] as AnimationPlayer).play("Vuela" if _vuela else "Posa")
		_alza = move_toward(_alza, 1.0 if _vuela else 0.0, dt * 4.5)
		global_position = M.coronilla(o).lerp(o.global_position + UP * (1.25 + 0.12 * sin(t * 5.0)), smoothstep(0.0, 1.0, _alza))
		basis = Basis(UP, (m.global_rotation.y if m != null else 0.0) + 0.25)

	func _despide() -> void:
		_de = global_position
		if x.is_empty():
			queue_free()
			return
		(x["ap"] as AnimationPlayer).play("Vuela")

	## El maldito atacó: dos picotazos.
	func pica() -> void:
		if fuera >= 0.0 or x.is_empty():
			return
		var ap: AnimationPlayer = x["ap"]
		ap.stop()
		ap.play("Pica")
		ap.queue("Posa")
		Son.ef("cuervo_agorero_picotazo", global_position, 1.0)
		for i in 2:
			T._en(e, 0.17 + 0.16 * i, func() -> void:
				if is_instance_valid(self) and fuera < 0.0:
					Luz.destello(e, global_position + UP * 0.05, 1.8, 0.2, Color(1.0, 0.90, 1.0, 1.0))
					Leon.chispas(e, global_position, 12, 4.5, M.CHISPA_M))


class Raton extends Marca:
	var x := {}
	var m: Node3D = null
	var _antes := Vector3.ZERO
	var _v := 0.0
	var esc := 1.0
	var pelota := false

	func _ready() -> void:
		m = M.modelo_de(o)
		esc = clampf(alto * 0.62, 0.85, 1.7)
		x = M.ser("ratoncito", esc, "Mira", false)
		add_child(x["n"])
		(x["ap"] as AnimationPlayer).queue("Tiembla")
		var c := o.global_position
		Luz.destello(e, c + UP * alto * 0.5, 4.0, 0.30, Color(1.0, 0.88, 1.0, 1.0))
		M._nube(e, c + UP * alto * 0.45, 44, 0.45 * maxf(1.0, alto * 0.6), 0.7 + 0.2 * alto)
		Luz.onda(e, c + UP * 0.07, 0.3, 2.4, 0.5, Color(M.MORADO, 1.0))
		Son.ef("raton_bomba", c, 1.0)
		T._en(e, 0.25, func() -> void: Son.ef("raton_herido_2", c, 1.0, 1.35))
		_antes = c
		if m != null:
			m.visible = false

	func _sigue(dt: float) -> void:
		if o == null or x.is_empty() or fuera >= 0.0:
			return
		if m != null and is_instance_valid(m):
			if m.visible:
				m.visible = false                        # otro lo prendió (la calidad, un cambio de ropa)
			global_position = o.global_position + UP * maxf(0.0, m.position.y)
			rotation.y = m.global_rotation.y
		else:
			global_position = o.global_position
		var v := (o.global_position - _antes)
		_antes = o.global_position
		v.y = 0.0
		if dt > 0.0:
			_v = lerpf(_v, v.length() / dt, clampf(8.0 * dt, 0.0, 1.0))
		var u := minf(1.0, t / 0.22)
		var n := x["n"] as Node3D
		n.scale = Vector3.ONE * esc * maxf(0.01, u * (1.0 + 0.5 * sin(PI * u)))
		n.position.y = absf(sin(t * 15.0)) * 0.14 * clampf(_v / 2.0, 0.0, 1.0)
		var vuela: bool = is_instance_valid(est) and est.tiene("elevado")
		if vuela != pelota:
			pelota = vuela
			(x["ap"] as AnimationPlayer).play("Bola" if vuela else "Tiembla")

	func _despide() -> void:
		if m != null and is_instance_valid(m):
			m.visible = not (o != null and o.get("invisible") == true)
		if e != null and is_instance_valid(e) and e.is_inside_tree():
			M._nube(e, global_position + UP * alto * 0.4, 26, 0.4, 0.6 + 0.15 * alto)
			Son.ef("raton_bomba", global_position, -5.0, 1.3)
		queue_free()


class Sombra extends Marca:
	var f0 := Vector3.ZERO
	var s := Vector3(0, 0, 1)
	var largo := 2.0
	var n: Node3D
	var fondo: StandardMaterial3D
	var borde: StandardMaterial3D
	var L := []

	func _ready() -> void:
		var d: Dictionary = est.activos.get("clavado", {})
		f0 = d.get("desde", o.global_position)
		var de = d.get("quien")
		s = M._hacia_la_sombra(f0, (de as Node3D).global_position if de is Node3D and is_instance_valid(de) else f0 - Vector3(0, 0, 1))
		largo = M.largo_sombra(o)
		n = (load(T.ANIMAL % "sombra") as PackedScene).instantiate() as Node3D
		fondo = M._transparente(Color(0.05, 0.0, 0.09, 0.0))
		borde = M._transparente(Color(1.0, 0.30, 0.90, 0.0))
		borde.render_priority = -1
		for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in mi.mesh.get_surface_count():
				mi.set_surface_override_material(i, borde if mi.mesh.surface_get_material(i).resource_name == "Borde" else fondo)
		n.top_level = true
		add_child(n)
		var der := UP.cross(s)
		for i in 3:
			var x := M.ser("clavo", 1.15, "", false)
			var c: Node3D = x["n"]
			c.top_level = true
			c.visible = false
			add_child(c)
			L.append([c, M._pie_del_clavo(f0, s, der, largo, i), Basis(Vector3(cos(i * 2.1), 0, sin(i * 2.1)), 0.20), M.CLAVO * i])

	func _sigue(_dt: float) -> void:
		if n == null:
			return
		var a := smoothstep(0.0, 0.22, t)
		if fuera >= 0.0:
			var z := t - fuera
			a *= 1.0 - smoothstep(0.0, 0.3, z)
			for i in L.size():                               # los clavos saltan
				var p: Vector3 = L[i][1]
				var c: Node3D = L[i][0]
				c.global_position = p + (UP * (5.0 + i) + Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * 1.6) * z - UP * 9.0 * z * z
				c.rotation.x = z * 14.0
			if z > 0.8:
				queue_free()
		else:
			for q in L:
				var z: float = t - float(q[3])
				var c: Node3D = q[0]
				if z < 0.0:
					continue
				if not c.visible:
					c.visible = true
					Leon.polvo(e, q[1], 0.35, 6, 0.3, 0.4)
					Leon.chispas(e, (q[1] as Vector3) + UP * 0.2, 12, 5.0, M.CHISPA_M)
					Luz.onda(e, (q[1] as Vector3) + UP * 0.08, 0.1, 0.9, 0.35, Color(M.MORADO, 1.0))
					Son.ef("mt_toc", q[1], 1.0, 1.1 + 0.6 * float(q[3]))
				c.global_position = (q[1] as Vector3) - UP * 0.16
				c.global_basis = (q[2] as Basis) * Basis(Vector3(1, 0, 0), 0.22 * exp(-z * 9.0) * sin(z * 55.0)) * Basis.from_scale(Vector3.ONE * 1.15)
		fondo.albedo_color.a = 0.86 * a
		borde.albedo_color.a = (0.80 + 0.20 * sin(t * 7.0)) * a
		if o != null:                                        # de sus pies al clavo de más allá: si se aleja, se estira y se afina
			var pie := o.global_position
			var eje := f0 + s * largo * 0.70 - pie
			eje.y = 0.0
			var z := maxf(0.05, eje.length()) / 0.70
			var ancho := largo * pow(largo / z, 0.60) * lerpf(0.4, 1.0, smoothstep(0.0, 0.22, t))
			var dir := eje.normalized() if eje.length() > 0.05 else s
			n.global_transform = Transform3D(Basis(UP.cross(dir) * ancho, UP, dir * z), Vector3(pie.x, f0.y, pie.z) + UP * 0.045)

	func _despide() -> void:
		if e == null or not is_instance_valid(e):
			queue_free()

	## Quiso irse y la sombra lo trajo de vuelta.
	func tira() -> void:
		if o == null:
			return
		Son.ef("ardilla_resorterazo", o.global_position, 1.0, 0.9)
		Luz.onda(e, f0 + UP * 0.08, 1.8, 0.3, 0.3, Color(M.MORADO, 0.9))
		Leon.polvo(e, o.global_position, 0.4, 8, 0.3, 0.45)


class Hilo extends Marca:
	static var ronda := {}               # de quién es -> [los que están atados, en orden]
	var de := 0
	var h: Luz.Haz

	func _ready() -> void:
		var q = est.activos.get("hilo", {}).get("quien")
		de = (q as Object).get_instance_id() if q is Object and is_instance_valid(q) else 0
		(ronda.get_or_add(de, []) as Array).append(self)
		h = Luz.Haz.new(T.COL["sombra"][0], T.COL["sombra"][1])
		add_child(h)
		var c := o.global_position
		Luz.destello(e, T.pecho(o), 1.6, 0.3, Color(T.COL["sombra"][1], 1.0))
		Luz.soltar(e, c + UP * 0.1, {"tex": "suave", "tapa": 0.6, "n": 16, "vida": 0.7, "color": [[0.0, Color(0.55, 0.08, 0.5, 0.0)], [0.2, Color(0.70, 0.12, 0.62, 0.7)], [1.0, Color(0.3, 0.0, 0.3, 0.0)]], "tam": [0.3, 0.6],
				"forma": "anillo", "r": 0.4, "dir": UP, "abre": 15.0, "vel": [0.6, 1.6]})
		Luz.soltar(self, c + UP * alto * 0.5, {"tex": "destello", "tapa": 0.25, "n": 8, "vida": 0.6, "dura": -1.0, "color": M.CHISPA_M, "tam": [0.07, 0.16], "forma": "esfera", "r": 0.35, "vel": [0.1, 0.5]})

	func _sigue(_dt: float) -> void:
		if o == null or h == null:
			return
		global_position = o.global_position
		var l: Array = ronda.get(de, [])
		var i := l.find(self)
		var otro = l[(i + 1) % l.size()] if l.size() > 1 and not (l.size() == 2 and i == 1) else null
		if otro == null or not is_instance_valid(otro) or otro.o == null:
			h.visible = false
			return
		h.visible = true
		var a := T.pecho(o)
		var b := T.pecho(otro.o)
		h.apuntar(a, a.lerp(b, clampf(t / 0.16, 0.0, 1.0)), 0.045 * (1.0 + 0.25 * sin(t * 9.0 + i)), 1.0)

	func _exit_tree() -> void:
		if ronda.has(de):
			(ronda[de] as Array).erase(self)
			if (ronda[de] as Array).is_empty():
				ronda.erase(de)
