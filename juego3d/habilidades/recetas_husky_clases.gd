extends RefCounted
## El Husky siberiano con esqueleto de Brujo y de Berserker: sus treinta habilidades y lo que tiran con el golpe de siempre. Las reglas son las de habilidades.json; lo que se ve es de él.
## El Brujo no lanza maldiciones: se le escapan secretos. Lo que guarda en el frasco es la aurora, y a la que acuden es a la manada que tiraba el trineo con él. El Berserker es el que
## nunca aprendió a frenar: hielo que revienta, las dos planchas del freno convertidas en hachas, y una nieve que no alcanza a asentarse.
## Las piezas son las de recetas_husky.gd. Las llama Recetas.dibujar.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const RG := preload("res://juego3d/habilidades/recetas_golden.gd")
const HU := preload("res://juego3d/habilidades/recetas_husky.gd")
const BRUJO := ["orbe_sombrio", "garras_del_abismo", "rayo_oscuro", "vacio", "eclipse", "maldicion_de_pulgas", "mirada_de_piedra", "mal_de_ojo", "plaga", "maldicion_ancestral",
	"hueso_fantasma", "sello_de_piedra", "espiritu_guardian", "aullido_fantasma", "manada_espectral"]
const BERSERKER := ["doble_hachazo", "torbellino_de_hachas", "hachazo_de_lado", "hacha_voladora", "ejecutar", "rabia", "salto_furioso", "cabezazo", "pisoton_furioso", "frenesi",
	"grunido", "segundo_aire", "rugido_de_reto", "aguante_de_hierro", "imparable"]
const HIELO := HU.HIELO
const FRIO := HU.FRIO
const AURORA := HU.AURORA
const FURIA := Color(1.0, 0.30, 0.24)
const LUCES := [[0.0, Color(0.40, 1.0, 0.75, 0.0)], [0.2, Color(0.36, 0.96, 0.86, 0.95)], [0.6, Color(0.52, 0.56, 1.0, 0.8)], [1.0, Color(0.95, 0.40, 0.80, 0.0)]]
const RABIA := [[0.0, Color(1.0, 0.62, 0.50, 0.0)], [0.15, Color(1.0, 0.40, 0.30, 0.95)], [1.0, Color(0.55, 0.10, 0.20, 0.0)]]


static func es_el(quien) -> bool:
	return HU.es_husky(quien) and str(quien.vivo.clase) in ["brujo", "berserker"]


static func tiene(id: String, quien) -> bool:
	return es_el(quien) and ((id.begins_with("labrador__") and id.trim_prefix("labrador__") in BRUJO) or (id.begins_with("rottweiler__") and id.get_slice("__", 1) in BERSERKER))


## Lo que salta del que recibe su golpe (lanzador.gd), de cualquiera de sus tres clases, en vez de cubitos. false: no es él.
static func impacto(e: Node, p: Vector3, critico: bool, calidad: int, elemento: String, quien) -> bool:
	if not HU.es_husky(quien) or str(quien.vivo.clase) == "brujo":
		return false
	if calidad >= 3 or (calidad == 2 and not critico) or not is_instance_valid(e) or not e.is_inside_tree() or e.get_tree().get_node_count_in_group("chispas_astra") >= (4 if calidad == 0 else 2):
		return true
	var n := 14 if critico else 8
	var c := HIELO
	match elemento:
		"oscuridad":
			c = AURORA[randi() % 4]
		"fuego":
			c = Color(1.0, 0.62, 0.24)
		"tierra":
			HU.esquirlas(e, p, 7 if critico else 4, 2.6, 0.22)
		"agua":
			HU.copos(e, p, 6 if critico else 4, 0.5, 0.5, 1.0, 0.16)
	if critico:
		HU.esquirlas(e, p, 5, 3.4, 0.24)
	HU.chispas(e, p, n, 3.6, Vector3.ZERO, [[0.0, Color(1, 1, 1, 1)], [0.35, Color(c, 1.0)], [1.0, Color(c, 0.0)]])
	Luz.destello(e, p, 1.4 if critico else 0.8, 0.16, c)
	Luz.aro(e, p, Vector3.UP, 0.15, 1.5 if critico else 0.95, 0.28, Color(c, 0.85)).add_to_group("chispas_astra")
	return true


const SUS_ESTADOS := ["aturdido", "veneno", "cegado", "frenado", "debilitado", "maldito", "pulgas", "marcado", "petrificado", "aterrorizado"]

## Cómo se ven los estados que pone él (estados.gd pregunta antes de poner sus cubitos). true: ya quedó dibujado.
static func pone_estado(tipo: String, o, quien, segundos: float) -> bool:
	if not HU.es_husky(quien) or str(quien.vivo.clase) == "brujo" or not o is Node3D or not is_instance_valid(o) or not tipo in SUS_ESTADOS:
		return false
	var ahora := Time.get_ticks_msec() / 1000.0
	if float((o as Node3D).get_meta("hs_" + tipo, 0.0)) > ahora + 0.25:          # el veneno de un charco se pone cada segundo: con el que ya tiene, alcanza
		return true
	(o as Node3D).set_meta("hs_" + tipo, ahora + segundos)
	var p: Vector3 = (o as Node3D).global_position
	var h := _alto(o)
	var r := clampf(h * 0.30, 0.36, 1.1)
	var entra := func(t: float) -> float: return maxf(0.001, smoothstep(0.0, 0.22, t) * (1.0 - smoothstep(segundos - 0.25, segundos, t)))
	match tipo:
		"aturdido":                                       # le dan vueltas copos y una estrella del trineo
			HU.muchas(o, p, "Copito", 5, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 5.0 + t * 4.0
				return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, t * 3.0 + i) * Basis.from_scale(Vector3.ONE * 0.24 * entra.call(t)), Vector3(cos(g), 0.12 * sin(t * 6.0 + i * 1.6), sin(g)) * r + Vector3.UP * (h + 0.16)))
		"veneno":
			HU.burbujas(o, p + Vector3.UP * h * 0.25, 7, r, segundos, 0.15, h * 0.9)
			Luz.soltar(o, p + Vector3.UP * h * 0.45, {"tex": "humo", "tapa": 0.85, "n": 7, "vida": 0.9, "dura": segundos, "color": HU.BRUMA, "tam": [0.30, 0.60], "curva": "crece", "r": r * 0.8, "dir": Vector3.UP, "abre": 30.0, "vel": [0.2, 0.6], "gira": 40.0})
		"cegado":                                         # una nube justo delante de los ojos, que se le corre con él
			HU.muchas(o, p, "Nube", 5, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 5.0 + t * 0.9
				return Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3(1.0, 0.75, 1.0) * (0.50 + 0.08 * sin(t * 3.0 + i)) * r * 1.6 * entra.call(t)), Vector3(cos(g), 0.10 * sin(t * 2.0 + i), sin(g)) * r * 0.75 + Vector3.UP * h * 0.90), HU.humo(0.80))
		"frenado":                                        # nieve hasta los tobillos
			HU.muchas(o, p, "BolaNieve0", 7, segundos, func(i: int, t: float) -> Transform3D:
				var g := TAU * i / 7.0 + 0.4 * sin(i * 3.0)
				return Transform3D(Basis(Vector3.UP, g * 3.0) * Basis.from_scale(Vector3(1.1, 0.6, 1.1) * (0.36 + 0.10 * sin(i * 2.4)) * entra.call(t)), Vector3(cos(g), 0, sin(g)) * r * 0.80 + Vector3.UP * 0.05))
			Luz.soltar(o, p + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.9, "n": 8, "vida": 0.8, "dura": segundos, "color": HU.NIEVE, "tam": [0.22, 0.45], "curva": "crece", "forma": "anillo", "r": r, "hueco": 0.3, "vel": [0.1, 0.4]})
		"debilitado":                                     # se le nubla el día: una nube propia que le llueve encima
			var a := RG.anima(o, p, segundos)
			var nu := HU.pieza("NubeO")
			a.add_child(nu)
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				var t := f * segundos
				nu.position = Vector3(0.05 * sin(t * 1.3), h + 0.55 + 0.05 * sin(t * 2.1), 0)
				nu.scale = Vector3(1.15, 0.85, 1.0) * r * 1.7 * entra.call(t)
			Luz.soltar(o, p + Vector3.UP * (h + 0.45), {"tex": "gotita", "tapa": 0.8, "n": 10, "vida": 0.45, "dura": segundos - 0.3, "color": [[0.0, Color(0.70, 0.85, 1.0, 0.0)], [0.15, Color(0.62, 0.82, 1.0, 0.95)], [1.0, Color(0.45, 0.65, 1.0, 0.0)]], "tam": [0.05, 0.09],
				"dir": Vector3.DOWN, "abre": 3.0, "vel": [1.6, 2.4], "forma": "caja", "caja": Vector3(r * 0.6, 0.02, r * 0.5)})
		"maldito":                                        # cuatro secretos suyos le dan vueltas y se le acercan a la oreja a contárselos
			var a := RG.anima(o, p, segundos)
			var s: Array[MeshInstance3D] = []
			for i in 4:
				s.append(HU.pieza("Secreto%d" % i))
				a.add_child(s[i])
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				var t := f * segundos
				for i in 4:
					var g := TAU * i / 4.0 + t * 1.7
					var cerca := maxf(0.0, sin(t * 2.2 + i * PI * 0.5))
					var x := Vector3(cos(g), 0, sin(g)) * r * (1.55 - 0.65 * cerca) + Vector3.UP * (h * 0.72 + 0.16 * sin(t * 2.7 + i * 2.0))
					s[i].position = x
					s[i].rotation = Vector3(0.0, atan2(-x.x, -x.z), 0.18 * sin(t * 7.0 + i))
					s[i].scale = Vector3.ONE * 0.44 * r * 1.6 * entra.call(t)
		"pulgas":
			HU.muchas(o, p, "Pulga", 7, segundos, func(i: int, t: float) -> Transform3D:
				var v := fmod(t * 1.5 + i * 0.37, 1.0)
				var g := i * 2.4 + 1.9 * floorf(t * 1.5 + i * 0.37)
				var g2 := lerpf(g, g + 1.9, smoothstep(0.0, 1.0, v))
				return Transform3D(Basis(Vector3.UP, -g2) * Basis(Vector3.RIGHT, -0.8 + 1.6 * v) * Basis.from_scale(Vector3.ONE * 0.17 * entra.call(t)), Vector3(cos(g2), 0, sin(g2)) * r * 0.85 + Vector3.UP * (h * (0.30 + 0.09 * (i % 6)) + 0.32 * sin(PI * v))))
		"marcado":                                        # el ojo de la constelación no le saca la vista de encima
			var a := RG.anima(o, p, segundos)
			var ojo := HU.pieza("Ojo")
			a.add_child(ojo)
			ojo.top_level = true
			a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if not is_instance_valid(o):
					return
				var t := f * segundos
				ojo.global_position = (o as Node3D).global_position + Vector3.UP * (h + 0.60 + 0.05 * sin(t * 3.0))
				RG._de_cara(ojo)
				ojo.basis = ojo.basis.orthonormalized() * Basis.from_scale(Vector3(1.0, 1.0 - 0.9 * smoothstep(0.93, 0.97, fmod(t * 0.6, 1.0)) * (1.0 - smoothstep(0.97, 1.0, fmod(t * 0.6, 1.0))), 1.0) * 0.55 * entra.call(t))
		"petrificado":                                    # queda hecho una estatua de hielo; al soltarse, se le quiebra
			var es = load("res://juego3d/habilidades/estados.gd").de(o)
			var v = es._visual_obj
			if v != null and is_instance_valid(v) and v != o and o.get("_kit") == null:
				var est := Kit.silueta(v, HIELO)
				var m := StandardMaterial3D.new()
				m.albedo_color = Color(0.66, 0.86, 1.0)
				m.roughness = 0.22
				m.metallic_specular = 0.8
				m.emission_enabled = true
				m.emission = Color(0.20, 0.42, 0.62)
				m.emission_energy_multiplier = 0.45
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
					HU.esquirlas(o.get_parent(), (o as Node3D).global_position + Vector3.UP * h * 0.5, 9, 2.8, 0.30))
		"aterrorizado":
			HU.ojos(o, p + Vector3.UP * (h + 0.45), 0.20, segundos)
	return true


## Lo que salta al dejarlo hecho hielo (estados.gd). false: no lo hizo él, y le saltan las piedritas de siempre.
static func congela(quien, p: Vector3) -> bool:
	if not HU.es_husky(quien) or str(quien.vivo.clase) == "brujo":
		return false
	var e: Node = (quien as Node).get_tree().current_scene
	HU.esquirlas(e, p, 7, 2.4, 0.24)
	HU.polvo_nieve(e, p, 0.6, 8, 0.3, 0.5)
	return true


static func _luego_en(o, t: float, f: Callable) -> void:
	if is_instance_valid(o) and (o as Node).is_inside_tree():
		(o as Node).get_tree().create_timer(t, false).timeout.connect(f)


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


## Mientras el Brujo junta la magia: la constelación del trineo se dibuja en la nieve y los secretos salen a mirar qué pasa.
static func carga(e: Node, quien: Node3D, segundos: float, c: Color) -> Array:
	var p := quien.global_position
	var a := RG.anima(e, p + Vector3.UP * 0.05, segundos + 0.2)
	var s := HU.pieza("Sello")
	a.add_child(s)
	var v = quien.get("vivo")
	var fr := Leon._frente(quien) if is_instance_valid(v) else quien.global_basis.z
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		s.rotation.y = atan2(fr.x, fr.z) + PI + f * 0.5
		s.scale = Vector3.ONE * 1.35 * RG._brota(f * (segundos + 0.2), segundos + 0.2, 0.25, 0.18)
	var nodos := [a, Luz.marca(e, p + Vector3.UP * 0.045, 1.4, segundos, Color(c.lerp(AURORA[2], 0.5), 0.6), "anillo", -1.0),
		Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 24, "vida": 0.9, "dura": segundos, "color": LUCES, "tam": [0.08, 0.20], "forma": "anillo", "r": 1.2, "hueco": 0.6, "dir": Vector3.UP, "abre": 6.0, "vel": [1.0, 2.4]})]
	for k in 4:
		nodos.append(HU.muchas(e, p, "Secreto%d" % k, 1, segundos + 0.2, func(_i: int, t: float) -> Transform3D:
			var g := TAU * k / 4.0 + t * 2.4
			var m := RG._brota(t - 0.06 * k, segundos + 0.2 - 0.06 * k, 0.22, 0.15) * 0.36
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.BACK, 0.2 * sin(t * 5.0 + k)) * HU._esc(m), Vector3(cos(g), 0, sin(g)) * 1.25 + Vector3.UP * (0.65 + 0.18 * sin(t * 4.0 + k * 1.6)))))
	return nodos


# ------------------------------------------------------------------ ayudas

static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	HU._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return HU._suelo(ctx, p)


static func _pecho(ctx: Dictionary, lejos: float) -> Vector3:
	return HU._pecho(ctx, lejos)


static func _alto(o: Node3D) -> float:
	return HU._alto(o)


static func _frasco(q: Node3D) -> Vector3:                                  # el frasco del báculo: de ahí sale todo
	var v = q.get("vivo")
	if is_instance_valid(v) and v.get("_esq") != null:
		if v.con_arma and v._esq.find_bone("Frasco") >= 0:
			return v.lugar("Frasco").origin
		return v.punta_arma()
	return q.global_position + Vector3.UP * 1.65 + q.global_basis.z * 0.55


static func _hacha(q: Node3D, l: String) -> Vector3:                        # la punta de cada hacha: "I" la derecha, "D" la otra
	var v = q.vivo
	if not is_instance_valid(v) or not v.con_arma:
		return HU._mano(q)
	var h: Dictionary = v._d["hojas"]["berserker"] if l == "I" else v._d["hacha2"]
	return v.lugar("Mandoble" if l == "I" else "Hacha2") * (v._v(h["eje"]) * float(h["punta"]))


## Un velo de aurora que sube del suelo a lo largo de una línea de puntos (o cerrado en círculo), ondea y se apaga.
static func velo(e: Node, pos: Vector3, puntos: Array, alto: float, dur: float, fuerza := 0.9, cerrado := false) -> Kit.Animado:
	var a := RG.anima(e, pos, dur)
	var im := ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 4.0
	mi.material_override = _luz_velo()
	a.add_child(mi)
	var n := puntos.size()
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		im.clear_surfaces()
		var vive := smoothstep(0.0, 0.22, t) * (1.0 - smoothstep(dur - 0.45, dur, t)) * fuerza
		if vive <= 0.001:
			return
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		var ant := []
		for i in n + (1 if cerrado else 0):
			var u := float(i % n) / maxf(1.0, n - (0 if cerrado else 1))
			var p: Vector3 = puntos[i % n]
			var h: float = alto * (0.62 + 0.24 * sin(u * 19.0 + t * 3.1) + 0.14 * sin(u * 37.0 - t * 4.3)) * minf(1.0, t * 4.5)
			var on := Vector3(sin(u * 23.0 + t * 2.6), 0, cos(u * 21.0 + t * 2.2)) * 0.10
			var rayo: float = 0.55 + 0.45 * absf(sin(u * 41.0 + t * 1.8))
			var fila := []
			for k in 5:
				var w := k / 4.0
				var col: Color = AURORA[mini(3, k)]
				fila.append([p + on * w * 2.0 + Vector3.UP * h * w, Color(col, vive * rayo * [0.75, 0.70, 0.45, 0.20, 0.0][k])])
			if not ant.is_empty():
				for k in 4:
					for q in [ant[k], fila[k], fila[k + 1], ant[k], fila[k + 1], ant[k + 1]]:
						im.surface_set_color(q[1])
						im.surface_add_vertex(q[0])
			ant = fila
		im.surface_end()
	return a


static var _m_velo: StandardMaterial3D = null


static func _luz_velo() -> StandardMaterial3D:
	if _m_velo == null:
		_m_velo = StandardMaterial3D.new()
		_m_velo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_m_velo.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_m_velo.cull_mode = BaseMaterial3D.CULL_DISABLED
		_m_velo.vertex_color_use_as_albedo = true
		_m_velo.vertex_color_is_srgb = true
		_m_velo.disable_receive_shadows = true
	return _m_velo


static func _rueda(ctx: Dictionary, p: Vector3, r: float, n: int) -> Array:
	var L := []
	for i in n:
		var g := TAU * i / n
		L.append(_suelo(ctx, p + Vector3(cos(g), 0, sin(g)) * r) - p + Vector3.UP * 0.03)
	return L


## Los secretos que se escapan: salen de un punto dando vueltas, tapándose la boca, y se deshacen en luz.
static func secretos(e: Node, p: Vector3, n: int, r: float, sube: float, dur := 1.3, tam := 0.30) -> void:
	for c in mini(4, n):
		var suyos := (n + 3 - c) / 4
		var az := randf() * TAU
		HU.muchas(e, p, "Secreto%d" % c, suyos, dur, func(i: int, t: float) -> Transform3D:
			var u := clampf((t - 0.05 * i) / (dur - 0.05 * i), 0.0, 1.0)
			var g := az + TAU * (i * 4 + c) / maxf(1.0, n) + u * 3.0
			var s := 1.0 - pow(1.0 - u, 2.5)
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.BACK, 0.35 * sin(t * 9.0 + i)) * HU._esc(tam * smoothstep(0.0, 0.14, u) * (1.0 - smoothstep(0.72, 1.0, u))), Vector3(cos(g), 0, sin(g)) * r * s + Vector3.UP * sube * s))


static func _luces(e: Node, p: Vector3, n: int, r: float, rapidez := 2.4, tam := 0.18) -> void:
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.3, "n": n, "vida": 0.75, "color": LUCES, "tam": [tam * 0.5, tam], "forma": "bola", "r": r * 0.3, "afuera": true, "vel": [rapidez * 0.4, rapidez], "freno": 2.6})


# ================================================================== BRUJO · SOMBRA

## Se le escapa un secreto enorme: una bola de aurora con tres chicos dando vueltas atrás, que se lo quieren contar a todos.
func orbe_sombrio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := _frasco(q)
	var a_: Vector3 = _pecho(ctx, 8.0) if ctx["principal"] != null else (ctx["punto"] as Vector3) + Vector3.UP * 1.0
	var va := maxf(0.08, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 1.5))
	_bola(e, de, a_, va, 1.0)
	Luz.aro(e, de, (a_ - de).normalized(), 0.15, 1.1, 0.3, Color(AURORA[2], 0.95))
	_luces(e, de, 10, 0.4)
	_tras(ctx, va, func() -> void:
		Luz.destello(e, a_, 2.4, 0.30, Color(0.60, 0.80, 1.0, 0.95), "suave")
		Luz.onda(e, _suelo(ctx, a_) + Vector3.UP * 0.07, 0.3, r + 0.4, 0.45, AURORA[2])
		Luz.aro(e, a_, (a_ - de).normalized(), 0.3, 1.8, 0.36, Color(AURORA[0], 0.95))
		secretos(e, a_, 7, 1.2, 1.0, 1.2, 0.30)
		_luces(e, a_, 24, 1.2, 4.2)
		velo(e, _suelo(ctx, a_), _rueda(ctx, _suelo(ctx, a_), r * 0.7, 18), 1.5, 0.95, 0.8, true))


static func _bola(e: Node, de: Vector3, a_: Vector3, va: float, k: float) -> void:
	var a := RG.anima(e, de, va)
	var g := Node3D.new()
	a.add_child(g)
	var s := HU.pieza("Secreto2")
	g.add_child(s)
	var sat := []
	for i in 3:
		var c := HU.pieza("Secreto%d" % [0, 1, 3][i])
		g.add_child(c)
		sat.append(c)
	var d := (a_ - de).normalized()
	g.rotation.y = atan2(d.x, d.z)
	var cintas := []
	for i in 3:
		cintas.append(Luz.cinta(e, false, 0.34, 0.09 * k, Color(AURORA[i], 0.9)))
	var x := d.cross(Vector3.UP).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = de.lerp(a_, f) + Vector3.UP * 0.25 * sin(PI * f)
		var t := f * va
		s.scale = Vector3.ONE * 0.80 * k * minf(1.0, 0.35 + f * 5.0) * (1.0 + 0.08 * sin(t * 30.0))
		s.rotation = Vector3(1.15, 0, 0.3 * sin(t * 12.0))                    # la punta queda atrás, como la llama de una vela
		for i in 3:
			var w := t * 11.0 + TAU * i / 3.0
			sat[i].position = Vector3(cos(w) * 0.42, sin(w) * 0.42, -0.35 - 0.12 * i) * k
			sat[i].scale = Vector3.ONE * 0.26 * k
			sat[i].rotation = Vector3(1.0, 0, w)
			cintas[i].agregar(n.global_position + (x * cos(w) + Vector3.UP * sin(w)) * 0.30 * k - d * 0.2)
	a.al_final = func(_n) -> void:
		for c in cintas:
			if is_instance_valid(c):
				c.sigue = false
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "destello", "tapa": 0.3, "n": 26, "vida": 0.45, "dura": va, "color": LUCES, "tam": [0.08, 0.20], "r": 0.22 * k, "vel": [0.1, 0.6]})


## Araña el suelo de lejos: el hielo se parte en línea, y por la grieta suben garras de aurora que agarran.
func garras_del_abismo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 5))
	var p := q.global_position
	var llega := maxf(0.15, float(ctx["t_impacto"]))
	var L := []
	for i in 5:
		var u := (i + 1.0) / 5.0
		L.append([_suelo(ctx, p + d * (0.6 + (al - 0.6) * u)) - p, llega * (0.20 + 0.72 * u) - 0.10, 1.05 + 0.30 * u])
	Luz.franja(e, _suelo(ctx, p + d * 0.5) + Vector3.UP * 0.05, _suelo(ctx, p + d * al) + Vector3.UP * 0.05, 0.95, llega + 0.5, Color(AURORA[2], 0.75))
	for w in L:
		_tras(ctx, maxf(0.0, float(w[1])), func() -> void:
			var c: Vector3 = p + (w[0] as Vector3)
			Leon.grietas(e, c, 0.95, 5, Color(0.42, 0.95, 0.90), 1.2)
			HU.esquirlas(e, c, 4, 2.6, 0.30, d)
			_luces(e, c + Vector3.UP * 0.4, 7, 0.6, 2.2))
	HU.muchas(e, p, "Garra", 5, llega + 1.05, func(i: int, t: float) -> Transform3D:
		var w: Array = L[i]
		var s := t - float(w[1])
		if s <= 0.0:
			return HU._nada()
		var k: float = RG._brota(s, llega + 1.05 - float(w[1]), 0.15, 0.30) * float(w[2])
		var cierra := smoothstep(0.10, 0.28, s) * 0.55
		return Transform3D(Basis(Vector3.UP, atan2(d.x, d.z) + (0.35 if i % 2 == 0 else -0.35) * (1.0 - cierra)) * Basis(Vector3.RIGHT, -0.25 + cierra) * Basis.from_scale(Vector3(k, maxf(0.001, k * 1.15), k)), (w[0] as Vector3) - Vector3.UP * 0.05), HU.espectro(Color(0.45, 0.85, 1.0), Color(0.80, 1.0, 0.95), 0.0, 0.86))
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var c: Vector3 = Leon._pecho_de(o)
			for k in 3:
				HU.marca_de_filo(vista["e"], c + d.cross(Vector3.UP) * (k - 1) * 0.22, d, 0.35, 1.2, "LunaA", 0.40)


## Abre el frasco de golpe: la aurora entera sale en una sola raya, y a los lados ondean las cortinas.
func rayo_oscuro(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 8))
	var de := _frasco(q)
	var fin := q.global_position + d * al
	fin.y = q.global_position.y + 1.0
	var a := RG.anima(e, de, 0.62)
	var hs := []
	for k in 3:
		var h := Luz.Haz.new(AURORA[k], Color(1, 1, 1) if k == 1 else AURORA[(k + 1) % 4])
		a.add_child(h)
		hs.append(h)
	var x := d.cross(Vector3.UP).normalized()
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var de2 := _frasco(q) if is_instance_valid(q) else de
		var t := f * 0.62
		var vive := (1.0 - smoothstep(0.55, 1.0, f))
		for k in 3:
			var w := t * 16.0 + TAU * k / 3.0
			var on := (x * cos(w) + Vector3.UP * sin(w)) * 0.16
			hs[k].apuntar(de2, de2.lerp(fin + on, minf(1.0, f / 0.16)), [0.15, 0.10, 0.13][k] * (0.35 + 0.65 * vive), vive)
	var L := []
	for i in 22:
		L.append(_suelo(ctx, q.global_position + d * (0.8 + (al - 0.8) * i / 21.0)) - q.global_position + Vector3.UP * 0.04)
	velo(e, q.global_position, L, 1.7, 1.15, 0.85)
	Luz.destello(e, de, 1.5, 0.3, Color(0.70, 1.0, 0.90, 0.95), "suave")
	Luz.aro(e, de + d * 0.4, d, 0.2, 1.3, 0.35, Color(AURORA[1], 0.95))
	Luz.soltar(e, de, {"tex": "destello", "tapa": 0.3, "n": 34, "vida": 0.6, "color": LUCES, "tam": [0.09, 0.22], "dir": d, "abre": 5.0, "vel": [al * 1.2, al * 2.2], "freno": al * 0.8})
	Luz.relampago(e, de, Color(0.50, 0.95, 0.95), 2.6, 6.0, 0.45)
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var c: Vector3 = Leon._pecho_de(o)
			Luz.destello(vista["e"], c, 1.6, 0.25, Color(0.60, 1.0, 0.90, 0.95))
			Luz.aro(vista["e"], c, d, 0.2, 1.2, 0.3, Color(AURORA[3], 0.95))
			_luces(vista["e"], c, 12, 0.6, 3.4)
			secretos(vista["e"], c, 2, 0.7, 0.9, 0.9, 0.22)


## Un hoyo en el hielo, de los que un perro de trineo sueña mal. El agua negra gira con el cielo reflejado, y se chupa la nieve de alrededor.
func vacio(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 2.5))
	var dur := float(ctx["mec"].get("duracion", 4)) + 0.4
	var a := RG.anima(e, p, dur)
	var h := HU.pieza("Hoyo")
	a.add_child(h)
	var L := []
	for k in 6:                                                               # el cielo dentro del hoyo: brazos de aurora que se van para el fondo
		var l := HU.pieza("LunaA" if k % 2 == 0 else "Luna", HU.espectro(AURORA[k % 4], AURORA[(k + 1) % 4], 0.9, 0.80))
		a.add_child(l)
		L.append(l)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var k: float = RG._brota(t, dur, 0.24, 0.35)
		h.scale = Vector3(r * 0.80 * k, 1.0 + 0.8 * k, r * 0.80 * k)
		for i in 6:
			var u := fposmod(t * 0.42 + i / 6.0, 1.0)
			var g := TAU * i / 6.0 + t * 2.0 + u * 3.0
			L[i].basis = Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, -PI * 0.5) * HU._esc(r * 1.45 * (1.0 - u) * k)
			L[i].position.y = 0.045 + 0.01 * i * 0.2
			(L[i].material_override as ShaderMaterial).set_shader_parameter("alfa", 0.9 * smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.75, 1.0, u)))
	Leon.grietas(e, p, r * 1.15, 9, Color(0.55, 0.90, 1.0), 1.4)
	HU.esquirlas(e, p, 12, 4.2, 0.42)
	HU.polvo_nieve(e, p, r * 0.7, 14, 0.6, 0.7)
	Luz.marca(e, p + Vector3.UP * 0.06, r, dur, Color(AURORA[2], 0.65), "anillo", -1.6)
	var v := []
	for i in 22:
		v.append([randf() * TAU, randf(), randf_range(0.10, 0.24)])
	HU.muchas(e, p, "Copito", 22, dur, func(i: int, t: float) -> Transform3D:   # lo que se traga
		var u := fposmod(t * 0.9 + float(v[i][1]), 1.0)
		var g: float = float(v[i][0]) + u * 4.0 + t * 0.6
		var d := r * 1.25 * (1.0 - u * u)
		return Transform3D(Basis(Vector3.UP, g * 2.0) * Basis(Vector3.RIGHT, 0.6) * HU._esc(float(v[i][2]) * smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.85, 1.0, u)) * (1.0 - smoothstep(dur - 0.3, dur, t))), Vector3(cos(g), 0, sin(g)) * d + Vector3.UP * (0.12 + 0.85 * sin(PI * minf(1.0, u * 1.1)) * (1.0 - u))))
	for i in 3:                                                               # y de vez en cuando, algo lo mira desde el fondo
		_tras(ctx, 0.8 + i * 1.1, func() -> void: HU.ojos(e, p + Vector3(0.5 * cos(i * 2.2), 0.30, 0.5 * sin(i * 2.2)), 0.16, 0.8))


## La luna tapa al sol: arriba un disco negro con la corona de aurora, y abajo la noche en pleno día, con cortinas que caen alrededor.
func eclipse(ctx: Dictionary) -> void:
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 4))
	var dur := float(ctx["mec"].get("duracion", 6)) + 0.4
	var alto := 4.3
	var a := RG.anima(e, p + Vector3.UP * alto, dur)
	var g := Node3D.new()
	a.add_child(g)
	var sol := HU.pieza("LunaLlena", HU.espectro(Color(1.0, 0.82, 0.42), Color(1.0, 0.95, 0.70), 0.75, 0.95))
	g.add_child(sol)
	var luna := HU.pieza("LunaLlena", HU.espectro(Color(0.07, 0.08, 0.20), Color(0.42, 0.40, 0.95), 1.0, 0.98))
	g.add_child(luna)
	var puas := []
	for k in 10:
		var l := HU.pieza("LunaA", HU.espectro(AURORA[k % 4], Color(1, 1, 1), 0.9, 0.85))
		g.add_child(l)
		puas.append(l)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var k: float = RG._brota(t, dur, 0.35, 0.45)
		RG._de_cara(g)
		sol.scale = Vector3.ONE * 2.0 * k
		luna.position = Vector3(lerpf(1.5, 0.0, smoothstep(0.0, 0.42, t)) * k, 0.0, 0.10)
		luna.scale = Vector3.ONE * 1.86 * k
		for i in 10:
			var w := TAU * i / 10.0 + t * 0.35
			var late := 0.86 + 0.14 * sin(t * 4.0 + i * 1.7)
			puas[i].position = Vector3(cos(w), sin(w), -0.06) * 0.92 * k
			puas[i].basis = Basis(Vector3.BACK, w + 1.2) * HU._esc(0.95 * k * late * smoothstep(0.30, 0.60, t))
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 1.05, dur, Color(0.04, 0.05, 0.16, 0.62))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(AURORA[2], 0.75), "anillo", 0.25)
	velo(e, p, _rueda(ctx, p, r, 44), 2.4, dur, 0.62, true)
	Luz.destello(e, p + Vector3.UP * alto, 5.0, dur * 0.95, Color(0.60, 0.50, 1.0, 0.32), "suave")
	Luz.soltar(e, p + Vector3.UP * 3.4, {"tex": "destello", "tapa": 0.25, "n": 40, "vida": 1.3, "dura": dur - 1.4, "color": LUCES, "tam": [0.07, 0.18], "forma": "anillo", "r": r * 0.9, "hueco": 0.0, "dir": Vector3.DOWN, "abre": 5.0, "vel": [1.6, 2.8]})
	for i in int(dur):                                                        # cada segundo cae una estrella adentro
		_tras(ctx, 0.4 + i, func() -> void:
			var w := i * 2.4
			var c := _suelo(ctx, p + Vector3(cos(w), 0, sin(w)) * r * 0.55)
			Luz.columna(e, c, 0.34, alto, 0.42, AURORA[i % 4], Color(1, 1, 1))
			Luz.onda(e, c + Vector3.UP * 0.07, 0.2, 1.6, 0.45, AURORA[i % 4])
			secretos(e, c + Vector3.UP * 0.2, 2, 0.8, 1.1, 1.0, 0.24))


# ================================================================== BRUJO · MALDICIONES

## Le presenta a sus pulgas. Están encantadas.
func maldicion_de_pulgas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var de := HU._mano(q)
	var a_ := _pecho(ctx, 4.0)
	var n := 8
	HU.muchas(e, de, "Pulga", n, 0.62, func(i: int, t: float) -> Transform3D:
		var u := clampf((t - 0.02 * i) / 0.42, 0.0, 1.0)
		var h: Vector3 = (Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_) - de
		var salto := absf(sin(u * PI * (2.0 + i % 2)))                            # llegan a saltos
		var x := h.cross(Vector3.UP).normalized() * sin(i * 2.4) * 0.5 * sin(PI * u)
		return Transform3D(Basis(Vector3.UP, atan2(h.x, h.z)) * Basis(Vector3.RIGHT, -0.8 * cos(u * PI * 4.0)) * HU._esc(0.34 * smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.96, 1.0, u))), h * u + x + Vector3.UP * salto * 0.75 * (1.0 - u * 0.6)))
	Luz.destello(e, de, 0.9, 0.25, Color(0.80, 0.55, 1.0, 0.9))
	if o == null or not is_instance_valid(o):
		return
	var dur := float(ctx["mec"].get("estado2", {}).get("s", 6))
	_tras(ctx, 0.36, func() -> void:
		if not is_instance_valid(o):
			return
		var al := _alto(o)
		var ra := 0.42 * maxf(1.0, al / 1.9)
		Luz.aro(e, Leon._pecho_de(o), Vector3.UP, 0.3, 1.2, 0.35, Color(AURORA[2], 0.9))
		var m := HU.muchas(o, (o as Node3D).global_position, "Pulga", 7, dur, func(i: int, t: float) -> Transform3D:      # y ahí se quedan, de fiesta
			var g := i * 2.39996 + floorf(t * 1.6 + i * 0.37) * 1.9
			var u := fposmod(t * 1.6 + i * 0.37, 1.0)
			var g2 := g + 1.9 * smoothstep(0.25, 0.85, u)
			var y := al * (0.35 + 0.55 * fposmod(i * 0.618 + floorf(t * 1.6 + i * 0.37) * 0.31, 1.0))
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g2) * Basis(Vector3.RIGHT, -1.0 * cos(PI * u)) * HU._esc(0.24 * smoothstep(0.0, 0.25, t) * (1.0 - smoothstep(dur - 0.4, dur, t))), Vector3(cos(g2), 0, sin(g2)) * (ra + 0.30 * sin(PI * u)) + Vector3.UP * (y + 0.38 * sin(PI * u))))
		m.position = Vector3.ZERO)


## Los dos ojos, enormes, detrás de él: el celeste lo congela y el miel lo endurece. No parpadea hasta que el otro es una estatua.
func mirada_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var fr: Vector3 = ctx["dir"]
	var v = q.get("vivo")
	var k := float(v.porte) if is_instance_valid(v) else 1.0
	var c := q.global_position + (Vector3.UP * 2.45 - fr * 0.55) * k
	var a := RG.anima(e, c, 1.25)
	var L := []
	for sg: float in [1.0, -1.0]:
		var j := HU.pieza("OjoCeleste" if sg > 0.0 else "OjoMiel")
		a.add_child(j)
		L.append(j)
	var x := Vector3.UP.cross(fr)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * 1.25
		var abre := smoothstep(0.0, 0.16, t) * (1.0 - 0.6 * smoothstep(0.24, 0.40, t) * (1.0 - smoothstep(0.70, 0.90, t))) * (1.0 - smoothstep(1.05, 1.25, t))
		for i in 2:
			var sg := 1.0 - 2.0 * i
			L[i].position = x * sg * 0.62 * k
			L[i].basis = Basis(Vector3.UP, atan2(fr.x, fr.z)) * Basis.from_scale(Vector3(1.0, maxf(0.02, abre), 1.0) * 0.95 * k)
	var hasta := _pecho(ctx, 6.0)
	var h := RG.anima(e, c, 0.85)
	var hs := []
	for i in 2:
		var z := Luz.Haz.new(Color(0.45, 0.82, 1.0) if i == 0 else Color(1.0, 0.70, 0.28), Color(1, 1, 1))
		h.add_child(z)
		hs.append(z)
	h.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.85
		var u := clampf((t - 0.12) / 0.13, 0.0, 1.0)
		var a_: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else hasta
		for i in 2:
			var d0 := c + x * (1.0 - 2.0 * i) * 0.62 * k
			hs[i].apuntar(d0, d0.lerp(a_, u), 0.16 * (1.0 - smoothstep(0.55, 1.0, f)), float(t > 0.12) * (1.0 - smoothstep(0.55, 1.0, f)))
	_tras(ctx, maxf(0.2, float(ctx["t_impacto"])), func() -> void:
		var p: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else hasta
		Luz.destello(e, p, 1.8, 0.3, Color(0.95, 0.95, 0.90, 0.95), "suave")
		if o == null or not is_instance_valid(o):
			return
		var s: Vector3 = (o as Node3D).global_position
		HU.muchas(e, s, "Carambano0", 6, 2.0, func(i: int, t: float) -> Transform3D:      # se le junta escarcha en los pies
			var g := TAU * i / 6.0
			var z: float = RG._brota(t - 0.03 * i, 2.0 - 0.03 * i, 0.16, 0.35) * 0.50
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, 0.35) * HU._esc(z), Vector3(cos(g), 0, sin(g)) * 0.55))
		Leon.polvo(e, s, 1.0, 12)
		HU.esquirlas(e, p, 7, 2.4, 0.28))


## Le echa el ojo. El ojo se abre encima del otro, lo sigue, bosteza y se queda ahí, molestando.
func mal_de_ojo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var de := _frasco(q)
	var p := _pecho(ctx, 5.0)
	Luz.destello(e, de, 1.0, 0.25, Color(AURORA[3], 0.95))
	var va := 0.10
	var tr := RG.anima(e, de, va + 0.16)
	var hz := Luz.Haz.new(AURORA[3], AURORA[0])
	tr.add_child(hz)
	tr.paso = func(_n: Node3D, f: float, _dt: float) -> void: hz.apuntar(de.lerp(p, smoothstep(0.4, 1.0, f)), de.lerp(p, minf(1.0, f * 2.2)), 0.09, 1.0 - smoothstep(0.6, 1.0, f))
	Luz.aro(e, p, (p - de).normalized(), 0.2, 1.4, 0.35, Color(AURORA[3], 0.95))
	_luces(e, p, 14, 0.7, 3.2)
	var dur := float(ctx["mec"].get("estado", {}).get("s", 4)) if o != null else 1.2
	var al: float = _alto(o) + 0.55 if o != null and is_instance_valid(o) else 1.4
	var base: Vector3 = (o as Node3D).global_position if o != null and is_instance_valid(o) else p - Vector3.UP
	var a := RG.anima(e, base + Vector3.UP * al, dur)
	var j := HU.pieza("Ojo")
	a.add_child(j)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if o != null and is_instance_valid(o):
			n.global_position = n.global_position.lerp((o as Node3D).global_position + Vector3.UP * al, 0.35)
		RG._de_cara(j)
		var t := f * dur
		var u := fmod(t + 0.6, 1.9)
		var abre := (0.10 + 0.90 * smoothstep(0.0, 0.18, t)) * (1.0 - 0.92 * exp(-pow((u - 1.4) / 0.07, 2.0)))
		var z: float = RG._brota(t, dur, 0.24, 0.30) * 1.15
		j.basis = j.basis.orthonormalized() * Basis(Vector3.BACK, 0.10 * sin(t * 2.4)) * Basis.from_scale(Vector3(z, maxf(0.001, z * abre), z))


## Suelta lo que juntó en el frasco chico: neblina verde y violeta que se arrastra, y las pulgas que venían adentro.
func plaga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 3))
	var dur := float(ctx["mec"].get("duracion", 5))
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(0.62, 0.95, 0.50, 0.60), "anillo", 0.3)
	Luz.mancha(e, p + Vector3.UP * 0.03, r * 0.96, dur, Color(0.16, 0.30, 0.26, 0.55))
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.5, Color(0.65, 1.0, 0.55))
	HU.bocanadas(e, p, "NubeV", 8, r * 0.7, 1.0, 0.85, 0.5)
	velo(e, p, _rueda(ctx, p, r * 0.92, 36), 1.25, dur, 0.55, true)
	var v := []
	for i in 12:
		var g := i * 2.39996
		v.append([g, r * sqrt((i + 0.4) / 12.0) * 0.86, 0.55 + 0.40 * fmod(i * 0.731, 1.0)])
	for m in 2:
		HU.muchas(e, p, ["NubeV", "NubeO"][m], 6, dur, func(i: int, t: float) -> Transform3D:
			var w: Array = v[i * 2 + m]
			var g: float = float(w[0]) + t * 0.35 * (1 - 2 * (i % 2))
			var k: float = RG._brota(t - 0.05 * i, dur - 0.05 * i, 0.45, 0.6) * float(w[2]) * (1.0 + 0.08 * sin(t * 2.1 + i))
			return Transform3D(Basis(Vector3.UP, g * 0.6) * Basis.from_scale(Vector3(k * 1.15, k * 0.50, k * 1.15)), Vector3(cos(g), 0, sin(g)) * float(w[1]) + Vector3.UP * (0.18 + 0.05 * sin(t * 1.6 + i))), HU.humo(0.62, [Color(0.62, 1.0, 0.42, 0.55), Color(0.66, 0.46, 1.0, 0.60)][m]))
	HU.burbujas(e, p, 12, r * 0.85, dur, 0.20, 1.1)
	HU.muchas(e, p, "Pulga", 9, dur, func(i: int, t: float) -> Transform3D:     # saltan de un lado al otro, chocando las patas
		var n := floorf(t * 1.3 + i * 0.41)
		var u := fposmod(t * 1.3 + i * 0.41, 1.0)
		var en := func(z: float) -> Vector3: return Vector3(cos(z * 2.4 + i * 1.7), 0, sin(z * 3.1 + i * 1.1)) * r * 0.75 * (0.45 + 0.55 * fposmod(z * 0.618 + i * 0.27, 1.0))
		var a_: Vector3 = en.call(n)
		var b: Vector3 = en.call(n + 1.0)
		var s := smoothstep(0.15, 0.90, u)
		return Transform3D(Basis(Vector3.UP, atan2(b.x - a_.x, b.z - a_.z)) * Basis(Vector3.RIGHT, -0.9 * cos(PI * s)) * HU._esc(0.32 * smoothstep(0.0, 0.3, t - 0.1) * (1.0 - smoothstep(dur - 0.4, dur, t))), a_.lerp(b, s) + Vector3.UP * (0.05 + 1.05 * sin(PI * s))))


## Le cuenta el secreto más viejo de todos. El trineo de estrellas baja del cielo, se queda dibujado en la nieve, y al que esté adentro le pesa.
func maldicion_ancestral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, ctx["punto"])
	var r := float(ctx["mec"].get("radio", 3.5))
	var cae := maxf(0.2, float(ctx["t_impacto"]))
	var fr: Vector3 = ctx["dir"]
	var dur := cae + 1.7
	var a := RG.anima(e, p, dur)
	var s := HU.pieza("Sello")
	a.add_child(s)
	var tri := HU.pieza("Trineo", HU.espectro(Color(0.55, 0.90, 1.0), Color(1, 1, 1), 0.0, 0.75))
	a.add_child(tri)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var u := clampf(t / cae, 0.0, 1.0)
		var baja := 1.0 - u * u
		s.position.y = 0.06 + 4.2 * baja
		s.rotation = Vector3(0, atan2(fr.x, fr.z) + PI + 1.4 * baja, 0)
		s.scale = Vector3.ONE * r * (0.35 + 0.65 * u) * (1.0 - smoothstep(dur - 0.35, dur, t) * 0.9) * (1.0 + 0.05 * exp(-maxf(0.0, t - cae) * 9.0) * float(t > cae))
		var g := t * 1.9 + 2.0                                                 # el trineo da la vuelta por la orilla
		var z := smoothstep(0.1, 0.4, t) * (1.0 - smoothstep(dur - 0.6, dur - 0.1, t))
		tri.position = Vector3(cos(g), 0, sin(g)) * r * 0.80 + Vector3.UP * (0.55 + 3.0 * baja + 0.12 * sin(t * 5.0))
		tri.rotation = Vector3(0.10 * sin(t * 4.0), -g, 0.20)
		tri.scale = Vector3.ONE * 0.95 * maxf(0.001, z)
	Luz.marca(e, p + Vector3.UP * 0.05, r, cae + 0.1, Color(AURORA[2], 0.8), "anillo", 1.2)
	_tras(ctx, cae, func() -> void:
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, r + 0.5, 0.50, AURORA[2])
		Luz.columna(e, p, r * 0.34, 5.0, 0.55, AURORA[2], AURORA[0])
		Luz.relampago(e, p + Vector3.UP, Color(0.65, 0.60, 1.0), 2.8, 7.0, 0.5)
		velo(e, p, _rueda(ctx, p, r * 0.97, 40), 2.1, 1.5, 0.85, true)
		HU.polvo_nieve(e, p, r * 0.7, 18, 0.4, 0.8)
		secretos(e, p + Vector3.UP * 0.2, 10, r * 0.7, 1.6, 1.4, 0.32))
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var b := RG.anima(o, o.global_position, 1.4)                       # la estrella que le queda encima
			var es := HU.pieza("Estrella")
			b.add_child(es)
			var al := _alto(o) + 0.35
			b.paso = func(n: Node3D, f: float, _dt: float) -> void:
				n.position = Vector3.ZERO
				es.position.y = al + 0.5 * (1.0 - smoothstep(0.0, 0.25, f))
				es.rotation = Vector3(PI * 0.5, f * 7.0, 0)
				es.scale = Vector3.ONE * 0.75 * RG._brota(f * 1.4, 1.4, 0.2, 0.3)


# ================================================================== BRUJO · ESPÍRITUS

## El hueso que nunca encontró. Vuela dando vueltas, rebota de uno a otro y vuelve muerto de la risa.
func hueso_fantasma(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var vista := {"e": e, "q": q}
	ctx["al_saltar"] = func(desde: Vector3, obj: Node3D, n: int) -> void:
		if not is_instance_valid(vista["e"]) or not is_instance_valid(obj):
			return
		var de: Vector3 = desde + Vector3.UP * 1.1 if n > 0 or not is_instance_valid(vista["q"]) else _frasco(vista["q"])
		_hueso(vista["e"], de, Leon._pecho_de(obj), obj, 0.17, n)
	if ctx["principal"] == null:
		_hueso(e, _frasco(q), q.global_position + (ctx["dir"] as Vector3) * 5.0 + Vector3.UP, null, 0.30, 0)


static func _hueso(e: Node, de: Vector3, a_: Vector3, o, va: float, n: int) -> void:
	var a := RG.anima(e, de, va)
	var h := HU.pieza("Hueso")
	a.add_child(h)
	var cinta := Luz.cinta(e, false, 0.30, 0.16, Color(AURORA[n % 4], 0.9))
	var d := (a_ - de).normalized()
	a.paso = func(m: Node3D, f: float, _dt: float) -> void:
		var hasta: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_
		m.global_position = de.lerp(hasta, f) + Vector3.UP * 0.45 * 4.0 * f * (1.0 - f)
		h.basis = Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.BACK, f * 13.0) * Basis(Vector3.RIGHT, 0.4) * HU._esc(1.0 * minf(1.0, 0.4 + f * 5.0))
		cinta.agregar(m.global_position)
	a.al_final = func(_m) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false
		if not is_instance_valid(e) or not e.is_inside_tree():
			return
		var p: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else a_
		Luz.destello(e, p, 1.5, 0.22, Color(0.60, 1.0, 0.85, 0.95))
		Luz.aro(e, p, d, 0.15, 1.1, 0.28, Color(AURORA[n % 4], 0.95))
		_luces(e, p, 12, 0.5, 3.6)
		HU.muchas(e, p, "Estrella", 5, 0.6, func(i: int, t: float) -> Transform3D:
			var g := TAU * i / 5.0
			return Transform3D(Basis(Vector3.RIGHT, PI * 0.5) * Basis(Vector3.UP, t * 9.0 + i) * HU._esc(0.32 * sin(PI * minf(1.0, t / 0.6))), (Vector3(cos(g), sin(g), 0) * 0.9 + Vector3.UP * 0.2) * minf(1.0, t * 4.0)))


## Golpea con el báculo: el copo gigante se dibuja en el suelo de una sola vez y todo lo que está encima queda duro.
func sello_de_piedra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 3))
	var a := RG.anima(e, p + Vector3.UP * 0.05, 1.5)
	var s := HU.pieza("Escarcha")
	a.add_child(s)
	var se := HU.pieza("Sello")
	a.add_child(se)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var k := (1.0 - pow(1.0 - minf(1.0, f * 6.0), 3.0)) * (1.0 - smoothstep(0.75, 1.0, f) * 0.9)
		s.scale = Vector3(r, 1.0, r) * maxf(0.001, k)
		se.scale = Vector3.ONE * r * maxf(0.001, k)
		se.position.y = 0.05
		se.rotation.y = -0.6 * f
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r + 0.3, 0.36, Color(0.85, 0.96, 1.0))
	Leon.grietas(e, p, r * 0.9, 9, Color(0.60, 0.95, 1.0), 1.4)
	HU.polvo_nieve(e, p, r * 0.8, 20, 0.5, 0.8)
	HU.muchas(e, p, "Carambano1", 14, 1.5, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 14.0 + 0.1
		var s2 := t - 0.05
		var k: float = RG._brota(s2, 1.45, 0.12, 0.35) * (0.55 if i % 2 == 0 else 0.80)
		return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, 0.45) * HU._esc(k), Vector3(cos(g), 0, sin(g)) * r * 0.93))
	Luz.destello(e, _frasco(q), 1.6, 0.25, Color(0.70, 1.0, 0.90, 0.95))
	Luz.relampago(e, p + Vector3.UP, Color(0.65, 0.95, 1.0), 2.4, 6.0, 0.4)
	secretos(e, p + Vector3.UP * 0.3, 4, 1.4, 1.5, 1.1, 0.26)


## El primero de su manada vuelve a enroscarse alrededor de él, como en las noches de cuarenta bajo cero. Mientras dure, los golpes le pegan al lobo.
func espiritu_guardian(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var k := Leon._porte(q)
	ctx["color_escudo"] = Color(1.0, 1.0, 1.0, 0.0)                          # sin burbuja: el escudo es el lobo que le da vueltas
	ctx["borde_escudo"] = Color(1.0, 1.0, 1.0, 0.0)
	var m := HU.espectro(Color(0.45, 0.95, 0.85), Color(0.80, 1.0, 0.95), 0.0, 0.42)
	var a := RG.anima(q, q.global_position, dur)
	var g := Node3D.new()
	a.add_child(g)
	var lobo := HU.pieza("LoboCab", m)
	g.add_child(lobo)
	var cola := []
	for i in 9:
		var c := HU.pieza("NubeO", HU.espectro(AURORA[i % 3], Color(0.85, 1.0, 0.95), 1.0, 0.34))
		g.add_child(c)
		cola.append(c)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		var t := f * dur
		var z: float = RG._brota(t, dur, 0.45, 0.45)
		var w := t * 1.25
		lobo.position = Vector3(cos(w) * 1.05, 1.05 + 0.14 * sin(t * 2.2), sin(w) * 1.05) * k
		lobo.rotation = Vector3(0.12 * sin(t * 3.0), -w, 0.25)
		lobo.scale = Vector3.ONE * 1.05 * k * z
		for i in 9:                                                           # el cuerpo se enrosca detrás de la cabeza y se va afinando
			var u := w - 0.34 - 0.42 * i
			cola[i].position = Vector3(cos(u) * (1.05 - 0.02 * i), 0.98 - 0.075 * i + 0.12 * sin(t * 2.2 - i * 0.5), sin(u) * (1.05 - 0.02 * i)) * k
			cola[i].rotation.y = -u
			cola[i].scale = Vector3(0.42, 0.36, 0.62) * (1.0 - 0.075 * i) * k * z
	Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.4, 2.2, 0.55, AURORA[0])
	_luces(e, q.global_position + Vector3.UP * HU.crece(q), 20, 1.2, 2.6)
	Luz.soltar(q, q.global_position + Vector3.UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": 16, "vida": 1.1, "dura": dur, "color": LUCES, "tam": [0.07, 0.16], "forma": "anillo", "r": 1.0 * HU.crece(q), "dir": Vector3.UP, "abre": 6.0, "vel": [0.8, 1.7]})


## Aúlla, y le contestan. Las cabezas de la manada salen corriendo en todas direcciones con la onda.
func aullido_fantasma(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 4))
	var bo := HU._boca(q)
	for k in 3:
		_tras(ctx, 0.12 * k, func() -> void:
			Luz.onda(e, p + Vector3.UP * (0.07 + 0.02 * k), 0.4, r, 0.62, Color(AURORA[k], 0.9))
			Luz.aro(e, bo, Vector3.UP, 0.15, 0.9 + 0.3 * k, 0.45, Color(AURORA[k], 0.85)))
	for m in 2:
		HU.muchas(e, p, ["LoboCab", "LoboCab2"][m], 4, 0.95, func(i: int, t: float) -> Transform3D:
			var g := TAU * (i * 2 + m) / 8.0
			var u := clampf(t / 0.80, 0.0, 1.0)
			var s := 1.0 - pow(1.0 - u, 1.8)
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, -0.20 * sin(t * 18.0 + i)) * HU._esc(1.25 * smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.72, 1.0, u))), Vector3(cos(g), 0, sin(g)) * lerpf(0.5, r * 0.95, s) + Vector3.UP * (0.80 + 0.28 * absf(sin(t * 11.0 + i)))), HU.espectro(Color(0.45, 0.95, 0.90), Color(0.90, 1.0, 0.98), 0.0, 0.66))
	velo(e, p, _rueda(ctx, p, r * 0.96, 44), 1.9, 1.3, 0.75, true)
	HU.polvo_nieve(e, p, r * 0.6, 18, 0.35, 0.7)
	Luz.relampago(e, p + Vector3.UP * 1.6, Color(0.50, 1.0, 0.90), 2.4, 7.0, 0.5)


## Silba, y llega el tiro completo: cuatro lobos de aurora con su collar rojo, todavía enganchados al trineo que no se ve.
func manada_espectral(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var c := q.global_position - d * 1.6
	var L := []
	var x := d.cross(Vector3.UP).normalized()
	for i in 20:
		L.append(_suelo(ctx, c + x * lerpf(-2.2, 2.2, i / 19.0) - d * 0.5 * absf(i / 9.5 - 1.0)) - c + Vector3.UP * 0.03)
	velo(e, c, L, 2.8, 1.7, 0.95)                                             # salen de la cortina
	HU.polvo_nieve(e, c, 1.8, 18, 0.5, 0.8)
	var tr := RG.anima(e, c, 1.5)
	var s := HU.pieza("Trineo", HU.espectro(Color(0.50, 0.90, 1.0), Color(1, 1, 1), 0.0, 0.65))
	tr.add_child(s)
	s.rotation.y = atan2(d.x, d.z)
	tr.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		s.position = -d * 2.0 + d * 3.4 * smoothstep(0.0, 1.0, f) + Vector3.UP * (0.15 + 0.9 * f)
		s.scale = Vector3.ONE * 1.25 * smoothstep(0.0, 0.2, f) * (1.0 - smoothstep(0.65, 1.0, f))
	var vista := {"e": e, "c": c, "x": x, "d": d}
	ctx["crear_invocacion"] = func(i: int) -> Node3D:
		var raiz := Node3D.new()
		var l := Lobo.new()
		l.fase = i * 1.7
		raiz.add_child(l)
		raiz.tree_entered.connect(func() -> void:
			if raiz.get_parent() is Node3D:
				(raiz.get_parent() as Node3D).set_deferred("global_position", (vista["c"] as Vector3) + (vista["x"] as Vector3) * (i - 1.5) * 0.95 - (vista["d"] as Vector3) * 0.6), CONNECT_ONE_SHOT)
		return raiz
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		if is_instance_valid(nodo) and is_instance_valid(obj) and is_instance_valid(vista["e"]):
			for h in nodo.get_children():
				if h is Lobo:
					h.muerde()
			var p: Vector3 = Leon._pecho_de(obj, 0.5)
			HU.marca_de_filo(vista["e"], p, (p - nodo.global_position).normalized(), randf_range(-1.0, 1.0), 0.95, "LunaA", 0.28)
			_luces(vista["e"], p, 8, 0.4, 2.8, 0.15)


## Un lobo del tiro: corre cuando avanza, respira cuando espera y salta cuando muerde.
class Lobo extends Node3D:
	const PATAS := [[0.085, 0.22, 0.0], [-0.085, 0.22, 0.45], [0.075, -0.42, 2.6], [-0.075, -0.42, 3.1]]
	var fase := 0.0
	var _t := 0.0
	var _salto := 9.0
	var _antes := Vector3.INF
	var _paso := 0.0
	var _corre := 0.0
	var _cu: Node3D
	var _patas := []
	var _mat: ShaderMaterial

	func _ready() -> void:
		var hu = load("res://juego3d/habilidades/recetas_husky.gd")
		_mat = hu.espectro(Color(0.45, 0.95, 0.88), Color(0.90, 1.0, 0.96), 0.0, 0.74)
		_cu = Node3D.new()
		add_child(_cu)
		_cu.add_child(hu.pieza("Lobo", _mat))
		for p in PATAS:
			var a: MeshInstance3D = hu.pieza("LoboPata", _mat)
			a.position = Vector3(p[0], 0.46, p[1])
			_cu.add_child(a)
			_patas.append(a)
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
		_paso += dt * (6.0 + 9.0 * _corre)
		scale = Vector3.ONE * 1.12 * smoothstep(0.0, 0.35, _t)
		var s := sin(PI * clampf(_salto / 0.34, 0.0, 1.0))
		_cu.position = Vector3(0, 0.10 * _corre * absf(sin(_paso)) + 0.42 * s + 0.012 * sin(_t * 3.0 + fase), 0.55 * s)
		_cu.rotation = Vector3(0.13 * _corre * sin(_paso) - 0.45 * s * cos(PI * clampf(_salto / 0.34, 0.0, 1.0)), 0.06 * sin(_t * 1.4 + fase), 0)
		for i in 4:
			var q: float = _paso + float(PATAS[i][2])
			_patas[i].rotation.x = -0.95 * _corre * sin(q) - (0.9 if i < 2 else -0.9) * s + 0.04 * sin(_t * 2.0 + i)
			_patas[i].scale = Vector3(1, 1.0 - 0.22 * _corre * maxf(0.0, cos(q)), 1)


# ================================================================== BERSERKER · HACHAS

static func _filo_h(e: Node, p: Vector3, d: Vector3, ang: float, k: float) -> void:
	HU.marca_de_filo(e, p, d, ang, 1.6 * k, "Luna", 0.36)
	HU.chispas(e, p, int(10 * k), 4.6, d)
	HU.esquirlas(e, p, int(6 * k), 3.0, 0.34 * k, d)
	Luz.destello(e, p, 1.1 * k, 0.16, Color(0.85, 0.97, 1.0, 0.95))


## Una, y la otra. Cada una deja su tajo y arranca un pedazo de hielo.
func doble_hachazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var cada := float(ctx["mec"].get("cada", 0.2))
	for k in 2:
		_tras(ctx, k * cada, func() -> void:
			var d := Leon._frente(q)
			Leon.arco(e, q.global_position + Vector3.UP * 1.0 * HU.crece(q), d, 0.9, 1.95, 2.0, 0.28, HIELO, 0.95 if k == 0 else -0.95, 0.42, k == 1)
			_filo_h(e, _pecho(ctx, 1.5), d, 0.85 if k == 0 else -0.85, 1.0 + 0.15 * k)
			HU.polvo_nieve(e, q.global_position + d * 0.7, 0.7, 7, 0.4, 0.5, d))


## Gira sin poder parar, que es lo suyo: nieve en remolino, dos filos de hielo dando la vuelta entera y los surcos que le quedan al piso.
func torbellino_de_hachas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var golpes := int(ctx["mec"].get("golpes", 3))
	var cada := float(ctx["mec"].get("cada", 0.25))
	var r := float(ctx["mec"].get("radio", 2.3))
	var dur := golpes * cada + 0.25
	var p := q.global_position
	for k in golpes:
		_tras(ctx, k * cada, func() -> void:
			var g := k * 2.1
			var h := Vector3(sin(g), 0, cos(g))
			var c := q.global_position
			Leon.arco(e, c + Vector3.UP * (0.85 + 0.12 * k), h, 1.1, r, TAU, 0.36, HIELO, 0.10 * (k - 1), 0.36, false, 1.0, false, 0.26)
			Leon.arco(e, c + Vector3.UP * (1.05 - 0.10 * k), -h, 0.9, r * 0.92, TAU, 0.32, Color(1, 1, 1), -0.10, 0.12)
			HU.polvo_nieve(e, c, r * 0.7, 14, 0.35, 0.65)
			HU.esquirlas(e, c + Vector3.UP * 0.5, 7, 3.2, 0.30))
	var a := HU.muchas(q, p, "Esquirla1", 16, dur + 0.25, func(i: int, t: float) -> Transform3D:      # el remolino que lo rodea
		var g := TAU * i / 16.0 - t * 15.0
		var u := fposmod(t * 1.2 + i * 0.618, 1.0)
		return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, 1.4) * HU._esc(0.40 * smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(dur, dur + 0.25, t))), Vector3(cos(g), 0, sin(g)) * r * (0.62 + 0.25 * u) + Vector3.UP * (0.2 + 1.7 * u)))
	a.position = Vector3.ZERO
	Luz.marca(e, p + Vector3.UP * 0.05, r, dur, Color(0.70, 0.92, 1.0, 0.60), "anillo", -5.0)
	Luz.soltar(q, p + Vector3.UP * 0.6, {"tex": "humo", "tapa": 0.85, "n": 26, "vida": 0.5, "dura": dur, "color": HU.NIEVE, "tam": [0.4, 0.9], "curva": "crece", "forma": "anillo", "r": r * 0.7, "afuera": true, "alza": 0.5, "vel": [0.6, 1.8], "gira": 90.0})


## Todo el peso para un lado. Barre con las dos juntas, y la nieve se levanta como ola.
func hachazo_de_lado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var al := float(ctx["mec"].get("alcance", 3))
	var ang := deg_to_rad(float(ctx["mec"].get("angulo", 120)))
	var p := q.global_position
	Leon.arco(e, p + Vector3.UP * 0.95, d, 1.0, al, ang * 1.15, 0.40, HIELO, 0.10, 0.44, false, 1.0, false, 0.30)
	Leon.arco(e, p + Vector3.UP * 1.12, d, 0.9, al * 0.88, ang, 0.34, Color(1, 1, 1), 0.10, 0.12)
	var n := 11
	var v := []
	for i in n:
		var g := lerpf(-0.5, 0.5, float(i) / (n - 1)) * ang
		v.append([d.rotated(Vector3.UP, g), 0.012 * i])
	HU.muchas(e, p, "BolaNieve0", n, 0.85, func(i: int, t: float) -> Transform3D:      # la ola
		var s := t - float(v[i][1])
		if s <= 0.0:
			return HU._nada()
		var u := clampf(s / 0.70, 0.0, 1.0)
		var h: Vector3 = v[i][0]
		var k := 0.62 * (1.0 - pow(1.0 - minf(1.0, u * 4.0), 2.0)) * (1.0 - smoothstep(0.5, 1.0, u))
		return Transform3D(Basis(Vector3.UP, i * 1.3) * Basis(Vector3.RIGHT, u * 5.0) * HU._esc(k), h * lerpf(0.9, al * 0.98, 1.0 - pow(1.0 - u, 2.2)) + Vector3.UP * (0.12 + 0.75 * sin(PI * minf(1.0, u * 1.3)) * (1.0 - 0.4 * u))))
	Luz.soltar(e, p + d * 0.8 + Vector3.UP * 0.3, {"tex": "humo", "tapa": 0.9, "n": 24, "vida": 0.65, "color": HU.NIEVE, "tam": [0.5, 1.1], "curva": "crece", "dir": (d + Vector3.UP * 0.25).normalized(), "abre": rad_to_deg(ang) * 0.42, "vel": [al * 1.2, al * 2.1], "freno": al * 1.8, "gira": 50.0})
	HU.esquirlas(e, p + d * al * 0.5 + Vector3.UP * 0.6, 12, 3.6, 0.38, d)
	var vista := {"e": e, "d": d}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			_filo_h(vista["e"], Leon._pecho_de(o), vista["d"], 1.57, 1.15)


## La suelta y la va a buscar. Es la suya, con los colores que lleve: sale zumbando, pega y le vuelve sola a la mano, que para algo la tiene amarrada.
func hacha_voladora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := q.global_position + Vector3.UP * 1.15 * Leon._porte(q) + (ctx["dir"] as Vector3) * 0.6
	var o = ctx["principal"]
	var a_: Vector3 = _pecho(ctx, 7.0) if o != null else (ctx["punto"] as Vector3) + Vector3.UP * 1.0
	var va := maxf(0.10, float(ctx["t_impacto"]))
	var vu := clampf(0.76 - va, 0.22, 0.60)                                     # en su animación la recibe a los 0,96 de haber empezado
	var h: Node3D = q.vivo.suelta(["Mandoble", "DijeI"])
	var k := Leon._porte(q)
	var a := RG.anima(e, de, va + vu)
	a.add_child(h)
	var cinta := Luz.cinta(e, false, 0.22, 0.13, Color(HIELO, 0.9))
	var d := (a_ - de).normalized()
	var x := Vector3.UP.cross(d).normalized()
	var hj: Dictionary = q.vivo._d["hojas"]["berserker"]
	var eje: Vector3 = q.vivo._v(hj["eje"])
	var medio := eje * float(hj["punta"]) * 0.42
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (va + vu)
		var ida := t < va
		var u := t / va if ida else (t - va) / vu
		var m: Vector3 = q.vivo.lugar("ManoI").origin if is_instance_valid(q) and is_instance_valid(q.vivo) else de
		n.global_position = (de.lerp(a_, u) if ida else a_.lerp(m, u * u)) + (Vector3.UP * 0.35 + x * (0.7 if ida else -0.9)) * sin(PI * u) * 0.8
		var y := eje                                                          # da vueltas de punta a cabo, en el plano en que vuela
		var z := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.UP).normalized()
		h.basis = Basis(x, d.cross(x), d) * Basis(Vector3.RIGHT, t * 26.0) * Basis(y.cross(z), y, z).inverse() * HU._esc(k)
		h.position = -(h.basis * medio)
		cinta.agregar(n.global_position)
	a.al_final = func(_n) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false
	Luz.soltar_en(a, Vector3.ZERO, {"tex": "humo", "tapa": 0.8, "n": 26, "vida": 0.4, "dura": va + vu, "color": HU.NIEVE, "tam": [0.25, 0.55], "curva": "crece", "r": 0.15, "vel": [0.0, 0.5]})
	_tras(ctx, va, func() -> void:
		var r := float(ctx["mec"].get("radio", 1.2))
		_filo_h(e, a_, d, 0.2, 1.4)
		HU.copos(e, a_, 8, r, 0.6)
		Luz.aro(e, a_, d, 0.2, r + 0.4, 0.3, Color(HIELO, 0.95))
		Luz.relampago(e, a_, Color(0.70, 0.92, 1.0), 2.2, 4.0, 0.3))


## Las dos arriba y para abajo. Del hielo salen los colmillos y se cierran sobre el que ya casi no podía.
func ejecutar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var cae := float(ctx["t_impacto"])
	var c := _suelo(ctx, (o as Node3D).global_position if o != null and is_instance_valid(o) else q.global_position + (ctx["dir"] as Vector3) * 1.6)
	var d: Vector3 = ctx["dir"]
	Luz.marca(e, c + Vector3.UP * 0.05, 1.3, cae + 0.15, Color(FURIA, 0.8), "anillo", 2.0)
	var al: float = _alto(o) if o != null and is_instance_valid(o) else 1.8
	var k := clampf(al / 1.8, 0.8, 2.2)
	var a := RG.anima(e, c, cae + 0.75)
	var ab := HU.pieza("Colmillos")
	a.add_child(ab)
	var ar := HU.pieza("Colmillos")
	a.add_child(ar)
	var giro := atan2(-d.x, -d.z)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if o != null and is_instance_valid(o):
			n.global_position = Vector3((o as Node3D).global_position.x, c.y, (o as Node3D).global_position.z)
		var t := f * (cae + 0.75)
		var sale := smoothstep(0.0, 0.14, t)
		var cierra := smoothstep(cae - 0.07, cae + 0.02, t)
		var se_va := 1.0 - smoothstep(cae + 0.45, cae + 0.75, t)
		var tiembla := 0.03 * sin(t * 90.0) * exp(-maxf(0.0, t - cae) * 9.0) * float(t > cae)
		ab.position = Vector3(tiembla, (-0.55 * (1.0 - sale) + 0.42 * cierra) * k, 0)
		ab.basis = Basis(Vector3.UP, giro) * Basis(Vector3.RIGHT, 0.30 * (1.0 - cierra)) * HU._esc(1.65 * k * sale * se_va)
		ar.position = Vector3(-tiembla, (al / k + 0.75 - 1.05 * cierra) * k, 0)
		ar.basis = Basis(Vector3.UP, giro) * Basis(Vector3.RIGHT, -0.30 * (1.0 - cierra)) * Basis(Vector3.BACK, PI) * HU._esc(1.65 * k * sale * se_va)
	_tras(ctx, cae, func() -> void:
		var p: Vector3 = Leon._pecho_de(o) if o != null and is_instance_valid(o) else c + Vector3.UP
		Leon.arco(e, p - d * 0.6, d, 0.9, 2.0, 2.3, 0.32, Color(1.0, 0.55, 0.45), 0.0, 0.40, false, 1.0, true)
		_filo_h(e, p, d, 0.0, 1.6)
		HU.chispas(e, p, 16, 6.0, Vector3.ZERO, RABIA)
		Leon.grietas(e, c, 2.0, 8, Color(1.0, 0.45, 0.35), 1.5)
		HU.polvo_nieve(e, c, 1.5, 16, 0.5, 0.8)
		Luz.relampago(e, p, Color(1.0, 0.60, 0.50), 2.6, 5.0, 0.35))
	_tras(ctx, cae + 0.45, func() -> void: HU.esquirlas(e, c + Vector3.UP * 0.6, 14, 3.4, 0.42))


# ================================================================== BERSERKER · FURIA

## Lo que lleva encima mientras le dura: vapor que le sale del lomo, nieve que se derrite antes de tocarlo.
static func _encendido(q: Node3D, dur: float, rampa: Array, n := 20) -> void:
	Luz.soltar(q, q.global_position + Vector3.UP * 1.1 * HU.crece(q), {"tex": "humo", "tapa": 0.85, "n": n, "vida": 0.8, "dura": dur, "color": HU.NIEVE, "tam": [0.25, 0.6], "curva": "crece", "forma": "anillo", "r": 0.40 * HU.crece(q), "dir": Vector3.UP, "abre": 24.0, "vel": [0.8, 1.8]})
	Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.35, "n": n, "vida": 0.9, "dura": dur, "color": rampa, "tam": [0.08, 0.18], "forma": "anillo", "r": 0.65 * HU.crece(q), "dir": Vector3.UP, "abre": 6.0, "vel": [1.2, 2.6]})


## Se le calienta la sangre: el hielo del suelo se parte, sube vapor, y por un rato pega sin mirar.
func rabia(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var dur := float(ctx["mec"].get("duracion", 8))
	var k := Leon._porte(q)
	Leon.grietas(e, p, 2.2, 9, Color(1.0, 0.42, 0.32), 1.8)
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 2.6, 0.45, FURIA)
	HU.esquirlas(e, p, 12, 4.0, 0.36)
	HU.polvo_nieve(e, p, 1.4, 16, 0.7, 0.8)
	Luz.relampago(e, p + Vector3.UP * 1.2, Color(1.0, 0.50, 0.40), 2.6, 6.0, 0.5)
	_encendido(q, dur, RABIA, 26)
	var a := RG.anima(q, p, 1.3)                                               # el lobo que se le sale por la espalda
	var fr := Leon._frente(q)
	var m := HU.espectro(Color(1.0, 0.36, 0.28), Color(1.0, 0.80, 0.60), 0.95, 0.55)
	var l := HU.pieza("LoboCab", m)
	a.add_child(l)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = q.global_position
		l.global_position = q.global_position + (Vector3.UP * (1.7 + 0.8 * f) - fr * 0.55) * k
		l.global_rotation = Vector3(-0.35 - 0.12 * sin(f * 60.0) * (1.0 - f), atan2(fr.x, fr.z), 0)
		l.scale = Vector3.ONE * 2.1 * k * smoothstep(0.0, 0.18, f)
		m.set_shader_parameter("abre", smoothstep(0.55, 1.0, f))


## Un salto de los que no se piensan. Cae con todo, y el hielo del lago se parte en estrella.
func salto_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var de := q.global_position
	var cae := maxf(0.2, float(ctx["t_impacto"]))
	HU.polvo_nieve(e, de, 1.2, 16, 0.7, 0.8)
	HU.esquirlas(e, de, 6, 2.8, 0.28)
	Leon.grietas(e, de, 1.2, 6, Color(0.60, 0.90, 1.0), 1.0)
	Luz.marca(e, _suelo(ctx, ctx["punto"]) + Vector3.UP * 0.05, 1.7, cae, Color(FURIA, 0.8), "anillo", 1.5)
	_tras(ctx, cae, func() -> void: _revienta(ctx, _suelo(ctx, q.global_position + Leon._frente(q) * 0.7), 2.4, 1.0))


## El hielo que revienta desde un punto: grietas, placas que se levantan alrededor y un anillo de nieve.
static func _revienta(ctx: Dictionary, p: Vector3, r: float, k: float) -> void:
	var e: Node = ctx["escena"]
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, r, 0.40, Color(0.80, 0.96, 1.0))
	Leon.grietas(e, p, r * 1.1, 10, Color(0.60, 0.92, 1.0), 1.7)
	HU.polvo_nieve(e, p, r * 0.8, 24, 0.55, 1.0)
	HU.esquirlas(e, p, int(18 * k), 5.0 * k, 0.46)
	for m in 2:
		var n := 7
		HU.muchas(e, p, "Carambano%d" % m, n, 1.35, func(i: int, t: float) -> Transform3D:
			var g := TAU * (i + 0.5 * m) / n + 0.3
			var s := t - 0.03 - 0.05 * m
			var z: float = RG._brota(s, 1.30 - 0.05 * m, 0.10, 0.38) * [0.85, 0.60][m] * k
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, 0.62) * HU._esc(z), Vector3(cos(g), 0, sin(g)) * r * [0.78, 0.48][m]))
	Luz.relampago(e, p + Vector3.UP * 0.6, Color(0.70, 0.93, 1.0), 2.8, 6.0, 0.35)
	Luz.destello(e, p + Vector3.UP * 0.4, 2.4 * k, 0.22, Color(0.92, 0.99, 1.0, 0.95))


## Con la frente, que es donde tiene el casco. Se ven estrellas: las suyas y las del otro.
func cabezazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var d: Vector3 = ctx["dir"]
	var p := _pecho(ctx, 1.4) + Vector3.UP * 0.35
	Luz.aro(e, p, d, 0.15, 1.5, 0.28, Color(1, 1, 1, 0.95))
	Luz.aro(e, p + d * 0.1, d, 0.10, 0.9, 0.36, Color(HIELO, 0.95))
	Luz.destello(e, p, 2.0, 0.22, Color(1.0, 0.97, 0.88, 0.98))
	HU.esquirlas(e, p, 10, 3.4, 0.34, d)
	HU.chispas(e, p, 14, 5.0)
	HU.polvo_nieve(e, q.global_position, 1.0, 9, 0.4, 0.6, d)
	for quien in [q, o]:
		if quien == null or not is_instance_valid(quien):
			continue
		var al: float = _alto(quien) + 0.15 if quien != q else 2.05 * Leon._porte(q) / 1.196 + 0.05
		var dur := 1.3 if quien != q else 0.8
		var n := 4 if quien != q else 3
		var a := HU.muchas(quien, (quien as Node3D).global_position, "Estrella", n, dur, func(i: int, t: float) -> Transform3D:
			var g := TAU * i / n + t * 6.5
			return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, 1.2) * Basis(Vector3.UP, t * 5.0) * HU._esc(0.30 * RG._brota(t - 0.05 * i, dur - 0.05 * i, 0.16, 0.25)), Vector3(cos(g), 0.10 * sin(t * 8.0 + i), sin(g)) * Vector3(0.50, 1, 0.50) + Vector3.UP * al))
		a.position = Vector3.ZERO


## El grampón entero contra el hielo.
func pisoton_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	_revienta(ctx, q.global_position, float(ctx["mec"].get("radio", 3)), 1.0)
	var e: Node = ctx["escena"]
	var a := RG.anima(e, q.global_position + Vector3.UP * 0.07, 1.5)
	var h := HU.pieza("Huella", HU.espectro(Color(0.75, 0.95, 1.0), Color(1, 1, 1), 1.0, 0.95))      # y le queda marcada la pata
	a.add_child(h)
	var fr := Leon._frente(q)
	h.rotation.y = atan2(fr.x, fr.z)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		h.scale = Vector3.ONE * 2.6 * (1.0 + 0.4 * exp(-f * 25.0))
		(h.material_override as ShaderMaterial).set_shader_parameter("alfa", 1.0 - smoothstep(0.5, 1.0, f))


## Las cuatro patas en marcha y ningún freno: ráfagas que le corren por el cuerpo y copos que no alcanzan a caer.
func frenesi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var p := q.global_position
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 2.4, 0.42, Color(1.0, 0.60, 0.55))
	HU.polvo_nieve(e, p, 1.3, 14, 0.6, 0.7)
	HU.chispas(e, p + Vector3.UP, 18, 5.0, Vector3.ZERO, RABIA)
	_encendido(q, dur, RABIA, 14)
	var a := HU.muchas(q, p, "Luna", 3, dur, func(i: int, t: float) -> Transform3D:      # tres filos de viento que lo rodean
		var g := TAU * i / 3.0 + t * 8.5
		var z := smoothstep(0.0, 0.25, t) * (1.0 - smoothstep(dur - 0.4, dur, t))
		return Transform3D(Basis(Vector3.UP, -g) * Basis(Vector3.RIGHT, PI * 0.5 + 0.25 * sin(t * 2.0 + i)) * HU._esc(1.55 * z), Vector3.UP * (0.45 + 0.50 * i + 0.10 * sin(t * 3.0 + i))), HU.espectro(Color(0.75, 0.94, 1.0), Color(1, 1, 1), 0.9, 0.45))
	a.position = Vector3.ZERO


# ================================================================== BERSERKER · AGUANTE

## Avisa una sola vez. El aire se congela alrededor de lo que dijo.
func grunido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 4))
	var bo := HU._boca(q)
	var fr := Leon._frente(q)
	for k in 4:
		_tras(ctx, 0.13 * k, func() -> void:
			Luz.onda(e, p + Vector3.UP * 0.07, 0.5, r * (0.70 + 0.10 * k), 0.55, Color(0.62, 0.72, 1.0, 0.75))
			Luz.aro(e, bo + fr * 0.2, fr, 0.10, 0.85, 0.32, Color(0.85, 0.94, 1.0, 0.8)))
	Luz.soltar(e, bo, {"tex": "humo", "tapa": 0.9, "n": 20, "vida": 0.8, "dura": 0.45, "color": HU.NIEVE, "tam": [0.25, 0.7], "curva": "crece", "dir": (fr - Vector3.UP * 0.15).normalized(), "abre": 22.0, "vel": [1.4, 3.0], "freno": 2.2})
	HU.muchas(e, p, "Esquirla2", 20, 1.1, func(i: int, t: float) -> Transform3D:      # el piso vibra y el hielo suelto salta
		var g := i * 2.39996
		var d := r * sqrt((i + 0.5) / 20.0)
		var salto := absf(sin(t * 15.0 + i * 1.3)) * 0.30 * (1.0 - t / 1.1) * smoothstep(0.0, 0.1, t - d * 0.05)
		return Transform3D(Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, 1.3 + salto) * HU._esc(0.30 * smoothstep(0.0, 0.1, t - d * 0.05) * (1.0 - smoothstep(0.8, 1.1, t))), Vector3(cos(g), 0, sin(g)) * d + Vector3.UP * (0.05 + salto)))
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			HU._carita_de_susto(vista["e"], o)


## Respira hondo, le vuelve el alma al cuerpo y se come un copo.
func segundo_aire(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var k := Leon._porte(q)
	HU.muchas(e, p, "Copito", 18, 0.75, func(i: int, t: float) -> Transform3D:      # el aire frío que se traga
		var u := clampf((t - 0.012 * i) / 0.52, 0.0, 1.0)
		var g := i * 2.39996 + u * 2.4
		var de := Vector3(cos(g), 0, sin(g)) * 2.0 * (1.0 - u) + Vector3.UP * (0.3 + 1.6 * fmod(i * 0.618, 1.0))
		return Transform3D(Basis(Vector3.UP, g) * HU._esc(0.22 * smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.88, 1.0, u))), de.lerp(Vector3.UP * 1.15 * k, u * u)))
	_tras(ctx, 0.50, func() -> void:
		var c := q.global_position + Vector3.UP * 1.1 * k
		Luz.destello(e, c, 2.2, 0.40, Color(1.0, 0.80, 0.84, 0.9), "suave")
		Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.3, 1.9, 0.5, Color(1.0, 0.70, 0.80))
		HU.copos(e, c, 8, 1.1, 0.7, 1.2, 0.2)
		var a := HU.muchas(q, q.global_position, "Corazon", 5, 1.5, func(i: int, t: float) -> Transform3D:
			var g := TAU * i / 5.0 + t * 1.6
			var s := t - 0.07 * i
			return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.BACK, 0.15 * sin(t * 6.0 + i)) * HU._esc(0.42 * RG._brota(s, 1.5 - 0.07 * i, 0.22, 0.4)), Vector3(cos(g), 0, sin(g)) * 0.85 + Vector3.UP * (0.5 + 1.25 * maxf(0.0, s))))
		a.position = Vector3.ZERO
		Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.3, "n": 20, "vida": 1.0, "dura": 0.6, "color": [[0.0, Color(1.0, 0.75, 0.82, 0.0)], [0.2, Color(1.0, 0.70, 0.80, 0.95)], [1.0, Color(0.70, 0.90, 1.0, 0.0)]], "tam": [0.08, 0.18], "forma": "anillo", "r": 0.6 * HU.crece(q), "dir": Vector3.UP, "abre": 6.0, "vel": [1.0, 2.2]}))


## Choca las dos hachas y los llama a todos: «¡acá!». Un lobo de hielo enorme aúlla con él.
func rugido_de_reto(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p := q.global_position
	var r := float(ctx["mec"].get("radio", 4))
	var k := Leon._porte(q)
	var fr := Leon._frente(q)
	var m := HU.espectro(Color(0.72, 0.93, 1.0), Color(1, 1, 1), 0.92, 0.60)
	var a := RG.anima(e, p, 1.4)
	var l := HU.pieza("LoboCab", m)
	a.add_child(l)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * 1.4
		l.position = (Vector3.UP * (2.25 + 0.30 * smoothstep(0.0, 0.3, t)) - fr * 0.7) * k
		l.basis = Basis(Vector3.UP, atan2(fr.x, fr.z)) * Basis(Vector3.RIGHT, -0.20 - 0.30 * smoothstep(0.08, 0.30, t) + 0.05 * sin(t * 50.0) * float(t < 0.8)) * HU._esc(2.1 * k * smoothstep(0.0, 0.16, t))
		m.set_shader_parameter("abre", smoothstep(0.62, 1.0, f))
	for j in 3:
		_tras(ctx, 0.12 * j, func() -> void:
			Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * j), 0.4, r, 0.55, Color(1.0, 0.55, 0.45, 0.85) if j == 1 else Color(0.80, 0.96, 1.0, 0.9)))
	HU.chispas(e, (_hacha(q, "I") + _hacha(q, "D")) * 0.5, 20, 5.0, Vector3.ZERO, Luz.CHISPA)
	HU.polvo_nieve(e, p, r * 0.6, 20, 0.4, 0.8)
	Leon.grietas(e, p, 1.8, 8, Color(0.60, 0.92, 1.0), 1.4)
	var vista := {"e": e}
	ctx["al_golpe"] = func(o: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(vista["e"]):
			var b := RG.anima(o, o.global_position, 1.3)                       # la huella roja que los marca
			var h := HU.pieza("Huella", HU.espectro(FURIA, Color(1.0, 0.8, 0.6), 1.0, 0.95))
			b.add_child(h)
			var al := _alto(o) + 0.45
			b.paso = func(n: Node3D, f: float, _dt: float) -> void:
				n.position = Vector3.ZERO
				h.position.y = al + 0.06 * sin(f * 20.0)
				RG._de_cara(h)
				h.basis = h.basis.orthonormalized() * Basis(Vector3.RIGHT, PI * 0.5) * HU._esc(0.75 * RG._brota(f * 1.3, 1.3, 0.18, 0.3))


## Se pone las planchas del freno: seis placas de hierro escarchado que le giran alrededor y se turnan para recibir.
func aguante_de_hierro(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var p := q.global_position
	var k := Leon._porte(q)
	var a := HU.muchas(q, p, "PlacaH", 6, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 6.0 + t * 1.5
		var z: float = RG._brota(t - 0.05 * i, dur - 0.05 * i, 0.26, 0.35)
		var ce := 1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.35, t - 0.05 * i))            # llegan de afuera y encajan
		return Transform3D(Basis(Vector3.UP, PI * 0.5 - g) * Basis(Vector3.RIGHT, -0.10) * HU._esc(0.74 * k * z), Vector3(cos(g), 0, sin(g)) * 0.98 * k / ce + Vector3.UP * (0.95 + 0.10 * sin(t * 2.0 + i * 2.1)) * k))
	a.position = Vector3.ZERO
	for i in 6:
		_tras(ctx, 0.12 + 0.05 * i, func() -> void:
			var g := TAU * i / 6.0 + 0.2
			HU.chispas(e, q.global_position + Vector3(cos(g), 0.95, sin(g)) * k, 5, 3.0, Vector3.ZERO, Luz.CHISPA))
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 2.2, 0.5, HIELO)
	Luz.soltar(q, p + Vector3.UP * 0.15, {"tex": "destello", "tapa": 0.3, "n": 12, "vida": 1.1, "dura": dur, "color": [[0.0, Color(0.75, 1.0, 0.80, 0.0)], [0.2, Color(0.75, 1.0, 0.82, 0.9)], [1.0, Color(0.60, 0.90, 1.0, 0.0)]], "tam": [0.07, 0.15], "forma": "anillo", "r": 0.7, "dir": Vector3.UP, "abre": 6.0, "vel": [0.7, 1.5]})


## No hay quién lo pare; a él tampoco se le ocurre cómo. El trineo de aurora le va detrás, los patines sacan chispas y la nieve se aparta.
func imparable(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var p := q.global_position
	Luz.onda(e, p + Vector3.UP * 0.07, 0.3, 2.8, 0.45, Color(0.85, 0.96, 1.0))
	Leon.grietas(e, p, 1.9, 8, Color(0.60, 0.92, 1.0), 1.4)
	HU.polvo_nieve(e, p, 1.6, 18, 0.6, 0.9)
	Luz.relampago(e, p + Vector3.UP, Color(0.75, 0.95, 1.0), 2.6, 6.0, 0.4)
	var a := RG.anima(e, p, dur)
	var tr := HU.pieza("Trineo", HU.espectro(Color(0.55, 0.92, 1.0), Color(1, 1, 1), 0.15, 0.60))
	a.add_child(tr)
	var donde := [p - Leon._frente(q) * 2.4, Leon._frente(q)]
	var cintas := [Luz.cinta(e, false, 0.6, 0.06, Color(HIELO, 0.8)), Luz.cinta(e, false, 0.6, 0.06, Color(HIELO, 0.8))]
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		if not is_instance_valid(q):
			return
		var t := f * dur
		var h: Vector3 = donde[0]
		var v: Vector3 = q.global_position - h
		v.y = 0.0
		if v.length() > 1.75:                                                 # lo arrastra: siempre a la misma distancia
			h += v.normalized() * (v.length() - 1.75)
			donde[1] = (donde[1] as Vector3).lerp(v.normalized(), minf(1.0, dt * 9.0)).normalized()
		h.y = lerpf(h.y, q.global_position.y, minf(1.0, dt * 10.0))
		donde[0] = h
		var d: Vector3 = donde[1]
		tr.global_position = h + Vector3.UP * (0.02 + 0.03 * sin(t * 17.0))
		tr.basis = Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.BACK, 0.04 * sin(t * 11.0)) * HU._esc(1.30 * RG._brota(t, dur, 0.35, 0.4))
		var x := d.cross(Vector3.UP) * 0.34
		for i in 2:
			if is_instance_valid(cintas[i]):
				cintas[i].agregar(h + x * (1.0 - 2.0 * i) + Vector3.UP * 0.06)
	a.al_final = func(_n) -> void:
		for c in cintas:
			if is_instance_valid(c):
				c.sigue = false
	_encendido(q, dur, HU.ESCARCHA, 14)


# ================================================================== EL GOLPE DE SIEMPRE

## Lo que tira el Brujo con el báculo: un secreto. Lleva el color de su elemento, y el brillo de la rareza de su arma. -1 = que lo dibuje el de siempre.
static func basico(e: Node, q: Node3D, arma: String, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento := "") -> float:
	if not q.vivo.con_arma or arma != "baculo":
		return -1.0
	var c: Color = {"oscuridad": AURORA[2], "electrico": Color(1.0, 0.90, 0.45), "luz": Color(1.0, 0.94, 0.62), "fuego": Color(1.0, 0.55, 0.30), "naturaleza": Color(0.62, 0.95, 0.45), "agua": HIELO}.get(elemento, AURORA[0])
	var de := _frasco(q)
	var t := maxf(0.06, desde.distance_to(hasta) / rapidez)
	var n := randi() % 4
	var a := RG.anima(e, de, t)
	var s := HU.pieza("Secreto%d" % n)
	a.add_child(s)
	var d := (hasta - de).normalized()
	var cinta := Luz.cinta(e, false, 0.26, 0.12, Color(brillo[0] if not brillo.is_empty() else c, 0.9))
	a.paso = func(m: Node3D, f: float, _dt: float) -> void:
		m.global_position = de.lerp(hasta, f) + Vector3.UP * 0.14 * sin(f * TAU)
		s.basis = Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, 1.1) * Basis(Vector3.BACK, 0.5 * sin(f * 14.0)) * HU._esc(0.46 * minf(1.0, 0.4 + f * 5.0))
		cinta.agregar(m.global_position)
	a.al_final = func(_m) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false
		if is_instance_valid(e) and e.is_inside_tree():
			Luz.destello(e, hasta, 0.9, 0.18, Color(c, 0.95))
			Luz.aro(e, hasta, d, 0.1, 0.75, 0.24, Color(AURORA[(n + 1) % 4], 0.9))
			_luces(e, hasta, 9, 0.4, 2.6, 0.15)
		if al_llegar.is_valid():
			al_llegar.call()
	Luz.destello(e, de, 0.55, 0.16, Color(c, 0.9))
	return t
