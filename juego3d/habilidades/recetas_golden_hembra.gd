extends RefCounted
## Las quince habilidades de Chamán de la Golden Retriever hembra con esqueleto (juego3d/jugador/personaje_vivo.gd). Las reglas y las medidas son las de siempre
## (habilidades.json); lo que se ve es de ella y no de él: entierra huesos, se le olvida dónde, y de cada uno sale una flor. Su tótem es un cayado que brota con un
## copihue de campana, el río lo sube un salmón, la lluvia sale de una regadera que cargan dos abejorros, lo que pincha son cactos y lo que muerde, «perritos» (la flor).
## Las piezas (arte3d/vivos/perro_golden_retriever_hembra/efectos.glb) las hace herramientas/golden_retriever_hembra_efectos.py. Las llama Recetas.dibujar.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")      # las grietas y las cuentas de siempre
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")      # de él, solo cuentas: anima, _brota, _de_cara, _coronilla
const PIEZAS := "res://arte3d/vivos/perro_golden_retriever_hembra/efectos.glb"
const RAZA := "perro_golden_retriever_hembra"
const CHAMAN := ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu", "espiritu_del_rio", "lluvia_sanadora", "ola", "torrente",
	"tormenta_del_espiritu", "raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"]

const ROSA := Color(1.0, 0.52, 0.70)
const MIEL := Color(1.0, 0.80, 0.34)
const RIO := Color(0.48, 0.90, 0.92)
const HOJA := Color(0.66, 0.92, 0.40)
const POLEN := [[0.0, Color(1.0, 0.95, 0.66, 0.0)], [0.2, Color(1.0, 0.86, 0.42, 0.95)], [1.0, Color(1.0, 0.58, 0.22, 0.0)]]
const ROCIO := [[0.0, Color(0.92, 1.0, 1.0, 0.0)], [0.10, Color(0.90, 1.0, 1.0, 0.85)], [1.0, Color(0.66, 0.92, 0.95, 0.0)]]
const BARRO := [[0.0, Color(0.55, 0.38, 0.23, 0.0)], [0.12, Color(0.55, 0.38, 0.23, 0.62)], [1.0, Color(0.66, 0.50, 0.34, 0.0)]]
const PETALO := ["Petalo", "Petalo", "PetaloC"]                          # de copihue y de margarita
const FLORCITA := ["Florcita0", "Florcita1", "Florcita2"]

static var _mallas := {}


static func es_ella(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza) == RAZA


static func tiene(id: String, quien) -> bool:
	return id.begins_with("golden_retriever__") and id.get_slice("__", 1) in CHAMAN and es_ella(quien)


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
	mi.material_override = mat if mat != null else RG.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borran a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable, mat: Material = null) -> Kit.Animado:
	var a := RG.anima(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat if mat != null else RG.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-11, -3, -11), Vector3(22, 15, 22))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


static func _nada() -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		Leon._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Vector3(p.x, ctx["lanzador"]._suelo(p, p.y), p.z)


static func _gancho(q: Node3D) -> Vector3:                                 # la punta del cayado
	return q.vivo.punta_arma() if is_instance_valid(q.vivo) else Leon._pecho_de(q, 0.9)


static func _palma(q: Node3D) -> Vector3:
	return q.vivo.lugar("DedosD").origin if is_instance_valid(q.vivo) else Leon._pecho_de(q)


static func _boquita(q: Node3D) -> Vector3:
	return q.vivo.lugar("Cabeza").origin + (Leon._frente(q) * 0.60 + Vector3.UP * 0.02) * Leon._porte(q)


# ------------------------------------------------------------------ lo que suelta el jardín

## Pétalos alrededor de algo: donde(i, segundos, azar) -> [lugar, tamaño]. Van dando vueltas, cada uno a su ritmo.
static func sueltos(padre: Node3D, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable) -> Kit.Animado:
	var az := []
	for i in n:
		az.append(randf())
	return muchas(padre, pos, nombre, n, dur, func(i: int, t: float) -> Transform3D:
		var r: Array = donde.call(i, t, az[i])
		var g: float = t * (2.0 + 2.4 * float(az[i])) + i * 1.9
		return Transform3D(Basis.from_euler(Vector3(1.1 * sin(g), g * 0.8 + i, 0.9 * cos(g * 0.7))) * Basis.from_scale(Vector3.ONE * maxf(0.001, float(r[1]))), r[0]))


## Un puñado de pétalos que salta de un punto y cae meciéndose, como caen los de verdad.
static func petalos(padre: Node, p: Vector3, n: int, r: float, sube := 1.3, dur := 1.7, cuales: Array = PETALO, tam := 0.21) -> void:
	for k in cuales.size():
		var m := (n + cuales.size() - 1 - k) / cuales.size()
		if m <= 0:
			continue
		var v := []
		for i in m:
			var a := TAU * (i + float(k) / cuales.size()) / m + randf() * 0.6
			v.append([Vector3(cos(a), 0, sin(a)) * r * randf_range(0.45, 1.1), sube * randf_range(0.6, 1.2), randf() * TAU])
		sueltos(padre as Node3D, p, cuales[k], m, dur, func(i: int, t: float, z: float) -> Array:
			var q: Array = v[i]
			var u := t / dur
			var s := 1.0 - pow(1.0 - minf(1.0, u * 1.8), 2.4)
			var mece := 0.22 * minf(1.0, u * 2.0)
			var alto := float(q[1]) * (3.6 * minf(u * 1.6, 1.0) * (1.0 - 0.72 * minf(u * 1.6, 1.0))) * (1.0 - u * u)
			return [(q[0] as Vector3) * s + Vector3(mece * sin(t * 3.6 + float(q[2])), alto + 0.04, mece * cos(t * 3.1 + float(q[2]))),
					tam * (0.75 + 0.55 * z) * minf(1.0, t * 14.0) * (1.0 - smoothstep(0.78, 1.0, u))])


## Llueven pétalos sobre un círculo.
static func llueven(padre: Node, p: Vector3, r: float, alto: float, n: int, dur: float, cuales: Array = PETALO, tam := 0.20) -> void:
	for k in cuales.size():
		var m := n / cuales.size()
		var v := []
		for i in m:
			var a := randf() * TAU
			v.append([Vector3(cos(a), 0, sin(a)) * r * sqrt(randf()), randf() * TAU])
		sueltos(padre as Node3D, p, cuales[k], m, dur, func(i: int, t: float, z: float) -> Array:
			var cae := dur * (0.50 + 0.25 * z)
			var u := clampf((t - (dur - cae) * z) / cae, 0.0, 1.0)
			return [(v[i][0] as Vector3) + Vector3(0.30 * sin(t * 2.6 + float(v[i][1])), alto * (1.0 - u) + 0.05, 0.30 * cos(t * 2.2 + float(v[i][1]))), tam * (0.75 + 0.55 * z) * smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.93, 1.0, u))])


## Terrones de tierra: ella siempre anda cavando.
static func terrones(padre: Node, centro: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, dur := 1.0) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.30, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.22, d * fuerza * 0.50 + Vector3.UP * fuerza * randf_range(0.7, 1.25), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 12.0), tam * randf_range(0.40, 1.0)])
	muchas(padre, centro, "Terron%d" % (randi() % 3), n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var cae := v0.y / 7.5
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.35)
		p.y = v0.y * t - 7.5 * t * t if t < cae else maxf(0.0, v0.y * 0.28 * (t - cae) - 7.5 * (t - cae) * (t - cae))
		var e: float = float(q[4]) * (1.0 - smoothstep(0.72, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * Basis.from_scale(Vector3.ONE * maxf(0.001, e)), p + Vector3.UP * e * 0.3))
	Luz.soltar(padre, centro + Vector3.UP * 0.08, {"tex": "humo", "tapa": 0.9, "n": maxi(4, n), "vida": 0.75, "color": BARRO, "tam": [0.25 + 0.05 * fuerza, 0.45 + 0.09 * fuerza], "curva": "crece", "forma": "anillo", "r": 0.18, "afuera": true, "alza": 0.5, "vel": [0.5, 0.9 + 0.25 * fuerza], "freno": 1.6})


## Agua: gotas que apuntan hacia donde van. de_miel: las que curan.
static func gotas(padre: Node, p: Vector3, n: int, rapidez: float, tam := 0.16, hacia := Vector3.ZERO, alza := 1.0, dur := 0.8, de_miel := false) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.6
		v.append([(Vector3(cos(a), 0, sin(a)) * randf_range(0.3, 1.0) + hacia + Vector3.UP * alza * randf_range(0.6, 1.3)) * rapidez, tam * randf_range(0.5, 1.15)])
	muchas(padre, p, "GotaV" if de_miel else "Gota", n, dur, func(i: int, t: float) -> Transform3D:
		var v0: Vector3 = v[i][0]
		var va := v0 + Vector3.DOWN * 11.0 * t
		var e := float(v[i][1]) * (1.0 - smoothstep(0.65, 1.0, t / dur))
		return Transform3D(RG._cola_atras(va) * Basis.from_scale(Vector3(1.0, 1.25, 1.0) * maxf(0.001, e)), v0 * t + Vector3.DOWN * 5.5 * t * t))


## Un chapuzón: agua, gotas, los pétalos que venían flotando y el suelo mojado.
static func chapuzon(padre: Node, p: Vector3, r: float, y: float, n := 10, hacia := Vector3.ZERO) -> void:
	Luz.soltar(padre, p, {"tex": "salpica", "tapa": 1.0, "n": int(n * 1.3), "vida": 0.55, "color": Luz.AGUA, "tam": [0.34 * r, 0.74 * r], "curva": "crece", "forma": "anillo", "r": 0.25 * r, "afuera": true, "alza": 1.1, "vel": [1.6 * r, 3.2 * r], "grav": Vector3(0, -6.5, 0)})
	Luz.soltar(padre, p, {"tex": "humo", "tapa": 0.9, "n": n, "vida": 0.7, "color": ROCIO, "tam": [0.4 * r, 0.8 * r], "curva": "crece", "forma": "anillo", "r": 0.3 * r, "afuera": true, "alza": 0.4, "vel": [1.0 * r, 2.2 * r], "freno": 2.0 * r})
	gotas(padre, p, n, 3.6 + 0.8 * r, 0.16 + 0.03 * r, hacia)
	petalos(padre, p, maxi(3, n / 2), 0.9 * r, 0.9, 1.3)
	Luz.mancha(padre, Vector3(p.x, y + 0.03, p.z), 0.85 * r, 1.6, Color(0.14, 0.32, 0.38, 0.42))


## Donde cura: polen que sube.
static func polen(padre: Node3D, p: Vector3, r: float, n: int, dura := 0.0) -> void:
	Luz.soltar(padre, p, {"tex": "destello", "tapa": 0.25, "n": n, "vida": 1.05, "dura": dura, "color": POLEN, "tam": [0.08, 0.19], "forma": "anillo", "r": r, "hueco": 0.2, "dir": Vector3.UP, "abre": 10.0, "vel": [0.7, 1.7]})


## Florcitas que se abren en el suelo, de adentro hacia afuera, y se quedan hasta el final. lugares: [[dónde (desde p), cuándo, tamaño]].
static func florecen(padre: Node, p: Vector3, lugares: Array, dur: float, cuales: Array = FLORCITA) -> void:
	for c in cuales.size():
		var suyas := []
		for i in lugares.size():
			if i % cuales.size() == c:
				suyas.append(lugares[i])
		if suyas.is_empty():
			continue
		muchas(padre, p, cuales[c], suyas.size(), dur, func(i: int, t: float) -> Transform3D:
			var w: Array = suyas[i]
			var k: float = RG._brota(t - float(w[1]), dur - float(w[1]), 0.30, 0.45) * float(w[2])
			return Transform3D(Basis(Vector3.UP, i * 2.1 + c + 0.10 * sin(t * 1.7 + i)) * Basis(Vector3.RIGHT, 0.16 * sin(i * 2.7 + c)) * Basis.from_scale(Vector3(k, k, k)), (w[0] as Vector3) + Vector3.UP * 0.05))


## Lugares para florecen: n puntos repartidos en un círculo, que brotan a medida que la ola llega.
static func _en_rueda(ctx: Dictionary, p: Vector3, r: float, n: int, desde := 0.0, por_bloque := 0.10, tam := [0.20, 0.34]) -> Array:
	var L := []
	for i in n:
		var g := i * 2.39996 + 0.6
		var d := r * sqrt((i + 0.6) / n)
		L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * d) - p, desde + por_bloque * d, randf_range(float(tam[0]), float(tam[1]))])
	return L


## El salmón, de `de` a `a_`: colea, salta en arco y deja agua y pétalos. por(f) -> hasta dónde va (0 a 1); sin nada, derecho.
static func salmon(e: Node, de: Vector3, a_: Vector3, dur: float, tam: float, salto: float, por := Callable()) -> void:
	var a := RG.anima(e, de, dur)
	var pez := pieza("Salmon")
	var cola := pieza("SalmonCola")
	pez.add_child(cola)
	cola.position = Vector3(0, 0.01, -0.55)
	a.add_child(pez)
	var antes := [de]
	var mira := [(a_ - de).normalized()]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var u: float = por.call(f) if por.is_valid() else f
		var p := de.lerp(a_, u) + Vector3.UP * salto * 4.0 * u * (1.0 - u)
		n.global_position = p
		var v: Vector3 = p - antes[0]
		if v.length() > 0.004 and not por.is_valid():
			mira[0] = v.normalized()
		var d: Vector3 = mira[0]
		var t := f * dur
		pez.basis = Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.UP, 0.26 * sin(t * 26.0)) * Basis(Vector3.BACK, 0.30 * sin(t * 13.0))
		antes[0] = p
		pez.scale = Vector3.ONE * tam * (0.35 + 0.65 * minf(1.0, t * 9.0)) * (1.0 - smoothstep(0.96, 1.0, f) * 0.6)
		cola.rotation.y = 0.80 * sin(t * 26.0 - 1.3)
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "n": 30, "vida": 0.42, "dura": dur, "color": Luz.GOTA, "tam": [0.10, 0.24], "r": 0.16 * tam, "vel": [0.3, 1.2], "grav": Vector3(0, -5.0, 0)})
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.85, "n": 20, "vida": 0.40, "dura": dur, "color": ROCIO, "tam": [0.25 * tam, 0.55 * tam], "curva": "crece", "r": 0.10, "vel": [0.0, 0.4]})


## Un abejorro. El que lo usa le bate las alas con _aletea.
static func abejorro() -> Node3D:
	var n := Node3D.new()
	n.add_child(pieza("Abeja"))
	for sg: float in [1.0, -1.0]:
		var al := pieza("AbejaAD" if sg > 0.0 else "AbejaAI")
		al.position = Vector3(0.04 * sg, 0.088, 0.0)
		n.add_child(al)
	return n


static func _aletea(n: Node3D, t: float) -> void:
	for k in 2:
		(n.get_child(k + 1) as Node3D).rotation = Vector3(0.0, 0.0, (1.0 - 2.0 * k) * (0.15 + 0.75 * sin(t * 83.0)))


# ------------------------------------------------------------------ curar

## Un cayado grande brota torcido del hueso que enterró, y arriba cuelga un copihue: con cada campanada caen polen y pétalos, y florece hasta donde llega.
func totem_de_vida(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var r := float(ctx["mec"].get("radio", 4))
	var mira: Vector3 = -(ctx["dir"] as Vector3)
	_tras(ctx, 0.18, func() -> void:
		var a := RG.anima(e, p, dur)
		var to := pieza("Cayado")
		a.add_child(to)
		to.rotation.y = atan2(mira.x, mira.z)
		var ca := pieza("Campana")
		ca.position = Vector3(0.66, 1.70, 0.0)
		to.add_child(ca)
		var latidos := [0]
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var k: float = RG._brota(t, dur, 0.38, 0.40)
			var u := fmod(t, 1.0)
			to.scale = Vector3(minf(k, 1.0) * 0.4 + k * 0.6, k, minf(k, 1.0) * 0.4 + k * 0.6) * 1.05
			to.position.y = -0.4 * (1.0 - minf(1.0, k))
			to.rotation.z = 0.03 * sin(t * 1.9)
			var toca := (exp(-u * 1.9) * sin(u * 11.0) if t > 0.95 else 0.25 * sin(t * 9.0) * exp(-t * 1.5))
			ca.rotation = Vector3(0.18 * toca, 0.0, 0.62 * toca)
			ca.scale = Vector3.ONE * maxf(0.001, smoothstep(0.25, 0.55, t)) * (1.0 + 0.10 * exp(-u * 9.0) * float(t > 0.95))
			if int(t) > latidos[0]:
				latidos[0] = int(t)
				if t < dur - 0.5:
					var c := ca.global_position - Vector3.UP * 0.45
					Luz.onda(e, p + Vector3.UP * 0.06, 0.4, r, 0.85, Color(MIEL, 0.60))
					Luz.aro(e, c, Vector3.UP, 0.20, 1.1, 0.55, Color(1.0, 0.86, 0.60, 0.85))
					Luz.destello(e, c - Vector3.UP * 0.15, 0.7, 0.35, Color(1.0, 0.88, 0.55, 0.9))
					petalos(e, c, 4, 0.9, 0.2, 1.5)
					polen(e as Node3D, p + Vector3.UP * 0.1, r * 0.8, 9)
		Luz.soltar(e, p + to.basis * Vector3(0.69, 1.05, 0.0), {"tex": "destello", "tapa": 0.25, "n": 12, "vida": 1.1, "dura": dur - 1.2, "color": POLEN, "tam": [0.06, 0.14], "r": 0.16, "dir": Vector3.DOWN, "abre": 18.0, "vel": [0.5, 1.0]})
		terrones(e, p, 12, 4.2, 0.20)
		petalos(e, p + Vector3.UP * 0.3, 12, 1.3)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.7, MIEL)
		if Leon._calidad(ctx["quien"]) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.4, Color(1.0, 0.76, 0.50), 1.6, 5.0, 0.6))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur + 0.15, Color(1.0, 0.66, 0.60, 0.42), "anillo", 0.12)
	florecen(e, p, _en_rueda(ctx, p, r * 0.94, 21, 0.38, 0.16), dur)
	var L := []                                                               # y al pie, las que van saliendo de otros huesos
	for i in 5:
		var g := TAU * i / 5.0 + 0.5
		L.append(_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.40) - p)
	for i in 5:
		muchas(e, p, "Mata%d" % (i % 4), 1, dur, func(_i: int, t: float) -> Transform3D:
			var k: float = RG._brota(t - 0.6 - 0.35 * i, dur - 0.6 - 0.35 * i, 0.40, 0.45) * 0.78
			return Transform3D(Basis(Vector3.UP, i * 1.9) * Basis(Vector3.RIGHT, 0.07 * sin(t * 1.8 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), L[i]))


## Sopla los pétalos que lleva en la palma: van en remolino detrás del abejorro, rodean al amigo y le dejan una flor en el pecho.
func toque_sanador(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.17, func() -> void:
		if not is_instance_valid(o):
			return
		var de := _palma(q) + Leon._frente(q) * 0.12 + Vector3.UP * 0.08
		var va := 0.16 if o == q else clampf(de.distance_to(Leon._pecho_de(o)) / 10.0, 0.18, 0.60)
		var dur := va + 0.22
		var x := (Leon._pecho_de(o) - de).cross(Vector3.UP).normalized() if o != q else Vector3.RIGHT
		for c in 2:
			sueltos(e as Node3D, de, PETALO[c * 2], 9, dur, func(i: int, t: float, z: float) -> Array:
				if not is_instance_valid(o):
					return [Vector3.ZERO, 0.001]
				var u := clampf((t - 0.018 * i) / va, 0.0, 1.0)
				var h: Vector3 = Leon._pecho_de(o) - de
				var g := u * 9.0 + i * 0.7 + c * PI
				return [h * u + (x * cos(g) + Vector3.UP * sin(g)) * (0.10 + 0.30 * sin(PI * u)) + Vector3.UP * 0.30 * sin(PI * u), 0.21 * (0.8 + 0.5 * z) * smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.90, 1.0, u))])
		var ab := RG.anima(e, de, va)
		var b := abejorro()
		ab.add_child(b)
		ab.paso = func(n: Node3D, f: float, _dt: float) -> void:
			if not is_instance_valid(o):
				return
			var h: Vector3 = Leon._pecho_de(o)
			n.global_position = de.lerp(h, f) + Vector3.UP * (0.35 * sin(PI * f) + 0.05 * sin(f * 30.0)) + x * 0.10 * sin(f * 21.0)
			b.scale = Vector3.ONE * 1.25 * smoothstep(0.0, 0.2, f)
			b.rotation.y = atan2(h.x - de.x, h.z - de.z)
			_aletea(b, f * va)
		Luz.soltar_en(ab, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": 20, "vida": 0.5, "dura": va, "color": POLEN, "tam": [0.07, 0.16], "r": 0.10, "vel": [0.1, 0.5]})
		_tras(ctx, va, func() -> void:
			if is_instance_valid(o):
				_posa(e, o)))


## La flor se abre en el pecho del amigo, y se deshace en pétalos que lo rodean subiendo.
static func _posa(e: Node, o: Node3D) -> void:
	var p: Vector3 = Leon._pecho_de(o)
	var al: float = p.y - o.global_position.y
	var a := RG.anima(o, p, 0.95)
	var fl := pieza("Florona")                              # la grande, en chico: agrandada, una florcita quedaba en cinco cartones
	a.add_child(fl)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.95
		n.global_position = o.global_position + Vector3.UP * (al + 0.30 * f)
		RG._de_cara(fl)
		fl.position = fl.global_basis.z * 0.50
		fl.basis = fl.basis.orthonormalized() * Basis(Vector3.BACK, 1.6 * (1.0 - pow(1.0 - minf(1.0, t / 0.35), 3.0))) * Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3.ONE * 0.27 * maxf(0.001, (0.92 + 0.30 * exp(-t * 7.0) * cos(t * 22.0)) * minf(1.0, t * 10.0) * (1.0 - smoothstep(0.60, 0.95, t))))
	Luz.destello(e, p, 1.9, 0.45, Color(1.0, 0.76, 0.62, 0.85), "suave")
	Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 1.7, 0.55, ROSA)
	polen(o, o.global_position + Vector3.UP * 0.2, 0.6, 18, 0.5)
	for c in 2:
		var h := sueltos(o, o.global_position, PETALO[c * 2], 9, 1.4, func(i: int, t: float, z: float) -> Array:
			var u := clampf((t - 0.03 * i) / 1.05, 0.0, 1.0)
			var g := TAU * i / 9.0 + t * 4.4 + c * 0.35
			return [Vector3(cos(g), 0, sin(g)) * lerpf(0.95, 0.42, u) + Vector3.UP * (0.1 + 1.95 * u), 0.22 * sin(PI * u) * (0.7 + 0.5 * z)])
		h.position = Vector3.ZERO


## Le tira un hueso. Cae detrás del amigo, se entierra solo, y de ahí le crece una flor tan grande que le hace de sombrilla y le llueve polen.
func semilla_de_vida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	_tras(ctx, 0.19, func() -> void:
		if not is_instance_valid(o):
			return
		var de := _palma(q) + Vector3.UP * 0.12
		var fr: Vector3 = Leon._frente(o)
		var en := _suelo(ctx, o.global_position - fr * 0.50)
		var va := clampf(de.distance_to(en) / 9.0, 0.34, 0.62)
		var a := RG.anima(e, de, va)
		var s := pieza("Hueso")
		a.add_child(s)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			n.global_position = de.lerp(en, f) + Vector3.UP * (1.1 + 0.12 * de.distance_to(en)) * 4.0 * f * (1.0 - f) * 0.8
			s.rotation = Vector3(0.4, f * 5.0, f * 15.0)
			s.scale = Vector3.ONE * 0.85 * minf(1.0, f * 8.0)
		Luz.soltar_en(a, Vector3.ZERO, {"tex": "destello", "tapa": 0.25, "n": 16, "vida": 0.45, "dura": va, "color": POLEN, "tam": [0.06, 0.15], "r": 0.06, "vel": [0.1, 0.5]})
		_tras(ctx, va, func() -> void:
			terrones(e, en, 7, 3.4, 0.16)
			if is_instance_valid(o):
				_sombrilla(e, o, en, fr)))


static func _sombrilla(e: Node, o: Node3D, en: Vector3, fr: Vector3) -> void:
	var dur := 2.6
	var alto: float = RG._coronilla(o) + 0.42
	var a := RG.anima(e, en, dur)
	var pl := pieza("Paraflor")
	a.add_child(pl)
	pl.rotation.y = atan2(fr.x, fr.z)
	var k0 := alto / 2.12
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		if is_instance_valid(o):                                                  # si el amigo camina, la flor se va con él
			n.global_position = n.global_position.lerp(o.global_position, 0.0 if n.global_position.distance_to(o.global_position) < 0.9 else 0.2)
		var sube: float = RG._brota(t, dur, 0.36, 0.30)
		var abre: float = RG._brota(t - 0.16, dur - 0.16, 0.40, 0.42)
		pl.scale = Vector3(lerpf(0.18, 1.0, minf(1.0, abre)) * minf(1.0, sube * 3.0) + 0.12 * maxf(0.0, abre - 1.0), sube, lerpf(0.18, 1.0, minf(1.0, abre)) * minf(1.0, sube * 3.0)) * k0
		pl.position = fr * 0.44 * k0
		pl.rotation.z = 0.035 * sin(t * 3.0)
	var arriba := Vector3.UP * (alto - 0.10)
	e.get_tree().create_timer(0.42).timeout.connect(func() -> void:
		if not is_instance_valid(o) or not is_instance_valid(e):
			return
		var p := o.global_position
		Luz.destello(e, p + arriba, 1.6, 0.4, Color(1.0, 0.84, 0.50, 0.9), "suave")
		Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 1.5, 0.6, MIEL)
		Luz.soltar(o, p + arriba, {"tex": "destello", "tapa": 0.25, "n": 34, "vida": 1.0, "dura": 1.1, "color": POLEN, "tam": [0.08, 0.20], "r": 0.42, "dir": Vector3.DOWN, "abre": 12.0, "vel": [1.1, 1.9]})
		muchas(o, p, "GotaV", 12, 1.5, func(i: int, t: float) -> Transform3D:
			var u := fposmod(t * 1.3 + i * 0.381, 1.0)
			var g := i * 2.39996
			return Transform3D(Basis.from_scale(Vector3(0.8, 1.7, 0.8) * maxf(0.001, 0.12 * smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.90, 1.0, u)) * (1.0 - smoothstep(1.2, 1.5, t)))), Vector3(cos(g), 0, sin(g)) * 0.52 * sqrt((i + 0.5) / 12.0) + arriba * (1.0 - u)))
		petalos(e, p + arriba, 9, 0.9, 0.2, 1.8))
	e.get_tree().create_timer(dur - 0.40).timeout.connect(func() -> void:
		if is_instance_valid(e) and is_instance_valid(a):
			petalos(e, a.global_position + arriba, 12, 1.1, 0.5, 1.5))


## Ocho huesos enterrados en ronda. Con la campana despiertan uno por uno, y cada segundo todas las flores se inclinan al medio y sueltan polen.
func circulo_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 6)) + 0.3
	var r := float(ctx["mec"].get("radio", 4))
	var f0 := Leon._frente(q)
	var g0 := atan2(f0.x, f0.z)
	var a := RG.anima(e, p, dur)
	var L := []
	for i in 12:
		var g := g0 + PI + TAU * i / 12.0
		var d := Vector3(sin(g), 0, cos(g))
		var giro := Node3D.new()
		a.add_child(giro)
		var fl := pieza("Mata%d" % (i % 4))
		giro.add_child(fl)
		giro.position = _suelo(ctx, p + d * (r - 0.32)) - p
		giro.rotation.y = atan2(-d.x, -d.z)
		L.append([giro, fl, 0.05 + 0.045 * i])
	var latidos := [0]
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := fmod(t, 1.0)
		var vivo := 1.0 if t > 0.9 and t < dur - 0.4 else 0.0
		for i in L.size():
			var c: Array = L[i]
			var s: float = t - float(c[2])
			var k: float = RG._brota(s, dur - float(c[2]), 0.34, 0.35)
			var fl: Node3D = c[1]
			fl.scale = Vector3(minf(k, 1.0), k, minf(k, 1.0)) * (1.42 + 0.14 * sin(i * 2.4))
			fl.rotation.x = 0.50 * vivo * sin(PI * minf(1.0, u * 2.2)) + 0.05 * sin(t * 2.0 + i)
			fl.rotation.z = 0.06 * sin(t * 1.6 + i * 1.3)
		if int(t) > latidos[0]:
			latidos[0] = int(t)
			if t < dur - 0.4:
				Luz.onda(e, p + Vector3.UP * 0.07, r, 0.6, 0.75, Color(MIEL, 0.60))
				polen(e as Node3D, p + Vector3.UP * 0.1, r * 0.7, 14)
				llueven(e, p, r * 0.8, 1.5, 6, 1.0)
	for c in L:
		var de: Vector3 = p + (c[0] as Node3D).position
		_tras(ctx, float(c[2]) + 0.03, func() -> void:
			terrones(e, de, 3, 2.7, 0.12)
			Luz.destello(e, de + Vector3.UP * 0.7, 0.8, 0.35, Color(1.0, 0.82, 0.60, 0.8)))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(1.0, 0.70, 0.62, 0.55), "anillo", 0.18)
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 0.98, dur, Color(0.70, 0.95, 0.42, 0.16))
	var B := []                                                               # la orilla: una cadena de margaritas
	for i in 40:
		var g := TAU * i / 40.0
		B.append([_suelo(ctx, p + Vector3(sin(g), 0, cos(g)) * (r - 0.05)) - p, 0.15 + 0.014 * i, 0.17 + 0.05 * (i % 3)])
	florecen(e, p, B, dur, ["Florcita1", "Florcita0", "Florcita1"])
	florecen(e, p, _en_rueda(ctx, p, r * 0.78, 12, 0.9, 0.15, [0.16, 0.26]), dur)


## Abre los brazos, y de todo lo que enterró se levanta una cachorra enorme de pétalos. Está contenta. Se sacude, y la primavera les cae encima a todos.
func gran_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := Leon._porte(q)
	var fr: Vector3 = Leon._frente(q)
	_tras(ctx, 0.20, func() -> void:
		var m := RG.luz_de(Color(1.0, 0.66, 0.74), Color(1.0, 0.90, 0.62))
		m.set_shader_parameter("pinta", 0.12)
		m.set_shader_parameter("cuerpo", 0.93)
		m.set_shader_parameter("realce", 1.12)
		var dur := 3.1
		var c: Vector3 = q.global_position + (Vector3.UP * 2.05 - fr * 1.05) * k0
		var a := RG.anima(e, c, dur)
		var gi := Node3D.new()
		a.add_child(gi)
		gi.rotation.y = atan2(fr.x, fr.z)
		var cu := pieza("Cachorra", m)
		gi.add_child(cu)
		var cab := pieza("CachorraCab", m)
		cab.position = Vector3(0.0, 1.0, 0.06)
		cu.add_child(cab)
		var co := pieza("CachorraCola", m)
		co.position = Vector3(0.0, 0.35, -0.42)
		cu.add_child(co)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var sale := 1.0 - pow(1.0 - minf(1.0, t / 0.50), 3.0)
			var bota := 0.16 * sin(minf(PI, maxf(0.0, t - 0.34) * 9.0))
			gi.scale = Vector3(1.0 - 0.5 * bota, 1.0 + bota, 1.0 - 0.5 * bota) * (0.25 + 1.45 * sale) * k0
			n.global_position = c + Vector3.UP * (-1.6 * (1.0 - sale) + 0.18 * sin(t * 1.6)) * k0
			var sac := smoothstep(0.95, 1.08, t) * (1.0 - smoothstep(1.85, 2.05, t))      # se sacude: primero la cabeza, después el resto
			var w := (t - 0.95) * TAU * 5.2
			cab.rotation = Vector3(-0.30 * smoothstep(0.35, 0.7, t) * (1.0 - sac) + 0.25 * sac + 0.10 * sin(t * 5.0) * (1.0 - sac), 0.16 * sin(t * 2.2) * (1.0 - sac), 0.62 * sac * sin(w))
			cu.rotation = Vector3(0.0, 0.16 * sac * sin(w - 1.1), 0.20 * sac * sin(w - 0.9))
			co.rotation = Vector3(0.0, 0.0, 0.75 * sin(t * (15.0 + 14.0 * sac)))
			m.set_shader_parameter("alfa", minf(1.0, t * 5.0))
			m.set_shader_parameter("abre", smoothstep(dur - 0.80, dur, t))
		# los pétalos que suben a armarla
		for c2 in 3:
			sueltos(e as Node3D, q.global_position, ["Petalo", "PetaloC", "PetaloS"][c2], 14, 1.1, func(i: int, t: float, z: float) -> Array:
				var u := clampf((t - 0.022 * i) / 0.62, 0.0, 1.0)
				var g := TAU * i / 14.0 + c2 * 0.7 + 5.0 * u
				return [Vector3(cos(g), 0, sin(g)) * lerpf(2.4, 0.5, u) * k0 + Vector3.UP * (0.1 + 3.1 * u * u) * k0 - fr * 1.05 * u * k0, 0.30 * sin(PI * minf(1.0, u * 1.05)) * (0.8 + 0.5 * z)])
		for k in 4:                                                               # y los que tira al sacudirse
			_tras(ctx, 1.02 + 0.22 * k, func() -> void:
				var alto := c + Vector3.UP * 1.9 * k0
				petalos(e, alto, 26, 4.4, 1.0, 2.4, ["Petalo", "PetaloC", "PetaloS"], 0.30)
				Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, 6.4, 0.95, Color(ROSA if k % 2 == 0 else MIEL, 0.65))
				Luz.soltar(e, alto, {"tex": "destello", "tapa": 0.25, "n": 22, "vida": 1.1, "color": POLEN, "tam": [0.10, 0.26], "forma": "anillo", "r": 0.8 * k0, "afuera": true, "alza": 0.5, "vel": [2.0, 5.0], "freno": 1.5, "grav": Vector3(0, -1.6, 0)}))
		_tras(ctx, 1.0, func() -> void:
			llueven(e, q.global_position, 6.0, 4.6, 54, 2.8, ["Petalo", "PetaloC", "PetaloS"], 0.24)
			florecen(e, q.global_position, _en_rueda(ctx, q.global_position, 6.0, 42, 0.3, 0.12, [0.22, 0.42]), 3.4))
		if Leon._calidad(q) < 2:
			Luz.relampago(e, c + Vector3.UP * k0, Color(1.0, 0.68, 0.62), 2.4, 8.0, 2.0)
		for g in ["aliado_combate", "jugador"]:
			for o in q.get_tree().get_nodes_in_group(g):
				if o != q and o is Node3D and o.get("ko") == true and (o as Node3D).global_position.distance_to(q.global_position) < 8.0:
					var po: Vector3 = (o as Node3D).global_position
					_tras(ctx, 0.35, func() -> void:
						Luz.columna(e, po, 0.75, 7.0, 1.3, Color(1.0, 0.62, 0.66), Color(1.0, 0.95, 0.75))
						Luz.onda(e, po + Vector3.UP * 0.07, 0.3, 2.0, 0.8, ROSA)
						petalos(e, po + Vector3.UP * 0.2, 16, 1.0, 2.2, 1.8)
						polen(e as Node3D, po + Vector3.UP * 0.1, 0.7, 20, 0.7)))


# ------------------------------------------------------------------ río

## Mete el gancho en el agua y saca un salmón de un tirón: le llega al otro en un solo salto.
func espiritu_del_rio(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var de := _gancho(ctx["quien"])
	var h: Vector3 = ctx["punto"] + Vector3.UP * 0.85
	var va := maxf(0.10, (ctx["desde"] as Vector3).distance_to(ctx["punto"]) / Lanzador.VEL_PROYECTIL)
	salmon(e, de, h, va, 1.0, 0.75)
	gotas(e, de, 9, 3.4, 0.15, (h - de).normalized() * 0.7, 0.8)
	petalos(e, de, 4, 0.6, 0.6, 0.9)
	Luz.destello(e, de, 1.0, 0.25, Color(0.78, 1.0, 1.0, 0.9))
	_tras(ctx, va, func() -> void:
		chapuzon(e, h - Vector3.UP * 0.1, 1.15, ctx["punto"].y, 14, (h - de).normalized() * 0.35)
		Luz.aro(e, h, (h - de).normalized(), 0.2, 1.35, 0.38, Color(0.80, 1.0, 1.0, 0.95))
		Luz.aro(e, h, (h - de).normalized(), 0.1, 0.8, 0.46, Color(ROSA, 0.85))
		Luz.onda(e, (ctx["punto"] as Vector3) + Vector3.UP * 0.06, 0.2, 1.7, 0.45, Color(RIO, 0.9))
		salmon(e, h, h + (h - de).normalized() * 0.7 + Vector3.DOWN * 1.1, 0.34, 0.85, 0.5))     # rebota y se vuelve al agua


## La lluvia sale de una regadera, y la regadera la cargan dos abejorros. Donde riega, brota.
func lluvia_sanadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 5))
	var r := float(ctx["mec"].get("radio", 3))
	var alto := 3.7
	var fr := Leon._frente(q)
	var a := RG.anima(e, p, dur + 0.5)
	var gi := Node3D.new()
	a.add_child(gi)
	var re := pieza("Regadera")
	gi.add_child(re)
	var B := []
	for sg: float in [1.0, -1.0]:
		var b := abejorro()
		b.scale = Vector3.ONE * 1.9
		gi.add_child(b)
		B.append(b)
	var va := func(t: float) -> float: return atan2(-fr.x, -fr.z) + 0.6 + t * 1.15      # da la vuelta regando, siempre hacia el medio
	var flor := [Vector3.ZERO]
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * (dur + 0.5)
		var llega := 1.0 - pow(1.0 - minf(1.0, t / 0.45), 3.0)
		var se_va := smoothstep(dur - 0.05, dur + 0.5, t)
		var g: float = va.call(t)
		var d := Vector3(sin(g), 0, cos(g))
		var inc := 0.62 * smoothstep(0.30, 0.55, t) * (1.0 - smoothstep(dur - 0.35, dur - 0.1, t))
		gi.position = -d * r * 0.42 + Vector3.UP * (alto + 2.2 * (1.0 - llega) + 2.6 * se_va + 0.08 * sin(t * 3.1))
		gi.rotation = Vector3(0.0, g, 0.05 * sin(t * 2.3))
		gi.scale = Vector3.ONE * maxf(0.001, minf(1.0, t * 6.0) * (1.0 - se_va)) * 1.25
		re.rotation.x = inc + 0.05 * sin(t * 4.0)
		for k in 2:
			var b: Node3D = B[k]
			b.position = re.basis * Vector3(0.0, 0.62, (1.0 - 2.0 * k) * 0.36) + Vector3((1.0 - 2.0 * k) * 0.11, 0.10 + 0.05 * sin(t * 9.0 + k * 2.6), 0.04 * cos(t * 7.0 + k))      # uno adelante y otro atrás: lado a lado, de costado parecía uno
			b.rotation = Vector3(-0.12, (1.0 - 2.0 * k) * 0.35, 0.10 * sin(t * 6.0 + k))
			_aletea(b, t + k * 0.03)
		flor[0] = gi.position + gi.basis * (re.basis * Vector3(0.0, 0.34, 1.07))
	var L := []
	for i in 48:
		var g := i * 2.39996
		L.append([Vector3(cos(g), 0, sin(g)) * r * 0.95 * sqrt((i + 0.5) / 48.0), randf()])
	var sale := []
	sale.resize(48)
	sale.fill(null)
	var ult := []
	ult.resize(48)
	ult.fill(9.0)
	muchas(e, p, "Gota", 48, dur + 0.3, func(i: int, t: float) -> Transform3D:      # cada gota sale de la flor de la regadera y cae en su lugar
		var u := fposmod(t * 1.55 + float(L[i][1]), 1.0)
		if u < float(ult[i]) or sale[i] == null:
			sale[i] = flor[0]
		ult[i] = u
		if t < 0.45 or t > dur - 0.10:
			return _nada()
		var de: Vector3 = sale[i]
		var a_: Vector3 = L[i][0]
		var x := Vector3(lerpf(de.x, a_.x, u), de.y * (1.0 - u * u), lerpf(de.z, a_.z, u))
		var v := Vector3(a_.x - de.x, -2.0 * de.y * u - 0.3, a_.z - de.z)
		return Transform3D(RG._cola_atras(v) * Basis.from_scale(Vector3(0.8, 1.7, 0.8) * 0.115 * smoothstep(0.0, 0.10, u)), x))
	Luz.soltar(e, p + Vector3.UP * 0.06, {"tex": "salpica2", "tapa": 1.0, "n": 34, "vida": 0.32, "dura": dur - 0.5, "color": Luz.AGUA, "tam": [0.16, 0.30], "curva": "crece", "forma": "anillo", "r": r * 0.92, "hueco": 0.02, "dir": Vector3.UP, "vel": [0.1, 0.5], "rueda": false})
	Luz.mancha(e, p + Vector3.UP * 0.03, r, dur + 0.6, Color(0.14, 0.30, 0.30, 0.40))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(RIO, 0.50), "anillo", 0.1)
	var B2 := _en_rueda(ctx, p, r * 0.94, 27, 0.0, 0.0, [0.20, 0.36])
	for i in B2.size():
		B2[i][1] = 0.8 + (dur - 2.0) * fposmod(i * 0.381, 1.0)
	florecen(e, p, B2, dur + 0.5)
	for i in 6:
		var g := TAU * i / 6.0 + 0.3
		var s := _suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * (0.45 + 0.30 * (i % 2))) - p
		muchas(e, p, "Mata%d" % (i % 4), 1, dur + 0.5, func(_i: int, t: float) -> Transform3D:
			var k: float = RG._brota(t - 1.0 - 0.45 * i, dur - 0.5 - 0.45 * i, 0.55, 0.45)
			return Transform3D(Basis(Vector3.UP, i * 1.7) * Basis(Vector3.RIGHT, 0.08 * sin(t * 2.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), s))
	for g in ["aliado_combate", "jugador"]:
		for o in q.get_tree().get_nodes_in_group(g):
			if o is Node3D and is_instance_valid(o) and o.get("ko") != true and (o as Node3D).global_position.distance_to(p) < r + 0.6:
				var v := muchas(o, (o as Node3D).global_position, "GotaV", 9, dur, func(i: int, t: float) -> Transform3D:      # a los suyos les cae de miel
					var u := fposmod(t * 1.5 + i * 0.373, 1.0)
					var c: float = i * 2.39996
					return Transform3D(Basis.from_scale(Vector3(0.8, 1.7, 0.8) * maxf(0.001, 0.12 * smoothstep(0.4, 0.8, t) * smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.92, 1.0, u)))), Vector3(cos(c), 0, sin(c)) * 0.55 * sqrt((i + 0.5) / 9.0) + Vector3.UP * lerpf(3.2, 0.3, u)))
				v.position = Vector3.ZERO
				polen(o, (o as Node3D).global_position + Vector3.UP * 0.1, 0.55, 10, dur - 0.8)


## Saca el agua de la cocina: cinco olas con los pétalos que trajo el río, y tres salmones que las van saltando.
func ola(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 4))
	var o: Vector3 = q.global_position
	var dur := 0.74
	for k in 5:
		var ang := (k - 2) * 0.33
		var x := d.rotated(Vector3.UP, ang)
		var a := RG.anima(e, o + x * 0.8, dur)
		var w := pieza("Ola")
		a.add_child(w)
		w.rotation.y = atan2(x.x, x.z)
		var fuerza := 1.0 - 0.10 * absf(k - 2)
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var va := 1.0 - pow(1.0 - minf(1.0, f / 0.72), 1.7)
			var p := o + x * lerpf(0.70, largo + 0.10, va)
			n.global_position = Vector3(p.x, ctx["lanzador"]._suelo(p, o.y) - 0.05, p.z)
			var s := smoothstep(0.0, 0.20, f) * (1.0 - smoothstep(0.74, 1.0, f))
			w.scale = Vector3(lerpf(0.70, 1.55, va), maxf(0.02, 1.22 * s * fuerza * (1.0 + 0.06 * sin(f * 30.0 + k))), lerpf(0.8, 1.2, va) * (1.0 + 0.5 * smoothstep(0.74, 1.0, f)))
		Luz.soltar_en(a, Vector3(0, 0.65, 0) + x * 0.30, {"tex": "humo", "tapa": 0.9, "n": 16, "vida": 0.45, "dura": dur * 0.7, "color": ROCIO, "tam": [0.28, 0.55], "curva": "crece", "forma": "caja", "caja": Vector3(0.45, 0.10, 0.45), "dir": x + Vector3.UP * 0.6, "abre": 30.0, "vel": [0.8, 2.0], "grav": Vector3(0, -3.0, 0)})
		_tras(ctx, dur * 0.70, func() -> void:
			var p := o + x * (largo + 0.1)
			chapuzon(e, Vector3(p.x, ctx["lanzador"]._suelo(p, o.y) + 0.3, p.z), 0.85, ctx["lanzador"]._suelo(p, o.y), 7, x * 0.6))
	for k in 3:
		var x := d.rotated(Vector3.UP, (k - 1) * 0.42)
		_tras(ctx, 0.05 + 0.07 * (k % 2), func() -> void: salmon(e, o + x * 1.0 + Vector3.UP * 0.35, o + x * (largo + 0.3) + Vector3.UP * 0.30, dur * 0.66, 0.72, 0.95 + 0.25 * (k % 2)))
	Luz.franja(e, o + d * 0.6 + Vector3.UP * 0.04, o + d * largo + Vector3.UP * 0.04, 1.6, 0.8, Color(RIO, 0.5))


## La manguera con demasiada presión: el chorro va para allá, y el salmón, que es salmón, sube a contracorriente hasta que el agua le gana.
func torrente(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var largo := float(ctx["mec"].get("alcance", 8))
	var dur := 0.80
	var de := _gancho(q)
	var alto := 0.85
	var hasta: Vector3 = q.global_position + d * largo + Vector3.UP * alto
	var a := RG.anima(e, de, dur)
	var haz := Luz.Haz.new(Color(0.20, 0.66, 0.82), Color(0.84, 1.0, 1.0))
	a.add_child(haz)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var de2 := _gancho(q) if is_instance_valid(q) else de
		var va := minf(1.0, f / 0.22)
		haz.apuntar(de2.lerp(hasta, smoothstep(0.82, 1.0, f)), de2.lerp(hasta, va), 0.42 * (1.0 + 0.14 * sin(f * 52.0)) * (1.0 - smoothstep(0.82, 1.0, f)) + 0.02, 0.92 * (1.0 - smoothstep(0.88, 1.0, f)))
	var x := d.cross(Vector3.UP).normalized()
	var corre := func(i: int, t: float, fase: float, ancho: float, tam: float, cada: float) -> Array:      # lo que va en espiral alrededor del chorro
		var u := t / 0.17 - i * cada
		if u < 0.0 or (u > 1.0 and t > dur - 0.12):
			return [Vector3.ZERO, 0.001]
		u = fposmod(u, 1.0)
		var g := i * 1.9 + t * 14.0 + fase
		return [(hasta - de) * u + (x * cos(g) + Vector3.UP * sin(g)) * (ancho + 0.18 * u + 0.05 * sin(i * 2.3)), tam * (1.0 - smoothstep(dur - 0.1, dur + 0.1, t))]
	muchas(e, de, "Gota", 40, dur + 0.12, func(i: int, t: float) -> Transform3D:
		var w: Array = corre.call(i, t, 0.0, 0.20, 0.17 + 0.07 * sin(i * 1.7), 0.075)
		return Transform3D(RG._cola_atras(d) * Basis.from_scale(Vector3(0.9, 1.8, 0.9) * maxf(0.001, float(w[1]))), w[0]))
	for c in 2:
		sueltos(e as Node3D, de, PETALO[c * 2], 12, dur + 0.12, func(i: int, t: float, z: float) -> Array: return corre.call(i, t, 1.0 + c * PI, 0.30, 0.18 + 0.08 * z, 0.21))
	_tras(ctx, 0.12, func() -> void: salmon(e, de + Vector3.UP * 0.12, hasta + Vector3.UP * 0.12, dur - 0.10, 1.05, 0.0, func(f: float) -> float: return 0.72 - 0.22 * smoothstep(0.0, 0.62, f) + 0.50 * smoothstep(0.66, 1.0, f)))
	Luz.soltar(e, de, {"tex": "humo", "tapa": 0.9, "n": 40, "vida": 0.40, "dura": dur - 0.15, "color": ROCIO, "tam": [0.30, 0.62], "curva": "crece", "r": 0.16, "dir": d, "abre": 9.0, "vel": [9.0, 17.0]})
	for k in 5:
		_tras(ctx, 0.05 + 0.030 * k, func() -> void:
			var p := q.global_position + d * (1.6 + 1.5 * k)
			p.y = ctx["lanzador"]._suelo(p, q.global_position.y)
			Luz.aro(e, p + Vector3.UP * alto, d, 0.25, 0.95, 0.35, Color(ROSA if k % 2 else RIO, 0.85))
			Luz.mancha(e, p + Vector3.UP * 0.03, 0.85, 1.6, Color(0.14, 0.32, 0.38, 0.40))
			gotas(e, p + Vector3.UP * alto, 5, 2.8, 0.15))
	_tras(ctx, 0.20, func() -> void: chapuzon(e, hasta, 1.3, q.global_position.y, 13, -d * 0.2))


## Tormenta de primavera: un remolino de pétalos y agua que crece hasta el cielo, con los salmones dando la vuelta adentro. Y cuando ella la suelta, se cae todo.
func tormenta_del_espiritu(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.35, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	var dur := ti + 0.45
	var R := func(y: float) -> float: return 0.35 + 0.30 * y + 0.055 * y * y      # el embudo: angosto abajo, ancho arriba
	var lugar := func(i: int, n: int, t: float, fase: float) -> Array:
		var sube := smoothstep(0.0, ti * 0.9, t)
		var cae := smoothstep(ti, ti + 0.40, t)
		var h := fposmod(i * 0.618 + t * 0.55, 1.0) * lerpf(1.2, 5.2, sube)
		var g := TAU * i / n * 3.0 + fase + (5.0 + 2.0 * (1.0 - h / 6.0)) * t + 4.0 * t * t
		var rr: float = minf(r * 1.15, R.call(h)) + 1.9 * cae
		return [Vector3(cos(g) * rr, maxf(0.06, h * (1.0 - cae * cae) + 0.1), sin(g) * rr), smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(0.75, 1.0, cae)), g]
	for c in 3:
		sueltos(e as Node3D, p, ["Petalo", "PetaloC", "Hoja"][c], [34, 24, 12][c], dur, func(i: int, t: float, z: float) -> Array:
			var w: Array = lugar.call(i, [34, 24, 12][c], t, c * 1.3)
			return [w[0], float(w[1]) * (0.22 + 0.14 * z)])
	muchas(e, p, "Gota", 40, dur, func(i: int, t: float) -> Transform3D:
		var w: Array = lugar.call(i, 40, t, 0.7)
		var g: float = w[2]
		return Transform3D(RG._cola_atras(Vector3(-sin(g), 0.25, cos(g))) * Basis.from_scale(Vector3(0.9, 1.6, 0.9) * maxf(0.001, 0.19 * float(w[1]))), w[0]))
	var a := RG.anima(e, p, dur)
	var S := []
	for i in 3:
		var pez := pieza("Salmon")
		var cola := pieza("SalmonCola")
		cola.position = Vector3(0, 0.01, -0.55)
		pez.add_child(cola)
		a.add_child(pez)
		S.append([pez, cola])
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var sube := smoothstep(0.0, ti * 0.9, t)
		var cae := smoothstep(ti - 0.05, ti + 0.30, t)
		for i in 3:
			var h := (0.7 + 1.35 * i) * sube
			var g := TAU * i / 3.0 + 4.6 * t + 4.4 * t * t
			var rr: float = float(R.call(h)) + 0.25
			var pez: Node3D = S[i][0]
			pez.position = Vector3(cos(g) * rr, 0.35 + h * (1.0 - cae * cae), sin(g) * rr)
			pez.basis = Basis.looking_at(-Vector3(-sin(g), 0.30 * (1.0 - cae) - 1.4 * cae, cos(g)).normalized(), Vector3.UP) * Basis(Vector3.UP, 0.25 * sin(t * 25.0 + i))
			pez.scale = Vector3.ONE * maxf(0.001, 1.25 * smoothstep(0.02, 0.25, t) * (1.0 - smoothstep(ti + 0.22, ti + 0.40, t)))
			(S[i][1] as Node3D).rotation.y = 0.8 * sin(t * 25.0 - 1.2 + i)
	Luz.marca(e, p + Vector3.UP * 0.05, r, ti + 0.05, Color(1.0, 0.64, 0.78, 0.75), "anillo", 2.5)
	Luz.soltar(e, p + Vector3.UP * 0.4, {"tex": "humo", "tapa": 0.9, "n": 44, "vida": 0.6, "dura": ti, "color": ROCIO, "tam": [0.4, 0.8], "curva": "crece", "forma": "anillo", "r": r * 0.55, "dir": Vector3.UP, "abre": 20.0, "vel": [1.5, 4.2]})
	_tras(ctx, ti, func() -> void:
		chapuzon(e, p + Vector3.UP * 0.3, 2.3, p.y, 26)
		gotas(e, p + Vector3.UP * 0.4, 22, 6.2, 0.28, Vector3.ZERO, 1.3, 1.1)
		gotas(e, p + Vector3.UP * 0.4, 10, 5.2, 0.24, Vector3.ZERO, 1.5, 1.1, true)
		petalos(e, p + Vector3.UP * 0.5, 40, r * 1.15, 2.2, 2.2, ["Petalo", "PetaloC", "Petalo", "Hoja"], 0.28)
		for k in 3:
			_tras(ctx, 0.07 * k, func() -> void: Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * k), 0.5, r + 1.3 - 0.5 * k, 0.6, Color(ROSA if k == 1 else RIO, 0.95)))
		Luz.destello(e, p + Vector3.UP * 0.9, 3.4, 0.30, Color(0.90, 1.0, 1.0, 0.9))
		florecen(e, p, _en_rueda(ctx, p, r, 24, 0.12, 0.07, [0.20, 0.36]), 2.4)
		if Leon._calidad(ctx["quien"]) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.0, Color(0.70, 0.95, 1.0), 2.4, 7.0, 0.4))


# ------------------------------------------------------------------ bosque

## Algo cava por debajo de la tierra hasta el otro (ella sabe de eso), y ahí le suben las enredaderas de copihue, enroscándose.
func raices_atrapantes(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := maxf(0.12, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 2.5))
	var o: Vector3 = q.global_position + (ctx["dir"] as Vector3) * 0.8
	var n := maxi(3, int(o.distance_to(p) / 0.40))
	var M := []
	for i in n:
		var u := float(i) / n
		M.append([_suelo(ctx, o.lerp(p, u) + Vector3(randf() - 0.5, 0, randf() - 0.5) * 0.20) - o, ti * 0.95 * u, randf_range(0.75, 1.15)])
		if i % 2 == 0:
			_tras(ctx, ti * 0.95 * u, func() -> void: terrones(e, o + (M[i][0] as Vector3), 3, 2.3, 0.16, Vector3.ZERO, 0.7))
	muchas(e, o, "Monton", n, ti + 1.0, func(i: int, t: float) -> Transform3D:
		var k: float = RG._brota(t - float(M[i][1]), ti + 1.0 - float(M[i][1]), 0.12, 0.5) * float(M[i][2])
		return Transform3D(Basis(Vector3.UP, i * 1.3) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), M[i][0]))
	_tras(ctx, ti, func() -> void:
		var dur := 2.35
		var L := []
		for i in 7:
			var g := i * 2.39996 + 0.5
			L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * 0.88 * sqrt((i + 0.6) / 7.0)) - p, Vector3(0.42, 0.62, 0.42) * randf_range(0.8, 1.25), 0.02 * i, randf() * TAU, i % 3])
		for en in (ctx["lanzador"] as Lanzador).en_circulo(p, r, q):               # al que estaba ahí lo abrazan las tres
			var h := Leon._pecho_de(en, 1.0).y - (en as Node3D).global_position.y
			for k in 3:
				L.append([(en as Node3D).global_position - p, Vector3(clampf(h * 0.52, 0.62, 2.0), clampf(h * 0.62, 0.7, 2.4), clampf(h * 0.52, 0.62, 2.0)), 0.03 * k, 0.6 * k, k])
		for c in 3:
			var suyas := L.filter(func(w: Array) -> bool: return int(w[4]) == c)
			if suyas.is_empty():
				continue
			muchas(e, p, "Vina%d" % c, suyas.size(), dur, func(i: int, t: float) -> Transform3D:
				var w: Array = suyas[i]
				var s := t - float(w[2])
				var k: float = RG._brota(s, dur - float(w[2]), 0.24, 0.40)
				var ap := 1.0 + 0.35 * (1.0 - smoothstep(0.0, 0.30, s)) - 0.05 * sin(t * 8.0 + i) * exp(-t * 0.9)      # llega ancha y aprieta
				return Transform3D(Basis(Vector3.UP, float(w[3]) + 2.6 * (1.0 - pow(1.0 - clampf(s / 0.35, 0.0, 1.0), 3.0))) * Basis.from_scale((w[1] as Vector3) * Vector3(ap * minf(1.0, k * 1.5), k, ap * minf(1.0, k * 1.5))), w[0]))
		terrones(e, p, 18, 4.6, 0.22)
		Leon.grietas(e, p, r * 0.95, 8, Color(1.0, 0.72, 0.52, 1.0), 1.6)
		petalos(e, p + Vector3.UP * 0.3, 14, r * 0.8, 1.2, 1.7, ["Petalo", "Hoja"])
		florecen(e, p, _en_rueda(ctx, p, r * 0.95, 14, 0.10, 0.06, [0.16, 0.28]), dur)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r + 0.3, 0.45, HOJA))


## Las hojas de nalca brotan a su alrededor, se cierran como un capullo, y cuando se abre la acompañan dando la vuelta.
func piel_de_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var o: Node3D = ctx["aliado"] if ctx.get("aliado") != null else q
	var k0: float = Leon._porte(o) if o.get("vivo") != null and is_instance_valid(o.vivo) else 1.0
	var a := muchas(o, o.global_position, "Nalca", 8, dur, func(i: int, t: float) -> Transform3D:
		var s := t - 0.10 - 0.015 * i
		var nace := clampf(s / 0.20, 0.0, 1.0)
		var cierra := smoothstep(0.10, 0.34, s) * (1.0 - smoothstep(0.62, 0.86, s))      # el capullo
		var orbita := smoothstep(0.62, 1.05, s)
		var va := smoothstep(dur - 0.45, dur, t)
		var fila := i % 2
		var g := TAU * i / 8.0 + 0.9 * orbita * (t - 0.8) * (1.0 if fila == 0 else 0.86)
		var rr := lerpf(lerpf(1.05, 0.50, cierra), 0.84, orbita) + 0.9 * va
		var y := lerpf(-0.10, 0.34 + 0.36 * fila, orbita) + 0.05 * sin(t * 1.9 + i) * orbita - 0.5 * va * va
		var inc := lerpf(lerpf(0.55, -0.26, cierra), 0.16 - 0.10 * fila, orbita)      # hacia afuera, hacia adentro y después derecha
		var tam := lerpf(1.62 * (1.0 - pow(1.0 - nace, 3.0)), 0.66, orbita) * (1.0 - va)
		return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, inc) * Basis.from_scale(Vector3.ONE * maxf(0.001, tam * k0)), Vector3(sin(g) * rr, y, cos(g) * rr) * k0))
	a.position = Vector3.ZERO
	for c in 2:
		var h := sueltos(o, o.global_position, ["Hoja", "Petalo"][c], 6, dur, func(i: int, t: float, z: float) -> Array:
			var u := fposmod(t * (0.30 + 0.10 * z) + z * 3.0, 1.0)
			var g := TAU * i / 6.0 - t * 1.2 + c * 0.5
			return [Vector3(cos(g), 0, sin(g)) * 0.98 * k0 + Vector3.UP * (0.1 + 1.8 * u) * k0, 0.19 * sin(PI * u) * smoothstep(0.7, 1.2, t) * (1.0 - smoothstep(dur - 0.6, dur, t))])
		h.position = Vector3.ZERO
	terrones(e, o.global_position, 10, 3.0, 0.16)
	_tras(ctx, 0.74, func() -> void:
		if is_instance_valid(o):
			petalos(e, o.global_position + Vector3.UP * 0.9 * k0, 20, 1.5, 1.2, 1.7, ["Petalo", "Hoja", "PetaloC"])
			Luz.onda(e, o.global_position + Vector3.UP * 0.07, 0.3, 2.0, 0.5, HOJA)
			Luz.destello(e, o.global_position + Vector3.UP * k0, 1.8, 0.35, Color(1.0, 0.88, 0.62, 0.85), "suave"))


## La rosa también pincha, pero el quisco pincha más: salen de a uno, con la flor de sombrero, y tiritan de contentos.
func espinas_del_bosque(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var r := float(ctx["mec"].get("radio", 2))
	var L := []
	for i in 11:
		var g := i * 2.39996 + 0.4
		var d := r * 0.92 * sqrt((i + 0.3) / 11.0)
		L.append([_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * d) - p, 0.05 * d, randf_range(0.80, 1.20) * (1.30 - 0.20 * d), Vector3(cos(g), 0, sin(g)), randf() * TAU])
	for c in 2:
		var suyos := []
		for i in L.size():
			if (1 if i % 3 == 1 else 0) == c:
				suyos.append(L[i])
		muchas(e, p, "Cacto%d" % c, suyos.size(), 1.75, func(i: int, t: float) -> Transform3D:
			var w: Array = suyos[i]
			var s := t - float(w[1])
			var k: float = RG._brota(s, 1.75 - float(w[1]), 0.13, 0.32) * float(w[2])
			var d: Vector3 = w[3]
			var tir := 0.16 * sin(s * 34.0) * exp(-maxf(0.0, s) * 4.5)
			return Transform3D(Basis(Vector3(d.z, 0, -d.x).normalized(), 0.16 + tir) * Basis(Vector3.UP, float(w[4])) * Basis.from_scale(Vector3(minf(1.0, k * 1.5) * 1.05, k * 1.15, minf(1.0, k * 1.5) * 1.05)), w[0]))
	Luz.soltar(e, p + Vector3.UP * 0.35, {"tex": "trazo", "larga": 4.0, "tapa": 0.7, "n": 26, "vida": 0.30, "color": [[0.0, Color(1.0, 0.97, 0.84, 1.0)], [1.0, Color(1.0, 0.90, 0.66, 0.0)]], "tam": [0.05, 0.10], "forma": "anillo", "r": r * 0.45, "afuera": true, "alza": 0.7, "vel": [4.0, 8.0], "freno": 6.0})      # las espinas que saltan
	terrones(e, p, 14, 4.2, 0.18)
	petalos(e, p + Vector3.UP * 0.6, 14, r * 0.8, 1.3, 1.6, ["Petalo", "PetaloS"])
	Luz.onda(e, p + Vector3.UP * 0.06, 0.2, r + 0.25, 0.40, HOJA)


## Se acordó de dónde estaba el más grande de todos: cae del cielo dando vueltas, se acuesta de un golpe, y debajo revienta la flor, que lo levanta. Cae acostado y no
## parado: así se ve que es un hueso desde donde se lo mire.
func furia_del_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var ti := maxf(0.15, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	var c := _suelo(ctx, q.global_position + d * 1.75)
	var dur := ti + 1.55
	var a := RG.anima(e, c, dur)
	var gi := Node3D.new()
	a.add_child(gi)
	gi.rotation.y = atan2(d.x, d.z)
	var medio := Node3D.new()                                  # el centro del hueso: ahí da las vueltas
	gi.add_child(medio)
	var hu := pieza("Huesote")
	medio.add_child(hu)
	hu.position.y = -1.55
	var fl := pieza("Florona")
	gi.add_child(fl)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := clampf((t - ti + 0.30) / 0.30, 0.0, 1.0)
		var s := maxf(0.0, t - ti)
		var se_va := smoothstep(1.12, 1.52, s)
		var bote := 0.42 * exp(-s * 3.2) * absf(sin(s * 9.0))
		medio.visible = t > ti - 0.30
		medio.position = Vector3(0, 7.5 * (1.0 - u * u) + 0.42 + 0.60 * smoothstep(0.02, 0.30, s) + bote, 0)
		medio.rotation = Vector3(0.0, -0.80 + 0.25 * smoothstep(0.0, 1.5, s),      # atravesado: se ve entero desde atrás de ella y desde el costado
				0.0) + Vector3(0.0, 0.0, PI * 0.5 - 5.2 * (1.0 - u) + 0.15 * smoothstep(0.0, 0.3, s) + 0.16 * exp(-s * 4.0) * sin(s * 18.0))
		var ap := 0.14 * exp(-s * 9.0) if s > 0.0 else 0.0
		medio.scale = Vector3(1.0 + ap, 1.0 - ap, 1.0 + ap) * 1.02 * maxf(0.001, 1.0 - se_va)
		var k: float = RG._brota(t - ti - 0.02, 1.45, 0.34, 0.36)
		fl.scale = Vector3(k, lerpf(2.2, 1.0, smoothstep(0.0, 0.34, s)) * k, k) * 1.32      # nace cerrada y parada, y se abre
		fl.rotation.y = 0.9 * (1.0 - smoothstep(0.0, 0.5, s))
	Luz.marca(e, c + Vector3.UP * 0.05, 1.2, ti, Color(0.12, 0.07, 0.04, 0.75), "suave")
	Luz.marca(e, q.global_position + Vector3.UP * 0.045, r, ti, Color(1.0, 0.62, 0.50, 0.60), "anillo", 0.6)
	_tras(ctx, ti, func() -> void:
		Leon.grietas(e, c, r * 0.9, 10, Color(1.0, 0.78, 0.45, 1.0), 1.8)
		terrones(e, c, 26, 6.4, 0.28)
		Leon.polvo(e, c, r * 0.95, 22, 0.5, 0.8)
		petalos(e, c + Vector3.UP * 0.5, 34, r * 0.98, 2.4, 2.2, ["Petalo", "Petalo", "Hoja", "PetaloC"], 0.28)
		for k in 2:
			_tras(ctx, 0.08 * k, func() -> void: Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.6, r + 0.4, 0.50, Color(ROSA if k == 0 else MIEL, 0.95)))
		Luz.destello(e, c + Vector3.UP * 0.4, 2.8, 0.25, Color(1.0, 0.90, 0.66, 0.95))
		florecen(e, q.global_position, _en_rueda(ctx, q.global_position, r, 20, 0.15, 0.06, [0.18, 0.32]), 1.7)
		if Leon._calidad(q) < 2:
			Luz.relampago(e, c + Vector3.UP * 0.8, Color(1.0, 0.74, 0.50), 2.2, 6.0, 0.3))


## «Perritos», que así se llama la flor. Cinco matas que ladran y muerden: cada segundo, tarascón.
func bosque_vivo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var ti := float(ctx["mec"].get("retraso", 0.6))
	var dur := float(ctx["mec"].get("duracion", 6)) + ti
	var r := float(ctx["mec"].get("radio", 3))
	var fr := Leon._frente(q)
	for i in 5:
		var g := atan2(fr.x, fr.z) + PI * 0.2 + TAU * i / 5.0
		var d := Vector3(sin(g), 0, cos(g))
		var s := _suelo(ctx, p + d * r * 0.66)
		var a := RG.anima(e, s, dur)
		var gi := Node3D.new()
		a.add_child(gi)
		gi.rotation.y = atan2(-d.x, -d.z)
		var ta := pieza("Perrito")
		gi.add_child(ta)
		var cab := Node3D.new()
		gi.add_child(cab)
		cab.add_child(pieza("PerritoC"))
		var ma := pieza("PerritoM")
		ma.position = Vector3(0.0, 0.0, -0.02)
		cab.add_child(ma)
		var suyo := {"golpe": -9.0, "n": 0}
		var tam := 1.45 + 0.16 * sin(i * 2.4)
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var nace := 0.10 + 0.06 * i
			var k: float = RG._brota(t - nace, dur - nace, 0.42, 0.45)
			gi.scale = Vector3.ONE * maxf(0.001, k * tam)
			if t > ti and int(t - ti) + 1 > int(suyo["n"]) and t < dur - 0.4:
				suyo["n"] = int(t - ti) + 1
				suyo["golpe"] = t + 0.03 * (i % 3)
				if (int(suyo["n"]) + i) % 5 == 0:
					Kit.texto(e, s + Vector3.UP * 2.1, "¡GUAU!", Color(1.0, 0.74, 0.86), 34, 0.7)
			var u := (t - float(suyo["golpe"])) / 0.52
			var toma := sin(PI * clampf(u / 0.35, 0.0, 1.0)) if u < 0.35 else 0.0      # se echa para atrás, y se tira
			var muerde := sin(PI * clampf((u - 0.18) / 0.62, 0.0, 1.0))
			var inc := -0.28 * toma + 0.72 * muerde + 0.06 * sin(t * 2.2 + i)
			ta.rotation = Vector3(inc * 0.75, 0.0, 0.07 * sin(t * 1.8 + i * 2.0))
			cab.position = ta.basis * Vector3(0.0, 0.84, 0.0) + Vector3(0.0, -0.05 * muerde, 0.34 * muerde)
			cab.rotation = Vector3(-0.10 + 0.30 * muerde - 0.35 * toma, 0.30 * sin(t * 1.3 + i * 1.7) * (1.0 - muerde), 0.16 * sin(t * 2.1 + i) + 0.5 * maxf(0.0, u - 0.6) * exp(-maxf(0.0, u - 0.6) * 5.0) * sin(u * 50.0) * float(u < 2.0))
			cab.scale = Vector3.ONE * (1.0 + 0.16 * muerde)
			var abre := 0.16 + 0.14 * maxf(0.0, sin(t * 11.0 + i * 2.0)) * (1.0 - muerde)      # jadea
			if u > 0.0 and u < 0.8:
				abre = 0.85 * smoothstep(0.0, 0.28, u) * (1.0 - smoothstep(0.42, 0.50, u))
			ma.rotation.x = abre
		_tras(ctx, 0.12 + 0.06 * i, func() -> void:
			terrones(e, s, 9, 3.6, 0.18)
			petalos(e, s + Vector3.UP * 0.8, 8, 0.9))
	Luz.marca(e, p + Vector3.UP * 0.045, r, dur, Color(1.0, 0.62, 0.74, 0.50), "anillo", 0.12)
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 0.98, dur, Color(0.52, 0.86, 0.34, 0.24))
	Luz.onda(e, p + Vector3.UP * 0.07, 0.4, r + 0.3, 0.8, ROSA)
	florecen(e, p, _en_rueda(ctx, p, r * 0.92, 26, 0.35, 0.10, [0.18, 0.34]), dur)
	for i in 6:
		var g := TAU * i / 6.0 + 0.9
		var s := _suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r * (0.28 + 0.62 * (i % 2))) - p
		muchas(e, p, "Mata%d" % (i % 4), 1, dur, func(_i: int, t: float) -> Transform3D:
			var k: float = RG._brota(t - 0.3 - 0.06 * i, dur - 0.3 - 0.06 * i, 0.45, 0.4) * 0.85
			return Transform3D(Basis(Vector3.UP, i * 1.1) * Basis(Vector3.RIGHT, 0.08 * sin(t * 2.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), s))
	ctx["al_golpe"] = func(o: Node3D) -> void:                                   # al que muerden, le quedan pétalos
		if is_instance_valid(o) and is_instance_valid(e):
			petalos(e, Leon._pecho_de(o), 7, 0.8, 0.7, 1.0)
			Luz.destello(e, Leon._pecho_de(o), 1.1, 0.18, Color(1.0, 0.86, 0.70, 0.9))
			Luz.aro(e, Leon._pecho_de(o), Vector3.UP, 0.12, 0.9, 0.26, Color(ROSA, 0.85))
