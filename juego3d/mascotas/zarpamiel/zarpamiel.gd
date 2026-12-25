extends Node3D
## Zarpamiel, el tejón de la miel, listo para usar: el modelo, su franja que se llena de miel, su cobra, sus sonidos y sus golpes, todo a tiempo con cada animación.
##
##     var z := preload("res://juego3d/mascotas/zarpamiel/zarpamiel.gd").new()
##     add_child(z)
##     z.mira_a = jugador                    # Bufanda, la cobra, no le quita la vista a su dueño...
##     z.enemigo = el_monstruo               # ...y él, al enemigo
##     z.basico()                            # el ataque básico: un arañazo, una mano y después la otra. Sin espera; se puede llamar todo el rato
##     z.anima(&"salto_zarpa")               # cualquiera de sus 33 animaciones; los ataques lo llevan hasta el enemigo solos
##     z.pega.connect(func(ataque, donde, a_quien, parte): ...)    # en ese instante el juego hace el daño
##
## La franja del lomo es su jarro de rabia (furia, de 0 a 1): la llenan los golpes que recibe y los que da. Llena del todo, hierve, y puede soltar «furia»,
## que la gasta. No decide nada del combate: ni daño, ni vida, ni a quién le pega. El frente es +Z y el ancla está en el suelo.
signal evento(clip: StringName, que: StringName)
signal termino(clip: StringName)
## Un golpe suyo llegó: qué ataque, dónde, a quién (el Node3D o Vector3 de «enemigo») y qué parte es (zarpazos 0 1 2; salto_zarpa 0 a 4 mientras lo muele y 9 la
## patada; aranazo 0; molinete 0 1 2, a todos alrededor; excavada 0, sale por abajo; furia 0 a 9 las zarpas y 99 el remate, a todos). Acá el juego hace el daño.
signal pega(ataque: StringName, donde: Vector3, a_quien: Variant, parte: int)
## La franja acaba de llenarse.
signal furia_llena()

const MODELO := preload("Zarpamiel.glb")
const PIEL := preload("piel_zarpamiel.gdshader")
const Eventos := preload("eventos.gd")
const Efectos := preload("efectos/zarpamiel_vfx.gd")
const T_PELO := preload("pelo.png")
const SE_QUEDA: Array[StringName] = [&"ko"]                # termina y se queda así hasta que le pidan otra cosa
const RATOS: Array[StringName] = [&"vigilancia", &"olfatear", &"curiosidad", &"miel"]
const BASICO := &"aranazo"                                # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 1.6                                # a cuántos bloques conviene que esté el enemigo para usarlo (él da el paso que falta)
const ATAQUES: Array[StringName] = [&"aranazo_1", &"aranazo_2", &"zarpazos", &"salto_zarpa", &"molinete", &"excavada", &"furia"]
const TRANQUILO := {&"idle": 1.0, &"caminar": 0.7, &"alegria": 0.4, &"afecto": 0.5, &"tristeza": 0.2, &"provoca": 0.8}
const ENCADENA := {&"aranazo_1": 0.42, &"aranazo_2": 0.42, &"zarpazos": 1.05, &"salto_zarpa": 2.15, &"molinete": 1.30, &"excavada": 2.05, &"furia": 3.35}      # desde qué segundo puede empezar otro ataque
const NO_PUEDE: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"dormir", &"despertar", &"siesta"]
const SIGUE := {&"aranazo_1": 0.22, &"aranazo_2": 0.22, &"zarpazos": 0.40, &"molinete": 0.90, &"salto_zarpa": 1.42, &"excavada": 1.22, &"furia": 2.60}      # hasta qué segundo persigue al enemigo: después del último golpe, que salga volando solo
const LLEGA_CERCA := 1.22                                   # lo mismo para el arañazo, que va en cuatro patas y con la cabeza adelante
const LLEGA := 1.0                                          # a cuánto del enemigo se planta para pegarle, por cada unidad de su tamaño

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
var fx: Node3D
## A quién cuida (null = a nadie).
var mira_a: Node3D
## A quién le pelea: un Node3D o un Vector3 del mundo. null = hacia adelante.
var enemigo: Variant = null
## Cuánta rabia junta la franja, de 0 a 1. El juego la puede poner a mano (por ejemplo, al cargar la partida).
var furia := 0.0: set = poner_furia
## Que se vaya enojando solo con los golpes que recibe y los que da. Si es false, la sube el juego con enfurece().
var se_enfurece := true
## Cuánta rabia se le pasa por segundo cuando no está peleando.
var se_calma := 0.0
## Los ataques lo mueven: salta hasta el enemigo, cava hasta él, se le acerca. Si es false, lo mueve el juego.
var se_mueve := true
## Hasta cuántos bloques alcanza saltando o cavando.
var alcance := 7.0
## Que haga cosas solo mientras espera: vigila, olfatea, se come la miel.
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
var _f := 0.0                                               # la rabia que se ve: sigue a «furia» con un poco de vuelo
var _v := {"hierve": 0.0, "erizo": 0.0, "garra_luz": 0.0, "pupila": 0.62, "ojo_luz": 0.0, "tierra": 0.0, "untado": 0.0, "golpe_f": 0.0, "flash_blanco": 0.0}
var _erizo_golpe := 0.0
var _hervor := 0.0
var _sale := Vector3.ZERO                                   # de dónde partió el ataque
var _cerca := Vector3.ZERO                                  # dónde está el enemigo, aunque ya no exista
var _mirada := Vector2.ZERO
var _ojos := Vector2.ZERO
var _ojos_meta := Vector2.ZERO
var _tiron := 0.0
var _cobra := Vector2.ZERO
var _luz: OmniLight3D
var _lado := 0


func _init() -> void:
	process_priority = 10                                  # después de la animación


func _ready() -> void:
	_modelo = MODELO.instantiate()
	add_child(_modelo)
	anim = _modelo.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = _modelo.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	_mat.set_shader_parameter("pelo", T_PELO)
	for q in _modelo.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-1.4, -1.6, -1.6), Vector3(2.8, 4.2, 3.4))
		_pieles[str(q.name)] = q
	for c in Eventos.CLIPS:
		if anim.has_animation(c):
			anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR if Eventos.CLIPS[c].bucle else Animation.LOOP_NONE
	for i in esqueleto.get_bone_count():
		_h[esqueleto.get_bone_name(i)] = i
	fx = Efectos.new()
	fx.name = "ZarpamielVFX"
	add_child(fx)
	fx.mago = self
	fx.ground_height = ground_height
	_luz = OmniLight3D.new()                                # la miel hirviendo alumbra
	_luz.light_color = Color(1.0, 0.58, 0.16)
	_luz.omni_range = 2.8
	_luz.light_energy = 0.0
	_luz.shadow_enabled = false
	add_child(_luz)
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


# ------------------------------------------------------------------ la rabia
func poner_furia(n: float) -> void:
	var antes := furia
	furia = clampf(n, 0.0, 1.0)
	if antes < 1.0 and furia >= 1.0 and is_inside_tree():
		furia_llena.emit()
		evento.emit(_clip, &"furia_llena")
		if con_efectos: fx.efecto(&"se_llena")
		suena(&"se_llena", 0.7)


func enfurece(n := 0.15) -> void: poner_furia(furia + n)
func furia_lista() -> bool: return furia >= 1.0


# ------------------------------------------------------------------ animar
## El ataque básico: un arañazo, una mano y después la otra. Si todavía está ocupado, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	_lado = 1 - _lado
	anima([&"aranazo_1", &"aranazo_2"][_lado], 0.06)
	return true


## Si puede empezar un ataque ahora mismo (no está en medio de otro, ni en el suelo).
func puede_atacar() -> bool:
	return not NO_PUEDE.has(_clip) and not (ENCADENA.has(_clip) and _t < float(ENCADENA[_clip]))


func anima(nombre: StringName, mezcla := 0.14) -> void:
	if not anim.has_animation(nombre) or (anim.current_animation == nombre and Eventos.CLIPS[nombre].bucle):
		return
	if ATAQUES.has(_clip) and _t < float(Eventos.CLIPS[_clip].dura) - 0.4:      # le cortaron el ataque: lo que faltaba no llega
		fx.corta()
		_modelo.visible = true
		for q in get_children():
			if q.has_meta("corta"): q.queue_free()
	_clip = nombre
	_t = 0.0
	_sale = global_position
	_cerca = _pies_del_enemigo()
	anim.play(nombre, mezcla)
	if anim.current_animation_position > 0.0:
		anim.seek(0.0)
	_rato = randf_range(5.0, 11.0)
	_callar()
	_sucede(-0.0001, 0.0)


func clip() -> StringName: return _clip


## Le pegaron ahí (en el mundo): se le enciende el pelo de ese lugar y se eriza. La animación la pide el juego aparte (recibir_golpe) si corresponde.
func golpe_en(donde: Vector3) -> void:
	_mat.set_shader_parameter("golpe", donde)
	_v.golpe_f = 1.4
	_v.flash_blanco = 0.55
	_erizo_golpe = 1.0
	if se_enfurece: enfurece(0.20)


func _sucede(de: float, a: float) -> void:
	var d: Dictionary = Eventos.CLIPS.get(_clip, {})
	for e in d.get("sonidos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_sonido:
			if str(e[1]).ends_with("_loop"):
				_en_bucle(e[1], float(e[2]))
			else:
				suena(e[1], float(e[2]), null, randf_range(0.95, 1.14) if _clip in [&"aranazo_1", &"aranazo_2"] else 1.0)
	for e in d.get("efectos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_efectos:
			fx.efecto(e[1])
	for e in d.get("eventos", []):
		if float(e[0]) > de and float(e[0]) <= a:
			match e[1]:
				&"golpe_recibido":
					if _v.golpe_f < 0.5: golpe_en(global_transform * Vector3(0, 0.62, 0.72))
				&"llama":
					if se_enfurece: enfurece(0.30)
				&"gasta_furia": poner_furia(0.0)
				&"caida":
					if _clip == &"ko": poner_furia(0.0)
				&"bajo_tierra":
					_modelo.visible = false
					_v.tierra = 0.72
				&"sale": _modelo.visible = true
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
		if vuelve and _t >= dura and not Eventos.CLIPS[_clip].bucle and not SE_QUEDA.has(_clip):
			anima(&"idle", 0.20)
	if se_mueve and ATAQUES.has(_clip): _viaja(dt)
	if _clip == &"idle" and se_entretiene:
		_rato -= dt
		if _rato <= 0.0:
			anima(RATOS[randi() % RATOS.size()], 0.25)
	if se_calma > 0.0 and furia > 0.0 and furia < 1.0 and not ATAQUES.has(_clip): furia = maxf(0.0, furia - se_calma * dt)
	_pintar(dt)
	_mirar(dt)


# ------------------------------------------------------------------ ir hasta el enemigo
func _pies_del_enemigo() -> Vector3:
	if enemigo is Vector3: return enemigo
	if is_instance_valid(enemigo) and enemigo is Node3D: return (enemigo as Node3D).global_position
	return global_position + global_basis.z.normalized() * 1.6


func _viaja(dt: float) -> void:
	if _vale(enemigo) and _t <= float(SIGUE[_clip]): _cerca = _pies_del_enemigo()
	var es := global_basis.get_scale().x
	var d := (_cerca - _sale) * Vector3(1, 0, 1)
	var lejos := d.length() if _clip != &"molinete" or _vale(enemigo) else 0.0      # sin enemigo, gira en su lugar
	var f := d.normalized() if lejos > 0.05 else global_basis.z.normalized()
	var p := global_position
	var hacia := f
	match _clip:
		&"aranazo_1", &"aranazo_2":                            # el paso que falta
			p = _sale + f * clampf(lejos - LLEGA_CERCA * es, 0.0, 1.2) * smoothstep(0.03, 0.20, _t)
		&"zarpazos":                                          # un paso largo, nada más
			var u := smoothstep(0.10, 0.22, _t)
			p = _sale + f * clampf(lejos - LLEGA * es, 0.0, 1.8) * u
		&"molinete":
			p = _sale + f * clampf(lejos - 0.8 * es, 0.0, 1.4) * smoothstep(0.24, 0.90, _t)
		&"salto_zarpa":
			var junto := _sale + f * clampf(lejos - 0.62 * es, 0.0, alcance)
			var u := clampf((_t - 0.32) / 0.32, 0.0, 1.0)
			p = _sale.lerp(junto, u)
			if _t > 1.44: p = junto - f * 1.55 * es * clampf((_t - 1.46) / 0.47, 0.0, 1.0)
		&"excavada":
			var u := smoothstep(0.56, 1.22, _t)
			p = _sale + f * clampf(lejos - 0.30 * es, 0.0, alcance) * u
			if _t > 1.30: p -= f * 0.95 * es * smoothstep(1.34, 1.92, _t)
		&"furia":
			p = _sale + f * clampf(lejos - LLEGA * es, 0.0, alcance) * smoothstep(1.26, 1.42, _t)
	if ground_height.is_valid(): p.y = ground_height.call(p.x, p.z)
	else: p.y = lerpf(_sale.y, _cerca.y if _vale(enemigo) and not (enemigo is Vector3) else _sale.y, clampf((Vector3(p.x, 0, p.z) - Vector3(_sale.x, 0, _sale.z)).length() / maxf(lejos, 0.1), 0.0, 1.0))
	global_position = p
	if _t < 1.5: rotation.y = lerp_angle(rotation.y, atan2(hacia.x, hacia.z), 1.0 - exp(-16.0 * dt))


func avisa(ataque: StringName, donde: Vector3, a_quien: Variant, parte := 0) -> void:
	pega.emit(ataque, donde, a_quien if _vale(a_quien) else null, parte)
	if se_enfurece and ataque != &"furia": enfurece(0.035)


## Dónde está un hueso, en el mundo.
func hueso(n: String, mas := Vector3.ZERO) -> Vector3:
	return esqueleto.global_transform * (esqueleto.get_bone_global_pose(_h[n]) * mas)


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 1.3)


static func _pul(t: float, a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


# ------------------------------------------------------------------ lo que se enciende
func _pintar(dt: float) -> void:
	var t := _t
	var reloj := Time.get_ticks_msec() * 0.001
	var llena := furia >= 1.0
	var hi := 1.0 if llena else 0.0
	var er := 0.55 * hi
	var ga := 0.35 * hi
	var pu := 0.62 + 0.03 * sin(reloj * 0.9)
	var oj := 0.40 * hi
	var un := 0.0
	var rabia := 0.55 + 0.45 * furia
	match _clip:
		&"aranazo_1", &"aranazo_2":
			ga = 0.85 * rabia * _pul(t, 0.0, 0.07, 0.36, 0.60); er = 0.5; pu = 0.40
		&"zarpazos":
			ga = rabia * _pul(t, 0.02, 0.10, 0.90, 1.2); er = 0.7; pu = 0.36
		&"salto_zarpa":
			ga = rabia * _pul(t, 0.24, 0.34, 1.6, 2.1); er = 0.9 * _pul(t, 0.1, 0.3, 1.9, 2.3); pu = 0.34
		&"molinete":
			ga = 1.15 * rabia * _pul(t, 0.08, 0.22, 1.05, 1.4); er = 0.6; pu = 0.36
		&"excavada":
			ga = rabia * _pul(t, 0.02, 0.10, 1.9, 2.2); pu = 0.40; er = 0.6 * _pul(t, 1.2, 1.3, 1.9, 2.2)
		&"furia":
			var k := _pul(t, 0.15, 0.55, 3.02, 3.4)
			hi = maxf(hi, k); er = 1.35 * k; ga = 1.5 * k; oj = 1.0 * k; pu = lerpf(0.5, 0.20, k)
		&"provoca": er = 0.8 * _pul(t, 0.2, 0.45, 1.8, 2.1); pu = 0.38
		&"enojo": er = 1.1 * _pul(t, 0.05, 0.3, 1.6, 1.9); pu = 0.32; ga = maxf(ga, 0.4 * _pul(t, 0.1, 0.3, 1.6, 1.9)); oj = maxf(oj, 0.35 * _pul(t, 0.6, 0.8, 1.2, 1.6))
		&"vigilancia": er = maxf(er, 0.45 * _pul(t, 0.1, 0.4, 2.6, 3.0)); pu = 0.45
		&"sorpresa": er = 1.2 * _pul(t, 0.06, 0.14, 0.7, 1.1); pu = 0.30
		&"recibir_golpe": pu = 0.36
		&"afecto", &"curiosidad", &"tristeza": pu = 0.95
		&"alegria", &"victoria": pu = 0.80
		&"miedo": pu = 0.78
		&"aturdido": pu = 0.45 + 0.2 * sin(t * 7.0)
		&"siesta": er = 0.8 * _pul(t, 2.40, 2.46, 2.8, 3.1); pu = 0.35 if t < 2.9 else 0.6
		&"miel":
			pu = 1.0
			un = _pul(t, 1.10, 2.30, 3.22, 3.74)
	_erizo_golpe = maxf(0.0, _erizo_golpe - dt * 1.6)
	er = maxf(er, _erizo_golpe)
	for q in [["hierve", hi, 6.0], ["erizo", er, 14.0], ["garra_luz", ga, 18.0], ["pupila", pu, 12.0], ["ojo_luz", oj, 10.0], ["untado", un, 9.0]]:
		_v[q[0]] = lerpf(_v[q[0]], q[1], 1.0 - exp(-dt * float(q[2])))
	if _clip != &"excavada" or t > 1.55: _v.tierra = maxf(0.0, _v.tierra - dt * 1.3)
	elif t > 0.10 and t < 0.6: _v.tierra = maxf(_v.tierra, 0.55 * smoothstep(0.10, 0.5, t))
	_v.golpe_f = maxf(0.0, _v.golpe_f - dt * 3.0)
	_v.flash_blanco = maxf(0.0, _v.flash_blanco - dt * 4.0)
	for q in _v: _mat.set_shader_parameter(q, _v[q])
	_f = lerpf(_f, furia, 1.0 - exp(-dt * (3.5 if furia > _f else 2.2)))
	_mat.set_shader_parameter("furia", _f)
	_luz.visible = calidad < 2 and _v.hierve > 0.05 and _modelo.visible
	if _luz.visible:
		_luz.global_position = hueso("Cuerpo") + Vector3.UP * 0.55 * global_basis.get_scale().x
		_luz.light_energy = 0.75 * _v.hierve * (0.85 + 0.15 * sin(reloj * 17.0))
	if _v.hierve > 0.5 and con_efectos and _modelo.visible and calidad < 3:
		_hervor -= dt
		if _hervor <= 0.0:
			_hervor = 0.42
			fx.efecto(&"hervor")


# ------------------------------------------------------------------ él mira al enemigo; Bufanda, a su dueño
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


func _angulos(hasta: Vector3) -> Vector2:
	var d := global_basis.inverse() * (hasta - global_transform * Vector3(0, 0.75, 0.4))
	return Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))


func _mirar(dt: float) -> void:
	var cuida := is_instance_valid(mira_a)
	var pelea := _vale(enemigo)
	var calma: float = TRANQUILO.get(_clip, 0.0)
	var meta := Vector2.ZERO
	var ojos := Vector2.ZERO
	if calma > 0.0 and (pelea or cuida):
		var a := _angulos(punto(enemigo) if pelea else mira_a.global_position + Vector3.UP * 0.9)
		if absf(a.x) < 2.2:
			meta = Vector2(clampf(a.x, -0.90, 0.90), clampf(a.y, -0.45, 0.50)) * calma
			ojos = Vector2(clampf(a.x - meta.x * 0.88, -0.30, 0.30), clampf(a.y - meta.y * 0.85, -0.18, 0.18)) * calma
	_mirada = _mirada.lerp(meta, 1.0 - exp(-dt * 4.5))
	_tiron -= dt
	if _tiron <= 0.0:
		_tiron = randf_range(0.35, 1.3)
		_ojos_meta = ojos + Vector2(randf_range(-0.05, 0.05), randf_range(-0.03, 0.03)) * calma
	_ojos = _ojos.lerp(_ojos_meta if calma > 0.0 else Vector2.ZERO, 1.0 - exp(-dt * 26.0))
	if _mirada.length() > 0.002:
		for q in [["Cuello", Vector2(0.34, 0.28)], ["Cabeza", Vector2(0.54, 0.57)]]:
			var a: Vector2 = _mirada * (q[1] as Vector2)
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.UP, a.x) * Quaternion(Vector3.RIGHT, -a.y)).normalized())
	if _ojos.length() > 0.004:
		for l in ["R", "L"]:
			_pone("Ojo_" + l, (Quaternion(Vector3.UP, _ojos.x) * Quaternion(Vector3.RIGHT, -_ojos.y) * _de_la_animacion("Ojo_" + l)).normalized())
	# ella: a su dueño si lo hay; si no, al enemigo
	var ella := Vector2.ZERO
	if calma > 0.3 and (cuida or pelea):
		var a := _angulos(mira_a.global_position + Vector3.UP * 0.9 if cuida else punto(enemigo))
		ella = Vector2(clampf(a.x, -1.25, 1.25), clampf(a.y, -0.4, 0.4)) * calma
	_cobra = _cobra.lerp(ella, 1.0 - exp(-dt * 2.6))
	if _cobra.length() > 0.004:
		_pone("Cobra_3", (_de_la_animacion("Cobra_3") * Quaternion(Vector3.UP, _cobra.x * 0.30)).normalized())
		_pone("Cobra_Cabeza", (_de_la_animacion("Cobra_Cabeza") * Quaternion(Vector3.UP, _cobra.x * 0.62) * Quaternion(Vector3.RIGHT, -_cobra.y * 0.8)).normalized())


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
	p.max_distance = 22.0
	p.finished.connect(p.queue_free)
	if nombre in [&"muele", &"molinete", &"cava", &"tunel", &"hierve", &"desata"]: p.set_meta("corta", true)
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
