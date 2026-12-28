extends Recetas
class_name RecetasPerros
## Cómo se ve cada habilidad activa de los perros, con el mismo Kit y las mismas ayudas que Recetas (gatos).
## Una función por habilidad (nombre = parte del id tras "__"), siguiendo su campo "efecto".

const ROJO_OSC := [Color(0.62, 0.08, 0.08), Color(0.78, 0.12, 0.1), Color(0.5, 0.05, 0.06)]
const MADERA := [Color(0.55, 0.38, 0.2), Color(0.45, 0.3, 0.15), Color(0.65, 0.46, 0.26)]
const HIERRO := [Color(0.48, 0.5, 0.55), Color(0.62, 0.64, 0.7), Color(0.36, 0.38, 0.42)]
const FUEGO_ESCOPETA := [Color(1.0, 0.9, 0.55), Color(1.0, 0.6, 0.2)]
const HUMO_ESCOPETA := [Color(0.75, 0.75, 0.73), Color(0.55, 0.55, 0.54)]
const ORO_C := Color(0.93, 0.75, 0.28)
const AZUL_AGUA := [Color(0.25, 0.55, 0.95), Color(0.45, 0.72, 1.0), Color(0.18, 0.42, 0.85)]
const ESPUMA := [Color(1, 1, 1), Color(0.88, 0.95, 1.0)]

const G_HUELLA := [".X.X.", "X...X", "..X..", ".XXX.", ".XXX."]
const G_FLECHA_ABAJO := ["XXX", "XXX", "XXX", "XXXXX", ".XXX.", "..X.."]
const G_LUNA := ["..XXX", ".XX..", "XX...", "XX...", "XX...", ".XX..", "..XXX"]
const G_CLAC := ["XXX.X....XX...XXX", "X...X...X..X.X...", "X...X...XXXX.X...", "X...X...X..X.X...", "XXX.XXX.X..X..XXX"]


# ------------------------------------------------------------------ piezas propias

static func _hueso(tam := 0.09) -> Node3D:
	var b := Color(0.96, 0.94, 0.88)
	return Kit.vox([[-1, 0, -4, 2, 1, 8, b], [-2, 0, -5, 2, 1, 2, b], [0, 0, -5, 2, 1, 2, b], [-2, 0, 3, 2, 1, 2, b], [0, 0, 3, 2, 1, 2, b]], tam)


## Puñado de perdigones de la escopeta del Beagle (escala grande: el cartucho de Disparo de cacería).
static func _perdigones(escala := 1.0) -> Node3D:
	var cajas := []
	for p in [[0, 0, 0], [-2, 1, -1], [2, -1, -2], [-1, -2, 1], [1, 2, -1], [0, -1, -3], [2, 1, 1]]:
		cajas.append([p[0], p[1], p[2], 1, 1, 1, HIERRO[(p[0] + p[1] + 9) % 3]])
	var v := Kit.vox(cajas, 0.07)
	v.scale = Vector3.ONE * escala
	return v


## Bala gruesa de escopeta (Disparo de cacería): plomo con la base roja del cartucho.
static func _bala(escala := 1.0) -> Node3D:
	var v := Kit.vox([[-1, -1, 0, 3, 3, 4, HIERRO[1]], [0, 0, 4, 1, 1, 1, HIERRO[0]], [-1, -1, -2, 3, 3, 2, Color(0.75, 0.15, 0.12)],
			[-1, -1, -3, 3, 3, 1, ORO_C]], 0.09)
	v.scale = Vector3.ONE * escala
	return v


## Fogonazo y humo en la boca del cañón.
static func _fogonazo(ctx: Dictionary, pos: Vector3, dir: Vector3, grande := 1.0) -> void:
	Kit.destello(_e(ctx), pos + dir * 0.2, Color(1.0, 0.75, 0.3), 0.9 * grande, 0.12)
	Kit.estallido(_e(ctx), pos + dir * 0.25, FUEGO_ESCOPETA, int(8 * grande), 3.0 * grande, 0.12, 0.08, 0.0, 0.1)
	Kit.estallido(_e(ctx), pos + dir * 0.3, HUMO_ESCOPETA, int(7 * grande), 1.2, 0.55, 0.12 * grande, -1.0, 0.4)


## Chorro de cubitos en cono (alientos, salpicaduras).
static func _cono_particulas(escena: Node, desde: Vector3, dir: Vector3, angulo: float, colores: Array, n := 40,
		rapidez := 7.0, vida := 0.5, tam := 0.14) -> void:
	var p := Kit.particulas(escena, desde, 0.0, 0.8)
	for i in n:
		var d := dir.rotated(Vector3.UP, deg_to_rad(randf_range(-angulo / 2.0, angulo / 2.0))) + Vector3(0, randf_range(-0.1, 0.2), 0)
		p.agregar(Vector3.ZERO, d.normalized() * rapidez * randf_range(0.6, 1.0), Kit.al_azar(colores), tam, vida * randf_range(0.6, 1.0))


## Huella de pata plana en el suelo que se apaga.
static func _huella(escena: Node, pos: Vector3, color: Color, ang: float, dur := 1.2) -> void:
	var g := Kit.glifo(G_HUELLA, {"X": color}, 0.07, 1)
	g.rotation = Vector3(-PI / 2.0, ang, 0)
	var a := Kit.animado(escena, pos + Vector3(0, 0.07, 0), dur)
	a.add_child(g)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: g.scale = Vector3.ONE * clampf((1.0 - f) * 3.0, 0.01, 1.0)


## Siluetas que siguen al que lanza (corteza, escarcha, armadura de hierro).
static func _cubierta(q: Node3D, color: Color, dur: float, escala := 1.06) -> void:
	var m := _modelo(q)
	var sil := Kit.silueta(m, color)
	sil.scale = Vector3.ONE * escala
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(sil)
	var mat: StandardMaterial3D = sil.get_meta("material")
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = m.position
		sil.rotation.y = m.rotation.y
		mat.albedo_color.a = color.a * clampf(f * 10.0, 0.0, 1.0) * clampf((1.0 - f) * 8.0, 0.0, 1.0)


static func _frente(q: Node3D) -> Vector3:
	var r := _modelo(q).rotation.y
	return Vector3(sin(r), 0, cos(r))


# ================================================================== MASTÍN TIBETANO

## Destello cuadrado blanco al frente del escudo y estrellitas sobre el enemigo.
static func golpe_de_escudo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = _pecho(q, 1.0) + ctx["dir"] * 1.0
	var a := Kit.animado(_e(ctx), p, 0.3)
	var placa := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(1.3, 1.3, 0.05)
	placa.mesh = bm
	var mat := Kit.mat_propio(Color(1, 1, 1, 0.9))
	placa.material_override = mat
	a.add_child(placa)
	a.rotation.y = atan2(ctx["dir"].x, ctx["dir"].z)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		placa.scale = Vector3.ONE * (0.6 + f)
		mat.albedo_color.a = 0.9 * (1.0 - f)
	Kit.estallido(_e(ctx), p, [BLANCO] + PLATA, 12, 3.0, 0.3, 0.1)
	if ctx["solo_visual"] and ctx["principal"] != null:
		Kit.sobre_cabeza(ctx["principal"], _g(G_ESTRELLA, {"X": RAYO[0]}, 0.06, 1), 1.0, _alto(ctx["principal"]) + 0.4)


## Ondas rojas del mastín y una flecha roja apuntándolo sobre cada enemigo.
static func provocar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for i in 3:
		_tras(ctx, i * 0.18, func() -> void: Kit.anillo(_e(ctx), q.global_position, 0.4, 5.0, ROJOS, 0.6, 30, 0.18, 1, 1.0))
	for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 5.0, q):
		var flecha := Kit.vox([[0, 0, 0, 1, 1, 5, Color(0.92, 0.15, 0.12)], [-1, 0, 4, 3, 1, 1, Color(0.92, 0.15, 0.12)],
				[-2, 0, 3, 5, 1, 1, Color(0.92, 0.15, 0.12)]], 0.11)
		var a := Kit.animado(o, o.global_position, 5.0)
		a.add_child(flecha)
		a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
			n.position = Vector3(0, _alto(o) + 0.8 + 0.1 * sin(f * 30.0), 0)
			if is_instance_valid(q):
				var v: Vector3 = q.global_position - o.global_position
				flecha.rotation.y = atan2(v.x, v.z) - n.global_rotation.y + n.rotation.y
			n.scale = Vector3.ONE * clampf(f * 20.0, 0.01, 1.0) * clampf((1.0 - f) * 15.0, 0.01, 1.0)


## Muralla de bloques de piedra translúcidos detrás del mastín y bandera del bando arriba.
static func bastion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var cajas := []
	for x in 7:
		for y in 4 - absi(x - 3) / 2:
			cajas.append([x * 4 - 14, y * 4, 0, 4, 4, 3, Color(0.6, 0.6, 0.62, 0.45) if (x + y) % 2 else Color(0.7, 0.7, 0.72, 0.45)])
	var muro := Kit.vox(cajas, 0.1, false)
	(muro.get_child(0) as MultiMeshInstance3D).material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var bandera := Kit.vox([[0, 0, 0, 1, 26, 1, Color(0.45, 0.3, 0.16)], [1, 18, 0, 9, 7, 1, Color(0.8, 0.2, 0.18)],
			[4, 20, -1, 3, 3, 1, Color(0.98, 0.92, 0.8)]], 0.08)
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(muro)
	a.add_child(bandera)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var d := _frente(q)
		n.position = -d * 1.2
		n.rotation.y = atan2(d.x, d.z)
		bandera.position = Vector3(0.2, 1.4, 0)
		bandera.rotation.y = 0.15 * sin(f * dur * 5.0)
		n.scale = Vector3(1, clampf(f * dur * 3.0, 0.01, 1.0) * clampf((1.0 - f) * dur * 3.0, 0.01, 1.0), 1)


## La maza baja con estela gris y deja una grieta en el suelo.
static func mazazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.3, -1.4, 0.7, GRISES, 0.25, 0.9, 3, 0.15, PI / 2.0)
	var p: Vector3 = ctx["principal"].global_position if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else q.global_position + ctx["dir"] * 1.4
	_tras(ctx, 0.12, func() -> void:
		var lado := Vector3(ctx["dir"].z, 0, -ctx["dir"].x)
		for i in 9:
			var pos: Vector3 = p + ctx["dir"] * (i - 4) * 0.22 + lado * (0.12 if i % 2 else -0.12)
			Kit.marca_suelo(_e(ctx), pos, 0.12, Color(0.18, 0.13, 0.1, 0.9), 2.0, "cuadro", false)
		Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), TIERRA + GRISES, 14, 3.0, 0.4, 0.13, 8.0, 0.8))


## Anillo de bloques de tierra que se levantan y caen en ola.
static func temblor(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	var a := Kit.animado(q, q.global_position, 0.25)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.position.y = 0.4 * sin(f * PI)
	_tras(ctx, 0.25, func() -> void:
		Kit.anillo(_e(ctx), q.global_position, 0.5, 3.2, TIERRA, 0.9, 32, 0.35, 2, 0.1, 1.1)
		Kit.anillo(_e(ctx), q.global_position, 0.3, 2.0, TIERRA, 0.7, 22, 0.3, 1, 0.1, 0.8))


## Rocas de vóxeles ruedan con el mastín levantando una nube de nieve y polvo.
static func avalancha(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var rocas := []
	for i in 3:
		var r := Kit.vox([[-2, -2, -2, 4, 4, 4, GRISES[i % 3]], [-1, 2, -1, 2, 1, 2, Color(0.95, 0.97, 1.0)]], 0.13)
		rocas.append(r)
	var a := Kit.animado(q, q.global_position, 0.6)
	for r in rocas:
		a.add_child(r)
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		n.position = Vector3.ZERO
		var d := _frente(q)
		var lado := Vector3(d.z, 0, -d.x)
		for i in rocas.size():
			(rocas[i] as Node3D).position = d * 0.9 + lado * (i - 1) * 0.8 + Vector3(0, 0.3, 0)
			(rocas[i] as Node3D).rotation += lado * dt * 14.0
	Kit.estela(q, _e(ctx), [BLANCO, Color(0.9, 0.95, 1.0)] + POLVO, 0.6, 0.015, 0.6, 0.3, 0.8)


## El pelaje se cubre de escarcha blanca y copos que caen alrededor.
static func pelaje_de_nieve(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	ctx["color_escudo"] = Color(0.85, 0.95, 1.0, 0.25)
	ctx["borde_escudo"] = Color(0.95, 0.98, 1.0)
	_cubierta(q, Color(0.95, 0.98, 1.0, 0.45), dur, 1.04)
	var a := Kit.animado(q, q.global_position, dur)
	var copo := func() -> Node3D: return Kit.cubo(Kit.al_azar([BLANCO, HIELO[1]]), 0.09)
	Kit.lluvia(a, q.global_position, 1.3, dur, 0.06, copo, 3.0, 2.5)


## Onda celeste con copos que sale de la boca en cono.
static func aullido_helado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var boca: Vector3 = _pecho(q, 1.5) + ctx["dir"] * 0.5
	_cono_particulas(_e(ctx), boca, ctx["dir"], 90.0, HIELO + [BLANCO], 60, 8.0, 0.5, 0.14)
	for i in 6:
		var d: Vector3 = (ctx["dir"] as Vector3).rotated(Vector3.UP, deg_to_rad(-35.0 + i * 14.0))
		var c := _g(G_COPO, {"X": BLANCO}, 0.08, 1)
		Kit.proyectil(_e(ctx), c, boca, boca + d * 4.0 - Vector3(0, 0.8, 0), 9.0, [], Callable(), 0.0, Vector3(0, 6, 3))
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 2.5, -0.8, 0.8, HIELO, 0.4, 1.3, 2, 0.14)


## Montaña de vóxeles fantasma detrás del mastín y aura blanca muy brillante.
static func guardian_del_himalaya(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var cajas := []
	for k in 7:
		var w := 14 - k * 2
		cajas.append([-w, k * 3, -2, w * 2, 3, 4, Color(0.75, 0.85, 1.0, 0.35) if k < 5 else Color(1, 1, 1, 0.55)])
	var monte := Kit.vox(cajas, 0.16, false)
	(monte.get_child(0) as MultiMeshInstance3D).material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(monte)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var d := _frente(q)
		n.position = -d * 2.2
		n.rotation.y = atan2(d.x, d.z)
		n.scale = Vector3(1, clampf(f * dur * 2.0, 0.01, 1.0) * clampf((1.0 - f) * dur * 2.0, 0.01, 1.0), 1)
	Kit.aura(q, [BLANCO, Color(0.9, 0.95, 1.0), Color(1, 1, 0.9)], dur, 0.8, 2.4, 0.015, 0.15)
	Kit.destello(_e(ctx), _pecho(q, 1.0), Color(1, 1, 1, 0.8), 2.6, 0.35)


# ================================================================== GOLDEN RETRIEVER

## Tótem de madera tallada que brota del suelo; sus ojos brillan verdes y sueltan hojas.
static func totem_de_vida(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var verde := Color(0.4, 1.0, 0.45)
	var totem := Kit.vox([[-2, 0, -2, 4, 14, 4, MADERA[0]], [-3, 4, -2, 6, 1, 4, MADERA[1]], [-3, 9, -2, 6, 1, 4, MADERA[1]],
			[-1, 11, 2, 1, 1, 1, verde], [1, 11, 2, 1, 1, 1, verde], [-3, 14, -3, 6, 2, 6, MADERA[2]], [-1, 16, -1, 2, 2, 2, VERDE[0]]], 0.11)
	var a := Kit.animado(_e(ctx), p, dur)
	a.add_child(totem)
	var acum := [0.0]
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		totem.scale = Vector3(1, clampf(f * dur * 3.0, 0.01, 1.0) * clampf((1.0 - f) * dur * 3.0, 0.01, 1.0), 1)
		acum[0] += dt
		if acum[0] > 0.5:
			acum[0] = 0.0
			Kit.chispas_suben(_e(ctx), n.global_position, VERDE_CLARO, 6, 3.5, 1.6, 1.0, 0.1)
			var hoja := _g(G_HOJA, {"X": Kit.al_azar(VERDE)}, 0.07, 1)
			Kit.proyectil(_e(ctx), hoja, n.global_position + Vector3(0, 1.25, 0),
					n.global_position + Vector3(randf_range(-1.5, 1.5), 0.1, randf_range(-1.5, 1.5)), 2.0, [], Callable(), 0.4, Vector3(0, 4, 2))
	Kit.marca_suelo(_e(ctx), p, 4.0, Color(0.4, 0.95, 0.4, 0.15), dur, "circulo", true, 0.3)
	Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), TIERRA + VERDE, 16, 2.5, 0.5, 0.13, 6.0, 0.8)


## Patita verde brillante que toca al aliado y deja hojas que giran.
static func toque_sanador(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx.get("aliado", q)
	if obj == null:
		obj = q
	var pata := _g(G_HUELLA, {"X": Color(0.45, 1.0, 0.45)}, 0.12, 2)
	var c := Kit.Cartel.new()
	c.add_child(pata)
	var hacia: Vector3 = _pecho(obj, 1.1)
	var hojas := func() -> void:
		var lista := []
		for i in 6:
			lista.append(_g(G_HOJA, {"X": VERDE[i % 3]}, 0.08, 1))
		_orbita(obj, _e(ctx), lista, 1.6, 0.8, 0.8, 0.7, 0.8)
		Kit.chispas_suben(_e(ctx), obj.global_position, VERDE_CLARO, 10, 0.6, 2.2, 1.0)
	if obj == q:
		Kit.sobre_cabeza(q, c, 0.7, 2.6, 0.0, 0.2)
		hojas.call()
	else:
		Kit.proyectil(_e(ctx), c, _pecho(q, 1.3), hacia, 10.0, VERDE_CLARO, hojas)


## Espíritu de perro gigante verde y translúcido que aúlla al cielo.
static func gran_espiritu(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	var sil := Kit.silueta(m, Color(0.45, 1.0, 0.5, 0.35))
	var a := Kit.animado(_e(ctx), q.global_position - _frente(q) * 1.2, 2.4)
	a.add_child(sil)
	var mat: StandardMaterial3D = sil.get_meta("material")
	sil.rotation.y = m.rotation.y
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		sil.scale = Vector3.ONE * lerpf(1.0, 2.8, ease(minf(f * 2.0, 1.0), 0.4))
		sil.rotation.x = -0.45 * clampf(f * 3.0 - 0.6, 0.0, 1.0)
		mat.albedo_color.a = 0.35 * clampf((1.0 - f) * 3.0, 0.0, 1.0)
	for i in 3:
		_tras(ctx, 0.8 + i * 0.25, func() -> void: Kit.anillo(_e(ctx), q.global_position, 0.6, 6.0, VERDE_CLARO, 0.7, 34, 0.18, 1, 3.0))


## Ola de cubitos azules con forma de pez que choca al enemigo.
static func espiritu_del_rio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var pez := _g(G_PEZ, {"X": AZUL_AGUA[0], "k": BLANCO}, 0.13, 3)
	var r := Node3D.new()
	var c := Kit.Cartel.new()
	c.add_child(pez)
	r.add_child(c)
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	var choque := func() -> void:
		Kit.estallido(_e(ctx), hasta, AZUL_AGUA + ESPUMA, 30, 4.0, 0.5, 0.14, 8.0, 0.8)
		Kit.anillo(_e(ctx), ctx["punto"], 0.3, 1.6, AZUL_AGUA, 0.4, 18, 0.14)
	Kit.proyectil(_e(ctx), r, _pecho(q, 1.1) + ctx["dir"] * 0.5, hasta, Lanzador.VEL_PROYECTIL, AZUL_AGUA + ESPUMA, choque, 0.6)


## Nube azul pequeña con gotas cuadradas; las gotas son verdes sobre los aliados.
static func lluvia_sanadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 5))
	Kit.nube(_e(ctx), p + Vector3(0, 4.2, 0), 2.6, [Color(0.35, 0.55, 0.9), Color(0.5, 0.7, 1.0), Color(0.28, 0.45, 0.8)], dur, 0.6, 30, 0.6)
	var gota := func() -> Node3D: return Kit.cubo(Kit.al_azar(AZUL_AGUA), 0.1)
	Kit.lluvia(_e(ctx), p, 2.8, dur, 0.025, gota, 3.8, 10.0)
	var verde := func() -> Node3D: return Kit.cubo(Kit.al_azar(VERDE_CLARO), 0.1)
	var sobre := Kit.animado(q, q.global_position, dur)
	Kit.lluvia(sobre, q.global_position, 0.9, dur, 0.08, verde, 3.0, 9.0)


## Remolino de agua en el área que se levanta como ola y cae.
static func tormenta_del_espiritu(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var t := float(ctx["t_impacto"])
	var cubos := []
	var a := Kit.animado(_e(ctx), p, t + 0.25)
	for i in 60:
		var c := Kit.cubo(Kit.al_azar(AZUL_AGUA + ESPUMA), 0.22)
		a.add_child(c)
		cubos.append(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		for i in cubos.size():
			var k := float(i) / cubos.size()
			var ang := TAU * (f * 2.5 + k * 4.0)
			var sube := clampf(f * 1.3, 0.0, 1.0)
			var cae := clampf((f - 0.8) * 5.0, 0.0, 1.0)
			var r := 3.0 * (1.0 - 0.5 * k)
			(cubos[i] as Node3D).position = Vector3(cos(ang) * r, (0.2 + 3.5 * k * sube) * (1.0 - cae), sin(ang) * r)
	_tras(ctx, t, func() -> void:
		Kit.estallido(_e(ctx), p + Vector3(0, 0.3, 0), AZUL_AGUA + ESPUMA, 60, 6.0, 0.7, 0.18, 9.0, 0.7)
		Kit.anillo(_e(ctx), p, 0.6, 3.6, ESPUMA + AZUL_AGUA, 0.6, 36, 0.2, 1, 0.1, 0.4)
		Kit.chispas_suben(_e(ctx), (ctx["quien"] as Node3D).global_position, VERDE_CLARO, 10, 0.6, 2.0, 0.9))


## Raíces cafés de vóxeles que salen del suelo y amarran.
static func raices_atrapantes(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	for i in 12:
		var ang := randf() * TAU
		var r := sqrt(randf()) * 2.4
		var pos := p + Vector3(cos(ang) * r, 0, sin(ang) * r)
		var raiz := Kit.vox([[0, 0, 0, 1, 7, 1, MADERA[i % 3]], [1, 5, 0, 1, 3, 1, MADERA[1]], [-1, 3, 0, 1, 2, 1, MADERA[2]]], 0.12)
		raiz.rotation.y = randf() * TAU
		var a := Kit.animado(_e(ctx), pos, 2.3)
		a.add_child(raiz)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			raiz.scale = Vector3(1, clampf(f * 8.0, 0.01, 1.0) * clampf((1.0 - f) * 6.0, 0.01, 1.0), 1)
			raiz.rotation.z = 0.25 * sin(f * 12.0)
	Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), TIERRA, 18, 3.0, 0.4, 0.14, 8.0, 0.8, true)


## Corteza café cubre el cuerpo en placas y salen hojitas.
static func piel_de_roble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	_cubierta(q, Color(0.5, 0.33, 0.17, 0.6), dur, 1.06)
	Kit.aura(q, VERDE + VERDE_CLARO, dur, 0.6, 2.0, 0.12, 0.1)
	Kit.estallido(_e(ctx), _pecho(q, 1.0), MADERA, 16, 2.5, 0.4, 0.16, 4.0, 0.3)


## Brotan 3 arbolitos de vóxeles que mueven las ramas golpeando.
static func bosque_vivo(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 6)) + float(ctx["mec"].get("retraso", 0.6))
	var arboles := []
	for i in 3:
		var ang := TAU * i / 3.0
		var pos := p + Vector3(cos(ang), 0, sin(ang)) * 1.7
		var arbol := Kit.vox([[-1, 0, -1, 2, 8, 2, MADERA[0]], [-4, 8, -4, 8, 5, 8, VERDE[0]], [-3, 13, -3, 6, 2, 6, VERDE[1]],
				[-6, 7, 0, 3, 1, 1, MADERA[1]], [3, 7, 0, 3, 1, 1, MADERA[1]], [-2, 10, 4, 1, 1, 1, Color(0.1, 0.08, 0.05)],
				[1, 10, 4, 1, 1, 1, Color(0.1, 0.08, 0.05)]], 0.13)
		var a := Kit.animado(_e(ctx), pos, dur)
		a.add_child(arbol)
		arboles.append(arbol)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			arbol.scale = Vector3.ONE * clampf(f * dur * 2.0, 0.01, 1.0) * clampf((1.0 - f) * dur * 3.0, 0.01, 1.0)
			arbol.rotation.z = lerpf(arbol.rotation.z, 0.0, 0.1)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		for ar in arboles:
			if is_instance_valid(ar):
				(ar as Node3D).rotation.z = randf_range(-0.5, 0.5)
		Kit.estallido(_e(vista_al_golpe), _pecho(obj, 1.2), VERDE + MADERA, 10, 3.0, 0.4, 0.12)
	Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), TIERRA + VERDE, 20, 3.0, 0.5, 0.15, 8.0, 0.8)


# ================================================================== LABRADOR (BRUJO)

const SOMBRA := [Color(0.42, 0.16, 0.62), Color(0.58, 0.28, 0.82), Color(0.24, 0.08, 0.36)]
const VERDE_ALMA := [Color(0.42, 1.0, 0.5), Color(0.68, 1.0, 0.7), Color(0.25, 0.8, 0.35)]
const NEGRO_SOMBRA := [Color(0.1, 0.07, 0.14), Color(0.16, 0.1, 0.22), Color(0.06, 0.04, 0.08)]
const PIEDRA_C := [Color(0.58, 0.58, 0.6), Color(0.72, 0.72, 0.74), Color(0.44, 0.44, 0.47)]
const ESPECTRO := Color(0.62, 0.9, 1.0, 0.55)
const G_RUNA := ["X.X.X", ".XXX.", "XX.XX", ".XXX.", "X.X.X"]
const G_CALAVERA := [".XXX.", "XXXXX", "X.X.X", "XXXXX", ".X.X."]


## Esfera de cubitos morados con chispas verdes y estela de humo negro; al chocar, estallido morado.
static func orbe_sombrio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var orbe := Kit.vox([[-1, -1, -1, 3, 3, 3, SOMBRA[0]], [-2, -1, -1, 1, 3, 3, SOMBRA[2]], [2, -1, -1, 1, 3, 3, SOMBRA[2]],
			[-1, 2, -1, 3, 1, 3, SOMBRA[1]], [-1, -2, -1, 3, 1, 3, SOMBRA[2]], [0, 0, 2, 1, 1, 1, VERDE_ALMA[0]],
			[0, 0, -2, 1, 1, 1, VERDE_ALMA[1]]], 0.11)
	var desde: Vector3 = _pecho(q, 1.3) + ctx["dir"] * 0.5
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	var al_llegar := func() -> void:
		Kit.estallido(_e(ctx), hasta, SOMBRA + VERDE_ALMA, 34, 5.0, 0.55, 0.16, 4.0)
		Kit.destello(_e(ctx), hasta, Color(0.6, 0.3, 0.9, 0.7), 2.0, 0.25)
		Kit.anillo(_e(ctx), hasta - Vector3(0, 0.9, 0), 0.3, 1.6, SOMBRA, 0.4, 20, 0.16)
	Kit.proyectil(_e(ctx), orbe, desde, hasta, Lanzador.VEL_PROYECTIL, NEGRO_SOMBRA + [VERDE_ALMA[0]], al_llegar, 0.0, Vector3(5, 7, 0), 0.15)


## Garras negras con borde morado salen del suelo en fila y se hunden.
static func garras_del_abismo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo := float(ctx["mec"].get("alcance", 5))
	var dir: Vector3 = ctx["dir"]
	var base: Vector3 = q.global_position
	for i in int(largo / 0.9):
		var pos: Vector3 = base + dir * (0.9 + i * 0.9)
		pos.y = (ctx["lanzador"] as Lanzador)._suelo(pos, base.y)
		_tras(ctx, 0.08 + i * 0.05, func() -> void:
			var garra := Kit.vox([[-1, 0, 0, 1, 5, 1, NEGRO_SOMBRA[0]], [-1, 5, 1, 1, 2, 1, SOMBRA[0]], [1, 0, 0, 1, 4, 1, NEGRO_SOMBRA[1]],
					[1, 4, 1, 1, 2, 1, SOMBRA[1]], [0, 0, -1, 1, 3, 1, NEGRO_SOMBRA[2]], [0, 3, 0, 1, 1, 1, VERDE_ALMA[0]]], 0.14)
			garra.rotation.y = atan2(dir.x, dir.z) + randf_range(-0.4, 0.4)
			var a := Kit.animado(_e(ctx), pos, 0.9)
			a.add_child(garra)
			a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
				garra.position.y = -0.9 + 0.9 * clampf(f * 6.0, 0.0, 1.0) - 1.0 * clampf((f - 0.6) * 2.5, 0.0, 1.0)
			Kit.marca_suelo(_e(ctx), pos, 0.45, Color(0.2, 0.05, 0.3, 0.8), 0.9, "cuadro", false)
			Kit.estallido(_e(ctx), pos + Vector3(0, 0.2, 0), NEGRO_SOMBRA + [SOMBRA[0]], 6, 2.0, 0.35, 0.1, 6.0, 0.8))


## Disco de sombra en el suelo, el área se oscurece y una luna negra con aro verde flota encima.
static func eclipse(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var dur: float = float(ctx["mec"].get("duracion", 6))
	var radio: float = float(ctx["mec"].get("radio", 4))
	Kit.marca_suelo(_e(ctx), p, radio, Color(0.08, 0.03, 0.12, 0.72), dur + 0.4, "circulo", true, 0.3)
	Kit.nube(_e(ctx), p + Vector3(0, 3.6, 0), radio * 0.9, NEGRO_SOMBRA + [SOMBRA[2]], dur, 0.9, 46, 0.6)
	var luna := Kit.glifo(G_LUNA, {"X": NEGRO_SOMBRA[0]}, 0.32, 2)
	var aro := Kit.glifo(["..XXX..", ".X...X.", "X.....X", "X.....X", "X.....X", ".X...X.", "..XXX.."], {"X": VERDE_ALMA[0]}, 0.36, 1)
	var c := Kit.Cartel.new()
	c.add_child(aro)
	c.add_child(luna)
	luna.position = Vector3(0.15, 0.15, 0.05)
	var a := Kit.animado(_e(ctx), p + Vector3(0, 6.5, 0), dur)
	a.add_child(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		c.scale = Vector3.ONE * clampf(f * dur * 3.0, 0.05, 1.0) * clampf((1.0 - f) * dur * 3.0, 0.05, 1.0)
	Kit.aura(Kit.animado(_e(ctx), p, dur), SOMBRA + VERDE_ALMA, dur, radio * 0.85, 2.0, 0.03, 0.12)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		Kit.estallido(_e(vista_al_golpe), _pecho(obj, 1.0), SOMBRA, 5, 2.0, 0.3, 0.1, 0.0, 0.3)


## Nubecita de pulguitas verdes que salta sobre el enemigo y lo hace rascarse.
static func maldicion_de_pulgas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx["principal"]
	var hasta: Vector3 = _pecho(obj, 1.4) if obj else _pecho(q, 1.2) + ctx["dir"] * 5.0
	var nube := Node3D.new()
	for i in 9:
		var pul := Kit.cubo(VERDE[i % 3], 0.09)
		pul.position = Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.2), randf_range(-0.3, 0.3))
		nube.add_child(pul)
	Kit.proyectil(_e(ctx), nube, _pecho(q, 1.3), hasta, 12.0, [VERDE[1]], func() -> void:
		Kit.estallido(_e(ctx), hasta, VERDE + SOMBRA, 14, 2.5, 0.4, 0.08, 6.0, 1.2), 0.8, Vector3(0, 9, 0), 0.07)
	ctx["al_golpe"] = func(o: Node3D) -> void:
		var m := _modelo(o)
		if m == null:
			return
		var a := Kit.animado(o, o.global_position, 1.2)
		var giro0 := m.rotation.z
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			if is_instance_valid(m):
				m.rotation.z = giro0 + sin(f * 40.0) * 0.12 * (1.0 - f)


## Los ojos del brujo brillan verde y un rayo gris va al enemigo, que queda de piedra.
static func mirada_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var ojos: Vector3 = q.global_position + Vector3(0, 2.0, 0) + ctx["dir"] * 0.45
	Kit.destello(_e(ctx), ojos, Color(0.4, 1.0, 0.5, 0.9), 0.9, 0.35)
	var obj: Node3D = ctx["principal"]
	var hasta: Vector3 = _pecho(obj, 1.2) if obj else ojos + ctx["dir"] * 7.0
	_tras(ctx, float(ctx["t_impacto"]) * 0.6, func() -> void:
		Kit.rayo(_e(ctx), ojos, hasta, PIEDRA_C + [VERDE_ALMA[0]], 0.08, 0.35, 0.13)
		Kit.estallido(_e(ctx), hasta, PIEDRA_C, 16, 3.0, 0.4, 0.13, 6.0))


## Runas moradas giran en el suelo del área y suben calaveritas verdes de cada enemigo.
static func maldicion_ancestral(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var radio: float = float(ctx["mec"].get("radio", 3.5))
	Kit.marca_suelo(_e(ctx), p, radio, Color(0.45, 0.15, 0.65, 0.55), 1.6, "circulo", true, 1.2)
	for i in 6:
		var ang := TAU * i / 6.0
		var r := Kit.glifo(G_RUNA, {"X": SOMBRA[1]}, 0.12, 1)
		r.rotation = Vector3(-PI / 2.0, 0, 0)
		var a := Kit.animado(_e(ctx), p, 1.6)
		a.add_child(r)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			var g := ang + f * 3.0
			r.position = Vector3(cos(g) * radio * 0.75, 0.12, sin(g) * radio * 0.75)
	Kit.anillo(_e(ctx), p, 0.5, radio, SOMBRA + VERDE_ALMA, 0.7, 34, 0.18, 2, 0.1)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		var cal := Kit.glifo(G_CALAVERA, {"X": VERDE_ALMA[0]}, 0.09, 2)
		Kit.sobre_cabeza(obj, cal, 1.4, _alto(obj) + 0.5, 0.8)
		Kit.chispas_suben(_e(vista_al_golpe), obj.global_position, SOMBRA + VERDE_ALMA, 12, 0.6, 2.2, 1.0, 0.1)


## Hueso translúcido celeste que salta de enemigo en enemigo dejando estela de espíritus.
static func hueso_fantasma(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var vista_al_saltar := _datos_visuales(ctx)
	ctx["al_saltar"] = func(desde: Vector3, obj: Node3D, n: int) -> void:
		var a := desde + Vector3(0, 1.2, 0) if n > 0 else _pecho(q, 1.3)
		var h := _hueso(0.1)
		for mi in h.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = Kit.mat_propio(ESPECTRO)
		Kit.proyectil(_e(vista_al_saltar), h, a, _pecho(obj, 1.0), 26.0, CELESTE + [VERDE_ALMA[1]], func() -> void:
			Kit.estallido(_e(vista_al_saltar), _pecho(obj, 1.0), CELESTE + [BLANCO], 12, 3.0, 0.35, 0.1, 0.0, 0.2), 0.3, Vector3(0, 18, 0), 0.1)
	if ctx["principal"] == null:
		Kit.estallido(_e(ctx), _pecho(q, 1.2) + ctx["dir"], CELESTE, 10, 2.0, 0.3, 0.1)


## Golpe del báculo al suelo: anillo de runas grises que estalla alrededor y deja a todos de piedra.
static func sello_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var c: Vector3 = q.global_position
	var radio: float = float(ctx["mec"].get("radio", 3))
	Kit.marca_suelo(_e(ctx), c, radio, Color(0.55, 0.55, 0.6, 0.6), 0.9, "circulo", true, 2.0)
	Kit.anillo(_e(ctx), c, 0.4, radio, PIEDRA_C, 0.45, 36, 0.24, 2, 0.1, 0.4)
	Kit.anillo(_e(ctx), c, 0.2, radio * 0.8, VERDE_ALMA, 0.35, 20, 0.12, 1, 0.3)
	for i in 8:
		var ang := TAU * i / 8.0
		var r := Kit.glifo(G_RUNA, {"X": PIEDRA_C[1]}, 0.1, 1)
		r.rotation = Vector3(-PI / 2.0, ang, 0)
		var a := Kit.animado(_e(ctx), c + Vector3(cos(ang) * radio, 0.1, sin(ang) * radio), 0.8)
		a.add_child(r)
	Kit.estallido(_e(ctx), c + Vector3(0, 0.3, 0), PIEDRA_C + TIERRA, 30, 4.5, 0.5, 0.16, 9.0, 0.9, true)
	Kit.destello(_e(ctx), _pecho(q, 1.0), Color(0.7, 1.0, 0.75, 0.6), 2.4, 0.2)


## Cuatro lobos de cubitos celestes translúcidos salen de un remolino verde y aúllan.
static func manada_espectral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var c: Vector3 = q.global_position - ctx["dir"] * 1.5
	Kit.marca_suelo(_e(ctx), c, 1.6, Color(0.35, 0.95, 0.5, 0.55), 1.2, "circulo", true, 4.0)
	Kit.chispas_suben(_e(ctx), c, VERDE_ALMA + CELESTE, 30, 1.4, 2.6, 1.2, 0.12)
	var vista_crear_invocacion := _datos_visuales(ctx)
	ctx["crear_invocacion"] = func(i: int) -> Node3D:
		var raiz := Node3D.new()
		var lobo := _lobo_fantasma()
		raiz.add_child(lobo)
		_tras(vista_crear_invocacion, 0.01, func() -> void:
			if is_instance_valid(raiz) and raiz.get_parent() is Node3D:
				(raiz.get_parent() as Node3D).global_position = c + Vector3(cos(i * 1.6) * 0.9, 0, sin(i * 1.6) * 0.9))
		return raiz
	var vista_golpe_invocacion := _datos_visuales(ctx)
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		Kit.estallido(_e(vista_golpe_invocacion), _pecho(obj, 0.8), CELESTE + [BLANCO], 8, 2.5, 0.3, 0.1)
		Kit.destello(_e(vista_golpe_invocacion), nodo.global_position + Vector3(0, 0.6, 0), Color(0.6, 0.95, 1.0, 0.5), 0.8, 0.15)


## Lobo de vóxeles celeste translúcido con ojos verdes (Manada espectral).
static func _lobo_fantasma() -> Node3D:
	var lobo := Kit.vox([[-2, 3, -4, 4, 4, 8, BLANCO], [-2, 6, 3, 4, 4, 4, BLANCO], [-1, 6, 7, 2, 2, 2, BLANCO],
			[-2, 10, 4, 1, 2, 1, BLANCO], [1, 10, 4, 1, 2, 1, BLANCO], [-2, 0, -3, 1, 3, 1, BLANCO], [1, 0, -3, 1, 3, 1, BLANCO],
			[-2, 0, 2, 1, 3, 1, BLANCO], [1, 0, 2, 1, 3, 1, BLANCO], [0, 5, -6, 1, 1, 3, BLANCO]], 0.11, false)
	for mi in lobo.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = Kit.mat_propio(ESPECTRO)
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for x in [-0.15, 0.15]:
		var ojo := Kit.cubo(VERDE_ALMA[0], 0.08)
		ojo.position = Vector3(x, 0.95, 0.82)
		lobo.add_child(ojo)
	return lobo


# ================================================================== BEAGLE
# El arma cambia de forma según la rama (jugador3d.modo_arma): escopeta (cono corto), dos Desert Eagle (media
# distancia) y fusil de francotirador (lejos). Los ids vienen de las ramas de antes (habilidades.py ID_FIJO).

const LASER := Color(1.0, 0.15, 0.12, 0.7)


## Balazo de pistola o fusil: fogonazo, bala con estela de luz y chispa al llegar. Devuelve lo que tarda.
static func _balazo(ctx: Dictionary, desde: Vector3, hasta: Vector3, rapidez := 30.0, grande := 1.0,
		estela: Array = [Color(1.0, 0.92, 0.6), Color(1, 1, 1)]) -> float:
	var dir := (hasta - desde).normalized()
	_fogonazo(ctx, desde, dir, 0.6 * grande)
	var bala := Kit.vox([[0, 0, 0, 1, 1, 3, ORO_C], [0, 0, 3, 1, 1, 1, Color(1, 0.95, 0.75)]], 0.07 * grande, false)
	var pega := func() -> void: Kit.estallido(_e(ctx), hasta, [Color(1, 0.85, 0.4), BLANCO] + HIERRO, 6, 2.5, 0.2, 0.07)
	return Kit.proyectil(_e(ctx), bala, desde, hasta, rapidez, estela, pega, 0.0, Vector3.ZERO, 0.05 * grande)


## Las dos manos del Beagle con las pistolas (a los lados del pecho).
static func _manos_pistolas(q: Node3D, d: Vector3) -> Array:
	if _con_esqueleto(q):
		return [q.vivo.boca("I"), q.vivo.boca("D")]
	var lado := d.cross(Vector3.UP).normalized() * 0.2
	var p := _pecho(q, 1.0) + d * 0.55
	return [p + lado, p - lado]


static func _con_esqueleto(q) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo) and q.vivo.con_arma


## De dónde sale el tiro de la escopeta o del fusil: la boca del cañón, en el que lo lleva de verdad en las manos (personaje_vivo.gd); si no, delante del pecho.
static func _boca(q: Node3D, d: Vector3, alto := 1.0, delante := 0.6) -> Vector3:
	return q.vivo.punta_arma() if _con_esqueleto(q) else _pecho(q, alto) + d * delante


# ---------------------------------------------------------------- escopeta (corto, en cono)

## Escopetazo: fogonazo grande, humo y una nube de perdigones que abre en cono.
static func virote_certero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	var desde: Vector3 = _boca(q, d, 1.0, 0.6)
	var mec: Dictionary = ctx["mec"]
	_fogonazo(ctx, desde, d, 1.4)
	_anillo_vertical(_e(ctx), desde, d, 0.4, HUMO_ESCOPETA, 0.35, 2.2)
	_cono_perdigones(ctx, desde, d, float(mec.get("alcance", 4.5)), float(mec.get("angulo", 70)), 9)


## Perdigones que salen abiertos en cono hasta `alcance`.
static func _cono_perdigones(ctx: Dictionary, desde: Vector3, d: Vector3, alcance: float, angulo: float, n := 9) -> void:
	for i in n:
		var a := deg_to_rad(lerpf(-angulo / 2.0, angulo / 2.0, (i + randf() * 0.6) / float(n)))
		var hasta := desde + d.rotated(Vector3.UP, a) * alcance * randf_range(0.8, 1.0) + Vector3(0, randf_range(-0.25, 0.2), 0)
		var p := Kit.vox([[0, 0, 0, 1, 1, 1, HIERRO[i % 3]]], 0.08, false)
		Kit.proyectil(_e(ctx), p, desde, hasta, 26.0, HUMO_ESCOPETA, func() -> void:
			Kit.estallido(_e(ctx), hasta, POLVO + [BLANCO], 3, 1.5, 0.2, 0.07), 0.0, Vector3.ZERO, 0.05)


## Ráfaga: cuatro escopetazos seguidos, cada uno con su fogonazo.
static func rafaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for i in 4:
		_tras(ctx, 0.15 + i * 0.15, func() -> void:
			if not is_instance_valid(q):
				return
			var desde: Vector3 = _boca(q, ctx["dir"], 1.0, 0.6)
			var obj: Node3D = ctx["principal"]
			var hasta: Vector3 = _pecho(obj, 1.0) if obj != null and is_instance_valid(obj) else desde + ctx["dir"] * 5.0
			_fogonazo(ctx, desde, ctx["dir"], 0.8)
			Kit.proyectil(_e(ctx), _perdigones(), desde, hasta, 26.0, HUMO_ESCOPETA, Callable(), 0.0, Vector3.ZERO, 0.07))


## Doble cañón: los dos cañones a la vez, a quemarropa; el retroceso levanta polvo a los pies.
static func disparo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	var desde: Vector3 = _boca(q, d, 1.0, 0.6)
	var mec: Dictionary = ctx["mec"]
	_fogonazo(ctx, desde, d, 2.0)
	_cono_perdigones(ctx, desde, d, float(mec.get("alcance", 4)), float(mec.get("angulo", 50)), 14)
	Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.1, 0) - d * 0.3, POLVO, 10, 2.0, 0.4, 0.1, 6.0)


## Bala perforante: una bala gruesa de escopeta (slug) con estela dorada que atraviesa la fila.
static func virote_perforante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde: Vector3 = _boca(q, ctx["dir"], 1.0, 0.6)
	_fogonazo(ctx, desde, ctx["dir"], 1.2)
	Kit.proyectil(_e(ctx), _bala(1.3), desde, desde + ctx["dir"] * float(ctx["mec"].get("alcance", 7)), 30.0, ORO, Callable(),
			0.0, Vector3.ZERO, 0.12)


## Aliento de dragón: cartuchos incendiarios; un cono de fuego y chispas que deja el suelo quemado.
static func disparo_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	var mec: Dictionary = ctx["mec"]
	var alcance := float(mec.get("alcance", 6))
	Kit.aura(q, NARANJA, 0.3, 0.3, 1.2, 0.02, 0.12)
	_tras(ctx, float(mec.get("retraso", 0.3)), func() -> void:
		if not is_instance_valid(q):
			return
		var desde: Vector3 = _boca(q, d, 1.0, 0.6)
		_fogonazo(ctx, desde, d, 2.2)
		_cono_particulas(_e(ctx), desde, d, float(mec.get("angulo", 80)), FUEGO_ESCOPETA + NARANJA, 70, alcance * 1.6, 0.6, 0.16)
		for i in 6:
			var a := deg_to_rad(lerpf(-30.0, 30.0, i / 5.0))
			var pos: Vector3 = q.global_position + d.rotated(Vector3.UP, a) * alcance * randf_range(0.5, 0.95)
			_tras(ctx, 0.15, func() -> void: Kit.marca_suelo(_e(ctx), pos, 0.4, Color(0.15, 0.1, 0.08, 0.85), 3.0, "circulo", false)))


# ---------------------------------------------------------------- dos Desert Eagle (media distancia)

## Tiro a la rodilla: un balazo bajo que deja al enemigo clavado en el lugar.
static func cepo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var manos := _manos_pistolas(q, ctx["dir"])
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 0.35, 0)
	_balazo(ctx, manos[0], hasta, Lanzador.VEL_PROYECTIL)
	_tras(ctx, float(ctx["t_impacto"]), func() -> void:
		Kit.anillo(_e(ctx), ctx["punto"], 0.2, 0.9, HIERRO + [BLANCO], 0.35, 16, 0.1))


## Lluvia de plomo: las dos pistolas disparan sin parar sobre el área; chispas y polvo en el suelo.
static func red(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = ctx["punto"]
	var mec: Dictionary = ctx["mec"]
	var radio := float(mec.get("radio", 2.5))
	var golpes := int(mec.get("golpes", 5))
	var cada := float(mec.get("cada", 0.2))
	Kit.marca_suelo(_e(ctx), p, radio, Color(1.0, 0.8, 0.3, 0.35), golpes * cada + 0.4)
	for i in golpes * 2:
		_tras(ctx, i * cada / 2.0, func() -> void:
			if not is_instance_valid(q):
				return
			var manos := _manos_pistolas(q, ctx["dir"])
			var ang := randf() * TAU
			var hasta := p + Vector3(cos(ang), 0.1, sin(ang)) * radio * sqrt(randf())
			_balazo(ctx, manos[1 - (i / 2) % 2 if _con_esqueleto(q) else i % 2], hasta, 34.0)      # el que tiene esqueleto tira con la que está bajando
			_tras(ctx, 0.12, func() -> void: Kit.estallido(_e(ctx), hasta, POLVO + [Color(1, 0.85, 0.4)], 4, 1.8, 0.25, 0.08)))


## Doble Eagle: vacía los dos cargadores en el de enfrente, una mano y la otra; caen las vainas.
static func boleadora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	for i in int(mec.get("golpes", 6)):
		_tras(ctx, float(ctx["t_impacto"]) + i * float(mec.get("cada", 0.12)) - 0.05, func() -> void:
			if not is_instance_valid(q):
				return
			var manos := _manos_pistolas(q, ctx["dir"])
			var obj: Node3D = ctx["principal"]
			var hasta: Vector3 = _pecho(obj, 1.0) if obj != null and is_instance_valid(obj) else manos[0] + ctx["dir"] * 7.0
			var k := 1 - i % 2 if _con_esqueleto(q) else i % 2
			_balazo(ctx, manos[k], hasta, 40.0)
			Kit.estallido(_e(ctx), manos[k], [ORO_C], 1, 1.5, 0.5, 0.05, 8.0))     # la vaina que salta


## Bala cegadora: bala con punta de magnesio que estalla en un destello blanco.
static func trampa_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var manos := _manos_pistolas(q, ctx["dir"])
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	_balazo(ctx, manos[1], hasta, Lanzador.VEL_PROYECTIL, 1.0, [BLANCO, Color(0.85, 0.95, 1.0)])
	_tras(ctx, float(ctx["t_impacto"]), func() -> void:
		Kit.destello(_e(ctx), hasta, Color(1, 1, 1), 2.4, 0.35)
		Kit.estallido(_e(ctx), hasta, [BLANCO, Color(0.9, 0.95, 1.0)], 18, 3.5, 0.4, 0.1))


## Danza de plomo: gira sobre sí mismo disparando las dos pistolas a todos los de alrededor.
static func campo_minado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var radio := float(mec.get("radio", 5))
	var golpes := int(mec.get("golpes", 8))
	var cada := float(mec.get("cada", 0.25))
	var m := _modelo(q)
	var r0 := m.rotation.y if m != null else 0.0
	var dur := golpes * cada
	if _con_esqueleto(q):                                # ese gira solo, con los brazos abiertos: tira con las dos cada vez que pasa por una esquina
		for i in golpes:
			_tras(ctx, 0.125 + i * cada, func() -> void:
				if is_instance_valid(q) and _con_esqueleto(q):
					var medio: Vector3 = _pecho(q, 1.0)
					for p: Vector3 in _manos_pistolas(q, ctx["dir"]):
						var hacia := Vector3(p.x - medio.x, 0.0, p.z - medio.z).normalized()
						_balazo(ctx, p, p + hacia * radio, 40.0))
		Kit.marca_suelo(_e(ctx), q.global_position, radio, Color(1.0, 0.8, 0.3, 0.25), dur + 0.3)
		return
	if m != null:
		var a := Kit.animado(q, q.global_position, dur)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			if is_instance_valid(m):
				m.rotation.y = r0 + TAU * 2.0 * f
		a.al_final = func(_n) -> void:
			if is_instance_valid(m):
				m.rotation.y = r0
	for i in golpes * 3:
		_tras(ctx, i * cada / 3.0, func() -> void:
			if not is_instance_valid(q):
				return
			var ang := TAU * 2.0 * float(i) / float(golpes * 3)
			var d := Vector3(sin(r0 + ang), 0, cos(r0 + ang))
			var lado := d.cross(Vector3.UP).normalized() * 0.2 * (1 if i % 2 == 0 else -1)
			var desde: Vector3 = _pecho(q, 1.0) + d * 0.5 + lado
			_balazo(ctx, desde, desde + d * radio, 40.0))
	Kit.marca_suelo(_e(ctx), q.global_position, radio, Color(1.0, 0.8, 0.3, 0.25), dur + 0.3)


# ---------------------------------------------------------------- fusil de francotirador (lejos)

## Mira telescópica: el láser rojo de la mira va al enemigo y le queda la cruz encima (el estado "marcado").
static func marcar_presa(ctx: Dictionary) -> void:
	var obj: Node3D = ctx["principal"]
	if obj == null:
		return
	var mira: Vector3 = ctx["quien"].vivo.punta_arma() if _con_esqueleto(ctx["quien"]) else _pecho(ctx["quien"], 1.2)
	Kit.rayo(_e(ctx), mira, _pecho(obj, 1.2), [LASER], 0.0, 0.5, 0.04, 6.0)
	Kit.destello(_e(ctx), _pecho(obj, 1.2), Color(1.0, 0.2, 0.15), 0.6, 0.2)
	if ctx["solo_visual"]:
		Kit.sobre_cabeza(obj, _g(["..X..", "..X..", "XX.XX", "..X..", "..X.."], {"X": Color(0.95, 0.2, 0.18)}, 0.12, 1), 8.0, _alto(obj) + 0.6, 0.0)


## Tiro de supresión: disparo seco del fusil; al llegar, estrellitas de aturdido.
static func aullido_de_caceria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx["principal"]
	var desde: Vector3 = _boca(q, ctx["dir"], 1.1, 0.9)
	var hasta: Vector3 = _pecho(obj, 1.0) if obj != null and is_instance_valid(obj) else desde + ctx["dir"] * 14.0
	Kit.rayo(_e(ctx), desde, hasta, [Color(1, 1, 0.85, 0.8), BLANCO], 0.0, 0.2, 0.05, 6.0)
	_balazo(ctx, desde, hasta, 60.0, 1.2)


## Culatazo: golpe corto con la culata del fusil; destello blanco y estrellitas.
static func mordisco(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx["principal"]
	var p: Vector3 = _pecho(obj, 1.0) if obj != null and is_instance_valid(obj) else _pecho(q, 1.0) + ctx["dir"] * 1.2
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.1, -0.6, 0.6, MADERA + [BLANCO], 0.18, 1.0, 1, 0.12, 1.0)
	_tras(ctx, 0.12, func() -> void:
		Kit.destello(_e(ctx), p, Color(1, 1, 0.9), 0.9, 0.15)
		Kit.estallido(_e(ctx), p, MADERA + [BLANCO], 8, 2.5, 0.3, 0.08))


## Bala de alto calibre: estampido con humo, trazo grueso y el enemigo sale despedido.
static func persecucion_salvaje(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	var desde: Vector3 = _boca(q, d, 1.1, 1.0)
	var hasta: Vector3 = desde + d * float(ctx["mec"].get("alcance", 15))
	_fogonazo(ctx, desde, d, 1.8)
	Kit.rayo(_e(ctx), desde, hasta, [Color(1, 0.85, 0.5, 0.9), BLANCO], 0.0, 0.3, 0.09, 6.0)
	Kit.proyectil(_e(ctx), _bala(1.0), desde, hasta, 60.0, [Color(1, 0.9, 0.6), BLANCO], Callable(), 0.0, Vector3.ZERO, 0.08)
	Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.1, 0) - d * 0.3, POLVO, 8, 1.8, 0.4, 0.1, 6.0)


## Tiro a la cabeza: después de apuntar (casteo), el láser se fija, estampido enorme y la bala cruza el campo.
static func jauria(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx["principal"]
	var desde: Vector3 = _boca(q, ctx["dir"], 1.1, 1.0)
	var hasta: Vector3 = (obj.global_position + Vector3(0, _alto(obj) * 0.85, 0)) if obj != null and is_instance_valid(obj) \
			else desde + ctx["dir"] * 18.0
	Kit.rayo(_e(ctx), desde, hasta, [LASER], 0.0, 0.15, 0.04, 6.0)
	_fogonazo(ctx, desde, ctx["dir"], 2.4)
	Kit.rayo(_e(ctx), desde, hasta, [Color(1, 0.95, 0.7, 0.95), BLANCO], 0.0, 0.45, 0.12, 6.0)
	var t := _balazo(ctx, desde, hasta, 70.0, 1.8, [Color(1, 0.8, 0.3), BLANCO])
	_tras(ctx, t, func() -> void:
		Kit.destello(_e(ctx), hasta, Color(1.0, 0.85, 0.4), 1.8, 0.25)
		Kit.estallido(_e(ctx), hasta, [Color(1, 0.85, 0.4), BLANCO, Color(1.0, 0.3, 0.2)], 20, 4.0, 0.4, 0.1)
		Kit.texto(_e(ctx), hasta + Vector3(0, 0.8, 0), "¡A LA CABEZA!", Color(1.0, 0.85, 0.3), 44, 1.0))


# ================================================================== ROTTWEILER

## Dos cortes rojos oscuros en V.
static func doble_hachazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.3, -1.0, 0.2, ROJO_OSC, 0.25, 1.2, 2, 0.15, 1.0)
	_tras(ctx, 0.2, func() -> void: Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.3, 1.0, -0.2, ROJO_OSC, 0.25, 1.2, 2, 0.15, -1.0))


## Remolino de hachas con chispas naranjas.
static func torbellino_de_hachas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	var r0 := m.rotation.y
	var a := Kit.animado(q, q.global_position, 0.75)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.rotation.y = r0 + TAU * 3.0 * f
	a.al_final = func(_n: Kit.Animado) -> void: m.rotation.y = r0
	for i in 3:
		_tras(ctx, i * 0.25, func() -> void:
			Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 2.1, 0.0, TAU, [HIERRO[1], ROJO_OSC[1], HIERRO[0]], 0.3, 0.9, 2, 0.15)
			Kit.estallido(_e(ctx), _pecho(q, 0.9), NARANJA + [RAYO[0]], 12, 4.5, 0.3, 0.08, 4.0, 0.2, true))


## Las hachas se ponen rojas brillantes y bajan juntas con destello rojo.
static func ejecutar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for lado in [-1, 1]:
		var a := Kit.aura(q, [Color(1.0, 0.2, 0.15), Color(1.0, 0.45, 0.3)], 0.3, 0.12, 0.6, 0.02, 0.1)
		a.get_child(0).position = Vector3(lado * 0.55, 1.2, 0.3)
	_tras(ctx, 0.22, func() -> void:
		Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.5, -1.6, 0.6, [Color(1.0, 0.25, 0.2), Color(1.0, 0.5, 0.4), BLANCO], 0.3, 0.9, 3, 0.17, PI / 2.0)
		var p: Vector3 = _pecho(ctx["principal"], 0.9) if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else _pecho(q, 0.9) + ctx["dir"] * 1.3
		Kit.destello(_e(ctx), p, Color(1.0, 0.15, 0.1, 0.75), 2.2, 0.3)
		Kit.estallido(_e(ctx), p, ROJOS + [BLANCO], 20, 4.5, 0.4, 0.14))


## Ojos rojos brillantes, vapor rojo saliendo de las orejas y aura roja.
static func rabia(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var ojos := Kit.vox([[-2, 0, 0, 1, 1, 1, Color(1.0, 0.1, 0.08)], [1, 0, 0, 1, 1, 1, Color(1.0, 0.1, 0.08)]], 0.09, false)
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(ojos)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		var d := _frente(q)
		ojos.position = d * 0.48 + Vector3(0, 1.62, 0)
		ojos.rotation.y = atan2(d.x, d.z)
		ojos.scale = Vector3.ONE * (1.0 + 0.25 * sin(f * dur * 10.0))
	for lado in [-1, 1]:
		var v := Kit.aura(q, [Color(0.9, 0.25, 0.2, 1.0), Color(1.0, 0.45, 0.4)], dur, 0.05, 0.4, 0.07, 0.1)
		v.get_child(0).position = Vector3(lado * 0.4, 1.9, 0)
	Kit.aura(q, ROJOS, dur, 0.65, 1.8, 0.06, 0.12)


## Salto con estela roja y cráter de cubitos al caer.
static func salto_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var t := float(ctx["t_impacto"])
	Kit.estela(q, _e(ctx), ROJOS, t, 0.015, 1.4, 0.16, 0.45)
	_tras(ctx, t, func() -> void:
		var p: Vector3 = q.global_position + _frente(q) * 0.6
		Kit.anillo(_e(ctx), p, 0.4, 1.9, TIERRA, 0.5, 22, 0.25, 2, 0.1, 0.6)
		Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), TIERRA + ROJOS, 24, 4.0, 0.5, 0.14, 9.0, 0.8))


## Aura roja que late como corazón y huellas rojas al caminar.
static func frenesi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var aura := Kit.aura(q, ROJOS, dur, 0.7, 1.8, 0.03, 0.13)
	var paso_a := aura.paso
	var ultimo := [q.global_position]
	aura.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		paso_a.call(n, f, dt)
		var latido := fmod(f * dur * 1.4, 1.0)
		n.scale = Vector3.ONE * (1.0 + 0.25 * maxf(0.0, sin(latido * TAU * 2.0)) * float(latido < 0.5))
		if is_instance_valid(q) and (q.global_position - ultimo[0]).length() > 0.6:
			var v: Vector3 = q.global_position - ultimo[0]
			ultimo[0] = q.global_position
			_huella(_e(ctx), q.global_position, Color(0.85, 0.15, 0.12), atan2(v.x, v.z), 1.5)


## Ondas oscuras desde la boca y los enemigos se encogen un poco.
static func grunido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var oscuro := [Color(0.2, 0.15, 0.25), Color(0.3, 0.22, 0.35)]
	for i in 3:
		_tras(ctx, i * 0.15, func() -> void: Kit.anillo(_e(ctx), q.global_position + _frente(q) * 0.5, 0.3, 4.0, oscuro, 0.6, 26, 0.16, 1, 1.4))
	for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 4.0, q):
		var vis := _modelo(o)
		var s0 := vis.scale
		var a := Kit.animado(o, o.global_position, 5.0)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			if is_instance_valid(vis):
				vis.scale = s0 * (1.0 - 0.15 * clampf(f * 20.0, 0.0, 1.0) * clampf((1.0 - f) * 10.0, 0.0, 1.0))
		a.al_final = func(_n: Kit.Animado) -> void:
			if is_instance_valid(vis):
				vis.scale = s0


## Gran respiro: aire blanco que entra y destello verde.
static func segundo_aire(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	_implosion(_e(ctx), _pecho(q, 1.3), [BLANCO, Color(0.9, 0.95, 1.0)], 40, 2.2, 0.45)
	_tras(ctx, 0.45, func() -> void:
		Kit.destello(_e(ctx), _pecho(q, 1.0), Color(0.4, 1.0, 0.45, 0.75), 2.4, 0.3)
		Kit.chispas_suben(_e(ctx), q.global_position, VERDE_CLARO, 14, 0.7, 2.2, 1.0))


## Armadura de cubos de hierro aparece sobre el cuerpo y pisadas que hacen temblar.
static func imparable(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	_cubierta(q, Color(0.55, 0.58, 0.64, 0.75), dur, 1.07)
	_implosion(_e(ctx), _pecho(q, 1.0), HIERRO, 40, 1.8, 0.35)
	var ultimo := [q.global_position]
	var a := Kit.animado(q, q.global_position, dur)
	a.paso = func(_n: Kit.Animado, _f: float, _dt: float) -> void:
		if is_instance_valid(q) and (q.global_position - ultimo[0]).length() > 0.8:
			ultimo[0] = q.global_position
			Kit.anillo(_e(ctx), q.global_position, 0.2, 1.2, POLVO, 0.35, 14, 0.12)


# ================================================================== PASTOR ALEMÁN

## Estela recta azul de la lanza con destello en la punta.
static func estocada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde: Vector3 = _pecho(q, 1.0) + ctx["dir"] * 0.4
	var punta: Vector3 = desde + ctx["dir"] * 3.0
	Kit.rayo(_e(ctx), desde, punta, AZUL, 0.0, 0.3, 0.14, 7.0)
	Kit.destello(_e(ctx), punta, Color(0.6, 0.8, 1.0, 0.85), 0.9, 0.25)
	Kit.estallido(_e(ctx), punta, [BLANCO] + AZUL, 8, 2.5, 0.25, 0.08, 0.0, 0.0)


## Media luna azul en el suelo con polvo.
static func barrido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 2.3, -PI / 2.0, PI / 2.0, AZUL, 0.35, 0.3, 3, 0.17)
	Kit.nube(_e(ctx), q.global_position + ctx["dir"] * 1.4, 1.4, POLVO, 0.7, 0.4, 14, 0.3)


## La lanza brilla blanca, vuela en línea y vuelve girando a la mano.
static func lanza_del_guardian(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo := float(ctx["mec"].get("alcance", 10))
	var lanza := Kit.vox([[0, 0, -6, 1, 1, 14, MADERA[0]], [-1, 0, 8, 3, 1, 1, ORO[0]], [0, 0, 9, 1, 1, 3, BLANCO]], 0.1)
	var brillo := Kit.aura(q, [BLANCO], 0.25, 0.4, 1.4, 0.02, 0.1)
	brillo.name = "Brillo"
	var desde: Vector3 = _pecho(q, 1.1)
	var hasta: Vector3 = desde + ctx["dir"] * largo
	var vuelta := func() -> void:
		var l2 := Kit.vox([[0, 0, -6, 1, 1, 14, MADERA[0]], [-1, 0, 8, 3, 1, 1, ORO[0]], [0, 0, 9, 1, 1, 3, BLANCO]], 0.1)
		var destino: Vector3 = _pecho(q, 1.1) if is_instance_valid(q) else desde
		Kit.proyectil(_e(ctx), l2, hasta, destino, 18.0, [BLANCO], Callable(), 0.0, Vector3(0, 16, 0))
	_tras(ctx, 0.2, func() -> void: Kit.proyectil(_e(ctx), lanza, desde, hasta, 24.0, [BLANCO, Color(0.9, 0.95, 1.0)], vuelta))


## Escudo azul translúcido une al pastor con el aliado con una línea de luz.
static func cubrir_aliado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx.get("aliado", null)
	if obj == null or obj == q:
		Kit.estallido(_e(ctx), _pecho(q, 1.0), AZUL, 10, 2.0, 0.3, 0.1)
		return
	var dur := float(ctx["mec"].get("duracion", 5))
	var a := Kit.animado(_e(ctx), Vector3.ZERO, dur)
	var cubos := []
	for i in 16:
		var c := Kit.cubo(Color(0.55, 0.75, 1.0, 0.9), 0.08)
		a.add_child(c)
		cubos.append(c)
	var escudo := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 1.1
	sm.height = 2.2
	escudo.mesh = sm
	escudo.material_override = Kit.mat(Color(0.35, 0.55, 1.0, 0.25))
	a.add_child(escudo)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(obj):
			return
		var p0 := _pecho(q, 1.1)
		var p1 := _pecho(obj, 1.1)
		for i in cubos.size():
			(cubos[i] as Node3D).global_position = p0.lerp(p1, float(i) / (cubos.size() - 1)) + Vector3(0, 0.05 * sin(f * 40.0 + i), 0)
		escudo.global_position = _pecho(obj, 1.0)


## Pared de escudos azules translúcidos al frente; las flechas rebotan.
static func muro_de_escudos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 4))
	var cajas := []
	for i in 5:
		cajas.append([i * 5 - 12, 0, 0, 4, 6, 1, Color(0.35, 0.55, 1.0, 0.5)])
		cajas.append([i * 5 - 11, 2, -1, 2, 2, 1, Color(0.75, 0.85, 1.0, 0.7)])
	var muro := Kit.vox(cajas, 0.11, false)
	(muro.get_child(0) as MultiMeshInstance3D).material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(muro)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var d := _frente(q)
		n.position = d * 1.0 + Vector3(0, 0.3, 0)
		n.rotation.y = atan2(d.x, d.z)
		n.scale = Vector3.ONE * clampf(f * dur * 6.0, 0.01, 1.0) * clampf((1.0 - f) * dur * 5.0, 0.01, 1.0)


## Bandera roja con huella de perro que se clava con un destello y ondea.
static func bandera_del_bando(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var bandera := Kit.vox([[0, 0, 0, 1, 30, 1, MADERA[0]], [0, 30, 0, 1, 1, 1, ORO[0]]], 0.09)
	var tela := Kit.vox([[0, 0, 0, 12, 8, 1, Color(0.85, 0.18, 0.16)], [4, 2, -1, 1, 1, 1, Color(0.98, 0.92, 0.8)],
			[6, 2, -1, 1, 1, 1, Color(0.98, 0.92, 0.8)], [3, 4, -1, 1, 1, 1, Color(0.98, 0.92, 0.8)], [7, 4, -1, 1, 1, 1, Color(0.98, 0.92, 0.8)],
			[4, 5, -1, 3, 2, 1, Color(0.98, 0.92, 0.8)]], 0.09)
	tela.position = Vector3(0.09, 1.95, 0)
	bandera.add_child(tela)
	var a := Kit.animado(_e(ctx), p, dur)
	a.add_child(bandera)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		var t := f * dur
		bandera.position.y = 4.0 * maxf(0.0, 1.0 - t * 5.0)
		tela.rotation.y = 0.35 * sin(t * 4.0)
		tela.scale.x = 1.0 + 0.06 * sin(t * 7.0)
	_tras(ctx, 0.2, func() -> void:
		Kit.destello(_e(ctx), p + Vector3(0, 0.4, 0), Color(1.0, 0.85, 0.4, 0.8), 1.8, 0.3)
		Kit.anillo(_e(ctx), p, 0.3, 4.0, ORO + ROJOS, 0.6, 32, 0.16)
		Kit.marca_suelo(_e(ctx), p, 4.0, Color(1.0, 0.8, 0.3, 0.15), dur - 0.2, "circulo", true, 0.2))


## Silbato con notas musicales azules y estrellitas sobre el enemigo.
static func silbato(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var silb := Kit.vox([[0, 0, 0, 2, 2, 4, PLATA[0]], [0, 2, 1, 2, 1, 1, PLATA[2]], [-1, 0, -2, 1, 1, 2, Color(0.8, 0.2, 0.2)]], 0.07)
	Kit.sobre_cabeza(q, silb, 0.6, 1.6, 0.0)
	var obj: Node3D = ctx["principal"]
	var hasta: Vector3 = _pecho(obj, 1.6) if obj != null and is_instance_valid(obj) else _pecho(q, 1.5) + ctx["dir"] * 3.0
	for i in 4:
		_tras(ctx, i * 0.08, func() -> void:
			var nota := _g(G_NOTA, {"X": AZUL[i % 3]}, 0.07, 1)
			var c := Kit.Cartel.new()
			c.add_child(nota)
			Kit.proyectil(_e(ctx), c, _pecho(q, 1.5), hasta + Vector3(0, randf_range(-0.3, 0.3), 0), 9.0, [], Callable(), 0.5))
	if ctx["solo_visual"] and obj != null:
		Kit.sobre_cabeza(obj, _g(G_ESTRELLA, {"X": RAYO[0]}, 0.06, 1), 1.5, _alto(obj) + 0.4)


## Luces azul y roja intermitentes y líneas de velocidad.
static func persecucion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var luces := Node3D.new()
	var azul := Kit.cubo(Color(0.25, 0.45, 1.0), 0.22)
	var roja := Kit.cubo(Color(1.0, 0.2, 0.15), 0.22)
	azul.position.x = -0.15
	roja.position.x = 0.15
	luces.add_child(azul)
	luces.add_child(roja)
	var s := Kit.sobre_cabeza(q, luces, 1.6, 2.4, 0.0)
	var paso_s := s.paso
	s.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		paso_s.call(n, f, dt)
		var on := fmod(f * 12.0, 1.0) < 0.5
		azul.visible = on
		roja.visible = not on
	var p := Kit.particulas(_e(ctx), Vector3.ZERO)
	p.girar = false
	p.mantener = true
	var a := Kit.animado(_e(ctx), Vector3.ZERO, 0.5)
	a.paso = func(_n: Kit.Animado, _f: float, _dt: float) -> void:
		if is_instance_valid(q):
			var lado := Vector3(ctx["dir"].z, 0, -ctx["dir"].x) * randf_range(-0.6, 0.6)
			p.agregar(q.global_position + lado + Vector3(0, randf_range(0.3, 1.8), 0) - p.global_position, -ctx["dir"] * 6.0,
					Color(1, 1, 1, 0.9), 0.08, 0.2)
	a.al_final = func(_n: Kit.Animado) -> void: p.mantener = false


## Esposas de luz azul alrededor del enemigo y un círculo azul en el suelo.
static func orden_de_arresto(ctx: Dictionary) -> void:
	var obj: Node3D = ctx["principal"]
	if obj == null:
		return
	var dur := float(ctx["mec"]["estado"]["s"])
	Kit.marca_suelo(_e(ctx), obj.global_position, 1.3, Color(0.3, 0.5, 1.0, 0.45), dur, "circulo", true, 1.0)
	var a := Kit.animado(obj, obj.global_position, dur)
	var aros := []
	for k in 2:
		var aro := Node3D.new()
		for i in 14:
			var c := Kit.cubo(Color(0.45, 0.7, 1.0), 0.1)
			var ang := TAU * i / 14.0
			c.position = Vector3(cos(ang) * 0.7, 0, sin(ang) * 0.7)
			aro.add_child(c)
		a.add_child(aro)
		aros.append(aro)
	var cadena := Kit.cubo(Color(0.6, 0.8, 1.0), 0.1)
	a.add_child(cadena)
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		n.position = Vector3.ZERO
		for k in aros.size():
			(aros[k] as Node3D).position = Vector3(0, _alto(obj) * (0.4 + 0.25 * k), 0)
			(aros[k] as Node3D).rotation.y += dt * (2.0 if k == 0 else -2.0)
		cadena.position = Vector3(0, _alto(obj) * 0.52, 0.7)
		n.scale = Vector3.ONE * clampf(f * dur * 6.0, 0.01, 1.0)


# ================================================================== HUSKY SIBERIANO (NINJA)
# Shuriken plateados, veneno de sapo verde, cortes blancos de ninjatō y humo/sombra con rojo (juego3d/habilidades/ninja.gd).

const NINJA_NEGRO := [Color(0.08, 0.07, 0.1), Color(0.16, 0.14, 0.2), Color(0.04, 0.04, 0.06)]
const NINJA_ROJO := [Color(0.85, 0.12, 0.12), Color(1.0, 0.3, 0.25), Color(0.6, 0.06, 0.08)]
const SAPO := [Color(0.36, 0.82, 0.3), Color(0.55, 0.95, 0.35), Color(0.25, 0.6, 0.22)]


static func _shuriken(tam := 0.06) -> Node3D:
	var a := Color(0.8, 0.83, 0.9)
	var f := Color(1, 1, 1)
	return Kit.vox([[-1, 0, -1, 3, 1, 3, Color(0.28, 0.29, 0.33)], [-3, 0, 0, 2, 1, 1, a], [2, 0, 0, 2, 1, 1, a],
			[0, 0, -3, 1, 1, 2, a], [0, 0, 2, 1, 1, 2, a], [-4, 0, 0, 1, 1, 1, f], [4, 0, 0, 1, 1, 1, f],
			[0, 0, -4, 1, 1, 1, f], [0, 0, 4, 1, 1, 1, f]], tam, false)


static func _tiro_shuriken(ctx: Dictionary, desde: Vector3, hasta: Vector3, al_llegar: Callable = Callable()) -> void:
	Kit.proyectil(_e(ctx), _shuriken(), desde, hasta, 18.0, [Color(0.85, 0.85, 0.9), Color(0.6, 0.6, 0.66)],
			func() -> void:
				Kit.estallido(_e(ctx), hasta, SAPO, 6, 2.0, 0.35, 0.08, 4.0)
				if al_llegar.is_valid():
					al_llegar.call(), 0.05, Vector3(0, 24, 0), 0.06)


## Cinco estrellas plateadas que giran en abanico y dejan una gotita verde de sapo al pegar.
static func abanico_de_shuriken(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde := _pecho(q, 1.1)
	var alcance := float(ctx["mec"].get("alcance", 5.4))
	var ang := float(ctx["mec"].get("angulo", 60))
	var n := int(ctx["mec"].get("shuriken", 5))
	for i in n:
		var d: Vector3 = (ctx["dir"] as Vector3).rotated(Vector3.UP, deg_to_rad(lerpf(-ang / 2.0, ang / 2.0, float(i) / maxf(1, n - 1))))
		_tras(ctx, i * 0.03, func() -> void: _tiro_shuriken(ctx, desde, desde + d * alcance))


## Bolita verde con cara de sapo que revienta en una nube verde de burbujas cuadradas.
static func bomba_de_sapo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 4))
	var radio := float(ctx["mec"].get("radio", 2.5))
	var punto: Vector3 = ctx["punto"]
	var bola := Kit.vox([[-2, -2, -2, 4, 4, 4, SAPO[0]], [-2, 1, 2, 1, 1, 1, Color(1, 1, 0.6)], [1, 1, 2, 1, 1, 1, Color(1, 1, 0.6)],
			[-1, -1, 2, 2, 1, 1, SAPO[2]]], 0.07)
	var desde := _pecho(q, 1.2)
	Kit.proyectil(_e(ctx), bola, desde, punto + Vector3(0, 0.3, 0), 12.0, SAPO, func() -> void:
		Kit.estallido(_e(ctx), punto + Vector3(0, 0.5, 0), SAPO, 24, 3.5, 0.5)
		Kit.marca_suelo(_e(ctx), punto, radio, Color(0.35, 0.8, 0.3, 0.5), dur, "circulo", false)
		Kit.nube(_e(ctx), punto + Vector3(0, 0.5, 0), radio, SAPO + [Color(0.7, 1.0, 0.55, 0.9)], dur, 1.2, 40, 0.45)
		var burbujas := Kit.animado(_e(ctx), punto, dur)
		var acum := [0.0]
		burbujas.paso = func(_n: Kit.Animado, _f: float, dt: float) -> void:
			acum[0] += dt
			if acum[0] > 0.15:
				acum[0] = 0.0
				Kit.chispas_suben(_e(ctx), punto, SAPO, 3, radio * 0.9, 1.6, 0.9, 0.1), 1.2, Vector3(6, 4, 0), 0.1)


## El ninja salta y desde el aire caen shuriken plateados sobre todos los enemigos cerca.
static func lluvia_de_mil_estrellas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var radio := float(ctx["mec"].get("radio", 5.4))
	var golpes := int(ctx["mec"].get("golpes", 12))
	var cada := float(ctx["mec"].get("cada", 0.25))
	var dur := golpes * cada + 0.3
	var m := _modelo(q)
	var salto := Kit.animado(q, q.global_position, dur)
	salto.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		if is_instance_valid(m):
			m.position.y = sin(f * PI) * 2.2
			m.rotation.y += 0.25
	salto.al_final = func(_n) -> void:
		if is_instance_valid(m):
			m.position.y = 0.0
	Kit.marca_suelo(_e(ctx), q.global_position, radio, Color(0.85, 0.88, 0.95, 0.35), dur, "circulo", false)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(q):
			_tiro_shuriken(vista_al_golpe, q.global_position + Vector3(0, 3.2, 0), o.global_position + Vector3(0, 1.0, 0))
	var vacio := func() -> Node3D: return _shuriken(0.05)
	Kit.lluvia(_e(ctx), q.global_position, radio, dur, 0.09, vacio, 6.0, 18.0)


## El ninja se vuelve una línea negra con borde rojo; los cortados quedan con un tajo blanco.
static func corte_relampago(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.estela(q, _e(ctx), NINJA_NEGRO + [NINJA_ROJO[0]], 0.5, 0.012, 1.0, 0.16, 0.45)
	var sil := Kit.silueta(_modelo(q), Color(0.06, 0.05, 0.08, 0.85))
	var a := Kit.animado(q, q.global_position, 0.45)
	a.add_child(sil)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void: n.position = Vector3.ZERO
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o):
			var p := o.global_position + Vector3(0, 1.0, 0)
			var lado := Vector3(vista_al_golpe["dir"].z, 0, -vista_al_golpe["dir"].x)
			Kit.rayo(_e(vista_al_golpe), p - lado * 0.8 + Vector3(0, 0.5, 0), p + lado * 0.8 - Vector3(0, 0.5, 0), [BLANCO, Color(0.9, 0.92, 1.0)], 0.0, 0.3, 0.1, 9.0)
			Kit.estallido(_e(vista_al_golpe), p, [BLANCO] + NINJA_ROJO, 10, 3.0, 0.3, 0.1)


## Pose de guardia con la mano en la empuñadura y un aro blanco; el corte sale como una media luna blanca.
static func iaido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 1))
	Kit.anillo(_e(ctx), q.global_position, 1.2, 1.3, [BLANCO, Color(0.85, 0.9, 1.0)], dur, 30, 0.08)
	var aro := Kit.marca_suelo(q, q.global_position, 1.3, Color(1, 1, 1, 0.55), dur, "circulo", false)
	var paso_a := aro.paso
	aro.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		paso_a.call(n, f, dt)
		n.position = Vector3.ZERO
	Kit.sobre_cabeza(q, _g(G_EXCLAMA, {"X": BLANCO}, 0.09, 1), dur, 2.8, 0.1)


## Luna llena pálida detrás; el ninja salta entre enemigos dejando medias lunas blancas.
static func danza_de_la_luna(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := int(ctx["mec"].get("golpes", 6)) * float(ctx["mec"].get("cada", 0.33)) + 0.3
	var luna := Kit.vox([[-4, -4, 0, 9, 9, 1, Color(0.95, 0.95, 0.85)], [-3, -3, -1, 7, 7, 1, Color(1, 1, 0.92)],
			[1, 1, 1, 2, 2, 1, Color(0.85, 0.85, 0.78)], [-2, -1, 1, 1, 1, 1, Color(0.85, 0.85, 0.78)]], 0.16)
	var a := Kit.animado(q, q.global_position, dur)
	var c := Kit.Cartel.new()
	c.add_child(luna)
	a.add_child(c)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3(0, 3.2, 0) - _frente(q) * 1.2
		c.scale = Vector3.ONE * clampf(f * 8.0, 0.01, 1.0) * clampf((1.0 - f) * 8.0, 0.01, 1.0)
	var m := _modelo(q)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if not is_instance_valid(o) or not is_instance_valid(q):
			return
		var v := o.global_position - q.global_position
		v.y = 0.0
		var dir := v.normalized() if v.length() > 0.05 else _frente(q)
		Kit.corte_arco(_e(vista_al_golpe), o.global_position - dir * 0.6, dir, 1.4, -1.3, 1.3, [BLANCO, Color(0.85, 0.9, 1.0)], 0.3, 1.0, 3, 0.13, randf_range(-0.6, 0.6))
		if is_instance_valid(m):
			Kit.estela(q, _e(vista_al_golpe), [Color(0.9, 0.92, 1.0), Color(0.6, 0.62, 0.7)], 0.25, 0.015, 1.0, 0.12, 0.4)


## Humo gris de cubitos y un tronco de madera donde estaba el ninja (el tronco aparece al esquivar: ninja.gd).
static func kawarimi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 5))
	Kit.nube(_e(ctx), q.global_position + Vector3(0, 0.6, 0), 0.9, HUMO, 0.6, 0.6, 14, 0.35)
	Kit.aura(q, [Color(0.75, 0.75, 0.78, 0.8), Color(0.55, 0.55, 0.6, 0.8)], dur, 0.7, 2.0, 0.12, 0.08)


## Kunai negro con cuerda roja que vuela, engancha y tira al enemigo hacia el ninja.
static func kunai_con_cuerda(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde := _pecho(q, 1.1)
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	if ctx["principal"] != null and is_instance_valid(ctx["principal"]):
		hasta = (ctx["principal"] as Node3D).global_position + Vector3(0, 1.0, 0)
	var kunai := Kit.vox([[0, 0, 0, 1, 1, 4, NINJA_NEGRO[1]], [-1, 0, 4, 3, 1, 1, Color(0.7, 0.72, 0.78)], [0, 0, 5, 1, 1, 2, Color(0.85, 0.87, 0.92)],
			[0, 0, -1, 1, 1, 1, NINJA_ROJO[0]]], 0.07)
	var raiz := Node3D.new()
	raiz.add_child(kunai)
	var t := Kit.proyectil(_e(ctx), raiz, desde, hasta, 20.0, [NINJA_ROJO[0], NINJA_ROJO[1]], Callable(), 0.0, Vector3.ZERO, 0.06)
	# la cuerda: rayo rojo del ninja al kunai mientras vuela, y después mientras jala
	var cuerda := Kit.animado(_e(ctx), desde, t + 0.4)
	var acum := [0.0]
	cuerda.paso = func(_n: Kit.Animado, f: float, dt: float) -> void:
		acum[0] += dt
		if acum[0] < 0.05 or not is_instance_valid(q):
			return
		acum[0] = 0.0
		var punta: Vector3 = desde.lerp(hasta, clampf(f * (t + 0.4) / maxf(0.05, t), 0.0, 1.0))
		if ctx["principal"] != null and is_instance_valid(ctx["principal"]) and f * (t + 0.4) > t:
			punta = (ctx["principal"] as Node3D).global_position + Vector3(0, 1.0, 0)
		Kit.rayo(_e(ctx), _pecho(q, 1.1), punta, [NINJA_ROJO[0], NINJA_ROJO[2]], 0.0, 0.07, 0.05, 10.0)


## Ojos rojos y un aura negra con humo; cada ejecución deja un sello rojo en el suelo (ninja.gd).
static func pacto_sombra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	Kit.aura(q, NINJA_NEGRO + [NINJA_ROJO[0]], dur, 0.8, 2.3, 0.04, 0.13)
	Kit.sobre_cabeza(q, _g(["XX...XX", "XXX.XXX"], {"X": NINJA_ROJO[1]}, 0.08, 1), 1.4, 2.7, 0.2)
	Kit.anillo(_e(ctx), q.global_position, 0.3, 2.5, NINJA_NEGRO + [NINJA_ROJO[0]], 0.5, 26, 0.14)
