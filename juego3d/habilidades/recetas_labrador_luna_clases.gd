extends RefCounted
## El Labrador macho con esqueleto en sus otras dos clases, y lo que tira con el golpe de siempre. Las reglas siguen en habilidades.json y lanzador.gd: aquí solo se dibuja.
## De Chamán cura y pega con lo que tiene enterrado en el patio: hongos de luna, raíces, el hueso gigante que encontró un verano y el pescado que se comió (vuelve la raspa, enojada).
## De Rastreador dispara galletas. Duras. Donde caen quedan migas, y el cachorro fantasma va a buscarlas.
## Las piezas y las cuentas son las de recetas_labrador_luna.gd. Las llama Recetas.dibujar.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")
const HU := preload("res://juego3d/habilidades/recetas_husky.gd")
const LA := preload("res://juego3d/habilidades/recetas_labrador_luna.gd")
const CHAMAN := ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu", "espiritu_del_rio", "lluvia_sanadora", "ola", "torrente", "tormenta_del_espiritu",
	"raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"]
const RASTREADOR := ["virote_certero", "rafaga", "disparo_doble", "virote_perforante", "disparo_de_caceria", "cepo", "red", "boleadora", "trampa_de_humo", "campo_minado", "marcar_presa",
	"aullido_de_caceria", "mordisco", "persecucion_salvaje", "jauria"]
const LUNA := LA.LUNA
const MORADO := LA.MORADO
const TAN := LA.TAN
const RIO := Color(0.50, 0.86, 1.0)
const CURA := Color(0.70, 1.0, 0.56)
const SANA := [[0.0, Color(0.95, 1.0, 0.80, 0.0)], [0.2, Color(0.82, 1.0, 0.60, 0.95)], [1.0, Color(0.30, 0.80, 0.36, 0.0)]]
const HARINA := [[0.0, Color(1.0, 0.93, 0.78, 0.0)], [0.12, Color(1.0, 0.92, 0.76, 0.65)], [1.0, Color(0.98, 0.90, 0.78, 0.0)]]
const ESPUMA := [[0.0, Color(0.92, 0.98, 1.0, 0.0)], [0.10, Color(0.92, 0.98, 1.0, 0.85)], [1.0, Color(0.70, 0.90, 1.0, 0.0)]]


static func tiene(id: String, quien) -> bool:
	return (id.begins_with("golden_retriever__") and id.get_slice("__", 1) in CHAMAN or id.begins_with("beagle__") and id.get_slice("__", 1) in RASTREADOR) and LA.es_el(quien)


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ ayudas

static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	HU._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return HU._suelo(ctx, p)


static func _pecho(ctx: Dictionary, lejos: float) -> Vector3:
	return HU._pecho(ctx, lejos)


static func _punta(q: Node3D) -> Vector3:
	return q.vivo.punta_arma() if is_instance_valid(q.vivo) else Leon._pecho_de(q)


static func sana(e: Node, p: Vector3, r: float, n: int, dura := 0.0) -> void:
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.25, "n": n, "vida": 1.0, "dura": dura, "color": SANA, "tam": [0.08, 0.20], "forma": "anillo", "r": r, "hueco": 0.0, "dir": Vector3.UP, "abre": 10.0, "vel": [0.7, 1.8]})


static func agua(e: Node, p: Vector3, r: float, n := 14, hacia := Vector3.ZERO) -> void:
	Luz.soltar(e, p, {"tex": "salpica", "tapa": 1.0, "n": int(n * 0.6), "vida": 0.5, "color": Luz.AGUA, "tam": [0.35 * r, 0.75 * r], "curva": "crece", "forma": "bola", "r": r * 0.3, "afuera": true, "vel": [1.0 * r, 2.6 * r], "grav": Vector3(0, -4.0, 0), "gira": 60.0})
	LA.pedazos(e, p, n, 3.8, 0.16, hacia, "Agua", 0.8)


## Hongos que brotan en esos lugares ([lugar desde p, demora, tamaño]) y se van con lo que los llamó.
static func hongos(e: Node, p: Vector3, L: Array, dur: float) -> void:
	for c in 3:
		var suyos := []
		for i in L.size():
			if i % 3 == c:
				suyos.append(L[i])
		if suyos.is_empty():
			continue
		LA.muchas(e, p, "Hongo%d" % c, suyos.size(), dur, func(i: int, t: float) -> Transform3D:
			var w: Array = suyos[i]
			var k: float = RG._brota(t - float(w[1]), dur - float(w[1]), 0.26, 0.40) * float(w[2])
			return Transform3D(Basis(Vector3.UP, i * 2.1 + c) * Basis(Vector3.RIGHT, 0.10 * sin(t * 2.2 + i * 1.7)) * Basis.from_scale(Vector3(1.0 + 0.05 * sin(t * 5.0 + i), 1.0 - 0.05 * sin(t * 5.0 + i), 1.0) * maxf(0.001, k)), w[0]))


static func _regados(ctx: Dictionary, p: Vector3, r: float, n: int, tam: float, demora := 0.05) -> Array:
	var L := []
	for i in n:
		var g := i * 2.39996 + 0.5
		var di := r * sqrt((i + 0.6) / n)
		L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * di) - p, demora * di, tam * randf_range(0.65, 1.2)])
	return L


static func _amigos(q: Node3D, p: Vector3, r: float, caidos := false) -> Array:
	var v := []
	for g in ["aliado_combate", "jugador"]:
		for o in q.get_tree().get_nodes_in_group(g):
			if o is Node3D and is_instance_valid(o) and (o.get("ko") == true) == caidos and not o in v and (o as Node3D).global_position.distance_to(p) < r:
				v.append(o)
	return v


# ================================================================== CHAMÁN · CURAR

## El tótem del patio: abajo está él de cachorro, con la lengua afuera, y arriba la luna dormida. A cada latido se relame, y donde llega la luz salen hongos.
func totem_de_vida(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var r := float(ctx["mec"].get("radio", 4))
	var mira: Vector3 = -(ctx["dir"] as Vector3)
	_tras(ctx, 0.18, func() -> void:
		var a := RG.anima(e, p, dur)
		var to := LA.pieza("Totem")
		a.add_child(to)
		var latidos := [0]
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var k: float = RG._brota(t, dur, 0.34, 0.40)
			var u := fmod(t, 1.0)
			var late := 0.07 * exp(-u * 6.0) * sin(u * 26.0) if t > 0.9 else 0.0
			to.basis = LA._giro(mira) * Basis(Vector3.BACK, 0.04 * sin(t * 2.1)) * Basis.from_scale(Vector3(1.0 - late * 0.6, 1.0 + late, 1.0 - late * 0.6) * k * 1.12)
			to.position.y = -0.5 * (1.0 - minf(1.0, k))
			if int(t) > latidos[0]:
				latidos[0] = int(t)
				if t < dur - 0.5:
					Luz.onda(e, p + Vector3.UP * 0.06, 0.4, r, 0.85, Color(CURA, 0.55))
					Luz.destello(e, p + Vector3.UP * 1.75 + mira * 0.2, 1.1, 0.35, Color(LUNA, 0.9))
					sana(e, p + Vector3.UP * 0.1, r * 0.8, 9)
		LA.pedazos(e, p, 12, 4.4, 0.28, Vector3.ZERO, "Terron")
		Leon.polvo(e, p, 1.2, 12, 0.5, 0.5)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.7, CURA)
		Luz.relampago(e, p + Vector3.UP * 1.4, LUNA, 1.8, 5.0, 0.6))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur + 0.15, Color(CURA, 0.42), "anillo", 0.12)
	var L := _regados(ctx, p, r * 0.92, 13, 0.55, 0.16)
	for w in L:
		w[1] = float(w[1]) + 0.40
	hongos(e, p, L.slice(2), dur)


## Junta luna en las almohadillas y se la apoya al amigo: le queda la huella, y una galleta para el camino.
func toque_sanador(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.17, func() -> void:
		if not is_instance_valid(o) or not is_instance_valid(q):
			return
		var de := LA._mano(q)
		var va := 0.12 if o == q else clampf(de.distance_to(Leon._pecho_de(o)) / 11.0, 0.14, 0.55)
		var a := RG.anima(e, de, va)
		var hu := LA.pieza("Huella")
		a.add_child(hu)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			if not is_instance_valid(o):
				return
			n.global_position = de.lerp(Leon._pecho_de(o), f) + Vector3.UP * 0.35 * sin(PI * f)
			RG._de_cara(hu)
			hu.basis = hu.basis.orthonormalized() * Basis(Vector3.BACK, PI + 0.25 * sin(f * 9.0)) * Basis(Vector3.RIGHT, PI * 0.5) * LA._esc(lerpf(0.6, 1.1, f))      # con los dedos para arriba
		Luz.soltar_en(a, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": 16, "vida": 0.5, "dura": va, "color": SANA, "tam": [0.08, 0.18], "r": 0.15, "vel": [0.1, 0.5]})
		_tras(ctx, va, func() -> void:
			if is_instance_valid(o):
				_posa(e, o)))


static func _posa(e: Node, o: Node3D) -> void:
	var p: Vector3 = Leon._pecho_de(o)
	var a := RG.anima(o, p, 0.95)
	var hu := LA.pieza("Huella")
	a.add_child(hu)
	var al: float = p.y - o.global_position.y
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.95
		n.global_position = o.global_position + Vector3.UP * (al + 0.35 * f)
		RG._de_cara(hu)
		hu.position = hu.global_basis.z.normalized() * 1.0
		hu.basis = hu.basis.orthonormalized() * Basis(Vector3.BACK, PI) * Basis(Vector3.RIGHT, PI * 0.5) * LA._esc((1.15 + 0.35 * exp(-t * 7.0) * cos(t * 22.0)) * minf(1.0, t * 12.0) * (1.0 - smoothstep(0.62, 0.95, t)))
	Luz.destello(e, p, 1.9, 0.45, Color(LUNA, 0.85), "suave")
	Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 1.7, 0.55, CURA)
	sana(o, o.global_position + Vector3.UP * 0.2, 0.6, 18, 0.5)


## Le planta una galleta en la cabeza. Dice que así crecen más, y por una vez tiene razón.
func semilla_de_vida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.14, func() -> void:
		if not is_instance_valid(o) or not is_instance_valid(q):
			return
		var de := LA._mano(q)
		var al := Leon._pecho_de(o, 1.0).y - o.global_position.y
		var va := 0.30 if o == q else clampf(de.distance_to(o.global_position) / 10.0, 0.25, 0.60)
		var a := RG.anima(e, de, va)
		var ga := LA.pieza("Galleta")
		a.add_child(ga)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			if is_instance_valid(o):
				n.global_position = de.lerp(o.global_position + Vector3.UP * (al + 0.10), f) + Vector3.UP * 1.1 * sin(PI * f)
				ga.basis = Basis.from_euler(Vector3(f * 9.0, f * 4.0, f * 6.0)) * LA._esc(0.55)
		_tras(ctx, va, func() -> void:
			if not is_instance_valid(o):
				return
			var b := RG.anima(o, o.global_position, 2.1)
			var h := LA.pieza("Hongo1")
			var g2 := LA.pieza("Galleta")
			var ho := LA.pieza("Brotecito")
			for z in [h, g2, ho]:
				b.add_child(z)
			b.paso = func(n: Node3D, f: float, _dt: float) -> void:
				var t := f * 2.1
				n.global_position = o.global_position + Vector3.UP * (al + 0.06)
				var k: float = RG._brota(t - 0.18, 1.92, 0.34, 0.35)
				h.basis = Basis(Vector3.BACK, 0.12 * sin(t * 6.0) * exp(-t)) * Basis.from_scale(Vector3(0.85, 1.0, 0.85) * 0.85 * maxf(0.001, k))
				g2.scale = Vector3.ONE * 0.5 * LA._entra(t, 2.1, 0.05)
				ho.position = Vector3(0.20, 0.16, 0) * k
				ho.scale = Vector3.ONE * 0.42 * maxf(0.001, k)
			Luz.destello(e, o.global_position + Vector3.UP * (al + 0.5), 1.6, 0.4, Color(LUNA, 0.9), "suave")
			Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 1.7, 0.55, CURA)
			sana(o, o.global_position + Vector3.UP * 0.2, 0.6, 22, 1.2)))


## Cuatro piedras con la luna en cuatro tamaños, según cuánto le faltaba comer. Adentro del círculo no duele nada.
func circulo_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 4))
	var dur := float(ctx["mec"].get("duracion", 6))
	var d: Vector3 = ctx["dir"]
	var latidos := [0]
	var guia := RG.anima(e, p, dur)
	var se := LA.pieza("Sello")
	guia.add_child(se)
	for m in 4:
		var L := []
		for i in 2:
			var g := atan2(d.x, d.z) + TAU * (i * 4 + m) / 8.0 + PI / 8.0
			L.append([_suelo(ctx, p + Vector3(sin(g), 0, cos(g)) * r * 0.90) - p, 0.08 + 0.05 * (i * 4 + m), g])
		LA.muchas(e, p, "Piedra%d" % m, 2, dur, func(i: int, t: float) -> Transform3D:
			var w: Array = L[i]
			var s: float = t - float(w[1])
			var k: float = RG._brota(s, dur - float(w[1]), 0.28, 0.35)
			var u := fmod(t, 1.0)
			var salta := 0.16 * maxf(0.0, sin(minf(PI, u * 9.0))) if t > 0.9 and t < dur - 0.4 else 0.0
			return Transform3D(Basis(Vector3.UP, float(w[2]) + PI) * LA._esc(k * 1.45), (w[0] as Vector3) + Vector3.UP * (salta - 0.5 * (1.0 - minf(1.0, k)))))
		for w in L:
			_tras(ctx, float(w[1]) + 0.05, func() -> void:
				LA.pedazos(e, p + (w[0] as Vector3), 4, 3.0, 0.20, Vector3.ZERO, "Terron")
				Luz.destello(e, p + (w[0] as Vector3) + Vector3.UP * 0.8, 1.0, 0.35, Color(LUNA, 0.85)))
	guia.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		se.basis = Basis(Vector3.UP, atan2(d.x, d.z) + PI + t * 0.22) * Basis.from_scale(Vector3(r * 0.80, 1.2, r * 0.80) * RG._brota(t, dur, 0.40, 0.45))
		se.position.y = 0.05
		if int(t) > latidos[0]:
			latidos[0] = int(t)
			if t < dur - 0.4:
				Luz.onda(e, p + Vector3.UP * 0.07, r, 0.6, 0.75, Color(CURA, 0.6))
				sana(e, p + Vector3.UP * 0.1, r * 0.7, 14)
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur, Color(CURA, 0.55), "anillo", -0.15)
	hongos(e, p, _regados(ctx, p, r * 0.72, 9, 0.38, 0.10).slice(3), dur)


## Aúlla con la boca llena, y arriba aúlla él mismo, enorme y de luz. El que estaba en el suelo huele la cena y se levanta.
func gran_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := Leon._porte(q)
	var fr: Vector3 = Leon._frente(q)
	_tras(ctx, 0.20, func() -> void:
		var m := RG.luz_de(Color(0.62, 1.0, 0.56), Color(0.95, 1.0, 0.72))
		var dur := 2.5
		var c: Vector3 = q.global_position + (Vector3.UP * 2.85 - fr * 0.6) * k0
		var a := RG.anima(e, c, dur)
		var es := LA.pieza("Espiritu", m)
		a.add_child(es)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var sale := 1.0 - pow(1.0 - minf(1.0, t / 0.42), 3.0)
			es.basis = LA._giro(fr) * Basis(Vector3.RIGHT, lerpf(0.35, -0.58, smoothstep(0.10, 0.50, t)) + 0.03 * sin(t * 17.0)) * LA._esc((0.6 + 1.6 * sale + 0.03 * sin(t * 24.0) * smoothstep(0.35, 0.6, t)) * k0)
			n.global_position = c + Vector3.UP * (-0.7 * (1.0 - sale) + 0.25 * f) * k0
			m.set_shader_parameter("alfa", 0.88 * minf(1.0, t * 5.0))
			m.set_shader_parameter("abre", smoothstep(dur - 0.75, dur, t))
		for k in 5:
			_tras(ctx, 0.42 + 0.24 * k, func() -> void:
				var al := (Vector3.UP * 0.85 + fr * 0.55).normalized()
				LA.aro(e, c + (al * 1.25 + Vector3.UP * 0.15) * k0, al, 0.25, 1.1 + 0.12 * k, 0.6, 1.5)
				Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, 6.2, 0.85, Color(CURA, 0.55)))
		Luz.soltar(e, c, {"tex": "destello", "tapa": 0.2, "n": 34, "vida": 1.2, "dura": 1.6, "color": SANA, "tam": [0.10, 0.26], "forma": "bola", "r": 0.95 * k0, "dir": Vector3.UP, "abre": 40.0, "vel": [0.5, 1.6]})
		Luz.relampago(e, c, LUNA, 2.6, 8.0, 1.6)
		for o in _amigos(q, q.global_position, 8.0, true):
			if o != q:
				var po: Vector3 = (o as Node3D).global_position
				_tras(ctx, 0.35, func() -> void:
					Luz.columna(e, po, 0.75, 7.0, 1.2, CURA, Color(0.98, 1.0, 0.82))
					Luz.onda(e, po + Vector3.UP * 0.07, 0.3, 2.0, 0.8, CURA)
					hongos(e, po, _regados(ctx, po, 1.1, 7, 0.45, 0.06), 2.2)
					sana(e, po + Vector3.UP * 0.1, 0.7, 20, 0.7)))


# ================================================================== CHAMÁN · AGUA

## El pescado que se comió el verano pasado. Quedó la raspa, y no lo perdona.
func espiritu_del_rio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _punta(q)
	var h: Vector3 = ctx["punto"] + Vector3.UP * 0.9
	var va := maxf(0.10, (ctx["desde"] as Vector3).distance_to(ctx["punto"]) / Lanzador.VEL_PROYECTIL)
	var d := (h - de).normalized()
	_raspa(e, de, h, va, 1.25, 0.45)
	agua(e, de, 0.7, 6, d * 0.7)
	Luz.destello(e, de, 1.0, 0.25, Color(RIO, 0.9))
	_tras(ctx, va, func() -> void:
		agua(e, h, 1.1, 16, d * 0.35)
		LA.mordisco(e, h, d, 1.0, 0.32)
		LA.aro(e, h, d, 0.2, 0.75, 0.38, 3.0)
		Luz.onda(e, (ctx["punto"] as Vector3) + Vector3.UP * 0.06, 0.2, 1.7, 0.45, Color(RIO, 0.9))
		Luz.mancha(e, (ctx["punto"] as Vector3) + Vector3.UP * 0.03, 0.9, 1.6, Color(0.16, 0.30, 0.42, 0.45)))


## La raspa, de `de` a `a`: colea, sube y baja como si nadara, y deja agua.
static func _raspa(e: Node, de: Vector3, a_: Vector3, dur: float, tam: float, salto: float) -> void:
	var a := RG.anima(e, de, dur)
	var ra := LA.pieza("Raspa", HU.espectro(Color(0.55, 0.90, 1.0), Color(0.90, 1.0, 1.0), 0.15, 0.90))
	a.add_child(ra)
	var antes := [de]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var p := de.lerp(a_, f) + Vector3.UP * salto * sin(PI * f)
		n.global_position = p
		var v: Vector3 = p - antes[0]
		var k := tam * (0.35 + 0.65 * minf(1.0, f * dur * 9.0))
		if v.length() > 0.004:
			ra.basis = LA._hacia(v.normalized()) * Basis(Vector3.UP, 0.40 * sin(f * dur * 32.0)) * Basis(Vector3.BACK, 0.25 * sin(f * dur * 11.0)) * LA._esc(k)
		antes[0] = p
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "n": 30, "vida": 0.42, "dura": dur, "color": Luz.GOTA, "tam": [0.10, 0.22], "r": 0.16 * tam, "vel": [0.3, 1.2], "grav": Vector3(0, -5.0, 0)})
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.85, "n": 18, "vida": 0.40, "dura": dur, "color": ESPUMA, "tam": [0.25 * tam, 0.50 * tam], "curva": "crece", "r": 0.10, "vel": [0.0, 0.4]})


## Una nube gorda que tapa la luna y llueve tibio. Con la lluvia salen los hongos, y los amigos brillan.
func lluvia_sanadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 5))
	var r := float(ctx["mec"].get("radio", 3))
	var alto := 4.3
	LA.muchas(e, p, "Nube", 7, dur + 0.5, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 6.0 + 0.2
		var k: float = RG._brota(t - 0.04 * i, dur + 0.5 - 0.04 * i, 0.45, 0.50)
		var x := Vector3(cos(g) * 1.25, 0.10 * sin(t * 1.9 + i), sin(g) * 0.95) if i < 6 else Vector3(0, 0.25, 0)
		return Transform3D(Basis(Vector3.UP, g + 0.2 * sin(t * 0.7 + i)) * Basis.from_scale(Vector3(1.0, 0.80, 1.0) * maxf(0.001, k) * (1.9 if i == 6 else 1.45 + 0.15 * sin(i * 2.0))), x * (r / 3.0) + Vector3.UP * alto))
	var a := RG.anima(e, p + Vector3.UP * (alto + 0.75), dur + 0.5)
	var lu := LA.pieza("Luna")
	a.add_child(lu)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * (dur + 0.5)
		RG._de_cara(lu)
		lu.basis = lu.basis.orthonormalized() * LA._esc(1.7 * RG._brota(t, dur + 0.5, 0.6, 0.5))
	var L := []
	for i in 44:
		var g := i * 2.39996
		L.append([Vector3(cos(g), 0, sin(g)) * r * 0.95 * sqrt((i + 0.5) / 44.0), randf()])
	LA.muchas(e, p, "Agua", 44, dur + 0.4, func(i: int, t: float) -> Transform3D:
		var u := fposmod(t * 1.75 + float(L[i][1]), 1.0)
		var k := 0.34 * smoothstep(0.35, 0.7, t) * (1.0 if t < dur - 0.25 else 0.0) * smoothstep(0.0, 0.10, u)
		return Transform3D(Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3(0.45, 0.45, 1.0) * maxf(0.001, k)), (L[i][0] as Vector3) * (0.72 + 0.28 * u) + Vector3.UP * (alto - 0.4) * (1.0 - u)))
	Luz.soltar(e, p + Vector3.UP * 0.06, {"tex": "salpica2", "tapa": 1.0, "n": 34, "vida": 0.32, "dura": dur - 0.3, "color": Luz.AGUA, "tam": [0.16, 0.30], "curva": "crece", "forma": "anillo", "r": r * 0.92, "hueco": 0.02, "dir": Vector3.UP, "abre": 10.0, "vel": [0.2, 0.6]})
	Luz.mancha(e, p + Vector3.UP * 0.03, r, dur + 0.6, Color(0.14, 0.28, 0.40, 0.42))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(RIO, 0.50), "anillo", 0.1)
	var H := _regados(ctx, p, r * 0.9, 11, 0.42, 0.12)
	for w in H:
		w[1] = float(w[1]) + 0.9
	hongos(e, p, H, dur + 0.3)
	for o in _amigos(q, p, r + 0.6):
		sana(o, (o as Node3D).global_position + Vector3.UP * 0.1, 0.55, 14, dur - 0.8)


## Se sacude el agua de encima. Toda junta y para adelante.
func ola(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 4))
	_olas(ctx, [-0.66, -0.33, 0.0, 0.33, 0.66], largo + 0.15, 0.72, 1.35, 1.45)
	Luz.franja(ctx["escena"], q.global_position + d * 0.6 + Vector3.UP * 0.04, q.global_position + d * largo + Vector3.UP * 0.04, 1.6, 0.8, Color(RIO, 0.5))
	_tras(ctx, 0.10, func() -> void:                                          # y adentro viene algo que estaba en el fondo del río
		for g: float in [-0.30, 0.34]:
			var x := d.rotated(Vector3.UP, g)
			_raspa(ctx["escena"], q.global_position + x * 1.1 + Vector3.UP * 0.5, q.global_position + x * largo + Vector3.UP * 0.35, 0.44, 0.95, 0.75))


static func _olas(ctx: Dictionary, angs: Array, largo: float, dur: float, alto: float, ancho := 1.0) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Vector3 = q.global_position
	for ang: float in angs:
		var x := (ctx["dir"] as Vector3).rotated(Vector3.UP, ang)
		var a := RG.anima(e, o + x * 0.8, dur)
		var w := LA.pieza("Ola")
		a.add_child(w)
		w.rotation.y = atan2(x.x, x.z)
		var fuerza := 1.0 - 0.35 * absf(ang)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var va := 1.0 - pow(1.0 - minf(1.0, f / 0.72), 1.7)
			n.global_position = _suelo(ctx, Vector3(0, o.y, 0) + Vector3(o.x, 0, o.z) + x * lerpf(0.75, largo, va)) - Vector3.UP * 0.04
			var s := smoothstep(0.0, 0.22, f) * (1.0 - smoothstep(0.74, 1.0, f))
			w.scale = Vector3(lerpf(0.55, 1.0, va) * ancho * 0.62, maxf(0.02, alto * s * fuerza), lerpf(0.8, 1.10, va) * (1.0 + 0.5 * smoothstep(0.74, 1.0, f)))
		Luz.soltar_en(a, Vector3(0, 0.55, 0) + x * 0.25, {"tex": "humo", "tapa": 0.9, "n": 14, "vida": 0.45, "dura": dur * 0.7, "color": ESPUMA, "tam": [0.28, 0.55], "curva": "crece", "forma": "caja", "caja": Vector3(0.45, 0.10, 0.45), "dir": x + Vector3.UP * 0.6, "abre": 30.0, "vel": [0.6, 2.0]})
		_tras(ctx, dur * 0.70, func() -> void:
			var p := _suelo(ctx, o + x * largo)
			agua(e, p + Vector3.UP * 0.3, 0.8, 6, x * 0.6)
			Luz.mancha(e, p - x * 0.5 + Vector3.UP * 0.03, 1.0, 1.6, Color(0.16, 0.30, 0.42, 0.42)))


## Abre la llave del patio: un chorro grueso con espuma, y adentro va la raspa.
func torrente(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 8))
	var dur := 0.78
	var de := _punta(q)
	var hasta: Vector3 = q.global_position + d * largo + Vector3.UP * 0.25      # baja: a los de un bloque les tiene que pegar de lleno
	var a := RG.anima(e, de, dur)
	var haz := Luz.Haz.new(Color(0.24, 0.66, 1.0), Color(0.84, 1.0, 0.96))
	a.add_child(haz)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var de2 := _punta(q) if is_instance_valid(q) else de
		var w := 0.40 * (1.0 + 0.10 * sin(f * 60.0)) * (1.0 - smoothstep(0.82, 1.0, f)) + 0.02
		haz.apuntar(de2.lerp(hasta, smoothstep(0.82, 1.0, f)), de2.lerp(hasta, minf(1.0, f / 0.22)), w, 0.92 * (1.0 - smoothstep(0.88, 1.0, f)))
		haz.brillo.scale = Vector3(w * 1.5, haz.brillo.scale.y, w * 1.5)      # el resplandor de siempre es 3,6 veces el chorro: uno tan grueso lo tapaba a él
	var x := d.cross(Vector3.UP).normalized()
	LA.muchas(e, de, "Agua", 40, dur + 0.12, func(i: int, t: float) -> Transform3D:
		var u := t / 0.17 - i * 0.075
		if u < 0.0 or (u > 1.0 and t > dur - 0.12):
			return LA._nada()
		u = fposmod(u, 1.0)
		var g := i * 1.9 + t * 14.0
		return Transform3D(LA._hacia(d) * LA._esc((0.50 + 0.20 * sin(i * 1.7)) * (1.0 - smoothstep(dur - 0.1, dur + 0.1, t))), (hasta - de) * u + (x * cos(g) + Vector3.UP * sin(g)) * (0.22 + 0.18 * u + 0.05 * sin(i * 2.3))))
	_tras(ctx, 0.05, func() -> void: _raspa(e, de, hasta, 0.42, 1.35, 0.05))
	Luz.soltar(e, de, {"tex": "humo", "tapa": 0.9, "n": 40, "vida": 0.40, "dura": dur - 0.15, "color": ESPUMA, "tam": [0.30, 0.62], "curva": "crece", "r": 0.16, "dir": (hasta - de).normalized(), "abre": 9.0, "vel": [9.0, 17.0]})
	for k in 5:
		_tras(ctx, 0.05 + 0.030 * k, func() -> void:
			var p := _suelo(ctx, q.global_position + d * (1.6 + 1.5 * k))
			LA.aro(e, de.lerp(hasta, (1.6 + 1.5 * k) / largo), d, 0.16, 0.55, 0.38, 2.0)
			Luz.mancha(e, p + Vector3.UP * 0.03, 0.85, 1.6, Color(0.16, 0.30, 0.42, 0.40)))
	_tras(ctx, 0.20, func() -> void: agua(e, hasta, 1.3, 16, -d * 0.2))


## El agua se junta alrededor de la luna hasta que la luna se cae adentro. El chapuzón moja a los amigos y les pega a los demás.
func tormenta_del_espiritu(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.35, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	LA.muchas(e, p, "Ola", 9, ti + 0.42, func(i: int, t: float) -> Transform3D:
		var sube := smoothstep(0.0, ti * 0.92, t)
		var cae := smoothstep(ti, ti + 0.40, t)
		var g := TAU * i / 9.0 + 3.4 * t + 2.2 * t * t
		var rr := lerpf(r * 1.05, r * 0.74, sube) + 1.35 * cae
		return Transform3D(Basis(Vector3.UP, g + (PI if t < ti else 0.0)) * Basis.from_scale(Vector3(0.85 + 0.35 * cae, maxf(0.02, (0.35 + 2.2 * sube) * (1.0 - cae)), 1.05)), Vector3(sin(g) * rr, -0.06, cos(g) * rr)))
	var a := RG.anima(e, p, ti)
	var lu := LA.pieza("Luna")
	a.add_child(lu)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		RG._de_cara(lu)
		lu.basis = lu.basis.orthonormalized() * Basis(Vector3.BACK, f * 2.0) * LA._esc(2.3 * smoothstep(0.0, 0.35, f))
		lu.position.y = lerpf(5.2, 0.5, pow(smoothstep(0.35, 1.0, f), 2.0))
	Luz.marca(e, p + Vector3.UP * 0.05, r, ti + 0.05, Color(RIO, 0.7), "anillo", 2.5)
	Luz.soltar(e, p + Vector3.UP * 0.4, {"tex": "humo", "tapa": 0.9, "n": 40, "vida": 0.6, "dura": ti, "color": ESPUMA, "tam": [0.4, 0.8], "curva": "crece", "forma": "anillo", "r": r * 0.85, "dir": Vector3.UP, "abre": 20.0, "vel": [1.0, 3.2]})
	_tras(ctx, ti, func() -> void:
		agua(e, p + Vector3.UP * 0.4, 2.3, 30)
		LA.pedazos(e, p + Vector3.UP * 0.4, 16, 6.0, 0.36)
		for k in 3:
			_tras(ctx, 0.07 * k, func() -> void: Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * k), 0.5, r + 1.3 - 0.5 * k, 0.6, Color(RIO if k != 1 else LUNA, 0.95)))
		Luz.destello(e, p + Vector3.UP * 0.9, 3.4, 0.30, Color(LUNA, 0.9))
		Luz.mancha(e, p + Vector3.UP * 0.03, r * 1.1, 2.4, Color(0.14, 0.28, 0.40, 0.45))
		for g in 3:
			_raspa(e, p + Vector3.UP * 0.4, p + Vector3(cos(g * 2.1), 0.1, sin(g * 2.1)) * r, 0.60, 1.2, 2.0)
		sana(e, p + Vector3.UP * 0.1, r, 26, 0.6)
		Luz.relampago(e, p + Vector3.UP, RIO, 2.4, 7.0, 0.4))


# ================================================================== CHAMÁN · PATIO

## Escarba acá, y las raíces salen allá. Agarran de las patas al que estaba parado encima de su tesoro.
func raices_atrapantes(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.12, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 2.5))
	var o: Vector3 = q.global_position + (ctx["dir"] as Vector3) * 0.8
	var n := maxi(3, int(o.distance_to(p) / 0.45))
	for i in n:
		var u := float(i) / n
		var s := _suelo(ctx, o.lerp(p, u) + Vector3(randf() - 0.5, 0, randf() - 0.5) * 0.22)
		_tras(ctx, ti * 0.95 * u, func() -> void:
			LA.pedazos(e, s, 3, 2.3, 0.28, Vector3.ZERO, "Terron", 0.7)
			Luz.soltar(e, s + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 3, "vida": 0.6, "color": Leon.TIERRA, "tam": [0.3, 0.55], "curva": "crece", "dir": Vector3.UP, "abre": 40.0, "vel": [0.5, 1.2]}))
	_tras(ctx, ti, func() -> void:
		var L := []
		for i in 13:
			var g := i * 2.39996
			L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.92 * sqrt((i + 0.4) / 13.0)) - p, randf_range(0.75, 1.15), 0.012 * i, randf() * TAU])
		for en in (ctx["lanzador"] as Lanzador).en_circulo(p, r, q):      # a cada uno lo agarran tres
			for k in 3:
				var g := TAU * k / 3.0 + 0.4
				L.append([(en as Node3D).global_position + Vector3(cos(g), 0, sin(g)) * 0.48 - p, 1.25, 0.02 * k, -g + PI])
		for c in 3:
			var suyas := []
			for i in L.size():
				if i % 3 == c:
					suyas.append(L[i])
			LA.muchas(e, p, "Raiz%d" % c, suyas.size(), 2.35, func(i: int, t: float) -> Transform3D:
				var w: Array = suyas[i]
				var k: float = RG._brota(t - float(w[2]), 2.35 - float(w[2]), 0.20, 0.40) * float(w[1])
				return Transform3D(Basis(Vector3.UP, float(w[3]) + 0.9 * minf(1.0, t * 4.0)) * Basis(Vector3.RIGHT, 0.12 * sin(t * 7.0 + i * 2.0) * exp(-t * 0.8)) * LA._esc(k), (w[0] as Vector3) - Vector3.UP * 0.08))
		hongos(e, p, _regados(ctx, p, r * 0.85, 9, 0.38, 0.05), 2.3)
		LA.pedazos(e, p, 16, 4.6, 0.30, Vector3.ZERO, "Terron")
		Leon.polvo(e, p, r * 0.8, 18, 0.5, 0.6)
		Leon.grietas(e, p, r * 0.95, 8, LUNA, 1.6)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r + 0.3, 0.45, CURA))


## Se pone lo que tiene enterrado: los huesos salen del suelo y le dan vueltas. Al que le pegue le duele la mano.
func piel_de_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	var k0: float = Leon._porte(o) if o.get("vivo") != null and is_instance_valid(o.vivo) else 1.0
	var vuelta := func(nombre: String, n: int, radio: float, alto: float, tam: float, gira: float, parado: bool) -> void:
		LA.muchas(o, o.global_position, nombre, n, dur, func(i: int, t: float) -> Transform3D:
			var g := TAU * i / n + t * gira
			var s := t - 0.10 - 0.03 * i
			var llega := clampf(s / 0.26, 0.0, 1.0)
			var va := smoothstep(dur - 0.45, dur, t)
			var rr := (radio + 0.7 * va) * k0
			var y := (alto * (1.0 - pow(1.0 - llega, 2.0)) - 0.3 * (1.0 - llega) + 0.05 * sin(t * 1.9 + i)) * k0
			return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.BACK, PI * 0.5 if parado else 0.0) * Basis(Vector3.RIGHT, 0.15 * sin(t * 2.0 + i)) * LA._esc(minf(1.0, maxf(0.0, s) * 7.0) * (1.0 - va) * tam * k0), Vector3(sin(g) * rr, maxf(0.0, y), cos(g) * rr))).position = Vector3.ZERO
	vuelta.call("Galleta", 7, 0.92, 1.05, 0.72, 0.60, true)
	vuelta.call("Terron2", 8, 0.86, 0.42, 0.55, -0.50, false)
	vuelta.call("Terron0", 6, 0.84, 1.62, 0.36, -0.70, false)
	_tras(ctx, 0.36, func() -> void:
		if is_instance_valid(o):
			Leon.polvo(e, o.global_position, 1.3, 12, 0.35, 0.5)
			LA.pedazos(e, o.global_position, 10, 3.4, 0.22, Vector3.ZERO, "Terron")
			Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 2.0, 0.5, TAN)
			Luz.destello(e, o.global_position + Vector3.UP * k0, 1.8, 0.35, Color(TAN, 0.85), "suave"))


## De la tierra salen hongos de golpe, y abajo de los hongos, dientes.
func espinas_del_bosque(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var r := float(ctx["mec"].get("radio", 2))
	var d: Vector3 = ctx["dir"]
	var L := []
	for i in 10:
		var g := i * 2.39996
		var di := r * 0.95 * sqrt((i + 0.3) / 10.0)
		L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * di) - p, 0.045 * di, randf_range(0.95, 1.35) * (1.2 - 0.15 * di), g])
	LA.muchas(e, p, "Dientes", 10, 1.5, func(i: int, t: float) -> Transform3D:
		var w: Array = L[i]
		var k: float = RG._brota(t - float(w[1]), 1.5 - float(w[1]), 0.12, 0.32) * float(w[2])
		return Transform3D(Basis(Vector3.UP, PI * 0.5 - float(w[3])) * Basis(Vector3.RIGHT, 0.25) * Basis.from_scale(Vector3(0.95, 1.45, 0.95) * maxf(0.001, k)), (w[0] as Vector3) + Vector3.UP * 0.04))
	hongos(e, p, _regados(ctx, p, r * 0.95, 11, 0.50, 0.05), 1.7)
	LA.mordisco(e, p + Vector3.UP * 0.9, -d, r * 1.1, 0.50)
	LA.pedazos(e, p, 14, 4.2, 0.26, Vector3.ZERO, "Terron")
	Leon.polvo(e, p, r * 0.7, 14, 0.45, 0.55)
	Luz.onda(e, p + Vector3.UP * 0.06, 0.2, r + 0.25, 0.40, CURA)


## El hueso. El que encontró ese verano y nunca le contó a nadie de qué bicho era. Cae parado.
func furia_del_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var ti := maxf(0.15, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	var c := _suelo(ctx, q.global_position + d * 1.75)
	var dur := ti + 1.15
	var a := RG.anima(e, c, dur)
	var hu := LA.pieza("HuesoG")
	a.add_child(hu)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := clampf((t - ti + 0.26) / 0.26, 0.0, 1.0)
		var s := t - ti
		var baja := smoothstep(0.70, 1.12, s)
		hu.visible = t > ti - 0.26
		hu.position = Vector3(0, 7.5 * (1.0 - u * u) - 3.2 * baja - 0.25, 0) - d * 1.2 * (1.0 - u)
		var ap := 0.13 * exp(-maxf(0.0, s) * 9.0) if s > 0.0 else 0.0
		hu.basis = LA._giro(d) * Basis(Vector3.RIGHT, -0.9 * (1.0 - u) + 0.10 * sin(maxf(0.0, s) * 16.0) * exp(-maxf(0.0, s) * 4.0)) * Basis.from_scale(Vector3(1.0 + ap, 1.0 - ap * 1.2, 1.0 + ap) * 1.05)
	Luz.marca(e, c + Vector3.UP * 0.05, 1.1, ti, Color(0.10, 0.10, 0.06, 0.75), "suave")
	Luz.marca(e, q.global_position + Vector3.UP * 0.045, r, ti, Color(TAN, 0.55), "anillo", 0.6)
	_tras(ctx, ti, func() -> void:
		Leon.grietas(e, c, r * 0.9, 10, LUNA, 1.8)
		LA.pedazos(e, c, 24, 6.4, 0.38, Vector3.ZERO, "Terron")
		Leon.polvo(e, c, r * 0.95, 26, 0.5, 0.85)
		hongos(e, c, _regados(ctx, c, r * 0.9, 9, 0.50, 0.06).slice(2), 1.5)
		for k in 2:
			_tras(ctx, 0.08 * k, func() -> void: Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, r + 0.4, 0.50, Color(TAN if k == 0 else LUNA, 0.95)))
		Luz.destello(e, c + Vector3.UP * 0.4, 2.8, 0.25, Color(1.0, 0.94, 0.70, 0.95))
		Luz.relampago(e, c + Vector3.UP * 0.8, TAN, 2.2, 6.0, 0.3))


## El patio de noche: salen cuatro hongos enormes, y cada segundo el que esté abajo recibe un sombrerazo.
func bosque_vivo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := float(ctx["mec"].get("retraso", 0.6))
	var dur := float(ctx["mec"].get("duracion", 6)) + ti
	var r := float(ctx["mec"].get("radio", 3))
	var fr := Leon._frente(q)
	for i in 4:
		var g := atan2(fr.x, fr.z) + PI * 0.25 + TAU * i / 4.0
		var d := Vector3(sin(g), 0, cos(g))
		var s := _suelo(ctx, p + d * r * 0.66)
		var a := RG.anima(e, s, dur)
		var ho := LA.pieza("HongoG")
		a.add_child(ho)
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var k: float = RG._brota(t - 0.10 - 0.07 * i, dur - 0.10 - 0.07 * i, 0.42, 0.45)
			var u := fposmod(t - ti + 0.18, 1.0) if t > ti - 0.18 and t < dur - 0.5 else 0.0
			var pega := sin(PI * clampf(u / 0.42, 0.0, 1.0))                     # se dobla hacia el medio, pega con el sombrero y vuelve
			ho.basis = LA._giro(-d) * Basis(Vector3.RIGHT, 0.85 * pega + 0.04 * sin(t * 2.0 + i)) * Basis(Vector3.BACK, 0.05 * sin(t * 1.7 + i * 2.0)) * Basis.from_scale(Vector3(1.0 + 0.06 * pega, 1.0 - 0.05 * pega, 1.0 + 0.06 * pega) * k * (0.86 + 0.07 * sin(i * 2.4)))
		_tras(ctx, 0.12 + 0.07 * i, func() -> void:
			LA.pedazos(e, s, 8, 3.8, 0.28, Vector3.ZERO, "Terron")
			Leon.polvo(e, s, 0.8, 8, 0.5, 0.5))
	for i in int(dur - ti):
		_tras(ctx, ti + 0.02 + i, func() -> void:
			Luz.onda(e, p + Vector3.UP * 0.07, 0.2, r * 0.9, 0.45, CURA)
			Luz.soltar(e, p + Vector3.UP * 0.9, {"tex": "destello", "tapa": 0.25, "n": 16, "vida": 0.9, "color": SANA, "tam": [0.08, 0.20], "forma": "bola", "r": 0.9, "afuera": true, "vel": [0.6, 2.2], "freno": 1.6}))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur, Color(CURA, 0.45), "anillo", 0.12)
	Luz.onda(e, p + Vector3.UP * 0.07, 0.4, r + 0.3, 0.8, CURA)
	hongos(e, p, _regados(ctx, p, r * 0.95, 13, 0.42, 0.10), dur)
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(e):
			LA.brillos(e, Leon._pecho_de(o), 12, 0.6, 3.0)
			Luz.destello(e, Leon._pecho_de(o), 1.1, 0.18, Color(LUNA, 0.9))


# ================================================================== RASTREADOR · la escopeta

static func _canon(q: Node3D) -> Vector3:
	return q.vivo.punta_arma()


## Fogonazo de panadería: el destello, las migas, la harina que se queda en el aire y la luz que da en las cosas.
static func _fogon(e: Node, p: Vector3, d: Vector3, k := 1.0) -> void:
	Luz.destello(e, p + d * 0.16 * k, 1.15 * k, 0.10, Color(1.0, 0.92, 0.66))
	Luz.soltar(e, p, {"tex": "llama", "n": int(6 + 5 * k), "vida": 0.13, "color": Luz.FUEGO, "tam": [0.20 * k, 0.42 * k], "dir": d, "abre": 16.0, "vel": [3.0 * k, 8.0 * k], "r": 0.04})
	Leon.chispas(e, p + d * 0.1, int(5 + 3 * k), 8.0, Luz.CHISPA, d, 26.0, 0.06)
	Luz.soltar(e, p + d * 0.2, {"tex": "humo", "tapa": 0.85, "n": int(5 + 4 * k), "vida": 0.9, "color": HARINA, "tam": [0.22 * k, 0.50 * k], "curva": "crece", "dir": d + Vector3.UP * 0.25, "abre": 22.0, "vel": [0.7, 2.6 * k], "freno": 2.6, "gira": 50.0, "grav": Vector3(0, 0.5, 0)})
	Luz.relampago(e, p + d * 0.3, TAN, 1.7 * k, 4.0 + 1.5 * k, 0.12)


## Lo que salta para el lado: el cartucho o la vaina. Rebota y se queda un ratito.
static func _salta(e: Node, p: Vector3, d: Vector3, y: float, nombre := "Vaina", tam := 1.0) -> void:
	var x := d.cross(Vector3.UP).normalized()
	var v := x * randf_range(1.0, 1.9) + Vector3.UP * randf_range(2.4, 3.2) - d * randf_range(0.1, 0.8)
	var cae := (v.y + sqrt(v.y * v.y + 28.0 * maxf(0.05, p.y - y))) / 14.0
	var g := randf() * TAU
	LA.muchas(e, p, nombre, 1, 1.7, func(_i: int, t: float) -> Transform3D:
		var pos := v * t + Vector3.DOWN * 7.0 * t * t
		if t > cae:
			var s := t - cae
			pos = Vector3(v.x, 0, v.z) * (cae + 0.35 * minf(s, 0.35)) + Vector3.UP * (y - p.y + 0.05 + maxf(0.0, 1.3 * s - 7.0 * s * s))
		return Transform3D(Basis(Vector3.UP, g + minf(t, cae + 0.3) * 9.0) * Basis(Vector3.RIGHT, minf(t, cae) * 17.0 if t < cae else 0.0) * LA._esc(tam * 0.66 * (1.0 - smoothstep(1.45, 1.7, t))), pos))


## Una galleta que se ve pasar, y la raya de luz que deja. Devuelve lo que tarda. nombre: qué vuela.
static func _tiro(e: Node, de: Vector3, a: Vector3, rapidez: float, k := 1.0, color := TAN, pega := true, nombre := "Bala") -> float:
	var d := a - de
	var largo := maxf(0.1, d.length())
	d /= largo
	var t1 := largo / rapidez
	var dur := t1 + 0.10
	var n := RG.anima(e, de, dur)
	var b := LA.pieza(nombre)
	n.add_child(b)
	var h := Luz.Haz.new(color, Color(1, 1, 1))
	n.add_child(h)
	var ba := LA._hacia(d)
	n.paso = func(m: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := minf(1.0, t / t1)
		var p := de + d * largo * u
		m.global_position = p
		b.visible = u < 1.0
		b.basis = ba * Basis(Vector3.BACK, t * 30.0) * Basis(Vector3.RIGHT, 0.35 * sin(t * 50.0)) * LA._esc(0.55 + 0.75 * k)
		var cola := maxf(0.0, largo * u - (1.3 + 0.9 * k) * (1.0 - smoothstep(t1, dur, t)))
		h.apuntar(de + d * cola, p, 0.012 + 0.024 * k, 0.95 * (1.0 - smoothstep(t1, dur, t)))
	if pega:
		e.get_tree().create_timer(t1).timeout.connect(func() -> void:
			if is_instance_valid(e) and e.is_inside_tree():
				_pega(e, a, -d, k, color))
	return t1


static func _pega(e: Node, p: Vector3, d: Vector3, k: float, color := TAN) -> void:
	Luz.destello(e, p, 0.55 * k, 0.12, Color(1.0, 0.94, 0.75) if color == TAN else color)
	LA.pedazos(e, p, int(2 + 2 * k), 2.4, 0.10 + 0.06 * k, d * 0.6, "Perdigon", 0.8)
	Luz.soltar(e, p, {"tex": "humo", "tapa": 0.8, "n": int(3 + 2 * k), "vida": 0.5, "color": HARINA, "tam": [0.15 * k, 0.32 * k], "curva": "crece", "dir": d, "abre": 50.0, "vel": [0.6, 1.6]})


static func _trazo(e: Node, de: Vector3, a: Vector3, ancho: float, dur: float, color: Color, nucleo := Color(1, 1, 1), llega := 0.35) -> void:
	var n := RG.anima(e, de, dur)
	var h := Luz.Haz.new(color, nucleo)
	n.add_child(h)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		h.apuntar(de.lerp(a, smoothstep(0.35, 1.0, f) * 0.92), de.lerp(a, minf(1.0, f / llega)), ancho * (1.0 - 0.6 * f), 1.0 - smoothstep(0.55, 1.0, f))


## Las migas: salen abiertas, dejan una rayita cada una y donde caen saltan más.
static func _perdigones(ctx: Dictionary, de: Vector3, d: Vector3, alcance: float, angulo: float, n: int, k := 1.0) -> void:
	var e: Node = ctx["escena"]
	var v := []
	var alto := de.y - (ctx["quien"] as Node3D).global_position.y      # él es alto: apunta para abajo, que casi todos le llegan a la cintura
	for i in n:
		var g := deg_to_rad(lerpf(-angulo / 2.0, angulo / 2.0, (i + 0.5 + randf_range(-0.35, 0.35)) / n))
		v.append(d.rotated(Vector3.UP, g) * alcance * randf_range(0.80, 1.0) + Vector3.UP * randf_range(0.15 - alto, 1.15 - alto))
	var t1 := 0.17
	LA.muchas(e, de, "Bala", n, t1, func(i: int, t: float) -> Transform3D: return Transform3D(LA._hacia((v[i] as Vector3).normalized()) * Basis(Vector3.RIGHT, t * 30.0 + i) * LA._esc(0.62 * k), (v[i] as Vector3) * t / t1))
	for i in n:
		_trazo(e, de, de + (v[i] as Vector3), 0.016 * k, 0.22, TAN, Color(1, 0.98, 0.9), 0.7)
	_tras(ctx, t1, func() -> void:
		for i in n:
			var p: Vector3 = de + (v[i] as Vector3)
			if i % 2 == 0:
				LA.pedazos(e, p, 3, 2.2, 0.15, Vector3.ZERO, "Perdigon", 0.8)
			else:
				Luz.soltar(e, p, {"tex": "humo", "tapa": 0.85, "n": 3, "vida": 0.55, "color": HARINA, "tam": [0.18, 0.36], "curva": "crece", "dir": Vector3.UP, "abre": 45.0, "vel": [0.5, 1.4]}))


static func _patea(ctx: Dictionary, k: float) -> void:
	var q: Node3D = ctx["quien"]
	Luz.soltar(ctx["escena"], q.global_position - (ctx["dir"] as Vector3) * 0.35 + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": int(8 * k), "vida": 0.7, "color": Leon.TIERRA, "tam": [0.25, 0.5], "curva": "crece", "dir": -(ctx["dir"] as Vector3) + Vector3.UP * 0.5, "abre": 40.0, "vel": [0.8, 2.2 * k], "freno": 2.0})


## Un puñado de galletas, todas juntas y muy duras.
func virote_certero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _canon(q)
	_fogon(e, p, d, 1.5)
	LA.aro(e, p + d * 0.25, d, 0.08, 0.50, 0.26, 2.0)
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4.5)) - 0.6, float(ctx["mec"].get("angulo", 70)), 11)
	_patea(ctx, 1.0)
	_tras(ctx, 0.28, func() -> void: _salta(e, _canon(q) - d * 0.7, d, q.global_position.y, "Cartucho", 1.0))


func rafaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	for i in int(ctx["mec"].get("golpes", 4)):
		_tras(ctx, float(ctx["mec"].get("retraso", 0.15)) + i * float(ctx["mec"].get("cada", 0.15)) - 0.03, func() -> void:
			var p := _canon(q)
			var a := _pecho(ctx, 5.0)
			_fogon(e, p, (a - p).normalized(), 1.0)
			for k in 3:
				_tiro(e, p, a + Vector3(randf_range(-0.3, 0.3), randf_range(-0.35, 0.3), randf_range(-0.3, 0.3)), 34.0, 0.5)
			_salta(e, p - d * 0.7, d, q.global_position.y, "Cartucho", 0.95))


## Los dos cañones a la vez, cargados hasta arriba.
func disparo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _canon(q)
	_fogon(e, p, d, 2.4)
	for i in 2:
		LA.aro(e, p + d * (0.3 + 0.7 * i), d, 0.12, 0.78 - 0.2 * i, 0.32, 2.0)
	_perdigones(ctx, p, d, float(ctx["mec"].get("alcance", 4)) - 0.5, float(ctx["mec"].get("angulo", 50)), 18, 1.2)
	LA.bocanadas(e, p + d * 0.9 - Vector3.UP * 0.5, "Nube", 6, 0.8, 0.8, 0.42, 0.4)
	_patea(ctx, 2.0)
	LA.pedazos(e, q.global_position + d * 0.4, 5, 2.6, 0.2, Vector3.ZERO, "Terron")
	for i in 2:
		_tras(ctx, 0.36 + 0.07 * i, func() -> void: _salta(e, _canon(q) - d * 0.7, d, q.global_position.y, "Cartucho", 1.0))


## La galleta del abuelo. Lleva años en el bolsillo y atraviesa paredes.
func virote_perforante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 7))
	var p := _canon(q)
	var a := q.global_position + Vector3.UP * 0.55 + d * largo      # a la altura de los que son más bajos que él
	_fogon(e, p, d, 1.7)
	_tiro(e, p, a, 30.0, 2.4)
	_trazo(e, p, a, 0.13, 0.42, LUNA, Color(1, 1, 0.92), 0.55)
	for i in 5:
		_tras(ctx, 0.045 * i, func() -> void:
			var c := p.lerp(a, (i + 0.8) / 5.5)
			LA.aro(e, c, d, 0.08, 0.50, 0.34, 2.5)
			Luz.soltar(e, _suelo(ctx, c) + Vector3.UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 5, "vida": 0.7, "color": Leon.TIERRA, "tam": [0.25, 0.5], "curva": "crece", "dir": Vector3.UP + d * 0.8, "abre": 40.0, "vel": [0.8, 2.0]}))
	_patea(ctx, 1.4)
	_tras(ctx, 0.34, func() -> void: _salta(e, _canon(q) - d * 0.7, d, q.global_position.y, "Cartucho", 1.05))


## Galletas de ají: a él le encantan. Sale una llamarada, y por el suelo quedan los ajíes ardiendo.
func disparo_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var mec: Dictionary = ctx["mec"]
	var largo := float(mec.get("alcance", 6))
	var ang := float(mec.get("angulo", 80))
	_tras(ctx, float(mec.get("retraso", 0.3)) - 0.20, func() -> void:
		var p := _canon(q)
		_fogon(e, p, d, 2.6)
		Luz.relampago(e, p + d * 2.0, Color(1.0, 0.55, 0.20), 4.0, 11.0, 0.7)
		for i in 7:
			var x := d.rotated(Vector3.UP, deg_to_rad(lerpf(-ang * 0.42, ang * 0.42, i / 6.0)))
			Luz.soltar(e, p, {"tex": "llama", "n": 15, "vida": 0.50, "dura": 0.16, "color": Luz.FUEGO, "tam": [0.55, 1.15], "curva": "crece", "dir": x - Vector3.UP * 0.05, "abre": 7.0, "vel": [largo * 2.0, largo * 2.7], "freno": largo * 1.9, "r": 0.06, "gira": 90.0})
			_tiro(e, p, _suelo(ctx, q.global_position + x * largo * 0.86) + Vector3.UP * 0.1, largo * 3.6, 1.3, Color(1.0, 0.5, 0.2), false, "Chile")
			_tras(ctx, 0.20 + 0.02 * absf(i - 3), func() -> void:
				for u in [0.48, 0.86]:
					var c := _suelo(ctx, q.global_position + x * largo * float(u))
					Luz.mancha(e, c + Vector3.UP * 0.03, 0.75, 3.0, Color(0.10, 0.07, 0.05, 0.70))
					Luz.soltar(e, c + Vector3.UP * 0.05, {"tex": "llama", "n": 5, "vida": 0.55, "dura": 1.5, "color": Luz.FUEGO, "tam": [0.22, 0.48], "dir": Vector3.UP, "abre": 14.0, "vel": [0.7, 1.5], "forma": "caja", "caja": Vector3(0.32, 0.02, 0.32)})
					LA.muchas(e, c, "Chile", 2, 1.9, func(k: int, t: float) -> Transform3D:
						return Transform3D(Basis(Vector3.UP, i + k * 2.0) * LA._esc(1.5 * LA._entra(t, 1.9, 0.05)), Vector3(0.28 * (k * 2 - 1), 0.10 + 0.05 * absf(sin(t * 9.0 + k)), 0.15 * sin(i + k))))
		)
		Luz.soltar(e, p + d * largo * 0.45, {"tex": "humo", "tapa": 0.8, "n": 12, "vida": 1.5, "color": Luz.HUMO, "tam": [0.7, 1.4], "curva": "crece", "forma": "caja", "caja": Vector3(1.4, 0.2, 1.4), "dir": Vector3.UP, "abre": 20.0, "vel": [0.6, 1.5]})
		_patea(ctx, 1.8))


# ================================================================== RASTREADOR · las dos bizcocheras

static func _pistola(q: Node3D, i: int) -> Vector3:
	return q.vivo.boca("I" if i % 2 == 0 else "D")


## Le tira la galleta al pie, y el cachorro fantasma va a buscarla. Agarra lo que encuentra, que es la pierna, y no suelta.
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
		var r := 0.62 if o == null or not is_instance_valid(o) else clampf(LA._alto(o) * 0.34, 0.42, 1.4)
		var s := float(ctx["mec"]["estado"]["s"])
		var d: Vector3 = ctx["dir"]
		for m in 2:                                                           # dos: uno de cada pierna
			var g := (0.9 if m == 0 else -0.9)
			var x := (-d).rotated(Vector3.UP, g)
			var n := RG.anima(e, b, s)
			var pe := LA.perrito()
			n.add_child(pe)
			n.paso = func(nn: Node3D, f: float, _dt: float) -> void:
				var tt := f * s
				if o != null and is_instance_valid(o):
					nn.global_position = (o as Node3D).global_position
				var k := LA._entra(tt, s, 0.12, 0.25)
				pe.position = x * (r + 0.30 + 0.8 * (1.0 - smoothstep(0.0, 0.16, tt))) + Vector3.UP * (0.36 + 0.03 * sin(tt * 30.0))
				pe.basis = LA._giro(-x) * Basis(Vector3.BACK, 0.35 * sin(tt * 24.0 + m * 2.0)) * Basis(Vector3.RIGHT, 0.10) * LA._esc(0.95 * k)      # tironea
		LA.mordisco(e, b + Vector3.UP * 0.35, d, 0.9, 0.36)
		Leon.polvo(e, b, 0.8, 10, 0.4, 0.45)
		Luz.onda(e, b + Vector3.UP * 0.06, 0.2, 1.2, 0.35, LA.FANTASMA))


## Hora del postre: las dos sin parar sobre el mismo lugar. El suelo queda lleno de migas y cuesta caminar.
func red(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var c: Vector3 = ctx["punto"]
	var r := float(mec.get("radio", 2.5))
	var n := int(mec.get("golpes", 5)) * 2
	var cada := float(mec.get("cada", 0.2)) / 2.0
	Luz.marca(e, _suelo(ctx, c) + Vector3.UP * 0.05, r, n * cada + 0.6, Color(TAN, 0.65), "anillo", 0.4)
	var L := []
	for i in n:
		var g := i * 2.39996
		L.append(_suelo(ctx, c + Vector3(cos(g), 0, sin(g)) * r * 0.86 * sqrt((i + 0.5) / n)) + Vector3.UP * 0.05)
		_tras(ctx, i * cada, func() -> void:
			var p := _pistola(q, i + 1)
			var a: Vector3 = L[i]
			_fogon(e, p, (a - p).normalized(), 0.75)
			_salta(e, p, ctx["dir"], q.global_position.y)
			var t := _tiro(e, p, a, 38.0, 0.9)
			_tras(ctx, t, func() -> void:
				Luz.soltar(e, a, {"tex": "humo", "tapa": 0.9, "n": 5, "vida": 0.7, "color": HARINA, "tam": [0.25, 0.55], "curva": "crece", "dir": Vector3.UP, "abre": 25.0, "vel": [1.0, 2.6]})
				Luz.onda(e, a, 0.08, 0.6, 0.25, Color(1.0, 0.90, 0.65, 0.7))))
	LA.muchas(e, c, "Galleta", n, n * cada + 1.6, func(i: int, t: float) -> Transform3D:      # clavadas donde cayeron
		var s := t - i * cada - 0.16
		return Transform3D(Basis(Vector3.UP, i * 1.9) * Basis(Vector3.BACK, 1.0 + 0.25 * sin(maxf(0.0, s) * 40.0) * exp(-maxf(0.0, s) * 8.0)) * LA._esc(0.62 * smoothstep(0.0, 0.05, s) * (1.0 - smoothstep(1.2, 1.5, s))), (L[i] as Vector3) - c + Vector3.UP * 0.10))


## Vacía los dos tambores: una, la otra, una, la otra.
func boleadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	for i in int(mec.get("golpes", 6)):
		_tras(ctx, float(ctx["t_impacto"]) + i * float(mec.get("cada", 0.12)) - 0.05, func() -> void:
			var p := _pistola(q, i)
			var a := _pecho(ctx, 7.0) + Vector3(randf_range(-0.15, 0.15), randf_range(-0.25, 0.25), randf_range(-0.15, 0.15))
			_fogon(e, p, (a - p).normalized(), 0.95)
			_tiro(e, p, a, 40.0, 1.0, TAN if i % 2 == 0 else LUNA)
			_salta(e, p, ctx["dir"], q.global_position.y))


## La de harina. Revienta en la cara y no se ve nada, pero huele a desayuno.
func trampa_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pistola(q, 1)
	var a := _pecho(ctx, 7.0) + Vector3.UP * 0.2
	var t := maxf(0.05, float(ctx["t_impacto"]))
	_fogon(e, p, (a - p).normalized(), 0.9)
	_salta(e, p, ctx["dir"], q.global_position.y)
	_tiro(e, p, a, p.distance_to(a) / t, 1.1, Color(1.0, 0.98, 0.90), true, "Lata")
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 4.0, 0.36, Color(1, 1, 1))
		Luz.destello(e, a, 2.2, 0.65, Color(1.0, 0.96, 0.84), "suave")
		Luz.relampago(e, a, Color(1, 1, 1), 5.0, 9.0, 0.5)
		Luz.onda(e, _suelo(ctx, a) + Vector3.UP * 0.06, 0.3, 2.4, 0.4, Color(1, 1, 1, 0.9))
		LA.bocanadas(e, a - Vector3.UP * 0.7, "Nube", 9, 1.0, 1.3, 0.80, 0.8)
		LA.pedazos(e, a, 8, 4.0, 0.16, Vector3.ZERO, "Perdigon")
		Luz.soltar(e, a, {"tex": "humo", "tapa": 0.7, "n": 12, "vida": 1.1, "color": HARINA, "tam": [0.5, 1.0], "curva": "crece", "forma": "bola", "r": 0.3, "afuera": true, "vel": [0.8, 1.8], "freno": 1.5}))


## Gira con los brazos abiertos y convida a todo el mundo. A la fuerza.
func campo_minado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var r := float(mec.get("radio", 5))
	var n := int(mec.get("golpes", 8))
	var cada := float(mec.get("cada", 0.25))
	Luz.marca(e, q.global_position + Vector3.UP * 0.05, r, n * cada + 0.4, Color(TAN, 0.55), "anillo", 1.2)
	for i in n:
		_tras(ctx, cada * (i + 0.5), func() -> void:
			if not is_instance_valid(q) or not is_instance_valid(q.vivo):
				return
			var c: Vector3 = q.global_position
			for l in ["I", "D"]:
				var p: Vector3 = q.vivo.boca(l)
				var d := Vector3(p.x - c.x, 0.0, p.z - c.z).normalized()
				_fogon(e, p, d, 0.85)
				_tiro(e, p, _suelo(ctx, c + d * r) + Vector3.UP * 0.35, 40.0, 1.0, TAN if l == "I" else LUNA)
				_salta(e, p, d, c.y)
			Luz.onda(e, c + Vector3.UP * 0.07, 0.5, r * 0.6, 0.3, Color(1.0, 0.88, 0.60, 0.45)))


# ================================================================== RASTREADOR · el rifle de la lupa

## La luz de la lupa lo busca por el suelo, y cuando lo encuentra le queda la mira encima, con un huesito en el medio.
func marcar_presa(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	if o == null or not is_instance_valid(o):
		return
	var n := RG.anima(e, q.global_position, 1.1)
	var h := Luz.Haz.new(LUNA, Color(1, 1, 0.9))
	n.add_child(h)
	var m := LA.pieza("Mira")
	n.add_child(m)
	m.top_level = true
	var mano := clampf(LA._alto(o) * 0.60, 0.8, 2.5)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(o) or not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		var t := f * 1.1
		var a: Vector3 = Leon._pecho_de(o, 0.62)
		h.apuntar(_canon(q), a + Vector3(sin(t * 17.0), cos(t * 13.0), 0) * 0.35 * (1.0 - smoothstep(0.0, 0.35, t)), 0.030, (1.0 - smoothstep(0.65, 0.85, t)) * 0.9)
		var k := lerpf(3.4, 1.0, 1.0 - pow(1.0 - clampf((t - 0.12) / 0.30, 0.0, 1.0), 3.0)) * mano
		m.global_position = a
		RG._de_cara(m)
		m.basis = m.basis.orthonormalized() * Basis(Vector3.BACK, 2.4 * (1.0 - smoothstep(0.12, 0.45, t))) * LA._esc(k * smoothstep(0.08, 0.16, t) * (1.0 + 0.12 * sin(maxf(0.0, t - 0.45) * 26.0) * exp(-maxf(0.0, t - 0.45) * 6.0)) * (1.0 - smoothstep(0.92, 1.08, t)))
	_tras(ctx, 0.42, func() -> void:
		if is_instance_valid(o):
			Luz.destello(e, Leon._pecho_de(o, 0.62), 1.0, 0.16, LUNA)
			LA.muchas(e, (o as Node3D).global_position, "Huella", 6, 1.2, func(i: int, t: float) -> Transform3D:      # y las huellas que dejó, encendidas
				var g := TAU * i / 6.0
				return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * LA._esc(0.9 * LA._entra(t - 0.04 * i, 1.2 - 0.04 * i)), Vector3(cos(g), 0, sin(g)) * 0.95 + Vector3.UP * 0.05)))


## Le pasa silbando al lado de la oreja. Era la última de chocolate.
func aullido_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _canon(q)
	var a := _pecho(ctx, 14.0)
	_fogon(e, p, d, 1.3)
	_trazo(e, p, a, 0.05, 0.28, TAN, Color(1, 1, 1), 0.3)
	var t := _tiro(e, p, a, 70.0, 1.3)
	_tras(ctx, t, func() -> void:
		LA.aro(e, a, d, 0.10, 0.75, 0.36, 3.0)
		Luz.aro(e, a, d, 0.10, 0.9, 0.45, Color(1.0, 1.0, 1.0, 0.8))
		LA.pedazos(e, a, 5, 3.0, 0.18, d * 0.4, "Perdigon"))
	_tras(ctx, 0.30, func() -> void: _salta(e, _canon(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.2))


## Culatazo, y de paso le roba un mordisco.
func mordisco(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _pecho(ctx, 1.3)
	Leon.arco(e, q.global_position + Vector3.UP * 1.0, ctx["dir"], 0.9, 1.5, 2.0, 0.26, TAN, 0.0, 0.45, false, 0.9, true)
	_tras(ctx, 0.05, func() -> void:
		Luz.destello(e, p, 1.3, 0.16, Color(1.0, 0.95, 0.80))
		LA.mordisco(e, p, ctx["dir"], 1.15, 0.38)
		LA.aro(e, p, ctx["dir"], 0.12, 0.60, 0.28, 3.0)
		Leon.chispas(e, p, 12, 6.0)
		Leon.polvo(e, _suelo(ctx, p), 0.6, 8, 0.35, 0.4))


## La galleta entera, sin partir. El estampido se ve en el aire y a él lo corre para atrás.
func persecucion_salvaje(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _canon(q)
	var o = ctx["principal"]
	var a: Vector3 = _pecho(ctx, 0.0) if o != null and is_instance_valid(o) else p + d * float(ctx["mec"].get("alcance", 15))
	_fogon(e, p, d, 2.2)
	_trazo(e, p, a, 0.12, 0.40, LUNA, Color(1, 1, 0.90), 0.25)
	var t := _tiro(e, p, a, 62.0, 2.2)
	for i in 3:
		_tras(ctx, 0.03 * i, func() -> void: LA.aro(e, p + d * (0.4 + 1.3 * i), d, 0.12, 0.85 - 0.16 * i, 0.38, 2.5))
	_patea(ctx, 2.2)
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 1.8, 0.2, Color(1.0, 0.92, 0.70))
		LA.aro(e, a, d, 0.15, 1.0, 0.38, 3.0)
		LA.pedazos(e, a, 12, 4.6, 0.26, d, "Perdigon")
		LA.bocanadas(e, _suelo(ctx, a), "Nube", 6, 0.9, 0.9, 0.5, 0.6)
		Leon.polvo(e, _suelo(ctx, a), 1.0, 12, 0.4, 0.5))
	_tras(ctx, 0.40, func() -> void: _salta(e, _canon(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.4))


## Apuntó un segundo entero sin relamerse. Eso, para él, es muchísimo.
func jauria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var p := _canon(q)
	var o = ctx["principal"]
	var a: Vector3 = Leon._pecho_de(o, 0.86) if o != null and is_instance_valid(o) else p + d * 18.0
	var x := (a - p).normalized()
	_fogon(e, p, x, 2.8)
	Luz.relampago(e, p + x, TAN, 4.0, 10.0, 0.3)
	_trazo(e, p, a, 0.20, 0.62, LUNA, Color(1.0, 1.0, 0.85), 0.15)
	var t := _tiro(e, p, a, 85.0, 2.6, LUNA, false)
	for i in 4:
		_tras(ctx, 0.02 * i, func() -> void: LA.aro(e, p + x * (0.5 + 1.6 * i), x, 0.15, 1.0 - 0.15 * i, 0.46, 3.0))
	_patea(ctx, 2.4)
	_tras(ctx, t, func() -> void:
		Luz.destello(e, a, 3.0, 0.28, Color(1.0, 0.96, 0.72))
		LA.mordisco(e, a, x, 1.7, 0.50)
		LA.aro(e, a, x, 0.2, 1.25, 0.46, 3.0)
		LA.pedazos(e, a, 16, 5.0, 0.26, Vector3.ZERO, "Perdigon")
		LA.pedazos(e, a, 8, 4.4, 0.24)
		Leon.chispas(e, a, 20, 9.0)
		Luz.relampago(e, a, TAN, 3.5, 7.0, 0.3)
		Kit.texto(e, a + Vector3(0, 0.9, 0), "¡A LA CABEZA!", Color(1.0, 0.85, 0.3), 44, 1.0))
	_tras(ctx, 0.62, func() -> void: _salta(e, _canon(q) - d * 0.9, d, q.global_position.y, "Vaina", 1.4))


# ================================================================== el golpe de siempre

## El golpe básico de las clases que pegan de lejos (ataque_basico.gd): el Chamán tira la raspa o un hongo; el Rastreador, galletas con el arma que lleve. -1 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, arma: String, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento: String) -> float:
	var v = q.vivo
	if not v.con_arma or not (v.clase == "rastreador" or (v.clase == "chaman" and elemento in ["agua", "naturaleza"])):
		return -1.0
	var de: Vector3 = v.punta_arma()
	if arma == "pistolas":
		de = v.boca("I") if (v.boca("I") as Vector3).distance_to(desde) < (v.boca("D") as Vector3).distance_to(desde) else v.boca("D")
	var d := (hasta - de).normalized()
	var t := maxf(0.05, desde.distance_to(hasta) / rapidez)                   # el daño entra cuando siempre: solo cambia cómo se ve
	var rara: Color = brillo[0] if not brillo.is_empty() else TAN
	match arma:
		"ballesta":
			_fogon(e, de, d, 1.1)
			var x := d.cross(Vector3.UP).normalized()
			for i in 5:
				_tiro(e, de, hasta + (x * cos(i * 2.4) + Vector3.UP * sin(i * 2.4)) * 0.16 * sqrt(i + 0.4), de.distance_to(hasta) / t, 0.50, rara, i % 2 == 0)
			_salta(e, de - d * 0.7, d, q.global_position.y, "Cartucho", 0.9)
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
			var c: Color = rara if not brillo.is_empty() else (RIO if elemento == "agua" else CURA)
			Luz.destello(e, de, 0.7, 0.16, c)
			if elemento == "agua":
				_raspa(e, de, hasta, t, 0.85, 0.30)
			else:
				LA.muchas(e, de, "Hongo%d" % (randi() % 3), 1, t, func(_i: int, s: float) -> Transform3D:
					var u := s / t
					return Transform3D(LA._hacia(d) * Basis(Vector3.RIGHT, PI * 0.5 + s * 12.0) * LA._esc(0.62 * minf(1.0, 0.4 + u * 4.0)), (hasta - de) * u + Vector3.UP * 0.9 * u * (1.0 - u) * 1.6))
			if not brillo.is_empty():
				_trazo(e, de, hasta, 0.05, t + 0.10, c, Color(1, 1, 1), 0.8)
			e.get_tree().create_timer(t).timeout.connect(func() -> void:
				if is_instance_valid(e) and e.is_inside_tree():
					Luz.destello(e, hasta, 0.9, 0.16, c)
					LA.aro(e, hasta, d, 0.08, 0.50, 0.28, 2.5)
					if elemento == "agua":
						agua(e, hasta, 0.6, 7)
					else:
						LA.brillos(e, hasta, 12, 0.4, 2.6)
						LA.pedazos(e, hasta, 4, 2.6, 0.15))
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if al_llegar.is_valid():
			al_llegar.call())
	return t
