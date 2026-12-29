extends RefCounted
## Cómo se ven las quince habilidades del Chamán cuando las hace el Mastín tibetano con su modelo de esqueleto. Las llama Recetas.dibujar en la pantalla de cada uno; con las otras
## razas siguen las de recetas_perros.gd. Mismos números y mismos tiempos.
##
## Todo sale de él: del tótem (el agua, el gran espíritu, las espinas donde lo clava), de su palma (la semilla, las raíces, la ola) y de lo que lleva puesto (las hojas, las flores
## de la corona, la corteza). Verde de savia, agua de deshielo y la luz tibia del farol. Los segundos se cuentan desde que se dibuja: las que pegan parten a los 0,20 de la
## animación (golpe_arma.gd).

const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Montana := preload("res://juego3d/habilidades/recetas_montana.gd")
const Paladin := preload("res://juego3d/habilidades/recetas_paladin.gd")
const Son := preload("res://juego3d/audio/son.gd")

const MUSGO := A.MUSGO
const CLARO := Color(0.88, 1.0, 0.70)
const FAROL := Color(1.0, 0.76, 0.36)
const AGUA := A.AGUA
const HABILIDADES := ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu", "espiritu_del_rio", "lluvia_sanadora", "ola", "torrente",
		"tormenta_del_espiritu", "raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"]


static func tiene(id: String, quien) -> bool:
	return id.begins_with("golden_retriever__") and id.get_slice("__", 1) in HABILIDADES and A.con_clase(quien, "chaman")


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


## Mientras carga: las hojas vienen girando a la palma y el farol del tótem se va prendiendo.
static func cargar(q: Node3D, segundos: float) -> void:
	var a := Kit.animado(q, q.global_position, segundos + 0.1)
	a.name = "CargaChaman"
	A.hojas(a, q.global_position, 21, segundos, func(i: int, t: float, z: float) -> Array:
		if not is_instance_valid(q) or not is_instance_valid(q.get("vivo")):
			return [Vector3.ZERO, 0.0]
		var u := fmod(t / segundos * 1.6 + z, 1.0)
		var g := TAU * i / 21.0 * 3.0 + u * 5.0
		return [(A.palma(q) - q.global_position) + Vector3(cos(g), 0.35 * sin(g * 1.7), sin(g)) * 1.25 * pow(1.0 - u, 1.4), (0.75 + 0.4 * z) * sin(PI * minf(1.0, u * 1.02))])
	Luz.soltar(a, q.global_position + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 22, "vida": 0.8, "dura": segundos, "color": A.SAVIA, "tam": [0.07, 0.16], "forma": "anillo", "r": 0.7, "dir": Vector3.UP, "abre": 12.0, "vel": [0.6, 1.5]})
	var m := Luz._mat_plano("suave", Color(MUSGO, 1.0), true, 0.3)
	var mi := MeshInstance3D.new()
	mi.mesh = Luz.quad()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if is_instance_valid(q) and is_instance_valid(q.get("vivo")):
			mi.global_position = A.palma(q)
			mi.scale = Vector3.ONE * (0.25 + 0.75 * f + 0.06 * sin(f * 50.0))
			Luz._alfa(m, Color(0.60, 1.0, 0.46), 0.85 * f)
	a.paso.call(a, 0.0, 0.0)


static func cortar(q: Node3D) -> void:
	for n in q.get_children():
		if String(n.name).begins_with("CargaChaman"):
			n.queue_free()


# ------------------------------------------------------------------ ayudas

## Los suyos que están a esa distancia, él incluido. caidos: también los que están en el suelo (a los que levanta).
static func _aliados(e: Node, q: Node3D, c: Vector3, r: float, caidos := false) -> Array:
	var out := []
	for o in [q] + e.get_tree().get_nodes_in_group("aliado_combate"):
		if is_instance_valid(o) and o is Node3D and not o in out and (caidos or not (o.get("ko") == true)):
			var v: Vector3 = (o as Node3D).global_position - c
			v.y = 0.0
			if v.length() <= r:
				out.append(o)
	return out


## Lo mínimo para que se note que lo están curando: la savia le sube desde los pies.
static func _alivia(o: Node3D) -> void:
	Luz.soltar(o, o.global_position + Vector3.UP * 0.25, {"tex": "destello", "tapa": 0.25, "n": 9, "vida": 0.85, "color": A.SAVIA, "tam": [0.08, 0.18], "forma": "anillo", "r": 0.5, "dir": Vector3.UP, "abre": 12.0, "vel": [0.9, 2.0]})


## Terrones y pasto que revientan donde algo sale del suelo.
static func _tierra(e: Node, p: Vector3, r: float, n := 6, fuerza := 3.0) -> void:
	Montana.saltan(e, p, "Roca", n, fuerza, 0.13 * maxf(0.8, r))
	Leon.polvo(e, p, r, int(6 + 4 * r), 0.35, 0.45 + 0.12 * r)


static func _hojarasca(e: Node, p: Vector3, n: int, r: float, sube := 1.4, dur := 1.3) -> void:
	var g := Kit.animado(e, p, dur)
	A.hojas(g, p, n, dur, func(i: int, t: float, z: float) -> Array:
		var u := t / dur
		var a := i * 2.399 + z * 0.8 + t * (0.6 + z)
		var s := 1.0 - pow(1.0 - u, 2.4)
		return [Vector3(cos(a), 0, sin(a)) * r * s * (0.55 + 0.6 * z) + Vector3.UP * (0.15 + sube * (0.6 + 0.8 * z) * (s * 1.35 - 1.05 * u * u)), (0.95 + 0.6 * z) * (1.0 - smoothstep(0.70, 1.0, u)) * smoothstep(0.0, 0.06, u)])


## Un puntito del círculo: [lugar, giro, tamaño, atraso] para A.brota.
static func _ronda(n: int, r: float, tam: float, atraso: float, corre := 0.0, adentro := false, acuesta := 0.0, revuelve := 0.15) -> Array:
	var L := []
	for i in n:
		var g := TAU * i / n + corre + randf_range(-revuelve, revuelve)
		var x := Vector3(sin(g), 0, cos(g))
		L.append([x * r * randf_range(1.0 - revuelve * 0.6, 1.0 + revuelve * 0.6), A.hacia(-x if adentro else x, acuesta, randf_range(-0.12, 0.12)), tam * randf_range(0.80, 1.20), atraso + randf_range(0.0, 0.05)])
	return L


# ------------------------------------------------------------------ rama de la vida

## Golpea el suelo con el tótem y, donde le pidió, brota otro: su hermano chico. Cada segundo le late el farol y cura a los suyos.
func totem_de_vida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var c := A.suelo(ctx, ctx["punto"])
	var dur := float(ctx["mec"].get("duracion", 8))
	var r := float(ctx["mec"].get("radio", 4))
	var pie := A.suelo(ctx, q.global_position + A.frente(q) * 0.35)
	A.tras(ctx, 0.15, func() -> void:
		_tierra(e, pie, 0.7, 4, 2.4)
		Luz.onda(e, pie + Vector3.UP * 0.06, 0.2, 1.3, 0.4, Color(MUSGO, 0.95))
		_viaja(ctx, pie, c, 0.14))
	A.tras(ctx, 0.27, func() -> void:
		var a := Kit.animado(e, c, dur)
		var parado := Node3D.new()
		parado.transform = q.vivo.parada().scaled(Vector3.ONE * 1.22 * k0)
		parado.add_child(q.vivo.suelta(["Mandoble", "FarolT"]))
		var gira := Node3D.new()
		gira.add_child(parado)
		a.add_child(gira)
		var mira := atan2(-(ctx["dir"] as Vector3).x, -(ctx["dir"] as Vector3).z)            # mira hacia él
		var latio := [0]
		a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
			var t := n.t
			var u := minf(1.0, t / 0.42) - 1.0
			var sale := 1.0 + 2.70158 * u * u * u + 1.70158 * u * u
			var baja := smoothstep(dur - 0.45, dur - 0.05, t)
			var late := exp(-fmod(t, 1.0) * 6.0) if t > 0.9 else 0.0
			gira.position = Vector3.UP * (-2.2 * k0 * (1.0 - sale) - 2.4 * k0 * baja)
			gira.rotation = Vector3(0.035 * sin(t * 2.1), mira + 3.4 * (1.0 - minf(1.0, t / 0.42)) + 0.12 * sin(t * 1.3), 0.035 * cos(t * 1.7))
			gira.scale = Vector3(1.0 + 0.05 * late, 1.0 - 0.05 * late, 1.0 + 0.05 * late)
			if int(t) > int(latio[0]) and t < dur - 0.4:
				latio[0] = int(t)
				var f := c + Vector3.UP * 1.75 * k0
				Luz.onda(e, c + Vector3.UP * 0.06, 0.4, r, 0.75, Color(MUSGO, 0.75))
				Luz.destello(e, f, 1.5, 0.30, Color(0.80, 1.0, 0.56, 1.0))
				Luz.soltar(e, f, {"tex": "destello", "tapa": 0.25, "n": 10, "vida": 0.9, "color": A.SAVIA, "tam": [0.08, 0.17], "forma": "esfera", "r": 0.15, "afuera": true, "alza": 0.7, "vel": [0.8, 1.9]})
				if is_instance_valid(q):
					for o in _aliados(e, q, c, r):
						_hilo(e, f, o)
						_alivia(o)
		a.paso.call(a, 0.0, 0.0)
		_tierra(e, c, 1.1, 8, 3.6)
		_hojarasca(e, c, 24, 1.8)
		A.brota(e, c, "Raiz0", _ronda(6, 0.30, 0.25, 0.10, 0.3, true), dur - 0.1, 0.22, 0.4, 0.02)
		A.brota(e, c, "Flor", _ronda(11, 2.0, 1.15, 0.35, 0.0, false, 0.25, 0.5), dur - 0.2, 0.25, 0.5, 0.06)
		A.brota(e, c, "Brote", _ronda(6, 1.35, 0.85, 0.30, 0.5, false, 0.10, 0.4), dur - 0.2, 0.28, 0.5, 0.07)
		Luz.marca(e, c + Vector3.UP * 0.05, r, dur, Color(0.40, 0.95, 0.36, 0.42), "runas", 0.12)
		Luz.soltar(e, c + Vector3.UP * 0.1, {"tex": "chispa", "tapa": 0.25, "n": 22, "vida": 1.8, "dura": dur - 1.8, "color": A.SAVIA, "tam": [0.05, 0.12], "forma": "anillo", "r": r * 0.95, "hueco": 0.0, "dir": Vector3.UP, "abre": 10.0, "vel": [0.3, 0.9]})
		Son.ef("mt_brota", c))


## La fuerza que corre por debajo de la tierra desde donde golpea hasta donde sale: el suelo se levanta a su paso.
static func _viaja(ctx: Dictionary, de: Vector3, hasta: Vector3, dur: float, color := MUSGO) -> void:
	var e: Node = ctx["escena"]
	var n := clampi(int(de.distance_to(hasta) / 0.42), 2, 14)
	for i in n:
		var u := (i + 0.5) / n
		A.tras(ctx, dur * u, func() -> void:
			var p := A.suelo(ctx, de.lerp(hasta, u))
			Leon.polvo(e, p, 0.40, 3, 0.3, 0.36)
			Luz.destello(e, p + Vector3.UP * 0.12, 0.8, 0.26, Color(color, 0.7), "suave"))
	Leon.grietas(e, de.lerp(hasta, 0.5), maxf(0.6, de.distance_to(hasta) * 0.42), 5, Color(color, 0.9), 0.8, (hasta - de).normalized())


## Un hilo de luz verde del farol al que cura.
static func _hilo(e: Node, de: Vector3, o: Node3D) -> void:
	var a := Kit.animado(e, de, 0.42)
	var h := Luz.Haz.new(Color(0.46, 1.0, 0.40), Color(0.95, 1.0, 0.80))
	a.add_child(h)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if is_instance_valid(o):
			var hasta := Leon._pecho_de(o, 0.5)
			h.apuntar(de.lerp(hasta, smoothstep(0.45, 1.0, f)), de.lerp(hasta, minf(1.0, f / 0.35)), 0.045, 0.8 * (1.0 - smoothstep(0.6, 1.0, f)))
	a.paso.call(a, 0.0, 0.0)


## Su pata de luz: sale de la palma, le llega al amigo y se le queda marcada mientras las hojas lo envuelven.
func toque_sanador(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var para = ctx.get("aliado")
	var o: Node3D = para if para != null and is_instance_valid(para) else q
	var m := A.de_luz(Color(0.36, 1.0, 0.34), Color(0.95, 1.0, 0.78), 0.95, 1.0)
	m.set_shader_parameter("cuerpo", 0.55)
	var da := 0.20
	var va := 0.26 if o != q else 0.16
	var dur := da + va + 0.42
	var a := Kit.animado(e, A.palma(q), dur)
	var mi := A.pieza("Pata", m)
	a.add_child(mi)
	var toco := [false]
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(o) or not is_instance_valid(q.get("vivo")):
			return
		var t := n.t
		var de := A.palma(q) + A.frente(q) * 0.22 * k0
		var hasta := Leon._pecho_de(o, 0.60)
		var d := hasta - de
		if o == q:
			d = A.frente(q)
			hasta = Leon._pecho_de(o, 0.55) + d * 0.52 * k0
		d.y = 0.0
		d = d.normalized() if d.length() > 0.05 else A.frente(q)
		if o != q:
			hasta -= d * 0.42
		var u := smoothstep(0.0, 1.0, clampf((t - da) / va, 0.0, 1.0))
		var crece := smoothstep(0.0, da, t) * (0.62 + 0.55 * u) + 1.25 * maxf(0.0, t - da - va)
		n.global_position = de.lerp(hasta, u) + Vector3.UP * 0.35 * sin(PI * u)
		mi.basis = A.hacia(d, -PI / 2.0) * Basis.from_scale(Vector3(1.0, 2.2, 1.0) * maxf(0.01, crece) * k0)
		m.set_shader_parameter("abre", smoothstep(da + va + 0.05, dur, t))
		if t >= da + va and not bool(toco[0]):
			toco[0] = true
			A.cura(e, o, 1.15)
			Luz.aro(e, hasta, d, 0.2, 1.4, 0.36, Color(0.66, 1.0, 0.44, 1.0))
			Son.ef("mt_brota", hasta, -3.0, 1.15)
			if A.calidad(q) < 2:
				Luz.relampago(e, hasta, Color(0.55, 1.0, 0.42), 2.2, 4.0, 0.5)
	a.paso.call(a, 0.0, 0.0)
	Luz.soltar(a, a.global_position, {"tex": "destello", "tapa": 0.25, "n": 24, "vida": 0.6, "dura": da + va, "color": A.SAVIA, "tam": [0.08, 0.18], "forma": "esfera", "r": 0.22, "vel": [0.1, 0.6]})


## Sopla una semilla con alas: va dando vueltas, se le posa en la cabeza al amigo y ahí mismo brota.
func semilla_de_vida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var para = ctx.get("aliado")
	var o: Node3D = para if para != null and is_instance_valid(para) else q
	var sale := 0.24
	var va := 0.50
	A.tras(ctx, sale, func() -> void:
		Luz.soltar(e, A.palma(q) + A.frente(q) * 0.15, {"tex": "humo", "tapa": 0.7, "n": 9, "vida": 0.5, "dura": 0.16, "color": [[0.0, Color(1, 1, 1, 0.0)], [0.2, Color(0.94, 1.0, 0.92, 0.45)], [1.0, Color(1, 1, 1, 0.0)]], "tam": [0.15, 0.36], "curva": "crece", "forma": "esfera", "r": 0.05, "dir": A.frente(q) + Vector3.UP * 0.25, "abre": 18.0, "vel": [1.8, 3.4], "freno": 3.0})
		var de := A.palma(q)
		var a := Kit.animado(e, de, va)
		var mi := A.pieza("Semilla")
		a.add_child(mi)
		a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
			if not is_instance_valid(o):
				return
			var hasta := _coronilla(o)
			n.global_position = de.lerp(hasta, f) + Vector3.UP * (1.15 * sin(PI * f) + 0.05 * sin(f * 40.0)) * (1.0 if o != q else 1.25)
			mi.basis = Basis(Vector3.UP, f * 34.0) * Basis(Vector3.RIGHT, 0.5) * Basis.from_scale(Vector3.ONE * 1.15 * k0)
		a.paso.call(a, 0.0, 0.0)
		Luz.soltar(a, de, {"tex": "destello", "tapa": 0.25, "n": 26, "vida": 0.55, "dura": va - 0.05, "color": A.SAVIA, "tam": [0.07, 0.16], "forma": "esfera", "r": 0.10, "vel": [0.05, 0.4], "grav": Vector3(0, -0.6, 0)}))
	A.tras(ctx, sale + va, func() -> void:
		if not is_instance_valid(o):
			return
		var dura := 2.6
		var a := Kit.animado(e, _coronilla(o), dura)
		var mi := A.pieza("Brote")
		a.add_child(mi)
		var fl := A.pieza("Flor")
		a.add_child(fl)
		a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
			if not is_instance_valid(o):
				return
			n.global_position = _coronilla(o)
			var u := minf(1.0, n.t / 0.36) - 1.0
			var s := (1.0 + 2.70158 * u * u * u + 1.70158 * u * u) * (1.0 - smoothstep(dura - 0.3, dura, n.t)) * 1.35
			var b := Basis(Vector3.RIGHT, 0.10 * sin(n.t * 5.0)) * Basis(Vector3.BACK, 0.12 * cos(n.t * 4.1)) * Basis(Vector3.UP, 0.6)
			mi.basis = b * Basis.from_scale(Vector3.ONE * maxf(0.001, s))
			var f2 := smoothstep(0.35, 0.7, n.t) * (1.0 - smoothstep(dura - 0.3, dura, n.t))
			fl.transform = Transform3D(b * Basis(Vector3.RIGHT, 0.45) * Basis.from_scale(Vector3.ONE * maxf(0.001, 1.25 * f2)), b * Vector3(0, 0.50, 0.03))
		a.paso.call(a, 0.0, 0.0)
		A.cura(e, o, 0.9)
		_hojarasca(e, _coronilla(o), 9, 0.7, 0.4, 0.9)
		Son.ef("mt_brota", _coronilla(o), -3.0, 1.35))


static func _coronilla(o: Node3D) -> Vector3:
	var v = o.get("vivo")
	if v != null and is_instance_valid(v):
		return (v.lugar("Cabeza") as Transform3D) * Vector3(0, 0.34, -0.02)
	return Leon._pecho_de(o, 1.0)


## Escribe el círculo con el pie del tótem, y detrás del trazo va saliendo el jardín.
const ESCRIBE := 0.62
func circulo_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := A.suelo(ctx, q.global_position)
	var dur := float(ctx["mec"].get("duracion", 6))
	var r := float(ctx["mec"].get("radio", 4))
	var g0 := atan2(A.frente(q).x, A.frente(q).z)
	var a := Kit.animado(e, c, dur)
	var aros := []
	for k in 3:
		var m := ShaderMaterial.new()
		m.shader = Leon.FILO
		m.set_shader_parameter("color", [Color(0.36, 0.95, 0.32), Color(0.30, 0.86, 0.60), Color(0.80, 1.0, 0.50)][k])
		m.set_shader_parameter("vueltas", 1.0)
		m.set_shader_parameter("tapa", 0.65)
		var mi := MeshInstance3D.new()
		mi.mesh = Leon._malla_arco(TAU * 0.999, [0.10, 0.07, 0.05][k], [0.10, 0.04, 0.04][k])
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = Vector3.UP * (0.07 + 0.012 * k)
		mi.scale = Vector3([1.0, -1.0, 1.0][k], 1.0, 1.0) * Vector3(1, 0, 1) * ([r, r * 0.80, r * 0.56][k]) + Vector3.UP
		mi.rotation.y = g0 + PI * [1.0, -1.0, 1.0][k]
		a.add_child(mi)
		aros.append([mi, m])
	var pulso := [0]
	a.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
		var t := n.t
		var u := clampf(t / ESCRIBE, 0.0, 1.0)
		var va := 1.0 - smoothstep(dur - 0.45, dur, t)
		for k in 3:
			(aros[k][1] as ShaderMaterial).set_shader_parameter("cabeza", u)
			(aros[k][1] as ShaderMaterial).set_shader_parameter("alfa", (0.90 + 0.35 * exp(-fmod(t, 1.0) * 5.0)) * va)
			if t > ESCRIBE:
				(aros[k][0] as Node3D).rotation.y += [0.10, -0.22, 0.34][k] * dt
		if t > ESCRIBE and int(t) > int(pulso[0]) and t < dur - 0.3:
			pulso[0] = int(t)
			Luz.onda(e, c + Vector3.UP * 0.06, r, 0.4, 0.7, Color(MUSGO, 0.7))
			if is_instance_valid(q):
				for o in _aliados(e, q, c, r):
					_alivia(o)
	a.paso.call(a, 0.0, 0.0)
	var punta := Kit.animado(e, c, ESCRIBE + 0.5)                     # la punta que escribe
	punta.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var g := g0 + PI + TAU * (minf(1.0, n.t / ESCRIBE) - 0.5)
		n.global_position = c + Vector3(sin(g), 0, cos(g)) * r + Vector3.UP * 0.12
	punta.paso.call(punta, 0.0, 0.0)
	Luz.soltar(punta, punta.global_position, {"tex": "destello", "tapa": 0.25, "n": 60, "vida": 0.50, "dura": ESCRIBE, "color": A.SAVIA, "tam": [0.12, 0.30], "forma": "esfera", "r": 0.10, "dir": Vector3.UP, "abre": 40.0, "vel": [0.6, 2.0], "grav": Vector3(0, -3, 0)})
	Luz.soltar(punta, punta.global_position, {"tex": "humo", "tapa": 0.85, "n": 22, "vida": 0.6, "dura": ESCRIBE, "color": Leon.TIERRA, "tam": [0.2, 0.42], "curva": "crece", "forma": "esfera", "r": 0.1, "dir": Vector3.UP, "abre": 35.0, "vel": [0.4, 1.1]})
	var flores := []
	var brotes := []
	for i in 22:
		var u := (i + 0.5) / 22.0
		var g := g0 + PI + TAU * (u - 0.5)
		var x := Vector3(sin(g), 0, cos(g))
		(flores if i % 2 else brotes).append([x * r * randf_range(0.97, 1.05), A.hacia(x, 0.15), randf_range(1.0, 1.5) if i % 2 else randf_range(1.0, 1.4), ESCRIBE * u + 0.05])
	A.brota(e, c, "Flor", flores, dur, 0.24, 0.5, 0.06)
	A.brota(e, c, "Brote", brotes, dur, 0.28, 0.5, 0.07)
	A.brota(e, c, "Flor", _ronda(9, r * 0.56, 1.0, ESCRIBE, 0.0, false, 0.2, 0.4), dur, 0.26, 0.5, 0.06)
	A.tras(ctx, ESCRIBE, func() -> void:
		Luz.marca(e, c + Vector3.UP * 0.05, r * 0.95, dur - ESCRIBE, Color(0.44, 0.98, 0.40, 0.55), "runas", -0.16)
		Luz.onda(e, c + Vector3.UP * 0.07, 0.4, r * 1.05, 0.55, Color(CLARO, 1.0))
		Paladin._corona(e, c, r, 0.95, 1.1, 0.0, Color(0.40, 1.0, 0.36), 0.85, 0.1)
		_hojarasca(e, c, 30, r * 0.9, 1.1, 1.6)
		Luz.soltar(e, c + Vector3.UP * 0.1, {"tex": "chispa", "tapa": 0.25, "n": 34, "vida": 1.7, "dura": dur - ESCRIBE - 1.7, "color": A.SAVIA, "tam": [0.05, 0.13], "forma": "anillo", "r": r * 0.95, "hueco": 0.0, "dir": Vector3.UP, "abre": 8.0, "vel": [0.4, 1.1]})
		Son.ef("mt_brota", c, -1.0, 0.85))


## Aúlla, y del tótem se levanta el gran espíritu: un mastín del porte de una casa que aúlla con él. A los caídos les vuelve el aire.
func gran_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var dur := 2.25
	var d := A.frente(q)
	var cam := e.get_viewport().get_camera_3d()
	var al_frente := cam != null and (cam.global_position - q.global_position).dot(d) < -0.5      # lo mira quien lo juega, desde atrás: el grande se le para adelante, de cara a él. Atrás taparía la pantalla
	var lejos := d * 8.6 + Vector3(-d.z, 0, d.x) * 2.7                    # y un poco al costado, que si no lo tapa él mismo
	var grande := 2.6 if al_frente else 2.75
	var m := A.de_luz(Color(0.22, 0.86, 0.52), Color(0.92, 1.0, 0.76), 0.0, 1.0)
	m.set_shader_parameter("cuerpo", 0.42)
	var s: Node3D = q.vivo.silueta(m)
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(s)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.get("vivo")):
			return
		var t := n.t
		var u := clampf((t - 0.20) / 0.50, 0.0, 1.0)
		var k := lerpf(0.9, grande, 1.0 - pow(1.0 - u, 3.0)) * (1.0 + 0.012 * sin(t * 9.0))
		var alza := Vector3.UP * (0.30 * smoothstep(1.55, dur, t) - 1.2 * (1.0 - u))
		if al_frente:
			q.vivo.acomoda(s, q.global_position, k, alza + lejos * smoothstep(0.0, 0.8, u), Basis(Vector3.UP, PI * smoothstep(0.0, 0.8, u)))
		else:
			q.vivo.acomoda(s, q.global_position, k, alza - A.frente(q) * 0.35 * u)
		m.set_shader_parameter("alfa", 0.80 * smoothstep(0.20, 0.50, t) * (1.0 - smoothstep(1.55, dur, t)))
	a.paso.call(a, 0.0, 0.0)
	A.tras(ctx, 0.22, func() -> void:
		var c := A.suelo(ctx, q.global_position)
		Luz.columna(e, A.suelo(ctx, q.global_position + lejos) if al_frente else c, 1.35 * k0, 5.2, 1.5, Color(0.36, 1.0, 0.46, 0.55), Color(0.95, 1.0, 0.82))      # va con el grande
		Luz.onda(e, c + Vector3.UP * 0.07, 0.4, 5.5, 0.9, Color(MUSGO, 1.0))
		Paladin._corona(e, c, 1.6, 0.8 if al_frente else 2.2, 1.6, 0.0, Color(0.34, 1.0, 0.46), 1.0, 0.25)
		A.hojas(a, q.global_position, 45, dur - 0.22, func(i: int, t: float, z: float) -> Array:
			var u := clampf((t - 0.7 * z) / 1.25, 0.0, 1.0)
			var g := i * 2.399 + t * 3.6
			return [Vector3(cos(g), 0, sin(g)) * (0.9 + 1.7 * u) + Vector3.UP * (0.2 + 4.6 * u), (1.3 + 0.8 * z) * sin(PI * u)])
		Luz.soltar(q, c + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 70, "vida": 1.3, "dura": 1.0, "color": A.SAVIA, "tam": [0.10, 0.28], "forma": "anillo", "r": 1.5, "dir": Vector3.UP, "abre": 10.0, "vel": [1.6, 4.2]})
		A.brota(e, c, "Flor", _ronda(16, 2.4, 1.25, 0.15, 0.0, false, 0.2, 0.5), 3.4, 0.26, 0.6, 0.06)
		if A.calidad(q) < 2:
			Luz.relampago(e, c + Vector3.UP * 2.4, Color(0.50, 1.0, 0.50), 3.4, 9.0, 1.3))
	for k in 4:                                                      # el aullido del grande
		A.tras(ctx, 0.62 + 0.17 * k, func() -> void:
			var b := (A.hocico(q) - q.global_position) * grande * 0.95
			b = q.global_position + (Vector3(-b.x, b.y, -b.z) + lejos if al_frente else b)
			Luz.aro(e, b, (A.frente(q) * (-1.0 if al_frente else 1.0) + Vector3.UP * 0.9).normalized(), 0.4, 2.1 + 0.3 * k, 0.55, Color(0.66, 1.0, 0.60, 0.95)))
	Son.ef("mt_espiritu", q.global_position + Vector3.UP * 2.0, 1.0, 1.0, 0.0)
	A.tras(ctx, 0.85, func() -> void:
		for o in _aliados(e, q, q.global_position, float(ctx["mec"].get("alcance", 12)), true):
			A.cura(e, o, 1.35)
			if o != q:
				Luz.columna(e, (o as Node3D).global_position, 0.75, 4.2, 1.1, Color(0.40, 1.0, 0.44, 0.6), Color(0.95, 1.0, 0.82)))


# ------------------------------------------------------------------ rama del agua

## El espíritu del río: un pez de agua que salta de la boca del tótem y embiste.
func espiritu_del_rio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	var de: Vector3 = q.vivo.farol_totem()
	var hasta: Vector3 = ctx["punto"] + Vector3.UP * 0.9
	if ctx["principal"] != null and is_instance_valid(ctx["principal"]):
		hasta = Leon._pecho_de(ctx["principal"], 0.5)
	var dur := maxf(0.10, float(ctx["t_impacto"]))
	var lado := Vector3(d.z, 0, -d.x)
	var m := A.de_agua(Vector3(0, 0, -1), 3.4)
	var a := Kit.animado(e, de, dur)
	var pez := Node3D.new()
	a.add_child(pez)
	pez.add_child(A.pieza("Pez", m))
	var cola := A.pieza("PezCola", m)
	cola.position = Vector3(0, 0, -0.66)
	pez.add_child(cola)
	var antes := [de]
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var p := de.lerp(hasta, f) + lado * 0.32 * sin(f * TAU) + Vector3.UP * 0.55 * sin(PI * f)
		var v: Vector3 = p - (antes[0] as Vector3)
		antes[0] = p
		n.global_position = p
		var hacia := v.normalized() if v.length() > 0.005 else d
		pez.basis = Basis.looking_at(-hacia, Vector3.UP) * Basis(Vector3.UP, 0.20 * sin(n.t * 30.0)) * Basis.from_scale(Vector3.ONE * 1.05 * k0 * smoothstep(-0.25, 0.25, f))
		cola.rotation.y = 0.65 * sin(n.t * 30.0 - 1.2)
	a.paso.call(a, 0.0, 0.0)
	var cal := A.calidad(q)
	for t in ["salpica", "salpica2"]:
		Luz.soltar(a, de, {"tex": t, "tapa": 1.0, "n": 12, "vida": 0.36, "dura": dur, "forma": "esfera", "r": 0.18, "dir": -d + Vector3.UP * 0.2, "abre": 35.0, "vel": [0.4, 1.8], "freno": 2.0, "tam": [0.24, 0.46], "curva": "baja", "color": Luz.AGUA, "gira": 160.0})
	Luz.soltar(a, de, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": 34, "vida": 0.60, "dura": dur, "forma": "bola", "r": 0.30, "abre": 180.0, "vel": [0.5, 2.2], "grav": Vector3(0, -7, 0), "tam": [0.05, 0.12], "curva": "brilla", "color": Luz.GOTA})
	Luz.soltar(a, de, {"tex": "humo", "tapa": 0.6, "n": 24, "vida": 0.42, "dura": dur, "forma": "esfera", "r": 0.16, "dir": -d, "abre": 20.0, "vel": [0.2, 0.9], "tam": [0.36, 0.70], "curva": "baja", "color": Luz.LUZ_AGUA})
	if cal < 3:
		var hilos := [Luz.cinta(e, false, 0.30, 0.11, Color(0.36, 0.80, 1.0, 0.9)), Luz.cinta(e, false, 0.30, 0.11, Color(0.36, 0.80, 1.0, 0.9))]
		var nada: Callable = a.paso
		a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
			nada.call(n, f, dt)
			for k in 2:
				if is_instance_valid(hilos[k]):
					hilos[k].agregar(n.global_position + Vector3.UP.rotated(d, n.t * 22.0 + PI * k) * 0.30)
		a.tree_exiting.connect(func() -> void:
			for h in hilos:
				if is_instance_valid(h):
					h.sigue = false)
	Luz.destello(e, de, 1.8, 0.24, Color(0.70, 0.95, 1.0, 1.0))
	Luz.aro(e, de, d, 0.15, 0.95, 0.30, Color(0.50, 0.88, 1.0, 0.95))
	Son.ef("mt_rio", de, -2.0, 1.1)
	A.tras(ctx, dur, func() -> void:
		A.salpica(e, A.suelo(ctx, hasta), 0.95, cal)
		Luz.aro(e, hasta, d, 0.2, 1.7, 0.34, Color(0.60, 0.92, 1.0, 1.0))
		_crestas(ctx, A.suelo(ctx, hasta), [d], 0.30, 1.5, 0.45, 0.42)
		Son.ef("mt_agua", hasta))


## Olas chicas que avanzan, se paran y revientan. dirs: hacia dónde va cada una.
static func _crestas(ctx: Dictionary, c: Vector3, dirs: Array, de: float, hasta: float, tam: float, dur: float) -> void:
	var e: Node = ctx["escena"]
	var m := A.de_agua(Vector3(0, 1, 0.35), 2.4, 3.4)
	A.muchas(e, c, "Cresta", dirs.size(), dur, func(i: int, t: float) -> Transform3D:
		var u := t / dur
		var d: Vector3 = dirs[i]
		var s := tam * (0.40 + 0.75 * sin(minf(1.0, u * 1.35) * PI * 0.5))
		var alto := smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.68, 1.0, u))
		return Transform3D(A.hacia(d, 0.22 * u) * Basis.from_scale(Vector3(s, maxf(0.001, s * alto), s)), d * lerpf(de, hasta, 1.0 - pow(1.0 - u, 1.6))), m)


## Junta la lluvia en el tótem, se arma la nube y cae una llovizna que cura: las flores salen solas, y al final, el arcoíris.
func lluvia_sanadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := A.suelo(ctx, ctx["punto"])
	var dur := float(ctx["mec"].get("duracion", 5))
	var r := float(ctx["mec"].get("radio", 3))
	var de: Vector3 = q.vivo.farol_totem()
	var alto := Vector3.UP * 3.35
	for i in 4:                                                      # las nubecitas que suben del tótem
		A.tras(ctx, 0.06 * i, func() -> void:
			var x: Vector3 = q.vivo.farol_totem()
			var a := Kit.animado(e, x, 0.46)
			var mi := A.pieza("Nube")
			a.add_child(mi)
			var fin := c + alto + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 0.9
			a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
				n.global_position = x.lerp(fin, smoothstep(0.0, 1.0, f)) + Vector3.UP * 0.5 * sin(PI * f)
				mi.basis = Basis(Vector3.UP, i + f * 2.0) * Basis.from_scale(Vector3.ONE * (0.16 + 0.42 * f))
			a.paso.call(a, 0.0, 0.0))
	Luz.destello(e, de, 1.5, 0.3, Color(0.72, 0.96, 1.0, 0.9))
	var n0 := Kit.animado(e, c, dur + 0.3)
	var grande := []
	for i in 3:
		var mi := A.pieza("Nube")
		n0.add_child(mi)
		grande.append(mi)
	var latio := [0]
	n0.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var t := n.t
		for i in 3:
			var u := clampf((t - 0.26 - 0.08 * i) / 0.38, 0.0, 1.0) - 1.0
			var k := (1.0 + 2.70158 * u * u * u + 1.70158 * u * u) * (1.0 - smoothstep(dur - 0.15, dur + 0.28, t))
			var g := TAU * i / 3.0 + 0.5
			(grande[i] as Node3D).transform = Transform3D(Basis(Vector3.UP, g * 1.7 + 0.05 * sin(t)) * Basis.from_scale(Vector3(1.0, 0.85, 1.0) * maxf(0.001, r * 0.40 * k * (1.0 + 0.03 * sin(t * 2.0 + i)))), alto + Vector3(cos(g), 0, sin(g)) * r * 0.36 + Vector3.UP * (0.10 * sin(t * 1.3 + i) + (0.22 if i == 0 else 0.0)))
		if int(t) > int(latio[0]) and t < dur - 0.2:
			latio[0] = int(t)
			if is_instance_valid(q):
				for o in _aliados(e, q, c, r):
					_alivia(o)
	n0.paso.call(n0, 0.0, 0.0)
	A.tras(ctx, 0.42, func() -> void:
		var llueve := dur - 0.55
		Luz.soltar(e, c + alto - Vector3.UP * 0.25, {"tex": "gotita", "tapa": 1.0, "larga": 4.5, "n": 120 if A.calidad(q) < 2 else 45, "vida": 0.44, "dura": llueve, "color": [[0.0, Color(0.70, 0.95, 1.0, 0.0)], [0.10, Color(0.70, 0.95, 1.0, 0.95)], [1.0, Color(0.62, 1.0, 0.86, 0.95)]], "tam": [0.035, 0.060], "forma": "anillo", "r": r * 0.95, "hueco": 0.0, "dir": Vector3.DOWN, "abre": 2.0, "vel": [6.8, 7.6]})
		Luz.soltar(e, c + Vector3.UP * 0.05, {"tex": "gotita", "tapa": 1.0, "n": 46 if A.calidad(q) < 2 else 16, "vida": 0.30, "dura": llueve, "color": Luz.GOTA, "tam": [0.03, 0.07], "forma": "anillo", "r": r * 0.95, "hueco": 0.0, "dir": Vector3.UP, "abre": 45.0, "vel": [0.8, 1.7], "grav": Vector3(0, -9, 0)})
		Luz.mancha(e, c + Vector3.UP * 0.02, r * 0.95, llueve + 1.0, Color(0.10, 0.20, 0.22, 0.20))
		Luz.marca(e, c + Vector3.UP * 0.05, r, llueve, Color(0.42, 0.90, 0.95, 0.40), "onda", 0.0)
		Luz.soltar(e, c + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 24, "vida": 1.3, "dura": llueve - 1.0, "color": A.SAVIA, "tam": [0.06, 0.15], "forma": "anillo", "r": r * 0.9, "hueco": 0.0, "dir": Vector3.UP, "abre": 10.0, "vel": [0.5, 1.4]})
		for i in int(llueve / 0.11):                                 # las rueditas que hace cada gota
			A.tras(ctx, 0.11 * i, func() -> void:
				var g := randf() * TAU
				Luz.onda(e, c + Vector3(cos(g), 0, sin(g)) * r * sqrt(randf()) * 0.95 + Vector3.UP * 0.05, 0.03, 0.34, 0.42, Color(0.72, 0.96, 1.0, 0.75)))
		Son.ef("mt_lluvia", c + Vector3.UP, -3.0, 1.0, 0.0))
	var L := []
	for i in 18:
		var g := i * 2.399
		L.append([Vector3(cos(g), 0, sin(g)) * r * sqrt((i + 0.5) / 18.0) * 0.95, A.hacia(Vector3(cos(g), 0, sin(g)), 0.2), randf_range(0.9, 1.5), 0.7 + 0.12 * i])
	A.brota(e, c, "Flor", L.filter(func(x: Array) -> bool: return randf() < 0.65), dur + 0.6, 0.30, 0.5, 0.06)
	A.brota(e, c, "Brote", _ronda(7, r * 0.62, 0.95, 1.0, 0.3, false, 0.08, 0.5), dur + 0.6, 0.34, 0.5, 0.07)
	if A.calidad(q) < 3:
		A.tras(ctx, 1.5, func() -> void: _arcoiris(e, c, r, dur - 1.7, q))


static func _arcoiris(e: Node, c: Vector3, r: float, dur: float, q: Node3D) -> void:
	var a := Kit.animado(e, c, dur)
	var M := []
	var T := [Color(1.0, 0.30, 0.26), Color(1.0, 0.62, 0.20), Color(1.0, 0.92, 0.30), Color(0.40, 0.95, 0.40), Color(0.32, 0.72, 1.0), Color(0.62, 0.45, 1.0)]
	var d := A.frente(q)
	for k in 6:
		var m := ShaderMaterial.new()
		m.shader = Leon.FILO
		m.set_shader_parameter("color", T[k])
		m.set_shader_parameter("nucleo", T[k])
		m.set_shader_parameter("vueltas", 1.0)
		m.set_shader_parameter("tapa", 0.35)
		m.set_shader_parameter("alfa", 0.0)
		var mi := MeshInstance3D.new()
		mi.mesh = Leon._malla_arco(PI, 0.10, 0.0)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.basis = A.hacia(d, -PI / 2.0) * Basis.from_scale(Vector3.ONE * (r * 0.98 - 0.13 * k))
		mi.position = d * r * 0.35
		a.add_child(mi)
		M.append(m)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		for k in 6:
			(M[k] as ShaderMaterial).set_shader_parameter("cabeza", smoothstep(0.0, 0.30, f))
			(M[k] as ShaderMaterial).set_shader_parameter("alfa", 0.38 * smoothstep(0.0, 0.10, f) * (1.0 - smoothstep(0.80, 1.0, f)))
	a.paso.call(a, 0.0, 0.0)


## La empuja con la palma: tres olas juntas que crecen, se enroscan y revientan.
func ola(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var s := A.suelo(ctx, q.global_position)
	var cal := A.calidad(q)
	var dur := 0.62
	var D := [d, d.rotated(Vector3.UP, 0.46), d.rotated(Vector3.UP, -0.46)]
	_crestas(ctx, s, D, 0.75, 3.7, 0.80, dur)
	for i in 3:
		var x: Vector3 = D[i]
		var a := Kit.animado(e, s + x * 0.8, dur + 0.6)
		a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
			n.global_position = s + x * lerpf(0.9, 3.9, 1.0 - pow(1.0 - minf(1.0, n.t / dur), 1.6)) + Vector3.UP * 0.55
		var lado := Vector3(x.z, 0, -x.x)
		for t in ["salpica", "salpica2"]:
			Luz.soltar(a, a.global_position, {"tex": t, "tapa": 1.0, "n": 8, "vida": 0.40, "dura": dur * 0.9, "forma": "esfera", "r": 0.5, "dir": x + Vector3.UP * 0.7, "abre": 40.0, "vel": [1.0, 3.0], "grav": Vector3(0, -7, 0), "tam": [0.26, 0.52], "curva": "baja", "color": Luz.AGUA, "gira": 160.0})
		Luz.soltar(a, a.global_position, {"tex": "humo", "tapa": 0.95, "n": 16, "vida": 0.50, "dura": dur, "forma": "esfera", "r": 0.55, "dir": Vector3.UP + x * 0.5, "abre": 40.0, "vel": [0.6, 1.8], "tam": [0.30, 0.70], "curva": "crece", "color": Luz.ESPUMA})
		Luz.soltar(a, a.global_position, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": 26 if cal < 2 else 10, "vida": 0.65, "dura": dur, "forma": "bola", "r": 0.6, "dir": Vector3.UP + x, "abre": 55.0, "vel": [1.4, 4.2], "grav": Vector3(0, -10, 0), "tam": [0.04, 0.12], "curva": "brilla", "color": Luz.GOTA})
		A.tras(ctx, 0.10 + 0.05 * i, func() -> void: Luz.mancha(e, A.suelo(ctx, s + x * 2.3) + Vector3.UP * 0.02, 1.25, 2.6, Color(0.09, 0.14, 0.20, 0.20)))
		A.tras(ctx, dur * 0.80, func() -> void: A.salpica(e, A.suelo(ctx, s + x * 3.6), 0.62 if i else 0.80, maxi(cal, 1), false))
	var p := A.palma(q)
	Luz.destello(e, p + d * 0.2, 1.7, 0.24, Color(0.72, 0.96, 1.0, 1.0))
	Luz.aro(e, p + d * 0.3, d, 0.2, 1.5, 0.32, Color(0.50, 0.88, 1.0, 0.95))
	Son.ef("mt_agua", s + d * 1.5, 0.0, 0.92)
	A.sacude(q, 0.06, 0.2)


## Por las bocas del tótem sale el río entero, derecho, ocho bloques.
const CORRE := 0.52
func torrente(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 8))
	var cal := A.calidad(q)
	var lado := Vector3(d.z, 0, -d.x)
	var dur := CORRE + 0.30
	var boca := func() -> Vector3: return q.vivo.farol_totem() if is_instance_valid(q) and is_instance_valid(q.get("vivo")) else (ctx["punto"] as Vector3)
	var de0: Vector3 = boca.call()
	var baja := A.suelo(ctx, q.global_position + d * largo).y + 0.34      # va bajando: a los chicos también les pega de lleno
	var va := (Vector3(q.global_position.x, baja, q.global_position.z) + d * largo - de0).normalized()
	var a := Kit.animado(e, de0, dur)
	var rio := A.Chorro.new(0.13, 0.34)
	a.add_child(rio)
	var hilos := []
	for k in 2:                                                      # dos hilos que le dan vueltas
		var h := A.Chorro.new(0.03, 0.06)
		a.add_child(h)
		hilos.append(h)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var de: Vector3 = boca.call()
		var fin := Vector3(q.global_position.x, 0, q.global_position.z) + d * largo if is_instance_valid(q) else de + d * largo
		fin.y = baja
		var u := 1.0 - pow(1.0 - clampf(n.t / 0.13, 0.0, 1.0), 2.0)
		var ini := de.lerp(fin, smoothstep(CORRE, dur, n.t))
		var pta := de.lerp(fin, u)
		rio.apuntar(ini, pta)
		var g := n.t * 26.0
		for k in 2:
			var x := (lado * cos(g + PI * k) + Vector3.UP * sin(g + PI * k))
			hilos[k].apuntar(ini + x * 0.10, pta - x * 0.42)
		n.global_position = pta
	a.paso.call(a, 0.0, 0.0)
	for t in ["salpica", "salpica2"]:                                # la cabeza del chorro
		Luz.soltar(a, a.global_position, {"tex": t, "tapa": 1.0, "n": 14, "vida": 0.34, "dura": CORRE, "forma": "esfera", "r": 0.30, "afuera": true, "vel": [1.0, 3.2], "freno": 2.0, "tam": [0.40, 0.80], "curva": "baja", "color": Luz.AGUA, "gira": 180.0})
	Luz.soltar(a, a.global_position, {"tex": "humo", "tapa": 0.95, "n": 18, "vida": 0.40, "dura": CORRE, "forma": "esfera", "r": 0.35, "vel": [0.4, 1.6], "tam": [0.55, 1.05], "curva": "crece", "color": Luz.ESPUMA})
	var chorro := A.sigue(e, q, CORRE + 0.7, boca)
	Luz.soltar(chorro, de0, {"tex": "chorro", "tapa": 1.0, "larga": 2.8, "n": 70 if cal < 2 else 30, "vida": 0.42, "dura": CORRE, "color": Luz.AGUA, "tam": [0.20, 0.42], "curva": "brilla", "forma": "esfera", "r": 0.16, "dir": va, "abre": 4.0, "vel": [15.0, 19.0], "grav": Vector3(0, -2.0, 0)})
	Luz.soltar(chorro, de0, {"tex": "gotita", "tapa": 1.0, "larga": 1.8, "n": 60 if cal < 2 else 24, "vida": 0.55, "dura": CORRE, "color": Luz.GOTA, "tam": [0.05, 0.13], "curva": "brilla", "forma": "esfera", "r": 0.2, "dir": va, "abre": 13.0, "vel": [8.0, 16.0], "grav": Vector3(0, -7.0, 0)})
	Luz.soltar(chorro, de0, {"tex": "humo", "tapa": 0.9, "n": 40 if cal < 2 else 16, "vida": 0.45, "dura": CORRE, "color": Luz.ESPUMA, "tam": [0.30, 0.65], "curva": "crece", "forma": "esfera", "r": 0.15, "dir": va, "abre": 6.0, "vel": [9.0, 15.0]})
	Luz.destello(e, de0, 2.2, 0.26, Color(0.74, 0.96, 1.0, 1.0))
	for i in 4:
		var x := A.suelo(ctx, q.global_position + d * largo * (0.28 + 0.24 * i))
		A.tras(ctx, 0.05 + 0.035 * i, func() -> void:
			Luz.mancha(e, x + Vector3.UP * 0.02, 0.95, 2.6, Color(0.09, 0.14, 0.20, 0.20))
			Luz.onda(e, x + Vector3.UP * 0.05, 0.2, 1.3, 0.4, Color(0.55, 0.92, 1.0, 0.8)))
	A.tras(ctx, 0.12, func() -> void: A.salpica(e, A.suelo(ctx, q.global_position + d * largo), 1.05, cal))
	A.tras(ctx, 0.34, func() -> void: A.salpica(e, A.suelo(ctx, q.global_position + d * largo), 0.80, maxi(1, cal), false))
	Son.ef("mt_rio", de0, 1.0, 0.92, 0.0)
	A.sacude(q, 0.05, CORRE)


## Llama a la tormenta: la nube se oscurece, el agua se arremolina abajo y el espíritu del río cae de cabeza.
func tormenta_del_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := A.suelo(ctx, ctx["punto"])
	var t := float(ctx["t_impacto"])
	var r := float(ctx["mec"].get("radio", 3))
	var cal := A.calidad(q)
	var alto := 4.3
	Luz.marca(e, c + Vector3.UP * 0.05, r, t + 0.05, Color(0.20, 0.66, 1.0, 1.0), "anillo", 2.4)
	var n0 := Kit.animado(e, c, t + 0.9)                              # la nube, negra de agua
	var L := []
	for i in 3:
		var mi := A.pieza("NubeN")
		n0.add_child(mi)
		L.append(mi)
	n0.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var x := n.t
		for i in 3:
			var k := smoothstep(0.02 * i, 0.26, x) * (1.0 - smoothstep(t + 0.35, t + 0.88, x))
			var g := TAU * i / 3.0 + x * 1.6
			(L[i] as Node3D).transform = Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3(1.0, 0.8, 1.0) * maxf(0.001, r * 0.44 * k)), Vector3(cos(g), 0, sin(g)) * r * 0.38 + Vector3.UP * (alto + 0.12 * sin(x * 5.0 + i)))
	n0.paso.call(n0, 0.0, 0.0)
	var m := A.de_agua(Vector3(1, 0.3, 0), 3.0, 3.4)                 # el remolino que se cierra
	A.muchas(e, c, "Cresta", 7, t + 0.05, func(i: int, x: float) -> Transform3D:
		var u := clampf(x / t, 0.0, 1.0)
		var g := TAU * i / 7.0 + 7.5 * u * u + 1.5 * u
		var w := Vector3(sin(g), 0, cos(g))
		var s := lerpf(0.50, 0.40, u) * smoothstep(0.0, 0.2, u)
		return Transform3D(A.hacia(Vector3(w.z, 0, -w.x)) * Basis.from_scale(Vector3(s, maxf(0.001, s * lerpf(0.6, 1.7, u)), s)), w * lerpf(r * 0.95, 0.60, u * u) + Vector3.UP * 0.12 * u), m)
	Luz.soltar(e, c + Vector3.UP * 0.15, {"tex": "humo", "tapa": 0.9, "n": 30, "vida": 0.40, "dura": t - 0.1, "color": Luz.ESPUMA, "tam": [0.25, 0.60], "curva": "baja", "forma": "anillo", "r": r * 0.7, "hueco": 0.3, "dir": Vector3.UP, "abre": 20.0, "vel": [0.5, 1.6]})
	Luz.soltar(e, c + Vector3.UP * alto, {"tex": "gotita", "tapa": 1.0, "larga": 5.0, "n": 110 if cal < 2 else 36, "vida": 0.44, "dura": t + 0.25, "color": Luz.GOTA, "tam": [0.04, 0.07], "forma": "anillo", "r": r * 0.9, "hueco": 0.0, "dir": Vector3.DOWN, "abre": 2.0, "vel": [9.0, 10.0]})
	var pm := A.de_agua(Vector3(0, 0, -1), 3.8)
	var cae := 0.26
	var a := Kit.animado(e, c + Vector3.UP * alto, t)
	var pez := Node3D.new()
	a.add_child(pez)
	pez.add_child(A.pieza("Pez", pm))
	var cola := A.pieza("PezCola", pm)
	cola.position = Vector3(0, 0, -0.66)
	pez.add_child(cola)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var u := clampf((n.t - (t - cae)) / cae, 0.0, 1.0)
		n.global_position = c + Vector3.UP * lerpf(alto + 0.4, 0.2, u * u)
		pez.basis = Basis(Vector3.UP, n.t * 9.0) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3.ONE * maxf(0.001, 2.15 * smoothstep(0.0, 0.25, u)))
		cola.rotation.y = 0.6 * sin(n.t * 34.0)
	a.paso.call(a, 0.0, 0.0)
	A.tras(ctx, t, func() -> void:
		A.salpica(e, c, 1.75, cal)
		var D := []
		for i in 9:
			var g := TAU * i / 9.0
			D.append(Vector3(sin(g), 0, cos(g)))
		_crestas(ctx, c, D, 0.7, r * 0.92, 0.62, 0.55)
		Luz.onda(e, c + Vector3.UP * 0.07, 0.4, r * 1.08, 0.45, Color(0.62, 0.94, 1.0, 1.0))
		Leon.piedras(e, c, 7, 4.0, 0.14)
		Son.ef("mt_agua", c, 3.0, 0.78)
		A.sacude(q, 0.16, 0.32)
		if is_instance_valid(q):
			for o in _aliados(e, q, c, r + 0.5):
				A.cura(e, o, 0.8))
	Son.ef("mt_rio", c, -4.0, 0.80)


# ------------------------------------------------------------------ rama del bosque

## Apoya la palma en la tierra: lo que corre por debajo revienta en raíces que se cierran como una mano.
func raices_atrapantes(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := A.suelo(ctx, ctx["punto"])
	var t := float(ctx["t_impacto"])
	var r := float(ctx["mec"].get("radio", 2.5))
	var dura := maxf(1.6, float(ctx["mec"].get("estado", {}).get("s", 2.0)) if ctx["mec"].get("estado") is Dictionary else 2.0) + 0.45
	Luz.marca(e, c + Vector3.UP * 0.05, r, t + 0.05, Color(0.44, 0.92, 0.30, 1.0), "anillo", 1.6)
	_viaja(ctx, A.suelo(ctx, q.global_position + A.frente(q) * 0.6), c, t)
	A.tras(ctx, t, func() -> void:
		A.brota(e, c, "Raiz0", _ronda(7, r * 0.80, 1.35, 0.0, 0.0, true, 0.0, 0.12), dura, 0.17, 0.42, 0.03)
		A.brota(e, c, "Raiz1", _ronda(6, r * 0.48, 1.05, 0.06, 0.4, true, 0.0, 0.14), dura, 0.17, 0.42, 0.03)
		A.brota(e, c, "Raiz1", _ronda(5, r * 0.20, 0.72, 0.10, 0.9, false, 0.0, 0.2), dura, 0.17, 0.42, 0.04)
		A.brota(e, c, "Brote", _ronda(7, r * 0.92, 0.75, 0.22, 0.2, false, 0.15, 0.4), dura, 0.24, 0.4, 0.08)
		_tierra(e, c, r * 0.9, 14, 4.4)
		_hojarasca(e, c, 24, r, 1.3)
		Leon.grietas(e, c, r, 9, Color(0.44, 1.0, 0.32, 1.0), 1.4)
		Luz.onda(e, c + Vector3.UP * 0.07, 0.3, r * 1.08, 0.40, Color(MUSGO, 1.0))
		Son.ef("mt_raices", c)
		A.sacude(q, 0.10, 0.24)
		for o in (ctx["lanzador"] as Lanzador).en_circulo(c, r, q):       # a cada uno lo agarra de las patas
			A.brota(e, (o as Node3D).global_position, "Raiz0", _ronda(4, 0.42, 0.62, 0.05, randf() * 3.0, true, 0.0, 0.1), dura, 0.18, 0.40, 0.05))


## Golpea dos veces y la corteza le trepa por el cuerpo: pecho, lomo, hombros, brazos y piernas.
func piel_de_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var dur := float(ctx["mec"].get("duracion", 6))
	for k in 2:
		A.tras(ctx, 0.15 + 0.15 * k, func() -> void:
			var p := A.suelo(ctx, q.global_position)
			Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.5 + 0.5 * k, 0.40, Color(MUSGO, 0.95))
			Leon.polvo(e, p, 0.9, 7, 0.3, 0.45))
	# [hueso, cuál, hacia dónde mira en su cuerpo, desde dónde (medidas del modelo), cuánto afuera, tamaño, atraso]
	var P := [["Cadera", 0, Vector3(0, 0, 1), Vector3(0, 0.84, 0.02), 0.40, 0.56, 0.38], ["Torso", 0, Vector3(-0.62, 0, 1), Vector3(0, 1.17, 0.02), 0.41, 0.60, 0.46], ["Torso", 0, Vector3(0.62, 0, 1), Vector3(0, 1.17, 0.02), 0.41, 0.60, 0.49],
			["Cadera", 1, Vector3(-1, 0, 0.35), Vector3(0, 0.86, 0.02), 0.41, 0.66, 0.42], ["Cadera", 1, Vector3(1, 0, 0.35), Vector3(0, 0.86, 0.02), 0.41, 0.66, 0.44],
			["Torso", 0, Vector3(-0.55, 0, -1), Vector3(0, 1.16, -0.04), 0.44, 0.66, 0.52], ["Torso", 0, Vector3(0.55, 0, -1), Vector3(0, 1.16, -0.04), 0.44, 0.66, 0.55], ["Cadera", 0, Vector3(0, 0, -1), Vector3(0, 0.80, -0.04), 0.46, 0.60, 0.50],
			["BrazoI", 1, Vector3(-1, 0.70, 0.1), Vector3(-0.55, 1.28, -0.02), 0.14, 0.72, 0.58], ["BrazoD", 1, Vector3(1, 0.70, 0.1), Vector3(0.55, 1.28, -0.02), 0.14, 0.72, 0.60],
			["AntebrazoI", 2, Vector3(-1, 0.50, 0.25), Vector3(-0.766, 0.97, 0.01), 0.105, 0.70, 0.64], ["AntebrazoD", 2, Vector3(1, 0.50, 0.25), Vector3(0.766, 0.97, 0.01), 0.105, 0.70, 0.66],
			["MusloI", 1, Vector3(-0.45, 0, 1), Vector3(-0.23, 0.58, 0.03), 0.185, 0.58, 0.40], ["MusloD", 1, Vector3(0.45, 0, 1), Vector3(0.23, 0.58, 0.03), 0.185, 0.58, 0.42],
			["CanillaI", 2, Vector3(-0.35, 0, 1), Vector3(-0.27, 0.33, 0.01), 0.130, 0.62, 0.36], ["CanillaD", 2, Vector3(0.35, 0, 1), Vector3(0.27, 0.33, 0.01), 0.130, 0.62, 0.37]]
	var a := Kit.animado(q, q.global_position, dur)
	var L := []
	for i in P.size():
		var mi := A.pieza("Corteza%d" % int(P[i][1]))
		a.add_child(mi)
		L.append(mi)
	var sono := [0]
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.get("vivo")):
			return
		for i in P.size():
			var x: Array = P[i]
			var s := n.t - float(x[6])
			var u := clampf(s / 0.20, 0.0, 1.0) - 1.0
			var k := 1.0 + 2.70158 * u * u * u + 1.70158 * u * u
			var cae := maxf(0.0, n.t - (dur - 0.55 + 0.02 * i))
			var de: Transform3D = q.vivo.en_reposo(str(x[0]))
			var dir := (x[2] as Vector3).normalized()
			var b := A.hacia(dir) * Basis(Vector3.RIGHT, -asin(dir.y))
			var tam := float(x[5]) * maxf(0.001, k * (1.0 if s > 0.0 else 0.0) * (1.0 - smoothstep(0.25, 0.52, cae)))
			var w: Transform3D = de * Transform3D(b * Basis.from_scale(Vector3.ONE * tam), (x[3] as Vector3) * 0.78 + dir * float(x[4]) * (1.0 + 0.6 * (1.0 - minf(1.0, maxf(0.0, s) / 0.12))))
			w.origin += (de.basis * dir).normalized() * cae * 1.6 + Vector3.DOWN * 4.2 * cae * cae
			(L[i] as Node3D).global_transform = w
			if s > 0.0 and i >= int(sono[0]):
				sono[0] = i + 1
				Luz.soltar(e, w.origin, {"tex": "destello", "tapa": 0.25, "n": 5, "vida": 0.5, "color": A.SAVIA, "tam": [0.07, 0.15], "forma": "esfera", "r": 0.10, "afuera": true, "vel": [0.6, 1.6]})
	a.paso.call(a, 0.0, 0.0)
	Son.ef("mt_cruje", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	A.tras(ctx, 0.34, func() -> void:
		var c := A.suelo(ctx, q.global_position)
		_hojarasca(e, c, 18, 1.2, 1.5)
		A.brota(e, c, "Raiz0", _ronda(6, 0.70 * k0, 0.40, 0.0, 0.2, true), 1.3, 0.2, 0.4, 0.03)
		Luz.soltar(q, c + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 34, "vida": 0.8, "dura": 0.45, "color": A.SAVIA, "tam": [0.09, 0.20], "forma": "anillo", "r": 0.75 * k0, "dir": Vector3.UP, "abre": 10.0, "vel": [1.2, 2.8]}))
	A.tras(ctx, dur - 0.5, func() -> void:
		_hojarasca(e, q.global_position + Vector3.UP * 0.6, 15, 1.0, 0.6)
		Son.ef("mt_cruje", q.global_position + Vector3.UP, -6.0, 1.3))
	A.hojas(q, q.global_position, 6, dur, func(i: int, t: float, z: float) -> Array:      # de vez en cuando se le cae una hoja
		var u := fmod(t / 1.9 + z, 1.0)
		var g := i * 2.1 + t * 0.7
		return [Vector3(cos(g), 0, sin(g)) * (0.55 + 0.25 * u) * k0 + Vector3.UP * (1.5 - 1.4 * u) * k0, 0.95 * sin(PI * u) * smoothstep(0.6, 1.0, t) * (1.0 - smoothstep(dur - 0.7, dur - 0.3, t))])


## Clava el tótem y las espinas salen corriendo por el suelo hasta donde apuntó.
func espinas_del_bosque(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := A.suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 2))
	var de := A.suelo(ctx, q.global_position + (ctx["dir"] as Vector3) * 0.75)
	var v := c - de
	v.y = 0.0
	var d := v.normalized() if v.length() > 0.1 else (ctx["dir"] as Vector3)
	var lado := Vector3(d.z, 0, -d.x)
	var n := clampi(int((v.length() - r * 0.6) / 0.34), 0, 16)
	var L := []
	for i in n:
		var p := A.suelo(ctx, de + d * 0.34 * i + lado * (0.16 if i % 2 else -0.16)) - de
		L.append([p, A.hacia(d, 0.25, randf_range(-0.2, 0.2)), 0.48 + 0.30 * i / maxf(1.0, n), 0.008 * i])
	if not L.is_empty():
		A.brota(e, de, "Espina2", L, 1.05, 0.10, 0.28, 0.0)
	for k in 3:
		var M := []
		var cuantas: int = [5, 6, 6][k]
		for i in cuantas:
			var g := TAU * i / cuantas + k * 0.7 + randf_range(-0.2, 0.2)
			var x := Vector3(sin(g), 0, cos(g))
			var rr: float = [0.42, 1.05, 1.65][k] * r / 2.0 * randf_range(0.9, 1.1)
			M.append([x * rr, A.hacia(x, 0.12 + 0.20 * k), [1.45, 1.20, 0.95][k] * randf_range(0.85, 1.15), 0.02 + 0.045 * k + 0.006 * i])
		A.brota(e, c, "Espina%d" % k, M, 1.35, 0.12, 0.32, 0.0)
	_tierra(e, c, r, 12, 4.2)
	_hojarasca(e, c, 24, r * 1.1, 1.5)
	Leon.grietas(e, c, r * 1.1, 8, Color(0.50, 1.0, 0.30, 1.0), 1.2)
	Luz.onda(e, c + Vector3.UP * 0.07, 0.3, r * 1.15, 0.36, Color(MUSGO, 1.0))
	Leon.chispas(e, c + Vector3.UP * 0.3, 20, 6.5, A.SAVIA)
	Luz.destello(e, c + Vector3.UP * 0.6, 2.4, 0.22, Color(0.85, 1.0, 0.55, 0.95))
	Son.ef("mt_raices", c, 0.0, 1.25)
	A.sacude(q, 0.10, 0.22)


## Crecen dos ramas enormes de su tótem y las baja con él: el golpe del roble.
func furia_del_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var t := float(ctx["t_impacto"])
	var r := float(ctx["mec"].get("radio", 3))
	var a := Kit.animado(q, q.global_position, t + 0.75)
	var R := []
	for sg in [1.0, -1.0]:
		var mi := A.pieza("BrazoD" if sg > 0.0 else "BrazoI")
		a.add_child(mi)
		R.append([mi, sg])
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.get("vivo")):
			return
		var x := n.t
		var f := A.frente(q)
		var sube := smoothstep(0.0, t * 0.62, x)
		var baja := clampf((x - t * 0.70) / (t * 0.30), 0.0, 1.0)
		var s := 1.62 * k0 * sube * (1.0 - smoothstep(t + 0.35, t + 0.72, x))
		for z in R:
			var sg: float = z[1]
			var ang := lerpf(0.45, 1.05, sube) - 1.42 * baja * baja + 0.05 * sin(maxf(0.0, x - t) * 38.0) * exp(-maxf(0.0, x - t) * 9.0)
			var b := A.hacia(f) * Basis(Vector3.UP, -sg * 0.55 * baja) * Basis(Vector3.BACK, sg * ang) * Basis.from_scale(Vector3.ONE * maxf(0.001, s))
			(z[0] as Node3D).global_transform = Transform3D(b, q.global_position + Vector3.UP * (1.15 - 0.35 * baja) * k0 - f * 0.15 * k0 + Vector3(f.z, 0, -f.x) * sg * 0.30 * k0)
	a.paso.call(a, 0.0, 0.0)
	Luz.soltar(q, q.global_position + Vector3.UP * 1.6 * k0, {"tex": "destello", "tapa": 0.25, "n": 30, "vida": 0.5, "dura": t * 0.8, "color": A.SAVIA, "tam": [0.09, 0.20], "forma": "esfera", "r": 1.1, "vel": [0.1, 0.6]})
	Luz.marca(e, A.suelo(ctx, q.global_position) + Vector3.UP * 0.05, r, t + 0.05, Color(0.46, 0.95, 0.30, 0.9), "anillo", 1.4)
	A.tras(ctx, t, func() -> void:
		var c := A.suelo(ctx, q.global_position)
		A.brota(e, c, "Raiz0", _ronda(9, r * 0.52, 0.95, 0.0, 0.0, false, 0.45, 0.12), 1.25, 0.12, 0.35, 0.02)
		A.brota(e, c, "Raiz1", _ronda(11, r * 0.86, 0.80, 0.06, 0.25, false, 0.55, 0.12), 1.25, 0.12, 0.35, 0.02)
		_tierra(e, c, r * 0.9, 18, 5.0)
		_hojarasca(e, c, 45, r * 1.25, 1.9, 1.5)
		Leon.grietas(e, c, r, 13, Color(0.48, 1.0, 0.30, 1.0), 1.7)
		Luz.onda(e, c + Vector3.UP * 0.07, 0.4, r * 1.08, 0.42, Color(0.66, 1.0, 0.42, 1.0))
		Paladin._corona(e, c, r * 0.9, 0.8, 0.6, 0.08, Color(0.42, 1.0, 0.32), 0.9, 0.15)
		Leon.chispas(e, c + Vector3.UP * 0.3, 26, 7.5, A.SAVIA)
		Son.ef("mt_raices", c, 2.0, 0.80)
		Son.ef("mt_cae_cumbre", c, -6.0, 1.1)
		A.sacude(q, 0.20, 0.36)
		if A.calidad(q) < 2:
			Luz.relampago(e, c + Vector3.UP * 0.8, Color(0.55, 1.0, 0.40), 2.8, 5.5, 0.35))


## Sopla tres semillas y, donde caen, crecen tres robles con mala cara que reparten ramazos hasta que se cansan.
const ROBLES := 3
func bosque_vivo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var c := A.suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 3))
	var t := float(ctx["t_impacto"])
	var dur := float(ctx["mec"].get("duracion", 6))
	var d: Vector3 = ctx["dir"]
	var g0 := atan2(d.x, d.z)
	Luz.marca(e, c + Vector3.UP * 0.05, r, t + dur, Color(0.40, 0.90, 0.32, 0.45), "runas", 0.10)
	var arboles := []
	for i in ROBLES:
		var g := g0 + PI + TAU * (i + 0.5) / ROBLES
		var p := A.suelo(ctx, c + Vector3(sin(g), 0, cos(g)) * r * 0.60)
		A.tras(ctx, 0.23 + 0.03 * i, func() -> void:
			var de := A.palma(q)
			var va := maxf(0.10, t - 0.26 - 0.03 * i)
			var s := Kit.animado(e, de, va)
			var mi := A.pieza("Semilla")
			s.add_child(mi)
			s.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
				n.global_position = de.lerp(p, f) + Vector3.UP * 1.3 * sin(PI * f)
				mi.basis = Basis(Vector3.UP, f * 30.0 + i) * Basis.from_scale(Vector3.ONE * 1.5 * k0)
			s.paso.call(s, 0.0, 0.0)
			Luz.soltar(s, de, {"tex": "destello", "tapa": 0.25, "n": 16, "vida": 0.5, "dura": va, "color": A.SAVIA, "tam": [0.07, 0.15], "forma": "esfera", "r": 0.08, "vel": [0.05, 0.4]}))
		A.tras(ctx, t + 0.04 * i, func() -> void: arboles.append(_roble(ctx, p, c, 1.12 - 0.08 * i, dur - 0.04 * i, i)))
	A.tras(ctx, t, func() -> void:
		Luz.onda(e, c + Vector3.UP * 0.07, 0.4, r * 1.05, 0.5, Color(MUSGO, 1.0))
		A.brota(e, c, "Flor", _ronda(12, r * 0.80, 1.1, 0.2, 0.0, false, 0.2, 0.6), dur - 0.2, 0.26, 0.5, 0.06)
		A.brota(e, c, "Brote", _ronda(8, r * 0.95, 0.95, 0.15, 0.4, false, 0.1, 0.4), dur - 0.2, 0.28, 0.5, 0.07)
		Son.ef("mt_raices", c, 0.0, 0.9)
		A.sacude(q, 0.12, 0.3))
	for k in int(dur):                                               # cada segundo le toca a uno: se inclina y pega
		A.tras(ctx, t + 0.55 + k, func() -> void:
			if arboles.is_empty():
				return
			var o: Node = arboles[k % arboles.size()]
			if is_instance_valid(o) and is_instance_valid(q):
				var cerca: Vector3 = c
				var lejos := 99.0
				for x in (ctx["lanzador"] as Lanzador).en_circulo(c, r + 0.4, q):
					var l: float = (x as Node3D).global_position.distance_to((o as Node3D).global_position)
					if l < lejos:
						lejos = l
						cerca = (x as Node3D).global_position
				o.set_meta("pega", [(o as Kit.Animado).t, cerca])
				A.tras(ctx, 0.20, func() -> void:
					if is_instance_valid(o):
						var v: Vector3 = cerca - (o as Node3D).global_position
						v.y = 0.0
						var p: Vector3 = (o as Node3D).global_position + v.normalized() * minf(1.5, maxf(0.9, v.length()))
						_tierra(e, A.suelo(ctx, p), 0.8, 5, 3.0)
						_hojarasca(e, p + Vector3.UP * 0.5, 9, 0.9, 0.8, 0.9)
						Luz.destello(e, p + Vector3.UP * 0.7, 1.5, 0.18, Color(0.90, 1.0, 0.62, 0.95))
						Son.ef("mt_cruje", p, -5.0, 1.2)))


## Un roble de los suyos. meta "pega": [desde cuándo, a quién].
static func _roble(ctx: Dictionary, p: Vector3, c: Vector3, tam: float, dur: float, i: int) -> Kit.Animado:
	var e: Node = ctx["escena"]
	var a := Kit.animado(e, p, dur)
	var tronco := A.pieza("Tronco")
	a.add_child(tronco)
	var copa := A.pieza("Copa")
	copa.position = Vector3(0, 1.62, 0)
	tronco.add_child(copa)
	var ramas := []
	for sg in [1.0, -1.0]:
		var mi := A.pieza("RamaD" if sg > 0.0 else "RamaI")
		mi.position = Vector3(sg * 0.22, 1.30, 0.02)
		tronco.add_child(mi)
		ramas.append(mi)
	var v0 := c - p
	var mira := [atan2(-v0.x, -v0.z) + PI]
	a.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
		var t := n.t
		var u := minf(1.0, t / 0.40) - 1.0
		var sale := 1.0 + 2.70158 * u * u * u + 1.70158 * u * u
		var baja := smoothstep(dur - 0.45, dur - 0.03, t)
		var pega := 0.0
		var alza := 0.0
		if n.has_meta("pega"):
			var x: Array = n.get_meta("pega")
			var s := t - float(x[0])
			var v: Vector3 = (x[1] as Vector3) - n.global_position
			if v.length() > 0.2:
				mira[0] = lerp_angle(float(mira[0]), atan2(v.x, v.z), 1.0 - exp(-14.0 * dt))
			alza = smoothstep(0.0, 0.14, s) * (1.0 - smoothstep(0.14, 0.21, s))
			pega = smoothstep(0.14, 0.21, s) * (1.0 - smoothstep(0.32, 0.62, s))
		var w := t * 2.2 + i * 2.0
		tronco.basis = Basis(Vector3.UP, float(mira[0])) * Basis(Vector3.RIGHT, 0.04 * sin(w) - 0.16 * alza + 0.42 * pega) * Basis(Vector3.BACK, 0.04 * cos(w * 0.8)) * Basis.from_scale(Vector3(lerpf(0.6, 1.0, sale), 1.0, lerpf(0.6, 1.0, sale)) * maxf(0.001, tam * sale * (1.0 - baja)))
		tronco.position = Vector3.DOWN * 0.5 * baja
		copa.rotation = Vector3(0.05 * sin(w - 0.7) - 0.10 * alza + 0.20 * pega, 0, 0.06 * cos(w * 0.8 - 0.7))
		copa.scale = Vector3.ONE * (1.0 + 0.02 * sin(w * 1.7) - 0.06 * pega)
		for k in 2:
			var sg := 1.0 if k == 0 else -1.0
			(ramas[k] as Node3D).rotation = Vector3(-1.5 * alza + 1.25 * pega, -sg * 0.85 * pega, sg * (0.12 * sin(w * 1.3 + k) + 0.85 * alza - 0.35 * pega))
	a.paso.call(a, 0.0, 0.0)
	_tierra(e, p, 1.0, 8, 3.8)
	_hojarasca(e, p + Vector3.UP * 1.2, 15, 1.2, 0.9)
	A.brota(e, p, "Raiz1", _ronda(4, 0.60, 0.40, 0.08, i, false, 0.4), dur - 0.1, 0.2, 0.4, 0.02)
	A.hojas(a, p, 6, dur, func(j: int, t: float, z: float) -> Array:       # las hojas que se le caen
		var u := fmod(t / 2.2 + z, 1.0)
		var g := j * 2.1 + t * 0.6
		return [Vector3(cos(g), 0, sin(g)) * (0.5 + 0.35 * u) + Vector3.UP * (2.1 - 2.0 * u) * tam, 1.0 * sin(PI * u) * smoothstep(0.5, 1.0, t) * (1.0 - smoothstep(dur - 0.6, dur - 0.2, t))])
	return a
