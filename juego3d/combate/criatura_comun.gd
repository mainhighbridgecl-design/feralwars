extends Node3D
## Base de los monstruos comunes facetados, los que en el mapa hay por decenas (Ratón ladrón y los que vengan). Va de hijo de
## monstruo3d.gd, igual que el León del Alba ("kit" en monstruos.json), y hace lo que todos necesitan:
##   - elige y mezcla las animaciones: quieto con gestos, camina, corre, pega, le duele, lo aturden, gana, muere
##   - dibuja la malla que corresponde a lo grande que se ve en la pantalla (Piel, PielMedia, PielBaja), anima menos seguido al que está
##     lejos y nada al que no se ve: así veinte pesan poco en un celular
##   - muestra la malla de efectos (PielEfectos: humo, monedas, estelas) solo en los clips que la usan
##   - gira la cabeza hacia el jugador y se sacude cuando le pegan mientras corre o ataca
## Cada criatura llena sus tablas en _init() y, si tiene ataques propios, reemplaza _elegir_especial(), _paso() y _vivir() (ver
## raton_ladron.gd). El daño normal, la caza y las barras siguen siendo de monstruo3d.gd.
## Sus acciones las ven todos: _hacer() las avisa y en los juegos de los demás (m.replica) acto_red() hace la misma, contra el jugador que lo
## maneja. Ahí corre el mismo _paso(): quien escriba uno tiene que apuntar con _jugador() (nunca con m.jugador), no tocar a nadie si m.replica
## (ni daño ni estados: ese jugador ya los recibe en su juego) y, si sigue con otra acción o sale por un lugar al azar, esperar el aviso
## (_aguarda()). Lo que esa acción deja en sus cuentas (cada cuánto la repite) va en _visto(), por si después lo pasa a manejar este juego.
## Los modelos los escribe herramientas/prismas.py: escribir_juego(niveles=..., sueltas=...).

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")

enum { NADA, GESTO, DOLOR, GOLPE, ACCION, MUERTE }      # qué tan importante es lo que está haciendo: lo de más peso no se corta

## Con cuánto de la altura de la pantalla (0..1) se dibuja la piel entera y la media, según la calidad (0..3). Más chico: la liviana.
const PIEL_ENTERA := [0.22, 0.24, 0.42, 9.0]
const PIEL_MEDIA := [0.070, 0.075, 0.10, 0.15]
const DESPUES := 1.15                # velocidad con que termina el gesto de un golpe, ya dado
const CONTACTO := 0.2475             # segundos hasta que llega el daño del golpe normal (0,45 s de aviso x 0,55 en monstruo3d.gd)
const DUELE_CADA := 0.28             # segundos entre un respingo y otro
const CADA_UNO := ["sorpresa", "gana", "burla"]      # acciones que no se avisan: no son ataques, y cada juego las hace por su cuenta

# --- lo que define a cada criatura (se llena en _init)
var v_camina := 1.0                  # bloques/s a los que el paso de Caminar calza con el suelo
var v_corre := 2.5                   # lo mismo para Correr
var desde_corre := 0.0               # bloques/s a los que deja de caminar y corre (0 = lo saca de las dos de arriba)
var corre_con := "Correr"            # el clip con que corre
var espera_pelea := ["Idle", 1.6]    # quieto en plena pelea: clip y velocidad (al acecho respira rápido)
var gestos := {}                     # quieto y tranquilo: clip -> [qué tan seguido, sonido]
var golpes := {}                     # su golpe normal: clip -> [segundo en que pega, qué tan seguido, sonido]
var contacto_voz := CONTACTO         # a cuántos segundos está el golpe en esos sonidos
var acciones := {}                   # nombre -> [clip, velocidad, segundos del clip que queda plantado, sonido]
var con_efectos := []                # clips que mueven piezas de PielEfectos
var voz := {}                        # "herido", "alerta", "muere" -> nombres de sus sonidos (los usa monstruo3d.gd)
var paso_sonido := ""                # lo que suena a cada paso cuando corre
var cuanto_cae := 2.75               # segundos hasta que el caído desaparece
var r_muerte := 1.0                  # velocidad del clip Muerte
var rebote := 0.62                   # luz tibia que le devuelve el suelo a lo que está en sombra (fuerza_rebote de facetado.gdshader)
var humo := [[0.0, Color(0.85, 0.80, 0.95, 0.0)], [0.15, Color(0.85, 0.80, 0.95, 0.75)], [1.0, Color(0.92, 0.90, 0.98, 0.0)]]

var m: Node3D = null
var alto := 1.0                      # el de sus datos, en bloques: de ahí sale cuánto mide en la pantalla
var modelo: Node3D = null
var anim: AnimationPlayer = null
var esq: Skeleton3D = null
var oculto := false                  # desapareció por un rato: sin nombre ni barra (lo mira monstruo3d.gd)
var sube := 0.0                      # cuánto se levantó del piso saltando (bloques): el nombre y la barra suben con él

var _calidad := 1
var _pieles: Array[MeshInstance3D] = []      # de la entera a la liviana
var _efectos: MeshInstance3D = null
var _cabeza := -1
var _pecho := -1
var _nivel := -1                     # qué piel se dibuja
var _con_sombra := false
var _se_ve := true
var _tam := 0.0                      # cuánto de la altura de la pantalla ocupa
var _cada := 1                       # cada cuántos cuadros se lo atiende
var _cuadro := 0
var _junta := 0.0                    # segundos desde la última vez
var _debe := 0.0                     # segundos de animación sin aplicar (mientras no se ve)
var _mira_cam := 0

var _clip := ""
var _que := NADA
var _nombre := ""                    # qué acción es (si es una)
var _t := 0.0                        # segundos del clip en curso (si es de una sola vez)
var _t0 := 0.0
var _fin := 0.0
var _ritmo := 1.0
var _planta := 0.0                   # hasta qué segundo del clip queda plantado
var _pega := INF                     # segundo en que llega el golpe
var _ultimo := ""

var _reloj := 0.0
var _v := 0.0
var _antes := Vector3.ZERO
var _corre := false
var _descanso := 3.0                 # cuánto falta para el próximo gesto
var _vida := 0.0
var _estado := "paseo"
var _dolio := -9.0
var _pelea := -9.0
var _estatua := false
var _muerto := -1.0
var _giro := 0.0                     # hacia dónde mira la cabeza (radianes, respecto del cuerpo)
var _sacudon := 0.0
var _zancada := 0.0
var _paciencia := 0.0                # en las copias: cuánto lleva esperando el aviso de lo que sigue


func preparar(monstruo: Node3D, _kit: String) -> void:
	m = monstruo
	alto = float(m.datos.get("alto", 1.0))
	name = "Especial"


func _ready() -> void:
	_calidad = int(m.calidad_actual)
	_antes = m.global_position
	_vida = float(m.vida)
	_montar()
	if m.renacido and _se_ve and _tam > 0.02 and _hacer("aparece", 0.0):
		m._espera = 1.6


func _montar() -> void:
	modelo = m._modelo
	anim = modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var lista := modelo.find_children("*", "Skeleton3D", true, false)
	esq = lista[0] as Skeleton3D if not lista.is_empty() else null
	if anim == null or esq == null:
		push_warning("%s: el modelo no trae esqueleto o animaciones" % str(m.datos.get("id", "")))
		return
	m._mat.set_shader_parameter("fuerza_rebote", rebote)
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL      # lo avanza _process, según lo lejos que esté
	_cabeza = esq.find_bone("Cabeza")
	_pecho = esq.find_bone("Torso")
	if _pecho < 0:
		_pecho = esq.find_bone("Pecho")
	_pieles.clear()
	for n in ["Piel", "PielMedia", "PielBaja"]:
		var q := modelo.find_child(n, true, false) as MeshInstance3D
		if q != null:
			q.extra_cull_margin = 0.6
			_pieles.append(q)
	_efectos = modelo.find_child("PielEfectos", true, false) as MeshInstance3D
	if _efectos != null:
		_efectos.extra_cull_margin = 1.2
		_efectos.lod_bias = 128.0                          # sus piezas nacen una encima de otra: el LOD automático de Godot las toma por una sola
		_efectos.visible = false
	_clip = ""
	_nivel = -1
	_mirar_camara()
	_tocar("Idle", 0.0)
	_debe = randf() * 3.0                                  # que no respiren todos a la vez
	poner_calidad(_calidad)


## 0-1 todo · 2 la piel entera solo muy de cerca, sin sombra · 3 la liviana, y la media solo de cerca.
func poner_calidad(n: int) -> void:
	_calidad = clampi(n, 0, 3)
	if esq != null:
		_mirar_camara()
		_poner_sombra(_con_sombra)


# ------------------------------------------------------------------ lo que le pregunta monstruo3d.gd

func ocupado() -> bool:
	return _que == ACCION and _t < _planta


## ¿Está en una de las acciones que se avisan? (en las copias, mientras dura lo mueve ella y no la red)
func en_acto() -> bool:
	return _que == ACCION and _t < _planta and _nombre not in CADA_UNO


## El juego que lo maneja empezó esta acción ("" = se la cortaron; "+algo" = pasó algo en medio): acá hace lo mismo.
func acto_red(nombre: String, puntos: Array) -> void:
	_pelea = _reloj
	if nombre == "":
		if _que == ACCION:
			_soltar()
		return
	if anim == null or _muerto >= 0.0 or _estatua or not m.puede_atacar_estados or not acciones.has(nombre):
		return
	_antes = m.global_position
	oculto = false
	_visto(nombre, puntos)
	if llega_de_golpe(nombre):
		_mirar_jugador()
		modelo.rotation.y = m._angulo
	_hacer(nombre, 0.0 if llega_de_golpe(nombre) else 0.10)


## Las acciones que lo hacen aparecer en otro lado: el cuerpo no se desliza hasta ahí.
func llega_de_golpe(nombre: String) -> bool:
	return nombre == "aparece"


func intentar(dist: float) -> bool:
	if anim == null or m.replica or _que >= GOLPE or not m.puede_mover_estados or not m.puede_atacar_estados:
		return false
	if _estado == "paseo" and acciones.has("sorpresa"):     # recién lo descubren: antes de pelear, el susto
		_estado = "caza"
		return _hacer("sorpresa", 0.05)
	return _elegir_especial(dist)


## monstruo3d.gd empieza su golpe normal: el gesto se apura o se frena para pegar justo cuando llega el daño.
func al_atacar(contacto: float) -> void:
	if anim == null or golpes.is_empty():
		return
	_pelea = _reloj
	var clip := _sortear(golpes, 1, _ultimo)
	_ultimo = clip
	var g: Array = golpes[clip]
	var ritmo := float(g[0]) / maxf(0.05, contacto)
	_una_vez(clip, GOLPE, 0.06, ritmo, float(g[0]) + 0.12, str(g[2]), 0.0, clampf(contacto_voz / maxf(0.05, contacto), 0.72, 1.0))
	_pega = float(g[0])


## El golpe alcanzó al jugador.
func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_corte", objetivo, -9.0, 1.25)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.8, 0.9, 0.14, Color(1.0, 0.93, 0.75, 0.9))


# ------------------------------------------------------------------ lo que reemplaza cada criatura

## La caza pregunta si conviene un ataque propio ahora. true = empezó uno (con _hacer).
func _elegir_especial(_dist: float) -> bool:
	return false


## Un cuadro de la acción en curso: _pasa(segundo) avisa cada momento del clip.
func _paso(_accion: String, _delta: float) -> void:
	pass


## Cada cuadro, haga lo que haga (relojes propios).
func _vivir(_delta: float) -> void:
	pass


## Vio que en el juego que lo maneja hizo esa acción: sus cuentas quedan como si la hubiera elegido él.
func _visto(_accion: String, _puntos: Array) -> void:
	pass


## Lo que les manda a los demás para que la acción les salga igual (hasta 8 números).
func _puntos_de(_accion: String) -> Array:
	return []


## Cuántos segundos dura la que acaba de empezar.
func _dura() -> float:
	return minf(_planta, _fin) / maxf(0.1, _ritmo)


# ------------------------------------------------------------------ ayudas

## A quién le hace lo que está haciendo: el jugador de este juego o, si al monstruo lo maneja otro, ese otro. null = no hay a quién.
func _jugador() -> Node3D:
	var j: Node3D = m.victima()
	if j == null or not is_instance_valid(j) or j.get("ko") == true or j.get("invisible") == true:
		return null
	return j


func _mundo() -> Node:
	return m.get_parent() if m.get_parent() != null else m


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _suelo(p: Vector3) -> float:
	return float(m.mundo.superficie(m.mundo.celda_de(p)))


func _frente() -> Vector3:
	return Vector3(sin(modelo.rotation.y), 0, cos(modelo.rotation.y))


## ¿Se puede parar ahí? (ni agua ni lava, cerca de su casa y sin escalones grandes)
func _celda_ok(p: Vector3, desde: Vector3) -> bool:
	var c: Vector2i = m.mundo.celda_de(p)
	if m.mundo.es_agua_o_lava(c) or _plano(p - m.origen).length() > float(m.LARGO_CORREA) - 1.0:
		return false
	return absf(float(m.mundo.superficie(c)) - float(m.mundo.superficie(m.mundo.celda_de(desde)))) < 1.7


func _mirar_jugador() -> void:
	var j := _jugador()
	if j != null:
		m._mirar(_plano(j.global_position - m.global_position))


## Mira de frente al jugador aunque lo haya derrotado.
func _encarar() -> void:
	var j: Node3D = m.victima()
	if j != null and is_instance_valid(j) and (not m.replica or m.ajeno()):
		m._mirar(_plano(j.global_position - m.global_position))


func _en_pelea() -> bool:
	return _reloj - _pelea < 5.0 if m.replica else m._estado == "caza"      # la copia que mueve otro jugador no sabe cuándo terminó


func _pasa(s: float) -> bool:
	return _t0 < s and _t >= s


## En las copias: la acción se queda en su segundo `s` hasta que llegue el aviso de lo que sigue. false = no llegó: que siga como pueda.
func _aguarda(s: float, delta: float) -> bool:
	_t = s
	_paciencia += delta
	return _paciencia < 1.5


## Suena si está cerca: los gestos de los que están lejos no le roban voces al resto.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.projection == Camera3D.PROJECTION_ORTHOGONAL or cam.global_position.distance_to(m.global_position) < hasta:
		Son.ef(nombre, m.global_position, db, tono)


## Elige una clave de la tabla según su peso (cual: en qué lugar está), sin repetir la última si hay otra.
func _sortear(tabla: Dictionary, cual: int, menos := "") -> String:
	var total := 0.0
	for k in tabla:
		if k != menos or tabla.size() == 1:
			total += float(tabla[k][cual])
	var tiro := randf() * total
	for k in tabla:
		if k == menos and tabla.size() > 1:
			continue
		tiro -= float(tabla[k][cual])
		if tiro <= 0.0:
			return str(k)
	return str(tabla.keys()[0])


## Daña al jugador si está en el círculo, igual que el golpe normal. mult: veces su ataque. En las copias solo dice si lo alcanzó.
func _golpear_zona(centro: Vector3, r: float, mult := 1.0) -> bool:
	var j := _jugador()
	if j == null or _plano(j.global_position - centro).length() > r or not m._alcanza_altura():
		return false
	if m.replica:
		return true
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var base: float = float(m.datos["ataque"]) * mult * float(m.mult_danio_estados)
	var danio := int(round(randf_range(base * 0.85, base * 1.15)))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	return true


## Nube que queda en el mundo aunque él se vaya.
func _nube(pos: Vector3, n: int, tam: float) -> void:
	if _calidad >= 3:
		n = maxi(4, int(n / 2.0))
	Luz.soltar(_mundo(), pos, {"tex": "humo", "tapa": 1.0, "n": n, "vida": 0.85, "r": 0.18 * tam, "abre": 85.0, "vel": [0.5 * tam, 1.5 * tam], "freno": 3.0,
			"grav": Vector3(0, 0.5, 0), "tam": [0.45 * tam, 0.95 * tam], "curva": "crece", "color": humo})


# ------------------------------------------------------------------ animaciones

## Pone un clip (los de ida y vuelta siguen donde iban; los de una sola vez empiezan de nuevo).
func _tocar(clip: String, mezcla := 0.18, ritmo := 1.0) -> void:
	anim.speed_scale = ritmo
	if _clip == clip and anim.current_animation == clip:
		if anim.get_animation(clip).loop_mode == Animation.LOOP_NONE:
			anim.seek(0.0)
		return
	if not anim.has_animation(clip):
		return
	_clip = clip
	_debe = 0.0                                            # lo que no se animó mientras no se veía era del clip anterior
	anim.play(clip, mezcla)
	if _efectos != null:
		_efectos.visible = clip in con_efectos and (_nivel < 2 or _tam > 0.05)


## Un clip de una sola vez: gesto, respingo, golpe o acción. Al terminar vuelve solo a quieto o a caminar.
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	if not anim.has_animation(clip):
		return
	_que = que
	_nombre = ""
	_t = 0.0
	_t0 = -0.0001
	_ritmo = ritmo
	_planta = planta
	_pega = INF
	_fin = anim.get_animation(clip).length
	_tocar(clip, mezcla, ritmo)
	_sonar(sonido, db, tono)


## Empieza una de sus acciones (la tabla `acciones`): queda plantado mientras dura.
func _hacer(nombre: String, mezcla := 0.08) -> bool:
	if anim == null or not acciones.has(nombre):
		return false
	var a: Array = acciones[nombre]
	_una_vez(str(a[0]), ACCION, mezcla, float(a[1]), float(a[2]), str(a[3]))
	_nombre = nombre
	_paciencia = 0.0
	if nombre not in CADA_UNO:
		m.avisar_acto(nombre, _dura(), _puntos_de(nombre))
	return true


func _soltar() -> void:
	_que = NADA
	_nombre = ""
	_pega = INF
	oculto = false
	sube = 0.0


## Lo que hace con las piernas cuando no está en otra cosa.
func _andar(delta: float) -> void:
	if _v > 0.3:
		var limite := desde_corre if desde_corre > 0.0 else sqrt(v_camina * v_corre) * 1.35
		_corre = _v > (limite * 0.85 if _corre else limite)
		if _corre:
			_tocar(corre_con, 0.12, clampf(_v / v_corre, 0.75, 2.0))
			_zancada += delta * anim.speed_scale
			if paso_sonido != "" and _zancada > anim.get_animation(corre_con).length * 2.0:      # cascabelea una zancada sí y una no
				_zancada = 0.0
				_sonar(paso_sonido, 0.0, 1.0, 10.0)
		else:
			_tocar("Caminar", 0.18, clampf(_v / v_camina, 0.6, 2.2))
		_descanso = maxf(_descanso, 1.2)
		return
	_corre = false
	if _en_pelea():
		_tocar(str(espera_pelea[0]), 0.14, float(espera_pelea[1]))
		return
	_tocar("Idle", 0.22, 1.0)
	_descanso -= delta
	if _descanso <= 0.0 and not gestos.is_empty():
		_descanso = randf_range(3.5, 9.0)
		if not _se_ve:
			return
		var g := _sortear(gestos, 0, _ultimo)
		_ultimo = g
		_una_vez(g, GESTO, 0.16, 1.0)
		_sonar(str(gestos[g][1]), 0.0, 1.0, 12.0)
		if not m.replica and m._estado == "paseo":
			m._espera = maxf(float(m._espera), _fin + 0.2)      # termina el gesto antes de seguir paseando


# ------------------------------------------------------------------ cada cuadro

func _process(delta: float) -> void:
	if m == null or not is_instance_valid(m) or m._modelo == null:
		return
	if modelo != m._modelo:
		_montar()
	if anim == null:
		return
	_junta += delta
	_cuadro += 1
	if _cuadro < _cada and _que < GOLPE and m._estado != "ko":
		return
	delta = _junta
	_junta = 0.0
	_cuadro = 0
	_reloj += delta
	_mira_cam -= 1
	if _mira_cam <= 0:
		_mira_cam = 5 if _cada < 4 else 1
		_mirar_camara()
	var paso := _plano(m.global_position - _antes).length() / maxf(delta, 0.001)
	_antes = m.global_position
	_v = lerpf(_v, minf(paso, 9.0), clampf(delta * 11.0, 0.0, 1.0))
	_pensar(delta)
	_vivir(delta)
	if not _estatua:
		_animar(delta)


func _pensar(delta: float) -> void:
	if m._estado == "ko":
		_morir(delta)
		return
	var e := Estados.si_hay(m)
	var estatua: bool = e != null and (e.tiene("congelado") or e.tiene("petrificado"))
	if estatua != _estatua:
		_estatua = estatua
		m._mat.set_shader_parameter("piedra", 1.0 if estatua and e.tiene("petrificado") else 0.0)
	var perdio := _vida - float(m.vida)
	_vida = float(m.vida)
	var estado: String = m._estado
	var venia := _estado
	_estado = estado
	if estatua or not m.puede_atacar_estados:              # congelado, aturdido, derribado...: pierde lo que estaba haciendo
		if _que != NADA:
			if en_acto():
				m.le_cortaron()
			_soltar()
		if not estatua:
			if _v > 0.8:
				_andar(delta)
			else:
				_tocar("Aturdido", 0.15)
				if _efectos != null:
					_efectos.visible = false               # las estrellitas ya las pone estados.gd
		return
	if perdio > 0.5:
		_pelea = _reloj
		_doler(perdio, estado == "caza" and venia == "paseo")
	if estado != venia:
		_cambio(venia, estado)
	if _que == NADA:
		_andar(delta)
		return
	_t0 = _t
	_t += delta * _ritmo
	if _que == GOLPE and _t >= _pega:
		_pega = INF
		_ritmo = DESPUES
		anim.speed_scale = _ritmo
	if _que == ACCION:
		if _nombre in ["sorpresa", "gana", "burla"]:
			_encarar()
		var n := _nombre
		_paso(n, delta)
		if _nombre != n:                                   # una acción que siguió con otra
			return
	if _t >= _fin or (_t >= _planta and _v > 0.7 and _que != GESTO) or (_que == GESTO and _v > 0.45):
		_soltar()
		_andar(delta)


## Le pegaron. Quieto, hace el respingo entero; corriendo o en medio de un golpe, solo se sacude.
func _doler(cuanto: float, primera: bool) -> void:
	if _que >= GOLPE or _v > 0.7 or (primera and acciones.has("sorpresa")):
		_sacudon = 1.0
	elif cuanto > float(m.vida_max) * 0.4 and anim.has_animation("Impacto_fuerte"):
		_una_vez("Impacto_fuerte", DOLOR, 0.04, 1.2, 0.35)
	elif _reloj - _dolio > DUELE_CADA:
		_una_vez("Impacto", DOLOR, 0.04, 1.15)
	else:
		return
	_dolio = _reloj


## Cambió lo que quiere hacer: te vio, te perdió o te ganó.
func _cambio(venia: String, ahora: String) -> void:
	if ahora == "caza":
		_pelea = _reloj
		if venia == "paseo" and _que < GOLPE and not m.ajeno():      # (si ya venía peleando con otro, no se sorprende)
			_hacer("sorpresa", 0.05)
	elif venia == "caza" and ahora != "ko" and not m.replica and _que < GOLPE:      # vuelve a lo suyo
		var j: Node3D = m.jugador
		if j == null or not is_instance_valid(j) or _plano(j.global_position - m.global_position).length() > 16.0:
			return
		if j.get("ko") == true:
			_hacer("gana", 0.15)
		elif randf() < 0.6:
			_hacer("burla", 0.15)


func _animar(delta: float) -> void:
	_debe += delta
	if not _se_ve and m._estado != "ko":
		_debe = minf(_debe, 6.0)
		return
	anim.advance(_debe)
	_debe = 0.0
	if _tam < 0.05 or _muerto >= 0.0:
		return
	_girar_cabeza(delta)
	if _sacudon > 0.01:                                    # el golpe le tira el cuerpo para atrás y vuelve
		var f := _sacudon * _sacudon
		_sacudon = maxf(0.0, _sacudon - delta * 4.5)
		_torcer(_pecho, Vector3.RIGHT, -0.42 * f)
		_torcer(_cabeza, Vector3.RIGHT, 0.55 * f)


## Mira al jugador si lo tiene cerca (menos en los gestos y golpes, que ya traen su mirada).
func _girar_cabeza(delta: float) -> void:
	var quiere := 0.0
	if _que == NADA and _cabeza >= 0 and not (m.replica and _en_pelea() and not m.ajeno()):      # si pelea con otro, no te mira a ti
		var j := _jugador()
		if j != null:
			var d := _plano(j.global_position - m.global_position)
			var a := wrapf(atan2(d.x, d.z) - modelo.rotation.y, -PI, PI)
			if d.length() < (12.0 if _en_pelea() else 5.5) and absf(a) < 2.1:
				quiere = clampf(a, -0.95, 0.95)
	_giro = lerpf(_giro, quiere, 1.0 - exp(-7.0 * delta))
	if absf(_giro) > 0.02:
		_torcer(_cabeza, Vector3.UP, _giro)


## Gira un hueso sobre un eje del cuerpo, encima de lo que hace la animación.
func _torcer(hueso: int, eje: Vector3, angulo: float) -> void:
	if hueso < 0:
		return
	var madre := esq.get_bone_parent(hueso)
	var g := esq.get_bone_global_pose(madre).basis.get_rotation_quaternion() if madre >= 0 else Quaternion.IDENTITY
	esq.set_bone_pose_rotation(hueso, g.inverse() * Quaternion(eje, angulo) * g * esq.get_bone_pose_rotation(hueso))


## Cae con su animación y se va en una nube.
func _morir(delta: float) -> void:
	if _muerto < 0.0:
		_muerto = 0.0
		_soltar()
		_estatua = false
		m._mat.set_shader_parameter("piedra", 0.0)
		m._t_ko = cuanto_cae + 0.5
		_una_vez("Muerte", MUERTE, 0.05, r_muerte)
		_mirar_camara()
		return
	var antes := _muerto
	_muerto += delta
	if antes < cuanto_cae and _muerto >= cuanto_cae:
		_nube(m.global_position + Vector3.UP * 0.25, 12, alto * float(m._escala))
	if _muerto >= cuanto_cae:
		esq.scale = Vector3.ONE * clampf(1.0 - (_muerto - cuanto_cae) / 0.16, 0.001, 1.0)


# ------------------------------------------------------------------ cuánto se ve

## Cuánto mide en la pantalla: de eso sale qué piel se dibuja y cada cuántos cuadros se lo anima.
func _mirar_camara() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null:
		return
	var mide := alto * float(m._escala)
	var p := cam.global_transform.affine_inverse() * (m.global_position + Vector3.UP * mide * 0.5)
	var h := cam.size                                      # alto de lo que la cámara muestra a esa distancia
	if cam.projection == Camera3D.PROJECTION_PERSPECTIVE:
		h = 2.0 * maxf(-p.z, 0.05) * tan(deg_to_rad(cam.fov) * 0.5)
	var visor := get_viewport().get_visible_rect().size
	var r := mide + 0.5
	_se_ve = -p.z > -r and absf(p.y) < h * 0.5 + r and absf(p.x) < h * 0.5 * visor.x / maxf(visor.y, 1.0) + r
	_tam = mide / h
	if not _se_ve:
		_cada = 8
		return
	var cerca := _tam * (1.0 if _calidad < 3 else 0.65)
	_cada = 1 if cerca > 0.065 else (2 if cerca > 0.034 else 4)
	var nivel := 2
	if _tam > float(PIEL_ENTERA[_calidad]) * (0.9 if _nivel == 0 else 1.0):      # con algo de margen: que no salte de una a otra en el borde
		nivel = 0
	elif _tam > float(PIEL_MEDIA[_calidad]) * (0.9 if _nivel == 1 else 1.0):
		nivel = 1
	if _muerto >= 0.0:
		nivel = mini(nivel, 1)                             # la liviana no tiene párpados: quedaría con los ojos abiertos
	if nivel != _nivel:
		_nivel = nivel
		for i in _pieles.size():
			_pieles[i].visible = i == mini(nivel, _pieles.size() - 1)
	var sombra := _calidad < 2 and _tam > 0.03
	if sombra != _con_sombra:
		_poner_sombra(sombra)


func _poner_sombra(si: bool) -> void:
	_con_sombra = si
	for q in _pieles:
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if si else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if _efectos != null:
		_efectos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
