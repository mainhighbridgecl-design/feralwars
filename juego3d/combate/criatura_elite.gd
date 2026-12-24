extends "res://juego3d/combate/criatura_comun.gd"
## Base de los monstruos grandes que pelean con ataques propios: Lobo feroz, Gallo espartano y los que vengan. Sobre criatura_comun.gd suma lo que
## hace que un ataque sea justo y se entienda:
##   - cada ataque deja de apuntar en un segundo dado, se prepara más lento de lo que pega y se acomoda para caer donde está el jugador (plan)
##   - marca en el piso dónde va a caer y cuánto falta (_avisar), pega una sola vez por golpe (_pegar) y empuja sin tirar a nadie al agua ni a
##     un barranco
##   - elige según la distancia, lo que falta para repetirlo y la vida que le queda (ataques); a media vida se enfurece
##   - grita en el globo de historieta (_decir), y sus sonidos, que van calzados con la animación, se callan si se la cortan
## Regla de Rober: los ataques tienen que ser relevantes al juego. Cada uno le hace algo al jugador, se avisa, y lo que pega sale del monstruo.
## Los segundos y los lugares son los de las animaciones (herramientas/<id>_pelea.py), en medidas de su modelo: x a su izquierda, z adelante;
## `medida` los pasa a bloques. Cada monstruo llena sus tablas en _init() y escribe _avisar() y _golpes(); todo lo demás ya está acá y en la base.
## (El Búho hechicero es anterior y trae esto mismo mezclado con su vuelo.)

const Globo := preload("res://juego3d/combate/globo_texto.gd")
const Marca := preload("res://juego3d/combate/marca_piso.gd")
const VELO := preload("res://juego3d/materiales/velo_elite.gdshader")
const ROJO := Color(1.0, 0.30, 0.18, 0.95)

# --- lo que define a cada uno (se llena en _init)
var medida := 1.0                    # bloques que mide una unidad de sus animaciones (ESCALA en su <id>.py)
var plan := {}                       # ataque: [segundo en que deja de apuntar, desde y hasta qué segundo va más lento, a qué velocidad, a cuánto delante cae (0 = no se acomoda)]
var ataques := {}                    # ataque: [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
var furia := ""                      # la acción con que se enfurece a media vida ("" = nunca)
var tras_furia := ""                 # el ataque que hace apenas puede después de enfurecerse: el grande tiene que llegar a verse
var mult_furioso := 1.25             # corre y pega más seguido
var respiro := [1.5, 2.6]            # segundos entre un ataque propio y otro, y enfurecido
var respiro_furioso := [0.9, 1.7]
var sin_efectos := []                # clips que no mueven nada de PielEfectos
var con_velos := []                  # clips que usan PielVelos (lo que deja ver a través)
var clip_acecha := ""                # con qué camina cuando pelea ("" = con Caminar)
var v_acecha := 1.0
var brillo := Color(0.8, 0.93, 1.0)  # el color de sus fogonazos
var suena_muere := ""                # sus sonidos de caer y de paso van calzados y no cambian de tono
var boca := 1.6                      # a qué altura suena, en bloques
var dura_aviso := 1.0                # segundos del aviso de su golpe normal (lo mira monstruo3d.gd): es grande, se lo ve venir
var v_paseo := 0.9                   # pasea a su paso (también lo mira monstruo3d.gd)

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se acomoda, adelante o atrás
var _dados := {}                     # qué partes de este ataque ya pegaron
var _pausa := 1.5
var _espera := {}                    # ataque -> segundos para poder repetirlo
var _anterior := ""
var _debe_grande := false
var _furioso := false
var _velos: MeshInstance3D = null
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo
var _globo: Node3D = null            # lo que está gritando
var _marcas := []                    # las marcas en el piso de lo que está por caer
var _mat_fx: ShaderMaterial = null   # el de sus efectos: igual al suyo, pero lo que se le viene encima a la cámara se deshace (_despejar)
var _cerca := 0.0
static var _mat_velo: ShaderMaterial = null


func _montar() -> void:
	super()
	if anim == null:
		return
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c not in sin_efectos:
				con_efectos.append(c)
	if _efectos != null:
		_mat_fx = m._mat.duplicate() as ShaderMaterial
		_mat_fx.set_shader_parameter("calidad", _calidad)
		_efectos.material_override = _mat_fx
	_cerca = 0.0
	_velos = modelo.find_child("PielVelos", true, false) as MeshInstance3D
	if _velos != null:
		if _mat_velo == null:
			_mat_velo = ShaderMaterial.new()
			_mat_velo.shader = VELO
		_velos.material_override = _mat_velo
		_velos.extra_cull_margin = 1.6
		_velos.lod_bias = 128.0
		_velos.visible = false


func poner_calidad(n: int) -> void:
	super(n)
	if _mat_fx != null:
		_mat_fx.set_shader_parameter("calidad", _calidad)


## La cámara va detrás del jugador, justo donde terminan los ataques largos: sin esto, los colmillos de hielo o un fogonazo tapan media pantalla.
## Se borra lo que está más cerca que el propio jugador (hasta tres cuartos de lo que lo separa de la cámara).
func _despejar() -> void:
	var cam := get_viewport().get_camera_3d()
	if _efectos == null or not _efectos.visible or cam == null or m.jugador == null or not is_instance_valid(m.jugador):
		return
	var c := clampf(cam.global_position.distance_to(m.jugador.global_position + Vector3.UP * 1.3) * 0.75, 0.0, 2.6)
	if absf(c - _cerca) > 0.1:
		_cerca = c
		_mat_fx.set_shader_parameter("cerca", c)
		if _mat_velo != null:
			_mat_velo.set_shader_parameter("cerca", c)


func _exit_tree() -> void:
	_callar()


# ------------------------------------------------------------------ qué ataque conviene

func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if j == null or absf(j.global_position.y - m.global_position.y) > 3.5:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if furia != "" and not _furioso and vida < 0.5:
		_enfurecer()
		return _hacer(furia, 0.12)
	if _pausa > 0.0:
		return false
	var cual := ""
	if _debe_grande and _alcanza(tras_furia, dist, vida):
		cual = tras_furia
	else:
		var opciones := {}
		for k in ataques:
			if float(_espera.get(k, 0.0)) <= 0.0 and k != _anterior and _alcanza(k, dist, vida):
				opciones[k] = [float(ataques[k][3])]
		if opciones.is_empty():
			return false
		cual = _sortear(opciones, 0)
	_anotar(cual)
	return _hacer(cual, 0.12)


func _alcanza(k: String, dist: float, vida: float) -> bool:
	var a: Array = ataques[k]
	return dist >= float(a[0]) and dist <= float(a[1]) and vida <= float(a[4])


func _anotar(k: String) -> void:
	_anterior = k
	_espera[k] = float(ataques[k][2])
	if k == tras_furia:
		_debe_grande = false


func _enfurecer() -> void:
	_furioso = true
	_debe_grande = tras_furia != ""
	m.mult_furia = mult_furioso


# ------------------------------------------------------------------ medidas y segundos

## De medidas del modelo al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var k := medida * float(m._escala)
	var p := m.global_position + (_dir * z + Vector3(_dir.z, 0, -_dir.x) * x) * k
	p.y = _suelo(p)
	return p


func _mide(r: float) -> float:
	return r * medida * float(m._escala)


## Segundos de verdad entre dos momentos de la animación (se prepara más lento de lo que pega).
func _tarda(accion: String, a: float, b: float) -> float:
	if not plan.has(accion):
		return b - a
	var p: Array = plan[accion]
	var lento := maxf(0.0, minf(b, float(p[2])) - maxf(a, float(p[1])))
	return b - a - lento + lento / float(p[3])


func _a_ritmo(r: float) -> void:
	_ritmo = r
	anim.speed_scale = r


func _dura() -> float:
	return _tarda(_nombre, 0.0, minf(_planta, _fin)) if plan.has(_nombre) else super()


# ------------------------------------------------------------------ marcas en el piso

## El radio y el ancho van en medidas del modelo, un poco más grandes que lo que pega. `segundos` hasta que pega: la marca se va llenando.
func _marcar(donde: Vector3, r: float, segundos: float) -> void:
	_otra_marca().circulo(m.mundo, _mundo(), donde, _mide(r), segundos, ROJO)


func _franja(a: Vector3, b: Vector3, medio_ancho: float, segundos: float) -> void:
	_otra_marca().franja(m.mundo, _mundo(), a, b, _mide(medio_ancho), segundos, ROJO)


## Delante suyo, para lo que sopla o barre. Si todavía apunta, hay que ir girándolo: marca.girar(_dir).
func _abanico(hasta: float, abre: float, segundos: float) -> Node3D:
	var q := _otra_marca()
	q.abanico(m.mundo, _mundo(), m.global_position, _dir, _mide(hasta), abre, segundos, ROJO)
	return q


func _otra_marca() -> Marca:
	var q := Marca.new()
	_marcas.append(q)
	return q


func _sin_marcas() -> void:
	for q in _marcas:
		if is_instance_valid(q):
			q.apagar()
	_marcas.clear()


# ------------------------------------------------------------------ pegar

## Daña al jugador si está en el círculo; con `otro`, en toda la franja de uno a otro. mult: veces su ataque. clave: para que ese golpe le pegue una
## sola vez. En las copias se ve el golpe si lo alcanza, y nada más: devuelve false, así no empuja ni aturde al que mira.
func _pegar(centro: Vector3, r: float, mult: float, clave := "", otro := Vector3.INF) -> bool:
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)):
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	if _plano(j.global_position - cerca).length() > _mide(r) or absf(j.global_position.y - centro.y) > 2.6:
		return false
	return _dar(j, mult, clave)


## Lo mismo en un abanico delante suyo: hasta dónde llega y cuánto abre hacia cada lado (radianes). Pegado a él, alcanza igual.
func _pegar_abanico(hasta: float, abre: float, mult: float, clave := "") -> bool:
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)) or not _en_abanico(j, hasta, abre):
		return false
	return _dar(j, mult, clave)


func _en_abanico(j: Node3D, hasta: float, abre: float) -> bool:
	var d := _plano(j.global_position - m.global_position)
	if d.length() > _mide(hasta) or absf(j.global_position.y - m.global_position.y) > 2.6:
		return false
	var de_frente := d.dot(_dir)
	return de_frente > -0.2 and (d.length() < _mide(0.9) or absf(d.normalized().angle_to(_dir)) <= abre + 0.05)


func _dar(j: Node3D, mult: float, clave: String) -> bool:
	if clave != "":
		_dados[clave] = true
	if m.replica:
		golpe_visual(j.global_position)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var danio := maxi(1, int(round(float(m.datos["ataque"]) * mult * float(m.mult_danio_estados) * randf_range(0.9, 1.1))))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	golpe_visual(j.global_position)
	return true


func _estado_a(cual: String, s: float, valor: float, desde: Vector3) -> void:
	if m.replica:
		return
	var j := _jugador()
	var e: Estados = Estados.de(j) if j != null else null
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


## Lo empuja `bloques` hacia el otro lado de `desde`, pero nunca al agua, a un barranco ni tan lejos de su casa que después tenga que dejarlo.
func _empujar(s: float, bloques: float, desde: Vector3) -> void:
	var j := _jugador()
	if j == null or m.replica:
		return
	var hacia := _plano(j.global_position - desde).normalized()
	for parte in [1.0, 0.5]:
		var a := j.global_position + hacia * bloques * float(parte)
		if not m.mundo.es_agua_o_lava(m.mundo.celda_de(a)) and _plano(a - m.origen).length() < float(m.LARGO_CORREA) - 5.0 and _suelo(j.global_position) - _suelo(a) < 1.6:
			_estado_a("empujado", s, bloques * float(parte), desde)
			return


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 20.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Donde pega: un anillo en el piso y, si el celular da, chispas y un fogonazo de su color.
func _reventar(donde: Vector3, f: float) -> void:
	Luz.onda(_mundo(), donde + Vector3.UP * 0.06, 0.3 * f, 2.6 * f, 0.45, Color(brillo, 0.95))
	if _calidad >= 3:
		return
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.3, {"tex": "chispa", "n": int(12 * f), "vida": 0.6, "r": 0.3 * f, "abre": 75.0, "vel": [1.6 * f, 4.6 * f], "freno": 3.0,
			"grav": Vector3(0, -5, 0), "tam": [0.10, 0.26], "curva": "brilla", "color": _chispas()})
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 1.2, brillo, 3.0 * f, 6.0 * f, 0.35)


func _chispas() -> Array:
	return [[0.0, Color(brillo.lightened(0.6), 0.0)], [0.12, Color(brillo.lightened(0.5), 1.0)], [0.6, Color(brillo, 0.9)], [1.0, Color(brillo.darkened(0.5), 0.0)]]


# ------------------------------------------------------------------ voz

## Lo grita (o lo dice) en el globo de historieta, sobre su cabeza. Lo ven todos los que están cerca.
func _decir(texto: String, dura := 1.2, grito := true, tam := 1.25) -> void:
	_sin_globo()
	if _tam > 0.05:
		_globo = Globo.decir(_mundo(), m, alto * float(m._escala) + 0.30, texto, grito, dura, tam)


func _sin_globo() -> void:
	if _globo != null and is_instance_valid(_globo):
		_globo._dura = minf(_globo._dura, _globo._t)           # se va con su saltito
	_globo = null


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * boca, db, tono, 0.0)
	if nombre != paso_sonido:
		_callar()
		_voz = v


func _callar() -> void:
	var v := _voz
	_voz = null
	if v != null and is_instance_valid(v) and v.playing:
		var baja := v.create_tween()
		baja.tween_property(v, "volume_db", v.volume_db - 40.0, 0.16)
		baja.tween_callback(v.finished.emit)


# ------------------------------------------------------------------ apuntar y acomodarse

## Lo que tienen todos los ataques: mira al jugador, fija la puntería, se prepara lento y pega rápido.
func _preparar(accion: String) -> void:
	var p: Array = plan[accion]
	if _t < float(p[0]):
		_mirar_jugador()
	elif _pasa(float(p[0])):
		_fijar(accion, float(p[4]))
	else:
		m._mirar(_dir)
	if float(p[3]) < 1.0:                                      # si es desde el comienzo, ya lo puso _hacer
		if _pasa(float(p[1])):
			_a_ritmo(float(p[3]))
		if _pasa(float(p[2])):
			_a_ritmo(1.0)


## Desde acá ya no lo sigue. `lejos`: a cuánto delante suyo cae el golpe; si el jugador está más acá o más allá, él se corre lo que falta.
func _fijar(accion: String, lejos: float, mas := 1.8) -> void:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 3.0
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	_desde = m.global_position
	_corre_ = 0.0
	if lejos > 0.0 and m.puede_mover_estados:
		var falta := clampf(d.length() - _mide(lejos), -minf(1.6, mas), mas)
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * float(k), _desde):
				_corre_ = falta * float(k)
				break
	var fin := m.global_position
	m.global_position += _dir * _corre_                        # las marcas, desde donde va a estar cuando pegue
	_avisar(accion)
	m.global_position = fin


## Se desliza hasta donde tiene que estar entre dos momentos de la animación (mientras da el paso o va por el aire: no patina).
func _acomodar(t0: float, t1: float) -> void:
	if _corre_ == 0.0 or _t0 > t1:
		return
	var p := _desde + _dir * _corre_ * smoothstep(t0, t1, _t)
	m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)


## Lo sigue girando a lo más `rapidez` radianes por segundo: para los ataques largos, que van corrigiendo la puntería.
func _seguir(rapidez: float, delta: float) -> void:
	var j := _jugador()
	if j == null:
		return
	var d := _plano(j.global_position - m.global_position)
	if d.length() > 0.2:
		m._angulo = rotate_toward(float(m._angulo), atan2(d.x, d.z), rapidez * delta)
		modelo.rotation.y = lerp_angle(modelo.rotation.y, m._angulo, 0.35)
	_dir = Vector3(sin(m._angulo), 0, cos(m._angulo))


# ------------------------------------------------------------------ lo que escribe cada uno

## Dónde va a caer, en cuanto deja de apuntar: _marcar() y _franja(), con los segundos de _tarda().
func _avisar(_accion: String) -> void:
	pass


## Un cuadro del ataque en curso: _pasa(segundo) avisa cada momento de la animación.
func _golpes(_accion: String, _delta: float) -> void:
	pass


# ------------------------------------------------------------------ cada cuadro

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_sin_marcas()
	_corre_ = 0.0
	if not super(nombre, mezcla):
		return false
	_dir = _frente()
	if plan.has(nombre) and float(plan[nombre][1]) <= 0.0:
		_a_ritmo(float(plan[nombre][3]))
	return true


## Lo hizo en el juego que lo maneja: acá quedan las mismas cuentas, por si después lo pasa a manejar este.
func _visto(accion: String, _puntos: Array) -> void:
	if ataques.has(accion):
		_anotar(accion)
	elif accion == furia and furia != "":
		_enfurecer()


func _paso(accion: String, delta: float) -> void:
	if plan.has(accion):
		_preparar(accion)
	elif accion == "aparece":
		_encarar()
	_golpes(accion, delta)


func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max) and _furioso:
		_furioso = false                                       # volvió a su lugar: el próximo encuentro empieza de nuevo
		_debe_grande = false
		m.mult_furia = 1.0
	_despejar()


func _tocar(clip: String, mezcla := 0.18, ritmo := 1.0) -> void:
	var era := _clip
	super(clip, mezcla, ritmo)
	if _velos != null and _clip != era:
		_velos.visible = _clip in con_velos and _tam > 0.05


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar()
	_sin_globo()
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.15:
		_callar()
	if _t < _planta - 0.1:
		_sin_globo()
		_sin_marcas()                                          # se lo cortaron: ya no va a caer nada
	super()
	if ataques.has(era) or era in [furia, "aparece"] and era != "":
		var r: Array = respiro_furioso if _furioso else respiro
		_pausa = randf_range(float(r[0]), float(r[1]))
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 0.6)


func _andar(delta: float) -> void:
	if _en_pelea():
		if _v <= 0.3:
			_corre = false
			_tocar("Guardia", 0.18)
			return
		var limite := desde_corre if desde_corre > 0.0 else 1.6
		if clip_acecha != "" and _v < (limite * 0.85 if _corre else limite):      # un paso corto: no se pone a correr para eso
			_corre = false
			_tocar(clip_acecha, 0.18, clampf(_v / v_acecha, 0.7, 2.2))
			return
	super(delta)


func _cambio(venia: String, ahora: String) -> void:
	if ahora == "caza" and venia == "paseo":
		_pausa = maxf(_pausa, 1.2)
	super(venia, ahora)


func _morir(delta: float) -> void:
	var recien := _muerto < 0.0
	super(delta)
	if recien:
		_sonar(suena_muere)
