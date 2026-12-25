extends Node3D
## Bastionte V4: los efectos de sus habilidades y emociones. Puramente visual: sin daño, sin empujes y sin reglas de combate.
##
##     fx.play_effect(&"stomp", mascota.global_position, direccion)      # los mismos 21 nombres, alias, momentos y tamaños que en el V3
##     fx.start_stun_over_head(cabeza, direccion, 0.59)                  # las tres estrellas del mareo, hasta stop_stun()
##
## origin: el suelo bajo la mascota, en el mundo. facing: hacia dónde mira (+Z es el frente del modelo). Lo que nace acá se queda donde nació.
## Lo nuevo es opcional: calidad (0 completa a 3 celulares viejos), ground_height (para que el suelo roto siga el relieve), horn_style (&"barrido",
## &"estocada" o &"embestida", para que horn_impact tenga la forma de ese golpe) y shield_hit() (la muralla recibe un golpe ahí donde le pegan).
const EFFECTS: Array[StringName] = [
	&"cornada", &"horn_impact", &"charge", &"stomp", &"taunt", &"shield", &"intercept",
	&"hit", &"ko", &"recover", &"loot_pickup", &"victory",
	&"run_dust", &"landing", &"joy_sparkle", &"affection_sparkle", &"surprise",
	&"sleep", &"anger", &"sadness", &"curiosity", &"fear"
]
const CONTROL_EFFECTS: Array[StringName] = [&"stun_start", &"stun_stop"]
const ALIAS := {
	&"brace": &"shield", &"bracing": &"shield", &"protective_shield": &"shield", &"horn": &"horn_impact", &"horn_slash": &"horn_impact", &"impact": &"horn_impact",
	&"dash": &"charge", &"charge_start": &"charge", &"knockout": &"ko", &"recovery": &"recover", &"loot": &"loot_pickup", &"pickup": &"loot_pickup", &"gather": &"loot_pickup",
	&"celebrate": &"victory", &"stun": &"stun_start", &"aturdido": &"stun_start", &"aturdimiento": &"stun_start", &"stun_on": &"stun_start", &"stun_off": &"stun_stop",
	&"fin_aturdimiento": &"stun_stop", &"stun_end": &"stun_stop", &"run_step": &"run_dust", &"pisada_rapida": &"run_dust", &"land": &"landing", &"aterrizaje": &"landing",
	&"joy": &"joy_sparkle", &"alegria": &"joy_sparkle", &"feliz": &"joy_sparkle", &"affection": &"affection_sparkle", &"carino": &"affection_sparkle", &"afecto": &"affection_sparkle",
	&"sorpresa": &"surprise", &"sorprendido": &"surprise", &"dormir": &"sleep", &"dormido": &"sleep", &"sueno": &"sleep", &"enfado": &"anger", &"enojado": &"anger",
	&"tristeza": &"sadness", &"triste": &"sadness", &"curiosidad": &"curiosity", &"curioso": &"curiosity", &"miedo": &"fear", &"asustado": &"fear"
}
const FORMAS := preload("formas.glb")
const S_PIEDRA := preload("piedra_fx.gdshader")
const S_SUELO := preload("suelo.gdshader")
const S_ONDA := preload("onda.gdshader")
const S_DOMO := preload("domo.gdshader")
const S_TAJO := preload("tajo.gdshader")
const S_PART := preload("particulas.gdshader")
const S_ORBITA := preload("orbita.gdshader")
const T_GRIETAS := preload("grietas.png")
const T_POLVO := preload("polvo.png")
const T_BRILLOS := preload("brillos.png")
const T_RUIDO := preload("ruido.png")
# los ocho dibujitos de brillos.png
const SUAVE := 0
const DESTELLO := 1
const CHISPA := 2
const CORAZON := 3
const ZETA := 4
const GOTA := 5
const PETALO := 6
const BANDERIN := 7

const ORO := Color(1.0, 0.62, 0.14)
const ORO_CLARO := Color(1.0, 0.88, 0.52)
const MARFIL := Color(1.0, 0.95, 0.80)
const POLVO_C := Color(0.86, 0.77, 0.68)
const POLVO_L := Color(0.80, 0.76, 0.90)
const TIERRA := Color(0.84, 0.86, 0.66)

@export_range(4, 48, 1) var max_active_effects: int = 18
@export_range(0.25, 2.0, 0.05) var size_multiplier: float = 1.0
@export var enabled: bool = true
## 0 completa, 1 y 2 más livianas, 3 la de los celulares viejos.
@export_range(0, 3, 1) var calidad: int = 0
## Opcional: func(x, z) -> altura del suelo ahí, en el mundo. Con esto el piso roto y los aros siguen el terreno.
var ground_height := Callable()
## Opcional: la mascota. Interceptar es un salto: con esto la muralla brota donde cayó, y no donde despegó.
var anchor: Node3D
## Qué golpe de cuerno es el próximo horn_impact (&"" = sirve para cualquiera).
var horn_style: StringName = &""
## Hacia qué lado engancha la próxima cornada del ataque básico (1 o -1).
var horn_side := 1.0
## Una órbita de aturdimiento como máximo por componente/mascota.
@export var stun_head_offset := Vector3(0, 1.27, 0.47)
@export_range(0.12, 0.50, 0.01) var stun_orbit_radius: float = 0.28

var _active: Array[Dictionary] = []
var _serial: int = 0
var _azar := RandomNumberGenerator.new()
var _stun_root: Node3D
var _stun_stars: Array[MeshInstance3D] = []
var _stun_estela: ShaderMaterial
var _stun_age: float = 0.0
var _stun_follow: Node3D
var _stun_local_anchor: Vector3 = Vector3.ZERO
var _stun_local_dir: Vector3 = Vector3.BACK
var _stun_head_follow: Node3D
var _stun_head_height: float = 0.59
var _stun_head_facing: Vector3 = Vector3.BACK
static var _mallas := {}


func _ready() -> void:
	set_process(false)


## Devuelve true si se creó el efecto. Un nombre desconocido devuelve false. Admite los alias de ALIAS.
func play_effect(effect_name: StringName, origin: Vector3, facing: Vector3 = Vector3.BACK) -> bool:
	var event: StringName = ALIAS.get(effect_name, effect_name)
	if event == &"stun_stop":
		stop_stun()
		return true
	if not enabled or not is_inside_tree():
		return false
	if event == &"stun_start":
		return start_stun(origin, facing)
	if not EFFECTS.has(event):
		return false
	if event == &"run_dust":                                # nunca más de tres pisadas vivas
		var vivas := 0
		for i in range(_active.size() - 1, -1, -1):
			if _active[i].event == &"run_dust":
				vivas += 1
				if vivas >= 3:
					_delete_burst(_active[i])
					_active.remove_at(i)
	while _active.size() >= max_active_effects:
		_delete_burst(_active.pop_front())
	_serial += 1
	_azar.seed = hash(_serial * 7919)
	var dir := _plana(facing)
	var burst := Node3D.new()
	burst.name = "BastionteFX_%s_%d" % [event, _serial]
	add_child(burst)
	burst.top_level = true                                  # nace en el mundo: no acompaña un salto o giro posterior
	burst.global_transform = Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.z)).scaled(Vector3.ONE * size_multiplier), origin)
	var capas: Array[Dictionary] = []
	call("_" + String(event), burst, capas)
	var vida := 0.0
	for c in capas:
		vida = maxf(vida, float(c.delay) + float(c.dur))
	_active.append({"event": event, "root": burst, "capas": capas, "age": 0.0, "life": vida + 0.035})
	if event == &"intercept":
		_active.back()["cae"] = 0.31
		_active.back()["muro"] = burst.get_node("Muro")
	set_process(true)
	_animate(_active.back(), 0.0)
	return true


func active_effect_count() -> int:
	return _active.size()


## La muralla recibe un golpe: se enciende ahí y la onda corre por las juntas. Solo si hay un escudo levantado.
func shield_hit(where: Vector3) -> bool:
	for b in _active:
		if b.event == &"shield" and float(b.age) < 0.85:
			b["golpe"] = float(b.age)
			for c in b.capas:
				if c.mat is ShaderMaterial and (c.mat.shader == S_DOMO or c.mat.shader == S_PIEDRA):
					c.mat.set_shader_parameter("golpe", where)
			return true
	return false


func clear_effects(keep_stun: bool = false) -> void:
	if not keep_stun:
		stop_stun()
	for burst in _active:
		_delete_burst(burst)
	_active.clear()
	set_process(stun_active())


func _delete_burst(burst: Dictionary) -> void:
	if is_instance_valid(burst.root):
		(burst.root as Node3D).queue_free()


func _process(delta: float) -> void:
	for i in range(_active.size() - 1, -1, -1):
		var burst: Dictionary = _active[i]
		if not is_instance_valid(burst.root):
			_active.remove_at(i)
			continue
		burst.age = float(burst.age) + delta
		if float(burst.age) >= float(burst.life):
			_delete_burst(burst)
			_active.remove_at(i)
		else:
			_animate(burst, float(burst.age))
	_animate_stun(delta)
	if _active.is_empty() and not stun_active():
		set_process(false)


func _animate(burst: Dictionary, age: float) -> void:
	if burst.has("cae") and float(burst.age) <= float(burst.cae) and is_instance_valid(anchor):
		var d := _plana(anchor.global_basis.z)
		(burst.muro as Node3D).global_transform = Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)).scaled(Vector3.ONE * size_multiplier), anchor.global_position)
	for c in burst.capas:
		var t := age - float(c.delay)
		var n: Node3D = c.node
		n.visible = t >= 0.0 and t < float(c.dur)
		if not n.visible:
			continue
		if c.mat != null:
			(c.mat as ShaderMaterial).set_shader_parameter("t", t)
			if burst.has("golpe"):
				(c.mat as ShaderMaterial).set_shader_parameter("golpe_f", maxf(0.0, 1.0 - (age - float(burst.golpe)) / 0.32))
		else:                                                # una luz: sube de golpe y baja
			var u := t / float(c.dur)
			(n as OmniLight3D).light_energy = float(c.luz) * minf(1.0, u * 9.0) * pow(1.0 - u, 1.7)


# ------------------------------------------------------------------ las habilidades
## El suelo se parte en placas como un plato y las juntas se llenan de oro; la onda llega a 2,25 bloques en 0,55 s, como siempre.
func _stomp(b: Node3D, k: Array[Dictionary]) -> void:
	_suelo(b, k, 0, 2.60, 1.65, 0.0, {"corre": Vector2(0.20, 2.25), "tarda": 0.55})
	_onda(b, k, 0, Vector2(0.20, 2.25), 0.55, 0.62, 0.0, Vector2(0.50, 0.20), POLVO_C, Color(1.0, 0.86, 0.50))
	var pl: Array[Transform3D] = []
	var pc: Array[Color] = []
	for i in _n(13):
		var r := lerpf(0.55, 1.95, sqrt((i + 0.5) / _n(13)))
		var a := i * 2.39996 + _azar.randf_range(-0.2, 0.2)
		var af := Vector3(sin(a), 0, cos(a))
		var u := clampf((r - 0.20) / 2.05, 0.0, 1.0)
		var es := lerpf(0.50, 0.27, r / 2.0) * _azar.randf_range(0.8, 1.15)
		var ba := Basis(Vector3.UP.cross(af).normalized(), _azar.randf_range(0.20, 0.52)) * Basis(Vector3.UP, _azar.randf() * TAU)
		pl.append(Transform3D(ba.scaled(Vector3.ONE * es), af * r + Vector3(0, 0.055, 0)))
		pc.append(Color(0.55 * (1.0 - sqrt(1.0 - u)), _azar.randf_range(0.22, 0.46), 0.26, _azar.randf()))
	_piedras(b, k, ["Placa_1", "Placa_2"], 2, pl, pc, 1.05, 0.0, {"tinte": TIERRA})
	_cascotes(b, k, 15, Vector3(0, 0.08, 0), 0.75, Vector2(1.1, 2.7), Vector2(2.2, 4.1), Vector2(0.07, 0.16), 0.95)
	_polvo(b, k, 17, 0.85, 0.0, {"en": Vector3(0, 0.10, 0), "aro": 0.35, "vel": Vector2(3.2, 6.2), "sube": Vector2(0.25, 1.1), "tam": Vector2(0.42, 0.72), "crece": Vector2(0.45, 1.45), "arrastre": 3.4})
	_chispas(b, k, 18, 0.62, 0.02, {"en": Vector3(0, 0.08, 0), "aro": 0.7, "vel": Vector2(0.4, 1.7), "sube": Vector2(2.0, 4.6), "gravedad": 6.5})
	_luz(b, k, 0.42, 0.0, Vector3(0, 0.55, 0), 2.6, 3.6)


## El rugido levanta una muralla de luz que corre hacia afuera, dos veces, y deja flechas que apuntan a él: «mírenme a mí».
func _taunt(b: Node3D, k: Array[Dictionary]) -> void:
	_onda(b, k, 1, Vector2(0.41, 2.25), 0.62, 0.70, 0.0, Vector2(0.55, 0.42), Color(1.0, 0.46, 0.10), ORO_CLARO, 0.10)
	_onda(b, k, 1, Vector2(0.46, 2.45), 0.62, 0.72, 0.16, Vector2(0.42, 0.34), ORO, MARFIL, 0.10)
	_suelo(b, k, 1, 2.60, 0.72, 0.0, {"corre": Vector2(0.41, 2.25), "tarda": 0.62, "ancho": 0.42, "color": Color(1.0, 0.46, 0.10)})
	_suelo(b, k, 2, 2.60, 0.80, 0.34, {"corre": Vector2(0.4, 2.45), "color": Color(1.0, 0.42, 0.10)})
	for i in _n(5):                                          # la voz: aros que salen de la boca
		_aro(b, k, 0.44, 0.12 * i, Vector3(0, 0.70, 0.98), 0.44 + 0.04 * i, 1.0, Color(1.0, 0.70, 0.30), MARFIL)
	_chispas(b, k, 12, 0.60, 0.05, {"en": Vector3(0, 0.30, 0), "aro": 0.55, "vel": Vector2(0.5, 1.5), "sube": Vector2(1.0, 2.6), "gravedad": 1.5})
	_polvo(b, k, 9, 0.70, 0.04, {"en": Vector3(0, 0.06, 0), "aro": 0.55, "vel": Vector2(2.0, 3.6), "sube": Vector2(0.1, 0.5), "tam": Vector2(0.30, 0.46), "crece": Vector2(0.5, 1.3), "alfa": 0.55})


## Las losas de su lomo, en grande: vuelan, se traban una con otra delante de él y se quedan hasta el segundo 0,80. Mismo tamaño que la cúpula de antes.
func _shield(b: Node3D, k: Array[Dictionary]) -> void:
	var ce := Vector3(0, 0.43, 0.22)
	var R := 1.12
	var tr := {"Losa_1": [], "Losa_2": [], "Losa_3": [], "Losa_Torre": []}
	var cu := {"Losa_1": [], "Losa_2": [], "Losa_3": [], "Losa_Torre": []}
	var j := 0
	for f in 4:
		var el := -0.20 + 0.385 * f
		var paso := 0.445 / cos(el)
		var m := int(2.62 / paso)
		if (m % 2 == 1) == (f % 2 == 1):
			m -= 1
		for i in m + 1:
			var az := (i - m * 0.5) * paso
			var n := Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el))
			var p := ce + Vector3(n.x * R, n.y * R * 0.89, n.z * R)
			var d := Vector2(az, el - 0.18).length()
			var es := _azar.randf_range(0.96, 1.04) * 1.10
			var ba := Basis.looking_at(-n, Vector3.UP) * Basis(Vector3.BACK, _azar.randf_range(-0.05, 0.05))
			var cual: String = "Losa_%d" % (j % 3 + 1) if not (f == 1 and absf(az) < 0.02) else "Losa_Torre"
			tr[cual].append(Transform3D(ba.scaled(Vector3(es, es, es * 0.9)), p))
			cu[cual].append(Color(0.105 * d, 0.80 + 0.055 * d + _azar.randf_range(0.0, 0.05), _azar.randf(), 0.42))
			j += 1
	if calidad < 3:
		for cual in tr:
			_piedras(b, k, [cual], 1, tr[cual], cu[cual], 1.10, 0.0, {})
	_malla(b, k, _domo(), _mat(S_DOMO, {"vida": 1.10, "sale": 0.80}), 1.10, 0.0, ce, Vector3(R * 1.02, R * 0.905, R * 1.02))
	_suelo(b, k, 1, 1.75, 0.62, 0.0, {"corre": Vector2(0.77, 1.34), "tarda": 0.40, "ancho": 0.30, "frente": 0.0})
	_polvo(b, k, 9, 0.62, 0.02, {"en": Vector3(0, 0.05, 0.22), "aro": 1.05, "medio": true, "vel": Vector2(0.6, 1.6), "sube": Vector2(0.2, 0.7), "tam": Vector2(0.26, 0.42), "crece": Vector2(0.5, 1.3), "alfa": 0.6})
	_chispas(b, k, 14, 0.50, 0.12, {"en": Vector3(0, 0.50, 0.22), "aro": 1.10, "medio": true, "vel": Vector2(0.8, 2.4), "sube": Vector2(0.5, 2.2), "gravedad": 4.0, "alto": 0.55})
	_chispas(b, k, 8, 0.34, 0.80, {"en": Vector3(0, 0.50, 0.22), "aro": 1.10, "medio": true, "vel": Vector2(0.4, 1.4), "sube": Vector2(0.4, 1.4), "gravedad": 2.0, "alto": 0.55})
	_luz(b, k, 0.55, 0.10, Vector3(0, 0.7, 0.9), 1.5, 2.6)


## Dos partes: el salto, con polvo y estelas atrás; y a los 0,31 s, cuando cae delante de quien protege, cinco almenas que brotan del suelo.
func _intercept(b: Node3D, k: Array[Dictionary]) -> void:
	_polvo(b, k, 13, 0.56, 0.0, {"en": Vector3(0, 0.08, -0.55), "ancho": 0.70, "dir": Vector3(0, 0.16, -1), "vel": Vector2(1.6, 4.6), "tam": Vector2(0.34, 0.56), "crece": Vector2(0.5, 1.35)})
	_chispas(b, k, 12, 0.36, 0.0, {"en": Vector3(0, 0.44, -0.40), "ancho": 0.80, "alto": 0.55, "dir": Vector3(0, 0, -1), "vel": Vector2(4.5, 9.0), "tam": Vector2(0.14, 0.26), "gravedad": 0.0, "larga": 6.0, "arrastre": 5.0})
	var mu := Node3D.new()
	mu.name = "Muro"
	b.add_child(mu)
	var al: Array[Transform3D] = []
	var ac: Array[Color] = []
	for i in 5:
		var az := (i - 2) * 0.375
		var n := Vector3(sin(az), 0, cos(az))
		al.append(Transform3D(Basis.looking_at(-n, Vector3.UP) * Basis(Vector3.BACK, _azar.randf_range(-0.05, 0.05)) * Basis.from_scale(Vector3(0.80, 0.86 if i % 2 == 0 else 0.98, 0.85)), Vector3(0, 0.0, 0.16) + n * 1.10))
		ac.append(Color(0.055 * absf(i - 2), 0.46 - 0.03 * absf(i - 2), 0.85, _azar.randf()))
	_piedras(mu, k, ["Almena"], 2, al, ac, 0.86, 0.30, {})
	_suelo(mu, k, 1, 1.75, 0.46, 0.31, {"corre": Vector2(0.70, 1.45), "tarda": 0.30, "ancho": 0.34, "frente": 0.35})
	_polvo(mu, k, 11, 0.60, 0.31, {"en": Vector3(0, 0.05, 0.16), "aro": 1.12, "medio": true, "vel": Vector2(0.6, 2.2), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.30, 0.48), "crece": Vector2(0.5, 1.4)})
	_cascotes(mu, k, 9, Vector3(0, 0.06, 0.16), 1.10, Vector2(0.4, 1.5), Vector2(1.6, 3.0), Vector2(0.05, 0.11), 0.75, 0.31, true)
	_chispas(mu, k, 14, 0.42, 0.32, {"en": Vector3(0, 0.30, 0.16), "aro": 1.14, "medio": true, "vel": Vector2(0.8, 2.6), "sube": Vector2(1.2, 3.2), "gravedad": 6.0})
	_luz(mu, k, 0.36, 0.31, Vector3(0, 0.55, 1.0), 2.0, 2.4)


## Arranca como un ariete: junta el oro en las patas, y sale dejando el suelo levantado. No mueve a nadie.
func _charge(b: Node3D, k: Array[Dictionary]) -> void:
	_suelo(b, k, 1, 1.40, 0.34, 0.0, {"corre": Vector2(0.95, 0.55), "tarda": 0.30, "ancho": 0.26, "en": Vector3(0, 0, -0.35)})
	_polvo(b, k, 17, 0.78, 0.0, {"en": Vector3(0, 0.10, -0.45), "ancho": 0.72, "dir": Vector3(0, 0.20, -1), "vel": Vector2(1.6, 5.4), "tam": Vector2(0.38, 0.62), "crece": Vector2(0.45, 1.5), "arrastre": 3.2, "retardo": 0.10})
	_chispas(b, k, 15, 0.52, 0.0, {"en": Vector3(0, 0.48, -0.45), "ancho": 0.95, "alto": 0.80, "dir": Vector3(0, 0, -1), "vel": Vector2(4.0, 9.0), "tam": Vector2(0.14, 0.26), "gravedad": 0.0, "larga": 6.0, "arrastre": 4.2, "retardo": 0.12})
	_cascotes(b, k, 9, Vector3(0, 0.08, -0.45), 0.30, Vector2(0.5, 1.4), Vector2(1.8, 3.4), Vector2(0.06, 0.13), 0.85, 0.0, false, Vector3(0, 0, -2.4))


## El cuerno pega. horn_style le da la forma del golpe: medialuna, punta que atraviesa, o el choque entero de la embestida.
func _horn_impact(b: Node3D, k: Array[Dictionary]) -> void:
	var como := horn_style
	horn_style = &""
	var gr := como == &"embestida"
	var pega := Vector3(0, 0.72 if gr else 0.68, 1.08)
	if como != &"estocada" and not gr:
		_malla(b, k, _medialuna(), _mat(S_TAJO, {"forma": 0, "vida": 0.34}), 0.34, 0.0, Vector3(0, 0.68, 0.26), Vector3(1.22, 1.25, 1.28), Vector3(0.12, 0.0, 0.17))
	if como == &"estocada" or gr:
		for i in 3:
			_malla(b, k, _punta(), _mat(S_TAJO, {"forma": 1, "vida": 0.34}), 0.34, 0.0, Vector3(0, pega.y, 0.70), Vector3(0.62 if gr else 0.46, 1.0, 1.55 if gr else 1.30), Vector3(0, 0, PI * i / 3.0 + 0.3))
	if como != &"barrido":
		_aro(b, k, 0.36 if gr else 0.28, 0.0, pega + Vector3(0, 0, 0.12), 1.15 if gr else 0.62, 0.0, ORO, MARFIL)
	_dibujos(b, k, DESTELLO, 1, 0.24, 0.0, {"en": pega, "tam": Vector2(1.9, 1.9) if gr else (Vector2(0.95, 0.95) if como == &"barrido" else Vector2(1.25, 1.25)), "crece": Vector2(0.55, 1.15), "color": MARFIL, "aparece": Vector2(0.05, 0.15), "tapa": 0.35})
	_chispas(b, k, 24 if gr else 15, 0.42, 0.0, {"en": pega, "ancho": 0.14, "alto": 0.14, "dir": Vector3(0, 0.18, 1), "abre": 1.05, "vel": Vector2(2.4, 6.5), "gravedad": 7.0, "arrastre": 2.6, "larga": 3.6})
	_cascotes(b, k, 12 if gr else 6, pega, 0.06, Vector2(0.5, 2.0), Vector2(0.8, 2.6), Vector2(0.045, 0.11), 0.75, 0.0, false, Vector3(0, 0, 1.6))
	if gr:
		_polvo(b, k, 12, 0.72, 0.02, {"en": Vector3(0, 0.12, 0.95), "aro": 0.25, "vel": Vector2(2.2, 4.6), "sube": Vector2(0.4, 1.6), "tam": Vector2(0.38, 0.62), "crece": Vector2(0.5, 1.45)})
		_suelo(b, k, 0, 1.55, 1.25, 0.0, {"corre": Vector2(0.10, 1.35), "tarda": 0.32, "en": Vector3(0, 0, 0.95)})
	_luz(b, k, 0.26, 0.0, pega, 2.4 if gr else 1.4, 3.0 if gr else 2.0)


## El ataque básico: el cuerno engancha hacia arriba. Una medialuna parada, chispas que suben y un par de piedritas.
func _cornada(b: Node3D, k: Array[Dictionary]) -> void:
	var q := horn_side
	var p := Vector3(0.10 * q, 0.80, 1.16)
	_malla(b, k, _medialuna(), _mat(S_TAJO, {"forma": 0, "vida": 0.24}), 0.24, 0.0, Vector3(0.04 * q, 0.62, 0.52), Vector3(0.74, 0.80, 0.80), Vector3(-0.35, 0.0, q * 1.12))
	_aro(b, k, 0.20, 0.0, p, 0.40, 0.0, ORO, MARFIL)
	_dibujos(b, k, DESTELLO, 1, 0.18, 0.0, {"en": p, "tam": Vector2(0.82, 0.82), "crece": Vector2(0.55, 1.15), "color": MARFIL, "aparece": Vector2(0.05, 0.15), "tapa": 0.35})
	_chispas(b, k, 9, 0.34, 0.0, {"en": p, "ancho": 0.10, "alto": 0.10, "dir": Vector3(0.45 * q, 1.0, 0.55), "abre": 0.75, "vel": Vector2(1.8, 4.6), "gravedad": 7.0, "arrastre": 2.4, "larga": 3.2})
	_cascotes(b, k, 3, p, 0.05, Vector2(0.4, 1.4), Vector2(1.2, 2.6), Vector2(0.035, 0.075), 0.60, 0.0, false, Vector3(0.3 * q, 0, 1.0))
	_polvo(b, k, 3, 0.34, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.4, 1.0), "sube": Vector2(0.1, 0.7), "tam": Vector2(0.18, 0.28), "crece": Vector2(0.5, 1.3), "alfa": 0.55})


## Una esquirla, y un poco de oro que salta: ahí va a quedar otra grieta.
func _hit(b: Node3D, k: Array[Dictionary]) -> void:
	var p := Vector3(0, 0.66, 0.98)
	_dibujos(b, k, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(1.15, 1.15), "crece": Vector2(0.6, 1.1), "color": MARFIL, "aparece": Vector2(0.05, 0.15), "tapa": 0.35})
	_aro(b, k, 0.24, 0.0, p, 0.42, 0.0, ORO, MARFIL)
	_chispas(b, k, 13, 0.36, 0.0, {"en": p, "ancho": 0.10, "alto": 0.10, "dir": Vector3(0, 0.5, 0.6), "abre": 1.6, "vel": Vector2(1.8, 4.4), "gravedad": 7.0, "larga": 3.0})
	_cascotes(b, k, 7, p, 0.05, Vector2(0.6, 1.7), Vector2(0.9, 2.4), Vector2(0.040, 0.085), 0.60, 0.0, false, Vector3(0, 0, 0.6))
	_polvo(b, k, 4, 0.36, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.5, 1.2), "sube": Vector2(0.0, 0.5), "tam": Vector2(0.20, 0.30), "crece": Vector2(0.5, 1.3), "alfa": 0.6})


## Cae con todo su peso: el suelo se hunde, pero esta vez las juntas quedan apagadas y el oro se le escapa hacia arriba.
func _ko(b: Node3D, k: Array[Dictionary]) -> void:
	_suelo(b, k, 0, 1.75, 1.60, 0.0, {"corre": Vector2(0.10, 1.40), "tarda": 0.40, "color": Color(0.36, 0.22, 0.20), "claro": Color(0.62, 0.42, 0.30)})
	_onda(b, k, 0, Vector2(0.35, 1.75), 0.50, 0.60, 0.0, Vector2(0.42, 0.14), POLVO_C, POLVO_C)
	_polvo(b, k, 18, 1.0, 0.0, {"en": Vector3(0, 0.10, 0), "aro": 0.45, "vel": Vector2(2.4, 5.0), "sube": Vector2(0.2, 1.2), "tam": Vector2(0.44, 0.76), "crece": Vector2(0.5, 1.5)})
	_cascotes(b, k, 9, Vector3(0, 0.08, 0), 0.55, Vector2(0.8, 1.9), Vector2(1.6, 3.0), Vector2(0.06, 0.13), 0.85)
	_dibujos(b, k, SUAVE, 12, 1.35, 0.10, {"en": Vector3(0, 0.45, 0), "ancho": 0.9, "alto": 0.5, "hondo": 1.1, "dir": Vector3(0, 1, 0), "vel": Vector2(0.3, 0.8), "tam": Vector2(0.05, 0.11), "color": ORO_CLARO, "retardo": 0.35, "ladeo": 0.12, "titila": 0.5, "aparece": Vector2(0.15, 0.35)})


## El oro le vuelve: sube del suelo en espiral y se le mete en las grietas.
func _recover(b: Node3D, k: Array[Dictionary]) -> void:
	_suelo(b, k, 3, 1.60, 0.66, 0.0, {"corre": Vector2(0.45, 1.45)})
	_suelo(b, k, 1, 1.40, 0.53, 0.0, {"corre": Vector2(0.42, 1.12), "tarda": 0.42, "ancho": 0.24, "fuerza": 0.8})
	_dibujos(b, k, SUAVE, 18, 0.62, 0.0, {"en": Vector3(0, 0.05, 0), "aro": 0.95, "sube": Vector2(0.9, 1.9), "vel": Vector2(0.0, 0.0), "tam": Vector2(0.07, 0.15), "color": ORO_CLARO, "remolino": 0.55, "retardo": 0.14, "iman": 0.55, "centro": Vector3(0, 0.62, 0), "arrastre": 1.0})
	_chispas(b, k, 8, 0.42, 0.18, {"en": Vector3(0, 0.55, 0), "aro": 0.45, "vel": Vector2(0.4, 1.2), "sube": Vector2(0.8, 1.9), "gravedad": 1.0})


## Lo guarda con la llave: la luz se le mete por el pecho.
func _loot_pickup(b: Node3D, k: Array[Dictionary]) -> void:
	_dibujos(b, k, SUAVE, 10, 0.42, 0.0, {"en": Vector3(0, 0.10, 0.75), "aro": 0.42, "sube": Vector2(0.4, 1.0), "vel": Vector2(-0.3, 0.2), "tam": Vector2(0.07, 0.13), "color": ORO_CLARO, "iman": 1.0, "centro": Vector3(0, 0.36, 0.52), "remolino": 0.4, "retardo": 0.06, "aparece": Vector2(0.10, 0.85)})
	_dibujos(b, k, DESTELLO, 1, 0.26, 0.28, {"en": Vector3(0, 0.36, 0.60), "tam": Vector2(0.62, 0.62), "crece": Vector2(0.4, 1.0), "color": MARFIL, "aparece": Vector2(0.2, 0.3), "tapa": 0.35})
	_suelo(b, k, 1, 0.80, 0.30, 0.02, {"corre": Vector2(0.62, 0.30), "tarda": 0.26, "ancho": 0.14, "en": Vector3(0, 0, 0.70)})


## Banderines de la casa y polvo de oro.
func _victory(b: Node3D, k: Array[Dictionary]) -> void:
	_onda(b, k, 1, Vector2(0.48, 1.13), 0.50, 0.62, 0.0, Vector2(0.16, 0.46), ORO, MARFIL, 0.06)
	_suelo(b, k, 1, 1.40, 0.56, 0.0, {"corre": Vector2(0.48, 1.13), "tarda": 0.46, "ancho": 0.22})
	for q in [[Color(0.90, 0.20, 0.32), 9], [Color(1.0, 0.74, 0.26), 8], [Color(0.24, 0.80, 0.76), 5]]:
		_dibujos(b, k, BANDERIN, q[1], 1.15, 0.0, {"en": Vector3(0, 0.95, 0), "aro": 0.20, "vel": Vector2(0.5, 1.7), "sube": Vector2(1.8, 3.6), "tam": Vector2(0.12, 0.19), "color": q[0], "gravedad": 3.4, "arrastre": 1.9, "gira": 1.6, "ladeo": 0.16, "aparece": Vector2(0.03, 0.72), "tapa": 1.0})
	_chispas(b, k, 12, 0.60, 0.0, {"en": Vector3(0, 0.80, 0), "aro": 0.25, "vel": Vector2(0.4, 1.5), "sube": Vector2(1.6, 3.4), "gravedad": 4.0})


## Pisadas de carrera: chicas, cortas y a ras del suelo.
func _run_dust(b: Node3D, k: Array[Dictionary]) -> void:
	_polvo(b, k, 6, 0.40, 0.0, {"en": Vector3(0, 0.06, -0.42), "ancho": 0.62, "hondo": 0.4, "dir": Vector3(0, 0.30, -1), "vel": Vector2(0.9, 2.8), "tam": Vector2(0.24, 0.38), "crece": Vector2(0.5, 1.4), "alfa": 0.85})
	if calidad < 2:
		_cascotes(b, k, 3, Vector3(0, 0.04, -0.24), 0.20, Vector2(0.2, 0.6), Vector2(0.9, 1.7), Vector2(0.025, 0.055), 0.34, 0.0, false, Vector3(0, 0, -0.9))


func _landing(b: Node3D, k: Array[Dictionary]) -> void:
	_polvo(b, k, 12, 0.55, 0.0, {"en": Vector3(0, 0.05, 0), "aro": 0.45, "vel": Vector2(1.6, 3.0), "sube": Vector2(0.1, 0.5), "tam": Vector2(0.24, 0.40), "crece": Vector2(0.5, 1.4), "alfa": 0.8})
	_onda(b, k, 0, Vector2(0.40, 1.05), 0.30, 0.36, 0.0, Vector2(0.20, 0.08), POLVO_C, POLVO_C, 0.2, 0.7)
	_cascotes(b, k, 6, Vector3(0, 0.05, 0), 0.50, Vector2(0.4, 1.1), Vector2(0.9, 1.8), Vector2(0.030, 0.070), 0.50)


# ------------------------------------------------------------------ las emociones: chicas, cerca de la cabeza
func _joy_sparkle(b: Node3D, k: Array[Dictionary]) -> void:
	_dibujos(b, k, DESTELLO, 7, 0.75, 0.0, {"en": Vector3(0, 1.05, 0.30), "aro": 0.42, "vel": Vector2(0.3, 0.8), "sube": Vector2(0.4, 1.1), "tam": Vector2(0.16, 0.30), "color": ORO_CLARO, "retardo": 0.28, "gira": 0.25, "aparece": Vector2(0.2, 0.45), "tapa": 0.5})
	_dibujos(b, k, PETALO, 6, 1.05, 0.0, {"en": Vector3(0.10, 1.05, 0.10), "aro": 0.15, "vel": Vector2(0.3, 0.9), "sube": Vector2(0.9, 1.7), "tam": Vector2(0.08, 0.13), "color": Color(1.0, 0.66, 0.78), "gravedad": 1.4, "arrastre": 1.6, "gira": 0.8, "ladeo": 0.18, "aparece": Vector2(0.05, 0.6), "tapa": 1.0})


func _affection_sparkle(b: Node3D, k: Array[Dictionary]) -> void:
	_dibujos(b, k, CORAZON, 4, 1.05, 0.0, {"en": Vector3(0, 0.98, 0.62), "ancho": 0.42, "dir": Vector3(0, 1, 0), "vel": Vector2(0.45, 0.80), "tam": Vector2(0.11, 0.17), "color": Color(1.0, 0.45, 0.58), "retardo": 0.42, "ladeo": 0.09, "gira": 0.06, "crece": Vector2(0.35, 1.05), "aparece": Vector2(0.12, 0.6), "arrastre": 0.8, "tapa": 0.95})
	_dibujos(b, k, SUAVE, 7, 0.95, 0.0, {"en": Vector3(0, 0.80, 0.55), "aro": 0.30, "vel": Vector2(0.05, 0.25), "sube": Vector2(0.3, 0.7), "tam": Vector2(0.05, 0.10), "color": Color(1.0, 0.78, 0.66), "retardo": 0.35, "titila": 0.4, "arrastre": 0.8})


func _surprise(b: Node3D, k: Array[Dictionary]) -> void:
	for i in 5:                                              # rayitas que saltan de la cabeza
		var a := (i - 2) * 0.42
		_dibujos(b, k, CHISPA, 1, 0.34, 0.0, {"en": Vector3(sin(a) * 0.40, 1.02 + cos(a) * 0.34, 0.46), "dir": Vector3(sin(a), cos(a), 0), "vel": Vector2(1.1, 1.2), "tam": Vector2(0.20, 0.20), "color": MARFIL, "larga": 1.5, "arrastre": 5.0, "aparece": Vector2(0.1, 0.35), "tapa": 0.8})


func _sleep(b: Node3D, k: Array[Dictionary]) -> void:
	_dibujos(b, k, ZETA, 2, 1.30, 0.0, {"en": Vector3(0.05, 0.62, 0.62), "ancho": 0.06, "dir": Vector3(0.35, 1, 0.1), "vel": Vector2(0.42, 0.50), "tam": Vector2(0.10, 0.15), "color": Color(0.86, 0.90, 1.0), "retardo": 0.45, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "gira": 0.05, "arrastre": 0.4, "aparece": Vector2(0.15, 0.5), "tapa": 0.8})
	_polvo(b, k, 4, 1.0, 0.0, {"en": Vector3(0, 0.12, 0.98), "ancho": 0.10, "dir": Vector3(0, 0.25, 1), "vel": Vector2(0.3, 0.7), "tam": Vector2(0.10, 0.17), "crece": Vector2(0.4, 1.7), "alfa": 0.34, "tono": Color(0.90, 0.94, 1.0), "arrastre": 2.0, "retardo": 0.15})


func _anger(b: Node3D, k: Array[Dictionary]) -> void:
	for q in [-1.0, 1.0]:                                    # vapor por los dos ollares
		_polvo(b, k, 7, 0.62, 0.0, {"en": Vector3(q * 0.10, 0.44, 0.94), "ancho": 0.03, "dir": Vector3(q * 0.75, 0.10, 0.9), "vel": Vector2(1.4, 3.0), "tam": Vector2(0.15, 0.25), "crece": Vector2(0.30, 1.8), "alfa": 0.70, "tono": Color(1.0, 0.93, 0.88), "arrastre": 4.5, "retardo": 0.12})
	_chispas(b, k, 7, 0.40, 0.0, {"en": Vector3(0, 0.44, 0.95), "ancho": 0.20, "dir": Vector3(0, 0.4, 0.8), "abre": 0.9, "vel": Vector2(0.8, 2.2), "gravedad": 2.0, "color": Color(1.0, 0.42, 0.14)})


func _sadness(b: Node3D, k: Array[Dictionary]) -> void:
	for q in [-1.0, 1.0]:
		_dibujos(b, k, GOTA, 1 if q < 0.0 else 2, 0.78, 0.0 if q < 0.0 else 0.10, {"en": Vector3(q * 0.27, 0.50, 0.74), "dir": Vector3(q, 0.35, 0.3), "vel": Vector2(0.25, 0.40), "tam": Vector2(0.085, 0.115), "color": Color(0.62, 0.86, 1.0), "gravedad": 1.7, "arrastre": 0.6, "retardo": 0.30, "crece": Vector2(0.5, 1.0), "aparece": Vector2(0.15, 0.75), "tapa": 0.9})
	_polvo(b, k, 3, 0.80, 0.0, {"en": Vector3(0, 0.20, 0.95), "ancho": 0.08, "dir": Vector3(0, -0.05, 1), "vel": Vector2(0.5, 0.9), "tam": Vector2(0.12, 0.20), "crece": Vector2(0.4, 1.6), "alfa": 0.36, "tono": Color(0.86, 0.92, 1.0)})


func _curiosity(b: Node3D, k: Array[Dictionary]) -> void:
	_dibujos(b, k, DESTELLO, 3, 0.55, 0.0, {"en": Vector3(0.05, 1.10, 0.56), "aro": 0.20, "vel": Vector2(0.1, 0.3), "sube": Vector2(0.3, 0.6), "tam": Vector2(0.13, 0.22), "color": ORO_CLARO, "retardo": 0.20, "gira": 0.2, "aparece": Vector2(0.2, 0.45), "tapa": 0.5})


func _fear(b: Node3D, k: Array[Dictionary]) -> void:
	for q in [-1.0, 1.0]:                                    # gotitas de susto que saltan de la frente
		_dibujos(b, k, GOTA, 3, 0.52, 0.0, {"en": Vector3(q * 0.24, 0.96, 0.50), "ancho": 0.10, "alto": 0.10, "dir": Vector3(q, 0.8, 0.1), "abre": 0.5, "vel": Vector2(0.9, 1.6), "tam": Vector2(0.10, 0.15), "color": Color(0.74, 0.92, 1.0), "gravedad": 3.6, "arrastre": 1.2, "retardo": 0.14, "aparece": Vector2(0.1, 0.6), "tapa": 0.9})
	_polvo(b, k, 4, 0.50, 0.0, {"en": Vector3(0, 0.56, 0.95), "ancho": 0.10, "dir": Vector3(0, 0.15, 1), "vel": Vector2(0.4, 1.0), "tam": Vector2(0.10, 0.17), "crece": Vector2(0.4, 1.6), "alfa": 0.34, "tono": Color(0.88, 0.95, 1.0)})


# ------------------------------------------------------------------ las piezas con que se arman
func _n(k: int) -> int:
	return maxi(1, roundi(k * [1.0, 0.8, 0.55, 0.35][clampi(calidad, 0, 3)]))


static func _plana(v: Vector3) -> Vector3:
	var d := Vector3(v.x, 0.0, v.z)
	return Vector3.BACK if d.length_squared() < 0.0001 else d.normalized()


static func _mat(s: Shader, p: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = s
	if s != S_PIEDRA and s != S_PART and s != S_DOMO and s != S_ORBITA:
		m.set_shader_parameter("ruido", T_RUIDO)
	for c in p:
		m.set_shader_parameter(c, p[c])
	return m


func _malla(b: Node3D, k: Array[Dictionary], malla: Mesh, mat: ShaderMaterial, dur: float, delay: float, en := Vector3.ZERO, esc := Vector3.ONE, giro := Vector3.ZERO, orden := 0) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = malla
	_listo(n, mat, orden)
	n.transform = Transform3D(Basis.from_euler(giro) * Basis.from_scale(esc), en)
	b.add_child(n)
	k.append({"node": n, "mat": mat, "delay": delay, "dur": dur})
	return n


func _listo(n: GeometryInstance3D, mat: ShaderMaterial, orden := 0) -> void:
	n.material_override = mat
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	n.sorting_offset = orden * 0.5
	n.custom_aabb = AABB(Vector3(-4, -2, -4), Vector3(8, 6, 8))


func _suelo(b: Node3D, k: Array[Dictionary], dibujo: int, radio: float, vida: float, delay: float, p: Dictionary) -> void:
	var en: Vector3 = p.get("en", Vector3.ZERO)
	var q := {"dibujo": dibujo, "radio": radio, "vida": vida, "tarda": p.get("tarda", vida), "corre": p.get("corre", Vector2(0.2, radio)), "ancho": p.get("ancho", 0.2), "frente": p.get("frente", -2.0), "fuerza": p.get("fuerza", 1.0), "color": p.get("color", ORO), "claro": p.get("claro", ORO_CLARO)}
	if dibujo == 0:
		q["mapa"] = T_GRIETAS
	var malla: Mesh = _disco()
	if ground_height.is_valid() and calidad < 3:
		malla = _disco_relieve(b.global_transform * en, radio * b.global_transform.basis.get_scale().x, b.global_transform.basis.orthonormalized(), b.global_position.y)
	_malla(b, k, malla, _mat(S_SUELO, q), vida, delay, en + Vector3(0, 0.035 + 0.006 * dibujo, 0), Vector3.ONE, Vector3.ZERO, -4 + dibujo)


func _onda(b: Node3D, k: Array[Dictionary], dibujo: int, corre: Vector2, tarda: float, vida: float, delay: float, alto: Vector2, color: Color, claro: Color, abre := 0.45, fuerza := 1.0) -> void:
	_malla(b, k, _cilindro(), _mat(S_ONDA, {"dibujo": dibujo, "vida": vida, "corre": corre, "tarda": tarda, "alto": alto, "abre": abre, "color": color, "claro": claro, "fuerza": fuerza}), vida, delay)


func _aro(b: Node3D, k: Array[Dictionary], vida: float, delay: float, en: Vector3, radio: float, avanza: float, color: Color, claro: Color) -> void:
	_malla(b, k, _cuadro(), _mat(S_TAJO, {"forma": 2, "vida": vida, "color": color, "claro": claro}), vida, delay, en + Vector3(0, 0.10 * avanza, 0.42 * avanza), Vector3.ONE * radio * 2.0, Vector3(-0.22 * avanza, 0, 0))


## Piedras con la luz del juego. tr y cu: dónde va cada una y su INSTANCE_CUSTOM (ver piedra_fx.gdshader)
func _piedras(b: Node3D, k: Array[Dictionary], nombres: Array, modo: int, tr: Array, cu: Array, vida: float, delay: float, p: Dictionary) -> void:
	for i in nombres.size():
		var t: Array[Transform3D] = []
		var c: Array[Color] = []
		for j in range(i, tr.size(), nombres.size()):
			t.append(tr[j])
			c.append(cu[j])
		if t.is_empty():
			continue
		var mat := _mat(S_PIEDRA, {"modo": modo, "vida": vida, "piso": b.global_position.y})
		for q in p:
			mat.set_shader_parameter(q, p[q])
		_muchas(b, k, forma(nombres[i]), t, c, [], mat, vida, delay, modo != 0)


func _muchas(b: Node3D, k: Array[Dictionary], malla: Mesh, tr: Array, cu: Array, colores: Array, mat: ShaderMaterial, vida: float, delay: float, sombra := false) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                                     # sin color por instancia, en Compatibility con INSTANCE_CUSTOM salen negras
	mm.use_custom_data = true
	mm.mesh = malla
	mm.instance_count = tr.size()
	for i in tr.size():
		mm.set_instance_transform(i, tr[i])
		mm.set_instance_custom_data(i, cu[i])
		mm.set_instance_color(i, colores[i] if i < colores.size() else Color.WHITE)
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	_listo(n, mat, 2)
	if sombra and calidad < 2:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	b.add_child(n)
	k.append({"node": n, "mat": mat, "delay": delay, "dur": vida})


func _cascotes(b: Node3D, k: Array[Dictionary], cuantos: int, en: Vector3, aro: float, sale: Vector2, sube: Vector2, tam: Vector2, vida: float, delay := 0.0, medio := false, mas := Vector3.ZERO) -> void:
	var gi := b.global_transform.basis.orthonormalized()
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in _n(cuantos):
		var a := (i * 2.39996 + _azar.randf() * 0.5) if not medio else _azar.randf_range(-1.25, 1.25)
		var af := Vector3(sin(a), 0, cos(a))
		var v := gi * (af * _azar.randf_range(sale.x, sale.y) + mas * _azar.randf_range(0.5, 1.2) + Vector3(0, _azar.randf_range(sube.x, sube.y), 0))
		var t := _azar.randf_range(tam.x, tam.y)
		tr.append(Transform3D(Basis.from_euler(Vector3(_azar.randf(), _azar.randf(), _azar.randf()) * TAU).scaled(Vector3(t, t * _azar.randf_range(0.7, 1.0), t)), en + af * aro * _azar.randf_range(0.6, 1.1)))
		cu.append(Color(v.x, v.y, v.z, _azar.randf()))
	_piedras(b, k, ["Roca_1", "Roca_2", "Roca_3"], 0, tr, cu, vida, delay, {"tinte": TIERRA})


## p: en, y cómo se reparten: aro (alrededor) o ancho/alto/hondo (en una caja); hacia dónde: dir + abre, o vel hacia afuera y sube.
func _reparte(b: Node3D, n: int, p: Dictionary) -> Array:
	var gi := b.global_transform.basis.orthonormalized()
	var en: Vector3 = p.get("en", Vector3.ZERO)
	var aro: float = p.get("aro", 0.0)
	var ancho: float = p.get("ancho", 0.0)
	var alto: float = p.get("alto", 0.0)
	var hondo: float = p.get("hondo", 0.0)
	var vel: Vector2 = p.get("vel", Vector2.ZERO)
	var sube: Vector2 = p.get("sube", Vector2.ZERO)
	var tam: Vector2 = p.get("tam", Vector2(0.1, 0.1))
	var abre: float = p.get("abre", 0.35)
	var medio: bool = p.get("medio", false)
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in n:
		var a := _azar.randf_range(-1.35, 1.35) if medio else i * 2.39996 + _azar.randf_range(-0.3, 0.3)
		var af := Vector3(sin(a), 0, cos(a))
		var q := en + af * aro * _azar.randf_range(0.82, 1.12) + Vector3(_azar.randf_range(-0.5, 0.5) * ancho, _azar.randf_range(-0.5, 0.5) * alto, _azar.randf_range(-0.5, 0.5) * hondo)
		var v: Vector3
		if p.has("dir"):
			v = ((p.dir as Vector3).normalized() + Vector3(_azar.randf_range(-1, 1), _azar.randf_range(-1, 1), _azar.randf_range(-1, 1)) * abre).normalized() * _azar.randf_range(vel.x, vel.y)
		else:
			v = af * _azar.randf_range(vel.x, vel.y) + Vector3(0, _azar.randf_range(sube.x, sube.y), 0)
		v = gi * v
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), q))
		cu.append(Color(v.x, v.y, v.z, _azar.randf()))
	return [tr, cu]


func _particulas(b: Node3D, k: Array[Dictionary], n: int, vida: float, delay: float, p: Dictionary, tex: Texture2D, celdas: Vector2, celda: float, sortea: float, color: Color, orden: int) -> void:
	var r := _reparte(b, n, p)
	var gi := b.global_transform
	var mat := _mat(S_PART, {"dibujo": tex, "celdas": celdas, "celda": celda, "sortea": sortea, "vida": vida, "retardo": p.get("retardo", 0.0), "arrastre": p.get("arrastre", 3.0), "gravedad": p.get("gravedad", 0.0),
		"crece": p.get("crece", Vector2.ONE), "aparece": p.get("aparece", Vector2(0.08, 0.35)), "larga": p.get("larga", 0.0), "gira": p.get("gira", 0.0), "ladeo": p.get("ladeo", 0.0), "remolino": p.get("remolino", 0.0),
		"centro": gi * (p.get("centro", Vector3(0, 0.5, 0)) as Vector3), "iman": p.get("iman", 0.0), "titila": p.get("titila", 0.0), "tapa": p.get("tapa", 0.8), "piso": b.global_position.y})
	var co: Array[Color] = []
	for i in n:
		co.append(color.lightened(_azar.randf_range(0.0, 0.18)))
	_muchas(b, k, _cuadro(), r[0], r[1], co, mat, vida + float(p.get("retardo", 0.0)), delay)
	(b.get_child(b.get_child_count() - 1) as GeometryInstance3D).sorting_offset = orden * 0.5


func _polvo(b: Node3D, k: Array[Dictionary], n: int, vida: float, delay: float, p: Dictionary) -> void:
	var tono: Color = p.get("tono", POLVO_C)
	tono.a = p.get("alfa", 0.92)
	var q := {"gira": 0.12, "aparece": Vector2(0.05, 0.20), "tapa": 0.94}
	q.merge(p, true)
	_particulas(b, k, _n(n), vida, delay, q, T_POLVO, Vector2(4, 1), 0.0, 4.0, tono, 3)


func _chispas(b: Node3D, k: Array[Dictionary], n: int, vida: float, delay: float, p: Dictionary) -> void:
	var q := {"larga": 2.6, "tam": Vector2(0.11, 0.20), "arrastre": 1.8, "aparece": Vector2(0.03, 0.45), "tapa": 0.55, "crece": Vector2(1.0, 0.45)}
	q.merge(p, true)
	_particulas(b, k, _n(n), vida, delay, q, T_BRILLOS, Vector2(4, 2), CHISPA, 0.0, p.get("color", ORO_CLARO), 6)


func _dibujos(b: Node3D, k: Array[Dictionary], cual: int, n: int, vida: float, delay: float, p: Dictionary) -> void:
	_particulas(b, k, n if n < 3 else _n(n), vida, delay, p, T_BRILLOS, Vector2(4, 2), cual, 0.0, p.get("color", Color.WHITE), 7)


func _luz(b: Node3D, k: Array[Dictionary], vida: float, delay: float, en: Vector3, fuerza: float, alcance: float) -> void:
	if calidad > 1:
		return
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.66, 0.40)
	l.omni_range = alcance
	l.light_energy = 0.0
	l.shadow_enabled = false
	b.add_child(l)
	l.position = en
	k.append({"node": l, "mat": null, "delay": delay, "dur": vida, "luz": fuerza * 0.34})


# ------------------------------------------------------------------ mallas (una sola vez para todas las mascotas)
static func forma(nombre: String) -> Mesh:
	if not _mallas.has(nombre):
		var n := FORMAS.instantiate()
		for q in n.find_children("*", "MeshInstance3D", true, false):
			_mallas[str(q.name)] = (q as MeshInstance3D).mesh
		n.free()
	return _mallas[nombre]


static func _cuadro() -> Mesh:
	if not _mallas.has("cuadro"):
		_mallas["cuadro"] = QuadMesh.new()                   # de 1 x 1, mirando a +Z
	return _mallas["cuadro"]


## f(u, v) -> [punto, normal, uv]
static func _rejilla(clave: String, a: int, n: int, f: Callable) -> Mesh:
	if _mallas.has(clave):
		return _mallas[clave]
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for i in a + 1:
		for j in n + 1:
			var q: Array = f.call(float(i) / a, float(j) / n)
			v.append(q[0])
			nn.append(q[1])
			uv.append(q[2])
	for i in a:
		for j in n:
			var o := i * (n + 1) + j
			ix.append_array([o, o + 1, o + n + 1, o + 1, o + n + 2, o + n + 1])
	var s := []
	s.resize(Mesh.ARRAY_MAX)
	s[Mesh.ARRAY_VERTEX] = v
	s[Mesh.ARRAY_NORMAL] = nn
	s[Mesh.ARRAY_TEX_UV] = uv
	s[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s)
	if clave != "":
		_mallas[clave] = m
	return m


static func _disco() -> Mesh:
	return _rejilla("disco", 1, 1, func(u: float, w: float) -> Array: return [Vector3(u * 2.0 - 1.0, 0, w * 2.0 - 1.0), Vector3.UP, Vector2(u, w)])


func _disco_relieve(c: Vector3, radio: float, gi: Basis, base: float) -> Mesh:
	var n := 14 if calidad < 2 else 9
	return _rejilla("", n, n, func(u: float, w: float) -> Array:
		var p := Vector3(u * 2.0 - 1.0, 0, w * 2.0 - 1.0)
		var q := c + gi * p * radio
		var y: float = ground_height.call(q.x, q.z)
		return [Vector3(p.x, clampf(y - base, -1.2, 1.2), p.z), Vector3.UP, Vector2(u, w)])


static func _cilindro() -> Mesh:
	return _rejilla("cilindro", 72, 4, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), w, cos(u * TAU)), Vector3(sin(u * TAU), 0, cos(u * TAU)), Vector2(u, w)])


static func _domo() -> Mesh:
	return _rejilla("domo", 28, 14, func(u: float, w: float) -> Array:
		var a := lerpf(-1.54, 1.54, u)
		var e := lerpf(-0.57, 1.40, w)
		var p := Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e))
		return [p, p, Vector2(a, e)])


## La medialuna del barrido: una hoja curva que cruza por delante del hocico. Tiene comba, así se ve igual de lado, de arriba o de frente.
static func _medialuna() -> Mesh:
	return _rejilla("medialuna", 30, 6, func(u: float, w: float) -> Array:
		var a := (u - 0.5) * 2.7
		var g := pow(sin(u * PI), 0.8)
		var c := (w - 0.62) * g
		var r := 1.0 - 0.34 * c * c * 4.0 * signf(0.0 - c) * 0.0 - 0.30 * maxf(-c, 0.0) - 0.10 * maxf(c, 0.0)
		return [Vector3(sin(a) * r, 0.62 * c + 0.10 * sin((u - 0.5) * 3.0), cos(a) * r), Vector3.UP, Vector2(u, w)])


static func _punta() -> Mesh:
	return _rejilla("punta", 12, 2, func(u: float, w: float) -> Array: return [Vector3(w - 0.5, 0, u), Vector3.UP, Vector2(u, w)])


# ------------------------------------------------------------------ el mareo
## La órbita no se apaga sola: su duración la decide el estado. Si follow se da, la sigue. No escribe estados ni altera movimiento.
func start_stun(origin: Vector3, facing: Vector3 = Vector3.BACK, follow: Node3D = null) -> bool:
	if not enabled or not is_inside_tree():
		return false
	var dir := _plana(facing)
	if not stun_active():
		_stun_root = Node3D.new()
		_stun_root.name = "BastionteFX_StunOrbit"
		add_child(_stun_root)
		_stun_root.top_level = true
		_stun_stars.clear()
		for i in 3:
			var s := MeshInstance3D.new()
			s.name = "StunStar%d" % (i + 1)
			s.mesh = forma("Estrella")
			_listo(s, _mat(S_PIEDRA, {"modo": 3, "oro": 0.0}), 3)
			_stun_root.add_child(s)
			_stun_stars.append(s)
			var h := MeshInstance3D.new()                    # el resplandor de cada una
			h.mesh = _cuadro()
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			m.billboard_keep_scale = true
			m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
			m.disable_fog = true
			m.albedo_texture = T_BRILLOS
			m.uv1_scale = Vector3(0.25, 0.5, 1.0)
			m.albedo_color = Color(1.0, 0.76, 0.30, 0.50)
			h.material_override = m
			h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			h.scale = Vector3.ONE * 2.6
			s.add_child(h)
		_stun_estela = _mat(S_ORBITA, {"radio": stun_orbit_radius})
		var e := MeshInstance3D.new()
		e.mesh = _rejilla("orbita", 48, 2, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), w - 0.5, cos(u * TAU)), Vector3.UP, Vector2(u, w)])
		_listo(e, _stun_estela, 2)
		e.position = stun_head_offset
		_stun_root.add_child(e)
		_stun_age = 0.0
	_stun_head_follow = null
	_stun_follow = follow if is_instance_valid(follow) else null
	if is_instance_valid(_stun_follow):
		_stun_local_anchor = _stun_follow.to_local(origin)
		_stun_local_dir = _stun_follow.global_transform.basis.inverse() * dir
	else:
		_stun_local_anchor = origin
		_stun_local_dir = dir
	update_stun_anchor(origin, dir)
	_animate_stun(0.0)
	set_process(true)
	return true


## Sigue el pivote real de la cabeza sin inclinar las estrellas cuando el cuello se balancea. height se mide desde ese pivote.
func start_stun_over_head(head: Node3D, facing: Vector3 = Vector3.BACK, height: float = 0.59) -> bool:
	if not is_instance_valid(head):
		return false
	var dir := _plana(facing)
	var origin := head.global_position + Vector3.UP * height - Basis(Vector3.UP, atan2(dir.x, dir.z)) * stun_head_offset * size_multiplier
	if not start_stun(origin, dir):
		return false
	_stun_head_follow = head
	_stun_head_height = height
	_stun_head_facing = dir
	return true


func stun_active() -> bool:
	return is_instance_valid(_stun_root) and not _stun_root.is_queued_for_deletion()


func update_stun_anchor(origin: Vector3, facing: Vector3 = Vector3.BACK) -> void:
	if not stun_active():
		return
	var dir := _plana(facing)
	_stun_root.global_transform = Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.z)).scaled(Vector3.ONE * size_multiplier), origin)


func stop_stun() -> void:
	if is_instance_valid(_stun_root):
		_stun_root.visible = false
		_stun_root.queue_free()
	_stun_root = null
	_stun_stars.clear()
	_stun_estela = null
	_stun_follow = null
	_stun_head_follow = null
	_stun_age = 0.0
	if _active.is_empty():
		set_process(false)


func _animate_stun(delta: float) -> void:
	if not stun_active():
		return
	if is_instance_valid(_stun_head_follow):
		var gi := Basis(Vector3.UP, atan2(_stun_head_facing.x, _stun_head_facing.z))
		update_stun_anchor(_stun_head_follow.global_position + Vector3.UP * _stun_head_height - gi * stun_head_offset * size_multiplier, _stun_head_facing)
	elif is_instance_valid(_stun_follow):
		update_stun_anchor(_stun_follow.to_global(_stun_local_anchor), _stun_follow.global_transform.basis * _stun_local_dir)
	_stun_age += delta
	var nace := smoothstep(0.0, 0.18, _stun_age)
	if _stun_estela != null:
		_stun_estela.set_shader_parameter("fase", fposmod(_stun_age * 3.8, TAU))
	for i in _stun_stars.size():
		if not is_instance_valid(_stun_stars[i]):
			continue
		var a := _stun_age * 3.8 + TAU * float(i) / 3.0
		var s := _stun_stars[i]
		s.position = stun_head_offset + Vector3(sin(a) * stun_orbit_radius, 0.035 * sin(a * 1.8), cos(a) * stun_orbit_radius * 0.64)
		s.rotation = Vector3(0.18 * sin(a), 0.9 * sin(a + 0.2), -a * 0.65)
		s.scale = Vector3.ONE * (0.150 + 0.014 * sin(_stun_age * 4.8 + float(i) * 2.0)) * nace
