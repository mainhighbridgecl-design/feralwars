extends RefCounted
## Cómo se ven las quince habilidades del Berserker cuando las hace el Mastín tibetano con su modelo de esqueleto. Las llama Recetas.dibujar en la pantalla de cada uno; con las
## otras razas siguen las de recetas_perros.gd. Mismos números y mismos tiempos.
##
## Todo sale de él: las dos hachas que se hizo con la puerta rota (fierro al rojo, chispas y astillas), los cuernos del casco, sus patas y su rabia. Rojo de brasa y fierro de
## forja; el verde, solo cuando se cura. Los segundos se cuentan desde que se dibuja: las que pegan con el arma parten a los 0,20 de la animación (golpe_arma.gd).

const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Montana := preload("res://juego3d/habilidades/recetas_montana.gd")
const Paladin := preload("res://juego3d/habilidades/recetas_paladin.gd")
const Son := preload("res://juego3d/audio/son.gd")

const ROJO := Color(1.0, 0.13, 0.05)
const FORJA := Color(1.0, 0.45, 0.12)
const VIVO := Color(1.0, 0.86, 0.62)
const BRASAS := [[0.0, Color(1.0, 0.92, 0.66, 1.0)], [0.30, Color(1.0, 0.52, 0.14, 1.0)], [0.70, Color(0.95, 0.14, 0.04, 0.9)], [1.0, Color(0.45, 0.02, 0.01, 0.0)]]
const RESCOLDO := [[0.0, Color(1.0, 0.55, 0.25, 0.0)], [0.15, Color(1.0, 0.40, 0.14, 1.0)], [0.65, Color(1.0, 0.12, 0.05, 0.9)], [1.0, Color(0.40, 0.01, 0.02, 0.0)]]
const VAPOR := [[0.0, Color(1.0, 0.84, 0.78, 0.0)], [0.12, Color(1.0, 0.80, 0.72, 0.90)], [1.0, Color(0.96, 0.90, 0.88, 0.0)]]
const HABILIDADES := ["doble_hachazo", "torbellino_de_hachas", "hachazo_de_lado", "hacha_voladora", "ejecutar", "rabia", "salto_furioso", "cabezazo", "pisoton_furioso", "frenesi",
		"grunido", "segundo_aire", "rugido_de_reto", "aguante_de_hierro", "imparable"]


static func tiene(id: String, quien) -> bool:
	return id.begins_with("rottweiler__") and id.get_slice("__", 1) in HABILIDADES and A.con_clase(quien, "berserker")


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ ayudas

## Astillas de la puerta que saltan y rebotan.
static func _astillas(e: Node, c: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.12, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.6, 1.2), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(8.0, 20.0), tam * randf_range(0.5, 1.0)])
	A.muchas(e, c, "Astilla%d" % (randi() % 3), n, 0.95, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var s: float = float(q[4]) * (1.0 - smoothstep(0.65, 0.95, t))
		return Transform3D(Basis(q[2], float(q[3]) * t) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), (q[0] as Vector3) + v0 * t + Vector3(0, -7.0, 0) * t * t))


## El filo de un hacha encendido: una cinta de fuego que lo sigue, y brasas que se le caen mientras dura. cual: 0 la derecha, 1 la izquierda.
static func _brasero(e: Node, q: Node3D, cual: int, dur: float, n := 40, tam := 1.0) -> void:
	var a := A.sigue(e, q, dur + 0.6, func() -> Vector3: return q.vivo.punta_de(cual))
	if A.calidad(q) < 3:
		var fuego := []                                          # una gorda, roja, y adentro una fina, amarilla
		for k in 2:
			fuego.append(Luz.cinta(e, true, [0.34, 0.20][k], [0.30, 0.15][k] * tam * A.porte(q), [Color(1.0, 0.30, 0.07, 0.95), Color(1.0, 0.72, 0.28, 0.95)][k]))
		var paso: Callable = a.paso
		a.paso = func(nodo: Kit.Animado, f: float, dt: float) -> void:
			paso.call(nodo, f, dt)
			for c in fuego:
				if is_instance_valid(c):
					if nodo.t < dur:
						c.agregar(nodo.global_position)
					else:
						c.sigue = false
		a.tree_exiting.connect(func() -> void:
			for c in fuego:
				if is_instance_valid(c):
					c.sigue = false)
	Luz.soltar(a, a.global_position, {"tex": "llama", "tapa": 0.55, "n": int(n * 0.5), "vida": 0.26, "dura": dur, "color": Luz.FUEGO, "tam": [0.10 * tam, 0.22 * tam], "curva": "llama", "forma": "esfera", "r": 0.12, "dir": Vector3.UP, "abre": 20.0, "vel": [0.5, 1.4]})
	Luz.soltar(a, a.global_position, {"tex": "chispa", "tapa": 0.25, "n": int(n * 0.7), "vida": 0.55, "dura": dur, "color": BRASAS, "tam": [0.05, 0.12], "forma": "esfera", "r": 0.16, "dir": Vector3.UP, "abre": 70.0, "vel": [0.4, 1.6], "grav": Vector3(0, -1.2, 0)})


## El hachazo en el blanco: fogonazo, chispas y la marca ardiendo.
static func _pega(ctx: Dictionary, p: Vector3, d: Vector3, ang: float, k: float) -> void:
	var e: Node = ctx["escena"]
	A.corte(e, p, d, ang, 1.9 * k, 0.40, ROJO)
	Luz.destello(e, p, 1.7 * k, 0.17, Color(1.0, 0.86, 0.62, 1.0))
	Luz.destello(e, p, 1.5 * k, 0.26, Color(1.0, 0.20, 0.08, 0.65), "suave")
	Leon.chispas(e, p, int(14 * k), 7.0, BRASAS, (d + Vector3.UP * 0.35).normalized(), 62.0)
	Son.ef("mt_tajo", p, -3.0)


## Estela que dejan los ojos encendidos (y se apaga con ellos).
static func _ojos(e: Node, q: Node3D, dur: float, color: Color) -> void:
	if A.calidad(q) >= 3:
		return
	var L := []
	for i in 2:
		L.append(Luz.cinta(e, true, 0.30, 0.050 * A.porte(q), color))
	var a := Kit.animado(e, q.global_position, dur)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		var ojos: Array[Vector3] = q.vivo.pupilas()
		for i in 2:
			if is_instance_valid(L[i]):
				L[i].color = Color(color, color.a * minf(1.0, (1.0 - f) * 12.0))
				L[i].agregar(ojos[i])
	a.tree_exiting.connect(func() -> void:
		for c in L:
			if is_instance_valid(c):
				c.sigue = false)


# ------------------------------------------------------------------ rama de las hachas

## Un hachazo con cada mano: la V de fuego le queda marcada en el pecho al otro.
func doble_hachazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	for k in 2:
		A.tras(ctx, 0.21 * k, func() -> void:
			var sg := 1.0 if k == 0 else -1.0
			var c := q.global_position + Vector3.UP * 0.98 * k0 + d * 0.15
			Leon.arco(e, c, d, 1.10 * k0, 1.66 * k0, 2.5, 0.32, ROJO, 0.55 * sg, 0.50, k == 1)
			Leon.arco(e, c, d, 1.02 * k0, 1.50 * k0, 2.3, 0.22, VIVO, 0.55 * sg, 0.15, k == 1, 0.9)
			var p := A.blanco(ctx)
			_pega(ctx, p, d, -sg * 0.95, 1.0 + 0.15 * k)
			if k == 1:
				_astillas(e, p, 5, 4.0, 0.42, d)
				Luz.aro(e, p, d, 0.2, 1.25, 0.28, Color(1.0, 0.36, 0.14, 1.0))
				A.sacude(q, 0.07, 0.14))


## Gira con los brazos abiertos: dos ruedas de fierro al rojo que siguen a cada hacha, y el polvo que levanta.
func torbellino_de_hachas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var dur := 0.78
	var a := Kit.animado(q, q.global_position, dur)
	var filos := []
	for i in 2:
		for capa in 2:
			var m := ShaderMaterial.new()
			m.shader = Leon.FILO
			m.set_shader_parameter("color", ROJO if capa == 0 else VIVO)
			m.set_shader_parameter("tapa", 0.75)
			var mi := MeshInstance3D.new()
			mi.mesh = Leon._malla_arco(2.7, 0.44 if capa == 0 else 0.14, 0.20 if capa == 0 else 0.10)
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			a.add_child(mi)
			filos.append([mi, m, i, capa])
	var antes := [INF, 1.0]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		n.global_transform = Transform3D(Basis.IDENTITY, q.global_position)
		for x in filos:
			var p: Vector3 = q.vivo.punta_de(x[2]) - q.global_position
			var ang := atan2(p.x, p.z)
			if int(x[2]) == 0 and int(x[3]) == 0:
				if float(antes[0]) != INF and absf(wrapf(ang - float(antes[0]), -PI, PI)) > 0.02:
					antes[1] = signf(wrapf(ang - float(antes[0]), -PI, PI))
				antes[0] = ang
			var sg: float = antes[1]                              # la rueda va detrás del filo: la cabeza donde está el hacha
			var r := maxf(1.0, Vector2(p.x, p.z).length() + 0.42 * k0)
			(x[0] as MeshInstance3D).transform = Transform3D(Basis(Vector3.UP, ang - sg * 1.30) * Basis.from_scale(Vector3(sg * r, 1.0, r)), Vector3.UP * p.y)
			(x[1] as ShaderMaterial).set_shader_parameter("alfa", (1.0 if x[3] == 0 else 0.8) * smoothstep(0.0, 0.06, f) * (1.0 - smoothstep(0.80, 1.0, f)))
	a.paso.call(a, 0.0, 0.0)
	Son.ef("mt_gira", q.global_position + Vector3.UP, -1.0, 1.0, 0.0)
	for k in 3:
		A.tras(ctx, 0.25 * k, func() -> void:
			var c := q.global_position
			Luz.onda(e, c + Vector3.UP * 0.07, 1.0, 2.65, 0.34, Color(1.0, 0.34, 0.12, 0.85))
			Luz.soltar(e, c + Vector3.UP * 0.85 * k0, {"tex": "trazo", "larga": 6.0, "tapa": 0.3, "n": 20, "vida": 0.36, "color": BRASAS, "tam": [0.05, 0.11], "forma": "anillo", "r": 1.5, "afuera": true, "alza": 0.25, "vel": [3.5, 7.0], "freno": 5.0, "grav": Vector3(0, -5, 0)})
			Leon.polvo(e, c, 2.1, 10, 0.3, 0.6)
			for o in (ctx["lanzador"] as Lanzador).en_circulo(c, 2.5, q):
				var p := Leon._pecho_de(o, 0.5)
				var v: Vector3 = p - c
				v.y = 0.0
				_pega(ctx, p - v.normalized() * 0.25, v.normalized(), 0.15 if k % 2 else -0.15, 0.85)
			A.sacude(q, 0.05, 0.12))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "humo", "tapa": 0.85, "n": 26, "vida": 0.8, "dura": 0.62, "color": Leon.TIERRA, "tam": [0.3, 0.65], "curva": "crece", "forma": "anillo", "r": 1.1, "dir": Vector3.UP, "abre": 22.0, "vel": [0.8, 2.2]})


## Las dos hachas a la vez, de un lado al otro: barre todo lo que tiene delante.
func hachazo_de_lado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	var s := q.global_position
	for k in 2:                                                  # una más alta que la otra
		var c := s + Vector3.UP * (0.72 + 0.38 * k) * k0
		Leon.arco(e, c, d, 1.35, 3.05 - 0.25 * k, 2.25, 0.38 + 0.03 * k, ROJO if k == 0 else FORJA, 0.05 - 0.12 * k, 0.40, false, 1.0, false, 0.30)
		Leon.arco(e, c, d, 1.30, 2.95 - 0.25 * k, 2.15, 0.26, VIVO, 0.05 - 0.12 * k, 0.12, false, 0.9, false, 0.16)
	Luz.soltar(e, s + Vector3.UP * 0.35 + d * 0.9, {"tex": "trazo", "larga": 7.0, "tapa": 0.3, "n": 30, "vida": 0.38, "color": BRASAS, "tam": [0.05, 0.11], "forma": "esfera", "r": 0.5, "dir": d + Vector3.UP * 0.12, "abre": 58.0, "vel": [5.0, 10.5], "freno": 9.0})
	for i in 7:                                                  # el surco que deja en el suelo
		var g := lerpf(-1.0, 1.0, i / 6.0)
		var x := d.rotated(Vector3.UP, g)
		A.tras(ctx, 0.012 * i, func() -> void: Leon.polvo(e, A.suelo(ctx, s + x * 2.1), 0.8, 4, 0.35, 0.5))
	Montana.saltan(e, A.suelo(ctx, s + d * 1.7), "Roca", 7, 3.6, 0.15, d * 0.8, 0.9)
	Luz.destello(e, s + d * 1.4 + Vector3.UP * 0.9 * k0, 2.2, 0.18, Color(1.0, 0.80, 0.52, 0.95))
	Son.ef("mt_tajo", s + d + Vector3.UP, -1.0, 0.9)
	for o in (ctx["lanzador"] as Lanzador)._en_cono(s, d, 3.2, 120.0, q):
		var p := Leon._pecho_de(o, 0.5)
		A.tras(ctx, 0.05, func() -> void: _pega(ctx, p - d * 0.2, d, 0.08, 0.95))
	A.sacude(q, 0.09, 0.18)


## La lanza girando: la suya, la de verdad. Va, se queda aserrando donde pega y le vuelve a la mano.
const VUELVE := 0.72                                             # cuándo la agarra
func hacha_voladora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	var v = q.vivo
	var llega := clampf(float(ctx["t_impacto"]), 0.06, 0.46)
	var regresa := 0.27
	var sale: Vector3 = v.punta_de(0)
	var hasta: Vector3 = ctx["punto"]
	hasta = Vector3(hasta.x, hasta.y + 0.95, hasta.z)
	if ctx["principal"] != null and is_instance_valid(ctx["principal"]):
		hasta = Leon._pecho_de(ctx["principal"], 0.55)
	var a := Kit.animado(e, sale, VUELVE)
	var rueda := Node3D.new()
	a.add_child(rueda)
	var suya: Node3D = v.suelta(["Mandoble"])
	var con := Node3D.new()                                      # viene en las medidas de su hueso: acostada, para que gire sobre su centro como un aspa
	con.transform = v.acostada(0).scaled(Vector3.ONE * k0)
	con.add_child(suya)
	rueda.add_child(con)
	v.esconder("Mandoble", VUELVE - 0.02)
	for k in 2:
		for capa in 2:
			var m := ShaderMaterial.new()
			m.shader = Leon.FILO
			m.set_shader_parameter("color", ROJO if capa == 0 else VIVO)
			m.set_shader_parameter("tapa", 0.75)
			var filo := MeshInstance3D.new()
			filo.mesh = Leon._malla_arco(2.5, 0.42 if capa == 0 else 0.12, 0.06)
			filo.material_override = m
			filo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			filo.rotation.y = PI * k - 1.25
			filo.scale = Vector3.ONE * 0.98 * k0
			rueda.add_child(filo)
	var lado := Vector3(d.z, 0, -d.x)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var x := n.t
		var p: Vector3
		if x < llega:
			var u := x / llega
			p = sale.lerp(hasta, u) - lado * 0.30 * sin(PI * u)
		elif x < VUELVE - regresa:
			p = hasta + d * 0.10 * sin((x - llega) * 40.0)
		else:
			var u := clampf((x - VUELVE + regresa) / regresa, 0.0, 1.0)
			var mano: Vector3 = q.vivo.lugar("ManoI").origin if is_instance_valid(q) and is_instance_valid(q.vivo) else sale
			p = hasta.lerp(mano, u * u * (1.6 - 0.6 * u)) + lado * 0.45 * sin(PI * u)
		n.global_position = p
		rueda.rotation = Vector3(0.12, x * 34.0, 0.06 * sin(x * 11.0))
	a.paso.call(a, 0.0, 0.0)
	Luz.soltar(a, sale, {"tex": "chispa", "tapa": 0.3, "n": 44, "vida": 0.40, "dura": VUELVE - 0.05, "color": BRASAS, "tam": [0.06, 0.15], "forma": "anillo", "r": 0.70 * k0, "hueco": 0.6, "dir": Vector3.UP, "abre": 85.0, "vel": [0.2, 1.2]})
	Luz.soltar(a, sale, {"tex": "llama", "tapa": 0.5, "n": 26, "vida": 0.24, "dura": VUELVE - 0.05, "color": Luz.FUEGO, "tam": [0.22, 0.45], "curva": "llama", "forma": "esfera", "r": 0.3, "vel": [0.0, 0.4]})
	Son.ef("mt_gira", sale, -1.0, 1.15, 0.0)
	A.tras(ctx, llega, func() -> void:
		_pega(ctx, hasta, d, 0.1, 1.1)
		var sierra := VUELVE - regresa - llega
		if sierra > 0.05:
			Luz.soltar(e, hasta, {"tex": "trazo", "larga": 6.0, "tapa": 0.3, "n": 34, "vida": 0.28, "dura": sierra, "color": BRASAS, "tam": [0.05, 0.11], "forma": "esfera", "r": 0.12, "dir": lado + Vector3.UP * 0.4, "abre": 28.0, "vel": [4.0, 8.0], "grav": Vector3(0, -9, 0)}))
	a.al_final = func(_n: Kit.Animado) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo) or not is_instance_valid(e):
			return
		var p: Vector3 = q.vivo.lugar("ManoI").origin
		Luz.destello(e, p, 1.3, 0.16, Color(1.0, 0.84, 0.58, 1.0))
		Leon.chispas(e, p, 9, 4.5, BRASAS)
		Son.ef("mt_hachas", p, -8.0, 0.8)


## Las levanta juntas, se ponen al rojo blanco y bajan como una guillotina.
func ejecutar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	var t := float(ctx["t_impacto"])
	for i in 2:
		_brasero(e, q, i, t + 0.05, 60, 1.35)
	if A.calidad(q) < 2:
		var l := A.sigue(e, q, t, func() -> Vector3: return (q.vivo.punta_de(0) + q.vivo.punta_de(1)) * 0.5)
		Luz.destello(l, l.global_position, 2.6, t, Color(1.0, 0.30, 0.10, 0.8), "suave")
	A.tras(ctx, t, func() -> void:
		var lado := Vector3(d.z, 0, -d.x)
		for sg in [1.0, -1.0]:
			var c: Vector3 = q.global_position + Vector3.UP * 1.02 * k0 + lado * 0.24 * sg * k0
			Leon.arco(e, c, d, 1.45 * k0, 1.78 * k0, 2.7, 0.36, ROJO, 0.0, 0.62, false, 1.0, true, 0.22)
			Leon.arco(e, c, d, 1.42 * k0, 1.70 * k0, 2.6, 0.24, VIVO, 0.0, 0.16, false, 1.0, true, 0.10)
		var p := A.blanco(ctx)
		for x in [-0.22, 0.22]:
			A.corte(e, p + lado * x, d, PI / 2.0 + x * 0.6, 2.3, 0.36, ROJO)
		Luz.destello(e, p, 3.4, 0.24, Color(1.0, 0.86, 0.64, 1.0))
		Luz.destello(e, p, 2.9, 0.40, Color(1.0, 0.14, 0.05, 0.75), "suave")
		Leon.chispas(e, p, 34, 9.5, BRASAS, (d + Vector3.UP * 0.5).normalized(), 75.0)
		var s := A.suelo(ctx, q.global_position + d * 1.35 * k0)
		Leon.grietas(e, s, 2.1, 9, Color(1.0, 0.22, 0.08, 1.0), 1.8, d)
		Leon.piedras(e, s, 9, 4.4, 0.17, d * 0.6)
		_astillas(e, p, 7, 5.0, 0.5, d)
		Leon.polvo(e, s, 1.6, 14, 0.35, 0.7)
		Luz.onda(e, s + Vector3.UP * 0.06, 0.3, 2.3, 0.36, Color(1.0, 0.30, 0.10, 1.0))
		Son.ef("mt_tajo", p, 2.0, 0.82)
		A.sacude(q, 0.20, 0.32)
		if A.calidad(q) < 2:
			Luz.relampago(e, p, Color(1.0, 0.36, 0.14), 3.0, 5.0, 0.30))


# ------------------------------------------------------------------ rama de la rabia

## Tres golpes en el pecho y se le suelta la rabia: le arden los ojos, le sale vapor por las orejas y las brasas le suben por el lomo.
func rabia(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var k0 := A.porte(q)
	for t in [0.35, 0.42, 0.51]:
		A.tras(ctx, t, func() -> void:
			var p: Vector3 = q.vivo.lugar("Torso") * Vector3(0, 0.26, 0.45)
			Luz.aro(e, p, A.frente(q), 0.15, 0.85, 0.26, Color(1.0, 0.28, 0.12, 0.95))
			Leon.chispas(e, p, 7, 3.6, BRASAS))
	A.tras(ctx, 0.64, func() -> void:
		var s := q.global_position
		A.eco(q, ROJO, Color(1.0, 0.62, 0.36), 1.75, 0.62, 0.62)
		A.tras(ctx, 0.12, func() -> void: A.eco(q, FORJA, Color(1.0, 0.70, 0.40), 1.45, 0.50, 0.40))
		for k in 3:
			A.tras(ctx, 0.10 * k, func() -> void:
				Luz.aro(e, A.hocico(q), A.frente(q) + Vector3.UP * 0.25, 0.15, 1.05 + 0.3 * k, 0.36, Color(1.0, 0.26, 0.12, 0.95)))
		Luz.onda(e, s + Vector3.UP * 0.07, 0.4, 3.2, 0.5, Color(1.0, 0.16, 0.06, 1.0))
		Luz.soltar(e, s + Vector3.UP * 0.3, {"tex": "llama", "n": 30, "vida": 0.55, "color": Luz.FURIA, "tam": [0.35, 0.8], "curva": "llama", "forma": "anillo", "r": 0.6, "afuera": true, "alza": 1.3, "vel": [1.6, 3.6], "freno": 2.0})
		Leon.chispas(e, s + Vector3.UP * k0, 30, 7.5, BRASAS)
		Leon.polvo(e, s, 2.0, 14, 0.25, 0.6)
		A.sacude(q, 0.12, 0.3)
		if A.calidad(q) < 2:
			Luz.relampago(e, s + Vector3.UP * 1.3 * k0, Color(1.0, 0.24, 0.10), 3.2, 6.0, 0.45)
		_encendido(e, q, dur - 0.64))


## Lo que le queda mientras le dura la rabia: ojos, vapor y brasas.
static func _encendido(e: Node, q: Node3D, dur: float) -> void:
	var k0 := A.porte(q)
	_ojos(e, q, dur, Color(1.0, 0.20, 0.08, 0.95))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.95 * k0, {"tex": "chispa", "tapa": 0.25, "n": 30, "vida": 1.0, "dura": dur - 0.6, "color": RESCOLDO, "tam": [0.05, 0.13], "forma": "caja", "caja": Vector3(0.45, 0.6, 0.45) * k0, "dir": Vector3.UP, "abre": 16.0, "vel": [0.5, 1.5]})
	if A.calidad(q) >= 3:
		return
	for l in ["D", "I"]:
		var o := A.sigue(e, q, dur + 0.6, func() -> Vector3: return q.vivo.lugar("Oreja" + l).origin + Vector3.UP * 0.10 * k0)
		var sg := 1.0 if l == "D" else -1.0
		var paso: Callable = o.paso
		var ultimo := [-1]
		o.paso = func(n: Kit.Animado, f: float, dt: float) -> void:              # como una tetera: dos bufidos por segundo
			paso.call(n, f, dt)
			var c := int(n.t * 1.7)
			if c > int(ultimo[0]) and n.t < dur - 0.4 and is_instance_valid(q) and is_instance_valid(q.vivo):
				ultimo[0] = c
				var f2 := A.frente(q)
				Luz.soltar(e, n.global_position, {"tex": "humo", "tapa": 0.9, "n": 10, "vida": 0.65, "color": VAPOR, "tam": [0.22, 0.50], "curva": "crece", "forma": "esfera", "r": 0.03, "dir": Vector3(f2.z, 0, -f2.x) * sg + Vector3.UP * 0.8, "abre": 14.0, "vel": [1.4, 2.6], "freno": 3.0})


## Se lanza con las dos hachas arriba y al caer abre un cráter.
func salto_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var t := float(ctx["t_impacto"])
	var k0 := A.porte(q)
	Leon.polvo(e, q.global_position, 1.3, 14, 0.35, 0.6)
	Leon.grietas(e, q.global_position, 0.9, 6, Color(1.0, 0.3, 0.1, 0.8), 1.0)
	for i in 2:
		_brasero(e, q, i, t + 0.05, 46, 1.1)
	Luz.soltar(q, q.global_position + Vector3.UP * 0.8 * k0, {"tex": "trazo", "larga": 8.0, "tapa": 0.3, "n": 30, "vida": 0.30, "dura": t, "color": BRASAS, "tam": [0.05, 0.11], "forma": "esfera", "r": 0.5 * k0, "dir": Vector3.UP - (ctx["dir"] as Vector3) * 0.6, "abre": 16.0, "vel": [0.6, 2.0]})
	A.tras(ctx, t, func() -> void:
		var p := A.suelo(ctx, q.global_position + A.frente(q) * 0.75 * k0)
		var L := []
		for i in 10:
			var a := TAU * i / 10.0 + randf_range(-0.12, 0.12)
			var x := Vector3(sin(a), 0, cos(a))
			L.append([x * randf_range(1.05, 1.35), x, randf_range(0.40, 0.70), 0.03])
		Leon.cunas(e, p, L, 1.15)
		Leon.grietas(e, p, 2.3, 10, Color(1.0, 0.30, 0.08, 1.0), 1.9)
		Leon.piedras(e, p, 14, 5.2, 0.19)
		Leon.polvo(e, p, 2.4, 22, 0.4, 0.95)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 2.8, 0.40, Color(1.0, 0.36, 0.12, 1.0))
		Luz.destello(e, p + Vector3.UP * 0.4, 3.0, 0.22, Color(1.0, 0.84, 0.58, 1.0))
		Luz.soltar(e, p + Vector3.UP * 0.2, {"tex": "llama", "n": 22, "vida": 0.5, "color": Luz.FURIA, "tam": [0.3, 0.7], "curva": "llama", "forma": "anillo", "r": 0.5, "afuera": true, "alza": 1.1, "vel": [1.8, 3.8], "freno": 2.5})
		Leon.chispas(e, p + Vector3.UP * 0.2, 26, 8.0, BRASAS)
		_astillas(e, p, 5, 4.6, 0.42)
		Son.ef("mt_cae_cumbre", p, -4.0, 1.12)
		A.sacude(q, 0.20, 0.34)
		if A.calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.6, Color(1.0, 0.40, 0.14), 3.0, 5.0, 0.3))


## Con el casco por delante: los cuernos salen hechos luz y lo dejan viendo estrellas.
func cabezazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := A.porte(q)
	var m := A.de_luz(FORJA, Color(1.0, 0.92, 0.70), 0.95, 0.75)
	m.set_shader_parameter("realce", 1.25)
	var de: Vector3 = (q.vivo.lugar("Cabeza").origin as Vector3) + d * 0.35 * k0 + Vector3.UP * 0.05
	var a := Kit.animado(e, de, 0.44)
	var mi := A.pieza("Cuernos", m)
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var va := 1.0 - pow(1.0 - f, 3.0)
		n.global_position = de + d * 0.42 * va - Vector3.UP * 0.18 * va
		mi.basis = A.hacia(d, 0.25) * Basis.from_scale(Vector3.ONE * lerpf(0.62, 1.08, va) * k0)
		m.set_shader_parameter("abre", smoothstep(0.35, 1.0, f))
	a.paso.call(a, 0.0, 0.0)
	var p := A.blanco(ctx, 0.72)
	Luz.destello(e, p, 2.5, 0.20, Color(1.0, 0.90, 0.66, 1.0))
	Luz.aro(e, p, d, 0.2, 1.55, 0.32, Color(1.0, 0.50, 0.18, 1.0))
	A.tras(ctx, 0.06, func() -> void: Luz.aro(e, p + d * 0.5, d, 0.2, 1.1, 0.28, Color(1.0, 0.34, 0.12, 0.85)))
	Leon.chispas(e, p, 20, 7.0, BRASAS, d, 60.0)
	Leon.polvo(e, q.global_position + d * 0.7, 1.1, 8, 0.3, 0.5)
	Son.ef("mt_puerta", p, -2.0, 1.15)
	A.sacude(q, 0.12, 0.2)
	var o = ctx["principal"]
	if o != null and is_instance_valid(o) and (o as Node3D).global_position.distance_to(q.global_position) < 3.4:
		Montana._mareo(o, 1.3)


## Pisa con toda su alma: su pata queda marcada al rojo, y de ahí se abre un anillo de fuego.
func pisoton_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var c := A.suelo(ctx, q.global_position + A.frente(q) * 0.45 * k0)
	_huella(e, c, A.frente(q), 1.35 * k0, 2.6)
	Leon.grietas(e, c, 2.3, 9, Color(1.0, 0.42, 0.10, 1.0), 1.9)
	Paladin._corona(e, c, 0.75, 1.15, 0.60, 0.0, Color(1.0, 0.36, 0.08), 1.0, 0.1)
	for k in 3:                                                  # tres olas de fuego que se abren hasta los tres bloques
		A.tras(ctx, 0.07 * k, func() -> void:
			Luz.soltar(e, c + Vector3.UP * 0.15, {"tex": "llama", "n": 44, "vida": 0.46, "color": Luz.FUEGO, "tam": [0.45, 0.95], "curva": "llama", "forma": "anillo", "r": 0.6 + 0.55 * k, "afuera": true, "alza": 0.28, "vel": [4.2, 5.4], "freno": 4.2}))
	Paladin._corona(e, c, 2.75, 0.95, 0.55, 0.17, Color(1.0, 0.34, 0.07), 0.95, 0.1)
	Luz.onda(e, c + Vector3.UP * 0.06, 0.3, 3.25, 0.40, Color(1.0, 0.48, 0.14, 1.0))
	Leon.chispas(e, c + Vector3.UP * 0.2, 32, 8.5, BRASAS)
	Leon.piedras(e, c, 12, 4.6, 0.17)
	Leon.polvo(e, c, 2.7, 20, 0.35, 0.8)
	Luz.soltar(e, c + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.7, "n": 14, "vida": 1.3, "dura": 0.7, "color": Luz.HUMO, "tam": [0.4, 0.9], "curva": "crece", "forma": "anillo", "r": 1.6, "dir": Vector3.UP, "abre": 18.0, "vel": [0.5, 1.2]})
	Son.ef("mt_pisoton", c, 1.0, 0.92)
	Son.ef("mt_llama", c, -3.0)
	A.sacude(q, 0.18, 0.32)
	if A.calidad(q) < 2:
		Luz.relampago(e, c + Vector3.UP * 0.7, Color(1.0, 0.46, 0.14), 3.4, 6.0, 0.45)


## La marca de su pata en el suelo, ardiendo: se enfría y se borra.
static func _huella(e: Node, c: Vector3, d: Vector3, tam: float, dur: float) -> void:
	var m := A.de_luz(Color(1.0, 0.34, 0.08), Color(1.0, 0.80, 0.42), 1.0, 1.0)
	m.set_shader_parameter("cuerpo", 1.0)
	var a := Kit.animado(e, c + Vector3.UP * 0.02, dur)
	var mi := A.pieza("Pata", m)
	mi.basis = A.hacia(d) * Basis.from_scale(Vector3.ONE * tam)
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		m.set_shader_parameter("tinte", Color(1.0, 0.62, 0.24).lerp(Color(0.55, 0.05, 0.02), smoothstep(0.0, 0.75, f)))
		m.set_shader_parameter("alfa", 1.0 - smoothstep(0.62, 1.0, f))
	a.paso.call(a, 0.0, 0.0)


## Choca las hachas cada vez más rápido hasta que prenden: diez segundos con fuego en las manos, y por donde pisa quedan las patas marcadas.
func frenesi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var k0 := A.porte(q)
	var T := [0.30, 0.52, 0.70, 0.85, 0.98]
	for k in T.size():
		A.tras(ctx, T[k], func() -> void:
			var p: Vector3 = (q.vivo.punta_de(0) + q.vivo.punta_de(1)) * 0.5
			Luz.destello(e, p, 1.2 + 0.35 * k, 0.15, Color(1.0, 0.88, 0.62, 1.0))
			Leon.chispas(e, p, 9 + 5 * k, 5.0 + 0.8 * k, BRASAS)
			Luz.aro(e, p, A.frente(q), 0.12, 0.7 + 0.18 * k, 0.24, Color(1.0, 0.36, 0.14, 0.9)))
	A.tras(ctx, 1.12, func() -> void:
		var s := q.global_position
		A.eco(q, ROJO, Color(1.0, 0.70, 0.40), 1.95, 0.75, 0.66)
		A.tras(ctx, 0.16, func() -> void: A.eco(q, Color(1.0, 0.30, 0.08), Color(1.0, 0.70, 0.40), 1.6, 0.6, 0.45))
		Luz.onda(e, s + Vector3.UP * 0.07, 0.4, 3.7, 0.55, Color(1.0, 0.20, 0.07, 1.0))
		Paladin._corona(e, s, 0.95 * k0, 1.7, 0.7, 0.0, Color(1.0, 0.24, 0.06), 1.0, 0.2)
		Luz.soltar(e, s + Vector3.UP * 0.25, {"tex": "llama", "n": 38, "vida": 0.62, "color": Luz.FUEGO, "tam": [0.4, 0.9], "curva": "llama", "forma": "anillo", "r": 0.6, "afuera": true, "alza": 1.4, "vel": [1.8, 4.0], "freno": 2.0})
		Leon.chispas(e, s + Vector3.UP * k0, 34, 8.0, BRASAS)
		A.sacude(q, 0.14, 0.32)
		if A.calidad(q) < 2:
			Luz.relampago(e, s + Vector3.UP * 1.2 * k0, Color(1.0, 0.30, 0.10), 3.6, 6.5, 0.5)
		var queda := dur - 1.12
		for i in 2:
			_brasero(e, q, i, queda - 0.3, 26, 0.95)
		_ojos(e, q, queda, Color(1.0, 0.36, 0.10, 0.95))
		var a := Kit.animado(q, s, queda)                       # el corazón: dos latidos y pausa, y las huellas
		var visto := [q.global_position, 0.0, 1.0]
		a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
			var u := fmod(n.t, 0.80)
			if int(n.t / 0.80) >= int(visto[1]):
				visto[1] = float(int(n.t / 0.80) + 1)
				Luz.aro(q, q.global_position + Vector3.UP * 0.95 * k0, Vector3.UP, 0.45 * k0, 1.05 * k0, 0.34, Color(1.0, 0.16, 0.06, 0.75))
				A.tras(ctx, 0.17, func() -> void: Luz.aro(q, q.global_position + Vector3.UP * 0.95 * k0, Vector3.UP, 0.45 * k0, 0.90 * k0, 0.30, Color(1.0, 0.16, 0.06, 0.55)))
			var va: Vector3 = q.global_position - (visto[0] as Vector3)
			va.y = 0.0
			if u >= 0.0 and va.length() > 0.62:
				visto[0] = q.global_position
				visto[2] = -float(visto[2])
				var fr := va.normalized()
				_huella(e, A.suelo(ctx, q.global_position - fr * 0.1 + Vector3(fr.z, 0, -fr.x) * 0.20 * float(visto[2]) * k0), fr, 0.50 * k0, 1.8))


# ------------------------------------------------------------------ rama del aguante

## Gruñe bajito y les muestra los dientes: a cada enemigo se le cierran encima unas fauces de sombra.
func grunido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var oscuro := Color(0.62, 0.10, 0.22)
	for k in 5:
		A.tras(ctx, 0.12 + 0.13 * k, func() -> void:
			var p := A.hocico(q)
			Luz.aro(e, p + A.frente(q) * 0.15, A.frente(q) - Vector3.UP * 0.25, 0.10, 0.75 + 0.14 * k, 0.42, Color(oscuro, 0.95))
			Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.006 * k), 0.4, 4.2, 0.75, Color(oscuro, 0.75)))
	Luz.soltar(e, q.global_position + Vector3.UP * 0.15, {"tex": "humo", "tapa": 0.8, "n": 30, "vida": 1.2, "dura": 0.6, "color": [[0.0, Color(0.30, 0.04, 0.10, 0.0)], [0.2, Color(0.30, 0.04, 0.10, 0.50)], [1.0, Color(0.16, 0.03, 0.08, 0.0)]], "tam": [0.45, 0.95], "curva": "crece", "forma": "anillo", "r": 0.7, "afuera": true, "vel": [2.4, 4.2], "freno": 2.2})
	A.tras(ctx, 0.45, func() -> void:
		for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 4.0, q):
			_fauces(e, o, float(ctx["mec"].get("estado", {}).get("s", 5.0))))


## Las fauces que le muerden el ánimo: se cierran de golpe, y le queda encima un dejo oscuro mientras esté débil.
static func _fauces(e: Node, o: Node3D, dur: float) -> void:
	var p := Leon._pecho_de(o, 0.55)
	var m := A.de_luz(Color(1.0, 0.20, 0.22), Color(1.0, 0.86, 0.78), 1.0, 0.40)
	m.set_shader_parameter("cuerpo", 0.92)
	var a := Kit.animado(e, p, 0.62)
	var mi := A.pieza("Colmillos", m)
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var cam := n.get_viewport().get_camera_3d()
		if is_instance_valid(o):
			n.global_position = Leon._pecho_de(o, 0.55)
		var v := (cam.global_position - n.global_position) if cam != null else Vector3.BACK
		var cierra := 1.0 - pow(1.0 - clampf(f / 0.26, 0.0, 1.0), 2.0)
		mi.global_transform = Transform3D(A.hacia(Vector3(v.x, 0, v.z)) * Basis.from_scale(Vector3(1.9, lerpf(3.0, 1.30, cierra), 1.9)), n.global_position + Vector3(v.x, 0, v.z).normalized() * 0.55)
		m.set_shader_parameter("abre", smoothstep(0.45, 1.0, f))
	a.paso.call(a, 0.0, 0.0)
	var t := (e as Node).get_tree().create_timer(0.16)
	t.timeout.connect(func() -> void:
		if is_instance_valid(e) and is_instance_valid(o):
			Luz.destello(e, p, 1.6, 0.18, Color(1.0, 0.50, 0.44, 0.9))
			Son.ef("mt_toc", p, -12.0, 1.7))
	Luz.soltar(o, o.global_position + Vector3.UP * 0.2, {"tex": "humo", "tapa": 0.75, "n": 9, "vida": 0.9, "dura": dur - 1.0, "color": [[0.0, Color(0.55, 0.06, 0.16, 0.0)], [0.3, Color(0.45, 0.05, 0.14, 0.40)], [1.0, Color(0.2, 0.02, 0.08, 0.0)]], "tam": [0.25, 0.5], "curva": "crece", "forma": "anillo", "r": 0.4, "dir": Vector3.DOWN, "abre": 30.0, "vel": [0.05, 0.2]})


## Se traga todo el aire de alrededor, y lo bota con la sangre nueva.
func segundo_aire(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	var m := A.de_luz(Color(0.78, 0.92, 1.0), Color.WHITE, 0.75, 1.0)
	m.set_shader_parameter("cuerpo", 0.35)
	var v := []
	for i in 34:
		var g := randf() * TAU
		v.append([Vector3(cos(g), randf_range(-0.55, 0.75), sin(g)).normalized() * randf_range(1.5, 2.4), randf_range(0.02, 0.62), randf_range(0.7, 1.3)])
	A.muchas(q, q.global_position, "Gota", 34, 1.0, func(i: int, t: float) -> Transform3D:      # el viento que entra por el hocico
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return Montana.NADA
		var u := (t - float(v[i][1])) / 0.30
		if u <= 0.0 or u >= 1.0:
			return Montana.NADA
		var boca := A.hocico(q) - q.global_position
		var de: Vector3 = v[i][0]
		var y := -de.normalized()
		var x := y.cross(Vector3.UP).normalized()
		var s: float = float(v[i][2]) * sin(PI * u)
		return Transform3D(Basis(x, y, x.cross(y)) * Basis.from_scale(Vector3(0.45 * s, 3.4 * s + 0.01, 0.45 * s)), boca + de * pow(1.0 - u, 1.5)), m)
	Luz.soltar(q, q.global_position + Vector3.UP * k0, {"tex": "chispa", "tapa": 0.25, "n": 18, "vida": 0.45, "dura": 0.6, "color": [[0.0, Color(0.9, 0.97, 1.0, 0.0)], [0.4, Color(0.9, 0.97, 1.0, 0.9)], [1.0, Color(0.7, 0.9, 1.0, 0.0)]], "tam": [0.05, 0.12], "forma": "bola", "r": 1.1, "vel": [0.0, 0.1]})
	A.tras(ctx, 0.93, func() -> void:
		var s := q.global_position
		var f := A.frente(q)
		var p: Vector3 = q.vivo.lugar("Torso") * Vector3(0, 0.26, 0.35)
		A.eco(q, Color(0.42, 1.0, 0.36), Color(0.92, 1.0, 0.72), 1.35, 0.55, 0.50)
		Luz.destello(e, p, 2.4, 0.42, Color(0.56, 1.0, 0.40, 0.85), "suave")
		Luz.destello(e, p, 1.9, 0.28, Color(0.92, 1.0, 0.76, 1.0))
		Luz.onda(e, s + Vector3.UP * 0.06, 0.3, 2.1, 0.55, Color(0.52, 1.0, 0.40, 0.95))
		Luz.soltar(e, A.hocico(q), {"tex": "humo", "tapa": 0.85, "n": 16, "vida": 0.7, "dura": 0.16, "color": [[0.0, Color(1, 1, 1, 0.0)], [0.12, Color(0.94, 0.99, 1.0, 0.72)], [1.0, Color(1, 1, 1, 0.0)]], "tam": [0.2, 0.55], "curva": "crece", "forma": "esfera", "r": 0.06, "dir": f - Vector3.UP * 0.12, "abre": 15.0, "vel": [2.6, 4.6], "freno": 4.0})
		Luz.soltar(q, s + Vector3.UP * 0.3, {"tex": "destello", "tapa": 0.25, "n": 34, "vida": 0.95, "dura": 0.5, "color": A.SAVIA, "tam": [0.09, 0.22], "forma": "anillo", "r": 0.65 * k0, "dir": Vector3.UP, "abre": 12.0, "vel": [1.0, 2.4]})
		if A.calidad(q) < 2:
			Luz.relampago(e, p, Color(0.55, 1.0, 0.40), 2.2, 4.0, 0.5))


## Choca las hachas y les grita en la cara: a cada enemigo le queda el «!» encima.
func rugido_de_reto(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := A.porte(q)
	A.tras(ctx, 0.20, func() -> void:
		var p: Vector3 = (q.vivo.punta_de(0) + q.vivo.punta_de(1)) * 0.5
		Luz.destello(e, p, 2.4, 0.20, Color(1.0, 0.90, 0.66, 1.0))
		Leon.chispas(e, p, 26, 7.5, BRASAS)
		Luz.aro(e, p, A.frente(q), 0.2, 1.4, 0.30, Color(1.0, 0.44, 0.16, 1.0)))
	A.tras(ctx, 0.40, func() -> void:
		var s := q.global_position
		A.eco(q, ROJO, Color(1.0, 0.66, 0.42), 1.6, 0.55, 0.55)
		for k in 4:
			A.tras(ctx, 0.11 * k, func() -> void:
				var b := A.hocico(q)
				Luz.aro(e, b + A.frente(q) * 0.2, A.frente(q), 0.15, 1.05 + 0.22 * k, 0.36, Color(1.0, 0.20, 0.08, 1.0))
				Luz.onda(e, s + Vector3.UP * (0.07 + 0.008 * k), 0.4, 4.25 - 0.45 * k, 0.60, Color(1.0, 0.14 + 0.08 * k, 0.06, 1.0)))
		Luz.soltar(e, s + Vector3.UP * k0, {"tex": "llama", "n": 18, "vida": 0.45, "color": Luz.FURIA, "tam": [0.25, 0.5], "curva": "llama", "forma": "esfera", "r": 0.35, "afuera": true, "alza": 0.5, "vel": [1.6, 3.2], "freno": 2.0})
		Leon.polvo(e, s, 2.4, 14, 0.2, 0.5)
		A.sacude(q, 0.10, 0.3)
		for o in (ctx["lanzador"] as Lanzador).en_circulo(s, 4.0, q):
			Leon._admira(o))


## Se golpea el fierro del pecho y las trancas de la puerta le saltan encima, al rojo: lo rodean remachadas mientras aguanta, y con cada latido se cura.
func aguante_de_hierro(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var k0 := A.porte(q)
	var n := 8
	var m := _hierro()
	var a := Kit.animado(q, q.global_position, dur)
	var L := []
	for i in n:
		var mi := A.pieza("Placa", m)
		a.add_child(mi)
		L.append(mi)
	var sonado := [0]
	var latio := [0]
	a.paso = func(nodo: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q):
			return
		var t := nodo.t
		var fr := A.frente(q)
		var g0 := atan2(fr.x, fr.z)
		nodo.global_position = q.global_position
		var frio := smoothstep(0.45, 1.9, t)
		m.set_shader_parameter("brillo_extra", lerpf(0.0, 0.25 * exp(-fmod(t, 1.0) * 5.0), frio))
		m.set_shader_parameter("calor", 1.0 - frio)
		var va := smoothstep(dur - 0.35, dur - 0.02, t)
		for i in n:
			var s := t - 0.22 - 0.036 * i
			var ang := g0 + TAU * (i + 0.5) / n + 0.16 * t
			var pega := 1.0 - pow(1.0 - clampf(s / 0.15, 0.0, 1.0), 2.0)
			var r := lerpf(2.1, (0.80 if i % 2 else 0.74) * k0, pega) + 0.10 * exp(-maxf(0.0, s - 0.15) * 9.0) * sin(maxf(0.0, s - 0.15) * 46.0) + 1.1 * va
			var x := Vector3(sin(ang), 0, cos(ang))
			var alto := (0.80 if i % 2 else 0.46) * k0 + 0.03 * sin(t * 2.4 + i) - 0.8 * va * va
			(L[i] as MeshInstance3D).global_transform = Transform3D(A.hacia(x, 0.10 if i % 2 else -0.10) * Basis.from_scale(Vector3.ONE * 1.02 * k0 * maxf(0.001, clampf(s / 0.06, 0.0, 1.0) * (1.0 - va))), q.global_position + x * r + Vector3.UP * alto)
			if s > 0.15 and i >= int(sonado[0]):
				sonado[0] = i + 1
				var p := q.global_position + x * 0.9 * k0 + Vector3.UP * alto
				Leon.chispas(e, p, 8, 4.5, BRASAS, x, 80.0)
				Luz.destello(e, p, 0.9, 0.14, Color(1.0, 0.84, 0.56, 1.0))
				Son.ef("mt_yunque", p, -5.0, 0.92 + 0.05 * i)
		if int(t) > int(latio[0]) and t < dur - 0.5:
			latio[0] = int(t)
			Luz.soltar(q, q.global_position + Vector3.UP * 0.4, {"tex": "destello", "tapa": 0.25, "n": 9, "vida": 0.85, "color": A.SAVIA, "tam": [0.09, 0.19], "forma": "anillo", "r": 0.6 * k0, "dir": Vector3.UP, "abre": 12.0, "vel": [0.9, 1.9]})
			Luz.onda(q, q.global_position + Vector3.UP * 0.06, 1.5, 0.5, 0.45, Color(1.0, 0.52, 0.20, 0.7))
	a.paso.call(a, 0.0, 0.0)
	A.tras(ctx, 0.215, func() -> void:
		var p: Vector3 = q.vivo.lugar("Torso") * Vector3(0, 0.26, 0.45)
		Luz.destello(e, p, 2.2, 0.20, Color(1.0, 0.88, 0.62, 1.0))
		Leon.chispas(e, p, 20, 6.0, BRASAS)
		Luz.aro(e, p, A.frente(q), 0.2, 1.3, 0.30, Color(1.0, 0.50, 0.20, 1.0))
		Luz.onda(e, q.global_position + Vector3.UP * 0.06, 0.4, 2.0, 0.4, Color(1.0, 0.50, 0.18, 0.95)))


## El fierro de sus placas: el mismo material de su armadura, que puede ponerse al rojo.
static func _hierro() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = Leon.PERSONAJE
	m.set_shader_parameter("calor", 1.0)
	return m


## Dos pisotones y las trancas de la puerta le dan vueltas como los aros de un barril: nadie lo bota, y tiembla el suelo donde pisa.
func imparable(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var k0 := A.porte(q)
	for k in 2:
		A.tras(ctx, [0.235, 0.51][k], func() -> void:
			var f := A.frente(q)
			var p := A.suelo(ctx, q.global_position + Vector3(f.z, 0, -f.x) * (0.26 if k == 0 else -0.26) * k0 + f * 0.15)
			Leon.grietas(e, p, 1.5 + 0.5 * k, 8, Color(1.0, 0.44, 0.14, 1.0), 1.5)
			Leon.piedras(e, p, 6 + 5 * k, 3.8, 0.14)
			Leon.polvo(e, p, 1.6 + 0.6 * k, 12, 0.35, 0.65)
			Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.9 + 0.8 * k, 0.36, Color(1.0, 0.52, 0.20, 1.0))
			Son.ef("mt_pisoton", p, -1.0 + k, 0.95)
			A.sacude(q, 0.09 + 0.07 * k, 0.22))
	var m := _hierro()
	var a := Kit.animado(q, q.global_position, dur)
	var L := []
	for i in 8:
		var mi := A.pieza("Tranca", m)
		a.add_child(mi)
		L.append(mi)
	var visto := [q.global_position, false]
	a.paso = func(nodo: Kit.Animado, _f: float, _dt: float) -> void:
		if not is_instance_valid(q):
			return
		var t := nodo.t
		nodo.global_position = q.global_position
		m.set_shader_parameter("calor", 1.0 - 0.80 * smoothstep(0.9, 2.4, t))
		var va := smoothstep(dur - 0.35, dur - 0.02, t)
		for i in 8:
			var piso := i / 4
			var s := t - 0.52 - 0.03 * (i % 4) - 0.10 * piso
			var sube := 1.0 - pow(1.0 - clampf(s / 0.20, 0.0, 1.0), 3.0)
			var sg := 1.0 if piso == 0 else -1.0
			var ang := TAU * (i % 4) / 4.0 + sg * (t * 2.6 + 7.0 * (1.0 - sube)) + piso * 0.6
			var x := Vector3(sin(ang), 0, cos(ang))
			var r := (0.92 + 0.10 * piso) * k0 + 0.9 * va
			var alto := lerpf(-0.3, 0.42 + 0.48 * piso, sube) * k0 + 0.03 * sin(t * 3.1 + i)
			(L[i] as MeshInstance3D).global_transform = Transform3D(A.hacia(x, 0.0, 0.10 * sg) * Basis.from_scale(Vector3(0.92, 1.0, 1.0) * k0 * maxf(0.001, sube * (1.0 - va))), q.global_position + x * r + Vector3.UP * alto)
		if t > 0.75 and not bool(visto[1]):
			visto[1] = true
			Luz.destello(e, q.global_position + Vector3.UP * k0, 2.6, 0.22, Color(1.0, 0.86, 0.60, 1.0))
			Leon.chispas(e, q.global_position + Vector3.UP * 0.8 * k0, 24, 6.0, BRASAS)
			Luz.aro(e, q.global_position + Vector3.UP * 0.8 * k0, Vector3.UP, 0.5, 1.9, 0.36, Color(1.0, 0.50, 0.18, 1.0))
			Son.ef("mt_yunque", q.global_position + Vector3.UP, -1.0, 0.8)
		var va2: Vector3 = q.global_position - (visto[0] as Vector3)
		va2.y = 0.0
		if va2.length() > 0.95 and t > 0.8:                      # cada pisada
			visto[0] = q.global_position
			var p := A.suelo(ctx, q.global_position)
			Luz.onda(e, p + Vector3.UP * 0.05, 0.2, 1.35, 0.32, Color(1.0, 0.56, 0.24, 0.75))
			Leon.polvo(e, p, 1.0, 6, 0.3, 0.45)
			Leon.grietas(e, p, 0.75, 5, Color(1.0, 0.5, 0.2, 0.7), 0.8)
	a.paso.call(a, 0.0, 0.0)
	Luz.soltar(q, q.global_position + Vector3.UP * 0.8 * k0, {"tex": "chispa", "tapa": 0.25, "n": 20, "vida": 0.6, "dura": dur - 0.8, "color": BRASAS, "tam": [0.05, 0.11], "forma": "anillo", "r": 1.0 * k0, "dir": Vector3.UP, "abre": 80.0, "vel": [0.2, 0.9], "grav": Vector3(0, -2.0, 0)})
