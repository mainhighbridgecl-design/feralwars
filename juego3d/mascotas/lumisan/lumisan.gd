extends Node3D
## Lumisán, el ajolote cantor, listo para usar: el modelo, su piel y su manera de cantar.
##
##     var l := preload("res://lumisan/lumisan.gd").new()
##     add_child(l)
##     l.anima(&"flotar")                 # cualquiera de sus 41 animaciones
##     l.enemigo = el_monstruo
##     l.basico()                         # el ataque básico: escupe un globo de agua. Sin espera; se puede llamar todo el rato, y también mientras canta
##     l.pega.connect(func(ataque, donde, a_quien, parte): ...)      # el agua llegó: el juego hace el daño
##     l.cantar(&"canto_verde")           # canta ENCIMA de lo que esté haciendo: mueve la boca, la garganta, las branquias y los ojos con cada nota
##     l.callar()
##     l.recarga(&"canto_verde", 0.4)     # 0 = recién usado, 1 = listo: la perla de ese par de branquias se apaga y se vuelve a encender
##
## Cantar no lo hace bailar ni lo frena: no toca la raíz, el tronco, las patas ni la cola. Puede nadar, caminar y pegar mientras canta.
## El frente es +Z y el ancla está en el suelo, como en el V9. Los huesos tienen los mismos nombres y ejes.
## Llegó el agua de su ataque básico: dónde y a quién (el Node3D o Vector3 de «enemigo»).
signal pega(ataque: StringName, donde: Vector3, a_quien: Variant, parte: int)

const MODELO := preload("Lumisan_V10.glb")
const PIEL := preload("piel_lumisan.gdshader")
const Cantos := preload("cantos/cantos.gd")
const Efectos := preload("efectos/lumisan_vfx.gd")
const BASICO := &"chorrito"                               # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 7.0                               # a cuántos bloques conviene que esté el enemigo para usarlo
const CHORRITO: Array[StringName] = [&"chorrito_1", &"chorrito_2"]
const SALE := 0.25                                        # en qué segundo sale el agua...
const ENCADENA := 0.50                                    # ...y desde cuál puede tirar otra vez
const OCUPADA: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"recuperar", &"dormir", &"despertar", &"proyectil_agua", &"chorro_agua", &"coletazo", &"sanar", &"regeneracion", &"manantial_arcano", &"purificar", &"escudo"]
const PAR := {&"canto_morado": 1, &"canto_azul": 2, &"canto_verde": 3}
const BUCLES: Array[StringName] = [&"flotar", &"volar", &"sprint", &"planeo", &"caminar", &"aturdido", &"dormir"]
const NO_CANTA: Array[StringName] = [&"ko", &"dormir", &"aturdido", &"recibir_golpe", &"levantarse"]
const OJO := Vector3(0.70, 0.24, 0.68)                    # hacia dónde mira el ojo derecho (lumisan.py)

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
## A quién le pega: un Node3D o un Vector3 del mundo. null = hacia adelante.
var enemigo: Variant = null
var fx: Node3D
var con_sonido := true
var con_efectos := true
## Altura del suelo en (x, z), para que lo que salpica siga el terreno. Opcional.
var ground_height := Callable(): set = _poner_suelo
## La punta de la boca: de ahí salen las notas y la burbuja.
var boca := Node3D.new()
## El hueso de la cabeza, para los efectos que ya se enganchaban ahí.
var cabeza: BoneAttachment3D

var _mat := ShaderMaterial.new()
var _pieles := {}
var _h := {}                                               # hueso -> [índice, giro de reposo en el mundo, giro de reposo de su madre]
var _puse := {}
var _base := {}
var _canto: StringName = &""
var _t := 0.0
var _dura := 6.0
var _peso := 0.0
var _v := {"boca": 0.0, "alza": 0.0, "ladea": 0.0, "garganta": 0.0, "par": 0.0, "otros": 0.0, "ojos": 0.0, "lengua": 0.0}
var _nota := 0.0
var _nota_t := 9.0
var _i := 0
var _listo := Vector3.ONE
var _antes := Vector3.INF
var _arrastre := Vector3.ZERO
var _lado := 0
var _tb := -1.0                                            # por dónde iba el ataque básico
var _venia: StringName = &"flotar"
var _sonidos := {}


func _init() -> void:
	process_priority = 10                                  # después de la animación


func _ready() -> void:
	var m: Node3D = MODELO.instantiate()
	add_child(m)
	anim = m.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = m.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-1.6, -0.4, -2.2), Vector3(3.2, 2.8, 4.0))
		_pieles[str(q.name)] = q
	for n in BUCLES:
		if anim.has_animation(n):
			anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	var usa := ["Cabeza", "Mandibula", "Garganta", "Lengua"]
	for l in ["L", "R"]:
		usa.append_array(["Parpado_" + l, "ParpadoBajo_" + l])
		for i in 3:
			usa.append_array(["Gill_%s_%d" % [l, i + 1], "Gill_%s_%d_Punta" % [l, i + 1]])
	for n in usa:
		var i := esqueleto.find_bone(n)
		var p := esqueleto.get_bone_parent(i)
		_h[n] = [i, esqueleto.get_bone_global_rest(i).basis.get_rotation_quaternion(), esqueleto.get_bone_global_rest(p).basis.get_rotation_quaternion() if p >= 0 else Quaternion.IDENTITY]
	cabeza = BoneAttachment3D.new()
	esqueleto.add_child(cabeza)
	cabeza.bone_name = "Cabeza"
	cabeza.add_child(boca)
	boca.position = (_h["Cabeza"][1] as Quaternion).inverse() * Vector3(0, -0.02, 0.72)
	fx = Efectos.new()
	fx.name = "LumisanVFX"
	add_child(fx)
	fx.mago = self
	fx.ground_height = ground_height
	anim.animation_finished.connect(func(c: StringName) -> void:
		if CHORRITO.has(c): anima(_venia, 0.18))
	poner_calidad(calidad)
	anima(&"flotar")


func anima(nombre: StringName, mezcla := 0.15, desde := 0.0) -> void:
	if anim.current_animation == nombre and BUCLES.has(nombre):
		return
	anim.play(nombre, mezcla)
	if desde > 0.0:
		anim.seek(desde, true)


## El ataque básico: escupe un globo de agua. No le corta el canto. Si todavía está ocupada, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	var c := StringName(anim.current_animation)
	if not CHORRITO.has(c): _venia = c if BUCLES.has(c) else &"flotar"
	_lado = 1 - _lado
	_tb = -1.0
	anim.play(CHORRITO[_lado], 0.08)
	anim.seek(0.0)
	return true


## Si puede tirar ahora mismo (no está en medio de otro ataque, ni en el suelo).
func puede_atacar() -> bool:
	var c := StringName(anim.current_animation)
	if CHORRITO.has(c): return anim.current_animation_position >= ENCADENA
	return not (OCUPADA.has(c) or OCUPADA.slice(0, 1).has(StringName(anim.assigned_animation)))


func _atacar() -> void:
	if not CHORRITO.has(StringName(anim.current_animation)):
		_tb = -1.0
		return
	var p := anim.current_animation_position
	if _tb < 0.08 and p >= 0.08: suena(&"chorrito", 0.60, null, randf_range(0.93, 1.08))
	if _tb < SALE and p >= SALE and con_efectos: fx.efecto(&"chorrito")
	_tb = p


func avisa(ataque: StringName, donde: Vector3, a_quien: Variant, parte := 0) -> void:
	pega.emit(ataque, donde, a_quien if _vale(a_quien) else null, parte)


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 4.0)


func _vale(q: Variant) -> bool: return q is Vector3 or (is_instance_valid(q) and q is Node3D)      # en ese orden: preguntarle qué es a algo ya borrado da error


func _poner_suelo(f: Callable) -> void:
	ground_height = f
	if fx != null: fx.ground_height = f


func suena(nombre: StringName, volumen := 0.7, donde: Variant = null, tono := 1.0) -> void:
	if not con_sonido or not is_inside_tree(): return
	if not _sonidos.has(nombre):
		var ruta: String = (get_script() as Script).resource_path.get_base_dir() + "/sonidos/%s.ogg" % nombre
		_sonidos[nombre] = load(ruta) if ResourceLoader.exists(ruta) else null
	if _sonidos[nombre] == null: return
	var p := AudioStreamPlayer3D.new()
	p.bus = &"Efectos"
	p.stream = _sonidos[nombre]
	p.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	p.pitch_scale = tono
	p.unit_size = 2.0
	p.max_distance = 22.0
	p.finished.connect(p.queue_free)
	if donde is Vector3: p.top_level = true
	add_child(p)
	if donde is Vector3: p.global_position = donde
	p.play()


func poner_calidad(n: int) -> void:
	calidad = n
	if fx != null: fx.calidad = n
	_mat.set_shader_parameter("calidad", n)
	if _pieles.has("PielBaja"):
		_pieles["Piel"].visible = n < 2
		_pieles["PielBaja"].visible = n >= 2


func cantar(canto: StringName, dura := 6.0) -> void:
	if not PAR.has(canto):
		return
	_canto = canto
	_dura = dura
	_t = 0.0
	_i = 0
	_mat.set_shader_parameter("par_canta", PAR[canto])


func callar() -> void:
	_canto = &""


func cantando() -> StringName: return _canto


func recarga(canto: StringName, parte: float) -> void:
	_listo[int(PAR[canto]) - 1] = clampf(parte, 0.0, 1.0)
	_mat.set_shader_parameter("listo", _listo)


## Qué tan abierta va la boca en el segundo t (0 a 1), y qué tan aguda es la nota (-1 a 1)
static func voz(canto: StringName, t: float) -> Vector2:
	var fuerza := 0.0
	var agudo := 0.0
	for q in Cantos.MELODIA[canto]:
		var u := t - float(q[0])
		if u < -0.04 or u > float(q[2]) + 0.10:
			continue
		var e := smoothstep(-0.04, 0.05, u) * (1.0 - smoothstep(float(q[2]) - 0.05, float(q[2]) + 0.08, u))
		if e > fuerza:
			fuerza = e
			agudo = clampf((float(q[1]) - 80.0) / 9.0, -1.0, 1.0)
	return Vector2(fuerza, agudo)


func _process(dt: float) -> void:
	_atacar()
	var puede := _canto != &"" and not NO_CANTA.has(StringName(anim.current_animation))
	if _canto != &"":
		_t += dt
		var mel: Array = Cantos.MELODIA[_canto]
		while _i < mel.size() and _t >= float(mel[_i][0]):
			_nota = 1.0
			_nota_t = 0.0
			_i += 1
		if _t >= _dura:
			callar()
	_peso = move_toward(_peso, 1.0 if puede else 0.0, dt * (7.0 if puede else 3.2))
	_nota *= exp(-dt * 4.2)
	_nota_t += dt
	# el agua se lleva los flecos hacia atrás cuando avanza
	if _antes.is_finite() and dt > 0.0:
		var v := global_basis.inverse() * ((global_position - _antes) / dt)
		_arrastre = _arrastre.lerp((-v * 0.55).limit_length(2.6), 1.0 - exp(-dt * 6.0))
	_antes = global_position
	_mat.set_shader_parameter("viento", _arrastre)
	_mat.set_shader_parameter("canta", _peso)
	_mat.set_shader_parameter("nota", _nota)
	_mat.set_shader_parameter("nota_t", _nota_t)
	_cantar_encima(dt)


func _cantar_encima(dt: float) -> void:
	if _peso <= 0.0005:
		if not _puse.is_empty():
			_puse.clear()
		return
	var f := Vector2.ZERO
	var aire := 0.0
	if _canto != &"":
		f = voz(_canto, _t)
		var primera := float(Cantos.MELODIA[_canto][0][0])
		aire = smoothstep(0.0, primera * 0.6, _t) * (1.0 - smoothstep(primera * 0.75, primera + 0.05, _t))
	var larga := 0.0
	if _canto != &"":
		for q in Cantos.MELODIA[_canto]:                   # en las notas largas cierra los ojos de gusto
			if float(q[2]) >= 0.44 and _t > float(q[0]) - 0.05 and _t < float(q[0]) + float(q[2]) + 0.05:
				larga = 1.0
	var meta := {
		"boca": 5.0 * aire + f.x * (17.0 + 7.0 * absf(f.y)), "alza": 7.0 * aire - f.x * (3.0 + 8.0 * f.y), "ladea": 5.0 * sin(_t * 2.1) * minf(1.0, _t), "garganta": 1.15 * aire + 0.55 * f.x + 0.25 * _nota,
		"par": -0.10 * aire + 0.16 + 0.26 * _nota, "otros": -0.10, "ojos": maxf(aire * 0.9, larga), "lengua": f.x,
	}
	for k in _v:
		_v[k] = lerpf(_v[k], meta[k], 1.0 - exp(-dt * (26.0 if k == "boca" else (9.0 if k in ["alza", "ladea", "otros"] else 16.0))))
	var w := _peso
	_gira("Cabeza", Quaternion(Vector3.RIGHT, deg_to_rad(-_v.alza) * w) * Quaternion(Vector3.BACK, deg_to_rad(_v.ladea) * w))
	_gira("Mandibula", Quaternion(Vector3.RIGHT, deg_to_rad(_v.boca) * w))
	_gira("Lengua", Quaternion(Vector3.RIGHT, -0.22 * _v.lengua * w))
	var par := int(PAR.get(_canto, 0)) if _canto != &"" else int(_mat.get_shader_parameter("par_canta"))
	for l in ["R", "L"]:
		var s := 1.0 if l == "R" else -1.0
		for i in [1, 2, 3]:
			var a: float = (_v.par if i == par else _v.otros) * w * s * (1.0 if i < 3 else -1.0)
			_gira("Gill_%s_%d" % [l, i], Quaternion(Vector3.BACK, a * 0.75) * Quaternion(Vector3.UP, (a if i < 3 else -a) * 0.35))
			_gira("Gill_%s_%d_Punta" % [l, i], Quaternion(Vector3.BACK, a * 0.55))
		var n := (OJO * Vector3(s, 1, 1)).normalized()
		var t := (Vector3.UP - n * n.y).normalized()
		var e := n.cross(t).normalized()
		_mezcla("Parpado_" + l, Quaternion(e, 1.12 * 0.22), _v.ojos * w)
		_mezcla("ParpadoBajo_" + l, Quaternion(e, 1.02 * 0.30), _v.ojos * w)
	var g: float = _v.garganta * w
	var i: int = _h["Garganta"][0]
	esqueleto.set_bone_pose_scale(i, _de_clip("Garganta_s", esqueleto.get_bone_pose_scale(i)) * Vector3(1.0 + 0.10 * g, 1.0 + 0.34 * g, 1.0 + 0.15 * g))
	_puse["Garganta_s"] = esqueleto.get_bone_pose_scale(i)


## Lo que puso la animación en este cuadro. Si el clip no toca ese hueso, lo de recién sigue ahí: se usa lo guardado para no sumar sobre lo sumado.
func _de_clip(k: String, ahora: Variant) -> Variant:
	if _puse.has(k) and ahora.is_equal_approx(_puse[k]):
		return _base[k]
	_base[k] = ahora
	return ahora


## Suma un giro a un hueso, en los ejes del modelo (X a su derecha en +X, Y arriba, Z adelante).
func _gira(n: String, q: Quaternion) -> void:
	var h: Array = _h[n]
	var b: Quaternion = _de_clip(n, esqueleto.get_bone_pose_rotation(h[0]))
	var a: Quaternion = h[1]
	var r := (b * (a.inverse() * q * a)).normalized()
	esqueleto.set_bone_pose_rotation(h[0], r)
	_puse[n] = r


## Lleva un hueso hacia un giro fijo (los párpados).
func _mezcla(n: String, q: Quaternion, cuanto: float) -> void:
	var h: Array = _h[n]
	var b: Quaternion = _de_clip(n, esqueleto.get_bone_pose_rotation(h[0]))
	var meta := ((h[2] as Quaternion).inverse() * q * (h[1] as Quaternion)).normalized()
	var r := b.slerp(meta, clampf(cuanto, 0.0, 1.0)).normalized()
	esqueleto.set_bone_pose_rotation(h[0], r)
	_puse[n] = r
