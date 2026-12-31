extends RefCounted
## Las quince habilidades de Ninja del Husky siberiano con esqueleto (juego3d/jugador/personaje_vivo.gd). Las reglas y las medidas son las de siempre (habilidades.json y ninja.gd);
## lo que se ve es de él: todo sale del trineo que tiraba. Los shuriken son copos de nieve de acero, el veneno lo pone un sapo muy tranquilo, la cuerda es la del tiro, los
## cortes llevan escarcha y el que queda en su lugar cuando le pegan es Don Tronco, su doble de abedul, con bufanda y todo.
## Las piezas (arte3d/vivos/perro_husky_siberiano/efectos.glb) las hace herramientas/husky_siberiano_efectos.py. Las llama Recetas.dibujar.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")      # las medialunas, las grietas y las cuentas de siempre
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")      # solo cuentas: anima, _brota, _de_cara, luz_de
const BOCANADA := preload("res://juego3d/materiales/bocanada.gdshader")
const SOMBRA_VIVA := preload("res://juego3d/materiales/sombra_viva.gdshader")
const PIEZAS := "res://arte3d/vivos/perro_husky_siberiano/efectos.glb"
const RAZA := "perro_husky_siberiano"
const NINJA := ["abanico_de_shuriken", "bomba_de_sapo", "dardo_de_sapo", "niebla_toxica", "lluvia_de_mil_estrellas", "corte_relampago", "iaido", "corte_rapido", "tajo_del_viento_norte",
	"danza_de_la_luna", "kawarimi", "kunai_con_cuerda", "humo_ninja", "clones_de_sombra", "pacto_sombra"]

const HIELO := Color(0.62, 0.90, 1.0)
const FRIO := Color(0.36, 0.72, 1.0)
const VENENO := Color(0.52, 0.95, 0.30)
const ROJO := Color(1.0, 0.24, 0.22)
const LUNA := Color(1.0, 0.95, 0.80)
const NOCHE := Color(0.10, 0.12, 0.26)
const AURORA := [Color(0.30, 1.0, 0.62), Color(0.22, 0.86, 0.96), Color(0.62, 0.46, 1.0), Color(1.0, 0.42, 0.78)]
const NIEVE := [[0.0, Color(0.94, 0.98, 1.0, 0.0)], [0.12, Color(0.94, 0.98, 1.0, 0.85)], [1.0, Color(0.80, 0.90, 1.0, 0.0)]]
const ESCARCHA := [[0.0, Color(1.0, 1.0, 1.0, 1.0)], [0.4, Color(0.70, 0.93, 1.0, 1.0)], [1.0, Color(0.30, 0.62, 1.0, 0.0)]]
const BRUMA := [[0.0, Color(0.50, 0.85, 0.35, 0.0)], [0.2, Color(0.46, 0.82, 0.32, 0.55)], [1.0, Color(0.24, 0.52, 0.26, 0.0)]]
const SOMBRA := [[0.0, Color(0.10, 0.11, 0.24, 0.0)], [0.15, Color(0.11, 0.12, 0.26, 0.80)], [1.0, Color(0.22, 0.24, 0.42, 0.0)]]

static var _mallas := {}
static var _mats := {}


static func es_husky(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza) == RAZA


## Las alturas sueltas de estas recetas (el pecho, la cintura) se tomaron cuando medía 2,05: esto las lleva a su porte de ahora.
static func crece(q) -> float:
	return float(q.vivo.porte) / 1.196 if is_instance_valid(q) and is_instance_valid(q.vivo) else 1.0


static func tiene(id: String, quien) -> bool:
	return id.begins_with("husky_siberiano__") and id.get_slice("__", 1) in NINJA and es_husky(quien)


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
		return humo(0.80, Color(0.62, 1.0, 0.42, 0.55), 0.70)                      # el veneno, más claro: oscuro parecía brócoli
	if nombre.begins_with("BolaNieve"):
		return humo(0.97, Color(0.92, 0.97, 1.0, 0.60), 0.45, 1.0)                      # la nieve no puede verse gris, ni a contraluz: parecía piedra
	return humo() if nombre.begins_with("Nube") else RG.mate()


static func humo(opaco := 0.86, tinte := Color(0, 0, 0, 0), brilla := 0.36, firme := 0.0) -> ShaderMaterial:      # brilla: de noche, sin luz propia, se vería negro
	var k := "humo%.2f%s%.2f%.1f" % [opaco, tinte.to_html(), brilla, firme]
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = BOCANADA
		m.set_shader_parameter("opaco", opaco)
		m.set_shader_parameter("tinte", tinte)
		m.set_shader_parameter("brilla", brilla)
		m.set_shader_parameter("firme", firme)
		_mats[k] = m
	return _mats[k]


## Lo que es de luz de aurora: se deja ver a través. pinta: cuánto manda el tinte sobre los colores de la pieza.
static func espectro(tinte: Color, borde: Color, pinta := 0.0, cuerpo := 0.62) -> ShaderMaterial:
	var m := RG.luz_de(tinte, borde)
	m.set_shader_parameter("pinta", pinta)
	m.set_shader_parameter("cuerpo", cuerpo)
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


static func _nada() -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)


static func _esc(k: float) -> Basis:
	return Basis.from_scale(Vector3.ONE * maxf(0.001, k))


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		Leon._tras(ctx, t, f)


## Lo mismo, cuando no hay más que la escena.
static func _luego(e: Node, t: float, f: Callable) -> void:
	e.get_tree().create_timer(maxf(0.001, t)).timeout.connect(func() -> void:
		if is_instance_valid(e):
			f.call())


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Vector3(p.x, ctx["lanzador"]._suelo(p, p.y), p.z)


static func _pecho(ctx: Dictionary, lejos: float) -> Vector3:                # el pecho del que recibe; sin nadie adelante, un punto a esa distancia
	var o = ctx["principal"]
	if o != null and is_instance_valid(o):
		return Leon._pecho_de(o)
	return (ctx["quien"] as Node3D).global_position + (ctx["dir"] as Vector3) * lejos + Vector3.UP * 1.0


static func _alto(o: Node3D) -> float:
	return Leon._pecho_de(o, 1.0).y - o.global_position.y


static func _mano(q: Node3D) -> Vector3:                                    # la izquierda, con la que tira
	return q.vivo.lugar("DedosD").origin if is_instance_valid(q.vivo) else Leon._pecho_de(q)


static func _boca(q: Node3D) -> Vector3:
	return q.vivo.lugar("Cabeza").origin + (Leon._frente(q) * 0.52 + Vector3.DOWN * 0.06) * Leon._porte(q)


# ------------------------------------------------------------------ lo que suelta

## Esquirlas de hielo que saltan, rebotan una vez y se achican.
static func esquirlas(padre: Node, centro: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, dur := 1.0, nombre := "") -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.22, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.6, 1.2), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 14.0), tam * randf_range(0.40, 1.0)])
	muchas(padre, centro, nombre if nombre != "" else "Esquirla%d" % (randi() % 3), n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var cae := 2.0 * v0.y / 14.0
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.45)
		p.y = v0.y * t - 7.0 * t * t if t < cae else maxf(0.0, v0.y * 0.30 * (t - cae) - 7.0 * (t - cae) * (t - cae))
		var e: float = float(q[4]) * (1.0 - smoothstep(0.70, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * _esc(e), p + Vector3.UP * e * 0.3))


## Copos que se quedan flotando y se mecen.
static func copos(padre: Node, p: Vector3, n: int, r: float, sube := 0.7, dur := 1.4, tam := 0.20) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.7
		v.append([Vector3(cos(a), 0, sin(a)) * r * randf_range(0.35, 1.1), sube * randf_range(0.3, 1.2), randf() * TAU, tam * randf_range(0.55, 1.15)])
	muchas(padre, p, "Copito", n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var u := t / dur
		var s := 1.0 - pow(1.0 - minf(1.0, u * 2.2), 2.6)
		var pos: Vector3 = (q[0] as Vector3) * s + Vector3(0.14 * sin(t * 3.2 + float(q[2])), float(q[1]) * s - 0.35 * u * u, 0.14 * cos(t * 2.7 + float(q[2])))
		return Transform3D(Basis.from_euler(Vector3(0.6 * sin(t * 2.0 + float(q[2])), t * 1.7 + float(q[2]), 0.4)) * _esc(float(q[3]) * minf(1.0, t * 12.0) * (1.0 - smoothstep(0.70, 1.0, u))), pos))


## Nieve en polvo: la que levanta al frenar, al caer o al salir disparado.
static func polvo_nieve(padre: Node, p: Vector3, r: float, n := 14, alza := 0.4, tam := 0.6, hacia := Vector3.ZERO) -> void:
	var d := {"tex": "humo", "tapa": 0.9, "n": n, "vida": 0.8, "color": NIEVE, "tam": [tam * 0.55, tam], "curva": "crece", "forma": "anillo", "r": r * 0.35, "gira": 40.0, "freno": r * 2.0, "vel": [r * 1.0, r * 2.0]}
	if hacia == Vector3.ZERO:
		d["afuera"] = true
		d["alza"] = alza
	else:
		d["dir"] = (hacia + Vector3.UP * alza).normalized()
		d["abre"] = 34.0
	Luz.soltar(padre, p + Vector3.UP * 0.10, d)


## Bocanadas de verdad (piezas facetadas): crecen, se apartan y se achican. nombre: "Nube" (nieve), "NubeV" (veneno), "NubeO" (sombra).
static func bocanadas(padre: Node, p: Vector3, nombre: String, n: int, r: float, dur: float, tam: float, sube := 0.5) -> void:
	var v := []
	for i in n:
		var a := TAU * i / n + randf() * 0.5
		v.append([Vector3(cos(a), 0, sin(a)) * r * randf_range(0.25, 1.0), sube * randf_range(0.4, 1.3), randf() * TAU, tam * randf_range(0.65, 1.2), randf() * 0.18])
	muchas(padre, p, nombre, n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var s := maxf(0.0, t - float(q[4]) * dur)
		var u := clampf(s / (dur * 0.80), 0.0, 1.0)
		var k := (1.0 - pow(1.0 - minf(1.0, u * 3.4), 3.0)) * (1.0 - smoothstep(0.45, 1.0, u))
		return Transform3D(Basis(Vector3.UP, float(q[2]) + t * 0.6) * _esc(k * float(q[3])), (q[0] as Vector3) * (0.35 + 0.65 * (1.0 - pow(1.0 - u, 2.0))) + Vector3.UP * (0.18 + float(q[1]) * u)))


## Burbujas de veneno que suben y revientan.
static func burbujas(padre: Node, p: Vector3, n: int, r: float, dur: float, tam := 0.20, alto := 1.1) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		v.append([Vector3(cos(a), 0, sin(a)) * r * sqrt(randf()), randf(), tam * randf_range(0.45, 1.1)])
	muchas(padre, p, "Burbuja", n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var u := fposmod(t * 0.85 + float(q[1]), 1.0)
		var k := float(q[2]) * smoothstep(0.0, 0.25, u) * (1.0 + 0.5 * smoothstep(0.86, 0.94, u)) * (1.0 - smoothstep(0.94, 0.97, u)) * (1.0 - smoothstep(dur - 0.3, dur, t))
		return Transform3D(_esc(k), (q[0] as Vector3) + Vector3(0.10 * sin(t * 3.0 + i), alto * u + 0.05, 0.10 * cos(t * 2.6 + i))))


## Chispas de escarcha: un corte, un golpe con filo.
static func chispas(padre: Node, p: Vector3, n: int, rapidez: float, hacia := Vector3.ZERO, color: Array = ESCARCHA) -> void:
	Leon.chispas(padre, p, n, rapidez, color, hacia, 48.0, 0.085)


## El tajo que se le queda en el cuerpo al que recibe: una luna finita que se abre y se va.
static func marca_de_filo(e: Node, p: Vector3, d: Vector3, ang: float, largo: float, nombre := "Luna", dur := 0.34) -> void:
	var a := RG.anima(e, p, dur)
	var gi := Node3D.new()
	a.add_child(gi)
	var l := pieza(nombre)
	gi.add_child(l)
	var x := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	gi.basis = Basis(x, d.cross(x), d) * Basis(Vector3.BACK, ang)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var k := 1.0 - pow(1.0 - minf(1.0, f * 3.2), 3.0)
		l.scale = Vector3(largo * (0.55 + 0.45 * k), largo * 1.35 * k, largo) * (1.0 - smoothstep(0.55, 1.0, f) * 0.85)
		l.position.x = largo * (-0.42 + 0.20 * f)


## Un copo de acero que sale girando como sierra; donde pega se queda clavado un momento, le sale el veneno y se vuelve nieve.
static func copo(e: Node, de: Vector3, hasta: Vector3, dur: float, tam: float, al_llegar := Callable(), veneno := true, curva := Vector3.ZERO) -> void:
	var a := RG.anima(e, de, dur)
	var c := pieza("CopoAcero")
	a.add_child(c)
	var d := (hasta - de).normalized()
	var x := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	var ladea := randf_range(-0.35, 0.35)
	var cinta := Luz.cinta(e, false, 0.16, 0.035 + 0.05 * tam, Color(HIELO, 0.75))
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(hasta, f) + curva * 4.0 * f * (1.0 - f)
		c.basis = Basis(x, d.cross(x), d) * Basis(Vector3.BACK, ladea) * Basis(Vector3.RIGHT, PI * 0.5 - 0.22) * Basis(Vector3.BACK, f * dur * 34.0) * _esc(tam * minf(1.0, 0.4 + f * 6.0))
		cinta.agregar(n.global_position)
	a.al_final = func(_n) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false
		if not is_instance_valid(e) or not e.is_inside_tree():
			return
		var b := RG.anima(e, hasta - d * 0.10, 0.42)
		var c2 := pieza("CopoAcero")
		b.add_child(c2)
		c2.basis = Basis(x, d.cross(x), d) * Basis(Vector3.UP, 0.9) * _esc(tam)
		b.paso = func(_m: Node3D, f: float, _dt: float) -> void:
			c2.scale = Vector3.ONE * tam * (1.0 + 0.12 * sin(f * 46.0) * exp(-f * 7.0)) * (1.0 - smoothstep(0.62, 1.0, f))
		b.al_final = func(_m) -> void:
			if is_instance_valid(e) and e.is_inside_tree():
				copos(e, hasta, 3, 0.35, 0.25, 0.7, tam * 0.5)
		chispas(e, hasta, 6, 3.0, -d)
		if veneno:
			Luz.soltar(e, hasta, {"tex": "gotita", "tapa": 0.8, "n": 6, "vida": 0.5, "color": [[0.0, Color(0.70, 1.0, 0.40, 1.0)], [1.0, Color(0.30, 0.75, 0.20, 0.0)]], "tam": [0.10, 0.20], "r": 0.08, "vel": [0.8, 2.2], "grav": Vector3(0, -6.0, 0)})
		if al_llegar.is_valid():
			al_llegar.call()


## Dos huellas de patín que se alargan detrás de algo que pasó corriendo: su firma.
static func patines(ctx: Dictionary, de: Vector3, a_: Vector3, dur: float, color := HIELO) -> void:
	var d := a_ - de
	d.y = 0.0
	if d.length() < 0.3:
		return
	var x := d.normalized().cross(Vector3.UP) * 0.24
	for sg: float in [1.0, -1.0]:
		Luz.franja(ctx["escena"], _suelo(ctx, de + x * sg) + Vector3.UP * 0.05, _suelo(ctx, a_ + x * sg) + Vector3.UP * 0.05, 0.11, dur, Color(color, 0.85))


## Un par de ojos en lo oscuro: el celeste y el miel. Miran a la cámara, parpadean y se apagan.
static func ojos(e: Node, p: Vector3, tam: float, dur: float, atras: Node3D = null) -> Kit.Animado:
	var a := RG.anima(e, p, dur)
	var g := Node3D.new()
	a.add_child(g)
	var L := []
	for sg: float in [1.0, -1.0]:
		var o := pieza("OjoCeleste" if sg > 0.0 else "OjoMiel")
		o.position.x = sg * tam * 0.80
		g.add_child(o)
		L.append(o)
	var rel := p - atras.global_position if atras != null else Vector3.ZERO
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if atras != null and is_instance_valid(atras):
			n.global_position = atras.global_position + rel
		RG._de_cara(g)
		var t := f * dur
		var u := fmod(t + 0.3, 1.7)
		var abre := smoothstep(0.0, 0.14, t) * (1.0 - smoothstep(dur - 0.18, dur, t)) * (1.0 - 0.94 * exp(-pow((u - 1.1) / 0.06, 2.0)))
		for o: Node3D in L:
			o.scale = Vector3(tam, tam * maxf(0.02, abre), tam)
	return a


# ================================================================== VENENO DE SAPO

## Cinco copos de acero en abanico; el del medio va derecho, los demás se abren curvando.
func abanico_de_shuriken(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _mano(q)
	var al := float(ctx["mec"].get("alcance", 5.4))
	var ang := float(ctx["mec"].get("angulo", 60))
	var n := int(ctx["mec"].get("shuriken", 5))
	var d0: Vector3 = ctx["dir"]
	Luz.aro(e, de + d0 * 0.2, d0, 0.12, 0.75, 0.22, Color(HIELO, 0.9))
	Leon.arco(e, q.global_position + Vector3.UP * 1.0 * crece(q), d0, 0.9, 1.7, deg_to_rad(ang * 1.5), 0.26, Color(HIELO, 0.8), 0.0, 0.18)
	var suelo := q.global_position.y
	for i in n:
		var u := lerpf(-1.0, 1.0, float(i) / maxf(1.0, n - 1))
		var d := d0.rotated(Vector3.UP, deg_to_rad(ang * 0.5 * u))
		var a := q.global_position + d * al
		a.y = suelo + 0.95 + 0.10 * absf(u)
		for o in ctx["lanzador"]._en_cono(q.global_position, d, al, ang / n + 4.0, q):      # el que esté en su camino lo para
			a = Leon._pecho_de(o)
			break
		copo(e, de, a, maxf(0.08, de.distance_to(a) / 19.0), 0.62, Callable(), true, d0.cross(Vector3.UP) * -u * 0.10)


## Le tira el sapo del frasco. Cae sentado, se infla como si nada y canta: cada canto suelta una ola de veneno. Al final revienta la burbuja y se va de un salto.
func bomba_de_sapo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 4))
	var r := float(ctx["mec"].get("radio", 2.5))
	var de := _mano(q)
	var en := _suelo(ctx, ctx["punto"])
	var va := clampf(de.distance_to(en) / 11.0, 0.20, 0.42)
	var cam: Vector3 = -(ctx["dir"] as Vector3)
	var a := RG.anima(e, de, va)
	var s := pieza("Sapo")
	a.add_child(s)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(en, f) + Vector3.UP * 1.5 * 4.0 * f * (1.0 - f)
		s.rotation = Vector3(-f * TAU, atan2(cam.x, cam.z), 0)
		s.scale = Vector3.ONE * lerpf(0.30, 0.95, f)
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "gotita", "tapa": 0.8, "n": 14, "vida": 0.4, "dura": va, "color": [[0.0, Color(0.70, 1.0, 0.40, 1.0)], [1.0, Color(0.30, 0.75, 0.20, 0.0)]], "tam": [0.08, 0.18], "r": 0.14, "vel": [0.1, 0.6], "grav": Vector3(0, -3.0, 0)})
	_tras(ctx, va, func() -> void: _canta(ctx, en, r, dur, cam))


## El sapo sentado en el medio. late: cada cuánto canta.
static func _canta(ctx: Dictionary, en: Vector3, r: float, dur: float, mira: Vector3) -> void:
	var e: Node = ctx["escena"]
	var vive := dur + 0.55
	var a := RG.anima(e, en, vive)
	var s := pieza("Sapo")
	a.add_child(s)
	var pa := pieza("Papada")
	s.add_child(pa)
	pa.position = Vector3(0, 0.26, 0.42)
	s.rotation.y = atan2(mira.x, mira.z)
	var cantos := [0]
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * vive
		var u := fmod(t + 0.55, 1.0)                              # se infla y a fondo del segundo suelta el canto
		var infla := smoothstep(0.0, 0.72, u) * (1.0 - smoothstep(0.80, 0.98, u))
		var se_va := smoothstep(dur, vive, t)
		var ap := exp(-t * 9.0) * cos(t * 30.0) * 0.35
		s.scale = Vector3(1.0 + 0.10 * infla + ap, 1.0 - 0.07 * infla - ap, 1.0 + 0.10 * infla + ap) * 0.95 * (1.0 - 0.75 * smoothstep(0.6, 1.0, se_va))
		s.position = Vector3(0, 2.2 * sin(PI * minf(1.0, se_va * 1.15)), 0) + mira * 1.6 * se_va
		pa.scale = Vector3.ONE * maxf(0.02, 0.16 + 0.62 * infla) * (1.0 if t < dur else 0.2)
		if int(t + 0.75) > cantos[0] and t < dur:
			cantos[0] = int(t + 0.75)
			Luz.onda(e, en + Vector3.UP * 0.08, 0.4, r, 0.75, Color(VENENO, 0.75))
			bocanadas(e, en, "NubeV", 6, r * 0.85, 1.0, 0.60, 0.4)
	polvo_nieve(e, en, 0.9, 8)
	Luz.onda(e, en + Vector3.UP * 0.07, 0.3, r, 0.45, VENENO)
	Luz.marca(e, en + Vector3.UP * 0.05, r, dur, Color(0.40, 0.85, 0.25, 0.60), "anillo", 0.25)
	Luz.mancha(e, en + Vector3.UP * 0.03, r * 0.95, dur, Color(0.24, 0.55, 0.16, 0.45))
	burbujas(e, en, 16, r * 0.85, dur, 0.24)
	Luz.soltar(e, en + Vector3.UP * 0.25, {"tex": "humo", "tapa": 0.9, "n": 22, "vida": 1.3, "dura": dur - 0.6, "color": BRUMA, "tam": [0.7, 1.3], "curva": "crece", "forma": "anillo", "r": r * 0.8, "hueco": 0.0, "alza": 0.4, "vel": [0.1, 0.4]})


## Un soplido y la espina de hielo ya está clavada; el veneno sale después, sin apuro, con cara de sapo.
func dardo_de_sapo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _boca(q)
	var a_: Vector3 = _pecho(ctx, 8.0) if ctx["principal"] != null else (ctx["punto"] as Vector3) + Vector3.UP * 1.0
	var va := maxf(0.05, float(ctx["t_impacto"]))
	var d := (a_ - de).normalized()
	var a := RG.anima(e, de, va)
	var s := pieza("Dardo")
	a.add_child(s)
	s.basis = Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	var cinta := Luz.cinta(e, false, 0.22, 0.05, Color(VENENO, 0.85))
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(a_, f)
		s.basis = Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, f * va * 24.0) * _esc(0.95)
		cinta.agregar(n.global_position)
	Luz.aro(e, de + d * 0.15, d, 0.08, 0.60, 0.22, Color(1.0, 1.0, 1.0, 0.85))
	Luz.soltar(e, de + d * 0.2, {"tex": "humo", "tapa": 0.9, "n": 8, "vida": 0.4, "color": NIEVE, "tam": [0.18, 0.42], "curva": "crece", "dir": d, "abre": 14.0, "vel": [1.6, 3.4], "freno": 4.0})
	_tras(ctx, va, func() -> void:
		cinta.sigue = false
		Luz.destello(e, a_, 1.1, 0.25, Color(0.72, 1.0, 0.45, 0.9), "suave")
		chispas(e, a_, 8, 3.4, -d)
		burbujas(e, a_ - Vector3.UP * 0.3, 7, 0.40, 1.2, 0.20, 0.9)
		bocanadas(e, a_, "NubeV", 5, 0.55, 0.8, 0.42, 0.35)
		_carita(e, ctx["principal"], a_, 0.55))


## La cara del sapo que aparece encima del envenenado, infla el cachete y se va: «cuac».
static func _carita(e: Node, o, p: Vector3, tam: float) -> void:
	var a := RG.anima(e, p, 0.95)
	var s := pieza("Sapo", espectro(Color(0.60, 1.0, 0.36), Color(0.90, 1.0, 0.60), 0.35, 0.75))
	a.add_child(s)
	var al: float = _alto(o) + 0.25 if o != null and is_instance_valid(o) else 1.1
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if o != null and is_instance_valid(o):
			n.global_position = (o as Node3D).global_position + Vector3.UP * (al + 0.25 * f)
		RG._de_cara(s)
		s.scale = Vector3(1.0 + 0.16 * sin(f * 22.0) * (1.0 - f), 1.0 - 0.12 * sin(f * 22.0) * (1.0 - f), 1.0) * tam * RG._brota(f * 0.95, 0.95, 0.22, 0.28)


## Rompe el frasco: neblina de aurora verde. Adentro hay tres sapos que asoman los ojos, cantan y se esconden.
func niebla_toxica(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var en := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 2.5))
	var dur := float(ctx["mec"].get("duracion", 5))
	var de := _mano(q)
	Luz.soltar(e, de, {"tex": "gotita", "tapa": 0.8, "n": 10, "vida": 0.4, "color": [[0.0, Color(0.70, 1.0, 0.40, 1.0)], [1.0, Color(0.30, 0.75, 0.20, 0.0)]], "tam": [0.10, 0.2], "dir": ctx["dir"], "abre": 24.0, "vel": [3.0, 6.0]})
	Luz.marca(e, en + Vector3.UP * 0.05, r, dur, Color(0.42, 0.95, 0.40, 0.55), "anillo", -0.2)
	Luz.mancha(e, en + Vector3.UP * 0.03, r * 0.95, dur, Color(0.18, 0.45, 0.20, 0.42))
	Luz.onda(e, en + Vector3.UP * 0.07, 0.3, r, 0.5, VENENO)
	bocanadas(e, en, "NubeV", 9, r * 0.8, 1.1, 0.85, 0.5)
	var v := []
	for i in 11:                                                              # el banco de niebla: bocanadas grandes que dan la vuelta despacio
		var g := TAU * i / 11.0
		v.append([g, r * (0.35 + 0.55 * fmod(i * 0.618, 1.0)), 0.16 + 0.34 * fmod(i * 0.377, 1.0), 0.62 + 0.42 * fmod(i * 0.731, 1.0)])
	muchas(e, en, "NubeV", 11, dur, func(i: int, t: float) -> Transform3D:
		var w: Array = v[i]
		var g: float = float(w[0]) + t * (0.32 if i % 2 == 0 else -0.22)
		var k: float = RG._brota(t - 0.05 * i, dur - 0.05 * i, 0.5, 0.6) * float(w[3]) * (1.0 + 0.07 * sin(t * 2.3 + i))
		return Transform3D(Basis(Vector3.UP, g * 0.7) * Basis.from_scale(Vector3(k, k * 0.62, k)), Vector3(cos(g), 0, sin(g)) * float(w[1]) + Vector3.UP * (float(w[2]) + 0.05 * sin(t * 1.7 + i))), humo(0.50, Color(0.62, 1.0, 0.42, 0.50)))
	Luz.soltar(e, en + Vector3.UP * 0.35, {"tex": "humo", "tapa": 0.9, "n": 30, "vida": 1.5, "dura": dur - 0.9, "color": BRUMA, "tam": [0.9, 1.7], "curva": "crece", "forma": "anillo", "r": r * 0.85, "hueco": 0.0, "vel": [0.1, 0.35], "gira": 20.0})
	burbujas(e, en, 14, r * 0.9, dur, 0.22, 1.2)
	for i in 3:
		var g := TAU * i / 3.0 + 0.6
		var p := _suelo(ctx, en + Vector3(cos(g), 0, sin(g)) * r * 0.52)
		var a := RG.anima(e, p, dur)
		var s := pieza("Sapo")
		a.add_child(s)
		var pa := pieza("Papada")
		s.add_child(pa)
		pa.position = Vector3(0, 0.26, 0.42)
		s.rotation.y = PI * 0.5 - g
		a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
			var t := f * dur
			var u := fmod(t + i * 0.63, 1.9) / 1.9
			var sube := smoothstep(0.05, 0.20, u) * (1.0 - smoothstep(0.82, 0.96, u)) * smoothstep(0.2, 0.5, t) * (1.0 - smoothstep(dur - 0.35, dur, t))
			var canta := maxf(0.0, sin((u - 0.35) / 0.35 * PI)) if u > 0.35 and u < 0.70 else 0.0
			s.position.y = -0.62 * (1.0 - sube)
			s.scale = Vector3(1.0 + 0.06 * canta, 1.0 - 0.05 * canta, 1.0 + 0.06 * canta) * 0.72
			pa.scale = Vector3.ONE * (0.12 + 0.62 * canta)
			s.visible = sube > 0.02


## Salta girando y de cada vuelta salen copos para todos lados; arriba gira una rueda de copos y el cielo entero le ayuda.
func lluvia_de_mil_estrellas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var r := float(ctx["mec"].get("radio", 5.4))
	var golpes := int(ctx["mec"].get("golpes", 12))
	var cada := float(ctx["mec"].get("cada", 0.25))
	var dur := golpes * cada + 0.35
	var p := q.global_position
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(0.66, 0.90, 1.0, 0.55), "anillo", 0.5)
	var rueda := muchas(q, p, "CopoAcero", 9, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 9.0 + t * 7.0
		var k: float = RG._brota(t - 0.03 * i, dur, 0.25, 0.30) * 0.50
		return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, 1.25) * Basis(Vector3.BACK, t * 26.0) * _esc(k), Vector3(cos(g), 0, sin(g)) * (1.25 + 0.25 * sin(t * 5.0)) + Vector3.UP * (2.9 + 0.20 * sin(t * 3.0 + i))))
	rueda.position = Vector3.ZERO
	Luz.soltar(e, p + Vector3.UP * 3.6, {"tex": "destello", "tapa": 0.25, "n": 30, "vida": 0.9, "dura": dur - 0.5, "color": ESCARCHA, "tam": [0.08, 0.20], "forma": "anillo", "r": r * 0.7, "hueco": 0.0, "dir": Vector3.DOWN, "abre": 8.0, "vel": [2.0, 4.0]})
	var cae := []                                                             # las mil: estrellitas que caen sin parar en toda la ronda, y el rayo de luz que dejan atrás
	for i in 96:
		cae.append([randf() * TAU, r * sqrt(randf()), randf(), randf_range(0.24, 0.42), randf_range(0.42, 0.62)])
	var brillo := espectro(Color(0.86, 0.97, 1.0), Color(1, 1, 1), 0.40, 0.98)
	brillo.set_shader_parameter("realce", 1.8)
	var baja := func(i: int, t: float) -> Array:                              # dónde va cada una, y si ya le tocó salir y todavía no termina
		var s: Array = cae[i]
		var u := fposmod(t / float(s[4]) + float(s[2]), 1.0)
		var n := t - u * float(s[4])                                          # cuándo empezó a caer esta vuelta
		var g: float = float(s[0]) + floorf(t / float(s[4]) + float(s[2])) * 2.39996
		return [Vector3(cos(g), 0, sin(g)) * float(s[1]) * (0.45 + 0.55 * u) + Vector3.UP * (3.9 * (1.0 - u) + 0.08), 1.0 if n > 0.12 and n < dur - 0.75 else 0.0, u, g]
	muchas(e, p, "Copito", 96, dur, func(i: int, t: float) -> Transform3D:
		var b: Array = baja.call(i, t)
		return Transform3D(Basis(Vector3.UP, float(b[3])) * Basis(Vector3.RIGHT, 0.9) * Basis(Vector3.BACK, t * 14.0) * _esc(float(cae[i][3]) * float(b[1]) * smoothstep(0.0, 0.12, float(b[2]))), b[0]), brillo)
	muchas(e, p, "Esquirla1", 48, dur, func(i: int, t: float) -> Transform3D:
		var b: Array = baja.call(i, t)
		var k: float = float(b[1]) * smoothstep(0.05, 0.35, float(b[2])) + 0.0001
		return Transform3D(Basis.from_scale(Vector3(0.10, 1.5, 0.10) * k), (b[0] as Vector3) + Vector3.UP * 0.35), espectro(Color(0.62, 0.92, 1.0), Color(1, 1, 1), 1.0, 0.45))
	var vista := {"e": e, "q": q}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["q"]) and is_instance_valid(vista["e"]):
			var a: Vector3 = (vista["q"] as Node3D).global_position + Vector3(randf_range(-0.8, 0.8), 2.9, randf_range(-0.8, 0.8))
			var b: Vector3 = Leon._pecho_de(o) + Vector3(randf_range(-0.2, 0.2), randf_range(-0.2, 0.3), randf_range(-0.2, 0.2))
			copo(vista["e"], a, b, maxf(0.07, a.distance_to(b) / 26.0), 0.52)
	for i in golpes * 2:                                                      # los que caen en la nieve
		var g := i * 2.39996
		var d := r * sqrt(fmod(i * 0.618 + 0.13, 1.0))
		_tras(ctx, 0.10 + i * cada * 0.5, func() -> void:
			var b := _suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * d) + Vector3.UP * 0.10
			var a: Vector3 = p + Vector3(cos(g) * d * 0.30, 3.3, sin(g) * d * 0.30)
			copo(e, a, b, a.distance_to(b) / 22.0, 0.44, func() -> void: polvo_nieve(e, b, 0.35, 4, 0.5, 0.35), false))


# ================================================================== NINJATŌ

## Se deshace en nieve, y donde estaba queda la huella de dos patines hasta donde ya está parado. El corte se ve después.
func corte_relampago(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := q.global_position
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 5))
	polvo_nieve(e, de, 1.0, 14, 0.5, 0.75, -d)
	bocanadas(e, de + Vector3.UP * 0.2, "Nube", 5, 0.6, 0.6, 0.6, 0.5)
	Luz.aro(e, de + Vector3.UP * 1.0 + d * 0.4, d, 0.3, 1.5, 0.30, Color(HIELO, 0.9))
	var cintas := []
	for k in 3:                                                               # la bufanda y dos hilos de aurora, que se quedan atrás
		cintas.append(Luz.cinta(e, false, 0.42, [0.12, 0.05, 0.05][k], Color([ROJO, AURORA[0], AURORA[2]][k], 0.9)))
	var x := d.cross(Vector3.UP).normalized()
	var a := Kit.animado(e, de, 0.55)
	var huella := [de, 0]                                                     # dónde dejó la última imagen suya
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q) or f > 0.75:
			return
		var c := q.global_position
		if huella[1] < 3 and c.distance_to(huella[0]) > 1.1:
			_estampa(e, huella[0], d, huella[1], Leon._porte(q))
			huella[0] = c
			huella[1] += 1
		var on := sin(f * 21.0) * 0.12
		cintas[0].agregar(c + Vector3.UP * (1.25 + on))
		cintas[1].agregar(c + Vector3.UP * (0.75 - on) + x * 0.32)
		cintas[2].agregar(c + Vector3.UP * (1.0 + on * 0.6) - x * 0.32)
	a.al_final = func(_n) -> void:
		for c in cintas:
			if is_instance_valid(c):
				c.sigue = false
	_tras(ctx, 0.34, func() -> void:
		var h := q.global_position
		patines(ctx, de, h, 1.3)
		polvo_nieve(e, h, 0.9, 12, 0.5, 0.7, d)
		if de.distance_to(h) > 1.0:                                           # el corte, todo a lo largo
			var m := (de + h) * 0.5 + Vector3.UP * 1.0
			var hz := RG.anima(e, m, 0.34)
			var l := Luz.Haz.new(HIELO, Color(1, 1, 1))
			hz.add_child(l)
			hz.paso = func(_n: Node3D, f: float, _dt: float) -> void: l.apuntar(de + Vector3.UP * 0.85, h + Vector3.UP * 1.15, 0.10 * (1.0 - f), 1.0 - f))
	var vista := {"e": e, "d": d}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var p: Vector3 = Leon._pecho_de(o)
			marca_de_filo(vista["e"], p, vista["d"], 0.9, 1.7)
			chispas(vista["e"], p, 14, 5.0, vista["d"])
			esquirlas(vista["e"], p, 6, 2.6, 0.30, vista["d"])
			copos(vista["e"], p, 6, 0.8, 0.5)


## Se queda quieto. Un círculo de hielo se dibuja bajo sus pies y la nieve deja de caer: el que se acerque, pierde. Al segundo, corta igual.
func iaido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 1))
	var p := q.global_position
	var a := RG.anima(e, p + Vector3.UP * 0.05, dur)
	var s := pieza("Escarcha")
	a.add_child(s)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if is_instance_valid(q):
			n.global_position = q.global_position + Vector3.UP * 0.05
		s.rotation.y = 0.35 * f
		s.scale = Vector3.ONE * 2.0 * (1.0 - pow(1.0 - minf(1.0, f * 2.4), 3.0)) * (1.0 - smoothstep(0.90, 1.0, f) * 0.7)
	Luz.marca(e, p + Vector3.UP * 0.05, 2.4, dur, Color(0.75, 0.94, 1.0, 0.55), "anillo", 0.0)
	Luz.soltar(e, p + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 24, "vida": 0.8, "dura": dur - 0.2, "color": ESCARCHA, "tam": [0.06, 0.15], "forma": "anillo", "r": 2.0, "hueco": 0.4, "dir": Vector3.UP, "abre": 4.0, "vel": [0.3, 0.9]})
	var c := []
	for i in 14:
		c.append([Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * (0.7 + 1.5 * fmod(i * 0.618, 1.0)), 0.4 + 1.6 * fmod(i * 0.377, 1.0)])
	muchas(e, p, "Copito", 14, dur, func(i: int, t: float) -> Transform3D:      # copos detenidos en el aire
		var u := t / dur
		var cae := (1.0 - minf(1.0, u * 2.5)) * 0.5
		return Transform3D(Basis(Vector3.UP, i + 0.2 * t) * _esc(0.17 * smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.93, 1.0, u))), (c[i][0] as Vector3) + Vector3.UP * (float(c[i][1]) + cae)))
	_tras(ctx, dur * 0.72, func() -> void:                                     # el brillo que recorre la vaina
		if is_instance_valid(q.vivo):
			Luz.destello(e, q.vivo.lugar("Mandoble").origin, 0.9, 0.22, Color(1, 1, 1, 0.95)))


## El corte del Iaidō (lanzador.gd y ninja.gd): una sola línea, de lado a lado. contra: le pegaron y contestó.
static func corte_iaido(e: Node, q: Node3D, contra := false, o: Node3D = null) -> void:
	var d: Vector3 = Leon._frente(q)
	var c := q.global_position + Vector3.UP * 0.95 * crece(q)
	Leon.arco(e, c, d, 1.2, 3.0, 3.4, 0.36, Color(0.80, 0.96, 1.0), -0.06, 0.16, false, 1.0)
	Leon.arco(e, c + Vector3.UP * 0.02, d, 1.0, 2.6, 3.2, 0.30, Color(1.0, 1.0, 1.0), -0.06, 0.05, false, 1.0)
	Luz.destello(e, c + d * 1.2, 2.2 if contra else 1.5, 0.22, Color(1.0, 1.0, 1.0, 0.9))
	copos(e, c + d * 1.3, 12, 1.6, 0.6, 1.5, 0.22)
	polvo_nieve(e, q.global_position + d * 0.8, 1.6, 14, 0.25, 0.7)
	if contra and o != null and is_instance_valid(o):
		var p: Vector3 = Leon._pecho_de(o)
		for k in 2:
			_luego(e, 0.10 * k, func() -> void: marca_de_filo(e, p, d, 1.57 - 0.9 * k, 2.1))
		esquirlas(e, p, 12, 3.6, 0.36, d)
		chispas(e, p, 20, 6.0, d)
		Luz.relampago(e, p, Color(0.70, 0.92, 1.0), 2.4, 5.0, 0.35)


## Dos cortes en lo que otro hace uno: el segundo cruza al primero antes de que caiga la escarcha.
func corte_rapido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var cada := float(ctx["mec"].get("cada", 0.15))
	for k in 2:
		_tras(ctx, k * cada, func() -> void:
			var d := Leon._frente(q)
			var c := q.global_position + Vector3.UP * (0.92 + 0.12 * k) * crece(q)
			Leon.arco(e, c, d, 0.9, 2.05, 2.3, 0.24, HIELO, 0.55 if k == 0 else -0.60, 0.26, k == 1)
			var p := _pecho(ctx, 1.4)
			marca_de_filo(e, p, d, 0.75 if k == 0 else -0.75, 1.35)
			chispas(e, p, 9, 4.2, d)
			copos(e, p, 4, 0.7, 0.35, 0.9, 0.18))


## Baja la espada y sopla el norte: una medialuna de viento con nieve, y detrás el hielo que va saliendo del suelo en abanico.
func tajo_del_viento_norte(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 4))
	var ang := deg_to_rad(float(ctx["mec"].get("angulo", 100)))
	var p := q.global_position
	var c := p + Vector3.UP * 0.75
	Leon.arco(e, c, d, 1.0, al, ang * 1.05, 0.46, Color(0.55, 0.86, 1.0), 0.0, 0.34, false, 1.0, false, 0.30)
	Leon.arco(e, c + Vector3.UP * 0.25, d, 0.9, al * 0.86, ang * 0.95, 0.40, Color(1.0, 1.0, 1.0), 0.10, 0.12)
	var L := []
	for fila in 3:
		var r := al * (0.38 + 0.27 * fila)
		var n := 3 + fila * 2
		for i in n:
			var g := lerpf(-0.44, 0.44, (i + 0.5) / n) * ang + randf_range(-0.05, 0.05)
			var h := d.rotated(Vector3.UP, g)
			L.append([_suelo(ctx, p + h * r) - p, h, (0.55 + 0.16 * fila) * randf_range(0.8, 1.2), 0.04 + 0.055 * fila])
	for m in 3:
		var suyas := L.filter(func(w: Array) -> bool: return L.find(w) % 3 == m)
		muchas(e, p, "Carambano%d" % m, suyas.size(), 1.5, func(i: int, t: float) -> Transform3D:
			var w: Array = suyas[i]
			var s := t - float(w[3])
			var k: float = RG._brota(s, 1.5 - float(w[3]), 0.13, 0.40) * float(w[2])
			var h: Vector3 = w[1]
			return Transform3D(Basis(Vector3.UP, atan2(h.x, h.z)) * Basis(Vector3.RIGHT, 0.30) * Basis.from_scale(Vector3(k, maxf(0.001, k * 1.05), k)), w[0]))
	Luz.soltar(e, c + d * 0.5, {"tex": "humo", "tapa": 0.85, "n": 26, "vida": 0.7, "color": NIEVE, "tam": [0.5, 1.2], "curva": "crece", "dir": d, "abre": rad_to_deg(ang) * 0.42, "vel": [al * 1.2, al * 2.0], "freno": al * 1.6, "gira": 60.0})
	Luz.soltar(e, c + d * 0.4, {"tex": "trazo", "larga": 6.0, "tapa": 0.4, "n": 26, "vida": 0.45, "color": ESCARCHA, "tam": [0.05, 0.11], "dir": d, "abre": rad_to_deg(ang) * 0.42, "vel": [al * 1.8, al * 3.0]})
	copos(e, c + d * al * 0.55, 14, al * 0.45, 0.8, 1.7, 0.24)
	_tras(ctx, 1.08, func() -> void:
		for w in L:
			if randf() < 0.5:
				esquirlas(e, p + (w[0] as Vector3) + Vector3.UP * 0.25, 2, 1.8, 0.26, Vector3.ZERO, 0.7))


## Sale la luna del norte detrás de él (los cráteres son una huella), y él aparece de un enemigo en otro dejando medialunas.
func danza_de_la_luna(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var golpes := int(ctx["mec"].get("golpes", 6))
	var cada := float(ctx["mec"].get("cada", 0.33))
	var dur := golpes * cada + 0.45
	var r := float(ctx["mec"].get("radio", 5))
	var p := q.global_position
	var fr := Leon._frente(q)
	var a := RG.anima(e, p + Vector3.UP * 3.1 - fr * 1.6, dur)
	var l := pieza("LunaLlena")
	a.add_child(l)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		RG._de_cara(l)
		n.global_position = p + Vector3.UP * (2.2 + 1.1 * smoothstep(0.0, 0.35, t)) - fr * 1.6
		l.basis = l.basis.orthonormalized() * Basis(Vector3.BACK, 0.10 * sin(t * 1.2)) * _esc(2.5 * RG._brota(t, dur, 0.35, 0.30))
	Luz.destello(e, p + Vector3.UP * 3.2 - fr * 1.7, 4.6, dur * 0.9, Color(1.0, 0.95, 0.80, 0.40), "suave")
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(1.0, 0.95, 0.80, 0.38), "anillo", 0.3)
	Luz.soltar(e, p + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 30, "vida": 1.0, "dura": dur - 0.5, "color": [[0.0, Color(1.0, 0.98, 0.86, 0.0)], [0.2, Color(1.0, 0.96, 0.82, 0.95)], [1.0, Color(0.70, 0.80, 1.0, 0.0)]], "tam": [0.07, 0.17], "forma": "anillo", "r": r * 0.8, "hueco": 0.0, "dir": Vector3.UP, "abre": 6.0, "vel": [0.6, 1.6]})
	var vista := {"e": e, "q": q, "k": 0}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if not is_instance_valid(o) or not is_instance_valid(vista["q"]) or not is_instance_valid(vista["e"]):
			return
		var h: Vector3 = o.global_position - (vista["q"] as Node3D).global_position
		h.y = 0.0
		h = h.normalized() if h.length() > 0.05 else Leon._frente(vista["q"])
		var k: int = vista["k"]
		vista["k"] = k + 1
		var c: Vector3 = Leon._pecho_de(o)
		Leon.arco(vista["e"], c - h * 0.9, h, 0.9, 1.75, 2.5, 0.34, LUNA, [0.7, -0.7, 0.0][k % 3], 0.34, k % 2 == 1)
		marca_de_filo(vista["e"], c, h, [0.8, -0.8, 1.57][k % 3], 1.6)
		chispas(vista["e"], c, 8, 4.0, h, [[0.0, Color(1, 1, 1, 1)], [0.4, Color(1.0, 0.95, 0.78, 1)], [1.0, Color(0.6, 0.7, 1.0, 0)]])
	for k in golpes:                                                          # y si no hay nadie, igual baila
		_tras(ctx, 0.05 + k * cada, func() -> void:
			var g := k * 2.1
			var h := Vector3(sin(g), 0, cos(g))
			Leon.arco(e, q.global_position + Vector3.UP * 0.9 * crece(q), h, 0.9, 1.9, 2.6, 0.30, Color(0.86, 0.94, 1.0), 0.5 * (1 - 2 * (k % 2)), 0.22, k % 2 == 0, 0.7)
			polvo_nieve(e, q.global_position, 0.7, 5, 0.3, 0.45))


# ================================================================== SOMBRA

## Se guiña con Don Tronco: por cinco segundos, al que le peguen no va a ser él. El tronco da vueltas a su alrededor, muy serio, listo para el cambio.
func kawarimi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 5))
	var lz = ctx["lanzador"]
	var mio := not bool(ctx["solo_visual"])
	bocanadas(e, q.global_position + Vector3.UP * 0.2, "Nube", 6, 0.8, 0.7, 0.55, 0.7)
	var a := RG.anima(q, q.global_position, dur)
	var tr := pieza("Tronco", espectro(Color(0.80, 0.94, 1.0), Color(0.75, 0.95, 1.0), 0.10, 0.80))
	a.add_child(tr)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		var t := f * dur
		if mio and t > 0.4 and not lz.mejoras.has("kawarimi"):                # ya hubo cambio
			n.queue_free()
			return
		var g := t * 2.6
		tr.position = Vector3(cos(g) * 1.05, 0.75 + 0.14 * sin(t * 3.4), sin(g) * 1.05)
		tr.rotation = Vector3(0.10 * sin(t * 3.0), PI * 0.5 - g, 0.18 * sin(t * 2.2))
		tr.scale = Vector3.ONE * 0.62 * RG._brota(t, dur, 0.30, 0.35)
	Luz.soltar_en(a, Vector3.UP * 0.3, {"tex": "humo", "tapa": 0.9, "n": 12, "vida": 0.8, "dura": dur - 0.6, "color": NIEVE, "tam": [0.25, 0.55], "curva": "crece", "forma": "anillo", "r": 0.7, "vel": [0.1, 0.4]})


## El cambio (ninja.gd, al recibir el golpe): puf, y ahí está Don Tronco con su bufanda, aguantándose. Un segundo después revienta en astillas y copos.
static func don_tronco(e: Node, donde: Vector3, mira: Vector3, espera: float, r: float) -> void:
	bocanadas(e, donde + Vector3.UP * 0.35, "Nube", 8, 0.75, 0.8, 0.75, 0.8)
	polvo_nieve(e, donde, 1.0, 14, 0.7, 0.8)
	var a := RG.anima(e, donde, espera)
	var tr := pieza("Tronco")
	a.add_child(tr)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * espera
		var cae := minf(1.0, t / 0.16)
		var ap := exp(-maxf(0.0, t - 0.16) * 9.0) * cos(maxf(0.0, t - 0.16) * 26.0) * float(t > 0.16)
		var sufre := smoothstep(0.45, 1.0, f)                                 # se infla y tiembla: no era tan buen plan
		tr.position = Vector3(0.05 * sufre * sin(t * 70.0), 0.55 * (1.0 - cae * cae), 0.05 * sufre * cos(t * 63.0))
		tr.rotation = Vector3(0, atan2(mira.x, mira.z), 0.10 * ap + 0.05 * sufre * sin(t * 44.0))
		tr.scale = Vector3(1.0 + 0.14 * ap + 0.24 * sufre, 1.0 - 0.16 * ap + 0.06 * sufre, 1.0 + 0.14 * ap + 0.24 * sufre) * 1.15
	a.al_final = func(_n) -> void:
		if not is_instance_valid(e) or not e.is_inside_tree():
			return
		var c := donde + Vector3.UP * 0.5
		for i in 4:
			esquirlas(e, c, 5, 4.6, 0.95, Vector3.ZERO, 1.2, "Astilla%d" % i)
		esquirlas(e, c, 8, 3.8, 0.34)
		copos(e, c, 12, r * 0.8, 0.9, 1.6, 0.24)
		bocanadas(e, donde, "Nube", 7, r * 0.6, 0.7, 0.8, 0.5)
		Luz.onda(e, donde + Vector3.UP * 0.07, 0.3, r, 0.42, Color(0.85, 0.96, 1.0, 0.95))
		Luz.destello(e, c, 2.6, 0.25, Color(1.0, 0.96, 0.86, 0.95))
		Luz.relampago(e, c, Color(0.90, 0.96, 1.0), 2.2, 5.0, 0.35)
		var b := RG.anima(e, c, 1.9)                                          # la bufandita baja planeando
		var bu := pieza("Bufandita")
		b.add_child(bu)
		b.paso = func(_m: Node3D, f: float, _dt: float) -> void:
			var t := f * 1.9
			bu.position = Vector3(0.30 * sin(t * 3.2), 1.5 * (1.0 - pow(1.0 - minf(1.0, f * 4.0), 2.0)) - 2.0 * maxf(0.0, f - 0.2), 0.20 * cos(t * 2.4))
			bu.rotation = Vector3(0.5 * sin(t * 4.0), t * 1.6, 0.6 * sin(t * 3.2))
			bu.scale = Vector3.ONE * 1.1 * (1.0 - smoothstep(0.86, 1.0, f))


## El kunai con la cuerda del tiro: se clava, la cuerda se tensa y él tira como tiraba el trineo.
func kunai_con_cuerda(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _mano(q)
	var o = ctx["principal"]
	var a_: Vector3 = _pecho(ctx, 8.0) if o != null else (ctx["punto"] as Vector3) + Vector3.UP * 1.0
	var va := maxf(0.08, de.distance_to(a_) / 20.0)
	var jala := 0.42
	var dur := va + jala
	var a := RG.anima(e, de, dur)
	var k := pieza("Kunai")
	a.add_child(k)
	var n := 16
	var punta := [de]
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var p: Vector3 = de.lerp(a_, minf(1.0, t / va))
		if t > va and o != null and is_instance_valid(o):
			p = Leon._pecho_de(o)
		elif t > va:
			p = a_.lerp(_mano(q) if is_instance_valid(q) else de, smoothstep(0.0, 1.0, (t - va) / jala))
		punta[0] = p
		var d := (a_ - de).normalized()
		k.global_position = p
		k.basis = Basis.looking_at(-d, Vector3.UP) * Basis(Vector3.BACK, t * 20.0 * float(t < va)) * _esc(1.0)
	muchas(e, de, "Eslabon", n, dur, func(i: int, t: float) -> Transform3D:      # la cuerda, de su mano al kunai: suelta mientras vuela, tirante cuando jala
		var m: Vector3 = _mano(q) if is_instance_valid(q) else de
		var h: Vector3 = punta[0]
		var x := (h - m).cross(Vector3.UP).normalized()
		var floja := 0.34 * (1.0 - smoothstep(va * 0.7, va + 0.08, t))
		var en := func(u: float) -> Vector3: return m.lerp(h, u) + (x * sin(u * 13.0 - t * 30.0) + Vector3.UP * cos(u * 11.0 - t * 26.0) * 0.6) * floja * sin(PI * u) - Vector3.UP * 0.25 * floja * sin(PI * u)
		var p0: Vector3 = en.call(float(i) / n)
		var p1: Vector3 = en.call(float(i + 1) / n)
		var l := p0.distance_to(p1)
		if l < 0.004 or t > dur - 0.02:
			return _nada()
		var d := (p1 - p0) / l
		return Transform3D(Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(0.95, 0.95, l * 1.04)), (p0 + p1) * 0.5 - de))
	_tras(ctx, va, func() -> void:
		chispas(e, a_, 8, 3.6, (de - a_).normalized())
		Luz.destello(e, a_, 0.9, 0.2, Color(1.0, 0.70, 0.62, 0.9))
		if o != null and is_instance_valid(o):
			patines(ctx, (o as Node3D).global_position, q.global_position.lerp((o as Node3D).global_position, 0.45), 0.9, Color(0.90, 0.97, 1.0)))


## Revienta una bola de nieve sucia de hollín: humo tupido, y adentro, dos ojos que miran para todos lados.
func humo_ninja(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 3))
	var dur := float(ctx["mec"].get("duracion", 3))
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.40, Color(0.70, 0.80, 1.0, 0.9))
	bocanadas(e, p, "NubeO", 9, r * 0.6, 0.9, 1.1, 0.8)
	var v := []
	for i in 17:
		var g := i * 2.39996
		v.append([g, r * sqrt((i + 0.4) / 17.0) * 0.92, 0.20 + 0.95 * fmod(i * 0.618, 1.0) * (1.0 - 0.45 * i / 17.0), 0.85 + 0.5 * fmod(i * 0.377, 1.0)])
	for m in 2:
		muchas(e, p, ["NubeO", "Nube"][m], 9 - m, dur, func(i: int, t: float) -> Transform3D:
			var w: Array = v[i * 2 + m]
			var g: float = float(w[0]) + 0.25 * t * (1 - 2 * (i % 2))
			var k: float = RG._brota(t - 0.012 * i, dur - 0.012 * i, 0.30, 0.65) * float(w[3]) * (1.0 + 0.06 * sin(t * 2.6 + i))
			return Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3(k, k * 0.80, k)), Vector3(cos(g), 0, sin(g)) * float(w[1]) * smoothstep(-0.2, 0.35, t) + Vector3.UP * (float(w[2]) + 0.06 * sin(t * 1.9 + i))))
	Luz.soltar(e, p + Vector3.UP * 0.4, {"tex": "humo", "tapa": 0.95, "n": 34, "vida": 1.1, "dura": dur - 0.7, "color": SOMBRA, "tam": [1.0, 1.9], "curva": "crece", "forma": "anillo", "r": r * 0.85, "hueco": 0.0, "alza": 0.5, "vel": [0.2, 0.6], "gira": 30.0})
	for i in 5:
		var g := i * 2.5 + 0.4
		_tras(ctx, 0.25 + 0.42 * i, func() -> void: ojos(e, p + Vector3(cos(g) * r * 0.55, 1.0 + 0.35 * sin(i * 2.0), sin(g) * r * 0.55), 0.19, 0.75))


## Cuatro sombras suyas saltan del suelo, una por lado, y cada una deja su corte. La última se queda un segundo de más, presumiendo.
func clones_de_sombra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var golpes := int(ctx["mec"].get("golpes", 4))
	var cada := float(ctx["mec"].get("cada", 0.2))
	var o = ctx["principal"]
	var c0: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else q.global_position + (ctx["dir"] as Vector3) * 3.0
	Luz.mancha(e, _suelo(ctx, c0) + Vector3.UP * 0.03, 1.8, golpes * cada + 0.5, Color(0.06, 0.07, 0.18, 0.65))
	bocanadas(e, q.global_position, "NubeO", 5, 0.7, 0.6, 0.5, 0.6)
	for k in golpes:
		_tras(ctx, maxf(0.0, k * cada - 0.10), func() -> void:
			var c: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else c0
			var g := TAU * k / golpes + 0.7
			var h := Vector3(sin(g), 0, cos(g))
			_sombra(e, _suelo(ctx, c + h * 2.1), _suelo(ctx, c - h * 1.7), 0.48 if k < golpes - 1 else 1.15, k, Leon._porte(q), k == golpes - 1)
			_tras(ctx, 0.12, func() -> void:
				var p: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else c + Vector3.UP
				marca_de_filo(e, p, -h, 0.8 - 0.8 * (k % 3), 1.5, "LunaA")
				chispas(e, p, 8, 4.0, -h, [[0.0, Color(1, 1, 1, 1)], [0.4, Color(0.50, 0.95, 0.90, 1)], [1.0, Color(0.40, 0.30, 0.95, 0)]])
				Leon.arco(e, p - Vector3.UP * 0.1 + h * 0.7, -h, 0.8, 1.6, 2.2, 0.26, AURORA[k % 4], 0.5 * (1 - 2 * (k % 2)), 0.30, k % 2 == 0)))


## Una sombra: él mismo, de noche y con el borde de aurora, a mitad de un tajo. Sale del suelo, cruza de un lado al otro y se deshace.
static func _sombra(e: Node, de: Vector3, a_: Vector3, dur: float, k: int, porte: float, ultima := false) -> void:
	var a := RG.anima(e, de, dur)
	var g := Node3D.new()
	a.add_child(g)
	var d := (a_ - de).normalized()
	g.rotation.y = atan2(d.x, d.z)
	var m := de_noche(AURORA[k % 4])
	var poses: Array[MeshInstance3D] = []
	for n in ["Sombra" + "ABC"[k % 3], "SombraD"] if ultima else ["Sombra" + "ABC"[k % 3]]:
		var s := pieza(n, m)
		g.add_child(s)
		poses.append(s)
	var cinta := Luz.cinta(e, false, 0.30, 0.10, Color(AURORA[k % 4], 0.85))
	bocanadas(e, de, "NubeO", 4, 0.5, 0.5, 0.5, 0.4)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := smoothstep(0.0, 0.26, t)
		n.global_position = de.lerp(a_, u) + Vector3.UP * 0.42 * sin(PI * u)
		var sale := smoothstep(0.0, 0.07, t)
		g.scale = Vector3(0.7 + 0.3 * sale, sale, 0.7 + 0.3 * sale) * porte
		if poses.size() > 1:                                                 # la última se queda un segundo de más, presumiendo
			poses[0].visible = t < 0.34
			poses[1].visible = t >= 0.34
			g.rotation.y = atan2(d.x, d.z) + PI * smoothstep(0.28, 0.42, t)
		m.set_shader_parameter("abre", smoothstep(0.62, 1.0, f))
		if u < 1.0:
			cinta.agregar(n.global_position + Vector3.UP * 0.95 * porte - d * 0.2)
	a.al_final = func(_n) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false


## Su figura hecha de noche, con el contorno de aurora.
static func de_noche(borde: Color, alfa := 1.0, suyo := 0.35) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SOMBRA_VIVA
	m.set_shader_parameter("borde", borde)
	m.set_shader_parameter("alfa", alfa)
	m.set_shader_parameter("suyo", suyo)
	return m


## Lo que queda de él donde ya no está: su imagen corriendo, que se borra.
static func _estampa(e: Node, p: Vector3, d: Vector3, k: int, porte: float) -> void:
	var a := RG.anima(e, p, 0.42)
	var m := de_noche(AURORA[k % 4], 0.62, 0.55)
	var s := pieza("SombraE", m)
	a.add_child(s)
	s.rotation.y = atan2(d.x, d.z)
	s.scale = Vector3.ONE * porte
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		m.set_shader_parameter("alfa", 0.62 * (1.0 - smoothstep(0.35, 1.0, f)))


## Firma con la pata: el sello queda en la nieve, se le apagan los colores y detrás de él se para el lobo que lleva adentro.
func pacto_sombra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var dur := float(ctx["mec"].get("duracion", 6))
	var k := Leon._porte(q)
	var fr := Leon._frente(q)
	var s := RG.anima(e, p + Vector3.UP * 0.06, 1.6)
	var hu := pieza("Huella", espectro(ROJO, Color(1.0, 0.70, 0.55), 1.0, 0.95))
	s.add_child(hu)
	hu.rotation.y = atan2(fr.x, fr.z)
	s.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		hu.scale = Vector3.ONE * 2.6 * (1.0 + 0.5 * exp(-f * 22.0)) * (1.0 - 0.3 * smoothstep(0.8, 1.0, f))
		(hu.material_override as ShaderMaterial).set_shader_parameter("alfa", minf(1.0, f * 14.0) * (1.0 - smoothstep(0.6, 1.0, f)))
	Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 2.6, 0.5, Color(ROJO, 0.9))
	bocanadas(e, p, "NubeO", 8, 1.1, 0.9, 0.8, 0.9)
	var m := espectro(Color(0.14, 0.16, 0.38), Color(0.55, 0.42, 1.0), 0.85, 0.85)
	var a := RG.anima(e, p, 2.0)
	var g := Node3D.new()
	a.add_child(g)
	g.rotation.y = atan2(fr.x, fr.z)
	var cab := pieza("LoboCab2", m)
	g.add_child(cab)
	for sg: float in [1.0, -1.0]:
		var o := pieza("OjoCeleste" if sg > 0.0 else "OjoMiel")
		cab.add_child(o)
		o.position = Vector3(sg * 0.140, 0.085, 0.17)
		o.rotation.y = sg * 0.5
		o.scale = Vector3(0.09, 0.07, 0.09)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if is_instance_valid(q):
			n.global_position = q.global_position
		var t := f * 2.0
		cab.position = Vector3(0, 1.4 + 0.9 * smoothstep(0.0, 0.4, t), -0.75) * k
		cab.rotation.x = -0.30 * smoothstep(0.5, 0.9, t) * (1.0 - smoothstep(1.3, 1.6, t))
		cab.scale = Vector3.ONE * 2.1 * k * (0.4 + 0.6 * smoothstep(0.0, 0.35, t))
		m.set_shader_parameter("abre", smoothstep(0.72, 1.0, f))
	var h := Luz.soltar(q, q.global_position + Vector3.UP * 0.9 * crece(q), {"tex": "humo", "tapa": 0.95, "n": 22, "vida": 0.9, "dura": dur, "color": SOMBRA, "tam": [0.35, 0.8], "curva": "crece", "forma": "anillo", "r": 0.42 * crece(q), "dir": Vector3.UP, "abre": 20.0, "vel": [0.5, 1.2]})
	h.local_coords = false
	Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.3, "n": 12, "vida": 1.0, "dura": dur, "color": [[0.0, Color(1.0, 0.35, 0.30, 0.0)], [0.2, Color(1.0, 0.35, 0.30, 0.95)], [1.0, Color(0.55, 0.30, 1.0, 0.0)]], "tam": [0.06, 0.14], "forma": "anillo", "r": 0.6 * crece(q), "dir": Vector3.UP, "abre": 6.0, "vel": [0.8, 1.6]})


# ================================================================== EL GOLPE DE SIEMPRE

## De lejos, el copo: sale de su mano y tarda lo mismo que siempre. brillo: los colores de la rareza de su arma. -1 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable) -> float:
	if not q.vivo.con_arma:
		return -1.0
	var de := _mano(q)
	var t := maxf(0.05, desde.distance_to(hasta) / rapidez)
	copo(e, de, hasta, t, 0.56, al_llegar)
	if not brillo.is_empty():
		Luz.destello(e, de, 0.5, 0.16, Color(brillo[0], 0.9))
	return t


## Al que le gruñeron se le escapa una gota: la gota y un temblor chico.
static func _carita_de_susto(e: Node, o: Node3D) -> void:
	var al := _alto(o)
	Luz.soltar(o, o.global_position + Vector3.UP * al, {"tex": "gotita", "tapa": 1.0, "n": 5, "vida": 0.7, "color": Luz.GOTA, "tam": [0.12, 0.22], "r": 0.25, "dir": Vector3.UP, "abre": 50.0, "vel": [1.2, 2.2], "grav": Vector3(0, -5.0, 0)})
	Luz.aro(e, o.global_position + Vector3.UP * al * 0.6, Vector3.UP, 0.8, 0.35, 0.45, Color(0.70, 0.82, 1.0, 0.8))


## Una marca de veneno de sapo: un sapito que salta y se le queda mirando.
static func marca_de_sapo(e: Node, o: Node3D) -> void:
	var c: Vector3 = Leon._pecho_de(o)
	burbujas(e, c, 6, 0.6, 0.6, 0.22, 1.4)
	Luz.destello(e, c, 0.8, 0.18, Color(0.62, 1.0, 0.45, 0.85))


## Con cinco, todos los sapos cantan a la vez.
static func estalla_el_veneno(e: Node, o: Node3D) -> void:
	var c: Vector3 = Leon._pecho_de(o)
	var p := o.global_position
	bocanadas(e, p + Vector3.UP * 0.3, "NubeV", 9, 1.2, 0.95, 0.85, 1.1)
	burbujas(e, c, 16, 1.5, 0.9, 0.30, 2.4)
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 2.0, 0.42, Color(0.62, 1.0, 0.42))
	Luz.destello(e, c, 2.4, 0.28, Color(0.72, 1.0, 0.50, 0.95), "suave")
	muchas(e, c, "Sapo", 5, 0.85, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 5.0
		var u := t / 0.85
		return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, -u * 5.0) * _esc(0.62 * smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.75, 1.0, u))), Vector3(cos(g), 0, sin(g)) * 1.7 * u + Vector3.UP * (2.4 * u - 3.4 * u * u)))


## Pacto de sombra: el que estaba en las últimas no ve el corte; ve dos ojos.
static func ejecuta(e: Node, q: Node3D, o: Node3D) -> void:
	var c: Vector3 = Leon._pecho_de(o)
	var d := (c - q.global_position) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.05 else Leon._frente(q)
	Luz.mancha(e, o.global_position + Vector3.UP * 0.03, 1.1, 1.2, Color(0.05, 0.04, 0.12, 0.7))
	ojos(e, c + Vector3.UP * 0.9, 0.22, 0.9)
	for k in 2:
		_luego(e, 0.07 * k, func() -> void: marca_de_filo(e, c, d, 0.8 - 1.6 * k, 2.0))
	esquirlas(e, c, 8, 3.4, 0.34, d)
