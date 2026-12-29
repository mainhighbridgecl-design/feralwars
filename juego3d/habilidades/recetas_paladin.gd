extends RefCounted
## Cómo se ven las quince habilidades del Paladín (la clase del Mastín tibetano, que también eligen el Rottweiler y el Pastor alemán). Las llama Recetas.dibujar en la pantalla de
## cada uno; lo que hacen está en paladin.gd y sus números en herramientas/paladin_datos.py.
##
## Todo sale de lo que él lleva: la puerta del refugio, el farol, la cuerda, la maza y la cumbre del casco. La luz es la del farol, tibia y dorada; el rojo, solo cuando paga con vida.
## Con el modelo que tiene esqueleto (q.vivo) cada cosa nace del hueso que toca; con los de vóxeles, del lugar donde estaría. Las piezas las hace mastin_tibetano_efectos.py.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Montana := preload("res://juego3d/habilidades/recetas_montana.gd")
const Son := preload("res://juego3d/audio/son.gd")
const CRUZ := preload("res://juego3d/materiales/cruz_luz.gdshader")
const CORTINA := preload("res://juego3d/materiales/cortina_luz.gdshader")
const SOGA := preload("res://juego3d/materiales/soga_luz.gdshader")

const FAROL := Color(1.0, 0.70, 0.26)
const TIBIA := Color(1.0, 0.92, 0.68)
const ROJO := Color(1.0, 0.16, 0.08)
const MOTAS := [[0.0, Color(1.0, 0.95, 0.78, 0.0)], [0.15, Color(1.0, 0.90, 0.60, 1.0)], [0.7, Color(1.0, 0.66, 0.24, 0.9)], [1.0, Color(1.0, 0.42, 0.08, 0.0)]]
## Puerta voladora: lo que tarda en llegar a la punta, en dar la vuelta y en volverle al brazo (paladin.gd pega con estos mismos).
const IDA := 0.45
const GIRA := 0.06
const VUELTA := 0.48
const PUERTA_DE_LUZ := 1.7                                 # sus tablas son oscuras: hechas luz hay que subirlas
const HABILIDADES := ["portazo", "puerta_voladora", "echar_la_tranca", "aldabazo", "cinco_portazos", "mazazo_en_cruz", "luz_del_farol", "pisoton_de_luz", "gran_cruz",
		"cae_la_cumbre", "cordada", "refugio", "sacrificio", "canto_de_la_montana"]      # Provocar sigue en recetas_montana.gd y recetas_perros.gd


static func tiene(id: String) -> bool:
	return id.begins_with("mastin_tibetano__") and id.get_slice("__", 1) in HABILIDADES


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ de dónde sale cada cosa

static func _vivo(q: Node3D) -> Node3D:
	var v = q.get("vivo")
	return v if v != null and is_instance_valid(v) and v.has_method("puerta") and v.tiene_puerta() else null


static func _frente(q: Node3D) -> Vector3:
	var v = q.get("vivo")
	if v != null and is_instance_valid(v):
		return Leon._frente(q)
	var a: float = q.angulo() if q.has_method("angulo") else float(q.get("_angulo") if q.get("_angulo") != null else 0.0)
	return Vector3(sin(a), 0, cos(a))


static func _lado(f: Vector3) -> Vector3:
	return Vector3(f.z, 0, -f.x)                              # su izquierda: el brazo de la puerta


## La puerta, en el mundo: el centro, y sus ejes (x a lo ancho, y hacia arriba, z hacia donde mira). La escala es la de su porte.
static func _puerta(q: Node3D) -> Transform3D:
	var v := _vivo(q)
	if v != null:
		return v.puerta()
	var f := _frente(q)
	return Transform3D(Basis(Vector3.UP.cross(f), Vector3.UP, f), q.global_position + f * 0.72 + _lado(f) * 0.30 + Vector3.UP * 0.86)


static func _lugar(q: Node3D, hueso: String, otro: Vector3) -> Vector3:
	var v := _vivo(q)
	if v != null:
		return v.lugar(hueso).origin
	var f := _frente(q)
	return q.global_position + _lado(f) * otro.x + Vector3.UP * otro.y + f * otro.z


static func _maza(q: Node3D) -> Vector3:
	var v := _vivo(q)
	if v != null:
		return v.punta_arma()
	var f := _frente(q)
	return q.global_position - _lado(f) * 0.55 + Vector3.UP * 1.5 + f * 0.25


static func _pecho(q: Node3D) -> Vector3:
	var v := _vivo(q)
	if v == null:
		return q.global_position + Vector3.UP * 1.05 + _frente(q) * 0.30
	return v.lugar("Torso") * Vector3(0, 0.26, 0.42)


static func _porte(q: Node3D) -> float:
	return Leon._porte(q)


static func _calidad(q: Node3D) -> int:
	return Leon._calidad(q)


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		Leon._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	p.y = ctx["lanzador"]._suelo(p, p.y)
	return p


static func _sacude(q: Node3D, fuerza: float, dur: float) -> void:
	var c = q.get("camara")
	if c != null and is_instance_valid(c) and c.has_method("sacudir"):
		c.sacudir(fuerza, dur)


static func _luz_de(color := FAROL, borde := TIBIA, alfa := 0.92, pinta := 0.66) -> ShaderMaterial:
	var m := Montana.espiritu(color, borde, alfa)
	m.set_shader_parameter("pinta", pinta)
	return m


## Muchas piezas iguales, de luz: donde(i, segundos) -> Transform3D.
static func _muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, mat: Material, donde: Callable) -> Kit.Animado:
	var a := Montana.muchas(padre, pos, nombre, n, dur, donde)
	(a.get_child(0) as MultiMeshInstance3D).material_override = mat
	return a


const NADA := Transform3D(Basis(Vector3(0.001, 0, 0), Vector3(0, 0.001, 0), Vector3(0, 0, 0.001)), Vector3(0, -3, 0))


## Una barra de luz que se clava en el aire y se va: con dos cruzadas queda la cruz del mazazo.
static func _barra(e: Node, a: Vector3, b: Vector3, ancho: float, dur: float, color := FAROL) -> void:
	var n := Kit.animado(e, a.lerp(b, 0.5), dur)
	var h := Luz.Haz.new(color, Color(1.0, 0.98, 0.90))
	n.add_child(h)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var sale := 1.0 - pow(1.0 - minf(1.0, f / 0.16), 3.0)
		h.apuntar(a, a.lerp(b, maxf(0.05, sale)), ancho * (1.0 - 0.75 * smoothstep(0.35, 1.0, f)), 1.0 - smoothstep(0.45, 1.0, f))
	n.paso.call(n, 0.02, 0.0)


## Una puerta hecha luz que sale pegando y se deshace. base: sus ejes; corre: cuánto avanza.
static func _puertazo(e: Node, de: Vector3, base: Basis, tam: float, corre: float, dur: float, color := FAROL) -> void:
	var m := _luz_de(color)
	m.set_shader_parameter("realce", PUERTA_DE_LUZ)
	var a := Kit.animado(e, de, dur)
	var mi := Montana.pieza("Puerta", m)
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var va := 1.0 - pow(1.0 - f, 3.0)
		n.global_position = de + base.z * corre * va
		mi.basis = base * Basis.from_scale(Vector3.ONE * tam * lerpf(0.72, 1.16, va))
		m.set_shader_parameter("abre", smoothstep(0.35, 1.0, f))
	a.paso.call(a, 0.0, 0.0)


static func _hacia(d: Vector3, sube := 0.0, ladea := 0.0) -> Basis:
	return Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, -sube) * Basis(Vector3.BACK, ladea)


## Una vuelta de luz que se levanta del suelo como una cortina y se apaga. sube: cuánto se despega mientras se va.
static func _corona(padre: Node, p: Vector3, r: float, alto: float, dur: float, espera := 0.0, color := FAROL, fuerza := 1.0, sube := 0.0) -> Kit.Animado:
	var m := ShaderMaterial.new()
	m.shader = CORTINA
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("nucleo", color.lerp(Color(1.0, 0.98, 0.90), 0.75))
	var a := Kit.animado(padre, p, espera + dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _malla_corona(r, alto)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var s := f * (espera + dur) - espera
		mi.visible = s > 0.0
		if s <= 0.0:
			return
		var crece := 1.0 - pow(1.0 - minf(1.0, s / 0.11), 3.0)
		mi.scale = Vector3(lerpf(0.78, 1.0, crece), maxf(0.01, crece), lerpf(0.78, 1.0, crece))
		mi.position.y = sube * smoothstep(0.0, dur, s) - 0.05
		m.set_shader_parameter("late", exp(-s * 2.6))
		m.set_shader_parameter("alfa", fuerza * (1.0 - smoothstep(dur * 0.35, dur, s)))
	a.paso.call(a, 0.0, 0.0)
	return a


static func _malla_corona(r: float, alto: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 40
	for i in n:
		var q := []
		for v in [[i, 0.0], [i + 1, 0.0], [i + 1, 1.0], [i, 0.0], [i + 1, 1.0], [i, 1.0]]:
			var g := TAU * float(v[0]) / n
			var x := r * (1.0 + 0.10 * float(v[1]))                    # se abre un poco arriba
			q.append([Vector2(g * maxf(r, 0.8), v[1]), Vector3(sin(g) * x, alto * float(v[1]), cos(g) * x)])
		for v in q:
			st.set_uv(v[0])
			st.set_uv2(Vector2.ZERO)
			st.add_vertex(v[1])
	return st.commit()


# ------------------------------------------------------------------ escudo

## La puerta en plena cara: sale hecha luz dos pasos más allá y se lleva por delante al que haya.
func portazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var o = ctx["principal"]
	var de: Vector3 = q.global_position + Vector3.UP * 0.80 * k0 + d * 0.75 * k0
	_puertazo(e, de, _hacia(d), 0.95 * k0, 1.7, 0.46)
	var p: Vector3 = de + d * 0.55
	Luz.destello(e, p, 2.1, 0.20, Color(1.0, 0.95, 0.80, 1.0))
	Luz.aro(e, p, d, 0.2, 1.45, 0.30, Color(1.0, 0.86, 0.52, 1.0))
	_tras(ctx, 0.07, func() -> void: Luz.aro(e, p + d * 0.8, d, 0.2, 1.05, 0.28, Color(1.0, 0.78, 0.40, 0.8)))
	Leon.chispas(e, p, 18, 7.0, Luz.CHISPA, d, 55.0)
	Luz.soltar(e, p, {"tex": "trazo", "larga": 9.0, "tapa": 0.4, "n": 12, "vida": 0.30, "color": MOTAS, "tam": [0.05, 0.10], "forma": "esfera", "r": 0.55 * k0, "dir": d, "abre": 4.0, "vel": [6.0, 9.5], "freno": 12.0})
	Montana.polvo(e, q.global_position + d * 0.8, 1.1, 9, 0.3, 0.5)
	if o != null and is_instance_valid(o) and (o as Node3D).global_position.distance_to(q.global_position) < 3.4:
		Montana._mareo(o)


## La lanza acostada, dando vueltas: la suya, la de verdad. Va derecho, pega a todos y le vuelve al brazo.
func puerta_voladora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var total := IDA + GIRA + VUELTA
	ctx["al_golpe"] = func(o: Node3D) -> void:
		var p := Leon._pecho_de(o, 0.5)
		Luz.destello(e, p, 1.7, 0.18, Color(1.0, 0.94, 0.76, 1.0))
		Luz.aro(e, p, Vector3.UP, 0.2, 1.3, 0.28, Color(1.0, 0.80, 0.42, 1.0))
		Leon.chispas(e, p, 14, 6.5)
		Son.ef("impacto_contundente", p, -3.0)
	_tras(ctx, maxf(0.01, float(ctx["t_impacto"])), func() -> void:
		var v := _vivo(q)
		var s := q.global_position
		var alto := Vector3.UP * 0.98 * k0
		var lejos: Vector3 = s + d * float(ctx["mec"].get("alcance", 8)) + alto
		var suya: Node3D = v.suelta(["Puerta", "Argolla", "Asa", "Farol"]) if v != null else null
		var a := Kit.animado(e, s + alto + d * 1.1 * k0, total)
		var eje := Node3D.new()
		a.add_child(eje)
		if suya != null:                                          # viene en las medidas de su hueso: acostada y girando sobre su centro
			suya.transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3.ZERO) * (v.puerta_en_su_hueso() as Transform3D).affine_inverse()
			var con := Node3D.new()
			con.scale = Vector3.ONE * k0
			con.add_child(suya)
			eje.add_child(con)
			v.esconder("Puerta", total - 0.02)
		else:
			var mi := Montana.pieza("Puerta", _luz_de())
			mi.basis = Basis(Vector3.RIGHT, -PI / 2.0) * Basis.from_scale(Vector3.ONE * 0.95)
			eje.add_child(mi)
		for k in 2:                                               # el filo de luz que dejan las dos puntas
			var m := ShaderMaterial.new()
			m.shader = Leon.FILO
			m.set_shader_parameter("color", FAROL)
			m.set_shader_parameter("tapa", 0.7)
			m.set_shader_parameter("cola", 0.05)
			var filo := MeshInstance3D.new()
			filo.mesh = Leon._malla_arco(2.3, 0.34, 0.05)
			filo.material_override = m
			filo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			filo.rotation.y = PI * k + 0.45
			filo.scale = Vector3(-1.0, 1.0, 1.0) * 1.04 * k0
			eje.add_child(filo)
		var lado := _lado(d)
		var t := [0.0]
		a.paso = func(n: Node3D, _f: float, dt: float) -> void:
			t[0] = float(t[0]) + dt
			var x := float(t[0])
			var p: Vector3
			if x < IDA:
				p = (s + alto + d * 1.1 * k0).lerp(lejos, x / IDA) + lado * 0.22 * sin(PI * x / IDA)
			elif x < IDA + GIRA:
				p = lejos + d * 0.25 * sin(PI * (x - IDA) / GIRA)
			else:
				var f := minf(1.0, (x - IDA - GIRA) / VUELTA)
				var mano: Vector3 = (v.lugar("ManoD").origin if v != null and is_instance_valid(v) else (q.global_position + alto + _frente(q) * 0.7)) if is_instance_valid(q) else lejos
				p = lejos.lerp(mano, f) - lado * 0.22 * sin(PI * f)
			p.y = maxf(p.y, _suelo(ctx, p).y + 0.55)
			n.global_position = p
			eje.rotation = Vector3(0.10 * sin(x * 9.0), x * 23.0, 0.08 * cos(x * 7.0))
		a.paso.call(a, 0.0, 0.0)
		Luz.soltar(a, a.global_position, {"tex": "chispa", "tapa": 0.3, "n": 46, "vida": 0.45, "dura": total - 0.05, "color": MOTAS, "tam": [0.06, 0.16], "forma": "anillo", "r": 0.85 * k0, "hueco": 0.5, "dir": Vector3.UP, "abre": 80.0, "vel": [0.2, 0.9]})
		Luz.soltar(a, a.global_position, {"tex": "suave", "tapa": 0.35, "n": 22, "vida": 0.26, "dura": total - 0.05, "color": MOTAS, "tam": [0.5, 0.9], "forma": "esfera", "r": 0.25, "vel": [0.0, 0.2]})
		Luz.aro(e, s + alto + d * 1.0 * k0, d, 0.3, 1.5, 0.30, Color(1.0, 0.84, 0.48, 1.0))
		Montana.polvo(e, s + d * 0.5, 1.0, 8, 0.3, 0.5)
		Son.ef("mt_vuela", s + alto, 0.0, 1.0, 0.0)
		a.al_final = func(_n: Kit.Animado) -> void:
			if not is_instance_valid(q) or not is_instance_valid(e):
				return
			var p := _puerta(q)
			Luz.destello(e, p.origin, 1.7, 0.18, Color(1.0, 0.95, 0.80, 1.0))
			Luz.aro(e, p.origin, p.basis.z, 0.3, 1.25, 0.28, Color(1.0, 0.84, 0.48, 0.9))
			Montana.polvo(e, q.global_position - _frente(q) * 0.2, 1.1, 9, 0.3, 0.5)
			Son.ef("mt_puerta", p.origin, -3.0))


## Cruza la tranca por delante de la puerta, de luz: ahí queda mientras aguante, y suena cada vez que para un golpe.
func echar_la_tranca(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var k0 := _porte(q)
	var m := _luz_de(Color(1.0, 0.74, 0.30), Color(1.0, 0.97, 0.82), 0.95)
	var a := Kit.animado(q, q.global_position, dur)
	var mi := Montana.pieza("Tranca", m)
	a.add_child(mi)
	a.set_meta("golpe", -9.0)
	q.set_meta("tranca", a)
	var t := [0.0]
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		t[0] = float(t[0]) + dt
		var x := float(t[0])
		var p := _puerta(q)
		var entra := 1.0 - pow(1.0 - clampf((x - 0.10) / 0.125, 0.0, 1.0), 3.0)
		var late := exp(-maxf(0.0, n.t - float(n.get_meta("golpe"))) * 7.0) if float(n.get_meta("golpe")) >= 0.0 else 0.0
		var golpe := 1.0 + 0.30 * late + 0.22 * exp(-maxf(0.0, x - 0.225) * 12.0) * (1.0 if x > 0.225 else 0.0)
		var ejes := p.basis.orthonormalized()
		mi.global_transform = Transform3D(ejes * Basis.from_scale(Vector3(1.0, golpe, 1.0) * 1.0 * k0), p.origin + (ejes.x * 1.5 * (1.0 - entra) - ejes.y * 0.10 + ejes.z * 0.15) * k0)
		mi.visible = entra > 0.02
		m.set_shader_parameter("alfa", lerpf(0.95, 0.55, smoothstep(0.7, 1.6, x)) + 0.45 * late)
		m.set_shader_parameter("abre", smoothstep(1.0 - 0.45 / dur, 1.0, f))
	a.paso.call(a, 0.0, 0.0)
	Son.ef("mt_tranca", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	_tras(ctx, 0.215, func() -> void:
		var p := _puerta(q)
		var c: Vector3 = p.origin + p.basis.z.normalized() * 0.2
		Luz.destello(e, c, 1.9, 0.22, Color(1.0, 0.94, 0.74, 1.0))
		Luz.aro(e, c, p.basis.z, 0.3, 1.5, 0.34, Color(1.0, 0.82, 0.44, 1.0))
		Leon.chispas(e, c, 14, 5.0, Luz.CHISPA, p.basis.z.normalized(), 80.0)
		Montana.polvo(e, q.global_position + _frente(q) * 0.8, 1.2, 9, 0.3, 0.5))


## Aldabazo: la argolla golpea y la cara de oro se agranda delante de la puerta. Mientras dure, el que le pega de cerca se lleva lo suyo.
func aldabazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var k0 := _porte(q)
	Son.ef("mt_aldaba", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	_tras(ctx, 0.275, func() -> void:
		_cara(q, 0.62 * k0, 0.85, FAROL)
		var p := _puerta(q)
		var z := p.basis.z.normalized()
		var c: Vector3 = p.origin + z * 0.25
		Luz.destello(e, c, 2.4, 0.24, Color(1.0, 0.93, 0.68, 1.0))
		for k in 3:
			_tras(ctx, 0.10 * k, func() -> void: Luz.aro(e, c + z * 0.25 * k, z, 0.35, 1.7 - 0.25 * k, 0.45, Color(1.0, 0.76, 0.32, 1.0)))
		Leon.chispas(e, c, 18, 6.0, Luz.CHISPA, z, 65.0)
		if _calidad(q) < 2:
			Luz.relampago(e, c, FAROL, 2.2, 4.5, 0.35))
	# lo que queda: el oro de la puerta encendido
	var a := Kit.animado(q, q.global_position, dur)
	var ch := [Luz.soltar(a, _puerta(q).origin, {"tex": "chispa", "tapa": 0.25, "n": 26, "vida": 0.9, "dura": dur - 0.8, "color": MOTAS, "tam": [0.05, 0.13], "forma": "esfera", "r": 0.42 * k0, "dir": Vector3.UP, "abre": 50.0, "vel": [0.15, 0.6]})]      # en una lista: se borra sola antes que esto, y una función no puede guardar algo borrado
	var brillo := Montana.pieza("Aldaba", _luz_de(FAROL, TIBIA, 0.0))
	a.add_child(brillo)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var p := _puerta(q)
		var ejes := p.basis.orthonormalized()
		if is_instance_valid(ch[0]):
			ch[0].global_position = p.origin + ejes.z * 0.12
		var t := f * dur
		brillo.global_transform = Transform3D(ejes * Basis.from_scale(Vector3.ONE * 0.42 * k0 * (1.0 + 0.04 * sin(t * 5.0))), p.origin + (ejes.z * 0.10 - ejes.y * 0.02) * k0)
		(brillo.material_override as ShaderMaterial).set_shader_parameter("alfa", 0.42 * smoothstep(0.9, 1.4, t) * (1.0 - smoothstep(dur - 0.5, dur, t)))
	a.paso.call(a, 0.0, 0.0)


## La cara de la aldaba sale de la puerta, se agranda y se vuelve a meter.
static func _cara(q: Node3D, tam: float, dur: float, color: Color, hacia := Vector3.ZERO) -> void:
	var m := _luz_de(color, TIBIA, 0.95)
	var a := Kit.animado(q, q.global_position, dur)
	var nodo := Node3D.new()
	a.add_child(nodo)
	nodo.add_child(Montana.pieza("Aldaba", m))
	var aro := Montana.pieza("AldabaAro", m)
	aro.position = Vector3(0, -0.23, 0.37)                       # cuelga de su boca
	nodo.add_child(aro)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var p := _puerta(q)
		var ejes := p.basis.orthonormalized()
		if hacia != Vector3.ZERO:                                # mira al que le pegó
			var v := hacia - p.origin
			v.y *= 0.4
			if v.length() > 0.2:
				ejes = Basis.looking_at(-v.normalized(), Vector3.UP)
		var sale := 1.0 - pow(1.0 - minf(1.0, f / 0.22), 3.0)
		var k := tam * (0.35 + 0.65 * sale) * (1.0 + 0.16 * sin(minf(PI, f / 0.22 * PI * 0.75)))
		nodo.global_transform = Transform3D(ejes * Basis.from_scale(Vector3.ONE * maxf(0.01, k)), p.origin + ejes.z * (0.12 + 0.42 * sale) * _porte(q))
		aro.rotation.x = -1.25 * maxf(0.0, cos(f * dur * 17.0)) * (1.0 - f)
		m.set_shader_parameter("abre", smoothstep(0.55, 1.0, f))
	a.paso.call(a, 0.0, 0.0)


## Cinco portazos: de frente, de un lado, del otro, desde abajo y de lleno. Cada uno deja su puerta de luz marcada en el aire.
func cinco_portazos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var cada := float(mec.get("cada", 0.26))
	var k0 := _porte(q)
	Son.ef("mt_cinco", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	for g in int(mec.get("golpes", 5)):
		_tras(ctx, g * cada, func() -> void:
			var d := _frente(q)
			var lado := _lado(d)
			var p: Vector3 = q.global_position + Vector3.UP * 0.92 * k0 + d * 1.25 * k0
			var ultimo: bool = g == int(mec.get("golpes", 5)) - 1
			match g:
				0: _puertazo(e, p - d * 0.35, _hacia(d), 0.80 * k0, 0.7, 0.36)
				1: _puertazo(e, p - lado * 0.45, _hacia(d.rotated(Vector3.UP, 0.85), 0.0, -0.10), 0.84 * k0, 0.7, 0.36)
				2: _puertazo(e, p + lado * 0.45, _hacia(d.rotated(Vector3.UP, -0.85), 0.0, 0.10), 0.88 * k0, 0.7, 0.36)
				3: _puertazo(e, p - Vector3.UP * 0.35, _hacia(d, 0.85), 0.92 * k0, 0.9, 0.38)
				_: _puertazo(e, p + Vector3.UP * 0.50 + d * 0.55, _hacia(d, -0.75), 1.10 * k0, 0.8, 0.48)
			Luz.destello(e, p, 2.8 if ultimo else 1.5, 0.24 if ultimo else 0.15, Color(1.0, 0.94, 0.74, 1.0))
			Luz.aro(e, p, d, 0.2, 1.9 if ultimo else 1.1, 0.28, Color(1.0, 0.82, 0.44, 1.0))
			Leon.chispas(e, p, 26 if ultimo else 10, 8.0 if ultimo else 6.0, Luz.CHISPA, d, 75.0)
			if not ultimo:
				_sacude(q, 0.05, 0.12)
				return
			var c := _suelo(ctx, q.global_position + d * 1.35 * k0)
			Leon.grietas(e, c, 2.2, 10, Color(1.0, 0.72, 0.28, 1.0), 1.7)
			Montana.saltan(e, c, "Roca", 14, 5.4, 0.24)
			Montana.polvo(e, c, 2.2, 20, 0.5, 0.85)
			Luz.onda(e, c + Vector3.UP * 0.06, 0.3, 2.9, 0.42, Color(1.0, 0.84, 0.50, 1.0))
			_sacude(q, 0.16, 0.34)
			if _calidad(q) < 2:
				Luz.relampago(e, c + Vector3.UP * 0.8, FAROL, 2.6, 5.0, 0.35))


## Un golpe que no entró. lejos: lo frenó el Refugio.
static func bloquea(e: Node, j: Node3D, de: Node3D, lejos := false) -> void:
	var p := _puerta(j)
	var hacia: Vector3 = p.basis.z.normalized()
	if de != null and is_instance_valid(de):
		var v := de.global_position - j.global_position
		v.y = 0.0
		if v.length() > 0.2:
			hacia = v.normalized()
	var c: Vector3 = j.global_position + Vector3.UP * (1.10 if lejos else 0.95) + hacia * (1.90 * _porte(j) if lejos else 0.95)      # lo de lejos se queda en el biombo
	Luz.aro(e, c, hacia, 0.2, 1.0 if lejos else 1.35, 0.30, Color(1.0, 0.82, 0.46, 0.8 if lejos else 1.0))
	Leon.chispas(e, c, 7 if lejos else 14, 5.0, Luz.CHISPA, hacia, 80.0)
	if lejos:
		var r = j.get_meta("refugio") if j.has_meta("refugio") else null
		if r != null and is_instance_valid(r):
			r.set_meta("golpe", [r.t, hacia])
		Son.ef("bloqueo", c, -5.0)
		return
	Luz.destello(e, c, 1.6, 0.18, Color(1.0, 0.95, 0.78, 1.0))
	Son.ef("bloqueo", c)
	Son.ef("mt_bloquea", c, -2.0)
	var a = j.get_meta("tranca") if j.has_meta("tranca") else null
	if a != null and is_instance_valid(a):
		a.set_meta("golpe", a.t)


## La cara de oro le devuelve el golpe: un rayo tibio de la boca de la aldaba al que pegó.
static func devuelve(e: Node, j: Node3D, de: Node3D) -> void:
	var hasta := Leon._pecho_de(de, 0.5)
	_cara(j, 0.46 * _porte(j), 0.42, Color(1.0, 0.62, 0.20), hasta)
	var a := Kit.animado(e, j.global_position, 0.26)
	var h := Luz.Haz.new(Color(1.0, 0.56, 0.14), Color(1.0, 0.96, 0.80))
	a.add_child(h)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(j):
			return
		var p := _puerta(j)
		var boca: Vector3 = p.origin + (hasta - p.origin).normalized() * 0.55 * _porte(j)
		h.apuntar(boca.lerp(hasta, smoothstep(0.35, 1.0, f)), boca.lerp(hasta, minf(1.0, f / 0.22)), 0.07, 1.0 - smoothstep(0.55, 1.0, f))
	a.paso.call(a, 0.0, 0.0)
	Luz.destello(e, hasta, 1.4, 0.22, Color(1.0, 0.84, 0.50, 1.0))
	Leon.chispas(e, hasta, 10, 5.5)
	Son.ef("mt_devuelve", hasta, -2.0, 1.0, 0.10)


# ------------------------------------------------------------------ gran cruz

## Dos mazazos y queda la cruz en el aire.
func mazazo_en_cruz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var lado := _lado(d)
	var c: Vector3 = q.global_position + Vector3.UP * 0.98 * k0 + d * 1.35 * k0
	var cada := float(ctx["mec"].get("cada", 0.22))
	Son.ef("mt_cruz", c, 0.0, 1.0, 0.0)
	Leon.arco(e, q.global_position + Vector3.UP * k0, d, 1.25 * k0, 1.45 * k0, 2.4, 0.30, FAROL, 0.0, 0.50, false, 1.0, true)
	_barra(e, c + Vector3.UP * 0.80 * k0, c - Vector3.UP * 0.62 * k0, 0.055, cada + 0.55)
	Luz.destello(e, c, 1.5, 0.16, Color(1.0, 0.94, 0.72, 1.0))
	Leon.chispas(e, c, 12, 6.0, Luz.CHISPA, -Vector3.UP + d * 0.6, 60.0)
	Montana.polvo(e, _suelo(ctx, q.global_position + d * 1.2), 1.0, 8, 0.3, 0.5)
	_tras(ctx, cada, func() -> void:
		Leon.arco(e, q.global_position + Vector3.UP * 0.98 * k0, d, 1.25 * k0, 1.55 * k0, 2.6, 0.30, FAROL, 0.0, 0.50, true, 1.0)
		_barra(e, c + lado * 0.52 * k0 + Vector3.UP * 0.32, c - lado * 0.52 * k0 + Vector3.UP * 0.32, 0.055, 0.55)
		Luz.destello(e, c + Vector3.UP * 0.32, 2.2, 0.26, Color(1.0, 0.95, 0.76, 1.0))
		Luz.aro(e, c + Vector3.UP * 0.32, d, 0.3, 1.5, 0.34, Color(1.0, 0.80, 0.40, 1.0))
		Leon.chispas(e, c, 20, 7.5, Luz.CHISPA, d, 85.0)
		Luz.soltar(e, c, {"tex": "chispa", "tapa": 0.3, "n": 24, "vida": 0.8, "color": MOTAS, "tam": [0.06, 0.15], "forma": "caja", "caja": Vector3(0.7, 0.8, 0.7), "dir": Vector3.UP, "abre": 40.0, "vel": [0.3, 1.1]})
		if _calidad(q) < 2:
			Luz.relampago(e, c, FAROL, 2.0, 4.5, 0.30))


## Levanta el farol: la luz se abre en rayos, y un hilo tibio va hasta el que está peor.
func luz_del_farol(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	var para = ctx.get("aliado")
	var o: Node3D = para if para != null and is_instance_valid(para) else q
	var arriba := Vector3(-0.85, 2.05, 0.50)
	Son.ef("mt_farol", q.global_position + Vector3.UP * 1.5, 0.0, 1.0, 0.0)
	var a := Kit.animado(q, q.global_position, 1.15)
	var m := Luz._mat_plano("destello", Color(1.0, 0.80, 0.42, 1.0), true, 0.35)
	var m2 := Luz._mat_plano("suave", Color(1.0, 0.72, 0.30, 1.0), true, 0.35)
	var capas := []
	for x in [m, m2]:
		var mi := MeshInstance3D.new()
		mi.mesh = Luz.quad()
		mi.material_override = x
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.add_child(mi)
		capas.append(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 1.15
		n.global_position = _lugar(q, "Farol", arriba) - Vector3.UP * 0.10 * k0
		var k := smoothstep(0.12, 0.36, t) * (1.0 - smoothstep(0.86, 1.15, t))
		capas[0].scale = Vector3.ONE * (2.0 + 0.20 * sin(t * 21.0)) * maxf(0.01, k)
		capas[1].scale = Vector3.ONE * 1.4 * maxf(0.01, k)
		Luz._alfa(m, Color(1.0, 0.84, 0.50), 0.95 * k)
		Luz._alfa(m2, Color(1.0, 0.70, 0.28), 0.55 * k)
	a.paso.call(a, 0.0, 0.0)
	if _calidad(q) < 2:
		_tras(ctx, 0.28, func() -> void: Luz.relampago(e, _lugar(q, "Farol", arriba), FAROL, 2.4, 6.0, 0.8))
	_tras(ctx, 0.30, func() -> void:
		if not is_instance_valid(o):
			return
		if o != q:
			var hilo := Kit.animado(e, q.global_position, 0.55)
			var h := Luz.Haz.new(FAROL, TIBIA)
			hilo.add_child(h)
			hilo.paso = func(_n: Node3D, f: float, _dt: float) -> void:
				if is_instance_valid(q) and is_instance_valid(o):
					var de := _lugar(q, "Farol", arriba)
					h.apuntar(de, de.lerp(Leon._pecho_de(o, 0.55), minf(1.0, f / 0.25)), 0.055, 1.0 - smoothstep(0.5, 1.0, f))
			hilo.paso.call(hilo, 0.0, 0.0)
		_tras(ctx, 0.12 if o != q else 0.0, func() -> void: _abriga(e, o)))


## La luz tibia que envuelve al que cura (o bendice).
static func _abriga(e: Node, o: Node3D, color := FAROL) -> void:
	if not is_instance_valid(o):
		return
	var p := o.global_position
	_corona(o, p, 0.78, 1.7, 0.95, 0.0, color, 0.95, 0.9)
	_corona(o, p, 0.60, 1.2, 0.85, 0.14, color, 0.75, 1.3)
	Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.8, 0.55, Color(color, 1.0))
	Luz.soltar(o, p + Vector3.UP * 0.3, {"tex": "chispa", "tapa": 0.3, "n": 34, "vida": 1.1, "dura": 0.45, "color": MOTAS, "tam": [0.07, 0.17], "forma": "anillo", "r": 0.62, "dir": Vector3.UP, "abre": 10.0, "vel": [1.0, 2.2]})


## La pata cae y la luz revienta debajo: corre por las grietas y salen hojas de luz en dos vueltas.
func pisoton_de_luz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var r := float(ctx["mec"].get("radio", 3))
	_tras(ctx, maxf(0.01, float(ctx["t_impacto"])), func() -> void:
		var p := _suelo(ctx, q.global_position)
		_corona(e, p, r * 0.36, 1.9, 0.55)
		_corona(e, p, r * 0.66, 2.3, 0.65, 0.06)
		_corona(e, p, r * 0.98, 1.6, 0.70, 0.13)
		Luz.soltar(e, p + Vector3.UP * 0.1, {"tex": "trazo", "larga": 7.0, "tapa": 0.4, "n": 34, "vida": 0.50, "color": MOTAS, "tam": [0.05, 0.10], "forma": "anillo", "r": r * 0.8, "hueco": 0.2, "dir": Vector3.UP, "abre": 8.0, "vel": [4.0, 8.0], "freno": 5.0})
		Leon.grietas(e, p, r * 0.95, 11, Color(1.0, 0.78, 0.34, 1.0), 1.9)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, r + 0.5, 0.42, Color(1.0, 0.84, 0.48, 1.0))
		_tras(ctx, 0.10, func() -> void: Luz.onda(e, p + Vector3.UP * 0.08, 0.3, r + 0.2, 0.48, Color(1.0, 0.66, 0.26, 0.9)))
		Montana.saltan(e, p, "Roca", 9, 4.4, 0.18)
		Montana.polvo(e, p, r * 0.95, 20, 0.35, 0.85)
		Leon.chispas(e, p + Vector3.UP * 0.2, 22, 6.5)
		_sacude(q, 0.12, 0.28)
		Son.ef("mt_pisoton", p, 0.0, 1.0, 0.0)
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.8, FAROL, 2.8, 5.5, 0.40))


## Gran cruz: la luz del farol pasa por la mirilla y dibuja una cruz enorme en el suelo, que late cuatro veces.
func gran_cruz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var L := float(mec.get("alcance", 5))
	var w := float(mec.get("ancho", 2))
	var t0 := float(ctx["t_impacto"])
	var cada := float(mec.get("cada", 0.35))
	var n := int(mec.get("golpes", 4))
	var fin := t0 + (n - 1) * cada + 0.62
	if _vivo(q) == null and q.has_method("animar_golpe"):
		q.animar_golpe(t0, n, cada, true)
	var a := Kit.animado(e, _suelo(ctx, q.global_position) + Vector3.UP * 0.07, fin)
	a.rotation.y = atan2(d.x, d.z)
	var m := ShaderMaterial.new()
	m.shader = CRUZ
	var m2 := ShaderMaterial.new()
	m2.shader = CORTINA
	for x in [["alcance", L], ["ancho", w], ["lado", L + 0.8], ["color", FAROL], ["nucleo", Color(1.0, 0.96, 0.80)]]:
		m.set_shader_parameter(x[0], x[1])
	m2.set_shader_parameter("color", FAROL)
	m2.set_shader_parameter("nucleo", Color(1.0, 0.96, 0.80))
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE * 2.0 * (L + 0.8)
	piso.mesh = plano
	piso.material_override = m
	var cortina := MeshInstance3D.new()
	cortina.mesh = _borde_de_cruz(L, w, 2.1)
	cortina.material_override = m2
	cortina.position.y = -0.25
	for mi: MeshInstance3D in [piso, cortina]:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.add_child(mi)
	var haz := Luz.Haz.new(FAROL, Color(1.0, 0.98, 0.88))
	a.add_child(haz)
	var cortada := [-1.0]
	a.paso = func(x: Kit.Animado, f: float, _dt: float) -> void:
		var t := f * fin
		if ctx.get("cortada", false) and float(cortada[0]) < 0.0:      # lo aturdieron a la mitad: se apaga
			cortada[0] = t
		var avance := 1.0 - pow(1.0 - clampf((t - t0 + 0.14) / 0.17, 0.0, 1.0), 3.0)
		var late := 0.0
		for g in n:
			var s := t - t0 - g * cada
			if s >= 0.0:
				late = maxf(late, exp(-s * 6.5))
		var alfa := 1.0 - smoothstep(fin - 0.42, fin, t)
		if float(cortada[0]) >= 0.0:
			alfa *= 1.0 - smoothstep(0.0, 0.25, t - float(cortada[0]))
		for z: ShaderMaterial in [m, m2]:
			z.set_shader_parameter("avance", avance)
			z.set_shader_parameter("late", late)
			z.set_shader_parameter("alfa", alfa if avance > 0.01 else 0.0)
		if is_instance_valid(q):
			var p := _puerta(q)
			var ejes := p.basis.orthonormalized()
			var ojo: Vector3 = p.origin + (ejes.y * 0.40 + ejes.z * 0.08) * k0
			var pie := x.global_position + d * (1.55 * k0) - Vector3.UP * 0.05
			haz.apuntar(ojo, pie, 0.08 + 0.05 * late, alfa * smoothstep(t0 - 0.22, t0 - 0.06, t) * (0.65 + 0.35 * late))
	a.paso.call(a, 0.0, 0.0)
	Son.ef("mt_gran_cruz", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	_tras(ctx, 0.21, func() -> void:
		Montana.polvo(e, q.global_position + d * 0.9, 1.3, 10, 0.3, 0.55)
		Luz.onda(e, q.global_position + d * 0.9 + Vector3.UP * 0.06, 0.2, 1.5, 0.35, Color(1.0, 0.86, 0.56, 0.9)))
	ctx["al_golpe"] = func(o: Node3D) -> void:
		Luz.destello(e, Leon._pecho_de(o, 0.5), 1.5, 0.18, Color(1.0, 0.94, 0.72, 1.0))
		Leon.chispas(e, Leon._pecho_de(o, 0.3), 8, 5.5)
	for g in n:
		_tras(ctx, t0 + g * cada, func() -> void:
			if ctx.get("cortada", false):
				return
			var p := q.global_position + Vector3.UP * 0.2
			for k in 2:
				var brazo := Vector3(L * 0.9, 0.05, w * 0.4) if k == 0 else Vector3(w * 0.4, 0.05, L * 0.9)
				var c := Luz.soltar(a, p, {"tex": "trazo", "larga": 6.0, "tapa": 0.4, "n": 30, "vida": 0.55, "color": MOTAS, "tam": [0.05, 0.11], "forma": "caja", "caja": brazo, "dir": Vector3.UP, "abre": 6.0, "vel": [2.6, 5.2], "freno": 3.0})
				c.position = Vector3(0, 0.1, 0)
			_sacude(q, 0.05 + 0.02 * g, 0.16)
			if _calidad(q) < 2:
				Luz.relampago(e, p + Vector3.UP * 1.0, FAROL, 2.4, 7.5, 0.32))
	# la vida que le cuesta: una brasa roja que se le va del pecho hacia la puerta
	_tras(ctx, 0.12, func() -> void: _paga(e, q, 1.0))


## El contorno de la cruz, levantado del suelo: UV.x a lo largo, UV.y abajo y arriba, UV2.x qué tan lejos del centro.
static func _borde_de_cruz(L: float, w: float, alto: float) -> ArrayMesh:
	var h := w / 2.0
	var P := [Vector2(h, h), Vector2(h, L), Vector2(-h, L), Vector2(-h, h), Vector2(-L, h), Vector2(-L, -h), Vector2(-h, -h), Vector2(-h, -L), Vector2(h, -L), Vector2(h, -h), Vector2(L, -h), Vector2(L, h)]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var u := 0.0
	for i in P.size():
		var a: Vector2 = P[i]
		var b: Vector2 = P[(i + 1) % P.size()]
		var pasos := maxi(1, int(a.distance_to(b) / 0.5))
		for k in pasos:
			var x0 := a.lerp(b, float(k) / pasos)
			var x1 := a.lerp(b, float(k + 1) / pasos)
			var largo := x0.distance_to(x1)
			var q := [[x0, u, 0.0], [x1, u + largo, 0.0], [x1, u + largo, 1.0], [x0, u, 0.0], [x1, u + largo, 1.0], [x0, u, 1.0]]
			for v in q:
				var p: Vector2 = v[0]
				st.set_uv(Vector2(v[1], v[2]))
				st.set_uv2(Vector2(maxf(absf(p.x), absf(p.y)) / L, 0.0))
				st.add_vertex(Vector3(p.x, alto * float(v[2]), p.y))
			u += largo
	return st.commit()


## Lo que paga con vida: un latido rojo en el pecho y brasas que se le van.
static func _paga(e: Node, q: Node3D, k := 1.0) -> void:
	var p := _pecho(q)
	Luz.destello(e, p, 1.3 * k, 0.30, Color(1.0, 0.22, 0.12, 0.9), "suave")
	Luz.soltar(q, p, {"tex": "llama", "n": int(14 * k), "vida": 0.55, "color": Luz.FURIA, "tam": [0.12, 0.26], "curva": "llama", "forma": "esfera", "r": 0.25, "dir": Vector3.UP, "abre": 40.0, "vel": [0.6, 1.8]})


## Cae la cumbre: la de su casco, hecha luz y del porte de una casa.
func cae_la_cumbre(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var t0 := maxf(0.5, float(ctx["t_impacto"]))
	var cae := 0.44                                             # segundos que se la ve bajar
	var queda := 0.95
	var donde := [_suelo(ctx, (o as Node3D).global_position if o != null and is_instance_valid(o) else ctx["punto"])]
	var radio := 0.5
	if o != null and is_instance_valid(o) and o.get("radio") != null:
		radio = float(o.get("radio"))
	var tam := clampf(radio * 5.0, 4.0, 6.5)
	var sigue := [o]                                             # en una lista: puede desaparecer antes de que esto termine
	var a := Kit.animado(e, donde[0], t0 + queda)
	var m := _luz_de(Color(1.0, 0.80, 0.42), Color(1.0, 0.98, 0.88), 0.96)
	m.set_shader_parameter("cuerpo", 0.93)                      # maciza: pesa
	m.set_shader_parameter("realce", 1.25)
	var cumbre := Montana.pieza("Cumbre", m)
	cumbre.visible = false
	a.add_child(cumbre)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (t0 + queda)
		if t < t0 and sigue[0] != null and is_instance_valid(sigue[0]):        # lo persigue hasta que cae
			donde[0] = _suelo(ctx, (sigue[0] as Node3D).global_position)
			n.global_position = donde[0]
		var s := t - (t0 - cae)
		cumbre.visible = s > 0.0
		if s <= 0.0:
			return
		var u := minf(1.0, s / cae)
		var pega := maxf(0.0, t - t0)
		var aplasta := exp(-pega * 11.0) * cos(pega * 34.0) * 0.20 if t >= t0 else -0.10
		cumbre.position.y = 15.0 * (1.0 - u * u) - 0.10 * tam * smoothstep(0.55, queda, pega)
		cumbre.scale = Vector3(1.0 + aplasta, 1.0 - aplasta, 1.0 + aplasta) * tam * minf(1.0, 0.45 + u)
		cumbre.rotation.y = 2.2 * (1.0 - u) + atan2(q.global_position.x - donde[0].x, q.global_position.z - donde[0].z) if is_instance_valid(q) else 0.0
		m.set_shader_parameter("abre", smoothstep(0.38, queda, pega))
	a.paso.call(a, 0.0, 0.0)
	Luz.marca(a, donde[0] + Vector3.UP * 0.07, tam * 0.52, t0 + 0.05, Color(1.0, 0.72, 0.26, 1.0), "runas", 1.6)
	Luz.marca(a, donde[0] + Vector3.UP * 0.08, tam * 0.60, t0 + 0.05, Color(1.0, 0.84, 0.48, 1.0), "anillo", -1.0)
	Son.ef("mt_llama", q.global_position + Vector3.UP * 1.5, 0.0, 1.0, 0.0)
	# la maza llama: una hebra de luz que sube de su cabeza
	var sube := Kit.animado(e, q.global_position, t0 - 0.10)
	var h := Luz.Haz.new(FAROL, TIBIA)
	sube.add_child(h)
	sube.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if is_instance_valid(q):
			var p := _maza(q)
			h.apuntar(p, p + Vector3.UP * 14.0 * minf(1.0, f / 0.45), 0.05 + 0.05 * f, smoothstep(0.08, 0.40, f) * (1.0 - smoothstep(0.80, 1.0, f)))
	sube.paso.call(sube, 0.0, 0.0)
	Luz.soltar(q, _maza(q), {"tex": "chispa", "tapa": 0.3, "n": 26, "vida": 0.7, "dura": t0 - 0.2, "color": MOTAS, "tam": [0.06, 0.14], "forma": "esfera", "r": 0.35, "dir": Vector3.UP, "abre": 25.0, "vel": [1.2, 3.0]})
	_tras(ctx, t0 - cae, func() -> void: Luz.columna(a, donde[0], tam * 0.22, 16.0, cae + 0.16, FAROL, TIBIA))
	_tras(ctx, t0, func() -> void:
		var p: Vector3 = donde[0]
		Son.ef("mt_cae_cumbre", p, 0.0, 1.0, 0.0)
		Leon.grietas(e, p, tam * 0.95, 13, Color(1.0, 0.74, 0.30, 1.0), 2.1)
		Montana.saltan(e, p, "Roca", 20, 6.4, 0.30)
		Montana.saltan(e, p, "Nieve", 12, 5.4, 0.28)
		Montana.polvo(e, p, tam * 0.85, 34, 0.5, 1.2)
		_corona(e, p, tam * 0.60, 2.8, 0.75)
		_corona(e, p, tam * 0.92, 2.0, 0.85, 0.08)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.5, tam * 1.15, 0.50, Color(1.0, 0.88, 0.56, 1.0))
		_tras(ctx, 0.09, func() -> void: Luz.onda(e, p + Vector3.UP * 0.09, 0.5, tam * 0.95, 0.55, Color(1.0, 0.66, 0.24, 0.9)))
		Luz.destello(e, p + Vector3.UP * 1.0, tam * 1.3, 0.30, Color(1.0, 0.95, 0.78, 1.0))
		Leon.chispas(e, p + Vector3.UP * 0.3, 34, 9.5)
		_sacude(q, 0.24, 0.45)
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.4, FAROL, 4.0, 9.0, 0.50))


# ------------------------------------------------------------------ devoción

## Una cuerda de luz entre dos puntos, con su comba. Se arma cada cuadro mirando a la cámara.
class Cuerda extends MeshInstance3D:
	var ancho := 0.085
	var mat := ShaderMaterial.new()
	var _im := ImmediateMesh.new()

	func _init() -> void:
		mesh = _im
		mat.shader = SOGA
		material_override = mat
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		top_level = true
		custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))

	func tender(p: PackedVector3Array, alfa: float) -> void:
		_im.clear_surfaces()
		var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
		if cam == null or p.size() < 2 or alfa <= 0.01:
			return
		global_transform = Transform3D.IDENTITY
		mat.set_shader_parameter("alfa", alfa)
		var ojo := cam.global_position
		var u := 0.0
		_im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in p.size():
			var va := p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]
			var l := va.cross(ojo - p[i]).normalized() * ancho
			if i > 0:
				u += p[i].distance_to(p[i - 1])
			_im.surface_set_uv(Vector2(u, 0.0))
			_im.surface_add_vertex(p[i] - l)
			_im.surface_set_uv(Vector2(u, 1.0))
			_im.surface_add_vertex(p[i] + l)
		_im.surface_end()


## Los que ata: los suyos que estén cerca, los más próximos primero. Sirve para el que la lanza y para el que lo mira.
static func _suyos(ctx: Dictionary) -> Array:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var arbol := (ctx["escena"] as Node).get_tree()
	var yo: Node3D = ctx["lanzador"].jugador
	var lista: Array = arbol.get_nodes_in_group("aliado_combate")
	if q != yo and q in lista:
		lista.append(yo)
	elif q != yo:                                                  # uno del otro bando: los de su color
		lista = arbol.get_nodes_in_group("objetivo_combate").filter(func(o) -> bool: return o.has_method("es_jugador_red") and str(o.get("bando")) == str(q.get("bando")))
	var r := []
	for o in lista:
		if o == q or not is_instance_valid(o) or o.get("ko") == true:
			continue
		var v: Vector3 = (o as Node3D).global_position - q.global_position
		if Vector2(v.x, v.z).length() <= float(mec.get("radio", 8)):
			r.append([v.length(), o])
	r.sort_custom(func(x, y) -> bool: return x[0] < y[0])
	return r.slice(0, int(mec.get("max_aliados", 4))).map(func(x): return x[1])


## Cordada: gira la cuerda sobre la cabeza, la suelta hacia los suyos y se la amarra al pecho.
func cordada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 10))
	var k0 := _porte(q)
	var suyos := _suyos(ctx)
	Son.ef("mt_cordada", q.global_position + Vector3.UP * 1.5, 0.0, 1.0, 0.0)
	# el lazo que gira
	var lazo := Kit.animado(e, q.global_position, 1.15)
	var soga := Cuerda.new()
	lazo.add_child(soga)
	lazo.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q):
			return
		var t := f * 1.15
		var c := _maza(q)
		var pts := PackedVector3Array()
		var fuera := smoothstep(0.66, 0.86, t)
		var pecho := _pecho(q)
		for i in 29:
			var g := TAU * i / 28.0 + t * 15.0
			var r := (0.55 + 0.35 * smoothstep(0.1, 0.5, t)) * k0
			var aire := c + Vector3(cos(g) * r, 0.10 * sin(g * 2.0 + t * 9.0), sin(g) * r)
			var cinto := pecho + Vector3(cos(g) * 0.62 * k0, -0.12 + 0.03 * sin(g * 3.0), sin(g) * 0.55 * k0) - _frente(q) * 0.38 * k0
			pts.append(aire.lerp(cinto, fuera))
		soga.tender(pts, smoothstep(0.08, 0.22, t) * (1.0 - smoothstep(1.0, 1.15, t)))
	_tras(ctx, 1.09, func() -> void:
		var p := _pecho(q)
		Luz.destello(e, p, 1.7, 0.26, Color(1.0, 0.92, 0.66, 1.0))
		Luz.aro(e, p, _frente(q), 0.2, 1.3, 0.36, Color(1.0, 0.80, 0.40, 1.0))
		Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.4, 2.2, 0.5, Color(1.0, 0.80, 0.44, 0.9))
		Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "chispa", "tapa": 0.3, "n": 20, "vida": 1.2, "dura": dur - 2.2, "color": MOTAS, "tam": [0.05, 0.11], "forma": "anillo", "r": 0.75 * k0, "dir": Vector3.UP, "abre": 12.0, "vel": [0.4, 1.0]}))
	if suyos.is_empty():
		return
	var a := Kit.animado(e, q.global_position, dur)
	q.set_meta("cordada", a)
	var sogas := {}
	for o in suyos:
		var s := Cuerda.new()
		a.add_child(s)
		sogas[o] = s
	a.set_meta("tirones", {})
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var t := f * dur
		if not is_instance_valid(q):
			return
		var tirones: Dictionary = n.get_meta("tirones")
		for o in sogas:
			var s: Cuerda = sogas[o]
			if not is_instance_valid(o) or o.get("ko") == true or q.get("ko") == true:
				s.tender(PackedVector3Array(), 0.0)
				continue
			var de := _pecho(q)
			var hasta: Vector3 = Leon._pecho_de(o, 0.52)
			var llega := 1.0 - pow(1.0 - clampf((t - 0.72) / 0.24, 0.0, 1.0), 2.0)
			var tira := t - float(tirones.get(o, -9.0))              # le pegaron: la cuerda se tensa y el golpe corre hacia él
			var largo := de.distance_to(hasta)
			var comba := clampf(largo * 0.085, 0.10, 0.55) * (1.0 - 0.85 * exp(-tira * 5.0) * (1.0 if tira >= 0.0 else 0.0)) + 0.35 * sin(PI * llega) * (1.0 - llega)
			var pts := PackedVector3Array()
			for i in 17:
				var u := i / 16.0 * llega
				var p := de.lerp(hasta, u) - Vector3.UP * comba * 4.0 * u * (1.0 - u)
				p.y += 0.035 * sin(u * 11.0 - t * 5.0) * sin(PI * u)
				pts.append(p)
			s.mat.set_shader_parameter("tiron", largo * (1.0 - tira / 0.28) if tira >= 0.0 and tira < 0.45 else -9.0)
			s.tender(pts, (0.92 if llega > 0.02 else 0.0) * (1.0 - smoothstep(dur - 0.5, dur, t)))
	a.paso.call(a, 0.0, 0.0)
	for o in suyos:
		_tras(ctx, 0.97, func() -> void:
			if is_instance_valid(o):
				Luz.aro(e, Leon._pecho_de(o, 0.52), Vector3.UP, 0.7, 0.35, 0.40, Color(1.0, 0.82, 0.44, 1.0))
				Luz.onda(e, (o as Node3D).global_position + Vector3.UP * 0.06, 0.2, 1.3, 0.45, Color(1.0, 0.80, 0.44, 0.9)))


## ¿Tiene a alguien atado ahora?
static func hay(j: Node3D) -> bool:
	var a = j.get_meta("cordada") if j.has_meta("cordada") else null
	return a != null and is_instance_valid(a)


## Le pegaron a uno de los suyos: el golpe corre por la cuerda hasta él.
static func tiron(j: Node3D, o: Node3D) -> void:
	var a = j.get_meta("cordada")
	(a.get_meta("tirones") as Dictionary)[o] = a.t
	Luz.destello(a.get_parent(), _pecho(j), 1.0, 0.22, Color(1.0, 0.60, 0.26, 0.9), "suave")


## Refugio: de su puerta se abren otras, de luz, a los dos lados, como un biombo. Lo acompañan mientras dure.
func refugio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var k0 := _porte(q)
	var a := Kit.animado(q, q.global_position, dur)
	a.set_meta("golpe", [-9.0, Vector3.FORWARD])
	q.set_meta("refugio", a)
	var hojas := []
	for i in 6:
		var m := _luz_de(Color(1.0, 0.74, 0.32), Color(1.0, 0.96, 0.80), 0.95)
		m.set_shader_parameter("realce", PUERTA_DE_LUZ)
		var mi := Montana.pieza("Puerta", m)
		mi.visible = false
		a.add_child(mi)
		hojas.append([mi, m, (0.62 + 0.60 * (i / 2)) * (1.0 if i % 2 == 0 else -1.0), i / 2])
	var ancla := Node3D.new()
	a.add_child(ancla)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var t := f * dur
		var fr := _frente(q)
		n.global_position = q.global_position
		n.global_rotation = Vector3(0, atan2(fr.x, fr.z), 0)
		var se_va := smoothstep(dur - 0.45, dur, t)
		var golpe: Array = n.get_meta("golpe")
		var hace: float = n.t - float(golpe[0])
		for x in hojas:
			var mi: MeshInstance3D = x[0]
			var s := t - 0.20 - 0.10 * int(x[3])
			var abre := 1.0 - pow(1.0 - clampf(s / 0.24, 0.0, 1.0), 3.0)
			mi.visible = s > 0.0
			var ang := float(x[2]) * (0.35 + 0.65 * abre)
			var r := 1.72 * k0
			var hacia := Vector3(sin(ang), 0, cos(ang))
			var suyo := exp(-hace * 6.0) * smoothstep(0.55, 0.95, (n.global_basis * hacia).dot(golpe[1])) if hace >= 0.0 else 0.0
			mi.position = hacia * r * (1.0 + 0.05 * suyo) + Vector3(0, (0.80 + 0.03 * sin(t * 2.2 + ang * 3.0)) * k0, -0.30 * k0)
			mi.basis = Basis(Vector3.UP, ang) * Basis.from_scale(Vector3(0.98 * maxf(0.05, abre), 0.98 + 0.10 * sin(PI * minf(1.0, s / 0.3)), 1.0) * k0)
			(x[1] as ShaderMaterial).set_shader_parameter("alfa", lerpf(0.95, 0.46, smoothstep(0.8, 1.5, t)) + 0.5 * suyo)
			(x[1] as ShaderMaterial).set_shader_parameter("abre", se_va)
	a.paso.call(a, 0.0, 0.0)
	Son.ef("mt_refugio", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	_tras(ctx, 0.185, func() -> void:
		var p: Vector3 = q.global_position + _frente(q) * 1.1 * k0
		Leon.grietas(e, p, 1.5, 8, Color(1.0, 0.76, 0.32, 1.0), 1.4)
		Montana.saltan(e, p, "Roca", 9, 3.8, 0.18)
		Montana.polvo(e, p, 1.9, 16, 0.35, 0.7)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 3.2, 0.50, Color(1.0, 0.84, 0.50, 1.0))
		Luz.destello(e, p + Vector3.UP * 0.9, 2.2, 0.24, Color(1.0, 0.94, 0.74, 1.0))
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.9, FAROL, 2.4, 5.5, 0.6))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.3, {"tex": "chispa", "tapa": 0.3, "n": 26, "vida": 1.3, "dura": dur - 1.2, "color": MOTAS, "tam": [0.05, 0.12], "forma": "anillo", "r": 1.6 * k0, "dir": Vector3.UP, "abre": 12.0, "vel": [0.3, 0.8]})


## Sacrificio: se golpea el pecho dos veces, como late un corazón, y se le enciende la maza.
func sacrificio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var k0 := _porte(q)
	Son.ef("mt_sacrificio", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	for t in [0.235, 0.465]:
		_tras(ctx, t, func() -> void:
			_corazon(e, q, 0.62 * k0, 0.42)
			_paga(e, q, 1.2)
			Luz.aro(e, _pecho(q), _frente(q), 0.2, 1.5, 0.40, Color(1.0, 0.26, 0.14, 1.0)))
	_tras(ctx, 0.74, func() -> void:
		var p := q.global_position
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 3.0, 0.50, Color(1.0, 0.30, 0.14, 1.0))
		Luz.destello(e, _pecho(q), 2.8, 0.34, Color(1.0, 0.52, 0.30, 1.0))
		Leon.grietas(e, p, 1.7, 9, Color(1.0, 0.36, 0.16, 1.0), 1.5)
		Montana.polvo(e, p, 1.6, 12, 0.35, 0.7)
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.1, Color(1.0, 0.30, 0.14), 2.8, 5.5, 0.5))
	# la maza arde mientras dure, y el pecho late
	var a := Kit.animado(q, q.global_position, dur)
	var brasa := Node3D.new()
	a.add_child(brasa)
	brasa.global_position = _maza(q)
	Luz.soltar(brasa, _maza(q), {"tex": "llama", "n": 40, "vida": 0.42, "dura": dur - 0.6, "color": Luz.FURIA, "tam": [0.16, 0.40], "curva": "llama", "forma": "esfera", "r": 0.20, "dir": Vector3.UP, "abre": 26.0, "vel": [0.4, 1.4], "gira": 20.0})
	Luz.soltar(brasa, _maza(q), {"tex": "chispa", "tapa": 0.25, "n": 14, "vida": 0.7, "dura": dur - 0.8, "color": Luz.CHISPA, "tam": [0.04, 0.09], "forma": "esfera", "r": 0.24, "dir": Vector3.UP, "abre": 50.0, "vel": [0.5, 1.8]})
	var late := Luz._mat_plano("suave", Color(1.0, 0.16, 0.08, 0.0), true, 0.3)
	var halo := MeshInstance3D.new()
	halo.mesh = Luz.quad()
	halo.material_override = late
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(halo)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		brasa.global_position = _maza(q)
		var t := f * dur
		var s := fmod(t, 0.95)
		var golpe := exp(-s * 9.0) + 0.7 * exp(-absf(s - 0.24) * 14.0)      # tum-tum
		halo.global_position = _pecho(q)
		halo.scale = Vector3.ONE * (0.8 + 0.7 * golpe) * k0
		Luz._alfa(late, Color(1.0, 0.18, 0.09), 0.60 * golpe * smoothstep(0.9, 1.2, t) * (1.0 - smoothstep(dur - 0.5, dur, t)))
	a.paso.call(a, 0.0, 0.0)


static func _corazon(e: Node, q: Node3D, tam: float, dur: float, a_donde := Vector3.INF) -> void:
	var m := Montana.espiritu(Color(1.0, 0.18, 0.12), Color(1.0, 0.66, 0.42), 0.95)
	var a := Kit.animado(e, _pecho(q), dur)
	var mi := Montana.pieza("Corazon", m)
	a.add_child(mi)
	var de := _pecho(q)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var hacia := _frente(q) if is_instance_valid(q) else Vector3.BACK
		n.global_position = de.lerp(a_donde, smoothstep(0.15, 0.85, f)) if a_donde != Vector3.INF else de + hacia * (0.25 + 0.35 * f)
		mi.basis = Basis(Vector3.UP, atan2(hacia.x, hacia.z)) * Basis.from_scale(Vector3.ONE * tam * (0.45 + 0.75 * sin(minf(1.0, f / 0.35) * PI * 0.62)))
		m.set_shader_parameter("abre", smoothstep(0.45, 1.0, f))
	a.paso.call(a, 0.0, 0.0)


## Cada golpe del Sacrificio: el corazón va con el golpe.
static func latido(e: Node, j: Node3D, o: Node3D) -> void:
	var p := Leon._pecho_de(o, 0.5)
	_corazon(e, j, 0.34 * _porte(j), 0.24, p)
	Luz.destello(e, p, 1.7, 0.20, Color(1.0, 0.40, 0.22, 1.0))
	Luz.aro(e, p, p - j.global_position, 0.2, 1.25, 0.30, Color(1.0, 0.24, 0.12, 1.0))
	Leon.chispas(e, p, 12, 6.0)
	Son.ef("mt_latido", p, -4.0, 1.0, 0.05)


## Canto de la montaña: aros de voz que salen de la boca, notas que suben y, en cada estrofa, una bendición para los suyos y una piedra para los demás.
func canto_de_la_montana(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var k0 := _porte(q)
	var r := float(mec.get("radio", 6))
	var t0 := float(ctx["t_impacto"])
	var fin := t0 + float(mec.get("duracion", 6)) - 0.45
	if _vivo(q) == null and q.has_method("animar_golpe"):
		q.animar_golpe(t0, 4, float(mec.get("cada", 1.5)), true)
	var voz := [Son.ef("mt_canto", q.global_position + Vector3.UP * 1.6, 0.0, 1.0, 0.0)]      # en una lista, porque se borra sola al terminar
	var a := Kit.animado(q, q.global_position, fin + 0.3)
	Luz.marca(a, q.global_position + Vector3.UP * 0.08, r, fin, Color(1.0, 0.70, 0.28, 0.42), "runas", 0.35)
	Luz.marca(a, q.global_position + Vector3.UP * 0.07, r * 1.03, fin, Color(1.0, 0.82, 0.46, 0.55), "anillo", -0.2)
	var m := _luz_de(FAROL, TIBIA, 0.95)
	_muchas(a, q.global_position, "Nota", 9, fin, m, func(i: int, t: float) -> Transform3D:
		var s := fmod(t + i * 0.37, 2.1) / 2.1
		if t < 0.5 or t + (1.0 - s) * 2.1 > fin + 0.9:
			return NADA
		var g := i * 2.4 + t * 0.9 + s * 2.0
		var x := Vector3(cos(g), 0, sin(g)) * (0.75 + 1.5 * s) * k0
		var k := 0.62 * sin(PI * minf(1.0, s * 1.05))
		return Transform3D(Basis(Vector3.UP, t * 2.0 + i) * Basis(Vector3.BACK, 0.22 * sin(t * 5.0 + i)) * Basis.from_scale(Vector3.ONE * maxf(0.001, k)), x + Vector3.UP * (1.2 * k0 + 1.7 * s)))
	var sale := [0.0]
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		var t := f * (fin + 0.3)
		if ctx.get("cortada", false):
			for h in n.get_children():
				h.visible = false
			if is_instance_valid(voz[0]) and voz[0].playing:        # la voz se le va apagando; al parar hay que avisar, o ese lugar queda ocupado (sonido.gd)
				voz[0].volume_db -= 260.0 * dt
				if voz[0].volume_db < -55.0:
					voz[0].stop()
					voz[0].finished.emit()
			return
		if t > t0 and t < fin and t >= float(sale[0]):
			sale[0] = t + 0.30
			var d := _frente(q)
			var boca := _lugar(q, "Mandibula", Vector3(0, 1.55, 0.45)) + d * 0.30 * k0
			var o := Kit.animado(e, boca, 0.95)
			o.paso = func(n: Node3D, g: float, _x: float) -> void: n.global_position = boca + (d + Vector3.UP * 0.45) * 2.0 * g
			Luz.aro(o, boca, d + Vector3.UP * 0.45, 0.12, 1.15 * k0, 0.95, Color(1.0, 0.80, 0.42, 0.85))


## Lo que pasa en cada estrofa: b, la bendición; m, la maldición; malos, a quiénes les cayó.
const TONO := {"Fuerza de la montaña": Color(1.0, 0.42, 0.20), "Piel de roca": Color(0.62, 0.72, 0.95), "Sopa caliente": Color(0.50, 0.95, 0.45), "Viento a favor": Color(0.45, 0.88, 1.0), "Aire puro": Color(0.95, 0.97, 1.0)}
static func estrofa(ctx: Dictionary, g: int, b: Dictionary, _m: Dictionary, malos: Array) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var r := float(ctx["mec"].get("radio", 6))
	var color: Color = TONO.get(str(b.get("nombre", "")), FAROL)
	var p := _suelo(ctx, q.global_position)
	Luz.onda(e, p + Vector3.UP * 0.09, 0.5, r + 0.4, 0.75, Color(1.0, 0.84, 0.48, 1.0))
	_tras(ctx, 0.08, func() -> void: Luz.onda(e, p + Vector3.UP * 0.10, 0.4, r, 0.85, Color(color, 0.9)))
	Montana.polvo(e, p, 1.3, 9, 0.3, 0.5)
	_sacude(q, 0.05, 0.16)
	# las banderas de los cachorros, hechas luz del color de la bendición, suben alrededor de él
	var m := _luz_de(color, color.lerp(Color.WHITE, 0.5), 0.95, 0.92)
	var a := _muchas(q, q.global_position, "Bandera%d" % (g % 5), 8, 1.25, m, func(i: int, t: float) -> Transform3D:
		var x := TAU * i / 8.0 + t * 1.5
		var s := t / 1.25
		return Transform3D(Basis(Vector3.UP, -x + PI / 2.0) * Basis(Vector3.RIGHT, 0.30 * sin(t * 9.0 + i)) * Basis.from_scale(Vector3.ONE * 1.6 * sin(PI * minf(1.0, s * 1.1))), Vector3(cos(x), 0, sin(x)) * (1.0 + 0.7 * s) + Vector3.UP * (0.8 + 1.9 * s)))
	var antes := a.paso
	a.paso = func(n: Node3D, f: float, dt: float) -> void:
		antes.call(n, f, dt)
		m.set_shader_parameter("abre", smoothstep(0.55, 1.0, f))
	_abriga(e, q, color)
	for o in _suyos({"quien": q, "escena": e, "lanzador": ctx["lanzador"], "mec": {"radio": r, "max_aliados": 8}}):
		_abriga(e, o, color)
	for o in malos:                                                  # y a los demás les cae una piedra del canto
		if o != null and is_instance_valid(o):
			_pedrada(ctx, o)


static func _pedrada(ctx: Dictionary, o: Node3D) -> void:
	var e: Node = ctx["escena"]
	var p := _suelo(ctx, o.global_position)
	var alto := Leon._pecho_de(o, 1.0).y - o.global_position.y
	var a := Kit.animado(e, p, 0.42)
	var mi := Montana.pieza("Roca%d" % (randi() % 3))
	a.add_child(mi)
	var giro := Vector3(randf(), randf(), randf()) * TAU
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var u := minf(1.0, f / 0.40)
		mi.position = Vector3(0, alto + 3.2 * (1.0 - u * u) + 0.30 * sin(PI * maxf(0.0, (f - 0.40) / 0.60)), 0)
		mi.rotation = giro * (1.0 + u * 2.0)
		mi.scale = Vector3.ONE * 0.36 * (1.0 - smoothstep(0.80, 1.0, f))
	a.paso.call(a, 0.0, 0.0)
	Leon._tras(ctx, 0.17, func() -> void:
		Luz.destello(e, p + Vector3.UP * alto, 1.1, 0.16, Color(1.0, 0.90, 0.66, 1.0))
		Montana.saltan(e, p + Vector3.UP * alto * 0.8, "Roca", 4, 2.6, 0.10, Vector3.ZERO, 0.7)
		Leon.chispas(e, p + Vector3.UP * alto, 6, 4.0))


## Se cortó el canto: vuelve a la guardia.
static func se_calla(j: Node3D) -> void:
	var v = j.get("vivo") if j != null and is_instance_valid(j) else null
	if v != null and is_instance_valid(v) and v.has_method("corta"):
		v.corta("Canto")
