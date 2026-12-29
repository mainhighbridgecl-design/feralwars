extends RefCounted
## Cómo se ven las habilidades del Golden Retriever con esqueleto en sus otras dos clases: el Guardián, que es salvavidas (agua, espuma, su tabla, el flotador y el quitasol), y el
## Rastreador, que dispara de verdad (fogonazo, humo, vainas que saltan, balas que se ven pasar). También su golpe de lejos en las tres clases. Las reglas (a quién, cuánto, hasta
## dónde) siguen en habilidades.json y lanzador.gd: aquí solo se dibuja. Las piezas salen de herramientas/golden_retriever_efectos.py (playa y caza).

const Kit := preload("res://juego3d/habilidades/kit.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")

const MAR := Color(0.42, 0.80, 1.0)
const ESPUMA := Color(0.86, 0.97, 1.0)
const ORO := Color(1.0, 0.78, 0.34)
const FUEGO := Color(1.0, 0.72, 0.30)
const HUMO := [[0.0, Color(0.80, 0.80, 0.80, 0.0)], [0.12, Color(0.80, 0.80, 0.80, 0.55)], [1.0, Color(0.88, 0.88, 0.90, 0.0)]]
const PIEL_DE_PLAYA := [[0.0, Color(0.93, 0.83, 0.62, 0.0)], [0.12, Color(0.93, 0.83, 0.62, 0.6)], [1.0, Color(0.95, 0.88, 0.72, 0.0)]]
const GUARDIAN := ["estocada", "barrido", "lanzazo_largo", "lanza_arrojadiza", "lanza_del_guardian", "cubrir_aliado", "muro_de_escudos", "embate_de_escudo", "fortin", "bandera_del_bando", "silbato",
	"persecucion", "esposas", "redada", "orden_de_arresto"]
const RASTREADOR := ["virote_certero", "rafaga", "disparo_doble", "virote_perforante", "disparo_de_caceria", "cepo", "red", "boleadora", "trampa_de_humo", "campo_minado", "marcar_presa",
	"aullido_de_caceria", "mordisco", "persecucion_salvaje", "jauria"]


static func es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza) == "perro_golden_retriever"


static func tiene(id: String, quien) -> bool:
	return (id.begins_with("pastor_aleman__") and id.get_slice("__", 1) in GUARDIAN or id.begins_with("beagle__") and id.get_slice("__", 1) in RASTREADOR) and es_el(quien)


## Cómo se ven los estados que pone él (estados.gd pregunta antes de poner sus cubitos): las raíces, el flotador y las piedras ya sujetan; el fuego quema de verdad; la marca es la
## mira; y al que va lento se le pega la espuma, o el polvo. Devuelve true si ya quedó dibujado.
static func pone_estado(tipo: String, o, quien, segundos: float) -> bool:
	if not es_el(quien) or not o is Node3D or not is_instance_valid(o):
		return false
	var p: Vector3 = (o as Node3D).global_position
	var h := _alto(o)
	match tipo:
		"enredado":
			return true
		"aturdido":
			Leon.muchas(o, p, "Estrella", 4, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 4.0 + t * 4.2
				var k := 0.30 * clampf(h * 0.55, 0.7, 1.6) * smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(segundos - 0.2, segundos, t))
				return Transform3D(Basis(Vector3.UP, t * 5.0 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(cos(g), 0.14 * sin(t * 6.0 + i * 1.6), sin(g)) * clampf(h * 0.30, 0.38, 1.1) + Vector3.UP * (h + 0.16)))
			return true
		"quemado":
			var r := clampf(h * 0.22, 0.25, 0.8)
			Luz.soltar(o, p + Vector3.UP * h * 0.40, {"tex": "llama", "n": 14, "vida": 0.55, "dura": segundos, "color": Luz.FUEGO, "tam": [0.22 * h * 0.6, 0.46 * h * 0.6], "dir": Vector3.UP, "abre": 16.0, "vel": [0.8, 1.7], "forma": "caja", "caja": Vector3(r, h * 0.28, r)})
			Luz.soltar(o, p + Vector3.UP * h * 0.6, {"tex": "chispa", "n": 6, "vida": 0.8, "dura": segundos, "color": Luz.CHISPA, "tam": [0.05, 0.11], "dir": Vector3.UP, "abre": 25.0, "vel": [0.9, 2.0], "r": r})
			return true
		"cegado":                                        # las chispas del magnesio que todavía le bailan delante de los ojos
			Luz.soltar(o, p + Vector3.UP * h * 0.84, {"tex": "destello", "n": 9, "vida": 0.45, "dura": segundos, "tapa": 0.9, "curva": "brilla", "color": [[0.0, Color(1.0, 1.0, 0.92, 0.0)], [0.15, Color(1.0, 1.0, 0.92)], [0.7, Color(1.0, 0.95, 0.70)], [1.0, Color(1.0, 0.9, 0.6, 0.0)]], "tam": [0.24, 0.52], "dir": Vector3.UP, "abre": 180.0, "vel": [0.1, 0.4], "r": h * 0.30})
			Luz.soltar(o, p + Vector3.UP * h * 0.80, {"tex": "humo", "tapa": 0.8, "n": 8, "vida": 0.9, "dura": segundos, "color": [[0.0, Color(0.95, 0.97, 1.0, 0.0)], [0.2, Color(0.95, 0.97, 1.0, 0.7)], [1.0, Color(0.95, 0.97, 1.0, 0.0)]], "tam": [0.22, 0.46], "dir": Vector3.UP, "abre": 80.0, "vel": [0.1, 0.35], "r": h * 0.24})
			return true
		"frenado":
			var agua: bool = quien.vivo.clase != "rastreador"
			Luz.soltar(o, p + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.9, "n": 10, "vida": 0.8, "dura": segundos, "color": RG.ESPUMA if agua else Leon.TIERRA, "tam": [0.22, 0.45], "curva": "crece", "forma": "anillo", "r": clampf(h * 0.28, 0.3, 1.1), "dir": Vector3.UP, "abre": 40.0, "vel": [0.2, 0.7]})
			return true
		"marcado":
			var m := RG.pieza("Mira", Kit.mat(Color(1.0, 0.20, 0.12)))
			var a := RG.anima(o, p, segundos)
			a.add_child(m)
			m.top_level = true
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if not is_instance_valid(o):
					return
				var t := f * segundos
				m.global_position = (o as Node3D).global_position + Vector3.UP * (h + 0.62 + 0.05 * sin(t * 4.0))
				RG._de_cara(m)
				m.basis = m.basis.orthonormalized() * Basis(Vector3.BACK, t * 0.8) * Basis.from_scale(Vector3.ONE * 0.72 * maxf(0.001, smoothstep(0.45, 0.65, t) * (1.0 + 0.10 * sin(t * 7.0)) * (1.0 - smoothstep(segundos - 0.25, segundos, t))))
			return true
	return false


## Lo que salta del que recibe su golpe de agua o de naturaleza (lanzador.gd): gotas u hojas, en vez de cubitos. false: no es él, o es otro elemento.
static func impacto(e: Node, p: Vector3, critico: bool, calidad: int, elemento: String, quien) -> bool:
	if not es_el(quien) or not elemento in ["agua", "hielo", "naturaleza", "tierra"]:
		return false
	if calidad >= 3 or (calidad == 2 and not critico) or not is_instance_valid(e) or not e.is_inside_tree() or e.get_tree().get_node_count_in_group("chispas_astra") >= (4 if calidad == 0 else 2):
		return true
	var agua := elemento in ["agua", "hielo"]
	var n := 12 if critico else 7
	if agua:
		RG.gotas(e, p, n, 3.4, 0.15)
	else:
		RG.hojarasca(e, p, n, 0.55, 1.0, 0.9)
	var c := Color(0.62, 0.90, 1.0) if agua else Color(0.75, 0.95, 0.40)
	Luz.destello(e, p, 1.5 if critico else 0.9, 0.16, c)
	Luz.aro(e, p, Vector3.UP, 0.15, 1.5 if critico else 1.0, 0.28, Color(c, 0.85)).add_to_group("chispas_astra")
	return true


## Mientras carga (lanzador.gd): el aro del suelo que gira y las luces que suben hasta el arma, en vez de cubitos.
static func carga(e: Node, quien: Node3D, segundos: float, c: Color) -> Array:
	var p := quien.global_position
	return [Luz.marca(e, p + Vector3.UP * 0.05, 1.25, segundos, Color(c, 0.85), "runas", 1.8), Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.2, "n": 22, "vida": 0.9, "dura": segundos, "color": [[0.0, Color(c, 0.0)], [0.2, Color(c, 1.0)], [1.0, Color(c.lerp(Color.WHITE, 0.5), 0.0)]],
		"tam": [0.08, 0.20], "forma": "anillo", "r": 1.1, "hueco": 0.6, "dir": Vector3.UP, "abre": 6.0, "vel": [1.2, 2.4]})]


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ ayudas

static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		Leon._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Vector3(p.x, ctx["lanzador"]._suelo(p, p.y), p.z)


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


## Olas chicas que salen de él hacia esos ángulos (contados desde adelante) y revientan.
static func _olas(ctx: Dictionary, angs: Array, largo: float, dur: float, alto: float, ancho := 1.0) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Vector3 = q.global_position
	for ang: float in angs:
		var x := (ctx["dir"] as Vector3).rotated(Vector3.UP, ang)
		var a := RG.anima(e, o + x * 0.8, dur)
		var w := RG.pieza("Ola")
		a.add_child(w)
		w.rotation.y = atan2(x.x, x.z)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var va := 1.0 - pow(1.0 - minf(1.0, f / 0.75), 1.8)
			var p := o + x * lerpf(0.8, largo, va)
			n.global_position = Vector3(p.x, ctx["lanzador"]._suelo(p, o.y) - 0.04, p.z)
			var s := smoothstep(0.0, 0.18, f) * (1.0 - smoothstep(0.70, 1.0, f))
			w.scale = Vector3(lerpf(0.6, 1.1, va) * ancho, maxf(0.02, alto * s), lerpf(0.7, 0.95, va))
		_tras(ctx, dur * 0.66, func() -> void:
			var p := _suelo(ctx, o + x * largo)
			RG.salpica(e, p + Vector3.UP * 0.2, 0.55 * ancho, 6)
			RG.gotas(e, p + Vector3.UP * 0.3, 4, 3.0, 0.13, x * 0.5))


static func _charco(e: Node, p: Vector3, r: float, dur := 1.6) -> void:
	Luz.mancha(e, p + Vector3.UP * 0.03, r, dur, Color(0.16, 0.30, 0.42, 0.40))


## El chapuzón de siempre: agua que salta, gotas y el charco.
static func _chapuzon(ctx: Dictionary, p: Vector3, r: float, hacia := Vector3.ZERO) -> void:
	var e: Node = ctx["escena"]
	RG.salpica(e, p, r, 12)
	RG.gotas(e, p, 10, 3.6, 0.17, hacia)
	_charco(e, _suelo(ctx, p), 0.8 * r)


## La lanza en el aire, dando vueltas sobre sí misma, con el agua que arrastra. Si vuelve, da la vuelta entera y le llega a la mano.
static func _lanza(ctx: Dictionary, de: Vector3, a: Vector3, dur: float, tam: float, mat: Material = null, a_la_mano := false) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var n := RG.anima(e, de, dur)
	var l := RG.pieza("LanzaL", mat)
	n.add_child(l)
	var h := Luz.Haz.new(MAR, ESPUMA)
	n.add_child(h)
	n.paso = func(m: Node3D, f: float, _dt: float) -> void:
		var fin := RG._palma(q) if a_la_mano and is_instance_valid(q) else a
		if a_la_mano and is_instance_valid(q):
			fin = q.vivo.lugar("DedosI").origin
		var p := de.lerp(fin, f if not a_la_mano else f * f * (3.0 - 2.0 * f))
		var d := (fin - de).normalized()
		m.global_position = p
		var x := Vector3.UP.cross(d).normalized()
		l.basis = Basis(x, d.cross(x), d) * (Basis(Vector3.RIGHT, f * TAU * 2.0) if a_la_mano else Basis(Vector3.BACK, f * dur * 22.0)) * Basis.from_scale(Vector3.ONE * tam)
		h.apuntar(p - d * minf(2.4, p.distance_to(de)), p + d * 0.6 * tam, 0.11 * tam, 0.75)


# ================================================================== GUARDIÁN

## Todo el largo de la lanza, y el agua que sale disparada por la punta.
func estocada(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var de: Vector3 = (ctx["quien"] as Node3D).global_position + Vector3.UP * 1.05 + d * 0.7
	var a: Vector3 = de + d * (float(ctx["mec"].get("alcance", 3)) - 0.5)
	_trazo(e, de, a, 0.17, 0.30, MAR, ESPUMA)
	for i in 2:
		_tras(ctx, 0.03 + 0.04 * i, func() -> void: Luz.aro(e, de.lerp(a, 0.35 + 0.45 * i), d, 0.12, 0.62 - 0.12 * i, 0.28, Color(ESPUMA, 0.85)))
	_tras(ctx, 0.07, func() -> void:
		Luz.destello(e, a, 0.95, 0.16, ESPUMA)
		RG.salpica(e, a, 0.6, 8)
		RG.gotas(e, a, 9, 3.4, 0.15, d * 1.1, 0.5))


## Media vuelta: una ola redonda que los manda a todos para atrás.
func barrido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	Leon.arco(e, q.global_position + Vector3.UP * 0.95, ctx["dir"], 1.5, 2.6, PI * 1.05, 0.42, MAR, 0.0, 0.50)
	Leon.arco(e, q.global_position + Vector3.UP * 0.80, ctx["dir"], 1.2, 2.3, PI * 0.95, 0.36, ESPUMA, 0.0, 0.16)
	_olas(ctx, [-1.25, -0.62, 0.0, 0.62, 1.25], 2.5, 0.52, 0.72)
	_charco(e, q.global_position + ctx["dir"] * 1.3, 1.5, 1.4)


## El lanzazo que atraviesa a todos: un chorro derecho, con aros de espuma.
func lanzazo_largo(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 6))
	var de: Vector3 = (ctx["quien"] as Node3D).global_position + Vector3.UP * 1.05 + d * 0.7
	var a: Vector3 = de + d * (largo - 0.6)
	_trazo(e, de, a, 0.26, 0.42, MAR, ESPUMA)
	for i in 4:
		_tras(ctx, 0.03 * i, func() -> void:
			var p := de.lerp(a, (i + 0.6) / 4.0)
			Luz.aro(e, p, d, 0.15, 0.80, 0.32, Color(ESPUMA, 0.85))
			RG.gotas(e, p, 4, 2.6, 0.13, d * 0.6, 0.6))
	Luz.franja(e, _suelo(ctx, de) + Vector3.UP * 0.04, _suelo(ctx, a) + Vector3.UP * 0.04, 0.9, 0.7, Color(MAR, 0.55))
	_tras(ctx, 0.12, func() -> void: _chapuzon(ctx, a, 0.8, d * 0.6))


## La jabalina: vuela, se clava, y el agua salta.
func lanza_arrojadiza(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var a := _pecho(ctx, float(ctx["mec"].get("alcance", 9)))
	var de: Vector3 = q.vivo.lugar("DedosI").origin
	var t := maxf(0.08, float(ctx["t_impacto"]))
	_lanza(ctx, de, a, t, 1.1)
	Luz.aro(e, de + (a - de).normalized() * 0.6, a - de, 0.15, 0.9, 0.3, Color(ESPUMA, 0.8))
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 1.5, 0.2, ESPUMA)
		Luz.aro(e, a, a - de, 0.2, 1.4, 0.35, Color(MAR, 0.9))
		_chapuzon(ctx, a, 1.0)
		Leon.chispas(e, a, 10, 6.0, Leon.CHISPA_FRIA))


## La lanza de oro: atraviesa la fila entera, levanta un muro de agua a los lados y vuelve a su mano.
func lanza_del_guardian(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 10))
	_tras(ctx, float(ctx["mec"].get("retraso", 0.2)), func() -> void:
		var de: Vector3 = q.vivo.lugar("DedosI").origin
		var a: Vector3 = q.global_position + d * largo + Vector3.UP * 1.0
		var ida := 0.30
		_lanza(ctx, de, a, ida, 1.7)
		_trazo(e, de, a, 0.34, 0.50, ORO, Color(1, 0.98, 0.86), 0.6)
		Luz.relampago(e, de + d, ORO, 2.4, 7.0, 0.35)
		for i in 6:
			_tras(ctx, ida * i / 6.0, func() -> void:
				var p := _suelo(ctx, q.global_position + d * (1.4 + largo * 0.88 * i / 6.0))
				Luz.aro(e, p + Vector3.UP * 1.0, d, 0.2, 1.15, 0.36, Color(ORO, 0.8))
				for s in [-1.0, 1.0]:
					var x := d.cross(Vector3.UP) * float(s)
					RG.salpica(e, p + x * 0.5 + Vector3.UP * 0.1, 0.62, 5)
				RG.gotas(e, p + Vector3.UP * 0.3, 5, 3.4, 0.16)
				_charco(e, p, 0.7))
		_tras(ctx, ida, func() -> void:
			_chapuzon(ctx, a, 1.2)
			_lanza(ctx, a, de, 0.42, 1.3, RG.luz_de(MAR, ESPUMA), true)))


## Tablas de luz que dan vueltas alrededor del amigo: lo que le pase, lo recibe él.
func cubrir_aliado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx.get("aliado", null)
	if o == null or not is_instance_valid(o):
		o = q
	var dur := float(ctx["mec"].get("duracion", 5))
	_chapuzon(ctx, (o as Node3D).global_position + Vector3.UP * 0.1, 0.9)
	Luz.onda(e, (o as Node3D).global_position + Vector3.UP * 0.06, 0.3, 1.8, 0.45, MAR)
	var a := RG.muchas(o, (o as Node3D).global_position, "Tabla", 3, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 3.0 + t * 1.5
		var k := smoothstep(0.0, 0.25, t - 0.05 * i) * (1.0 - smoothstep(dur - 0.35, dur, t)) * 0.92
		return Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), Vector3(sin(g), 0, cos(g)) * 1.15 + Vector3.UP * (0.95 + 0.06 * sin(t * 3.0 + i * 2.0))), RG.luz_de(MAR, ESPUMA))
	a.add_child(_brisa(1.1, dur))


## Burbujas que suben despacio mientras algo dura.
static func _brisa(r: float, dur: float) -> Node3D:
	var n := Node3D.new()
	n.ready.connect(func() -> void: Luz.soltar(n, n.global_position + Vector3.UP * 0.2, {"tex": "burbuja", "tapa": 0.6, "n": 9, "vida": 1.5, "dura": maxf(0.1, dur - 0.8), "color": Luz.BURBUJA, "tam": [0.07, 0.17], "curva": "crece", "forma": "anillo", "r": r, "hueco": 0.4,
			"dir": Vector3.UP, "abre": 14.0, "vel": [0.6, 1.2]}))
	return n


## Nadie pasa: a los lados de su tabla se paran otras cuatro, de luz, una por una.
func muro_de_escudos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 4))
	var k0: float = Leon._porte(q)
	var orden := [-1.0, 1.0, -2.0, 2.0]
	RG.muchas(q, q.global_position, "Tabla", 4, dur, func(i: int, t: float) -> Transform3D:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)
		var s := t - 0.10 - 0.07 * i
		var sale := clampf(s / 0.16, 0.0, 1.0)
		var va := smoothstep(dur - 0.35, dur, t)
		var u: float = orden[i]
		var g: float = q.vivo.global_rotation.y - u * 0.60
		var tam := 0.86 * k0 * (1.0 + 0.16 * sin(minf(PI, maxf(0.0, s - 0.10) * 14.0))) * (1.0 - va)
		return Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3.ONE * maxf(0.001, tam * sale)), Vector3(sin(g), 0, cos(g)) * 1.42 * k0 + Vector3.UP * (0.66 * k0 * sale - 0.5 * va + 0.03 * sin(t * 3.0 + i))), RG.luz_de(MAR, ESPUMA))
	for i in 4:
		_tras(ctx, 0.12 + 0.07 * i, func() -> void:
			var g: float = q.vivo.global_rotation.y - float(orden[i]) * 0.60
			RG.salpica(e, q.global_position + Vector3(sin(g), 0, cos(g)) * 1.42 * k0 + Vector3.UP * 0.1, 0.55, 6))
	Leon.arco(e, q.global_position + Vector3.UP * 0.10, Leon._frente(q), 1.4 * k0, 2.0 * k0, 2.4, 0.5, MAR, 0.0, 0.4)


## ¡Tablazo! La ola sale con él.
func embate_de_escudo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p: Vector3 = q.global_position + d * 1.25 + Vector3.UP * 0.95
	Luz.destello(e, p, 1.7, 0.18, ESPUMA)
	Luz.aro(e, p, d, 0.35, 1.9, 0.34, Color(ESPUMA, 0.95))
	Luz.aro(e, p + d * 0.4, d, 0.25, 1.3, 0.42, Color(MAR, 0.9))
	RG.salpica(e, p, 0.9, 12)
	RG.gotas(e, p, 12, 3.8, 0.18, d * 1.2, 0.6)
	_olas(ctx, [-0.52, 0.0, 0.52], 2.6, 0.50, 0.85)


## Planta el quitasol: al que se mete debajo se le pasa todo.
func fortin(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 4))
	var dur := float(mec.get("duracion", 6))
	var o: Vector3 = q.global_position
	var fr: Vector3 = Leon._frente(q)
	var p := _suelo(ctx, o - fr * 0.55 - fr.cross(Vector3.UP) * 0.95)                          # atrás y a su izquierda: a él no lo atraviesa y no le tapa la cara
	_tras(ctx, 0.10, func() -> void:
		var a := RG.anima(e, p, dur)
		var w := RG.pieza("Quitasol")
		a.add_child(w)
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var cae := minf(1.0, t / 0.14)
			var abre := smoothstep(0.14, 0.42, t) + 0.10 * sin(minf(PI, maxf(0.0, t - 0.36) * 11.0))
			var va := smoothstep(dur - 0.35, dur, t)
			var x := lerpf(0.10, 1.42, abre) * (1.0 - 0.94 * va)
			w.scale = Vector3(x, 1.36 * (1.0 - 0.9 * smoothstep(dur - 0.2, dur, t)), x)
			w.position.y = 3.0 * (1.0 - cae) * (1.0 - cae)
			w.rotation = Vector3(0.05 * sin(t * 1.7) - 0.08 * fr.z, t * 0.10, 0.05 * cos(t * 1.4) + 0.08 * fr.x))
	_tras(ctx, 0.24, func() -> void:
		RG.terrones(e, p, 6, 2.4, 0.13)
		Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 14, "vida": 0.8, "color": PIEL_DE_PLAYA, "tam": [0.3, 0.6], "curva": "crece", "forma": "anillo", "r": 0.2, "afuera": true, "alza": 0.4, "vel": [1.0, 2.2], "freno": 2.5})
		Luz.onda(e, o + Vector3.UP * 0.06, 0.4, r + 0.2, 0.55, ORO))
	Luz.marca(e, o + Vector3.UP * 0.05, r, dur, Color(ORO, 0.55), "anillo", 0.12)
	Luz.mancha(e, o + Vector3.UP * 0.03, r, dur, Color(0.95, 0.84, 0.60, 0.30))
	for i in int(dur) - 1:                                                    # cada segundo, una ola mansa que llega hasta el borde y cura
		_tras(ctx, 1.0 + i, func() -> void:
			Luz.onda(e, o + Vector3.UP * 0.06, 0.3, r, 0.9, Color(MAR, 0.7))
			RG.savia(e as Node3D, o + Vector3.UP * 0.2, r * 0.75, 12))


## La bandera de la playa cuidada: roja y amarilla, con su huella. Ahí nos juntamos.
func bandera_del_bando(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 4))
	var dur := float(mec.get("duracion", 10))
	var p := _suelo(ctx, ctx["punto"])
	var x: Vector3 = (ctx["dir"] as Vector3).cross(Vector3.UP).normalized()
	var a := RG.anima(e, p, dur)
	var palo := Node3D.new()
	a.add_child(palo)
	palo.basis = Basis(x, Vector3.UP, x.cross(Vector3.UP))
	palo.add_child(RG.pieza("Asta"))
	var tiras := []
	for i in 7:
		var m := RG.pieza("Tela%d" % i)
		palo.add_child(m)
		tiras.append(m)
	var onda_ := func(u: float, t: float) -> float: return 0.20 * u * sin(t * 5.2 - u * 5.5) + 0.05 * u * sin(t * 9.1 - u * 9.0)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var cae := minf(1.0, t / 0.16)
		var va := smoothstep(dur - 0.3, dur, t)
		palo.position.y = 4.0 * (1.0 - cae) * (1.0 - cae) - 3.4 * va
		palo.rotation.x = 0.0
		var abre := smoothstep(0.10, 0.45, t)
		var px := 0.045
		for i in 7:                                                            # cada tira se inclina hasta donde empieza la que sigue: la tela no se corta
			var z0: float = onda_.call(i / 7.0, t)
			var z1: float = onda_.call((i + 1) / 7.0, t)
			var an := 0.20 * abre * 1.15
			(tiras[i] as Node3D).transform = Transform3D(Basis(Vector3(an / 0.20, 0, (z1 - z0) / 0.20), Vector3(0, 1.10, 0), Vector3(0, 0, 1)), Vector3(px, 2.64 - 0.05 * i / 7.0 * (1.0 - abre) - 0.012 * i, z0))
			px += an
	_tras(ctx, 0.16, func() -> void:
		RG.terrones(e, p, 7, 2.6, 0.14)
		Leon.polvo(e, p, 0.8, 10, 0.4, 0.45)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r + 0.2, 0.6, ORO)
		Luz.marca(e, p + Vector3.UP * 0.05, r, dur - 0.2, Color(ORO, 0.60), "anillo", 0.15)
		Luz.relampago(e, p + Vector3.UP * 1.4, ORO, 1.8, 6.0, 0.4))


static func _boquita(q: Node3D) -> Vector3:
	return q.vivo.lugar("Cabeza").origin + (Leon._frente(q) * 0.62 + Vector3.UP * 0.02) * Leon._porte(q)


## ¡Piiii! Se ve el pitazo: aros que le llegan de frente y lo dejan mareado.
func silbato(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var a := _pecho(ctx, 3.0) + Vector3.UP * 0.2
	for i in 5:
		_tras(ctx, 0.10 + 0.055 * i, func() -> void:
			var de := _boquita(q)
			var d := (a - de).normalized()
			Luz.aro(e, de + d * (0.15 + 0.10 * i), d, 0.10, 0.45 + 0.10 * i, 0.30, Color(ESPUMA, 0.95))
			_vuela_aro(e, de, a, 0.22, Color(MAR if i % 2 else ESPUMA, 0.9)))
	_tras(ctx, 0.32, func() -> void:
		Luz.destello(e, a, 1.0, 0.18, ESPUMA)
		Luz.aro(e, a, a - q.global_position, 0.2, 1.0, 0.3, Color(MAR, 0.9))
		Leon.chispas(e, a, 9, 4.0, Leon.CHISPA_FRIA))


static func _vuela_aro(e: Node, de: Vector3, a: Vector3, dur: float, color: Color) -> void:
	for k in 4:
		var u := (k + 1) / 4.0
		var t := dur * u
		(e as Node).get_tree().create_timer(t).timeout.connect(func() -> void:
			if is_instance_valid(e):
				Luz.aro(e, de.lerp(a, u), a - de, 0.12 + 0.22 * u, 0.30 + 0.42 * u, 0.24, color))


## ¡Voy! Corre abriendo el agua: dos olas a los lados y la estela detrás.
func persecucion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var x := d.cross(Vector3.UP).normalized()
	var dur := 0.46
	var o: Vector3 = q.global_position
	for s: float in [-1.0, 1.0]:
		var a := RG.anima(e, o, dur)
		var w := RG.pieza("Ola")
		a.add_child(w)
		w.rotation.y = atan2(d.x, d.z) - s * 0.9
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			if is_instance_valid(q):
				n.global_position = q.global_position + x * s * 0.85 - d * 0.15
			w.scale = Vector3(0.85, maxf(0.02, 0.85 * smoothstep(0.0, 0.2, f) * (1.0 - smoothstep(0.75, 1.0, f))), 0.85)
	for i in 7:
		_tras(ctx, dur * i / 7.0, func() -> void:
			var p: Vector3 = q.global_position
			RG.salpica(e, p + Vector3.UP * 0.12, 0.6, 6)
			RG.gotas(e, p + Vector3.UP * 0.3, 4, 3.2, 0.14, -d * 0.8)
			_charco(e, p, 0.7, 1.2))
	_tras(ctx, maxf(0.10, float(ctx["t_impacto"])), func() -> void:
		var p := _pecho(ctx, 1.4)
		Luz.aro(e, p, d, 0.3, 1.5, 0.34, Color(ESPUMA, 0.95))
		_chapuzon(ctx, p, 1.0, d * 0.7))


## El flotador da vueltas por el aire, le cae encima y se le aprieta: rescatado, quiera o no.
static func _flotador(ctx: Dictionary, o: Node3D, de: Vector3, vuela: float, dur: float, alto: float, gira := 1.0) -> void:
	var e: Node = ctx["escena"]
	var h := _alto(o)
	var r := clampf(h * 0.36, 0.42, 1.5) / 0.40                              # justo alrededor de su cuerpo
	var a := RG.anima(e, de, vuela + dur)
	var w := RG.pieza("Flotador")
	a.add_child(w)
	var ulti := [o.global_position]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (vuela + dur)
		if is_instance_valid(o):
			ulti[0] = o.global_position
		var fin: Vector3 = ulti[0] + Vector3.UP * h * alto
		if t < vuela:
			var u := t / vuela
			n.global_position = de.lerp(fin + Vector3.UP * h * 0.75, u) + Vector3.UP * sin(PI * u) * 0.7
			w.basis = Basis(Vector3.UP, t * 26.0 * gira) * Basis(Vector3.RIGHT, 0.5 * (1.0 - u)) * Basis.from_scale(Vector3.ONE * lerpf(0.8, r * 1.15, u))
			return
		var s := t - vuela
		var baja := minf(1.0, s / 0.10)
		var va := smoothstep(dur - 0.22, dur, s)
		n.global_position = fin + Vector3.UP * (h * 0.75 * (1.0 - baja) + 0.02 * sin(s * 9.0) + 0.6 * va)
		var ap := r * (1.0 + 0.16 * exp(-s * 9.0) * cos(s * 34.0) + 0.02 * sin(s * 8.0)) * (1.0 - 0.9 * va)
		w.basis = Basis(Vector3.UP, (vuela * 26.0 + 2.0 * (1.0 - exp(-s * 5.0))) * gira) * Basis(Vector3.RIGHT, 0.06 * sin(s * 7.0)) * Basis.from_scale(Vector3(ap, r * 0.95 * (1.0 - 0.9 * va), ap))


func esposas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	_flotador(ctx, o, q.vivo.lugar("DedosD").origin, 0.16, float(ctx["mec"]["estado"]["s"]), 0.42)
	_tras(ctx, 0.26, func() -> void:
		if is_instance_valid(o):
			_chapuzon(ctx, (o as Node3D).global_position + Vector3.UP * 0.4, 0.9)
			Luz.onda(e, (o as Node3D).global_position + Vector3.UP * 0.06, 0.3, 1.5, 0.4, MAR))


## Ladra a los cuatro lados: tres ondas de sonido por el suelo, y cierra golpeando con la lanza.
func redada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var r := float(ctx["mec"].get("radio", 4))
	var o: Vector3 = q.global_position
	for i in 3:
		_tras(ctx, 0.17 * i, func() -> void:
			Luz.onda(e, o + Vector3.UP * (0.08 + 0.02 * i), 0.4, r + 0.2, 0.55, Color(1.0, 0.45, 0.30, 0.9) if i % 2 == 0 else Color(MAR, 0.9))
			var g: float = q.vivo.global_rotation.y
			var p := _boquita(q)
			for k in 2:
				Luz.aro(e, p + Vector3(sin(g), 0, cos(g)) * 0.35 * k, Vector3(sin(g), 0, cos(g)), 0.14, 0.75 + 0.25 * k, 0.30, Color(ESPUMA, 0.9)))
	_tras(ctx, 0.20, func() -> void:
		for i in 9:
			var g := TAU * i / 9.0
			var p := _suelo(ctx, o + Vector3(sin(g), 0, cos(g)) * r * 0.78)
			RG.salpica(e, p + Vector3.UP * 0.15, 0.6, 5)
			RG.gotas(e, p + Vector3.UP * 0.2, 3, 3.2, 0.14))
	_tras(ctx, 0.585, func() -> void:
		var p := _suelo(ctx, q.vivo.lugar("DedosI").origin)
		Leon.grietas(e, p, 1.3, 7, Color(0.55, 0.90, 1.0, 1.0), 1.4)
		Leon.piedras(e, p, 7, 3.4, 0.16)
		Leon.polvo(e, p, 1.0, 10, 0.4, 0.45)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.2, r, 0.5, ORO))


## «Quieto.» Dos flotadores, uno arriba y otro abajo, y el piso marcado: de ahí no se mueve.
func orden_de_arresto(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var dur := float(ctx["mec"]["estado"]["s"])
	var de: Vector3 = q.vivo.lugar("DedosD").origin
	_flotador(ctx, o, de, 0.20, dur, 0.58)
	_tras(ctx, 0.09, func() -> void:
		if is_instance_valid(o):
			_flotador(ctx, o, de, 0.20, dur - 0.09, 0.18, -1.0))
	_tras(ctx, 0.32, func() -> void:
		if is_instance_valid(o):
			var p: Vector3 = (o as Node3D).global_position
			_chapuzon(ctx, p + Vector3.UP * 0.3, 1.0)
			Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.9, 0.45, ORO)
			Luz.marca(e, p + Vector3.UP * 0.05, 1.4, dur - 0.3, Color(1.0, 0.42, 0.28, 0.8), "anillo", 0.6)
			Luz.relampago(e, p + Vector3.UP * 1.2, MAR, 1.8, 5.0, 0.35))


# ================================================================== RASTREADOR

static func _boca(q: Node3D) -> Vector3:
	return q.vivo.punta_arma()


## Fogonazo: el destello, las chispas que saltan para adelante, el humo que se queda y la luz que da en las cosas.
static func _fogon(e: Node, p: Vector3, d: Vector3, k := 1.0) -> void:
	Luz.destello(e, p + d * 0.16 * k, 1.15 * k, 0.10, Color(1.0, 0.90, 0.62))
	Luz.soltar(e, p, {"tex": "llama", "n": int(7 + 5 * k), "vida": 0.13, "color": Luz.FUEGO, "tam": [0.20 * k, 0.42 * k], "dir": d, "abre": 16.0, "vel": [3.0 * k, 8.0 * k], "r": 0.04})
	Leon.chispas(e, p + d * 0.1, int(6 + 4 * k), 8.0, Luz.CHISPA, d, 26.0, 0.06)
	Luz.soltar(e, p + d * 0.2, {"tex": "humo", "tapa": 0.85, "n": int(5 + 4 * k), "vida": 0.9, "color": HUMO, "tam": [0.22 * k, 0.50 * k], "curva": "crece", "dir": d + Vector3.UP * 0.25, "abre": 22.0, "vel": [0.7, 2.6 * k], "freno": 2.6, "gira": 50.0, "grav": Vector3(0, 0.5, 0)})
	Luz.relampago(e, p + d * 0.3, FUEGO, 1.7 * k, 4.0 + 1.5 * k, 0.12)


## La vaina (o el cartucho) que salta para el lado, rebota y se queda un ratito en el suelo.
static func _salta(e: Node, p: Vector3, d: Vector3, y: float, nombre := "Vaina", tam := 1.0) -> void:
	var x := d.cross(Vector3.UP).normalized()
	var v := x * randf_range(1.0, 1.9) + Vector3.UP * randf_range(2.4, 3.2) - d * randf_range(0.1, 0.8)
	var cae := (v.y + sqrt(v.y * v.y + 28.0 * maxf(0.05, p.y - y))) / 14.0
	var g := randf() * TAU
	RG.muchas(e, p, nombre, 1, 1.7, func(_i: int, t: float) -> Transform3D:
		var pos := v * t + Vector3.DOWN * 7.0 * t * t
		if t > cae:
			var s := t - cae
			pos = Vector3(v.x, 0, v.z) * (cae + 0.35 * minf(s, 0.35)) + Vector3.UP * (y - p.y + 0.05 + maxf(0.0, 1.3 * s - 7.0 * s * s))
		return Transform3D(Basis(Vector3.UP, g + minf(t, cae + 0.3) * 9.0) * Basis(Vector3.RIGHT, minf(t, cae) * 17.0 if t < cae else 0.0) * Basis.from_scale(Vector3.ONE * tam * 0.62 * maxf(0.001, 1.0 - smoothstep(1.45, 1.7, t))), pos))


## Una bala que se ve pasar: la bala y la raya de luz que deja. Devuelve lo que tarda.
static func _tiro(e: Node, de: Vector3, a: Vector3, rapidez: float, k := 1.0, color := FUEGO, pega := true) -> float:
	var d := a - de
	var largo := maxf(0.1, d.length())
	d /= largo
	var t1 := largo / rapidez
	var dur := t1 + 0.10
	var n := RG.anima(e, de, dur)
	var b := RG.pieza("Bala")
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
		b.basis = Basis(x, d.cross(x), d) * Basis(Vector3.BACK, t * 40.0) * Basis.from_scale(Vector3.ONE * (0.18 + 0.42 * k))
		var cola := maxf(0.0, largo * u - (1.3 + 0.9 * k) * (1.0 - smoothstep(t1, dur, t)))
		h.apuntar(de + d * cola, p, 0.012 + 0.024 * k, 0.95 * (1.0 - smoothstep(t1, dur, t)))
	if pega:
		n.al_final = func(_m: Node3D) -> void: pass
		e.get_tree().create_timer(t1).timeout.connect(func() -> void:
			if is_instance_valid(e):
				_pega(e, a, -d, k, color))
	return t1


static func _pega(e: Node, p: Vector3, d: Vector3, k: float, color := FUEGO) -> void:
	Luz.destello(e, p, 0.55 * k, 0.12, Color(1.0, 0.94, 0.75) if color == FUEGO else color)
	Leon.chispas(e, p, int(5 + 4 * k), 5.5, Luz.CHISPA, (d + Vector3.UP * 0.5).normalized(), 55.0, 0.055 * (0.7 + 0.3 * k))
	Luz.soltar(e, p, {"tex": "humo", "tapa": 0.8, "n": int(3 + 2 * k), "vida": 0.5, "color": Luz.POLVO, "tam": [0.15 * k, 0.32 * k], "curva": "crece", "dir": d, "abre": 50.0, "vel": [0.6, 1.6]})


## Los perdigones: salen abiertos, dejan una rayita cada uno y donde caen saltan chispas y tierra.
static func _perdigones(ctx: Dictionary, de: Vector3, d: Vector3, alcance: float, angulo: float, n: int, k := 1.0) -> void:
	var e: Node = ctx["escena"]
	var v := []
	for i in n:
		var g := deg_to_rad(lerpf(-angulo / 2.0, angulo / 2.0, (i + 0.5 + randf_range(-0.35, 0.35)) / n))
		v.append(d.rotated(Vector3.UP, g) * alcance * randf_range(0.80, 1.0) + Vector3.UP * randf_range(-0.75, 0.15))
	var t1 := 0.17
	RG.muchas(e, de, "Perdigon", n, t1, func(i: int, t: float) -> Transform3D: return Transform3D(Basis.from_scale(Vector3.ONE * 0.10 * k), (v[i] as Vector3) * t / t1))
	for i in n:
		_trazo(e, de, de + (v[i] as Vector3), 0.016 * k, 0.22, FUEGO, Color(1, 0.98, 0.9), 0.7)
	_tras(ctx, t1, func() -> void:
		for i in n:
			var p: Vector3 = de + (v[i] as Vector3)
			if i % 2 == 0:
				Leon.chispas(e, p, 4, 4.0, Luz.CHISPA, Vector3.UP, 55.0, 0.045)
			else:
				Luz.soltar(e, p, {"tex": "humo", "tapa": 0.85, "n": 3, "vida": 0.55, "color": Leon.TIERRA, "tam": [0.18, 0.36], "curva": "crece", "dir": Vector3.UP, "abre": 45.0, "vel": [0.5, 1.4]}))


static func _patea(ctx: Dictionary, k: float) -> void:                       # el retroceso levanta tierra a sus pies
	var q: Node3D = ctx["quien"]
	Luz.soltar(ctx["escena"], q.global_position - (ctx["dir"] as Vector3) * 0.35 + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": int(8 * k), "vida": 0.7, "color": Leon.TIERRA, "tam": [0.25, 0.5], "curva": "crece", "dir": -(ctx["dir"] as Vector3) + Vector3.UP * 0.5, "abre": 40.0, "vel": [0.8, 2.2 * k], "freno": 2.0})


## Escopetazo: ¡pum! y todo lo de adelante lo siente.
func virote_certero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	_fogon(e, p, d, 1.5)
	Luz.aro(e, p + d * 0.25, d, 0.12, 0.85, 0.24, Color(1.0, 0.92, 0.75, 0.8))
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4.5)) - 0.6, float(ctx["mec"].get("angulo", 70)), 11)
	_patea(ctx, 1.0)
	_tras(ctx, 0.28, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Cartucho", 0.95))


## Cuatro tiros seguidos al de enfrente. Saltan los cartuchos.
func rafaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	for i in int(ctx["mec"].get("golpes", 4)):
		_tras(ctx, float(ctx["mec"].get("retraso", 0.15)) + i * float(ctx["mec"].get("cada", 0.15)) - 0.03, func() -> void:
			var p := _boca(q)
			var a := _pecho(ctx, 5.0)
			_fogon(e, p, (a - p).normalized(), 1.0)
			for k in 3:
				_tiro(e, p, a + Vector3(randf_range(-0.3, 0.3), randf_range(-0.35, 0.3), randf_range(-0.3, 0.3)), 34.0, 0.62)
			_salta(e, p - d * 0.7, d, q.global_position.y, "Cartucho", 0.9))


## Los dos cañones a la vez.
func disparo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	_fogon(e, p, d, 2.4)
	for i in 2:
		Luz.aro(e, p + d * (0.3 + 0.7 * i), d, 0.2, 1.4 - 0.4 * i, 0.30, Color(1.0, 0.88, 0.62, 0.9))
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4)) - 0.5, float(ctx["mec"].get("angulo", 50)), 18, 1.15)
	_patea(ctx, 2.0)
	Leon.piedras(e, q.global_position + d * 0.4, 5, 2.6, 0.13)
	for i in 2:
		_tras(ctx, 0.36 + 0.07 * i, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Cartucho", 0.95))


## La bala gorda: pasa por el medio de todos, y se le ve el camino en el aire.
func virote_perforante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 7))
	var p := _boca(q)
	var a := Vector3(q.global_position.x, p.y - 0.25, q.global_position.z) + d * largo
	_fogon(e, p, d, 1.7)
	_tiro(e, p, a, 30.0, 2.4)
	_trazo(e, p, a, 0.13, 0.42, ORO, Color(1, 0.98, 0.88), 0.55)
	for i in 5:
		_tras(ctx, 0.045 * i, func() -> void:
			var c := p.lerp(a, (i + 0.8) / 5.5)
			Luz.aro(e, c, d, 0.12, 0.85, 0.32, Color(1.0, 0.88, 0.58, 0.85))
			Luz.soltar(e, _suelo(ctx, c) + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 5, "vida": 0.7, "color": Leon.TIERRA, "tam": [0.25, 0.5], "curva": "crece", "dir": Vector3.UP + d * 0.8, "abre": 40.0, "vel": [0.8, 2.0]}))
	_patea(ctx, 1.4)
	_tras(ctx, 0.34, func() -> void: _salta(e, _boca(q) - d * 0.7, d, q.global_position.y, "Cartucho", 1.0))


## Cartuchos de fuego: una llamarada que barre todo lo de adelante y deja el pasto ardiendo.
func disparo_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var mec: Dictionary = ctx["mec"]
	var largo := float(mec.get("alcance", 6))
	var ang := float(mec.get("angulo", 80))
	_tras(ctx, float(mec.get("retraso", 0.3)) - 0.20, func() -> void:
		var p := _boca(q)
		_fogon(e, p, d, 2.6)
		Luz.relampago(e, p + d * 2.0, Color(1.0, 0.55, 0.20), 4.0, 11.0, 0.7)
		for i in 7:
			var x := d.rotated(Vector3.UP, deg_to_rad(lerpf(-ang * 0.42, ang * 0.42, i / 6.0)))
			Luz.soltar(e, p, {"tex": "llama", "n": 15, "vida": 0.50, "dura": 0.16, "color": Luz.FUEGO, "tam": [0.55, 1.15], "curva": "crece", "dir": x - Vector3.UP * 0.05, "abre": 7.0, "vel": [largo * 2.0, largo * 2.7], "freno": largo * 1.9, "r": 0.06, "gira": 90.0})
			Leon.chispas(e, p, 5, largo * 2.2, Luz.CHISPA, x, 9.0, 0.06)
			_tras(ctx, 0.16 + 0.02 * absf(i - 3), func() -> void:
				for u in [0.48, 0.86]:
					var c := _suelo(ctx, q.global_position + x * largo * float(u))
					Luz.mancha(e, c + Vector3.UP * 0.03, 0.75, 3.0, Color(0.10, 0.07, 0.05, 0.70))
					Luz.soltar(e, c + Vector3.UP * 0.05, {"tex": "llama", "n": 5, "vida": 0.55, "dura": 1.5, "color": Luz.FUEGO, "tam": [0.22, 0.48], "dir": Vector3.UP, "abre": 14.0, "vel": [0.7, 1.5], "forma": "caja", "caja": Vector3(0.32, 0.02, 0.32)}))
		Luz.soltar(e, p + d * largo * 0.45, {"tex": "humo", "tapa": 0.8, "n": 12, "vida": 1.5, "color": Luz.HUMO, "tam": [0.7, 1.4], "curva": "crece", "forma": "caja", "caja": Vector3(1.4, 0.2, 1.4), "dir": Vector3.UP, "abre": 20.0, "vel": [0.6, 1.5]})
		_patea(ctx, 1.8))


static func _pistola(q: Node3D, i: int) -> Vector3:                         # la que está bajando: primero la derecha
	return q.vivo.boca("I" if i % 2 == 0 else "D")


## A las patas: la tierra se levanta en cuñas y no lo suelta.
func cepo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pistola(q, 0)
	var o = ctx["principal"]
	var en: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else ctx["punto"]
	var a := en + Vector3.UP * 0.25
	_fogon(e, p, (a - p).normalized(), 0.9)
	_salta(e, p, ctx["dir"], q.global_position.y)
	var t := maxf(0.05, float(ctx["t_impacto"]))
	_tiro(e, p, a, p.distance_to(a) / t, 1.0)
	_tras(ctx, t, func() -> void:
		var b: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else en
		var r := 0.62 if o == null or not is_instance_valid(o) else clampf(_alto(o) * 0.36, 0.42, 1.5)
		var L := []
		for i in 7:
			var g := TAU * i / 7.0 + 0.3
			L.append([Vector3(cos(g), 0, sin(g)) * r, -Vector3(cos(g), 0, sin(g)), 0.42 + 0.10 * (i % 2), 0.012 * i])
		Leon.cunas(e, b, L, float(ctx["mec"]["estado"]["s"]))
		Leon.piedras(e, b, 8, 3.4, 0.16)
		Leon.grietas(e, b, 1.1, 6, Color(1.0, 0.72, 0.30, 1.0), 1.4)
		Leon.polvo(e, b, 0.8, 10, 0.4, 0.45))


## Que llueva: las dos sin parar sobre el mismo lugar. Cada bala levanta tierra.
func red(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var c: Vector3 = ctx["punto"]
	var r := float(mec.get("radio", 2.5))
	var n := int(mec.get("golpes", 5)) * 2
	var cada := float(mec.get("cada", 0.2)) / 2.0
	Luz.marca(e, _suelo(ctx, c) + Vector3.UP * 0.05, r, n * cada + 0.5, Color(ORO, 0.65), "anillo", 0.4)
	for i in n:
		_tras(ctx, i * cada, func() -> void:
			var p := _pistola(q, i + 1)
			var g := i * 2.39996
			var a := _suelo(ctx, c + Vector3(cos(g), 0, sin(g)) * r * 0.86 * sqrt((i + 0.5) / n)) + Vector3.UP * 0.05
			_fogon(e, p, (a - p).normalized(), 0.75)
			_salta(e, p, ctx["dir"], q.global_position.y)
			var t := _tiro(e, p, a, 38.0, 0.9)
			_tras(ctx, t, func() -> void:
				Leon.piedras(e, a, 3, 3.0, 0.13)
				Luz.soltar(e, a, {"tex": "humo", "tapa": 0.9, "n": 5, "vida": 0.7, "color": Leon.TIERRA, "tam": [0.25, 0.55], "curva": "crece", "dir": Vector3.UP, "abre": 25.0, "vel": [1.0, 2.6]})
				Luz.onda(e, a, 0.08, 0.6, 0.25, Color(1.0, 0.90, 0.65, 0.7))))


## Vacía los dos cargadores: una, la otra, una, la otra.
func boleadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	for i in int(mec.get("golpes", 6)):
		_tras(ctx, float(ctx["t_impacto"]) + i * float(mec.get("cada", 0.12)) - 0.05, func() -> void:
			var p := _pistola(q, i)
			var a := _pecho(ctx, 7.0) + Vector3(randf_range(-0.15, 0.15), randf_range(-0.25, 0.25), randf_range(-0.15, 0.15))
			_fogon(e, p, (a - p).normalized(), 0.95)
			_tiro(e, p, a, 40.0, 1.0)
			_salta(e, p, ctx["dir"], q.global_position.y))


## La bala blanca: revienta en una luz que no deja ver nada.
func trampa_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pistola(q, 1)
	var a := _pecho(ctx, 7.0) + Vector3.UP * 0.2
	var t := maxf(0.05, float(ctx["t_impacto"]))
	_fogon(e, p, (a - p).normalized(), 0.9)
	_salta(e, p, ctx["dir"], q.global_position.y)
	_tiro(e, p, a, p.distance_to(a) / t, 1.1, Color(0.85, 0.95, 1.0))
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 4.2, 0.40, Color(1, 1, 1))
		Luz.destello(e, a, 2.2, 0.65, Color(0.90, 0.96, 1.0), "suave")
		Luz.relampago(e, a, Color(1, 1, 1), 5.0, 9.0, 0.5)
		Luz.onda(e, _suelo(ctx, a) + Vector3.UP * 0.06, 0.3, 2.4, 0.4, Color(1, 1, 1, 0.9))
		Leon.chispas(e, a, 22, 7.0, Leon.CHISPA_FRIA)
		Luz.soltar(e, a, {"tex": "humo", "tapa": 0.7, "n": 12, "vida": 1.1, "color": HUMO, "tam": [0.5, 1.0], "curva": "crece", "forma": "bola", "r": 0.3, "afuera": true, "vel": [0.8, 1.8], "freno": 1.5}))


## Gira con los brazos abiertos y le toca a todo el mundo.
func campo_minado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 5))
	var n := int(mec.get("golpes", 8))
	var cada := float(mec.get("cada", 0.25))
	Luz.marca(e, q.global_position + Vector3.UP * 0.05, r, n * cada + 0.4, Color(ORO, 0.55), "anillo", 1.2)
	for i in n:
		_tras(ctx, cada * (i + 0.5), func() -> void:
			var c: Vector3 = q.global_position
			for l in ["I", "D"]:
				var p: Vector3 = q.vivo.boca(l)
				var d := Vector3(p.x - c.x, 0.0, p.z - c.z).normalized()
				var a := _suelo(ctx, c + d * r) + Vector3.UP * 0.35
				_fogon(e, p, d, 0.85)
				_tiro(e, p, a, 40.0, 1.0)
				_salta(e, p, d, c.y)
			Luz.onda(e, c + Vector3.UP * 0.07, 0.5, r * 0.6, 0.3, Color(1.0, 0.88, 0.60, 0.45)))


## La raya roja de la mira lo busca, y la cruz se le cierra encima.
func marcar_presa(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var rojo := Color(1.0, 0.16, 0.10)
	var n := RG.anima(e, q.global_position, 1.1)
	var h := Luz.Haz.new(rojo, Color(1.0, 0.65, 0.55))
	n.add_child(h)
	var m := RG.pieza("Mira", Kit.mat(Color(1.0, 0.20, 0.12)))
	n.add_child(m)
	m.top_level = true
	var mano := clampf(_alto(o) * 0.55, 0.7, 2.4)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(o) or not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		var t := f * 1.1
		var a: Vector3 = Leon._pecho_de(o, 0.62)
		h.apuntar(_boca(q), a + Vector3(sin(t * 17.0), cos(t * 13.0), 0) * 0.35 * (1.0 - smoothstep(0.0, 0.35, t)), 0.022, (1.0 - smoothstep(0.65, 0.85, t)) * 0.9)
		var k := lerpf(3.4, 1.0, 1.0 - pow(1.0 - clampf((t - 0.12) / 0.30, 0.0, 1.0), 3.0)) * mano
		m.global_position = a
		RG._de_cara(m)
		m.basis = m.basis.orthonormalized() * Basis(Vector3.BACK, 2.4 * (1.0 - smoothstep(0.12, 0.45, t))) * Basis.from_scale(Vector3.ONE * maxf(0.001, k * smoothstep(0.08, 0.16, t) * (1.0 + 0.12 * sin(maxf(0.0, t - 0.45) * 26.0) * exp(-maxf(0.0, t - 0.45) * 6.0)) * (1.0 - smoothstep(0.92, 1.08, t))))
	_tras(ctx, 0.42, func() -> void:
		if is_instance_valid(o):
			Luz.destello(e, Leon._pecho_de(o, 0.62), 0.9, 0.16, rojo))


## Seco y de lejos. Le pasa tan cerca que se queda sin saber qué hacer.
func aullido_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	var a := _pecho(ctx, 14.0)
	_fogon(e, p, d, 1.3)
	_trazo(e, p, a, 0.05, 0.28, FUEGO, Color(1, 1, 1), 0.3)
	var t := _tiro(e, p, a, 70.0, 1.3)
	_tras(ctx, t, func() -> void:
		Luz.aro(e, a, d, 0.15, 1.2, 0.32, Color(1.0, 0.92, 0.70, 0.9))
		Luz.aro(e, a, d, 0.10, 0.7, 0.45, Color(1.0, 1.0, 1.0, 0.8)))
	_tras(ctx, 0.30, func() -> void: _salta(e, _boca(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.2))


## Culatazo.
func mordisco(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pecho(ctx, 1.3)
	Leon.arco(e, q.global_position + Vector3.UP * 1.0, ctx["dir"], 0.9, 1.5, 2.0, 0.26, ORO, 0.0, 0.45, false, 0.9, true)
	_tras(ctx, 0.05, func() -> void:
		Luz.destello(e, p, 1.3, 0.16, Color(1.0, 0.95, 0.80))
		Luz.aro(e, p, ctx["dir"], 0.15, 1.0, 0.28, Color(1.0, 0.92, 0.70, 0.9))
		Leon.chispas(e, p, 12, 6.0)
		Leon.polvo(e, _suelo(ctx, p), 0.6, 8, 0.35, 0.4))


## El tiro grande: el estampido se ve en el aire, y a él lo corre para atrás.
func persecucion_salvaje(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	var o = ctx["principal"]
	var a: Vector3 = _pecho(ctx, 0.0) if o != null and is_instance_valid(o) else p + d * float(ctx["mec"].get("alcance", 15))
	_fogon(e, p, d, 2.2)
	_trazo(e, p, a, 0.12, 0.40, ORO, Color(1, 0.98, 0.90), 0.25)
	var t := _tiro(e, p, a, 62.0, 2.0)
	for i in 3:
		_tras(ctx, 0.03 * i, func() -> void: Luz.aro(e, p + d * (0.4 + 1.3 * i), d, 0.2, 1.5 - 0.3 * i, 0.34, Color(1.0, 0.90, 0.68, 0.85)))
	_patea(ctx, 2.2)
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 1.8, 0.2, Color(1.0, 0.92, 0.70))
		Luz.aro(e, a, d, 0.25, 1.7, 0.36, Color(1.0, 0.85, 0.55, 0.9))
		Leon.chispas(e, a, 16, 8.0, Luz.CHISPA, d, 60.0)
		Leon.piedras(e, _suelo(ctx, a), 7, 3.6, 0.16, d * 0.8)
		Leon.polvo(e, _suelo(ctx, a), 1.0, 12, 0.4, 0.5))
	_tras(ctx, 0.40, func() -> void: _salta(e, _boca(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.4))


## El que apuntó un segundo entero.
func jauria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _boca(q)
	var o = ctx["principal"]
	var a: Vector3 = Leon._pecho_de(o, 0.86) if o != null and is_instance_valid(o) else p + d * 18.0
	var x := (a - p).normalized()
	_fogon(e, p, x, 2.8)
	Luz.relampago(e, p + x, FUEGO, 4.0, 10.0, 0.3)
	_trazo(e, p, a, 0.20, 0.62, Color(1.0, 0.45, 0.18), Color(1.0, 0.95, 0.75), 0.15)
	var t := _tiro(e, p, a, 85.0, 2.2, FUEGO, false)
	for i in 4:
		_tras(ctx, 0.02 * i, func() -> void: Luz.aro(e, p + x * (0.5 + 1.6 * i), x, 0.25, 1.8 - 0.28 * i, 0.42, Color(1.0, 0.88, 0.62, 0.9)))
	_patea(ctx, 2.4)
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 3.0, 0.28, Color(1.0, 0.90, 0.62))
		Luz.aro(e, a, x, 0.3, 2.3, 0.42, Color(1.0, 0.80, 0.45, 0.95))
		Luz.aro(e, a, x, 0.2, 1.3, 0.60, Color(1.0, 1.0, 0.95, 0.85))
		Leon.chispas(e, a, 28, 9.0)
		Luz.relampago(e, a, FUEGO, 3.5, 7.0, 0.3)
		Kit.texto(e, a + Vector3(0, 0.9, 0), "¡A LA CABEZA!", Color(1.0, 0.85, 0.3), 44, 1.0))
	_tras(ctx, 0.62, func() -> void: _salta(e, _boca(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.4))


# ================================================================== su golpe de lejos

## El golpe básico de las clases que pegan de lejos (ataque_basico.gd): el Chamán tira agua o semillas; el Rastreador, con el arma que lleve. -1.0 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, arma: String, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento: String) -> float:
	var v = q.vivo
	if not v.con_arma or not (v.clase == "rastreador" or elemento in ["agua", "naturaleza"]):
		return -1.0
	var de: Vector3 = v.punta_arma()
	if arma == "pistolas":
		de = v.boca("I") if (v.boca("I") as Vector3).distance_to(desde) < (v.boca("D") as Vector3).distance_to(desde) else v.boca("D")
	var d := (hasta - de).normalized()
	var t := maxf(0.05, desde.distance_to(hasta) / rapidez)                   # el daño entra cuando siempre: solo cambia cómo se ve
	var rara: Color = brillo[0] if not brillo.is_empty() else FUEGO
	match arma:
		"ballesta":
			_fogon(e, de, d, 1.1)
			for i in 6:
				var x := d.cross(Vector3.UP).normalized()
				_tiro(e, de, hasta + (x * cos(i * 2.4) + Vector3.UP * sin(i * 2.4)) * 0.16 * sqrt(i + 0.4), de.distance_to(hasta) / t, 0.55, rara, i % 2 == 0)
			_salta(e, de - d * 0.7, d, q.global_position.y, "Cartucho", 0.85)
		"pistolas":
			_fogon(e, de, d, 0.8)
			_tiro(e, de, hasta, de.distance_to(hasta) / t, 0.9, rara)
			_salta(e, de, d, q.global_position.y)
		"rifle":
			_fogon(e, de, d, 1.15)
			_trazo(e, de, hasta, 0.045, 0.24, rara, Color(1, 1, 1), 0.3)
			_tiro(e, de, hasta, de.distance_to(hasta) / t, 1.3, rara)
			_salta(e, de - d * 0.9, d, q.global_position.y, "Vaina", 1.1)
		_:
			_conjuro(e, de, hasta, t, elemento, brillo)
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if al_llegar.is_valid():
			al_llegar.call())
	return t


## Lo que tira el bastón: un pececito de agua, o tres semillas que van dando vueltas.
static func _conjuro(e: Node, de: Vector3, a: Vector3, t: float, elemento: String, brillo: Array) -> void:
	var agua := elemento == "agua"
	var c: Color = brillo[0] if not brillo.is_empty() else (MAR if agua else RG.VERDE)
	Luz.destello(e, de, 0.7, 0.16, c)
	var d := a - de
	var largo := d.length()
	var y := d / maxf(0.01, largo)
	var x := y.cross(Vector3.UP).normalized()
	var arr := x.cross(y)
	var sube := 0.30 + 0.05 * largo
	var va := func(u: float) -> Vector3: return de + d * u + Vector3.UP * sube * 4.0 * u * (1.0 - u)
	if agua:
		RG._pez(e, de, a, t, 0.62, sube)
	else:
		for k in 3:
			var g0 := TAU * k / 3.0
			RG.muchas(e, de, "Semilla" if k == 0 else "Hoja" if k == 1 else "HojaO", 1, t, func(_i: int, s: float) -> Transform3D:
				var u := s / t
				var g := g0 + s * 13.0
				return Transform3D(Basis(y, g * 1.3) * Basis(x, g) * Basis.from_scale(Vector3.ONE * (1.7 if k == 0 else 0.34)), (va.call(u) as Vector3) - de + (x * cos(g) + arr * sin(g)) * 0.17 * sin(PI * minf(1.0, u * 1.4))))
	var n := RG.anima(e, de, t)
	n.paso = func(m: Node3D, f: float, _dt: float) -> void: m.global_position = va.call(f)
	Luz.soltar(n, de, {"tex": "humo" if agua else "destello", "tapa": 0.8 if agua else 0.2, "n": 18, "vida": 0.35, "dura": maxf(0.05, t - 0.05), "color": RG.ESPUMA if agua else RG.SAVIA, "tam": [0.12, 0.28] if agua else [0.07, 0.17], "r": 0.10, "vel": [0.1, 0.5]})
	if not brillo.is_empty():
		Luz.soltar(n, de, {"tex": "destello", "tapa": 0.2, "n": 14, "vida": 0.4, "dura": maxf(0.05, t - 0.05), "color": [[0.0, Color(c, 1.0)], [1.0, Color(c, 0.0)]], "tam": [0.08, 0.18], "r": 0.12, "vel": [0.1, 0.4]})
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if not is_instance_valid(e):
			return
		Luz.destello(e, a, 0.9, 0.16, c)
		if agua:
			RG.salpica(e, a, 0.55, 8)
			RG.gotas(e, a, 7, 2.8, 0.13)
		else:
			RG.hojarasca(e, a, 6, 0.55, 0.8, 0.9)
			Luz.aro(e, a, y, 0.1, 0.8, 0.28, Color(c, 0.9)))
