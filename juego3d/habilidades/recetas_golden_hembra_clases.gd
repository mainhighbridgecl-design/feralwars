extends RefCounted
## Cómo se ven las habilidades de la Golden Retriever hembra con esqueleto en sus otras dos clases, y su golpe de lejos en las tres. De Guardiana todo es huerta: el girasol que
## lleva de escudo, la lanza que es el tutor de una enredadera, la cadena de margaritas, el palo de mayo y el macetero donde planta al que se porta mal. De Rastreadora dispara
## semillas con agua: salta el sobre vacío, y donde yerra sale una flor. Las reglas (a quién, cuánto, hasta dónde) siguen en habilidades.json y lanzador.gd: aquí solo se dibuja.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")      # de él, solo cuentas: anima, _brota, _de_cara
const RH := preload("res://juego3d/habilidades/recetas_golden_hembra.gd")

const SOL := Color(1.0, 0.80, 0.28)
const CREMA := Color(1.0, 0.96, 0.84)
const ROSA := Color(1.0, 0.52, 0.70)
const HOJA := Color(0.66, 0.92, 0.40)
const AJI := Color(1.0, 0.40, 0.22)
const GIRASOL := ["PetaloS", "PetaloS", "Hoja"]
const NIEBLA := [[0.0, Color(1.0, 0.94, 0.78, 0.0)], [0.12, Color(1.0, 0.94, 0.78, 0.62)], [1.0, Color(1.0, 0.96, 0.88, 0.0)]]
const GUARDIANA := ["estocada", "barrido", "lanzazo_largo", "lanza_arrojadiza", "lanza_del_guardian", "cubrir_aliado", "muro_de_escudos", "embate_de_escudo", "fortin", "bandera_del_bando", "silbato",
	"persecucion", "esposas", "redada", "orden_de_arresto"]
const RASTREADORA := ["virote_certero", "rafaga", "disparo_doble", "virote_perforante", "disparo_de_caceria", "cepo", "red", "boleadora", "trampa_de_humo", "campo_minado", "marcar_presa",
	"aullido_de_caceria", "mordisco", "persecucion_salvaje", "jauria"]


static func es_ella(quien) -> bool:
	return RH.es_ella(quien)


static func tiene(id: String, quien) -> bool:
	return (id.begins_with("pastor_aleman__") and id.get_slice("__", 1) in GUARDIANA or id.begins_with("beagle__") and id.get_slice("__", 1) in RASTREADORA) and es_ella(quien)


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ los estados que pone ella, el golpe que entra y la carga

## Cómo se ven los estados que pone ella (estados.gd pregunta antes de poner sus cubitos). Devuelve true si ya quedó dibujado.
static func pone_estado(tipo: String, o, quien, segundos: float) -> bool:
	if not es_ella(quien) or not o is Node3D or not is_instance_valid(o):
		return false
	var p: Vector3 = (o as Node3D).global_position
	var h := _alto(o)
	match tipo:
		"enredado":                                                              # las enredaderas, la cadena o el macetero ya lo sujetan
			return true
		"aturdido":                                                              # florcitas en ronda, y el abejorro mareado atrás de ellas
			var r := clampf(h * 0.30, 0.38, 1.1)
			for c in 2:
				RH.muchas(o, p, ["Florcita0", "Florcita1"][c], 2, segundos, func(i: int, t: float) -> Transform3D:
					var g := TAU * (i * 2 + c) / 5.0 + t * 3.8
					var k := 0.26 * clampf(h * 0.55, 0.7, 1.6) * smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(segundos - 0.2, segundos, t))
					return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.BACK, 0.35 * sin(t * 5.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(cos(g), 0.14 * sin(t * 6.0 + i * 1.6), sin(g)) * r + Vector3.UP * (h + 0.16)))
			var a := RG.anima(o, p, segundos)
			var b := RH.abejorro()
			a.add_child(b)
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				var t := f * segundos
				var g := TAU * 4.0 / 5.0 + t * 3.8
				b.position = Vector3(cos(g), 0.20 + 0.10 * sin(t * 9.0), sin(g)) * r + Vector3.UP * (h + 0.12)
				b.rotation = Vector3(0.3 * sin(t * 7.0), -g, 0.4 * sin(t * 5.0))
				b.scale = Vector3.ONE * maxf(0.001, 0.95 * smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(segundos - 0.2, segundos, t)))
				RH._aletea(b, t)
			return true
		"quemado":                                                               # ají: pica, y pica
			var r := clampf(h * 0.22, 0.25, 0.8)
			Luz.soltar(o, p + Vector3.UP * h * 0.40, {"tex": "llama", "n": 14, "vida": 0.55, "dura": segundos, "color": Luz.FUEGO, "tam": [0.22 * h * 0.6, 0.46 * h * 0.6], "dir": Vector3.UP, "abre": 16.0, "vel": [0.8, 1.7], "forma": "caja", "caja": Vector3(r, h * 0.28, r)})
			RH.muchas(o, p, "Aji", 3, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 3.0 + t * 2.6
				var k := 0.62 * clampf(h * 0.5, 0.7, 1.4) * smoothstep(0.0, 0.2, t) * (1.0 - smoothstep(segundos - 0.25, segundos, t))
				return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, 0.5 * sin(t * 6.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(cos(g), 0, sin(g)) * (r + 0.42) + Vector3.UP * (h * 0.62 + 0.10 * sin(t * 4.0 + i))))
			return true
		"cegado":                                                                # los panaderos que todavía le vuelan delante de los ojos
			RH.muchas(o, p, "Vilano", 14, segundos, func(i: int, t: float) -> Transform3D:
				var g := i * 2.39996 + t * (1.4 + 0.5 * sin(i * 1.7))
				var k := 0.34 * clampf(h * 0.5, 0.7, 1.5) * smoothstep(0.0, 0.15, t) * (1.0 - smoothstep(segundos - 0.3, segundos, t))
				return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, 0.5 * sin(t * 3.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(cos(g), 0, sin(g)) * h * (0.24 + 0.10 * sin(i * 2.3)) + Vector3.UP * (h * (0.80 + 0.13 * sin(i * 1.3)) + 0.06 * sin(t * 2.4 + i))))
			Luz.soltar(o, p + Vector3.UP * h * 0.82, {"tex": "humo", "tapa": 0.85, "n": 9, "vida": 0.9, "dura": segundos, "color": [[0.0, Color(1.0, 0.99, 0.95, 0.0)], [0.2, Color(1.0, 0.99, 0.95, 0.75)], [1.0, Color(1.0, 0.99, 0.95, 0.0)]], "tam": [0.24, 0.50], "dir": Vector3.UP, "abre": 80.0, "vel": [0.1, 0.35], "r": h * 0.24})
			return true
		"frenado":                                                               # se le pega el barro, y con el barro, los pétalos
			Luz.soltar(o, p + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.9, "n": 9, "vida": 0.8, "dura": segundos, "color": RH.BARRO, "tam": [0.20, 0.42], "curva": "crece", "forma": "anillo", "r": clampf(h * 0.28, 0.3, 1.1), "dir": Vector3.UP, "abre": 40.0, "vel": [0.2, 0.6]})
			var de_sol: bool = quien.vivo.clase == "guardian"
			RH.sueltos(o, p, "PetaloS" if de_sol else "Petalo", 7, segundos, func(i: int, t: float, z: float) -> Array:
				var u := fposmod(t * 0.9 + z, 1.0)
				var g := TAU * i / 7.0 + t * 0.8
				return [Vector3(cos(g), 0, sin(g)) * clampf(h * 0.32, 0.36, 1.2) * (1.0 + 0.25 * u) + Vector3.UP * (0.08 + 0.45 * sin(PI * u)), 0.17 * sin(PI * u) * (1.0 - smoothstep(segundos - 0.2, segundos, t))])
			return true
		"marcado":                                                               # la corona de flores encima, y el abejorro que no lo suelta
			var m := RH.pieza("Mira")
			var a := RG.anima(o, p, segundos)
			a.add_child(m)
			m.top_level = true
			var b := RH.abejorro()
			a.add_child(b)
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if not is_instance_valid(o):
					return
				var t := f * segundos
				var k := smoothstep(0.45, 0.65, t) * (1.0 - smoothstep(segundos - 0.25, segundos, t))
				m.global_position = (o as Node3D).global_position + Vector3.UP * (h + 0.62 + 0.05 * sin(t * 4.0))
				RG._de_cara(m)
				m.basis = m.basis.orthonormalized() * Basis(Vector3.BACK, t * 0.7) * Basis.from_scale(Vector3.ONE * 0.80 * maxf(0.001, k * (1.0 + 0.10 * sin(t * 7.0))))
				var g := t * 2.7
				b.position = Vector3(cos(g), 0.10 * sin(t * 5.0), sin(g)) * clampf(h * 0.42, 0.55, 1.4) + Vector3.UP * h * 0.86
				b.rotation = Vector3(0.0, -g, 0.18)
				b.scale = Vector3.ONE * maxf(0.001, k)
				RH._aletea(b, t)
			return true
	return false


## Lo que salta del que recibe su golpe de agua o de naturaleza (lanzador.gd). false: no es ella, o es otro elemento.
static func impacto(e: Node, p: Vector3, critico: bool, calidad: int, elemento: String, quien) -> bool:
	if not es_ella(quien) or not elemento in ["agua", "hielo", "naturaleza", "tierra"]:
		return false
	if calidad >= 3 or (calidad == 2 and not critico) or not is_instance_valid(e) or not e.is_inside_tree() or e.get_tree().get_node_count_in_group("chispas_astra") >= (4 if calidad == 0 else 2):
		return true
	var agua := elemento in ["agua", "hielo"]
	if agua:
		RH.gotas(e, p, 9 if critico else 5, 3.4, 0.15)
	RH.petalos(e, p, 9 if critico else 5, 0.6, 0.8, 1.0)
	var c := Color(0.74, 0.96, 1.0) if agua else Color(1.0, 0.78, 0.62)
	Luz.destello(e, p, 1.5 if critico else 0.9, 0.16, c)
	Luz.aro(e, p, Vector3.UP, 0.15, 1.5 if critico else 1.0, 0.28, Color(c, 0.85)).add_to_group("chispas_astra")
	return true


## Mientras carga (lanzador.gd): se le abre una ronda de florcitas alrededor, una por una, y cuando está completa, la suelta. Sube el polen.
static func carga(e: Node, quien: Node3D, segundos: float, c: Color) -> Array:
	var p := quien.global_position
	var L := []
	for i in 12:
		var g := TAU * i / 12.0
		L.append([Vector3(sin(g), 0, cos(g)) * 1.18, segundos * 0.80 * i / 12.0, 0.26 + 0.06 * (i % 2)])
	var nodos := [Luz.marca(e, p + Vector3.UP * 0.05, 1.25, segundos, Color(c, 0.75), "anillo", 1.2), Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 22, "vida": 0.9, "dura": segundos, "color": [[0.0, Color(c, 0.0)], [0.2, Color(c.lerp(SOL, 0.4), 1.0)], [1.0, Color(c.lerp(Color.WHITE, 0.5), 0.0)]],
		"tam": [0.08, 0.20], "forma": "anillo", "r": 1.1, "hueco": 0.6, "dir": Vector3.UP, "abre": 6.0, "vel": [1.0, 2.2]})]
	for k in 2:
		nodos.append(RH.muchas(e, p, ["Florcita0", "Florcita1"][k], 6, segundos + 0.15, func(i: int, t: float) -> Transform3D:
			var w: Array = L[i * 2 + k]
			var s: float = RG._brota(t - float(w[1]), segundos + 0.15 - float(w[1]), 0.22, 0.15) * float(w[2])
			return Transform3D(Basis(Vector3.UP, i * 1.7 + t * 0.6) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), (w[0] as Vector3) + Vector3.UP * 0.06)))
	return nodos


# ------------------------------------------------------------------ ayudas

static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	RH._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return RH._suelo(ctx, p)


static func _pecho(ctx: Dictionary, lejos: float) -> Vector3:                # el pecho del que recibe; sin nadie adelante, un punto a esa distancia
	var o = ctx["principal"]
	if o != null and is_instance_valid(o):
		return Leon._pecho_de(o)
	return (ctx["quien"] as Node3D).global_position + (ctx["dir"] as Vector3) * lejos + Vector3.UP * 1.0


static func _alto(o: Node3D) -> float:
	return Leon._pecho_de(o, 1.0).y - o.global_position.y


## Un trazo de luz que sale disparado y se apaga: la cola corre detrás de la punta.
static func _trazo(e: Node, de: Vector3, a: Vector3, ancho: float, dur: float, color: Color, nucleo := Color(1, 1, 1), llega := 0.35) -> void:
	var n := RG.anima(e, de, dur)
	var h := Luz.Haz.new(color, nucleo)
	n.add_child(h)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		h.apuntar(de.lerp(a, smoothstep(0.35, 1.0, f) * 0.92), de.lerp(a, minf(1.0, f / llega)), ancho * (1.0 - 0.6 * f), 1.0 - smoothstep(0.55, 1.0, f))


## Un reventón de girasol: pétalos dorados, polen y un aro.
static func _reventon(e: Node, p: Vector3, d: Vector3, k: float, n := 12) -> void:
	Luz.destello(e, p, 1.4 * k, 0.18, Color(1.0, 0.94, 0.70))
	Luz.aro(e, p, d, 0.25 * k, 1.5 * k, 0.32, Color(SOL, 0.95))
	RH.petalos(e, p, n, 0.95 * k, 0.8, 1.2, GIRASOL, 0.20 + 0.04 * k)
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.3, "n": int(10 + 8 * k), "vida": 0.55, "color": RH.POLEN, "tam": [0.08, 0.20], "forma": "bola", "r": 0.15 * k, "afuera": true, "vel": [1.6 * k, 4.2 * k], "freno": 3.0, "grav": Vector3(0, -2.0, 0)})


## Los girasoles que se levantan del suelo mirando hacia un lado. L: [[lugar, hacia dónde, cuándo, tamaño]].
static func _girasoles(e: Node, p: Vector3, L: Array, dur: float, saluda := 0.0) -> void:
	RH.muchas(e, p, "GirasolP", L.size(), dur, func(i: int, t: float) -> Transform3D:
		var w: Array = L[i]
		var s := t - float(w[2])
		var k: float = RG._brota(s, dur - float(w[2]), 0.26, 0.32) * float(w[3])
		var d: Vector3 = w[1]
		return Transform3D(Basis(Vector3.UP, atan2(d.x, d.z) + 0.10 * sin(t * 1.6 + i)) * Basis(Vector3.RIGHT, 0.05 * sin(t * 2.1 + i) + saluda * maxf(0.0, sin(t * TAU - 1.2)) * 0.22 + 0.4 * exp(-maxf(0.0, s) * 5.0) * sin(maxf(0.0, s) * 16.0)) * Basis.from_scale(Vector3(minf(k, float(w[3])), k, minf(k, float(w[3]))) if k > 0.002 else Vector3.ONE * 0.001), w[0]))


## El tutor en el aire, girando sobre sí mismo como taladro.
static func _lanza(ctx: Dictionary, de: Vector3, a: Vector3, dur: float, tam: float, mat: Material = null) -> void:
	var e: Node = ctx["escena"]
	var n := RG.anima(e, de, dur)
	var l := RH.pieza("Tutor", mat)
	n.add_child(l)
	var h := Luz.Haz.new(SOL, CREMA)
	n.add_child(h)
	var d := (a - de).normalized()
	var x := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.98 else Vector3.RIGHT
	n.paso = func(m: Node3D, f: float, _dt: float) -> void:
		var p := de.lerp(a, f)
		m.global_position = p
		l.basis = Basis(x, d.cross(x), d) * Basis(Vector3.BACK, f * dur * 20.0) * Basis.from_scale(Vector3.ONE * tam)
		h.apuntar(p - d * minf(2.4, p.distance_to(de)), p + d * 0.6 * tam, 0.10 * tam, 0.70)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.3, "n": 26, "vida": 0.4, "dura": dur, "color": RH.POLEN, "tam": [0.08, 0.18], "r": 0.10, "vel": [0.2, 0.8]})


# ================================================================== GUARDIANA

## La paloma: el pinchazo entero, de la punta del tutor hasta la punta de la cola.
func estocada(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var de: Vector3 = (ctx["quien"] as Node3D).global_position + Vector3.UP * 1.05 + d * 0.7
	var a: Vector3 = de + d * (float(ctx["mec"].get("alcance", 3)) - 0.5)
	_trazo(e, de, a, 0.16, 0.30, SOL, CREMA)
	for i in 2:
		_tras(ctx, 0.03 + 0.04 * i, func() -> void: Luz.aro(e, de.lerp(a, 0.35 + 0.45 * i), d, 0.12, 0.62 - 0.12 * i, 0.28, Color(CREMA if i else SOL, 0.85)))
	_tras(ctx, 0.07, func() -> void: _reventon(e, a, d, 0.62, 9))


## La siega: una vuelta entera a la altura de los tobillos. Vuela el pasto, y con el pasto, todos.
func barrido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Vector3 = q.global_position
	Leon.arco(e, o + Vector3.UP * 0.34, ctx["dir"], 1.4, 2.6, TAU * 1.02, 0.46, SOL, 0.0, 0.42)
	Leon.arco(e, o + Vector3.UP * 0.22, ctx["dir"], 1.1, 2.3, TAU * 1.02, 0.40, HOJA, 0.0, 0.16)
	Luz.onda(e, o + Vector3.UP * 0.06, 0.6, 2.7, 0.42, Color(HOJA, 0.85))
	for c in 2:                                                                  # lo cortado sale en rueda, a ras del suelo
		RH.sueltos(e as Node3D, o, ["Hoja", "PetaloS"][c], 16, 0.95, func(i: int, t: float, z: float) -> Array:
			var s := t - 0.010 * i
			var u := clampf(s / 0.85, 0.0, 1.0)
			var g := TAU * i / 16.0 + 1.1 * u + c * 0.2
			return [Vector3(cos(g), 0, sin(g)) * lerpf(1.0, 2.9, 1.0 - pow(1.0 - u, 2.2)) + Vector3.UP * (0.15 + (0.55 + 0.5 * z) * sin(PI * minf(1.0, u * 1.15))), (0.24 + 0.10 * z) * smoothstep(0.0, 0.05, s) * (1.0 - smoothstep(0.75, 1.0, u))])
	Leon.polvo(e, o, 1.6, 12, 0.35, 0.45)


## El pinchazo que atraviesa a todos: por donde pasa se levantan girasoles a los dos lados, a mirar.
func lanzazo_largo(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 6))
	var o: Vector3 = (ctx["quien"] as Node3D).global_position
	var de: Vector3 = o + Vector3.UP * 1.05 + d * 0.7
	var a: Vector3 = de + d * (largo - 0.6)
	_trazo(e, de, a, 0.25, 0.42, SOL, CREMA)
	var x := d.cross(Vector3.UP).normalized()
	var L := []
	for i in 8:
		var sg := 1.0 if i % 2 else -1.0
		L.append([_suelo(ctx, o + d * (1.5 + (largo - 1.7) * (i / 2) / 3.0) + x * sg * 0.85) - o, (x * -sg - d * 0.35).normalized(), 0.05 + 0.04 * (i / 2), 0.62])
	_girasoles(e, o, L, 1.35)
	for i in 4:
		_tras(ctx, 0.03 * i, func() -> void: Luz.aro(e, de.lerp(a, (i + 0.6) / 4.0), d, 0.15, 0.80, 0.32, Color(SOL if i % 2 else CREMA, 0.85)))
	Luz.franja(e, _suelo(ctx, de) + Vector3.UP * 0.04, _suelo(ctx, a) + Vector3.UP * 0.04, 0.9, 0.7, Color(SOL, 0.5))
	_tras(ctx, 0.12, func() -> void: _reventon(e, a, d, 0.8))


## La tira con todo el cuerpo. Se clava, y como es un tutor de planta, prende: le salen flores al pie. Después el abejorro se la lleva de vuelta (eso lo hace su animación).
func lanza_arrojadiza(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var a := _pecho(ctx, float(ctx["mec"].get("alcance", 9)))
	var de: Vector3 = q.vivo.lugar("DedosI").origin
	var t := maxf(0.08, float(ctx["t_impacto"]))
	_lanza(ctx, de, a, t, 1.05)
	Luz.aro(e, de + (a - de).normalized() * 0.6, a - de, 0.15, 0.9, 0.3, Color(CREMA, 0.8))
	_tras(ctx, t, func() -> void:
		_reventon(e, a, a - de, 1.05, 16)
		Luz.aro(e, a, a - de, 0.2, 1.4, 0.40, Color(ROSA, 0.85))
		_prende(ctx, _suelo(ctx, a) + (a - de).normalized() * Vector3(0.45, 0, 0.45), a - de))


## El tutor clavado en el suelo un ratito, con flores al pie.
static func _prende(ctx: Dictionary, p: Vector3, hacia: Vector3) -> void:
	var e: Node = ctx["escena"]
	var a := RG.anima(e, p, 0.95)
	var l := RH.pieza("Tutor")
	a.add_child(l)
	var d := Vector3(hacia.x, 0.0, hacia.z).normalized()
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.95
		var baja := (d * 0.45 - Vector3.UP).normalized()                          # la punta hacia abajo
		var x := Vector3.UP.cross(d).normalized()
		l.basis = Basis(x, baja.cross(x), baja) * Basis(Vector3.RIGHT, 0.16 * exp(-t * 6.0) * sin(t * 40.0)) * Basis.from_scale(Vector3.ONE * maxf(0.001, 1.0 - smoothstep(0.78, 0.95, t)))
		l.position = -baja * 1.02
	RH.terrones(e, p, 7, 3.0, 0.15)
	RH.florecen(e, p, [[Vector3(0.25, 0, 0.1), 0.10, 0.34], [Vector3(-0.2, 0, 0.22), 0.16, 0.28], [Vector3(0.05, 0, -0.28), 0.22, 0.32], [Vector3(-0.34, 0, -0.12), 0.27, 0.24]], 1.5)


## La lanza de oro: atraviesa la fila entera, y detrás le va naciendo un camino de girasoles.
func lanza_del_guardian(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 10))
	_tras(ctx, float(ctx["mec"].get("retraso", 0.2)), func() -> void:
		var de: Vector3 = q.vivo.lugar("DedosI").origin
		var o: Vector3 = q.global_position
		var a: Vector3 = o + d * largo + Vector3.UP * 1.0
		var ida := 0.30
		_lanza(ctx, de, a, ida, 1.75, RG.luz_de(SOL, Color(1.0, 0.98, 0.80)))
		_trazo(e, de, a, 0.34, 0.50, SOL, Color(1, 0.98, 0.86), 0.6)
		Luz.relampago(e, de + d, SOL, 2.4, 7.0, 0.35)
		var x := d.cross(Vector3.UP).normalized()
		var L := []
		for i in 12:
			var sg := 1.0 if i % 2 else -1.0
			L.append([_suelo(ctx, o + d * (1.4 + largo * 0.88 * (i / 2) / 5.0) + x * sg * (0.80 + 0.12 * (i % 3))) - o, (x * -sg - d * 0.4).normalized(), ida * (i / 2) / 6.0, 0.82 + 0.10 * (i % 3)])
		_girasoles(e, o, L, 1.9)
		for i in 6:
			_tras(ctx, ida * i / 6.0, func() -> void:
				var p := _suelo(ctx, o + d * (1.4 + largo * 0.88 * i / 6.0))
				Luz.aro(e, p + Vector3.UP * 1.0, d, 0.2, 1.15, 0.36, Color(SOL, 0.85))
				RH.petalos(e, p + Vector3.UP * 0.6, 6, 0.9, 1.0, 1.3, GIRASOL))
		_tras(ctx, ida, func() -> void:
			_reventon(e, a, d, 1.5, 22)
			_prende(ctx, _suelo(ctx, a), d)))


## Tres girasoles dan vueltas alrededor del amigo, siempre mirando para afuera: lo que le pase, lo recibe ella.
func cubrir_aliado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx.get("aliado", null)
	if o == null or not is_instance_valid(o):
		o = q
	var dur := float(ctx["mec"].get("duracion", 5))
	var p: Vector3 = (o as Node3D).global_position
	RH.petalos(e, p + Vector3.UP * 0.8, 14, 1.3, 0.9, 1.4, GIRASOL)
	Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.8, 0.45, SOL)
	RH.muchas(o, p, "Girasol", 3, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 3.0 + t * 1.5
		var k := smoothstep(0.0, 0.25, t - 0.05 * i) * (1.0 - smoothstep(dur - 0.35, dur, t)) * (0.98 + 0.05 * sin(t * 5.0 + i))
		return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.BACK, t * 0.9 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(sin(g), 0, cos(g)) * 1.12 + Vector3.UP * (0.95 + 0.07 * sin(t * 3.0 + i * 2.0))))
	RH.polen(o, p + Vector3.UP * 0.2, 1.1, 9, maxf(0.1, dur - 0.9))


## Nadie pasa: a los lados del suyo se levantan otros cuatro girasoles, hombro con hombro, y todos miran al que viene.
func muro_de_escudos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 4))
	var k0: float = Leon._porte(q)
	var orden := [-1.0, 1.0, -2.0, 2.0]
	var angulo := func(i: int) -> float: return q.vivo.global_rotation.y - float(orden[i]) * 0.60
	RH.muchas(q, q.global_position, "GirasolP", 4, dur, func(i: int, t: float) -> Transform3D:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return RH._nada()
		var s := t - 0.10 - 0.07 * i
		var k: float = RG._brota(s, dur - 0.10 - 0.07 * i, 0.24, 0.35) * 1.10 * k0
		var g: float = angulo.call(i)
		var golpe := 0.10 * sin(t * 13.0 + i * 2.0) * exp(-fposmod(t * 0.8 + i * 0.3, 1.0) * 5.0)      # aguantan los golpes
		return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, 0.05 * sin(t * 2.0 + i) - golpe) * Basis.from_scale(Vector3(minf(k, 1.10 * k0), k, minf(k, 1.10 * k0)) if k > 0.002 else Vector3.ONE * 0.001), Vector3(sin(g), 0, cos(g)) * 1.38 * k0))
	for i in 4:
		_tras(ctx, 0.12 + 0.07 * i, func() -> void:
			var g: float = angulo.call(i)
			RH.terrones(e, q.global_position + Vector3(sin(g), 0, cos(g)) * 1.38 * k0, 5, 2.8, 0.13)
			RH.petalos(e, q.global_position + Vector3(sin(g), 0, cos(g)) * 1.38 * k0 + Vector3.UP * k0, 4, 0.6, 0.6, 1.1, GIRASOL))
	Leon.arco(e, q.global_position + Vector3.UP * 0.10, Leon._frente(q), 1.4 * k0, 2.0 * k0, 2.4, 0.5, SOL, 0.0, 0.4)


## El caderazo: con todo lo que tiene atrás, que no es poco. Le salen pétalos hasta por donde no tenía.
func embate_de_escudo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p: Vector3 = q.global_position + d * 1.25 + Vector3.UP * 0.85
	_reventon(e, p, d, 1.25, 20)
	Luz.aro(e, p + d * 0.4, d, 0.25, 1.3, 0.42, Color(ROSA, 0.9))
	Kit.texto(e, p + Vector3.UP * 0.9, "¡POM!", Color(1.0, 0.86, 0.40), 44, 0.6)
	for k in 3:                                                                  # tres abanicos de pipas que salen de la flor
		var x := d.rotated(Vector3.UP, (k - 1) * 0.52)
		RH.muchas(e, p, "Pipa", 5, 0.34, func(i: int, t: float) -> Transform3D:
			var u := t / 0.34
			var dd := (x.rotated(Vector3.UP, (i - 2) * 0.10) + Vector3.UP * (0.10 * sin(i * 2.0))).normalized()
			return Transform3D(Basis.looking_at(-dd, Vector3.UP) * Basis(Vector3.BACK, t * 30.0) * Basis.from_scale(Vector3.ONE * 0.42 * (1.0 - smoothstep(0.7, 1.0, u))), dd * 2.3 * u))
	Luz.onda(e, q.global_position + d * 0.8 + Vector3.UP * 0.06, 0.3, 2.3, 0.40, SOL)
	Leon.polvo(e, q.global_position + d * 0.5, 1.2, 12, 0.35, 0.45)


## Planta un girasol que crece hasta hacer sombra: al que se mete debajo se le pasa todo. Los chicos de la orilla lo miran.
func fortin(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 4))
	var dur := float(mec.get("duracion", 6))
	var o: Vector3 = q.global_position
	var fr: Vector3 = Leon._frente(q)
	var p := _suelo(ctx, o - fr * 0.75 - fr.cross(Vector3.UP) * 1.15)           # atrás y a su izquierda: no la atraviesa y no le tapa la cara
	_tras(ctx, 0.14, func() -> void:
		var a := RG.anima(e, p, dur)
		var w := RH.pieza("Sombra")
		a.add_child(w)
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var sube: float = RG._brota(t, dur, 0.44, 0.40)
			var abre: float = RG._brota(t - 0.18, dur - 0.18, 0.46, 0.55)
			var x := minf(sube * 2.0, lerpf(0.16, 1.0, minf(1.0, abre)) + 0.25 * maxf(0.0, abre - 1.0))
			w.scale = Vector3(x, sube, x) * 1.32 if sube > 0.002 else Vector3.ONE * 0.001
			w.rotation = Vector3(0.04 * sin(t * 1.7) - 0.05 * fr.z, t * 0.10, 0.04 * cos(t * 1.4) + 0.05 * fr.x)
		RH.terrones(e, p, 11, 3.6, 0.18)
		Luz.soltar(e, p + Vector3.UP * 2.6, {"tex": "destello", "tapa": 0.3, "n": 22, "vida": 1.8, "dura": dur - 1.0, "color": RH.POLEN, "tam": [0.08, 0.18], "forma": "anillo", "r": 1.6, "hueco": 0.1, "dir": Vector3.DOWN, "abre": 14.0, "vel": [0.6, 1.2]}))
	_tras(ctx, 0.24, func() -> void: Luz.onda(e, o + Vector3.UP * 0.06, 0.4, r + 0.2, 0.55, SOL))
	Luz.marca(e, o + Vector3.UP * 0.05, r, dur, Color(SOL, 0.55), "anillo", 0.12)
	Luz.mancha(e, o + Vector3.UP * 0.03, r, dur, Color(0.55, 0.80, 0.34, 0.22))
	var L := []
	for i in 10:
		var g := TAU * (i + 0.5) / 10.0 + atan2(fr.x, fr.z)
		var d := Vector3(sin(g), 0, cos(g))
		L.append([_suelo(ctx, o + d * (r - 0.30)) - o, -d, 0.30 + 0.05 * i, 0.62 + 0.08 * (i % 2)])
	_girasoles(e, o, L, dur, 1.0)
	RH.florecen(e, o, RH._en_rueda(ctx, o, r * 0.85, 18, 0.4, 0.12, [0.18, 0.30]), dur, ["Florcita2", "Florcita1", "Florcita2"])
	for i in int(dur) - 1:                                                       # cada segundo una ola mansa que llega hasta el borde y cura
		_tras(ctx, 1.0 + i, func() -> void:
			Luz.onda(e, o + Vector3.UP * 0.06, 0.3, r, 0.9, Color(SOL, 0.6))
			RH.polen(e as Node3D, o + Vector3.UP * 0.2, r * 0.75, 12)
			RH.petalos(e, p + Vector3.UP * 2.7, 5, 1.6, 0.1, 1.9, ["PetaloS"]))


## El palo de mayo: seis cintas que dan la vuelta, y en la punta de cada una, un abejorro. ¡Todos a la ronda!
func bandera_del_bando(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 4))
	var dur := float(mec.get("duracion", 10))
	var p := _suelo(ctx, ctx["punto"])
	var fr: Vector3 = ctx["dir"]
	var a := RG.anima(e, p, dur)
	var palo := RH.pieza("Mayo")
	a.add_child(palo)
	palo.rotation.y = atan2(-fr.x, -fr.z)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var cae := minf(1.0, t / 0.16)
		palo.position.y = 4.0 * (1.0 - cae) * (1.0 - cae) - 3.6 * smoothstep(dur - 0.3, dur, t)
		palo.rotation.z = 0.10 * exp(-maxf(0.0, t - 0.16) * 5.0) * sin(maxf(0.0, t - 0.16) * 24.0)
		palo.scale = Vector3.ONE * (1.0 + 0.02 * sin(t * 5.0))
	var N := 9                                                                    # tramos por cinta
	var punto := func(c: int, u: float, t: float) -> Vector3:                    # la cinta c, a la fracción u de su largo
		var abre := smoothstep(0.20, 0.75, t) * (1.0 - smoothstep(dur - 0.45, dur - 0.1, t))
		var g := TAU * c / 6.0 + 1.25 * t - 0.95 * u * abre
		var rr := 0.07 + (1.75 + 0.18 * sin(t * 1.9 + c)) * pow(u, 1.15) * abre
		var y := lerpf(2.52 - 1.55 * u, 2.52 - 1.15 * u + 0.16 * sin(t * 4.2 + c * 1.3 - u * 5.0) * u - 0.30 * sin(PI * u), abre)
		return Vector3(cos(g) * rr, y - 3.6 * smoothstep(dur - 0.3, dur, t), sin(g) * rr)
	for k in 3:
		RH.muchas(e, p, ["CintaR", "CintaS", "CintaV"][k], N * 2, dur, func(i: int, t: float) -> Transform3D:
			if t < 0.16:
				return RH._nada()
			var c := k + 3 * (i / N)
			var j := i % N
			var p0: Vector3 = punto.call(c, float(j) / N, t)
			var p1: Vector3 = punto.call(c, float(j + 1) / N, t)
			var x := p1 - p0
			var lado := Vector3(-x.z, 0.0, x.x)
			lado = lado.normalized() if lado.length() > 0.001 else Vector3.RIGHT
			return Transform3D(Basis(x * 1.04, x.normalized().cross(lado).rotated(x.normalized(), 0.5 * sin(t * 3.0 + j * 0.7 + c)), lado), p0))
	var donde := func(i: int, t: float) -> Transform3D:
		var q0: Vector3 = punto.call(i, 1.0, t)
		var q1: Vector3 = punto.call(i, 1.0, t + 0.03)
		var d := Vector3(q1.x - q0.x, 0.0, q1.z - q0.z)
		d = d.normalized() if d.length() > 0.0005 else Vector3.FORWARD
		return Transform3D(Basis(Vector3.UP.cross(d).normalized(), Vector3.UP, d) * Basis.from_scale(Vector3.ONE * maxf(0.001, 1.35 * smoothstep(0.35, 0.6, t) * (1.0 - smoothstep(dur - 0.5, dur - 0.2, t)))), q0 + Vector3.UP * 0.14)
	RH.muchas(e, p, "Abeja", 6, dur, donde)
	for sg: float in [1.0, -1.0]:
		RH.muchas(e, p, "AbejaAD" if sg > 0.0 else "AbejaAI", 6, dur, func(i: int, t: float) -> Transform3D: return (donde.call(i, t) as Transform3D) * Transform3D(Basis(Vector3.BACK, sg * (0.15 + 0.75 * sin(t * 83.0 + i))), Vector3(0.04 * sg, 0.088, 0.0)))
	_tras(ctx, 0.16, func() -> void:
		RH.terrones(e, p, 9, 3.0, 0.16)
		Leon.polvo(e, p, 0.8, 10, 0.4, 0.45)
		RH.petalos(e, p + Vector3.UP * 2.6, 22, 1.9, 0.5, 2.0, ["Petalo", "PetaloS", "PetaloC"])
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r + 0.2, 0.6, SOL)
		Luz.marca(e, p + Vector3.UP * 0.05, r, dur - 0.2, Color(ROSA.lerp(SOL, 0.5), 0.60), "anillo", 0.15)
		Luz.relampago(e, p + Vector3.UP * 1.4, SOL, 1.8, 6.0, 0.4))
	var B := []
	for i in 34:
		var g := TAU * i / 34.0
		B.append([_suelo(ctx, p + Vector3(sin(g), 0, cos(g)) * (r - 0.06)) - p, 0.25 + 0.012 * i, 0.18 + 0.05 * (i % 3)])
	RH.florecen(e, p, B, dur, ["Florcita0", "Florcita1", "Florcita2"])
	for i in int(dur / 2.0):
		_tras(ctx, 1.5 + 2.0 * i, func() -> void: RH.petalos(e, p + Vector3.UP * 2.6, 9, 2.2, 0.3, 2.0, ["Petalo", "PetaloS", "PetaloC"]))


static func _boquita(q: Node3D) -> Vector3:
	return RH._boquita(q)


## El chiflido con dos dedos, de los que paran micros. Los aros le llegan de frente, y detrás de los aros, el abejorro.
func silbato(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var a := _pecho(ctx, 3.0) + Vector3.UP * 0.2
	for i in 5:
		_tras(ctx, 0.10 + 0.055 * i, func() -> void:
			var de := _boquita(q)
			var d := (a - de).normalized()
			Luz.aro(e, de + d * (0.15 + 0.10 * i), d, 0.10, 0.45 + 0.10 * i, 0.30, Color(CREMA, 0.95))
			for k in 4:
				var u := (k + 1) / 4.0
				_tras(ctx, 0.22 * u, func() -> void: Luz.aro(e, de.lerp(a, u), a - de, 0.12 + 0.22 * u, 0.30 + 0.42 * u, 0.24, Color(SOL if i % 2 else ROSA, 0.9))))
	_tras(ctx, 0.08, func() -> void:
		var de := _boquita(q) + Vector3.UP * 0.55
		var n := RG.anima(e, de, 0.30)
		var b := RH.abejorro()
		n.add_child(b)
		n.paso = func(m: Node3D, f: float, _dt: float) -> void:
			var u := f * f
			m.global_position = de.lerp(a, u) + Vector3.UP * 0.5 * sin(PI * f)
			b.rotation = Vector3(0.6 * f, atan2(a.x - de.x, a.z - de.z), 0.3 * sin(f * 20.0))
			b.scale = Vector3.ONE * 1.4
			RH._aletea(b, f * 0.3)
		Luz.soltar_en(n, Vector3.ZERO, {"tex": "destello", "tapa": 0.3, "n": 14, "vida": 0.3, "dura": 0.3, "color": RH.POLEN, "tam": [0.06, 0.14], "r": 0.05, "vel": [0.1, 0.4]}))
	_tras(ctx, 0.36, func() -> void: _reventon(e, a, a - q.global_position, 0.75, 8))


## El aro: la flor va rodando adelante (la lleva su animación) y todo lo que toca se llena de pétalos.
func persecucion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var x := d.cross(Vector3.UP).normalized()
	var dur := 0.46
	for i in 7:
		_tras(ctx, dur * i / 7.0, func() -> void:
			var p: Vector3 = q.global_position
			RH.petalos(e, p + d * 0.6 + Vector3.UP * 0.35, 5, 0.7, 0.8, 1.2, ["PetaloS"])
			RH.terrones(e, p + d * 0.5, 3, 2.2, 0.10, -d * 0.8, 0.7)
			var L := []
			for k in 2:
				L.append([_suelo(ctx, p + x * (0.35 if k else -0.35) - d * randf_range(0.0, 0.4)) - p, 0.06 * k, randf_range(0.18, 0.30)])
			RH.florecen(e, p, L, 1.5, ["Florcita2"]))
	for s: float in [-1.0, 1.0]:
		var o: Vector3 = q.global_position
		_tras(ctx, 0.05, func() -> void: Luz.franja(e, _suelo(ctx, o + x * s * 0.30) + Vector3.UP * 0.04, _suelo(ctx, o + x * s * 0.30 + d * 3.5) + Vector3.UP * 0.04, 0.22, 0.8, Color(SOL, 0.5)))
	_tras(ctx, maxf(0.10, float(ctx["t_impacto"])), func() -> void:
		var p := _pecho(ctx, 1.4)
		_reventon(e, p, d, 1.1, 16)
		Luz.aro(e, p, d, 0.3, 1.5, 0.34, Color(CREMA, 0.95)))


## La cadena de margaritas sale volando como platillo, le cae encima y se le aprieta: con flores, pero no se suelta.
static func _guirnalda(ctx: Dictionary, o: Node3D, de: Vector3, vuela: float, dur: float, alto: float, gira := 1.0) -> void:
	var e: Node = ctx["escena"]
	var h := _alto(o)
	var r := clampf(h * 0.36, 0.42, 1.5) / 0.40                              # justo alrededor de su cuerpo
	var a := RG.anima(e, de, vuela + dur)
	var w := RH.pieza("Guirnalda")
	a.add_child(w)
	var ulti := [o.global_position]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (vuela + dur)
		if is_instance_valid(o):
			ulti[0] = o.global_position
		var fin: Vector3 = ulti[0] + Vector3.UP * h * alto
		if t < vuela:
			var u := t / vuela
			n.global_position = de.lerp(fin + Vector3.UP * h * 0.75, u) + Vector3.UP * sin(PI * u) * 0.5
			w.basis = Basis(Vector3.UP, t * 30.0 * gira) * Basis(Vector3.RIGHT, 0.35 * (1.0 - u)) * Basis.from_scale(Vector3.ONE * lerpf(0.7, r * 1.2, u))
			return
		var s := t - vuela
		var baja := minf(1.0, s / 0.10)
		var va := smoothstep(dur - 0.22, dur, s)
		n.global_position = fin + Vector3.UP * (h * 0.75 * (1.0 - baja) + 0.02 * sin(s * 9.0) + 0.5 * va)
		var ap := r * (1.0 + 0.20 * exp(-s * 9.0) * cos(s * 34.0) + 0.03 * sin(s * 8.0)) * (1.0 - 0.9 * va)
		w.basis = Basis(Vector3.UP, (vuela * 30.0 + 2.0 * (1.0 - exp(-s * 5.0))) * gira) * Basis(Vector3.RIGHT, 0.07 * sin(s * 7.0)) * Basis.from_scale(Vector3(ap, r * 0.95 * (1.0 - 0.9 * va), ap))


func esposas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var dur := float(ctx["mec"]["estado"]["s"])
	_guirnalda(ctx, o, q.vivo.lugar("DedosI").origin, 0.16, dur, 0.42)
	_tras(ctx, 0.07, func() -> void:
		if is_instance_valid(o):
			_guirnalda(ctx, o, q.vivo.lugar("DedosI").origin, 0.18, dur - 0.09, 0.22, -1.0))
	_tras(ctx, 0.26, func() -> void:
		if is_instance_valid(o):
			RH.petalos(e, (o as Node3D).global_position + Vector3.UP * 0.6, 14, 1.0, 1.0, 1.3, ["PetaloC", "Petalo"])
			Luz.onda(e, (o as Node3D).global_position + Vector3.UP * 0.06, 0.3, 1.5, 0.4, CREMA))


## Dibuja la ronda en la tierra con la punta del tutor, y donde pasó la raya se paran los girasoles a mirar al que quedó adentro. La firma con un golpe de flor.
func redada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var r := float(ctx["mec"].get("radio", 4))
	var o: Vector3 = q.global_position
	var fr: Vector3 = Leon._frente(q)
	var g0 := atan2(fr.x, fr.z)
	Luz.onda(e, o + Vector3.UP * 0.08, 0.4, r + 0.2, 0.50, Color(SOL, 0.9))
	_tras(ctx, 0.12, func() -> void: Luz.onda(e, o + Vector3.UP * 0.10, 0.4, r + 0.2, 0.60, Color(ROSA, 0.8)))
	var B := []
	for i in 36:
		var g := g0 + 0.35 + TAU * i / 36.0
		B.append([_suelo(ctx, o + Vector3(sin(g), 0, cos(g)) * (r - 0.05)) - o, 0.05 + 0.013 * i, 0.20 + 0.05 * (i % 2)])
	RH.florecen(e, o, B, 2.3, ["Florcita1", "Florcita1", "Florcita2"])
	Luz.marca(e, o + Vector3.UP * 0.05, r, 2.1, Color(SOL, 0.65), "anillo", 0.5)
	var L := []
	for i in 9:
		var g := g0 + 0.35 + TAU * i / 9.0
		var d := Vector3(sin(g), 0, cos(g))
		L.append([_suelo(ctx, o + d * r * 0.86) - o, -d, 0.10 + 0.052 * i, 0.98])
	_girasoles(e, o, L, 2.1, 0.0)
	for i in 9:
		_tras(ctx, float(L[i][2]), func() -> void: RH.terrones(e, o + (L[i][0] as Vector3), 3, 2.4, 0.13, Vector3.ZERO, 0.8))
	_tras(ctx, 0.79, func() -> void:
		var p := _suelo(ctx, q.global_position + Leon._frente(q) * 0.95)
		Leon.grietas(e, p, 1.4, 7, Color(1.0, 0.84, 0.40, 1.0), 1.4)
		_reventon(e, p + Vector3.UP * 0.25, Vector3.UP, 1.2, 18)
		RH.terrones(e, p, 10, 3.8, 0.17)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.2, r, 0.5, SOL))


## «¡Sentado!» Y queda plantado, de verdad: un macetero le sale de abajo, lo llena de tierra y le deja una margarita en la cabeza.
func orden_de_arresto(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var dur := float(ctx["mec"]["estado"]["s"])
	var h := _alto(o)
	var r := clampf(h * 0.36, 0.42, 1.5) / 0.47
	var al := clampf(h * 0.52, 0.6, 2.2) / 0.80
	var p: Vector3 = (o as Node3D).global_position
	var a := RG.anima(e, p, dur + 0.2)
	var ma := RH.pieza("Maceta")
	a.add_child(ma)
	var fl := RH.pieza("Mata1")
	a.add_child(fl)
	var ulti := [p]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (dur + 0.2)
		if is_instance_valid(o):
			ulti[0] = (o as Node3D).global_position
		n.global_position = ulti[0]
		var s := t - 0.14
		var sube := clampf(s / 0.16, 0.0, 1.0)
		var va := smoothstep(dur - 0.18, dur + 0.05, t)
		var ap := 0.16 * exp(-maxf(0.0, s - 0.14) * 8.0) * cos(maxf(0.0, s - 0.14) * 30.0) * float(s > 0.14)
		var forcejea := 0.07 * sin(t * 19.0) * maxf(0.0, sin(t * 2.6)) * (1.0 - va)
		ma.visible = s > 0.0
		ma.position = Vector3(0.0, -0.85 * al * (1.0 - sube) * (1.0 - sube) - 0.9 * al * va, 0.0)
		ma.rotation = Vector3(forcejea, 0.0, forcejea * 0.7)
		ma.scale = Vector3(r * (1.0 + ap), al * (1.0 - ap), r * (1.0 + ap))
		var k: float = RG._brota(t - 0.42, dur - 0.42, 0.34, 0.25) * clampf(h * 0.42, 0.55, 1.3)
		fl.position = Vector3(0.0, h - 0.06, 0.0)
		fl.rotation = Vector3(0.12 * sin(t * 4.0), t * 0.7, 0.14 * sin(t * 5.0) + forcejea * 3.0)
		fl.scale = Vector3.ONE * maxf(0.001, k)
	_tras(ctx, 0.15, func() -> void:
		RH.terrones(e, p, 14, 4.0, 0.18)
		Leon.grietas(e, p, 1.3, 7, Color(1.0, 0.70, 0.42, 1.0), 1.5)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.9, 0.45, SOL)
		Luz.marca(e, p + Vector3.UP * 0.05, 1.4, dur - 0.3, Color(1.0, 0.56, 0.32, 0.8), "anillo", 0.6)
		Kit.texto(e, p + Vector3.UP * (h + 0.95), "¡SENTADO!", Color(1.0, 0.86, 0.45), 42, 0.9))
	_tras(ctx, 0.45, func() -> void: RH.petalos(e, p + Vector3.UP * (h + 0.3), 9, 0.7, 0.6, 1.3, ["PetaloC", "Petalo"]))
	_tras(ctx, dur, func() -> void: RH.terrones(e, ulti[0], 10, 3.4, 0.16))


# ================================================================== RASTREADORA

static func _boca(q: Node3D) -> Vector3:
	return q.vivo.punta_arma()


## Lo que sale del arma además de la semilla: el fogonazo tibio, polen, agua de la regadera y un par de pétalos.
static func _fogon(e: Node, p: Vector3, d: Vector3, k := 1.0, flores := 3) -> void:
	Luz.destello(e, p + d * 0.16 * k, 1.10 * k, 0.10, Color(1.0, 0.92, 0.70))
	Luz.aro(e, p + d * 0.12 * k, d, 0.08 * k, 0.55 * k, 0.18, Color(ROSA, 0.85))
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.35, "n": int(6 + 5 * k), "vida": 0.22, "color": RH.POLEN, "tam": [0.12 * k, 0.28 * k], "dir": d, "abre": 20.0, "vel": [3.0 * k, 8.5 * k], "r": 0.04})
	Luz.soltar(e, p, {"tex": "gotita", "tapa": 1.0, "n": int(6 + 5 * k), "vida": 0.36, "color": Luz.GOTA, "tam": [0.09 * k, 0.20 * k], "dir": d, "abre": 24.0, "vel": [2.5 * k, 7.0 * k], "r": 0.05, "grav": Vector3(0, -7.0, 0)})
	Luz.soltar(e, p + d * 0.2, {"tex": "humo", "tapa": 0.85, "n": int(4 + 4 * k), "vida": 0.8, "color": NIEBLA, "tam": [0.20 * k, 0.46 * k], "curva": "crece", "dir": d + Vector3.UP * 0.25, "abre": 22.0, "vel": [0.7, 2.6 * k], "freno": 2.6, "gira": 50.0, "grav": Vector3(0, 0.4, 0)})
	Luz.relampago(e, p + d * 0.3, Color(1.0, 0.80, 0.50), 1.5 * k, 4.0 + 1.5 * k, 0.12)
	if flores > 0:
		var v := []
		for i in flores:
			v.append((d + Vector3(randf() - 0.5, randf() - 0.3, randf() - 0.5) * 0.9) * randf_range(1.6, 3.4) * k)
		RH.sueltos(e as Node3D, p, "Petalo", flores, 0.75, func(i: int, t: float, z: float) -> Array:
			var s := (1.0 - exp(-t * 3.4)) / 3.4
			return [(v[i] as Vector3) * s * 1.6 + Vector3.DOWN * 1.5 * t * t, 0.17 * k * (0.8 + 0.4 * z) * (1.0 - smoothstep(0.5, 0.75, t))])


## Lo que salta para el lado, rebota y se queda un ratito en el suelo: el sobre de semillas vacío, o la cáscara de la pipa.
static func _salta(e: Node, p: Vector3, d: Vector3, y: float, nombre := "Cascara", tam := 1.0) -> void:
	var x := d.cross(Vector3.UP).normalized()
	var v := x * randf_range(1.0, 1.9) + Vector3.UP * randf_range(2.4, 3.2) - d * randf_range(0.1, 0.8)
	var g := randf() * TAU
	var papel := nombre == "Sobre"                                              # el sobre es de papel: cae planeando
	var cae := (v.y + sqrt(v.y * v.y + 28.0 * maxf(0.05, p.y - y))) / 14.0 * (1.35 if papel else 1.0)
	RH.muchas(e, p, nombre, 1, 1.8, func(_i: int, t: float) -> Transform3D:
		var s := minf(1.0, t / cae)
		var pos := Vector3(v.x, 0, v.z) * minf(t, cae) + Vector3.UP * ((p.y - y - 0.03) * -s * s + v.y * cae * 0.62 * s * (1.0 - s))
		if papel:
			pos += x * 0.16 * sin(t * 8.0) * s * (1.0 - s) * 4.0
		if t > cae:
			var r := t - cae
			pos += Vector3(v.x, 0, v.z) * 0.30 * minf(r, 0.35) + Vector3.UP * maxf(0.0, (0.5 if papel else 1.3) * r - 7.0 * r * r)
		var e_ := tam * maxf(0.001, 1.0 - smoothstep(1.50, 1.8, t))
		var b := Basis(Vector3.UP, g + minf(t, cae + 0.3) * 6.0) * Basis(Vector3.RIGHT, lerpf(sin(t * 9.0) * 0.8 + t * 5.0, -PI * 0.5 if papel else 0.0, smoothstep(cae - 0.10, cae + 0.02, t)))
		return Transform3D(b * Basis.from_scale(Vector3.ONE * e_), pos))


## Una semilla que se ve pasar, con la raya de luz que deja. Devuelve lo que tarda. Donde pega, pétalos; si es el suelo, además sale una flor.
static func _tiro(e: Node, de: Vector3, a: Vector3, rapidez: float, k := 1.0, color := SOL, pega := true, bala := "Pipa") -> float:
	var d := a - de
	var largo := maxf(0.1, d.length())
	d /= largo
	var t1 := largo / rapidez
	var dur := t1 + 0.10
	var n := RG.anima(e, de, dur)
	var b := RH.pieza(bala)
	n.add_child(b)
	var h := Luz.Haz.new(color, Color(1, 1, 1))
	n.add_child(h)
	var x := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.98 else Vector3.RIGHT
	n.paso = func(m: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := minf(1.0, t / t1)
		var p := de + d * largo * u
		m.global_position = p
		b.visible = u < 1.0
		b.basis = Basis(x, d.cross(x), d) * Basis(Vector3.BACK, t * 40.0) * Basis.from_scale(Vector3.ONE * (0.24 + 0.46 * k))
		var cola := maxf(0.0, largo * u - (1.3 + 0.9 * k) * (1.0 - smoothstep(t1, dur, t)))
		h.apuntar(de + d * cola, p, 0.012 + 0.024 * k, 0.95 * (1.0 - smoothstep(t1, dur, t)))
	if pega:
		e.get_tree().create_timer(t1).timeout.connect(func() -> void:
			if is_instance_valid(e):
				_pega(e, a, -d, k, color))
	return t1


static func _pega(e: Node, p: Vector3, d: Vector3, k: float, color := SOL) -> void:
	Luz.destello(e, p, 0.55 * k, 0.12, color.lerp(Color.WHITE, 0.5))
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.35, "n": int(5 + 4 * k), "vida": 0.35, "color": RH.POLEN, "tam": [0.06 * k + 0.03, 0.14 * k + 0.05], "dir": (d + Vector3.UP * 0.5).normalized(), "abre": 55.0, "vel": [1.6, 4.5], "grav": Vector3(0, -4.0, 0)})
	RH.petalos(e, p, int(2 + 2 * k), 0.35 + 0.25 * k, 0.5, 0.9, ["Petalo", "Hoja"], 0.13 + 0.05 * k)


## «Donde yerra, sale una flor»: una por cada punto del suelo.
static func _brotan(e: Node, puntos: Array, dur := 2.2) -> void:
	if puntos.is_empty():
		return
	var c: Vector3 = puntos[0]
	var L := []
	for i in puntos.size():
		L.append([(puntos[i] as Vector3) - c, 0.03 + 0.02 * i, randf_range(0.22, 0.34)])
	RH.florecen(e, c, L, dur)


## Los perdigones son pipas: salen abiertas, dejan una rayita cada una, y donde caen saltan tierra y flores.
static func _perdigones(ctx: Dictionary, de: Vector3, d: Vector3, alcance: float, angulo: float, n: int, k := 1.0) -> void:
	var e: Node = ctx["escena"]
	var v := []
	for i in n:
		var g := deg_to_rad(lerpf(-angulo / 2.0, angulo / 2.0, (i + 0.5 + randf_range(-0.35, 0.35)) / n))
		v.append(d.rotated(Vector3.UP, g) * alcance * randf_range(0.80, 1.0) + Vector3.UP * randf_range(-0.75, 0.15))
	var t1 := 0.17
	RH.muchas(e, de, "Pipa", n, t1, func(i: int, t: float) -> Transform3D: return Transform3D(Basis.looking_at(-(v[i] as Vector3).normalized(), Vector3.UP) * Basis(Vector3.BACK, t * 40.0) * Basis.from_scale(Vector3.ONE * 0.34 * k), (v[i] as Vector3) * t / t1))
	for i in n:
		_trazo(e, de, de + (v[i] as Vector3), 0.015 * k, 0.22, SOL if i % 3 else ROSA, CREMA, 0.7)
	_tras(ctx, t1, func() -> void:
		var P := []
		for i in n:
			var p: Vector3 = de + (v[i] as Vector3)
			if i % 2 == 0:
				P.append(_suelo(ctx, p))
				Luz.soltar(e, p, {"tex": "humo", "tapa": 0.85, "n": 3, "vida": 0.55, "color": RH.BARRO, "tam": [0.18, 0.34], "curva": "crece", "dir": Vector3.UP, "abre": 45.0, "vel": [0.5, 1.4]})
		_brotan(e, P))


static func _patea(ctx: Dictionary, k: float) -> void:                       # el retroceso levanta barro a sus pies
	var q: Node3D = ctx["quien"]
	Luz.soltar(ctx["escena"], q.global_position - (ctx["dir"] as Vector3) * 0.35 + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": int(8 * k), "vida": 0.7, "color": RH.BARRO, "tam": [0.25, 0.5], "curva": "crece", "dir": -(ctx["dir"] as Vector3) + Vector3.UP * 0.5, "abre": 40.0, "vel": [0.8, 2.2 * k], "freno": 2.0})


## ¡Pum! Un sobre entero de semillas, de una vez.
func virote_certero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	_fogon(e, p, d, 1.5, 5)
	Luz.aro(e, p + d * 0.25, d, 0.12, 0.85, 0.24, Color(CREMA, 0.8))
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4.5)) - 0.6, float(ctx["mec"].get("angulo", 70)), 11)
	_patea(ctx, 1.0)
	_tras(ctx, 0.28, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Sobre", 1.0))


## Riega de lado a lado: cuatro tiros seguidos al de enfrente.
func rafaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	for i in int(ctx["mec"].get("golpes", 4)):
		_tras(ctx, float(ctx["mec"].get("retraso", 0.15)) + i * float(ctx["mec"].get("cada", 0.15)) - 0.03, func() -> void:
			var p := _boca(q)
			var a := _pecho(ctx, 5.0)
			_fogon(e, p, (a - p).normalized(), 1.0, 2)
			for k in 3:
				_tiro(e, p, a + Vector3(randf_range(-0.3, 0.3), randf_range(-0.35, 0.3), randf_range(-0.3, 0.3)), 34.0, 0.62, SOL if k else ROSA, k == 0)
			_brotan(e, [_suelo(ctx, a + d * randf_range(0.4, 1.0) + d.cross(Vector3.UP) * randf_range(-0.8, 0.8))], 1.9)
			if i % 2 == 0:
				_salta(e, p - d * 0.7, d, q.global_position.y, "Sobre", 0.9))


## Los dos caños a la vez. Ella termina sentada en el suelo, y al frente queda un jardín.
func disparo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	_fogon(e, p, d, 2.4, 9)
	for i in 2:
		Luz.aro(e, p + d * (0.3 + 0.7 * i), d, 0.2, 1.4 - 0.4 * i, 0.30, Color(SOL if i else ROSA, 0.9))
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4)) - 0.5, float(ctx["mec"].get("angulo", 50)), 18, 1.15)
	_patea(ctx, 2.0)
	_tras(ctx, 0.12, func() -> void: RH.petalos(e, p + d * 1.6, 16, 1.6, 0.9, 1.5, ["Petalo", "PetaloS", "Hoja"]))
	for i in 2:
		_tras(ctx, 0.36 + 0.07 * i, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Sobre", 1.0))


## Una semilla gorda que pasa por el medio de todos, y por donde pasó queda la hilera sembrada.
func virote_perforante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 7))
	var p := _boca(q)
	var o: Vector3 = q.global_position
	var a := Vector3(o.x, p.y - 0.25, o.z) + d * largo
	_fogon(e, p, d, 1.7, 5)
	_tiro(e, p, a, 30.0, 2.4)
	_trazo(e, p, a, 0.13, 0.42, SOL, CREMA, 0.55)
	var L := []
	var x := d.cross(Vector3.UP).normalized()
	for i in 14:
		L.append([_suelo(ctx, o + d * (1.3 + (largo - 1.4) * i / 13.0) + x * 0.14 * (1.0 if i % 2 else -1.0)) - o, 0.05 + 0.024 * i, randf_range(0.24, 0.38)])
	RH.florecen(e, o, L, 2.4)
	for i in 5:
		_tras(ctx, 0.045 * i, func() -> void:
			var c := p.lerp(a, (i + 0.8) / 5.5)
			Luz.aro(e, c, d, 0.12, 0.85, 0.32, Color(SOL if i % 2 else ROSA, 0.85))
			RH.terrones(e, _suelo(ctx, c), 3, 2.2, 0.11, d * 0.6, 0.7))
	_patea(ctx, 1.4)
	_tras(ctx, 0.34, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Sobre", 1.05))


## Se equivocó de sobre: eran ajíes. Una llamarada que barre todo lo de adelante. Por eso cierra los ojos y da vuelta la cara.
func disparo_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var mec: Dictionary = ctx["mec"]
	var largo := float(mec.get("alcance", 6))
	var ang := float(mec.get("angulo", 80))
	_tras(ctx, float(mec.get("retraso", 0.3)) - 0.20, func() -> void:
		var p := _boca(q)
		_fogon(e, p, d, 2.6, 4)
		Luz.relampago(e, p + d * 2.0, Color(1.0, 0.50, 0.22), 4.0, 11.0, 0.7)
		for i in 7:
			var x := d.rotated(Vector3.UP, deg_to_rad(lerpf(-ang * 0.42, ang * 0.42, i / 6.0)))
			Luz.soltar(e, p, {"tex": "llama", "n": 15, "vida": 0.50, "dura": 0.16, "color": Luz.FUEGO, "tam": [0.55, 1.15], "curva": "crece", "dir": x - Vector3.UP * 0.05, "abre": 7.0, "vel": [largo * 2.0, largo * 2.7], "freno": largo * 1.9, "r": 0.06, "gira": 90.0})
			_tras(ctx, 0.16 + 0.02 * absf(i - 3), func() -> void:
				for u in [0.48, 0.86]:
					var c := _suelo(ctx, q.global_position + x * largo * float(u))
					Luz.mancha(e, c + Vector3.UP * 0.03, 0.70, 3.0, Color(0.14, 0.07, 0.04, 0.60))
					Luz.soltar(e, c + Vector3.UP * 0.05, {"tex": "llama", "n": 5, "vida": 0.55, "dura": 1.5, "color": Luz.FUEGO, "tam": [0.22, 0.48], "dir": Vector3.UP, "abre": 14.0, "vel": [0.7, 1.5], "forma": "caja", "caja": Vector3(0.32, 0.02, 0.32)}))
		var v := []                                                               # los ajíes, dando vueltas entre el fuego; caen y se quedan ahí
		for i in 16:
			v.append([d.rotated(Vector3.UP, deg_to_rad(lerpf(-ang * 0.46, ang * 0.46, fposmod(i * 0.618, 1.0)))) * largo * randf_range(0.45, 1.0), randf_range(0.5, 1.3), randf() * TAU, randf_range(9.0, 17.0)])
		var y := q.global_position.y
		RH.muchas(e, p, "Aji", 16, 2.4, func(i: int, t: float) -> Transform3D:
			var w: Array = v[i]
			var u := minf(1.0, t / 0.42)
			var pos := (w[0] as Vector3) * (1.0 - pow(1.0 - u, 1.6)) + Vector3.UP * ((y + 0.08 - p.y) * u * u + float(w[1]) * 4.0 * u * (1.0 - u) + 0.30 * absf(sin(maxf(0.0, t - 0.42) * 12.0)) * exp(-maxf(0.0, t - 0.42) * 8.0))
			return Transform3D(Basis(Vector3.UP, float(w[2])) * Basis(Vector3.RIGHT, float(w[3]) * minf(t, 0.5)) * Basis.from_scale(Vector3.ONE * 0.95 * smoothstep(0.0, 0.04, t) * maxf(0.001, 1.0 - smoothstep(2.0, 2.4, t))), pos))
		Luz.soltar(e, p + d * largo * 0.45, {"tex": "humo", "tapa": 0.8, "n": 12, "vida": 1.5, "color": Luz.HUMO, "tam": [0.7, 1.4], "curva": "crece", "forma": "caja", "caja": Vector3(1.4, 0.2, 1.4), "dir": Vector3.UP, "abre": 20.0, "vel": [0.6, 1.5]})
		Kit.texto(e, p + d * 2.2 + Vector3.UP * 1.0, "¡PICA!", AJI, 46, 0.8)
		_patea(ctx, 1.8))


static func _pistola(q: Node3D, i: int) -> Vector3:                         # ella parte con la izquierda
	return q.vivo.boca("D" if i % 2 == 0 else "I")


## A la pata, por debajo del brazo y mirando para otro lado: la semilla prende ahí mismo y la enredadera no lo suelta.
func cepo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = q.vivo.boca("I")
	var o = ctx["principal"]
	var en: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else ctx["punto"]
	var a := en + Vector3.UP * 0.25
	_fogon(e, p, (a - p).normalized(), 0.9, 2)
	_salta(e, p, ctx["dir"], q.global_position.y)
	var t := maxf(0.05, float(ctx["t_impacto"]))
	_tiro(e, p, a, p.distance_to(a) / t, 1.0)
	_tras(ctx, t, func() -> void:
		var dur := float(ctx["mec"]["estado"]["s"])
		var hay := o != null and is_instance_valid(o)
		var b: Vector3 = (o as Node3D).global_position if hay else en
		var h := _alto(o) if hay else 1.6
		var s := clampf(h * 0.62, 0.7, 2.6)
		for c in 2:
			RH.muchas(e, b, "Vina%d" % c, 1, dur, func(_i: int, t2: float) -> Transform3D:
				var k: float = RG._brota(t2 - 0.03 * c, dur - 0.03 * c, 0.18, 0.30)
				return Transform3D(Basis(Vector3.UP, 2.4 * (1.0 - pow(1.0 - minf(1.0, t2 / 0.25), 3.0)) + c * 2.0 + 0.05 * sin(t2 * 12.0)) * Basis.from_scale(Vector3(s * 1.05, k * clampf(h * 0.36, 0.45, 1.5), s * 1.05) if k > 0.002 else Vector3.ONE * 0.001), Vector3.ZERO))
		RH.terrones(e, b, 9, 3.4, 0.15)
		_brotan(e, [b + Vector3(0.6, 0, 0.2) * s, b + Vector3(-0.5, 0, 0.45) * s, b + Vector3(0.1, 0, -0.65) * s], dur + 0.4)
		Luz.onda(e, b + Vector3.UP * 0.06, 0.2, 1.3, 0.35, HOJA))


## Dispara para arriba, bailando como bajo la lluvia. Lo que sube, baja: le llueven semillas al de allá, y donde caen sale el jardín.
func red(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var c: Vector3 = ctx["punto"]
	var r := float(mec.get("radio", 2.5))
	var golpes := int(mec.get("golpes", 5))
	var cada := float(mec.get("cada", 0.2))
	var ret := float(mec.get("retraso", 0.2))
	Luz.marca(e, _suelo(ctx, c) + Vector3.UP * 0.05, r, golpes * cada + 0.5, Color(SOL, 0.65), "anillo", 0.4)
	for i in golpes:
		_tras(ctx, i * cada, func() -> void:
			var p := _pistola(q, i)
			var al := ((ctx["dir"] as Vector3) * 0.75 + Vector3.UP).normalized()
			_fogon(e, p, al, 0.8, 2)
			_salta(e, p, ctx["dir"], q.global_position.y)
			_trazo(e, p, p + al * 5.5, 0.05, 0.26, SOL, CREMA, 0.5))
		_tras(ctx, maxf(0.0, ret - 0.20) + i * cada, func() -> void:
			var P := []
			for k in 4:
				var g := (i * 4 + k) * 2.39996
				P.append(_suelo(ctx, c + Vector3(cos(g), 0, sin(g)) * r * 0.90 * sqrt((i * 4 + k + 0.5) / (golpes * 4.0))) + Vector3.UP * 0.04)
			for k in 4:
				var a: Vector3 = P[k]
				_tiro(e, a + Vector3(0.5, 6.4, 0.3) - (ctx["dir"] as Vector3) * 1.6, a, 34.0, 0.85, SOL if k % 2 else ROSA, k % 2 == 0)
			_tras(ctx, 0.19, func() -> void:
				_brotan(e, P, 2.4)
				for a in P:
					Luz.onda(e, a, 0.08, 0.55, 0.25, Color(CREMA, 0.7))
				RH.terrones(e, P[0], 3, 2.4, 0.11, Vector3.ZERO, 0.7)))


## Vacía las dos con los ojos apretados: una, la otra, una, la otra.
func boleadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	for i in int(mec.get("golpes", 6)):
		_tras(ctx, float(ctx["t_impacto"]) + i * float(mec.get("cada", 0.12)) - 0.05, func() -> void:
			var p := _pistola(q, i)
			var a := _pecho(ctx, 7.0) + Vector3(randf_range(-0.2, 0.2), randf_range(-0.25, 0.25), randf_range(-0.2, 0.2))
			_fogon(e, p, (a - p).normalized(), 0.95, 1)
			_tiro(e, p, a, 40.0, 1.0, SOL if i % 2 else ROSA)
			_salta(e, p, ctx["dir"], q.global_position.y)
			if i % 2:
				_brotan(e, [_suelo(ctx, a + (a - p).normalized() * randf_range(0.5, 1.4) + (ctx["dir"] as Vector3).cross(Vector3.UP) * randf_range(-0.9, 0.9))], 1.8))


## Un panadero (el diente de león, el de pedir deseos): revienta en la cara, y no deja ver nada de tanta pelusa.
func trampa_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = q.vivo.boca("D")
	var a := _pecho(ctx, 7.0) + Vector3.UP * 0.2
	var t := maxf(0.05, float(ctx["t_impacto"]))
	_fogon(e, p, (a - p).normalized(), 0.9, 2)
	_tiro(e, p, a, p.distance_to(a) / t, 1.1, Color(1.0, 0.98, 0.90), false, "Panadero")
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 3.8, 0.36, Color(1, 1, 1))
		Luz.destello(e, a, 2.2, 0.60, Color(1.0, 0.98, 0.90), "suave")
		Luz.relampago(e, a, Color(1.0, 0.98, 0.92), 4.5, 9.0, 0.45)
		Luz.onda(e, _suelo(ctx, a) + Vector3.UP * 0.06, 0.3, 2.4, 0.4, Color(1, 1, 0.96, 0.9))
		Luz.soltar(e, a, {"tex": "humo", "tapa": 0.8, "n": 14, "vida": 1.1, "color": [[0.0, Color(1.0, 0.99, 0.94, 0.0)], [0.12, Color(1.0, 0.99, 0.94, 0.7)], [1.0, Color(1.0, 0.99, 0.95, 0.0)]], "tam": [0.5, 1.0], "curva": "crece", "forma": "bola", "r": 0.3, "afuera": true, "vel": [0.8, 1.8], "freno": 1.5})
		var v := []
		for i in 44:
			var y := 1.0 - 2.0 * (i + 0.5) / 44.0
			var g := i * 2.39996
			v.append([Vector3(cos(g) * sqrt(1.0 - y * y), y * 0.7 + 0.15, sin(g) * sqrt(1.0 - y * y)) * randf_range(1.0, 2.3), randf() * TAU])
		RH.muchas(e, a, "Vilano", 44, 2.8, func(i: int, s: float) -> Transform3D:      # cada pelusa sale disparada, se frena y se va cayendo despacito
			var w: Array = v[i]
			var pos := (w[0] as Vector3) * (1.0 - exp(-s * 4.0)) + Vector3(0.16 * sin(s * 1.9 + float(w[1])), 0.16 * s - 0.20 * s * s, 0.16 * cos(s * 1.6 + float(w[1])))
			var k := 0.36 * smoothstep(0.0, 0.06, s) * (1.0 - smoothstep(2.2, 2.8, s))
			return Transform3D(Basis(Vector3.UP, float(w[1]) + s) * Basis(Vector3.RIGHT, 0.35 * sin(s * 2.2 + float(w[1])) + 1.2 * exp(-s * 3.0)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), pos)))


## Zapatea en redondo, y en cada golpe de taco dispara para los dos lados. El que esté cerca, baila.
func campo_minado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 5))
	var n := int(mec.get("golpes", 8))
	var cada := float(mec.get("cada", 0.25))
	Luz.marca(e, q.global_position + Vector3.UP * 0.05, r, n * cada + 0.4, Color(ROSA, 0.55), "anillo", 1.2)
	for i in n:
		_tras(ctx, cada * (i + 0.5), func() -> void:
			var c: Vector3 = q.global_position
			var P := []
			for l in ["I", "D"]:
				var p: Vector3 = q.vivo.boca(l)
				var d := Vector3(p.x - c.x, 0.0, p.z - c.z).normalized()
				for k in 3:
					var x := d.rotated(Vector3.UP, (k - 1) * 0.30)
					var a := _suelo(ctx, c + x * r * (0.95 if k == 1 else 0.80)) + Vector3.UP * (0.35 if k == 1 else 0.12)
					_tiro(e, p, a, 40.0, 1.0 if k == 1 else 0.7, SOL if k == 1 else ROSA, k == 1)
					P.append(_suelo(ctx, a))
				_fogon(e, p, d, 0.85, 1)
				_salta(e, p, d, c.y)
			_tras(ctx, 0.12, func() -> void: _brotan(e, P, 2.6))
			Luz.onda(e, c + Vector3.UP * 0.07, 0.5, r * 0.6, 0.3, Color(SOL if i % 2 else ROSA, 0.45)))
	RH.sueltos(e as Node3D, q.global_position, "Petalo", 26, n * cada + 0.5, func(i: int, t: float, z: float) -> Array:      # la enagua levanta viento
		var g := TAU * i / 26.0 - t * (3.2 + z)
		var fin := n * cada + 0.5
		return [Vector3(cos(g), 0, sin(g)) * (1.3 + 1.1 * z + 0.2 * sin(t * 3.0 + i)) + Vector3.UP * (0.25 + 1.5 * fposmod(t * 0.35 + z, 1.0)), 0.24 * smoothstep(0.0, 0.3, t) * (1.0 - smoothstep(fin - 0.4, fin, t)) * sin(PI * fposmod(t * 0.35 + z, 1.0))])


## Manda al abejorro a ver. Cuando lo encuentra, le da la vuelta y se le cierra encima la corona de flores: ese es.
func marcar_presa(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var n := RG.anima(e, q.global_position, 1.1)
	var m := RH.pieza("Mira")
	n.add_child(m)
	m.top_level = true
	var b := RH.abejorro()
	n.add_child(b)
	b.top_level = true
	var de: Vector3 = q.vivo.lugar("Cabeza").origin + Vector3.UP * 0.6
	var mano := clampf(_alto(o) * 0.62, 0.8, 2.6)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(o):
			return
		var t := f * 1.1
		var a: Vector3 = Leon._pecho_de(o, 0.62)
		var u := smoothstep(0.0, 0.26, t)
		var g := maxf(0.0, t - 0.20) * 13.0
		var fuera := Vector3(cos(g), 0.12 * sin(t * 9.0), sin(g)) * (0.55 * mano + 0.2) * smoothstep(0.18, 0.34, t)
		b.global_position = de.lerp(a, u) + Vector3.UP * 0.7 * sin(PI * u) + fuera
		b.global_basis = Basis(Vector3.UP, atan2(a.x - de.x, a.z - de.z) if t < 0.24 else -g) * Basis.from_scale(Vector3.ONE * 1.35 * maxf(0.001, 1.0 - smoothstep(0.95, 1.1, t)))
		RH._aletea(b, t)
		var k := lerpf(3.4, 1.0, 1.0 - pow(1.0 - clampf((t - 0.12) / 0.30, 0.0, 1.0), 3.0)) * mano
		m.global_position = a
		RG._de_cara(m)
		m.basis = m.basis.orthonormalized() * Basis(Vector3.BACK, 2.4 * (1.0 - smoothstep(0.12, 0.45, t))) * Basis.from_scale(Vector3.ONE * maxf(0.001, k * smoothstep(0.08, 0.16, t) * (1.0 + 0.12 * sin(maxf(0.0, t - 0.45) * 26.0) * exp(-maxf(0.0, t - 0.45) * 6.0)) * (1.0 - smoothstep(0.92, 1.08, t))))
	_tras(ctx, 0.42, func() -> void:
		if is_instance_valid(o):
			Luz.destello(e, Leon._pecho_de(o, 0.62), 0.9, 0.16, Color(1.0, 0.50, 0.55))
			RH.petalos(e, Leon._pecho_de(o, 0.62), 8, 0.9, 0.5, 1.1))


## Tres seguidas al aire bajo, a saltitos: que nadie levante la cabeza.
func aullido_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var a := _pecho(ctx, 14.0)
	var x := d.cross(Vector3.UP).normalized()
	for i in 3:
		_tras(ctx, [0.0, 0.112, 0.217][i], func() -> void:
			var p := _boca(q)
			var aqui: Vector3 = a if i == 0 else a + x * (0.55 if i == 1 else -0.60) + Vector3.UP * 0.45 + d * 1.5
			_fogon(e, p, d, 1.3 - 0.2 * i, 2)
			_trazo(e, p, aqui, 0.05, 0.28, SOL if i % 2 == 0 else ROSA, Color(1, 1, 1), 0.3)
			var t := _tiro(e, p, aqui, 70.0, 1.3)
			_salta(e, p - d * 0.9, d, q.global_position.y, "Cascara", 1.3)
			_tras(ctx, t, func() -> void:
				Luz.aro(e, aqui, d, 0.15, 1.2, 0.32, Color(SOL, 0.9))
				if i > 0:
					_brotan(e, [_suelo(ctx, aqui + d * 0.8)], 1.9)))


## El palazo: la culata es una pala, y suena como pala.
func mordisco(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pecho(ctx, 1.3)
	Leon.arco(e, q.global_position + Vector3.UP * 1.0, ctx["dir"], 0.9, 1.6, 2.4, 0.28, SOL, 0.0, 0.45, false, 0.9)
	_tras(ctx, 0.05, func() -> void:
		Luz.destello(e, p, 1.3, 0.16, Color(1.0, 0.95, 0.80))
		Luz.aro(e, p, ctx["dir"], 0.15, 1.0, 0.28, Color(CREMA, 0.9))
		Kit.texto(e, p + Vector3.UP * 0.8, "¡TONG!", Color(1.0, 0.88, 0.50), 40, 0.6)
		RH.terrones(e, p, 9, 2.6, 0.14, (ctx["dir"] as Vector3) * 0.7, 0.9)
		RH.petalos(e, p, 9, 0.8, 0.7, 1.1, ["Petalo", "Hoja"]))


## La semilla más grande del sobre. A ella la da vuelta para atrás; al otro, le revienta una flor en la pata.
func persecucion_salvaje(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	var o = ctx["principal"]
	var a: Vector3 = _pecho(ctx, 0.0) if o != null and is_instance_valid(o) else p + d * float(ctx["mec"].get("alcance", 15))
	_fogon(e, p, d, 2.2, 7)
	_trazo(e, p, a, 0.12, 0.40, SOL, CREMA, 0.25)
	var t := _tiro(e, p, a, 62.0, 2.3)
	for i in 3:
		_tras(ctx, 0.03 * i, func() -> void: Luz.aro(e, p + d * (0.4 + 1.3 * i), d, 0.2, 1.5 - 0.3 * i, 0.34, Color(SOL if i % 2 else ROSA, 0.85)))
	_patea(ctx, 2.2)
	_tras(ctx, t, func() -> void:
		_reventon(e, a, d, 1.35, 18)
		var s := _suelo(ctx, a + d * 0.35)
		RH.terrones(e, s, 10, 3.8, 0.17, d * 0.8)
		RH.muchas(e, s, "Florona", 1, 1.7, func(_i: int, u: float) -> Transform3D:
			var k: float = RG._brota(u, 1.7, 0.28, 0.35) * 0.62
			return Transform3D(Basis(Vector3.UP, u * 0.5) * Basis.from_scale(Vector3(k, k * lerpf(2.0, 1.0, smoothstep(0.0, 0.3, u)), k) if k > 0.002 else Vector3.ONE * 0.001), Vector3.ZERO)))
	_tras(ctx, 0.40, func() -> void: _salta(e, _boca(q) - d * 0.9, d, q.global_position.y, "Sobre", 1.3))


## La que apuntó un segundo entero sin respirar. Le florece un girasol en toda la frente.
func jauria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	var o = ctx["principal"]
	var a: Vector3 = Leon._pecho_de(o, 0.86) if o != null and is_instance_valid(o) else p + d * 18.0
	var x := (a - p).normalized()
	_fogon(e, p, x, 2.8, 8)
	Luz.relampago(e, p + x, SOL, 4.0, 10.0, 0.3)
	_trazo(e, p, a, 0.20, 0.62, ROSA, Color(1.0, 0.97, 0.80), 0.15)
	var t := _tiro(e, p, a, 85.0, 2.4, SOL, false)
	for i in 4:
		_tras(ctx, 0.02 * i, func() -> void: Luz.aro(e, p + x * (0.5 + 1.6 * i), x, 0.25, 1.8 - 0.28 * i, 0.42, Color(SOL if i % 2 else ROSA, 0.9)))
	_patea(ctx, 2.4)
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 3.0, 0.28, Color(1.0, 0.92, 0.66))
		Luz.aro(e, a, x, 0.3, 2.3, 0.42, Color(SOL, 0.95))
		Luz.aro(e, a, x, 0.2, 1.3, 0.60, Color(CREMA, 0.85))
		RH.petalos(e, a, 30, 1.7, 1.3, 1.9, ["PetaloS", "Petalo", "PetaloS"], 0.26)
		Luz.soltar(e, a, {"tex": "destello", "tapa": 0.3, "n": 30, "vida": 0.6, "color": RH.POLEN, "tam": [0.10, 0.26], "forma": "bola", "r": 0.2, "afuera": true, "vel": [3.0, 7.0], "freno": 4.0})
		Luz.relampago(e, a, SOL, 3.5, 7.0, 0.3)
		var n := RG.anima(e, a, 1.5)
		var fl := RH.pieza("Girasol")
		n.add_child(fl)
		n.paso = func(m: Node3D, f: float, _dt: float) -> void:
			var s := f * 1.5
			if o != null and is_instance_valid(o):
				m.global_position = Leon._pecho_de(o, 0.86)
			RG._de_cara(fl)
			fl.position = fl.global_basis.z * 0.55
			var k: float = RG._brota(s, 1.5, 0.20, 0.35) * 1.35
			fl.basis = fl.basis.orthonormalized() * Basis(Vector3.BACK, 2.2 * (1.0 - minf(1.0, s / 0.3)) + 0.12 * sin(s * 9.0)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k))
		Kit.texto(e, a + Vector3(0, 1.15, 0), "¡A LA CABEZA!", Color(1.0, 0.85, 0.3), 44, 1.0))
	_tras(ctx, 0.62, func() -> void: _salta(e, _boca(q) - d * 0.9, d, q.global_position.y, "Sobre", 1.3))


# ================================================================== su golpe de lejos

## El golpe básico de las clases que pegan de lejos (ataque_basico.gd): la Chamán manda un salmón chico o un hueso; la Rastreadora, con el arma que lleve. -1.0 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, arma: String, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento: String) -> float:
	var v = q.vivo
	if not v.con_arma or not (v.clase == "rastreador" or elemento in ["agua", "naturaleza"]):
		return -1.0
	var de: Vector3 = v.punta_arma()
	if arma == "pistolas":
		de = v.boca("I") if (v.boca("I") as Vector3).distance_to(desde) < (v.boca("D") as Vector3).distance_to(desde) else v.boca("D")
	var d := (hasta - de).normalized()
	var t := maxf(0.05, desde.distance_to(hasta) / rapidez)                   # el daño entra cuando siempre: solo cambia cómo se ve
	var rara: Color = brillo[0] if not brillo.is_empty() else SOL
	match arma:
		"ballesta":
			_fogon(e, de, d, 1.1, 2)
			var x := d.cross(Vector3.UP).normalized()
			for i in 6:
				_tiro(e, de, hasta + (x * cos(i * 2.4) + Vector3.UP * sin(i * 2.4)) * 0.16 * sqrt(i + 0.4), de.distance_to(hasta) / t, 0.55, rara, i % 3 == 0)
			_salta(e, de - d * 0.7, d, q.global_position.y, "Sobre", 0.85)
		"pistolas":
			_fogon(e, de, d, 0.8, 1)
			_tiro(e, de, hasta, de.distance_to(hasta) / t, 0.9, rara)
			_salta(e, de, d, q.global_position.y)
		"rifle":
			_fogon(e, de, d, 1.15, 2)
			_trazo(e, de, hasta, 0.045, 0.24, rara, Color(1, 1, 1), 0.3)
			_tiro(e, de, hasta, de.distance_to(hasta) / t, 1.3, rara)
			_salta(e, de - d * 0.9, d, q.global_position.y, "Cascara", 1.3)
		_:
			_conjuro(e, de, hasta, t, elemento, brillo)
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if al_llegar.is_valid():
			al_llegar.call())
	return t


## Lo que manda el cayado: un salmón chico que salta, o un hueso dando vueltas con pétalos atrás.
static func _conjuro(e: Node, de: Vector3, a: Vector3, t: float, elemento: String, brillo: Array) -> void:
	var agua := elemento == "agua"
	var c: Color = brillo[0] if not brillo.is_empty() else (RH.RIO if agua else ROSA)
	Luz.destello(e, de, 0.7, 0.16, c)
	var largo := de.distance_to(a)
	var sube := 0.30 + 0.05 * largo
	var va := func(u: float) -> Vector3: return de.lerp(a, u) + Vector3.UP * sube * 4.0 * u * (1.0 - u)
	if agua:
		RH.salmon(e, de, a, t, 0.62, sube)
	else:
		var x := (a - de).cross(Vector3.UP).normalized()
		RH.muchas(e, de, "Hueso", 1, t, func(_i: int, s: float) -> Transform3D:
			return Transform3D(Basis(x, s * 19.0) * Basis(Vector3.UP, 1.2) * Basis.from_scale(Vector3.ONE * 0.62 * minf(1.0, s * 14.0)), (va.call(s / t) as Vector3) - de))
		RH.sueltos(e as Node3D, de, "Petalo", 6, t, func(i: int, s: float, z: float) -> Array:
			var u := clampf(s / t - 0.035 * (i + 1), 0.0, 1.0)
			var g := s * 15.0 + i * 1.1
			return [(va.call(u) as Vector3) - de + (x * cos(g) + Vector3.UP * sin(g)) * 0.16, 0.15 * (0.8 + 0.5 * z) * smoothstep(0.0, 0.08, u)])
	var n := RG.anima(e, de, t)
	n.paso = func(m: Node3D, f: float, _dt: float) -> void: m.global_position = va.call(f)
	Luz.soltar(n, de, {"tex": "humo" if agua else "destello", "tapa": 0.8 if agua else 0.25, "n": 16, "vida": 0.35, "dura": maxf(0.05, t - 0.05), "color": RH.ROCIO if agua else RH.POLEN, "tam": [0.12, 0.28] if agua else [0.07, 0.17], "r": 0.10, "vel": [0.1, 0.5]})
	if not brillo.is_empty():
		Luz.soltar(n, de, {"tex": "destello", "tapa": 0.2, "n": 14, "vida": 0.4, "dura": maxf(0.05, t - 0.05), "color": [[0.0, Color(c, 1.0)], [1.0, Color(c, 0.0)]], "tam": [0.08, 0.18], "r": 0.12, "vel": [0.1, 0.4]})
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if not is_instance_valid(e):
			return
		Luz.destello(e, a, 0.9, 0.16, c)
		Luz.aro(e, a, a - de, 0.1, 0.8, 0.28, Color(c, 0.9))
		if agua:
			RH.gotas(e, a, 7, 2.8, 0.13)
		RH.petalos(e, a, 6, 0.55, 0.7, 1.0))
