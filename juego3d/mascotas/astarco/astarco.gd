extends Node3D
## Astarco, el gran ciervo; Saeta, la garza arquera que va de pie en el nido que él lleva en el lomo; y sus dos polluelos, Pin (el metiche) y Pon (el dormilón).
## Listos para usar: el modelo, la savia que les sube por las astas, los sonidos, los disparos y sus ratos libres.
##
##     var a := preload("res://juego3d/mascotas/astarco/astarco.gd").new()
##     add_child(a)
##     a.mira_a = jugador                    # él no le quita los ojos a su dueño...
##     a.enemigo = el_monstruo               # ...y ella, al enemigo
##     a.basico()                            # el ataque básico: una flecha. Sin espera; se puede llamar todo el rato mientras se recargan los demás
##     a.anima(&"abanico")                   # cualquiera de sus animaciones; los ataques apuntan y disparan solos
##     a.pega.connect(func(ataque, donde, a_quien, parte): ...)    # en ese instante llegó: el juego hace el daño
##
## Cada ataque que acierta hace subir un poco de savia dorada por las astas (savia, de 0 a 8). Con las astas llenas puede soltar «primavera», que la gasta toda.
## No decide nada del combate: ni daño, ni vida, ni a quién le pega. El frente es +Z y el ancla está en el suelo.
signal evento(clip: StringName, que: StringName)
signal termino(clip: StringName)
## Llegó un golpe: de qué ataque, dónde, a quién (el Node3D o Vector3 de «enemigo») y cuál es (flecha 0; abanico 0 1 2; lluvia 0 a 9, a todos los que estén cerca de ese
## punto; marca 0; raices 0 al que queda enredado y 1 a los que atraviesa; brinco 0; coz 0; embestida 0; vuelo 0 a 9, a los que estén cerca de ese punto;
## primavera 0 a los que atraviesa y 99 el estallido final, a todos los que estén cerca). Acá el juego hace el daño.
signal pega(ataque: StringName, donde: Vector3, a_quien: Variant, parte: int)
## Las astas quedaron llenas de savia: ya puede soltar «primavera».
signal savia_llena()

const MODELO := preload("Astarco.glb")
const PIEL := preload("../arquero/piel_arquero.gdshader")
const Eventos := preload("eventos.gd")
const Efectos := preload("efectos/astarco_vfx.gd")
const T_PELO := preload("../zarpamiel/pelo.png")
const TALLA := 1.10                                        # cuánto se agranda el modelo: la cruz de él le llega a los ojos al gato
const LLENA := 8
const SE_QUEDA: Array[StringName] = [&"ko"]                # termina y se queda así hasta que le pidan otra cosa
const RATOS := {&"vigilancia": 2.0, &"olfatear": 2.0, &"curiosidad": 1.5, &"comida": 1.6, &"acicala": 1.4, &"lame": 1.4, &"primer_vuelo": 1.2}      # lo que hacen solos mientras esperan, y qué tan seguido
const BASICO := &"flecha"                                  # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 9.0                                # a cuántos bloques conviene que esté el enemigo para usarlo
const FLECHAS: Array[StringName] = [&"flecha_1", &"flecha_2"]
const ATAQUES: Array[StringName] = [&"flecha_1", &"flecha_2", &"abanico", &"lluvia", &"marca", &"raices", &"brinco", &"coz", &"embestida_carga", &"embestida_corre", &"embestida_golpe", &"vuelo", &"primavera"]
const TRANQUILO := {&"idle": 1.0, &"caminar": 0.7, &"correr": 0.3, &"alegria": 0.3, &"afecto": 0.4, &"vigilancia": 0.2}
const APUNTA := {&"flecha_1": [0.05, 0.24, 0.44, 0.74], &"flecha_2": [0.05, 0.24, 0.44, 0.74], &"abanico": [0.10, 0.46, 0.90, 1.40], &"marca": [0.52, 0.76, 1.12, 1.56], &"raices": [0.22, 0.60, 1.52, 2.00],
		&"brinco": [0.20, 0.40, 0.60, 0.92], &"primavera": [0.52, 1.10, 2.28, 3.10]}      # cuándo corrige el cuerpo para que la flecha salga justo hacia el enemigo
const SIGUE := {&"flecha_1": 0.40, &"flecha_2": 0.40, &"abanico": 0.84, &"lluvia": 1.12, &"marca": 1.06, &"raices": 1.46, &"brinco": 0.56, &"coz": 0.46, &"embestida_carga": 9.0, &"embestida_corre": 9.0, &"embestida_golpe": 0.16, &"vuelo": 0.84, &"primavera": 2.22}      # hasta qué segundo lo sigue; si lo cortan antes, no sale
const ENCADENA := {&"flecha_1": 0.58, &"flecha_2": 0.58, &"abanico": 1.12, &"lluvia": 2.10, &"marca": 1.38, &"raices": 1.86, &"brinco": 1.08, &"coz": 0.96, &"embestida_carga": 99.0, &"embestida_corre": 99.0, &"embestida_golpe": 0.62, &"vuelo": 3.06, &"primavera": 3.00}    # desde qué segundo puede empezar otro ataque
const NO_PUEDE: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"dormir", &"despertar"]
const VEL_EMBESTIDA := 9.0                                 # bloques por segundo

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
var fx: Node3D
## A quién cuida (null = a nadie).
var mira_a: Node3D
## A quién le dispara: un Node3D o un Vector3 del mundo. null = hacia adelante.
var enemigo: Variant = null
## Hasta dónde le subió la savia por las astas, de 0 a 8. El juego la puede poner a mano (por ejemplo, al cargar la partida).
var savia := 0: set = poner_savia
## Que suba sola con cada ataque que acierta. Si es false, la sube el juego con sube_savia().
var se_carga := true
## Se da vuelta hacia el enemigo cuando ataca; «brinco» lo lleva hacia atrás y «embestida» hacia adelante. Si es false, lo mueve el juego.
var se_mueve := true
## Cuántos bloques retrocede en «brinco».
var retrocede := 3.0
## Los demás enemigos a mano (Node3D o Vector3): «abanico» y «vuelo» reparten sus flechas y plumas entre ellos.
var otros: Array = []
## Cuántos segundos queda marcado el que Saeta marcó: las flechas doblan en el aire para darle.
var dura_marca := 6.0
## Cuántos segundos quedan las enredaderas de «raices».
var dura_raices := 2.4
## Qué tan grande es el enemigo (1 = como un gato), para que la enredadera lo abrace bien.
var bulto := 1.0
## Hasta dónde llegan sus flechas si no hay enemigo.
var alcance := 9.0
## Que hagan cosas solos mientras esperan: les dan de comer a los polluelos, se peinan, olfatean...
var se_entretiene := true
## Al terminar una animación que no es de bucle, vuelve sola a la espera.
var vuelve := true
var con_sonido := true
var con_efectos := true
## Altura del suelo en (x, z), para que siga el terreno cuando se mueve solo. Opcional.
var ground_height := Callable(): set = _poner_suelo

var _mat := ShaderMaterial.new()
var _pieles := {}
var _modelo: Node3D
var _h := {}
var _puse := {}
var _base := {}
var _clip: StringName = &""
var _t := 0.0
var _sonidos := {}
var _bucle: AudioStreamPlayer3D
var _rato := 6.0
var _v := {"savia": 0.0, "savia_f": 0.0, "cuerda_luz": 0.25, "flor_luz": 0.0, "pupila": 0.70, "ojo_luz": 0.0, "erizo": 0.0, "golpe_f": 0.0, "flash_blanco": 0.0}
var _sale := Vector3.ZERO
var _cerca := Vector3.ZERO
var _corrio := 0.0
var _apunte := Quaternion.IDENTITY
var _agacha := 0.0
var _mirada := Vector2.ZERO
var _ojos := Vector2.ZERO
var _ojos_meta := Vector2.ZERO
var _tiron := 0.0
var _ella := Vector2.ZERO
var _ella_meta := Vector2.ZERO
var _ella_t := 0.0
var _chicos: Array[float] = [0.0, 0.0]
var _chicos_meta: Array[float] = [0.0, 0.0]
var _chicos_t := 0.0
var _marcado: Variant = null
var _marca_queda := 0.0
var _brilla := 0.0
var _otra := false                                          # cuál de las dos flechas toca


func _init() -> void:
	process_priority = 10                                  # después de la animación


func _ready() -> void:
	_modelo = MODELO.instantiate()
	add_child(_modelo)
	_modelo.scale = Vector3.ONE * TALLA
	anim = _modelo.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = _modelo.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	_mat.set_shader_parameter("pelo", T_PELO)
	for q in _modelo.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-2.4, -0.4, -2.6), Vector3(4.8, 5.2, 7.0))
		_pieles[str(q.name)] = q
	for c in Eventos.CLIPS:
		if anim.has_animation(c):
			anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR if Eventos.CLIPS[c].bucle else Animation.LOOP_NONE
	for i in esqueleto.get_bone_count():
		_h[esqueleto.get_bone_name(i)] = i
	fx = Efectos.new()
	fx.name = "AstarcoVFX"
	add_child(fx)
	fx.mago = self
	fx.ground_height = ground_height
	poner_calidad(calidad)
	anima(&"idle", 0.0)


func poner_calidad(n: int) -> void:
	calidad = n
	_mat.set_shader_parameter("calidad", n)
	if _pieles.has("PielBaja"):
		_pieles["Piel"].visible = n < 2
		_pieles["PielBaja"].visible = n >= 2
	if fx != null:
		fx.calidad = n


func _poner_suelo(f: Callable) -> void:
	ground_height = f
	if fx != null:
		fx.ground_height = f


# ------------------------------------------------------------------ la savia de las astas
func poner_savia(n: int) -> void:
	var antes := savia
	savia = clampi(n, 0, LLENA)
	if is_inside_tree() and savia > antes:
		if con_efectos: fx.sube(savia)
		suena(&"florece", 0.45, null, 0.86 + 0.055 * savia)
		if savia == LLENA:
			savia_llena.emit()
			evento.emit(_clip, &"savia_llena")
			if con_efectos: fx.efecto(&"se_llena")
			suena(&"se_llena", 0.7)


func sube_savia(n := 1) -> void: poner_savia(savia + n)
func primavera_lista() -> bool: return savia >= LLENA


# ------------------------------------------------------------------ animar
## El ataque básico: una flecha, sin espera. Si todavía está ocupado, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	anima(&"flecha", 0.08)
	return true


## Si puede empezar un ataque ahora mismo (no está en medio de otro, ni en el suelo).
func puede_atacar() -> bool:
	return not NO_PUEDE.has(_clip) and not (ATAQUES.has(_clip) and _t < float(ENCADENA[_clip]))


## Los nombres están en eventos.gd. Además: «flecha» alterna sus dos flechas y «embestida» encadena sola la carga, la carrera y el topetazo.
func anima(nombre: StringName, mezcla := 0.14) -> void:
	if nombre == &"flecha":
		_otra = not _otra
		nombre = FLECHAS[0 if _otra else 1]
	elif nombre == &"embestida": nombre = &"embestida_carga"
	if not anim.has_animation(nombre) or (anim.current_animation == nombre and Eventos.CLIPS[nombre].bucle):
		return
	var sigue_embistiendo := nombre in [&"embestida_corre", &"embestida_golpe"]
	if ATAQUES.has(_clip) and _t < float(SIGUE[_clip]) and not sigue_embistiendo:      # le cortaron el ataque antes de soltar: esa flecha no sale
		fx.corta()
		for q in get_children():
			if q.has_meta("corta"): q.queue_free()
	_clip = nombre
	_t = 0.0
	_sale = global_position
	if not sigue_embistiendo:
		_corrio = 0.0
		_cerca = _pies_del_enemigo()
	anim.play(nombre, mezcla)
	anim.seek(0.0)
	_rato = randf_range(6.0, 12.0)
	_callar()
	_sucede(-0.0001, 0.0)


func clip() -> StringName: return _clip


## Le pegaron ahí (en el mundo): se le enciende el pelo de ese lugar. La animación la pide el juego aparte (recibir_golpe) si corresponde.
func golpe_en(donde: Vector3) -> void:
	_mat.set_shader_parameter("golpe", donde)
	_v.golpe_f = 1.4
	_v.flash_blanco = 0.55


func _sucede(de: float, a: float) -> void:
	var d: Dictionary = Eventos.CLIPS.get(_clip, {})
	for e in d.get("sonidos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_sonido:
			if str(e[1]).ends_with("_loop"):
				_en_bucle(e[1], float(e[2]))
			else:
				suena(e[1], float(e[2]), null, float(e[3]) if e.size() > 3 else (randf_range(0.95, 1.06) if e[1] in [&"suelta", &"tensa_corta", &"casco_1", &"casco_2", &"pio_1", &"pio_2", &"pio_3"] else 1.0))
	for e in d.get("efectos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_efectos:
			fx.efecto(e[1])
	for e in d.get("eventos", []):
		if float(e[0]) > de and float(e[0]) <= a:
			match e[1]:
				&"golpe_recibido":
					if _v.golpe_f < 0.5: golpe_en(global_transform * Vector3(0, 1.25, 0.70))
				&"gasta_savia": poner_savia(0)
				&"caida":
					if _clip == &"ko": poner_savia(0)
			evento.emit(_clip, e[1])


func _process(dt: float) -> void:
	var dura: float = Eventos.CLIPS[_clip].dura
	var antes := _t
	if anim.is_playing() and anim.current_animation == _clip:
		var p := anim.current_animation_position
		if p < antes - 0.001 and Eventos.CLIPS[_clip].bucle:
			_sucede(antes, dura)
			_sucede(-0.0001, p)
		elif p > antes:
			_sucede(antes, p)
		_t = p
	elif antes < dura:                                     # terminó
		_sucede(antes, dura + 1.0)
		_t = dura
		termino.emit(_clip)
		if _clip == &"embestida_carga" and _t >= dura: anima(&"embestida_corre", 0.06)
		elif vuelve and _t >= dura and not Eventos.CLIPS[_clip].bucle and not SE_QUEDA.has(_clip):
			anima(&"idle", 0.20)
	if _clip == &"embestida_corre": _corrio += dt
	if ATAQUES.has(_clip): _viaja(dt)
	if _clip == &"idle" and se_entretiene:
		_rato -= dt
		if _rato <= 0.0: anima(_un_rato(), 0.25)
	_marca_queda -= dt
	_pintar(dt)
	_mirar(dt)
	_apuntar(dt)


func _un_rato() -> StringName:
	var total := 0.0
	for q in RATOS: total += RATOS[q]
	var x := randf() * total
	for q in RATOS:
		x -= RATOS[q]
		if x <= 0.0: return q
	return &"vigilancia"


# ------------------------------------------------------------------ hacia el enemigo
func _pies_del_enemigo() -> Vector3:
	if enemigo is Vector3: return enemigo
	if is_instance_valid(enemigo) and enemigo is Node3D: return (enemigo as Node3D).global_position
	return global_position + global_basis.z.normalized() * alcance


func _camina_a(p: Vector3) -> void:
	p.y = ground_height.call(p.x, p.z) if ground_height.is_valid() else _sale.y
	global_position = p


func _viaja(dt: float) -> void:
	if _vale(enemigo) and _t <= float(SIGUE[_clip]) and _clip != &"embestida_corre": _cerca = _pies_del_enemigo()
	var d := (_cerca - global_position) * Vector3(1, 0, 1)
	var es := global_basis.get_scale().x
	if se_mueve and d.length() > 0.1 and _t < float(SIGUE[_clip]) + (0.2 if _clip != &"embestida_golpe" else 0.0) and _clip != &"embestida_corre":
		var hacia := atan2(d.x, d.z) + (PI if _clip == &"coz" else 0.0)      # la coz es para el que tiene atrás: le da la espalda
		rotation.y = lerp_angle(rotation.y, hacia, 1.0 - exp((-13.0 if _clip != &"coz" else -20.0) * dt))
	match _clip:
		&"brinco":
			if not se_mueve: return
			var f := (_cerca - _sale) * Vector3(1, 0, 1)
			f = f.normalized() if f.length() > 0.05 else global_basis.z.normalized()
			var u := clampf((_t - 0.195) / 0.71, 0.0, 1.0)
			_camina_a(_sale - f * retrocede * (u * 0.55 + 0.45 * smoothstep(0.0, 1.0, u)))
		&"embestida_corre":                                    # corre derecho hasta tenerlo en las astas
			var f := global_basis.z.normalized()
			if se_mueve: _camina_a(global_position + f * VEL_EMBESTIDA * dt * smoothstep(0.0, 0.10, _corrio + 0.03))
			if (d.dot(f) < 2.20 * es and _corrio > 0.05) or _corrio > 1.6: anima(&"embestida_golpe", 0.04)
		&"embestida_golpe":
			if se_mueve and _t < 0.42: _camina_a(global_position + global_basis.z.normalized() * VEL_EMBESTIDA * 0.42 * dt * (1.0 - smoothstep(0.02, 0.42, _t)))


## Si ese enemigo es el que Saeta marcó y la marca todavía le dura.
func esta_marcado(q: Variant) -> bool:
	return _marca_queda > 0.0 and _vale(q) and _vale(_marcado) and typeof(q) == typeof(_marcado) and q == _marcado


func avisa(ataque: StringName, donde: Vector3, a_quien: Variant, parte := 0) -> void:
	if ataque == &"marca":
		_marcado = a_quien if _vale(a_quien) else null
		_marca_queda = dura_marca
	pega.emit(ataque, donde, a_quien if _vale(a_quien) else null, parte)
	if se_carga and ataque != &"primavera" and parte == 0: sube_savia()


## Dónde está un hueso, en el mundo.
func hueso(n: String, mas := Vector3.ZERO) -> Vector3:
	return esqueleto.global_transform * (esqueleto.get_bone_global_pose(_h[n]) * mas)


## Hacia dónde apunta la flecha que está en la cuerda, en el mundo.
func punteria() -> Vector3:
	return ((esqueleto.global_basis * esqueleto.get_bone_global_pose(_h["Flecha"]).basis) * Vector3.BACK).normalized()


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 0) + global_basis.z.normalized() * alcance


static func _pul(t: float, a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


# ------------------------------------------------------------------ lo que se enciende
func _pintar(dt: float) -> void:
	var t := _t
	var reloj := Time.get_ticks_msec() * 0.001
	var llena := savia >= LLENA
	var lat := 0.5 + 0.5 * sin(reloj * 2.6)
	var sa := 1.10 * float(savia) / LLENA                       # la luz llega hasta donde llegó la savia
	var sf := ((1.05 + 0.40 * lat) if llena else (0.68 + 0.12 * lat)) if savia > 0 else 0.0
	var cu := 0.55 + 0.25 * lat if llena else 0.22 + 0.06 * lat
	var fl := (0.55 + 0.30 * lat) if llena else 0.0
	var pu := 0.70 + 0.03 * sin(reloj * 0.9)
	var oj := 0.0
	var rapido := 6.0
	match _clip:
		&"flecha_1", &"flecha_2":
			sf = maxf(sf, 0.7 * _pul(t, 0.08, 0.24, 0.40, 0.60)); cu = 1.3 * _pul(t, 0.12, 0.32, 0.41, 0.70) + 0.25; pu = 0.48; rapido = 26.0
		&"abanico":
			sf = maxf(sf, 1.1 * _pul(t, 0.20, 0.60, 0.86, 1.20)); cu = 1.6 * _pul(t, 0.25, 0.68, 0.86, 1.20) + 0.25; pu = 0.44; oj = 0.4 * _pul(t, 0.3, 0.6, 0.9, 1.2); rapido = 24.0
		&"lluvia":
			sf = maxf(sf, 1.2 * _pul(t, 0.50, 0.95, 1.14, 1.50)); cu = 1.6 * _pul(t, 0.55, 0.95, 1.14, 1.50) + 0.25; pu = 0.62; rapido = 24.0
		&"marca":
			sf = maxf(sf, 0.9 * _pul(t, 0.55, 0.85, 1.08, 1.40)); cu = 1.3 * _pul(t, 0.60, 0.90, 1.08, 1.40) + 0.25; pu = 0.50; rapido = 24.0
		&"raices":
			var k := _pul(t, 0.40, 1.20, 1.47, 1.90)
			sf = maxf(sf, 1.5 * k); cu = 1.8 * k + 0.25; pu = 0.40; oj = 0.7 * k; rapido = 22.0
		&"brinco":
			sf = maxf(sf, 0.95 * _pul(t, 0.24, 0.46, 0.58, 0.85)); cu = 1.4 * _pul(t, 0.26, 0.46, 0.58, 0.85) + 0.25; pu = 0.46; rapido = 26.0
		&"coz": pu = 0.44; rapido = 20.0
		&"embestida_carga", &"embestida_corre", &"embestida_golpe":
			var k := smoothstep(0.1, 0.5, t) if _clip == &"embestida_carga" else (1.0 if _clip == &"embestida_corre" else 1.0 - smoothstep(0.25, 0.7, t))
			sa = maxf(sa, 1.10 * k); sf = maxf(sf, 1.3 * k); pu = 0.36; oj = 0.8 * k; rapido = 18.0
		&"vuelo": pu = 0.80
		&"primavera":
			var k := _pul(t, 0.35, 1.65, 2.24, 2.7)
			sa = maxf(sa, 1.15 * smoothstep(0.3, 1.5, t)); sf = 0.4 + 1.5 * k; cu = 0.5 + 1.8 * k; fl = 1.3 * k; pu = lerpf(0.60, 0.34, k); oj = 1.0 * k; rapido = 16.0
			if t > 2.26:
				sa = 1.15
				sf = 1.2 * (1.0 - smoothstep(2.26, 3.2, t))
		&"enojo": pu = 0.36; oj = 0.25 * _pul(t, 0.6, 0.9, 1.4, 1.8)
		&"sorpresa": pu = 0.42
		&"recibir_golpe": pu = 0.45
		&"miedo": pu = 0.40 + 0.03 * sin(t * 50.0)
		&"afecto", &"curiosidad", &"tristeza", &"comida", &"lame", &"primer_vuelo": pu = 0.96
		&"alegria", &"victoria", &"reverencia": pu = 0.85
		&"aturdido": pu = 0.50 + 0.2 * sin(t * 7.0)
	for q in [["savia", sa], ["savia_f", sf], ["cuerda_luz", cu], ["flor_luz", fl], ["pupila", pu], ["ojo_luz", oj]]:
		_v[q[0]] = lerpf(_v[q[0]], q[1], 1.0 - exp(-dt * (rapido if q[0] != "pupila" else maxf(rapido, 14.0))))
	_v.erizo = lerpf(_v.erizo, 0.9 * _pul(t, 0.05, 0.12, 0.8, 1.2) if _clip in [&"sorpresa", &"miedo", &"enojo"] else 0.0, 1.0 - exp(-dt * 14.0))
	_v.golpe_f = maxf(0.0, _v.golpe_f - dt * 3.0)
	_v.flash_blanco = maxf(0.0, _v.flash_blanco - dt * 4.0)
	for q in _v: _mat.set_shader_parameter(q, _v[q])
	if llena and con_efectos and calidad < 3 and _clip != &"primavera":
		_brilla -= dt
		if _brilla <= 0.0:
			_brilla = randf_range(0.30, 0.6)
			fx.efecto(&"chispita")


# ------------------------------------------------------------------ él mira a su dueño; ella, al enemigo; los polluelos, a cualquier cosa
## La rotación que dejó la animación en ese hueso. Si la animación ya terminó y nadie volvió a escribir la pose, la guardada: si no, se acumula.
func _de_la_animacion(n: String) -> Quaternion:
	var ahora := esqueleto.get_bone_pose_rotation(_h[n])
	if not (_puse.has(n) and ahora.is_equal_approx(_puse[n])):
		_base[n] = ahora
	return _base[n]


func _pone(n: String, q: Quaternion) -> void:
	esqueleto.set_bone_pose_rotation(_h[n], q)
	_puse[n] = q


func _vale(q: Variant) -> bool: return q is Vector3 or (is_instance_valid(q) and q is Node3D)      # en ese orden: preguntarle qué es a algo ya borrado da error


func _angulos(hasta: Vector3, desde := Vector3(0, 1.75, 0.75)) -> Vector2:
	var d := global_basis.inverse() * (hasta - global_transform * desde)
	return Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))


func _mirar(dt: float) -> void:
	var cuida := is_instance_valid(mira_a)
	var pelea := _vale(enemigo)
	var calma: float = TRANQUILO.get(_clip, 0.0)
	var meta := Vector2.ZERO
	var ojos := Vector2.ZERO
	if calma > 0.0 and (pelea or cuida):
		var a := _angulos(mira_a.global_position + Vector3.UP * 0.9 if cuida else punto(enemigo))
		if absf(a.x) < 2.3:
			meta = Vector2(clampf(a.x, -1.05, 1.05), clampf(a.y, -0.50, 0.35)) * calma
			ojos = Vector2(clampf(a.x - meta.x * 0.90, -0.30, 0.30), clampf(a.y - meta.y * 0.85, -0.18, 0.18)) * calma
	_mirada = _mirada.lerp(meta, 1.0 - exp(-dt * 3.2))
	_tiron -= dt
	if _tiron <= 0.0:
		_tiron = randf_range(0.5, 1.6)
		_ojos_meta = ojos + Vector2(randf_range(-0.04, 0.04), randf_range(-0.02, 0.02)) * calma
	_ojos = _ojos.lerp(_ojos_meta if calma > 0.0 else Vector2.ZERO, 1.0 - exp(-dt * 24.0))
	if _mirada.length() > 0.002:
		for q in [["Cuello_1", Vector2(0.14, 0.10)], ["Cuello_2", Vector2(0.20, 0.15)], ["Cuello_3", Vector2(0.24, 0.25)], ["Cabeza", Vector2(0.36, 0.45)]]:
			var a: Vector2 = _mirada * (q[1] as Vector2)
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.UP, a.x) * Quaternion(Vector3.RIGHT, -a.y)).normalized())
	if _ojos.length() > 0.004:
		for l in ["R", "L"]:
			_pone("Ojo_" + l, (Quaternion(Vector3.UP, _ojos.x) * Quaternion(Vector3.RIGHT, -_ojos.y) * _de_la_animacion("Ojo_" + l)).normalized())
	# ella: al enemigo si lo hay, a tirones, como todos los pájaros
	_ella_t -= dt
	if calma > 0.3 and pelea:
		if _ella_t <= 0.0:
			_ella_t = randf_range(0.5, 1.5)
			var a := _angulos(punto(enemigo), Vector3(0, 2.6, 0.1))
			_ella_meta = Vector2(clampf(a.x, -1.7, 1.7), clampf(a.y, -0.7, 0.4)) * calma
	else: _ella_meta = Vector2.ZERO
	_ella = _ella.lerp(_ella_meta, 1.0 - exp(-dt * 18.0))
	if _ella.length() > 0.004:
		_pone("G_Cuello_3", (_de_la_animacion("G_Cuello_3") * Quaternion(Vector3.UP, _ella.x * 0.35)).normalized())
		_pone("G_Cabeza", (_de_la_animacion("G_Cabeza") * Quaternion(Vector3.UP, _ella.x * 0.65) * Quaternion(Vector3.RIGHT, -_ella.y)).normalized())
	# los polluelos: miran a su dueño, o a lo que sea, cada uno por su cuenta
	_chicos_t -= dt
	if calma > 0.5 and _chicos_t <= 0.0:
		_chicos_t = randf_range(0.6, 1.8)
		var a := _angulos(mira_a.global_position + Vector3.UP * 0.6, Vector3(0.1, 1.4, 0.0)).x if cuida else 0.6
		_chicos_meta[randi() % 2] = clampf(wrapf(a - 0.9, -PI, PI), -1.0, 1.0) if randf() < 0.65 else randf_range(-0.7, 0.7)
	for k in 2:
		_chicos[k] = lerpf(_chicos[k], _chicos_meta[k] * calma, 1.0 - exp(-dt * 13.0))
		if absf(_chicos[k]) > 0.01:
			var n := "Pollo_%d_C" % (k + 1)
			_pone(n, (Quaternion(Vector3.UP, _chicos[k]) * _de_la_animacion(n)).normalized())


## Lo último antes de soltar: el pecho de Saeta corrige lo que falte para que la flecha salga justo hacia el blanco, y él agacha la cabeza para que le pase por encima.
func _apuntar(dt: float) -> void:
	var w := 0.0
	var meta := Quaternion.IDENTITY
	var baja := 0.0
	if APUNTA.has(_clip) and _vale(enemigo):
		var q: Array = APUNTA[_clip]
		w = _pul(_t, q[0], q[1], q[2], q[3])
		if w > 0.0:
			_de_la_animacion("G_Pecho")
			esqueleto.set_bone_pose_rotation(_h["G_Pecho"], _base["G_Pecho"])
			var va := punteria()
			var ir := (punto(enemigo) - hueso("Flecha")).normalized()
			var ang := va.angle_to(ir)
			if ang > 0.001 and ang < 3.0: meta = Quaternion(va.cross(ir).normalized(), minf(ang, 0.95) * w)
			baja = maxf(0.0, -asin(clampf(ir.y, -1.0, 1.0))) * w
	_apunte = _apunte.slerp(meta, 1.0 - exp(-dt * 34.0))
	_agacha = lerpf(_agacha, baja, 1.0 - exp(-dt * (22.0 if baja > _agacha else (2.2 if ATAQUES.has(_clip) else 5.0))))      # baja rápido y sube despacio: si ella tira seguido, se queda agachado
	if _apunte.get_angle() > 0.002 and _apunte.get_angle() < TAU - 0.002:
		var madre := (esqueleto.global_basis * esqueleto.get_bone_global_pose(esqueleto.get_bone_parent(_h["G_Pecho"])).basis).orthonormalized().get_rotation_quaternion()
		_pone("G_Pecho", (madre.inverse() * _apunte * madre * _de_la_animacion("G_Pecho")).normalized())
	if _agacha > 0.01:
		for q in [["Cuello_1", 0.85], ["Cuello_2", 0.80], ["Cuello_3", 0.35], ["Cabeza", -0.45]]:
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.RIGHT, _agacha * float(q[1]))).normalized())


# ------------------------------------------------------------------ los sonidos
func _sonido(nombre: StringName) -> AudioStream:
	if not _sonidos.has(nombre):
		var base: String = (get_script() as Script).resource_path.get_base_dir() + "/sonidos/" + String(nombre)
		_sonidos[nombre] = null
		for ext in [".ogg", ".wav"]:
			if ResourceLoader.exists(base + ext):
				_sonidos[nombre] = load(base + ext)
				break
	return _sonidos[nombre]


func suena(nombre: StringName, volumen := 0.7, donde: Variant = null, tono := 1.0) -> void:
	var s := _sonido(nombre)
	if s == null or not is_inside_tree() or not con_sonido:
		return
	var p := AudioStreamPlayer3D.new()
	p.bus = &"Efectos"
	p.stream = s
	p.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	p.pitch_scale = tono
	p.unit_size = 2.0
	p.max_distance = 24.0
	p.finished.connect(p.queue_free)
	if nombre in [&"tensa", &"tensa_corta", &"tensa_larga", &"carga"]: p.set_meta("corta", true)
	if donde is Vector3:
		p.top_level = true
	add_child(p)
	if donde is Vector3:
		p.global_position = donde
	p.play()


func _en_bucle(nombre: StringName, volumen: float) -> void:
	if is_instance_valid(_bucle) and _bucle.get_meta("cual", &"") == nombre:
		return                                               # ya está sonando: una vuelta más de la misma animación
	_callar()
	var s := _sonido(nombre)
	if s == null:
		return
	s = s.duplicate()
	if s is AudioStreamOggVorbis:
		s.loop = true
	_bucle = AudioStreamPlayer3D.new()
	_bucle.bus = &"Efectos"
	_bucle.stream = s
	_bucle.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	_bucle.unit_size = 2.0
	_bucle.max_distance = 12.0
	_bucle.set_meta("cual", nombre)
	add_child(_bucle)
	_bucle.play()


func _callar() -> void:
	if is_instance_valid(_bucle):
		_bucle.queue_free()
	_bucle = null
