extends RefCounted
## El Labrador macho con esqueleto (juego3d/jugador/personaje_vivo.gd), de Brujo: sus quince maleficios, los estados que pone, lo que salta cuando pega y lo que tira con el báculo. Las
## reglas son las de habilidades.json; lo que se ve es de él. Siempre tiene hambre: una noche mordió la luna creyendo que era queso, y de ahí le viene todo. El orbe es un eructo de noche,
## el vacío es su plato, la plaga es la olla de la abuela, y a la manada la llama con la campana de la cena.
## Las piezas (arte3d/vivos/perro_labrador/efectos_luna.glb) las hace herramientas/labrador_luna_efectos.py. De Chamán y de Rastreador: recetas_labrador_luna_clases.gd.
## Las llama Recetas.dibujar. La hembra sigue con recetas_labrador_brujo.gd.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")      # el polvo, las grietas y las cuentas de siempre
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")      # solo cuentas: anima, _brota, _de_cara, luz_de
const HU := preload("res://juego3d/habilidades/recetas_husky.gd")       # solo materiales: humo, espectro
const PIEZAS := "res://arte3d/vivos/perro_labrador/efectos_luna.glb"
const RAZA := "perro_labrador"
const BRUJO := ["orbe_sombrio", "garras_del_abismo", "rayo_oscuro", "vacio", "eclipse", "maldicion_de_pulgas", "mirada_de_piedra", "mal_de_ojo", "plaga", "maldicion_ancestral",
	"hueso_fantasma", "sello_de_piedra", "espiritu_guardian", "aullido_fantasma", "manada_espectral"]

const LUNA := Color(0.86, 1.0, 0.66)
const MORADO := Color(0.69, 0.42, 1.0)
const NOCHE := Color(0.13, 0.08, 0.26)
const FANTASMA := Color(0.52, 0.86, 1.0)
const CALDO := Color(0.56, 0.95, 0.36)
const ROJA := Color(1.0, 0.42, 0.34)
const TAN := Color(1.0, 0.80, 0.48)
const BRILLOS := [[0.0, Color(0.95, 1.0, 0.80, 0.0)], [0.2, Color(0.88, 1.0, 0.66, 0.95)], [0.6, Color(0.74, 0.56, 1.0, 0.8)], [1.0, Color(0.50, 0.25, 0.95, 0.0)]]
const SOMBRA := [[0.0, Color(0.14, 0.08, 0.28, 0.0)], [0.15, Color(0.14, 0.08, 0.28, 0.80)], [1.0, Color(0.34, 0.22, 0.60, 0.0)]]
const VAPOR := [[0.0, Color(0.60, 0.92, 0.36, 0.0)], [0.2, Color(0.56, 0.90, 0.34, 0.55)], [1.0, Color(0.30, 0.58, 0.24, 0.0)]]

static var _mallas := {}


static func es_el(quien) -> bool:                                          # él, de cualquiera de sus tres clases
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza) == RAZA


static func tiene(id: String, quien) -> bool:
	return id.begins_with("labrador__") and id.get_slice("__", 1) in BRUJO and es_el(quien)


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


static func pieza(nombre: String, mat: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = malla(nombre)
	mi.material_override = mat if mat != null else de_siempre(nombre)
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Con qué se pinta cada pieza si nadie pide otra cosa: las bocanadas, de humo; lo demás, del mismo material que él.
static func de_siempre(nombre: String) -> Material:
	if nombre == "NubeV":
		return HU.humo(0.82, Color(0.66, 1.0, 0.40, 0.50), 0.66)
	return HU.humo() if nombre.begins_with("Nube") else RG.mate()


static func fantasma(cuerpo := 0.62) -> ShaderMaterial:                     # los cachorros, los huesos: se dejan ver a través
	var m := HU.espectro(FANTASMA, Color(0.86, 1.0, 0.90), 0.0, cuerpo)
	m.set_shader_parameter("realce", 0.52)                                # más claro, de día se le pierden las caras y queda una mancha celeste
	return m


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borran a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable, mat: Material = null) -> Kit.Animado:
	var a := RG.anima(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat if mat != null else de_siempre(nombre)
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-11, -3, -11), Vector3(22, 15, 22))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


# ------------------------------------------------------------------ cuentas

static func _nada() -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)


static func _esc(k: float) -> Basis:
	return Basis.from_scale(Vector3.ONE * maxf(0.001, k))


static func _giro(d: Vector3) -> Basis:                                     # mirando hacia d, sin inclinarse
	return Basis(Vector3.UP, atan2(d.x, d.z))


static func _hacia(d: Vector3) -> Basis:                                    # el +Z de la pieza apunta a d
	var x := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.97 else Vector3.RIGHT
	return Basis(x, d.cross(x), d)


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	HU._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return HU._suelo(ctx, p)


static func _pecho(ctx: Dictionary, lejos: float) -> Vector3:
	return HU._pecho(ctx, lejos)


static func _alto(o: Node3D) -> float:
	return HU._alto(o)


static func _boca(q: Node3D) -> Vector3:                                    # el hocico, esté donde esté la cabeza
	return q.vivo.lugar("Cabeza") * Vector3(0, -0.07, 0.43) if is_instance_valid(q.vivo) else Leon._pecho_de(q, 0.9)


static func _luna(q: Node3D) -> Vector3:                                    # la luna de su báculo
	return q.vivo.punta_arma() if is_instance_valid(q.vivo) and q.vivo.con_arma else _mano(q)


static func _mano(q: Node3D) -> Vector3:                                    # la izquierda, la libre
	return q.vivo.palma("D") if is_instance_valid(q.vivo) else Leon._pecho_de(q)


static func _entra(t: float, dur: float, sale := 0.22, seva := 0.25) -> float:
	return maxf(0.001, smoothstep(0.0, sale, t) * (1.0 - smoothstep(dur - seva, dur, t)))


# ------------------------------------------------------------------ lo que suelta

## Pedazos que saltan, rebotan una vez y se achican: migas de luna, terrones, galletas.
static func pedazos(padre: Node, centro: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, nombre := "Miga", dur := 1.0) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.22, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.6, 1.2), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 14.0), tam * randf_range(0.45, 1.0)])
	muchas(padre, centro, nombre + (str(randi() % 3) if nombre in ["Miga", "Terron"] else ""), n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var cae := 2.0 * v0.y / 14.0
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.45)
		p.y = v0.y * t - 7.0 * t * t if t < cae else maxf(0.0, v0.y * 0.30 * (t - cae) - 7.0 * (t - cae) * (t - cae))
		var e: float = float(q[4]) * (1.0 - smoothstep(0.70, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * _esc(e), p + Vector3.UP * e * 0.3))


## Bocanadas facetadas que crecen, se apartan y se achican: "Nube" (blanca), "NubeV" (caldo), "NubeN" (noche).
static func bocanadas(padre: Node, p: Vector3, nombre: String, n: int, r: float, dur: float, tam: float, sube := 0.5) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.5
		v.append([Vector3(cos(a), 0, sin(a)) * r * randf_range(0.25, 1.0), sube * randf_range(0.4, 1.3), randf() * TAU, tam * randf_range(0.65, 1.2), randf() * 0.18])
	muchas(padre, p, nombre, n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var u := clampf((t - float(q[4]) * dur) / (dur * 0.80), 0.0, 1.0)
		var k := (1.0 - pow(1.0 - minf(1.0, u * 3.4), 3.0)) * (1.0 - smoothstep(0.45, 1.0, u))
		return Transform3D(Basis(Vector3.UP, float(q[2]) + t * 0.6) * _esc(k * float(q[3])), (q[0] as Vector3) * (0.35 + 0.65 * (1.0 - pow(1.0 - u, 2.0))) + Vector3.UP * (0.18 + float(q[1]) * u)))


## Pedacitos de noche con ojos que salen arrancando para todos lados.
static func sombritas(padre: Node, p: Vector3, n: int, r: float, sube := 0.6, dur := 1.0, tam := 0.34) -> void:
	for m in 2:
		muchas(padre, p, "Sombra%d" % m, (n + 1 - m) / 2, dur, func(i: int, t: float) -> Transform3D:
			var g := TAU * (i * 2 + m) / n + 0.3
			var u := t / dur
			var s := 1.0 - pow(1.0 - u, 2.2)
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, 0.5 * sin(t * 16.0 + i)) * _esc(tam * _entra(t, dur, 0.12, dur * 0.4)), Vector3(cos(g), 0, sin(g)) * r * s + Vector3.UP * (sube * sin(PI * minf(1.0, u * 1.2)) + 0.10 * absf(sin(t * 13.0 + i)))))


static func brillos(e: Node, p: Vector3, n: int, r: float, rapidez := 2.4, tam := 0.18) -> void:
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.3, "n": n, "vida": 0.75, "color": BRILLOS, "tam": [tam * 0.5, tam], "forma": "bola", "r": r * 0.3, "afuera": true, "vel": [rapidez * 0.4, rapidez], "freno": 2.6})


## Un anillo de luna al que le falta un mordisco: se abre y gira.
static func aro(e: Node, p: Vector3, d: Vector3, r0: float, r1: float, dur: float, gira := 2.0) -> void:
	var a := RG.anima(e, p, dur)
	var w := pieza("Aro")
	a.add_child(w)
	var b := _hacia(d.normalized())
	var g0 := randf() * TAU
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var k := lerpf(r0, r1, 1.0 - pow(1.0 - f, 2.4)) * 2.0
		w.basis = b * Basis(Vector3.BACK, g0 + gira * f) * Basis.from_scale(Vector3(k, k, k * 0.6) * maxf(0.001, minf(1.0, f * 9.0)))
		w.transparency = smoothstep(0.55, 1.0, f)


## ¡Ñam! Dos hileras de dientes que se cierran en ese lugar. tam: el ancho, en bloques.
static func mordisco(e: Node, p: Vector3, d: Vector3, tam: float, dur := 0.42, acostado := false) -> void:
	var a := RG.anima(e, p, dur)
	var g := Node3D.new()
	a.add_child(g)
	g.basis = _giro(d) * (Basis(Vector3.RIGHT, -0.15) if not acostado else Basis())
	var ab := pieza("Dientes")
	var ar := pieza("Dientes")
	g.add_child(ab)
	g.add_child(ar)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var abre := 1.0 - smoothstep(0.18, 0.42, f) + 0.10 * sin(maxf(0.0, f - 0.42) * 40.0) * exp(-maxf(0.0, f - 0.42) * 9.0)
		var k := tam * minf(1.0, f * 7.0) * (1.0 - smoothstep(0.72, 1.0, f))
		ab.basis = Basis(Vector3.RIGHT, 0.55 * abre) * _esc(k)
		ab.position.y = (-0.26 - 0.34 * abre) * k
		ar.basis = Basis(Vector3.RIGHT, -0.55 * abre) * Basis(Vector3.BACK, PI) * _esc(k)
		ar.position.y = (0.26 + 0.34 * abre) * k


## Un cachorro fantasma. Flota, mueve las orejas y la cola le hace de estela.
static func perrito(mat: Material = null) -> MeshInstance3D:
	return pieza("Perrito", mat if mat != null else fantasma(0.66))


# ------------------------------------------------------------------ los estados que pone, el golpe que entra y la carga

const SUS_ESTADOS := ["aturdido", "veneno", "cegado", "frenado", "debilitado", "maldito", "pulgas", "marcado", "petrificado", "aterrorizado", "eclipsado", "enredado", "quemado"]

## Cómo se ven los estados que pone él, de cualquiera de sus clases (estados.gd pregunta antes de poner sus cubitos). true: ya quedó dibujado.
static func pone_estado(tipo: String, o, quien, segundos: float) -> bool:
	if not es_el(quien) or not o is Node3D or not is_instance_valid(o) or not tipo in SUS_ESTADOS:
		return false
	var ahora := Time.get_ticks_msec() / 1000.0
	if float((o as Node3D).get_meta("lb_" + tipo, 0.0)) > ahora + 0.25:          # los de un charco se ponen cada segundo: con el que ya tiene, alcanza
		return true
	(o as Node3D).set_meta("lb_" + tipo, ahora + segundos)
	var p: Vector3 = (o as Node3D).global_position
	var h := _alto(o)
	var r := clampf(h * 0.30, 0.36, 1.1)
	var ronda := func(nombre: String, n: int, tam: float, rapidez: float, y: float, mat: Material = null) -> void:
		muchas(o, p, nombre, n, segundos, func(i: int, t: float) -> Transform3D:
			var g := TAU * i / n + t * rapidez
			return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.BACK, 0.5 * sin(t * 5.0 + i)) * _esc(tam * _entra(t, segundos)), Vector3(cos(g), 0.12 * sin(t * 6.0 + i * 1.6), sin(g)) * r + Vector3.UP * y), mat)
	match tipo:
		"aturdido":                                       # ve galletas
			ronda.call("Galleta", 5, 0.42, 4.0, h + 0.18)
		"veneno":                                         # le cayó mal el caldo
			muchas(o, p, "Gota", 8, segundos, func(i: int, t: float) -> Transform3D:
				var u := fposmod(t * 0.8 + i * 0.37, 1.0)
				var g := i * 2.39996 + t * 0.5
				return Transform3D(_esc(0.24 * sin(PI * u) * (0.7 + 0.4 * sin(i * 2.0)) * _entra(t, segundos)), Vector3(cos(g), 0, sin(g)) * r * 0.9 + Vector3.UP * (h * 0.25 + h * 0.85 * u)))
			Luz.soltar(o, p + Vector3.UP * h * 0.45, {"tex": "humo", "tapa": 0.85, "n": 7, "vida": 0.9, "dura": segundos, "color": VAPOR, "tam": [0.30, 0.60], "curva": "crece", "r": r * 0.8, "dir": Vector3.UP, "abre": 30.0, "vel": [0.2, 0.6], "gira": 40.0})
		"cegado":                                         # tres pedacitos de noche le tapan los ojos
			for m in 2:
				muchas(o, p, "Sombra%d" % m, 3, segundos, func(i: int, t: float) -> Transform3D:
					var g := TAU * (i * 2 + m) / 6.0 + t * 1.3
					return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.BACK, 0.25 * sin(t * 7.0 + i)) * _esc(0.40 * r * 1.7 * _entra(t, segundos)), Vector3(cos(g), 0.12 * sin(t * 3.0 + i * 2.0), sin(g)) * r * 0.85 + Vector3.UP * h * 0.82))
		"frenado":                                        # migas pegajosas hasta los tobillos
			muchas(o, p, "Miga1", 9, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 9.0 + 0.4 * sin(i * 3.0)
				return Transform3D(Basis(Vector3.UP, g * 3.0) * _esc((0.24 + 0.09 * sin(i * 2.4)) * _entra(t, segundos)), Vector3(cos(g), 0, sin(g)) * r * 0.9 + Vector3.UP * 0.08))
			Luz.marca(o, p + Vector3.UP * 0.05, r * 1.3, segundos, Color(LUNA, 0.55), "anillo", 0.8)
		"debilitado":                                     # se quedó con hambre: la luna se le hace chica arriba de la cabeza
			var a := RG.anima(o, p, segundos)
			var lu := pieza("Luna")
			a.add_child(lu)
			lu.top_level = true
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if not is_instance_valid(o):
					return
				var t := f * segundos
				lu.global_position = (o as Node3D).global_position + Vector3.UP * (h + 0.55 + 0.05 * sin(t * 2.4))
				RG._de_cara(lu)
				lu.basis = lu.basis.orthonormalized() * Basis(Vector3.BACK, 0.3 * sin(t * 1.7)) * _esc(lerpf(0.85, 0.34, f) * r * 1.5 * _entra(t, segundos))
			Luz.soltar(o, p + Vector3.UP * (h + 0.45), {"tex": "destello", "tapa": 0.25, "n": 9, "vida": 0.9, "dura": segundos - 0.3, "color": BRILLOS, "tam": [0.06, 0.13], "dir": Vector3.DOWN, "abre": 20.0, "vel": [0.5, 1.1], "r": 0.15})
		"maldito":                                        # cuatro sombritas le dan vueltas y se le ríen en la oreja
			for m in 2:
				muchas(o, p, "Sombra%d" % m, 2, segundos, func(i: int, t: float) -> Transform3D:
					var g := TAU * (i * 2 + m) / 4.0 + t * 1.7
					var cerca := maxf(0.0, sin(t * 2.2 + (i * 2 + m) * PI * 0.5))
					var x := Vector3(cos(g), 0, sin(g)) * r * (1.6 - 0.6 * cerca) + Vector3.UP * (h * 0.66 + 0.16 * sin(t * 2.7 + i * 2.0 + m))
					return Transform3D(Basis(Vector3.UP, atan2(-x.x, -x.z)) * Basis(Vector3.BACK, 0.25 * sin(t * 9.0 + i)) * _esc(0.34 * r * 1.7 * _entra(t, segundos)), x))
		"pulgas":
			muchas(o, p, "Pulga", 7, segundos, func(i: int, t: float) -> Transform3D:
				var v := fmod(t * 1.5 + i * 0.37, 1.0)
				var g := i * 2.4 + 1.9 * floorf(t * 1.5 + i * 0.37)
				var g2 := lerpf(g, g + 1.9, smoothstep(0.0, 1.0, v))
				return Transform3D(Basis(Vector3.UP, -g2) * Basis(Vector3.RIGHT, -0.8 + 1.6 * v) * _esc(0.20 * _entra(t, segundos)), Vector3(cos(g2), 0, sin(g2)) * r * 0.85 + Vector3.UP * (h * (0.30 + 0.09 * (i % 6)) + 0.32 * sin(PI * v))))
		"marcado":                                        # lo tiene fichado: el ojo no lo suelta
			var a := RG.anima(o, p, segundos)
			var ojo := pieza("Ojo")
			a.add_child(ojo)
			ojo.top_level = true
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if not is_instance_valid(o):
					return
				var t := f * segundos
				var pes := smoothstep(0.93, 0.97, fmod(t * 0.6, 1.0)) * (1.0 - smoothstep(0.97, 1.0, fmod(t * 0.6, 1.0)))
				ojo.global_position = (o as Node3D).global_position + Vector3.UP * (h + 0.60 + 0.05 * sin(t * 3.0))
				RG._de_cara(ojo)
				ojo.basis = ojo.basis.orthonormalized() * Basis.from_scale(Vector3(1.0, 1.0 - 0.9 * pes, 1.0) * 0.75 * _entra(t, segundos))
		"petrificado":                                    # queda de piedra, y al soltarse se le caen los pedazos
			var es = load("res://juego3d/habilidades/estados.gd").de(o)
			var v = es._visual_obj
			if v != null and is_instance_valid(v) and v != o and o.get("_kit") == null:
				var est := Kit.silueta(v, Color(0.62, 0.66, 0.60))
				var m := StandardMaterial3D.new()
				m.albedo_color = Color(0.62, 0.67, 0.60)
				m.roughness = 0.95
				m.emission_enabled = true
				m.emission = Color(0.16, 0.24, 0.12)
				m.emission_energy_multiplier = 0.35
				for mi in est.get_children():
					(mi as MeshInstance3D).material_override = m
				est.scale = Vector3.ONE * 1.04
				est.position.y = -0.03
				v.add_child(est)
				_luego_en(o, segundos, func() -> void:
					if is_instance_valid(est):
						est.queue_free())
			_luego_en(o, segundos, func() -> void:
				if is_instance_valid(o) and (o as Node3D).is_inside_tree():
					Leon.piedras(o.get_parent(), (o as Node3D).global_position + Vector3.UP * h * 0.5, 8, 2.6, 0.18))
		"aterrorizado":
			ronda.call("Sombra0", 4, 0.30, 5.0, h + 0.20)
		"eclipsado":
			ronda.call("LunaR", 2, 0.34, 2.2, h + 0.25)
			Luz.soltar(o, p + Vector3.UP * h * 0.6, {"tex": "humo", "tapa": 0.85, "n": 8, "vida": 0.8, "dura": segundos, "color": SOMBRA, "tam": [0.28, 0.55], "curva": "crece", "r": r * 0.8, "dir": Vector3.UP, "abre": 30.0, "vel": [0.2, 0.6]})
		"enredado":                                       # las raíces o el cachorro que lo muerde ya lo sujetan
			return true
		"quemado":                                        # picante: le sale vapor por las orejas
			ronda.call("Chile", 3, 1.1, 3.4, h + 0.20)
			Luz.soltar(o, p + Vector3.UP * h * 0.35, {"tex": "llama", "n": 12, "vida": 0.45, "dura": segundos, "color": Luz.FUEGO, "tam": [0.20, 0.42], "forma": "anillo", "r": r * 0.8, "hueco": 0.2, "dir": Vector3.UP, "abre": 14.0, "vel": [0.6, 1.5]})
	return true


## Lo que salta al dejarlo hecho piedra (estados.gd). false: no lo hizo él.
static func congela(quien, p: Vector3) -> bool:
	if not es_el(quien):
		return false
	var e: Node = (quien as Node).get_tree().current_scene
	Leon.piedras(e, p, 6, 2.2, 0.16)
	brillos(e, p, 12, 0.8, 2.4)
	return true


static func _luego_en(o, t: float, f: Callable) -> void:
	if is_instance_valid(o) and (o as Node).is_inside_tree():
		(o as Node).get_tree().create_timer(t, false).timeout.connect(f)


## Lo que salta del que recibe su golpe (lanzador.gd), de cualquiera de sus tres clases, en vez de cubitos. false: no es él.
static func impacto(e: Node, p: Vector3, critico: bool, calidad: int, elemento: String, quien) -> bool:
	if not es_el(quien):
		return false
	if calidad >= 3 or (calidad == 2 and not critico) or not is_instance_valid(e) or not e.is_inside_tree() or e.get_tree().get_node_count_in_group("chispas_astra") >= (4 if calidad == 0 else 2):
		return true
	var ra: bool = str(quien.vivo.clase) == "rastreador"
	var c: Color = {"oscuridad": MORADO, "tierra": TAN, "naturaleza": CALDO, "agua": Color(0.55, 0.88, 1.0), "fuego": Color(1.0, 0.62, 0.24), "luz": LUNA}.get(elemento, TAN if ra else LUNA)
	if critico:                                                               # el crítico es un mordisco
		mordisco(e, p, (p - (quien as Node3D).global_position).normalized(), 1.0, 0.34)
	pedazos(e, p, 6 if critico else 3, 2.6, 0.16 if ra else 0.14, Vector3.ZERO, "Perdigon" if ra else "Miga", 0.8)
	Leon.chispas(e, p, 14 if critico else 8, 3.6, [[0.0, Color(1, 1, 1, 1)], [0.35, Color(c, 1.0)], [1.0, Color(c, 0.0)]], Vector3.ZERO, 48.0, 0.085)
	Luz.destello(e, p, 1.4 if critico else 0.8, 0.16, c)
	Luz.aro(e, p, Vector3.UP, 0.15, 1.5 if critico else 0.95, 0.28, Color(c, 0.85)).add_to_group("chispas_astra")
	return true


## Mientras carga: su círculo se dibuja en el suelo, las migas suben y la noche se le junta alrededor. De Chamán y de Rastreador, lo mismo con otra luz.
static func carga(e: Node, quien: Node3D, segundos: float, c: Color) -> Array:
	var p := quien.global_position
	var a := RG.anima(e, p + Vector3.UP * 0.05, segundos + 0.2)
	var s := pieza("Sello")
	a.add_child(s)
	var fr := Leon._frente(quien)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		s.rotation.y = atan2(fr.x, fr.z) + PI + f * 1.2
		s.scale = Vector3.ONE * 1.35 * RG._brota(f * (segundos + 0.2), segundos + 0.2, 0.25, 0.18)
	return [a, Luz.marca(e, p + Vector3.UP * 0.045, 1.5, segundos, Color(c.lerp(MORADO, 0.5), 0.6), "anillo", -1.0),
		Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 22, "vida": 0.9, "dura": segundos, "color": BRILLOS, "tam": [0.08, 0.20], "forma": "anillo", "r": 1.2, "hueco": 0.6, "dir": Vector3.UP, "abre": 6.0, "vel": [1.0, 2.4]}),
		muchas(e, p, "Miga0", 8, segundos + 0.2, func(i: int, t: float) -> Transform3D:
			var u := fposmod(t * 0.9 + i * 0.125, 1.0)
			var g := TAU * i / 8.0 + t * 2.6
			return Transform3D(Basis.from_euler(Vector3(t * 3.0 + i, t * 2.0, i)) * _esc(0.20 * sin(PI * u) * _entra(t, segundos + 0.2, 0.15, 0.15)), Vector3(cos(g), 0, sin(g)) * lerpf(1.35, 0.55, u) + Vector3.UP * (0.15 + 1.9 * u)))]


# ================================================================== SOMBRA

## Se tragó demasiada noche y se le escapa un eructo: una bola oscura con migas dando vueltas, y adentro venían sombritas.
func orbe_sombrio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _boca(q)
	var a_: Vector3 = _pecho(ctx, 8.0) if ctx["principal"] != null else (ctx["punto"] as Vector3) + Vector3.UP * 1.0
	var va := maxf(0.08, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 1.5))
	var d := (a_ - de).normalized()
	_bola(e, de, a_, va, 1.0)
	aro(e, de + d * 0.2, d, 0.10, 0.60, 0.32)
	bocanadas(e, de + d * 0.25 - Vector3.UP * 0.2, "NubeN", 4, 0.25, 0.5, 0.30, 0.2)
	_tras(ctx, va, func() -> void:
		Luz.destello(e, a_, 2.4, 0.30, Color(MORADO, 0.95), "suave")
		Luz.onda(e, _suelo(ctx, a_) + Vector3.UP * 0.07, 0.3, r + 0.4, 0.45, MORADO)
		aro(e, a_, d, 0.25, 1.0, 0.40, 3.0)
		bocanadas(e, a_ - Vector3.UP * 0.35, "NubeN", 8, r * 0.75, 0.85, 0.62, 0.5)
		sombritas(e, a_ - Vector3.UP * 0.5, 7, r * 1.15, 0.7, 1.1, 0.36)
		pedazos(e, a_, 8, 3.6, 0.20, d * 0.4)
		brillos(e, a_, 24, 1.2, 4.2))


static func _bola(e: Node, de: Vector3, a_: Vector3, va: float, k: float, rara := Color(0, 0, 0, 0)) -> void:
	var a := RG.anima(e, de, va)
	var b := pieza("Orbe")
	a.add_child(b)
	var d := (a_ - de).normalized()
	var x := d.cross(Vector3.UP).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	var mi := []
	var cintas := []
	for i in 2:
		var m := pieza("Miga%d" % i)
		a.add_child(m)
		mi.append(m)
		cintas.append(Luz.cinta(e, false, 0.30, 0.10 * k, Color(rara if rara.a > 0.0 else [LUNA, MORADO][i], 0.9)))
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(a_, f) + Vector3.UP * 0.25 * sin(PI * f)
		var t := f * va
		var cr := minf(1.0, 0.30 + f * 5.0)
		b.basis = Basis.from_euler(Vector3(t * 7.0, t * 5.0, t * 3.0)) * _esc(0.95 * k * cr * (1.0 + 0.09 * sin(t * 34.0)))
		for i in 2:
			var w := t * 13.0 + PI * i
			mi[i].position = (x * cos(w) + Vector3.UP * sin(w)) * 0.62 * k * cr - d * 0.15
			mi[i].basis = Basis.from_euler(Vector3(w, w, 0)) * _esc(0.26 * k)
			cintas[i].agregar(n.global_position + mi[i].position)
	a.al_final = func(_n) -> void:
		for c in cintas:
			if is_instance_valid(c):
				c.sigue = false
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.9, "n": 20, "vida": 0.42, "dura": va, "color": SOMBRA, "tam": [0.25 * k, 0.55 * k], "curva": "crece", "r": 0.18 * k, "vel": [0.0, 0.4]})


## Escarba, y lo que enterró una noche sale de a una pata: cinco garras de sombra en fila, que agarran y no sueltan.
func garras_del_abismo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 5))
	var p := q.global_position
	var llega := maxf(0.15, float(ctx["t_impacto"]))
	var dur := llega + 1.10
	var L := []
	for i in 5:
		var u := (i + 1.0) / 5.0
		L.append([_suelo(ctx, p + d * (0.6 + (al - 0.6) * u) + d.cross(Vector3.UP) * (0.18 if i % 2 == 0 else -0.18)) - p, llega * (0.20 + 0.72 * u) - 0.10, 1.10 + 0.30 * u])
	Luz.franja(e, _suelo(ctx, p + d * 0.5) + Vector3.UP * 0.05, _suelo(ctx, p + d * al) + Vector3.UP * 0.05, 1.0, llega + 0.5, Color(MORADO, 0.75))
	for w in L:
		_tras(ctx, maxf(0.0, float(w[1])), func() -> void:
			var c: Vector3 = p + (w[0] as Vector3)
			Leon.grietas(e, c, 0.95, 5, LUNA, 1.2)
			pedazos(e, c, 4, 3.0, 0.30, d, "Terron")
			Luz.mancha(e, c + Vector3.UP * 0.03, 0.75, 1.3, Color(0.06, 0.03, 0.14, 0.75))
			brillos(e, c + Vector3.UP * 0.4, 6, 0.6, 2.2))
	muchas(e, p, "Garra", 5, dur, func(i: int, t: float) -> Transform3D:
		var w: Array = L[i]
		var s := t - float(w[1])
		if s <= 0.0:
			return _nada()
		var k: float = RG._brota(s, dur - float(w[1]), 0.15, 0.30) * float(w[2])
		var cierra := smoothstep(0.10, 0.28, s)
		return Transform3D(_giro(d) * Basis(Vector3.UP, (0.35 if i % 2 == 0 else -0.35) * (1.0 - cierra)) * Basis(Vector3.RIGHT, -0.42 + 0.62 * cierra + 0.05 * sin(s * 20.0) * exp(-s * 3.0)) * _esc(k), (w[0] as Vector3) - Vector3.UP * 0.05))
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var c: Vector3 = Leon._pecho_de(o)
			for k in 3:
				Leon.arco(vista["e"], c + d.cross(Vector3.UP) * (k - 1) * 0.20 - d * 0.5, d, 0.55, 0.85, 1.5, 0.30, LUNA, 0.35, 0.16, false, 0.95, true)


## Abre la boca y le sale toda la luz que se comió, en una sola raya. Los anillos que deja también están mordidos.
func rayo_oscuro(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 8))
	var de := _boca(q)
	var fin := q.global_position + d * al
	fin.y = q.global_position.y + 0.35      # sale de su boca y baja: casi todos los que pelean con él son más bajos
	var a := RG.anima(e, de, 0.62)
	var hs := []
	var x := d.cross(Vector3.UP).normalized()
	for k in 3:
		var h := Luz.Haz.new([LUNA, MORADO, Color(0.45, 0.20, 1.0)][k], Color(1, 1, 1) if k == 0 else Color(0.90, 0.75, 1.0))
		a.add_child(h)
		hs.append(h)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var de2 := _boca(q) if is_instance_valid(q) else de
		var vive := 1.0 - smoothstep(0.55, 1.0, f)
		for k in 3:
			var w := f * 11.0 + TAU * k / 3.0
			hs[k].apuntar(de2, de2.lerp(fin + (x * cos(w) + Vector3.UP * sin(w)) * 0.18 * k, minf(1.0, f / 0.16)), [0.20, 0.13, 0.11][k] * (0.35 + 0.65 * vive) * (1.0 + 0.12 * sin(f * 70.0)), vive)
	for k in 5:
		_tras(ctx, 0.025 * k, func() -> void: aro(e, de.lerp(fin, 0.10 + 0.19 * k), d, 0.16, 0.62 - 0.05 * k, 0.42, 2.5))
	muchas(e, de, "Miga2", 16, 0.72, func(i: int, t: float) -> Transform3D:      # las migas que se le caen de la boca, arrastradas por el rayo
		var u := t / 0.30 - i * 0.09
		if u < 0.0 or u > 1.0:
			return _nada()
		var g := i * 1.9 + t * 15.0
		return Transform3D(Basis.from_euler(Vector3(g, g * 0.7, 0)) * _esc(0.17 * (1.0 - smoothstep(0.8, 1.0, u))), (fin - de) * u + (x * cos(g) + Vector3.UP * sin(g)) * (0.18 + 0.20 * u)))
	Luz.franja(e, _suelo(ctx, q.global_position + d * 0.9) + Vector3.UP * 0.05, _suelo(ctx, fin) + Vector3.UP * 0.05, 0.9, 0.7, Color(MORADO, 0.6))
	Luz.destello(e, de, 1.6, 0.3, Color(LUNA, 0.95), "suave")
	Luz.relampago(e, de, LUNA, 2.6, 6.0, 0.45)
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var c: Vector3 = Leon._pecho_de(o)
			Luz.destello(vista["e"], c, 1.6, 0.25, Color(LUNA, 0.95))
			aro(vista["e"], c, d, 0.15, 0.75, 0.3, 3.0)
			pedazos(vista["e"], c, 5, 3.0, 0.18, d)
			brillos(vista["e"], c, 12, 0.6, 3.4)


## Pone su plato. Es grande, no tiene fondo y se traga todo lo que esté cerca; cada segundo, un mordisco.
func vacio(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 2.5))
	var dur := float(ctx["mec"].get("duracion", 4)) + 0.4
	var d: Vector3 = ctx["dir"]
	var a := RG.anima(e, p, dur)
	var pl := pieza("Plato")
	a.add_child(pl)
	pl.rotation.y = atan2(-d.x, -d.z)
	var ar := []
	for k in 4:
		var w := pieza("Aro")
		a.add_child(w)
		ar.append(w)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var k: float = RG._brota(t, dur, 0.24, 0.35)
		var u1 := fposmod(t, 1.0)
		var traga := 0.06 * exp(-u1 * 7.0) * sin(u1 * 28.0)
		pl.scale = Vector3(r * 0.80 * k * (1.0 + traga), (1.3 - 2.0 * traga) * k, r * 0.80 * k * (1.0 + traga))
		for i in 4:                                                           # la noche de adentro da vueltas y se va para el fondo
			var u := fposmod(t * 0.55 + i * 0.25, 1.0)
			ar[i].basis = Basis(Vector3.UP, t * 4.0 + i * 1.6 + u * 3.0) * Basis(Vector3.RIGHT, -PI * 0.5) * _esc(r * 1.26 * (1.0 - u) * k)
			ar[i].position.y = 0.09 + 0.10 * (1.0 - u)
	pedazos(e, p, 10, 4.2, 0.30, Vector3.ZERO, "Terron")
	Leon.polvo(e, p, r * 0.9, 14, 0.5, 0.6)
	Luz.marca(e, p + Vector3.UP * 0.06, r, dur, Color(MORADO, 0.70), "anillo", -1.8)
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 1.05, dur, Color(0.08, 0.04, 0.18, 0.55))
	var cosas := ["Miga0", "Galleta", "Sombra0", "Terron1"]
	for c in 4:
		var n: int = [9, 4, 4, 6][c]
		var tam: float = [0.26, 0.34, 0.26, 0.24][c]
		muchas(e, p, cosas[c], n, dur, func(i: int, t: float) -> Transform3D:      # lo que se traga
			var u := fposmod(t * 0.85 + i * 0.618 + c * 0.21, 1.0)
			var g := i * 2.39996 + c * 1.3 + u * 4.2 + t * 0.5
			var di := r * 1.25 * (1.0 - u * u)
			return Transform3D(Basis.from_euler(Vector3(t * 5.0 + i, g, t * 3.0)) * _esc(tam * smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.86, 1.0, u)) * (1.0 - smoothstep(dur - 0.3, dur, t))), Vector3(cos(g), 0, sin(g)) * di + Vector3.UP * (0.15 + 1.25 * sin(PI * minf(1.0, u * 1.1)) * (1.0 - 0.5 * u))))
	for i in int(dur):
		_tras(ctx, 0.55 + i, func() -> void:
			mordisco(e, p + Vector3.UP * 0.75, -d, r * 1.05, 0.50)
			Luz.onda(e, p + Vector3.UP * 0.09, r, 0.3, 0.35, LUNA))


## Arriba sale la luna, y se la va comiendo de a mordiscos hasta que queda roja. Abajo, de noche en pleno día; lo que se le cae de la boca pega.
func eclipse(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 4))
	var dur := float(ctx["mec"].get("duracion", 6)) + 0.4
	var alto := 4.3
	var a := RG.anima(e, p + Vector3.UP * alto, dur)
	var g := Node3D.new()
	a.add_child(g)
	var llena := pieza("Luna")
	var roja := pieza("LunaR")
	g.add_child(llena)
	g.add_child(roja)
	var co := []
	for k in 3:
		var w := pieza("Aro")
		g.add_child(w)
		co.append(w)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var k: float = RG._brota(t, dur, 0.35, 0.45)
		RG._de_cara(g)
		var u := fposmod(t, 1.0)
		var ta := 0.10 * exp(-u * 8.0) * sin(u * 30.0) if t > 0.9 else 0.0
		var muda := smoothstep(0.35, 0.75, t)
		llena.scale = Vector3.ONE * 2.5 * k * (1.0 - muda) + Vector3.ONE * 0.001
		roja.scale = Vector3(1.0 + ta, 1.0 - ta, 1.0) * 2.5 * k * muda + Vector3.ONE * 0.001
		roja.rotation.z = -0.55 * floorf(t) - 0.55 * smoothstep(0.0, 0.25, u)      # cada mordisco, la gira un poco
		llena.rotation.z = 0.3 * sin(t)
		for i in 3:
			co[i].basis = Basis(Vector3.BACK, t * (0.9 - 0.5 * i) + i * 2.1) * _esc((3.0 + 0.45 * i) * k * (1.0 + 0.03 * sin(t * 5.0 + i)))
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 1.05, dur, Color(0.10, 0.02, 0.10, 0.62))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(ROJA, 0.75), "anillo", 0.25)
	Luz.destello(e, p + Vector3.UP * alto, 5.0, dur * 0.95, Color(1.0, 0.45, 0.45, 0.30), "suave")
	var fila := maxi(10, int(r * 4.0))
	muchas(e, p, "NubeN", fila, dur, func(i: int, t: float) -> Transform3D:      # el borde de la noche
		var w := TAU * i / fila + t * 0.22
		return Transform3D(Basis(Vector3.UP, -w * 2.0 + t * 0.4) * _esc((0.95 + 0.25 * sin(i * 2.3)) * (1.0 + 0.07 * sin(t * 2.0 + i)) * _entra(t, dur, 0.5, 0.5)), Vector3(cos(w), 0, sin(w)) * r * 0.99 + Vector3.UP * (0.20 + 0.10 * sin(t * 1.6 + i * 1.3))))
	Luz.soltar(e, p + Vector3.UP * 3.4, {"tex": "destello", "tapa": 0.25, "n": 34, "vida": 1.3, "dura": dur - 1.4, "color": [[0.0, Color(1.0, 0.70, 0.55, 0.0)], [0.2, Color(1.0, 0.45, 0.36, 0.95)], [1.0, Color(0.55, 0.15, 0.60, 0.0)]], "tam": [0.07, 0.18], "forma": "anillo", "r": r * 0.9, "hueco": 0.0,
		"dir": Vector3.DOWN, "abre": 5.0, "vel": [1.6, 2.8]})
	for i in int(dur):                                                        # cada segundo, un mordisco arriba y las migas abajo
		_tras(ctx, 0.35 + i, func() -> void:
			mordisco(e, p + Vector3.UP * (alto + 0.5), -(ctx["dir"] as Vector3), 1.5, 0.45)
			var w := i * 2.4
			for k in 2:
				var c := _suelo(ctx, p + Vector3(cos(w + PI * k), 0, sin(w + PI * k)) * r * 0.55)
				muchas(e, c, "Miga%d" % k, 1, 0.36, func(_j: int, t: float) -> Transform3D:
					return Transform3D(Basis.from_euler(Vector3(t * 11.0, t * 7.0, 0)) * _esc(0.75), Vector3.UP * (alto - 0.3) * (1.0 - pow(t / 0.36, 1.7))))
				_tras(ctx, 0.34, func() -> void:
					Luz.onda(e, c + Vector3.UP * 0.07, 0.2, 1.6, 0.45, ROJA)
					pedazos(e, c, 7, 3.4, 0.26)
					Luz.destello(e, c + Vector3.UP * 0.2, 1.3, 0.2, Color(1.0, 0.80, 0.60, 0.9))))


# ================================================================== MALDICIONES

## Se sacude, y las pulgas cambian de perro. Le tienen cariño, pero hay que salir a conocer.
func maldicion_de_pulgas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var de := Leon._pecho_de(q, 0.6)
	var a_ := _pecho(ctx, 4.0)
	muchas(e, de, "Pulga", 10, 0.66, func(i: int, t: float) -> Transform3D:
		var u := clampf((t - 0.02 * i) / 0.42, 0.0, 1.0)
		var h: Vector3 = (Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_) - de
		var x := h.cross(Vector3.UP).normalized() * sin(i * 2.4) * 0.7 * sin(PI * u)
		return Transform3D(_giro(h) * Basis(Vector3.RIGHT, -0.9 * cos(u * PI * (2.0 + i % 2))) * _esc(0.34 * smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.96, 1.0, u))), h * u + x + Vector3.UP * absf(sin(u * PI * (2.0 + i % 2))) * 0.95 * (1.0 - u * 0.6)))
	Leon.polvo(e, q.global_position, 0.9, 10, 0.5, 0.4)
	Luz.destello(e, de, 1.0, 0.25, Color(MORADO, 0.9))
	if o == null or not is_instance_valid(o):
		return
	_tras(ctx, 0.36, func() -> void:
		if is_instance_valid(o):
			aro(e, Leon._pecho_de(o), Vector3.UP, 0.25, 0.85, 0.40, 3.0)
			brillos(e, Leon._pecho_de(o), 10, 0.5, 2.4)
			bocanadas(e, (o as Node3D).global_position, "NubeN", 4, 0.5, 0.7, 0.36, 0.5))


## La mirada de cuando hay pollo en la mesa. Nadie resiste: se quedan duros, de ternura y de piedra.
func mirada_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var ti := maxf(0.10, float(ctx["t_impacto"]))
	var a_ := _pecho(ctx, 6.0)
	var fr := Leon._frente(q)
	var x := fr.cross(Vector3.UP).normalized()
	var de: Vector3 = q.vivo.lugar("Cabeza") * Vector3(0, 0.05, 0.30)
	for sg: float in [1.0, -1.0]:                                              # un rayo de cada ojo
		var n := RG.anima(e, de, ti + 0.35)
		var h := Luz.Haz.new(TAN if sg > 0.0 else LUNA, Color(1, 1, 1))
		n.add_child(h)
		n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * (ti + 0.35)
			var hasta: Vector3 = Leon._pecho_de(o, 0.8) if o != null and is_instance_valid(o) else a_
			h.apuntar(de + x * sg * 0.14, (de + x * sg * 0.14).lerp(hasta, minf(1.0, t / ti)), 0.07, 1.0 - smoothstep(ti + 0.05, ti + 0.35, t))
		Luz.destello(e, de + x * sg * 0.15 + fr * 0.08, 0.9, 0.5, Color(1.0, 0.95, 0.78, 0.95))
	for k in 3:
		_tras(ctx, ti * 0.25 * k, func() -> void: aro(e, de.lerp(a_, 0.2 + 0.25 * k), (a_ - de), 0.12, 0.42 + 0.10 * k, 0.45, 1.5))
	if o == null or not is_instance_valid(o):
		return
	_tras(ctx, ti, func() -> void:
		if not is_instance_valid(o):
			return
		var b: Vector3 = (o as Node3D).global_position
		var al := _alto(o)
		var ra := clampf(al * 0.36, 0.42, 1.4)
		Leon.grietas(e, b, ra * 2.0, 7, LUNA, 1.6)
		Leon.polvo(e, b, ra * 1.5, 12, 0.5, 0.5)
		Luz.onda(e, b + Vector3.UP * 0.07, 0.2, ra * 2.2, 0.45, TAN)
		var s := float(ctx["mec"].get("estado", {}).get("s", 2))
		muchas(e, b, "Terron1", 8, s, func(i: int, t: float) -> Transform3D:      # la piedra le sube desde los pies
			var g := TAU * i / 8.0
			var k: float = RG._brota(t - 0.03 * i, s - 0.03 * i, 0.18, 0.22)
			return Transform3D(Basis(Vector3.UP, g * 2.0) * Basis.from_scale(Vector3(0.8, 0.62 + 0.25 * (i % 3), 0.8) * ra * 1.05 * k), Vector3(cos(g), 0, sin(g)) * ra + Vector3.UP * 0.10), _piedra()))


static func _piedra() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.62, 0.66, 0.60)
	m.roughness = 0.95
	return m


## Le echa el ojo. El ojo va, lo mira de arriba abajo, parpadea y se cierra con hambre.
func mal_de_ojo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var de := _luna(q)
	var a_ := _pecho(ctx, 5.0)
	var ti := maxf(0.10, float(ctx["t_impacto"]))
	var dur := ti + 1.25
	var a := RG.anima(e, de, dur)
	var ojo := pieza("Ojo")
	a.add_child(ojo)
	var cinta := [Luz.cinta(e, false, 0.35, 0.14, Color(MORADO, 0.9))]      # en una lista: si se borra antes, la función no reclama
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var hasta: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_
		var al := 0.9 if o == null or not is_instance_valid(o) else _alto(o) * 0.62 + 0.35
		var u := minf(1.0, t / ti)
		var s := maxf(0.0, t - ti)
		n.global_position = de.lerp(hasta, u) + Vector3.UP * (0.35 * sin(PI * u) + al * smoothstep(0.0, 0.25, s))
		RG._de_cara(ojo)
		var abre := smoothstep(0.0, 0.12, t) * (1.0 - 0.95 * exp(-pow((s - 0.55) / 0.06, 2.0))) * (1.0 - smoothstep(1.02, 1.20, s))
		var k := lerpf(0.55, 1.65, smoothstep(0.0, 0.25, s))
		ojo.basis = ojo.basis.orthonormalized() * Basis(Vector3.BACK, 0.10 * sin(t * 9.0)) * Basis.from_scale(Vector3(k, k * maxf(0.02, abre), k))
		if u < 1.0:
			cinta[0].agregar(n.global_position)
		elif is_instance_valid(cinta[0]):
			cinta[0].sigue = false
	Luz.destello(e, de, 1.0, 0.22, Color(MORADO, 0.95))
	_tras(ctx, ti, func() -> void:
		var c: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_
		Luz.destello(e, c, 1.5, 0.25, Color(MORADO, 0.95))
		aro(e, c, (c - de), 0.2, 0.9, 0.35, 3.0)
		bocanadas(e, c - Vector3.UP * 0.6, "NubeN", 5, 0.55, 0.8, 0.42, 0.6)
		brillos(e, c, 14, 0.6, 3.0))


## Le tira la olla entera. La receta es de la abuela y nadie más la aguanta.
func plaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 3))
	var dur := float(ctx["mec"].get("duracion", 5))
	var de := _mano(q)
	var va := clampf(de.distance_to(p) / 16.0, 0.16, 0.34)
	var a := RG.anima(e, de, va)
	var ol := pieza("Olla")
	a.add_child(ol)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(p + Vector3.UP * 0.25, f) + Vector3.UP * 1.5 * sin(PI * f)
		ol.basis = _giro(ctx["dir"]) * Basis(Vector3.RIGHT, f * 7.5) * _esc(lerpf(0.7, 1.15, f))
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.9, "n": 14, "vida": 0.5, "dura": va, "color": VAPOR, "tam": [0.3, 0.6], "curva": "crece", "r": 0.2, "vel": [0.1, 0.5]})
	_tras(ctx, va, func() -> void:
		var b := RG.anima(e, p, dur)                                          # la olla queda volcada en el medio
		var o2 := pieza("Olla")
		b.add_child(o2)
		b.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			o2.basis = _giro(ctx["dir"]) * Basis(Vector3.BACK, 1.25 + 0.20 * sin(t * 15.0) * exp(-t * 4.0)) * _esc(1.25 * (1.0 - smoothstep(dur - 0.3, dur, t)))
			o2.position.y = 0.28
		pedazos(e, p + Vector3.UP * 0.3, 12, 4.6, 0.26, Vector3.ZERO, "Gota")
		bocanadas(e, p, "NubeV", 12, r * 0.9, 1.3, 0.85, 0.7)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.5, CALDO)
		Luz.destello(e, p + Vector3.UP * 0.5, 2.6, 0.25, Color(CALDO, 0.9))
		Luz.mancha(e, p + Vector3.UP * 0.03, r, dur, Color(0.30, 0.58, 0.16, 0.66))
		Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(CALDO, 0.75), "anillo", 0.3)
		muchas(e, p, "Gota", 22, dur, func(i: int, t: float) -> Transform3D:      # hierve
			var u := fposmod(t * 0.95 + i * 0.618, 1.0)
			var g := i * 2.39996 + 0.9 * floorf(t * 0.95 + i * 0.618)
			var di := r * 0.92 * sqrt((i + 0.5) / 22.0)
			return Transform3D(_esc((0.30 + 0.16 * sin(i * 1.7)) * smoothstep(0.0, 0.45, u) * (1.0 - smoothstep(0.80, 0.90, u)) * _entra(t, dur)), Vector3(cos(g), 0, sin(g)) * di + Vector3.UP * (0.02 + 0.55 * smoothstep(0.45, 1.0, u))))
		Luz.soltar(e, p + Vector3.UP * 0.2, {"tex": "humo", "tapa": 0.85, "n": 26, "vida": 1.3, "dura": dur - 1.0, "color": VAPOR, "tam": [0.6, 1.2], "curva": "crece", "forma": "anillo", "r": r * 0.85, "hueco": 0.0, "dir": Vector3.UP, "abre": 20.0, "vel": [0.3, 0.9], "gira": 30.0})
		for i in int(dur):
			_tras(ctx, 1.0 * i + 0.6, func() -> void: bocanadas(e, p, "NubeV", 6, r * 0.75, 1.0, 0.62, 0.8)))


## Lee en voz alta la página que no se comió. Las palabras que faltan son las peores.
func maldicion_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 3.5))
	var ti := maxf(0.25, float(ctx["t_impacto"]))
	var dur := ti + 1.1
	var d: Vector3 = ctx["dir"]
	var a := RG.anima(e, p, dur)
	var s := pieza("Sello")
	a.add_child(s)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		s.basis = Basis(Vector3.UP, atan2(d.x, d.z) + PI - 1.6 * (1.0 - smoothstep(0.0, ti, t))) * Basis.from_scale(Vector3(r, 1.6, r) * RG._brota(t, dur, 0.30, 0.35))
		s.position.y = 0.06
	var de := _mano(q)
	muchas(e, p, "Pagina", 7, dur, func(i: int, t: float) -> Transform3D:      # las hojas le dan la vuelta al círculo y caen de golpe
		var g := TAU * i / 7.0 + t * 2.4
		var u := smoothstep(0.02 * i, 0.26 + 0.02 * i, t)
		var cae := smoothstep(ti - 0.10, ti + 0.04, t)
		var x := Vector3(cos(g), 0, sin(g)) * r * 0.72 + Vector3.UP * (1.7 + 0.15 * sin(t * 6.0 + i)) * (1.0 - cae) + Vector3.UP * 0.10
		return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, -PI * 0.5 * cae + 0.3 * sin(t * 8.0 + i) * (1.0 - cae)) * _esc(1.0 * u * (1.0 - smoothstep(dur - 0.35, dur, t))), (de - p).lerp(x, u)))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur, Color(MORADO, 0.75), "anillo", 0.8)
	_tras(ctx, ti, func() -> void:
		mordisco(e, p + Vector3.UP * 1.1, -d, r * 0.95, 0.55)
		for k in 7:
			var g := TAU * k / 7.0 + ti * 2.4
			Luz.columna(e, _suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.72), 0.30, 3.2, 0.55, MORADO, LUNA)
		Luz.onda(e, p + Vector3.UP * 0.08, 0.3, r + 0.4, 0.5, LUNA)
		sombritas(e, p + Vector3.UP * 0.1, 9, r * 0.95, 1.2, 1.3, 0.42)
		Luz.relampago(e, p + Vector3.UP * 1.2, MORADO, 2.8, 8.0, 0.5))


# ================================================================== ESPÍRITUS

## Le tira el hueso a uno. Atrás del hueso va el cachorro fantasma, que lo agarra, y se lo tira al siguiente.
func hueso_fantasma(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var vista := {"e": e, "q": q}
	ctx["al_saltar"] = func(desde: Vector3, obj: Node3D, n: int) -> void:
		if not is_instance_valid(vista["e"]) or not is_instance_valid(obj):
			return
		var de: Vector3 = desde + Vector3.UP * 1.1 if n > 0 or not is_instance_valid(vista["q"]) else _mano(vista["q"])
		_hueso(vista["e"], de, Leon._pecho_de(obj), obj, 0.17)
	if ctx["principal"] == null:
		_hueso(e, _mano(q), q.global_position + (ctx["dir"] as Vector3) * 5.0 + Vector3.UP, null, 0.30)


static func _hueso(e: Node, de: Vector3, a_: Vector3, o, va: float) -> void:
	var d := (a_ - de).normalized()
	var a := RG.anima(e, de, va + 0.30)
	var h := pieza("Hueso", fantasma(0.85))
	var c := perrito()
	a.add_child(h)
	a.add_child(c)
	var cinta := [Luz.cinta(e, false, 0.30, 0.18, Color(FANTASMA, 0.9))]      # en una lista: si se borra antes, la función no reclama
	a.paso = func(_m: Node3D, f: float, _dt: float) -> void:
		var t := f * (va + 0.30)
		var hasta: Vector3 = (Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_) - de
		var u := minf(1.0, t / va)
		var u2 := clampf((t - 0.07) / va, 0.0, 1.0)                            # él viene un poco más atrás, y llega saltando
		h.position = hasta * u + Vector3.UP * 1.8 * u * (1.0 - u)
		h.basis = _giro(d) * Basis(Vector3.BACK, u * 14.0) * _esc(1.05 * minf(1.0, 0.4 + u * 5.0) * (1.0 if t < va + 0.05 else 0.0))
		c.position = hasta * u2 - d * 0.55 * (1.0 - u2) + Vector3.UP * (1.1 * u2 * (1.0 - u2) + 0.25 * smoothstep(0.0, 0.25, t - va - 0.05))
		c.basis = _giro(d) * Basis(Vector3.RIGHT, 0.35 * cos(u2 * PI)) * _esc(1.05 * smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(va + 0.14, va + 0.30, t)))
		if u < 1.0:
			cinta[0].agregar(de + h.position)
	e.get_tree().create_timer(va).timeout.connect(func() -> void:
		if is_instance_valid(cinta[0]):
			cinta[0].sigue = false
		if not is_instance_valid(e) or not e.is_inside_tree():
			return
		var p: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_
		Luz.destello(e, p, 1.5, 0.22, Color(FANTASMA, 0.95))
		mordisco(e, p, d, 0.95, 0.32)
		aro(e, p, d, 0.15, 0.75, 0.30, 3.0)
		brillos(e, p, 12, 0.5, 3.6))


## Se sienta con toda la panza. El suelo queda sellado con su círculo, y alrededor salen las piedras.
func sello_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, q.global_position)
	var r := float(ctx["mec"].get("radio", 3))
	var dur := 1.55
	var d: Vector3 = ctx["dir"]
	var a := RG.anima(e, p, dur)
	var s := pieza("Sello")
	a.add_child(s)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		s.basis = Basis(Vector3.UP, atan2(d.x, d.z) + PI + 0.25 * t) * Basis.from_scale(Vector3(r, 1.8, r) * RG._brota(t, dur, 0.18, 0.40))
		s.position.y = 0.06
	var L := []
	for i in 12:
		var g := TAU * i / 12.0
		L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.92) - p, 0.07 + 0.01 * (i % 4), 0.80 + 0.28 * (i % 3), g])
	for m in 2:
		muchas(e, p, "Piedra%d" % (m * 2), 6, dur, func(i: int, t: float) -> Transform3D:
			var w: Array = L[i * 2 + m]
			var k: float = RG._brota(t - float(w[1]), dur - float(w[1]), 0.16, 0.34) * float(w[2])
			return Transform3D(Basis(Vector3.UP, PI * 1.5 - float(w[3])) * Basis(Vector3.RIGHT, 0.20) * Basis.from_scale(Vector3(1.0, 1.15, 1.0) * maxf(0.001, k)), (w[0] as Vector3) - Vector3.UP * 0.08))
	Leon.grietas(e, p, r * 0.95, 11, LUNA, 1.6)
	pedazos(e, p, 16, 4.8, 0.28, Vector3.ZERO, "Terron")
	Leon.polvo(e, p, r * 0.8, 24, 0.45, 0.8)
	for k in 2:
		_tras(ctx, 0.08 * k, func() -> void: Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * k), 0.5, r + 0.3, 0.5, LUNA if k == 0 else MORADO))
	Luz.relampago(e, p + Vector3.UP * 0.8, LUNA, 2.2, 6.0, 0.35)


## Le convidó la mitad de la luna, y el cachorro no se olvida: le da vueltas alrededor y se pone adelante de lo que venga.
func espiritu_guardian(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var k := Leon._porte(q)
	ctx["color_escudo"] = Color(1.0, 1.0, 1.0, 0.0)                          # sin burbuja: el escudo es el cachorro con su pedazo de luna
	ctx["borde_escudo"] = Color(1.0, 1.0, 1.0, 0.0)
	var a := RG.anima(q, q.global_position, dur)
	var pe := perrito(fantasma(0.55))
	var lu := pieza("Luna")
	a.add_child(pe)
	a.add_child(lu)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		var t := f * dur
		var z: float = RG._brota(t, dur, 0.45, 0.45)
		var w := t * 1.35
		pe.position = Vector3(cos(w) * 1.05, 1.05 + 0.16 * sin(t * 2.6), sin(w) * 1.05) * k
		pe.basis = Basis(Vector3.UP, -w) * Basis(Vector3.BACK, 0.22) * Basis(Vector3.RIGHT, 0.14 * sin(t * 3.4)) * _esc(0.78 * k * z)
		var v := w + PI
		lu.position = Vector3(cos(v) * 1.08, 1.0 + 0.12 * sin(t * 2.2 + 1.0), sin(v) * 1.08) * k
		lu.basis = Basis(Vector3.UP, PI * 0.5 - v) * Basis(Vector3.BACK, 0.25 * sin(t * 1.9)) * _esc(0.80 * k * z)
	muchas(q, q.global_position, "Miga0", 12, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 12.0 + t * 1.35
		return Transform3D(Basis.from_euler(Vector3(t * 2.0 + i, t, i)) * _esc((0.13 + 0.05 * sin(i * 2.0)) * k * _entra(t, dur, 0.5, 0.4)), Vector3(cos(g), 0, sin(g)) * 1.08 * k + Vector3.UP * (0.95 + 0.24 * sin(t * 2.2 + i * 1.1)) * k)).position = Vector3.ZERO
	Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.4, 2.2, 0.55, LUNA)
	brillos(e, q.global_position + Vector3.UP * k, 20, 1.2, 2.6)


## Le canta a la que le falta un pedazo. Lo que se oye no es un lobo: es una panza vacía, y las sombras salen corriendo.
func aullido_fantasma(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 4))
	var bo := _boca(q)
	for k in 4:
		_tras(ctx, 0.11 * k, func() -> void:
			Luz.onda(e, p + Vector3.UP * (0.07 + 0.02 * k), 0.4, r, 0.62, Color(MORADO if k % 2 else LUNA, 0.9))
			aro(e, bo + Vector3.UP * (0.15 + 0.30 * k), Vector3.UP, 0.12, 0.45 + 0.16 * k, 0.55, 1.5))
	for m in 2:
		muchas(e, p, "Sombra%d" % m, 6, 1.0, func(i: int, t: float) -> Transform3D:
			var g := TAU * (i * 2 + m) / 12.0
			var u := clampf(t / 0.80, 0.0, 1.0)
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, 0.45 + 0.20 * sin(t * 22.0 + i)) * _esc(0.72 * smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.78, 1.0, u))), Vector3(cos(g), 0, sin(g)) * lerpf(0.5, r * 0.95, 1.0 - pow(1.0 - u, 1.8)) + Vector3.UP * (0.25 + 0.35 * absf(sin(t * 11.0 + i)))))
	bocanadas(e, p, "NubeN", 12, r * 0.85, 0.95, 0.62, 0.35)
	Leon.polvo(e, p, r * 0.6, 16, 0.35, 0.7)
	var a := RG.anima(e, bo + Vector3.UP * 1.25, 1.1)                          # y arriba, la luna que le contesta
	var lu := pieza("Luna")
	a.add_child(lu)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		RG._de_cara(lu)
		lu.basis = lu.basis.orthonormalized() * Basis(Vector3.BACK, 0.12 * sin(f * 30.0)) * _esc(1.0 * RG._brota(f * 1.1, 1.1, 0.20, 0.35))
	Luz.relampago(e, p + Vector3.UP * 1.6, LUNA, 2.4, 7.0, 0.5)


## Suena la campana de la cena, y llegan todos los cachorros a los que alguna vez les convidó. Con hambre.
func manada_espectral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var c := q.global_position - d * 1.5
	var x := d.cross(Vector3.UP).normalized()
	var an := RG.anima(e, q.global_position + Vector3.UP * (Leon._porte(q) * 2.35), 1.7)
	var ca := pieza("Campana")
	an.add_child(ca)
	an.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * 1.7
		ca.basis = _giro(d) * Basis(Vector3.BACK, 0.75 * sin(t * 13.0) * exp(-t * 1.3)) * _esc(1.25 * RG._brota(t, 1.7, 0.22, 0.35))
	for k in 4:
		_tras(ctx, 0.24 * k, func() -> void:
			Luz.aro(e, an.global_position if is_instance_valid(an) else c, Vector3.UP, 0.3, 1.5, 0.45, Color(TAN, 0.85))
			Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.5, 3.4, 0.6, Color(TAN, 0.7)))
	for i in 4:
		var s := _suelo(ctx, c + x * (i - 1.5) * 0.95)
		_tras(ctx, 0.06 * i, func() -> void:
			pedazos(e, s, 4, 3.0, 0.24, Vector3.ZERO, "Terron")
			bocanadas(e, s, "NubeN", 4, 0.4, 0.8, 0.44, 0.6)
			Luz.columna(e, s, 0.35, 2.4, 0.5, FANTASMA, Color(1, 1, 1)))
	var vista := {"e": e, "c": c, "x": x, "d": d}
	ctx["crear_invocacion"] = func(i: int) -> Node3D:
		var raiz := Node3D.new()
		var l := Cachorro.new()
		l.fase = i * 1.7
		l.lado = Vector3(cos(TAU * i / 4.0), 0, sin(TAU * i / 4.0)) * 0.75      # cada uno por su lado: si no, se montan uno encima de otro
		raiz.add_child(l)
		raiz.tree_entered.connect(func() -> void:
			if raiz.get_parent() is Node3D:
				(raiz.get_parent() as Node3D).set_deferred("global_position", (vista["c"] as Vector3) + (vista["x"] as Vector3) * (i - 1.5) * 0.95 - (vista["d"] as Vector3) * 0.6), CONNECT_ONE_SHOT)
		return raiz
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		if is_instance_valid(nodo) and is_instance_valid(obj) and is_instance_valid(vista["e"]):
			for h in nodo.get_children():
				if h is Cachorro:
					h.muerde()
			var p: Vector3 = Leon._pecho_de(obj, 0.5)
			mordisco(vista["e"], p, (p - nodo.global_position).normalized(), 0.80, 0.30)
			brillos(vista["e"], p, 8, 0.4, 2.8, 0.15)


## Uno de los que vienen a la campana: flota a saltitos, mueve la cabeza y cuando muerde se tira entero.
class Cachorro extends Node3D:
	var fase := 0.0
	var lado := Vector3.ZERO
	var _t := 0.0
	var _salto := 9.0
	var _antes := Vector3.INF
	var _paso := 0.0
	var _corre := 0.0
	var _cu: Node3D

	func _ready() -> void:
		_cu = load("res://juego3d/habilidades/recetas_labrador_luna.gd").perrito()
		add_child(_cu)
		scale = Vector3.ONE * 0.01

	func muerde() -> void:
		_salto = 0.0

	func _process(dt: float) -> void:
		_t += dt
		_salto += dt
		var p := global_position
		var v := 0.0 if _antes == Vector3.INF else Vector2(p.x - _antes.x, p.z - _antes.z).length() / maxf(dt, 0.001)
		_antes = p
		_corre = lerpf(_corre, clampf(v / 3.0, 0.0, 1.0), minf(1.0, dt * 10.0))
		_paso += dt * (5.0 + 8.0 * _corre)
		scale = Vector3.ONE * 1.10 * smoothstep(0.0, 0.35, _t)
		var s := sin(PI * clampf(_salto / 0.34, 0.0, 1.0))
		var bota := absf(sin(_paso * 0.5 + fase))
		_cu.position = Vector3(0, 0.52 + 0.06 * sin(_t * 2.6 + fase) + 0.20 * _corre * bota + 0.30 * s, 0.50 * s) + Basis(Vector3.UP, -global_rotation.y) * lado
		_cu.rotation = Vector3(0.16 * _corre * cos(_paso) - 0.40 * s * cos(PI * clampf(_salto / 0.34, 0.0, 1.0)), 0.10 * sin(_t * 1.4 + fase), 0.14 * sin(_t * 2.1 + fase))
		_cu.scale = Vector3(1.0 + 0.06 * (1.0 - bota) * _corre, 1.0 - 0.10 * (1.0 - bota) * _corre, 1.0 + 0.16 * s)


# ================================================================== el golpe de siempre, con el báculo

## Lo que tira el Brujo con el báculo: un pedazo de noche con migas, del color de su elemento y con el brillo de la rareza de su arma. Con tierra, una piedra de luna. -1 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, arma: String, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento := "") -> float:
	if not q.vivo.con_arma or arma != "baculo":
		return -1.0
	var c: Color = {"oscuridad": MORADO, "tierra": TAN, "electrico": Color(1.0, 0.90, 0.45), "luz": LUNA, "fuego": Color(1.0, 0.55, 0.30), "naturaleza": CALDO, "agua": Color(0.55, 0.88, 1.0)}.get(elemento, LUNA)
	var de := _luna(q)
	var t := maxf(0.06, desde.distance_to(hasta) / rapidez)
	var d := (hasta - de).normalized()
	if elemento == "tierra":
		var a := RG.anima(e, de, t)
		var s := pieza("Miga1")
		a.add_child(s)
		var cinta := [Luz.cinta(e, false, 0.26, 0.12, Color(brillo[0] if not brillo.is_empty() else c, 0.9))]      # en una lista: si se borra antes, la función no reclama
		a.paso = func(m: Node3D, f: float, _dt: float) -> void:
			m.global_position = de.lerp(hasta, f) + Vector3.UP * 0.25 * sin(PI * f)
			s.basis = Basis.from_euler(Vector3(f * t * 17.0, f * t * 11.0, 0)) * _esc(0.62 * minf(1.0, 0.4 + f * 5.0))
			cinta[0].agregar(m.global_position)
		a.al_final = func(_m) -> void:
			if is_instance_valid(cinta[0]):
				cinta[0].sigue = false
	else:
		_bola(e, de, hasta, t, 0.52, Color(brillo[0], 1.0) if not brillo.is_empty() else Color(c, 1.0))
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if is_instance_valid(e) and e.is_inside_tree():
			Luz.destello(e, hasta, 0.9, 0.18, Color(c, 0.95))
			aro(e, hasta, d, 0.08, 0.46, 0.26, 2.5)
			pedazos(e, hasta, 4, 2.6, 0.15, -d * 0.4, "Miga", 0.8)
			brillos(e, hasta, 8, 0.4, 2.6, 0.15)
		if al_llegar.is_valid():
			al_llegar.call())
	Luz.destello(e, de, 0.55, 0.16, Color(c, 0.9))
	return t
