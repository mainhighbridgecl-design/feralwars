extends Node
class_name Lanzador
## Lanza las habilidades activas del jugador (juego/datos/habilidades.json, campo "mecanica").
## - Maná (se recupera 2% por segundo; la Esfinge +10% de máximo y +1 por segundo), enfriamientos por habilidad.
## - Elige objetivos según la forma (círculo, cono, línea, proyectil, área, cadena...), aplica daño, estados,
##   curas, escudos, movimientos, mejoras, invocaciones y trampas, con los tiempos del efecto visual.
## - El aspecto lo pone la receta de cada habilidad (Recetas); este archivo solo hace la mecánica.
## - El mismo motor corre en modo "solo visual" para los lanzamientos de otros jugadores (lo que llega por red):
##   dibuja todo igual pero no hace daño ni mueve a nadie.
## Daño = % del texto × valores()["poder"] × mejora(id) (rango) × mejoras activas; crítico igual que el ataque.

const Elementos := preload("res://juego3d/combate/elementos.gd")
const Ninja := preload("res://juego3d/habilidades/ninja.gd")
const Samurai := preload("res://juego3d/habilidades/samurai.gd")
const Paladin := preload("res://juego3d/habilidades/paladin.gd")
const MuroFuego := preload("res://juego3d/habilidades/muro_fuego.gd")

signal mana_cambiado(actual: int, maximo: int)
signal fallo(slot: int)                       # sin maná, en enfriamiento o sin objetivo: el slot tiembla
signal lanzada(id: String, datos: Dictionary)  # para la red: {x, z, dx, dz, px, pz}

const GolpeArma := preload("res://juego3d/habilidades/golpe_arma.gd")
const Son := preload("res://juego3d/audio/son.gd")
const VEL_PROYECTIL := 16.0
const Razas := preload("res://juego3d/jugador/razas.gd")
const VEL_FLECHA_TENSA := 30.0                # Disparo cargado (como la Q de Varus): la flecha tensada vuela rápido
const PUNTA_FLECHA_TENSA := Vector3(-0.08, 0.9, 0.55)   # punta de la flecha en el cuadro "ataque1" del arco (modelo)
## MANÁ (para que sea un límite para todas las clases, también para los magos):
##   costo  = maná de la habilidad × (1 + nivel / 25)     (×1 a nivel 1, ×2 a nivel 25, ×3 a nivel 50)
##   regeneración = 3 + 0,12 × nivel por segundo (no depende del máximo: más maná es más reserva, no más recarga);
##   en combate (los últimos COMBATE s lanzó, pegó o le pegaron) regenera la mitad.
const REGEN_BASE := 3.0
const REGEN_POR_NIVEL := 0.12
const COMBATE := 4.0
const REGEN_EN_COMBATE := 0.5
const ANCHO_LINEA := 0.8
const RADIO_DEFECTO := 0.4

var jugador: Node3D = null                    # CharacterBody3D del jugador local
var progreso: Progresion = null
var mundo: Node = null                        # Mundo3D (suelo para teletransportes)
var _combate_hasta := 0.0                     # hasta cuándo cuenta como "en combate" (regenera menos maná)
var mana := -1.0
var enfriamientos := {}                       # id -> segundos que faltan
var enfriamiento_total := {}                  # id -> duración total (para el reloj del slot)
var _corte_letal := {}                        # Corte relámpago: instance_id -> hasta cuándo cuenta su golpe que derriba
var mejoras := {}                             # clave -> {valor, hasta}
var _curas := []                              # [cantidad por segundo, hasta, acumulado]
var _invisible_nodo: Node3D = null
var _ninja_cargas := 0                        # Ninja: cargas de velocidad de ataque del ninjatō (ninja.gd)
var _ninja_cargas_hasta := 0.0
var _iaido_resuelto := false
var samurai := {}                             # Samurái (Gato rubio): serie de la katana, guardia, duelo (samurai.gd)
var paladin := {}                             # Paladín (Mastín tibetano): el canto en curso y lo que paga con cada golpe (paladin.gd)
var de_efecto := false                        # el golpe que está entrando viene de otro golpe (sincronia.gd): el Paladín no lo bloquea ni lo devuelve
## Pasivas de grupo (auras): "cerca" = 4 bloques, el radio de Bandera del bando ("aliados cerca").
const CERCA := 4.0
const SIETE_VIDAS_CADA := 180.0               # Gato negro: Siete vidas, una vez cada 3 min
var _auras := {}                              # clave de mejora -> % que dan los aliados cerca (Lealtad, Aura serena, Formación)
var _t_auras := 0.0
var _buen_amigo := false                      # un Golden aliado cerca: +1% de vida por segundo
var _cura_amigo := 0.0
var _formacion := 0                           # aliados cerca que cuentan para Formación (para que brille al subir)
var _siete_hasta := 0.0
var _quieto_desde := 0.0                      # Mano firme (Mau): desde cuándo no me muevo
var _combo_n := 0                             # Combo (Siamés): golpes seguidos
var _combo_hasta := 0.0
var _combo_cuadro := -1
var _combo_m := 1.0
var _trampas_vivas: Array = []                # Cepo y Trampa de humo puestos (Cazador astuto sube el tope)
var _marcado: Node3D = null                   # Sigue el rastro (Beagle): a quién le puse Marcar presa
var _marcado_hasta := 0.0
const QUIETO_MANO_FIRME := 2.0
const COMBO_SEGUIDO := 2.5                    # segundos entre golpes para que sigan contando
const TRAMPAS_BASE := 2
const MARCAR_PRESA := "beagle__marcar_presa"
const VENTANA_REINICIO := 3.0                 # s: el servidor confirma después el KO de un monstruo compartido
var cubierto := {}                            # Cubrir aliado sobre mí: {de: id del Pastor, hasta, pct}
# Habilidades que se cargan manteniendo el botón ("carga" en la mecánica, como la Q de Varus): mientras se tensa,
# {slot, id, h, mec, t, nodo}; al soltar (o al llegar al tope) sale con el alcance y el daño de lo que cargó.
var _tensando := {}
var _canal := {}


func _ahora() -> float:
	return Time.get_ticks_msec() / 1000.0


func _ready() -> void:
	set_process(true)


## Estrena clase (o devolvió la prestada): lo que tenía a medias de la otra se corta y las habilidades nuevas parten listas.
func estrenar_clase() -> void:
	cortar_casteo()
	if not _tensando.is_empty():
		if is_instance_valid(_tensando.get("nodo")):
			_tensando["nodo"].queue_free()
		_tensando = {}
	for k in mejoras:
		mejoras[k]["hasta"] = 0.0                  # se apagan solas en el próximo cuadro
	enfriamientos = {}
	enfriamiento_total = {}
	samurai = {}
	Paladin.callar(self)
	paladin = {}
	_ninja_cargas = 0
	_combo_n = 0
	mana = mana_max()


# ------------------------------------------------------------------ maná y enfriamientos

func mana_max() -> float:
	if progreso == null:
		return 200.0
	return float(progreso.valores()["mana_max"])   # incluye el +10% de la Esfinge (Progresion.bonos_pasivas)


## Maná por segundo ahora (Energía sin fin ×1,15, Esfinge +1, lo de su Inteligencia, Husky ×1,2; la mitad en combate).
func regen_mana() -> float:
	var r := (REGEN_BASE + REGEN_POR_NIVEL * progreso.nivel) * (1.15 if _pasiva("energia_sin_fin") else 1.0)
	r += 1.0 if progreso.raza == "esfinge" else 0.0
	r += float(progreso.valores()["regen_mana"])                             # Inteligencia
	r *= 1.0 + progreso.pct_raza("regen_mana") / 100.0       # Aguante de trineo (Husky)
	if Time.get_ticks_msec() / 1000.0 < _combate_hasta:
		r *= REGEN_EN_COMBATE
	return r


## Costo real de una habilidad (sube con el nivel).
const MULT_COSTO := 1.5      # el maná se gasta más rápido (pedido del dueño, dic 2026)


static func costo_mana(base: float, nivel: int) -> float:
	return roundf(base * MULT_COSTO * (1.0 + nivel / 25.0))


func en_combate() -> void:
	_combate_hasta = Time.get_ticks_msec() / 1000.0 + COMBATE


func _process(delta: float) -> void:
	if progreso == null:
		return
	var mm := mana_max()
	if mana < 0.0:
		mana = mm
	var antes := int(mana)
	var regen := regen_mana()
	if not estasis_activa() and not canalizando():
		mana = minf(mm, mana + regen * delta)
	if int(mana) != antes:
		mana_cambiado.emit(int(mana), int(mm))
	if not _tensando.is_empty():
		_seguir_tension(delta)
	_seguir_casteo()
	_seguir_canal()
	for id in enfriamientos.keys():
		enfriamientos[id] = float(enfriamientos[id]) - delta
		if float(enfriamientos[id]) <= 0.0:
			enfriamientos.erase(id)
	var ahora := _ahora()
	if is_instance_valid(jugador) and jugador is CharacterBody3D \
			and Vector2(jugador.velocity.x, jugador.velocity.z).length() > 0.3:
		_quieto_desde = ahora
	for k in mejoras.keys():
		if float(mejoras[k]["hasta"]) <= ahora:
			mejoras.erase(k)
			_fin_mejora(k)
	_t_auras -= delta
	if _t_auras <= 0.0:
		_t_auras = 0.25
		_actualizar_auras()
	if _buen_amigo and not jugador.ko:
		_cura_amigo += jugador.vida_max() * 0.01 * delta
		if _cura_amigo >= 1.0:
			var nc := int(_cura_amigo)
			_cura_amigo -= nc
			jugador.curar(nc)
	var i := _curas.size() - 1
	while i >= 0:
		var c: Array = _curas[i]
		c[2] = float(c[2]) + float(c[0]) * delta
		if float(c[2]) >= 1.0:
			var n := int(c[2])
			c[2] = float(c[2]) - n
			jugador.curar(n)
		if float(c[1]) <= ahora:
			_curas.remove_at(i)
		i -= 1


## [segundos que faltan, total] del enfriamiento de la activa del slot.
func enfriamiento_slot(slot: int) -> Array:
	var id: String = progreso.activas[slot] if progreso else ""
	if id == "" or not enfriamientos.has(id):
		return [0.0, 1.0]
	return [float(enfriamientos[id]), float(enfriamiento_total.get(id, 1.0))]


# ------------------------------------------------------------------ mejoras activas (buffs)

func mejora_valor(clave: String) -> float:
	var aura := float(_auras.get(clave, 0.0))
	if mejoras.has(clave) and float(mejoras[clave]["hasta"]) > _ahora():
		return float(mejoras[clave]["valor"]) + aura
	return aura


func mult_ataque() -> float:
	return 1.0 + (mejora_valor("velocidad_ataque") + Ninja.vel_cargas(self)) / 100.0


func mult_movimiento() -> float:
	var noche := _pv("gato_de_la_noche") if _pasiva("gato_de_la_noche") and es_de_noche() else 0.0
	var tension := float(_tensando["mec"]["carga"].get("lento", 20)) if not _tensando.is_empty() else 0.0
	var mult := 1.0 + (mejora_valor("velocidad") + noche - tension) / 100.0
	return mult * (float(_canal["mec"].get("movimiento_pct", 50)) / 100.0 if canalizando() else 1.0)


func estasis_activa() -> bool:
	return mejora_valor("estasis") > 0.0


func _revelado() -> bool:
	var e := Estados.si_hay(jugador)
	return e != null and e.revelado()


func _poner_mejoras(m: Dictionary, s: float) -> void:
	for k in m:
		if k == "invisible" and _revelado():
			continue
		mejoras[k] = {"valor": float(m[k]), "hasta": _ahora() + s}
		match k:
			"invisible":
				_ponerse_invisible(true)
			"inderribable":
				jugador.inderribable_hasta = _ahora() + s
			"inmune":
				jugador.inmune_hasta = _ahora() + s


func _fin_mejora(k: String) -> void:
	if k == "invisible":
		_ponerse_invisible(false)


## El ataque básico pasa por aquí: mejoras de daño, primer golpe invisible, veneno, crítico seguro, 2º objetivo.
func al_atacar(obj: Node3D, danio: int) -> int:
	en_combate()
	var d := float(danio)
	d *= 1.0 + mejora_valor("danio") / 100.0
	d *= _combo()
	if mejora_valor("critico") >= 100.0:
		d *= float(progreso.valores()["danio_critico"]) if progreso else 1.5
	if mejora_valor("primer_golpe") > 0.0:
		d *= 1.0 + mejora_valor("primer_golpe") / 100.0
		mejoras.erase("primer_golpe")
		mejoras.erase("invisible")
		_ponerse_invisible(false)
	if mejora_valor("veneno_golpes") > 0.0:
		var e := Estados.de(obj)
		if e:
			e.aplicar("veneno", 4.0, mejora_valor("veneno_golpes") / 100.0 * _poder())
		Kit.estallido(_escena(), obj.global_position + Vector3(0, 1.2, 0), [Color(0.45, 0.85, 0.3), Color(0.65, 0.95, 0.4)], 8, 1.5, 0.6, 0.12, 2.0, 0.6)
	if mejora_valor("objetivos_extra") > 0.0:
		var otro := _mas_cercano(obj.global_position, 2.5, [obj])
		if otro:
			_golpe_directo(otro, int(d))
	if mejoras.has("invisible"):
		mejoras.erase("invisible")
		_ponerse_invisible(false)
	if mejora_valor("cura_golpe") > 0.0:
		jugador.curar(int(jugador.vida_max() * mejora_valor("cura_golpe") / 100.0))
	var em := Estados.si_hay(obj)
	if em:
		d *= em.mult_danio_recibido()
		d *= _cazador_de_almas(em)
		d *= _golpe_al_indefenso(em)
	if mejora_valor("pacto") > 0.0:
		d = Ninja.pacto(self, obj, d)
	d = Paladin.golpe_basico(self, obj, d)
	Samurai.robo(self, d)
	return int(round(d))


## Pasiva del Ninja: +15% de daño a quien tenga un control de estado (sube con su rango).
func _golpe_al_indefenso(est: Estados) -> float:
	if est == null or not est.con_control() or not _pasiva("golpe_al_indefenso"):
		return 1.0
	_brilla("golpe_al_indefenso")
	return 1.0 + _pv("golpe_al_indefenso") / 100.0


## Pasiva de raza del Brujo (Labrador): +10% de daño a quien tenga un control de estado.
func _cazador_de_almas(est: Estados) -> float:
	if est == null or progreso == null or progreso.raza != "labrador" or not est.con_control():
		return 1.0
	_brilla_raza()
	return 1.1


## Brillo de la pasiva de raza (no está en los slots hexagonales).
func _brilla_raza() -> void:
	var ahora := _ahora()
	if float(_ultimo_brillo.get("__raza", 0.0)) > ahora - 1.0:
		return
	_ultimo_brillo["__raza"] = ahora
	Recetas.brillo_pasiva(jugador, str(progreso.pasiva_raza().get("icono", "")))


## ¿Es un hechizo de la rama Sombra? (Oscuridad profunda)
func _de_sombra(id: String) -> bool:
	return id in ["labrador__orbe_sombrio", "labrador__garras_del_abismo", "labrador__eclipse"]


## El daño que recibe el jugador pasa por aquí: invulnerable, esquive, bloqueo, defensa, escudo, sin KO.
## fisico: golpe físico (los de los monstruos y el ataque básico de otro jugador; no las habilidades de un jugador).
## no_esquiva: el que pegó tiene Peso pesado (Mastín): sin esquivas (las de azar, Kawarimi ni el esquive guardado).
## precision: nivel + Destreza del jugador que pega (-1 = monstruo: sale de su nivel), contra mi esquive (nivel + Agilidad).
## critico: no se esquiva, salvo con el esquive perfecto.
func al_recibir(danio: int, de: Node3D = null, fisico := true, no_esquiva := false, precision := -1.0, critico := false) -> int:
	en_combate()
	var d := float(danio)
	var cabeza := jugador.global_position + Vector3(0, 2.3, 0)
	if mejora_valor("invulnerable") > 0.0:
		return 0
	# Samurái: Guardia de acero (y Mente en calma recuerda el golpe)
	d = Samurai.al_recibir(self, d)
	if d <= 0.0:
		return 0
	# Ninja: Kawarimi esquiva el primer golpe físico
	if mejora_valor("kawarimi") > 0.0 and fisico and not no_esquiva:
		Ninja.kawarimi(self, de)
		return 0
	if mejora_valor("iaido") > 0.0 and (de == null or _plano(de.global_position - jugador.global_position).length() <= 3.5):
		Ninja.iaido_contra(self, de)
		return 0
	if mejora_valor("esquivar_proximo") > 0.0 and not no_esquiva:
		mejoras.erase("esquivar_proximo")
		Kit.texto(_escena(), cabeza, "¡Esquivado!", Color(1, 1, 1), 48)
		Kit.destello(_escena(), jugador.global_position + Vector3(0, 1, 0), Color(1, 1, 1, 0.7), 1.4, 0.2)
		return 0
	if mejora_valor("esquivar") > 0.0 and not no_esquiva and randf() < mejora_valor("esquivar") / 100.0:
		Kit.texto(_escena(), cabeza, "¡Esquivado!", Color(1, 1, 1), 48)
		return 0
	if progreso and progreso.raza == "siames" and not no_esquiva and randf() < 0.08:
		Kit.texto(_escena(), cabeza, "¡Esquivado!", Color(1, 1, 1), 48)
		return 0
	# Suerte: esquive perfecto, que la Destreza del que pega no baja
	if progreso and fisico and not no_esquiva and randf() < float(progreso.valores()["esquive_perfecto"]):
		Kit.texto(_escena(), cabeza, "¡Esquive perfecto!", Color(1.0, 0.95, 0.6), 48)
		return 0
	# Agilidad: esquive contra golpes físicos (la Destreza del que pega lo baja)
	if precision < 0.0 and progreso:
		var n := Progresion.nivel_de_monstruo(de)
		precision = Progresion.esquive_monstruo(n if n > 0 else progreso.nivel)
	if progreso and fisico and not no_esquiva and not critico and randf() < Progresion.prob_esquivar(float(progreso.valores()["esquive"]), precision):
		Kit.texto(_escena(), cabeza, "¡Esquivado!", Color(1, 1, 1), 48)
		return 0
	# Paladín: Fe, Aldabazo, la tranca y el Refugio (este también cubre a sus aliados)
	d = Paladin.al_recibir(self, d, de, de_efecto)
	if d <= 0.0:
		return 0
	d *= 1.0 - mejora_valor("bloqueo") / 100.0
	if _pasiva("bloqueo") and randf() < _pv("bloqueo") / 100.0:
		d *= 0.5
		_brilla("bloqueo")
		Son.ef("bloqueo", jugador.global_position + Vector3(0, 1, 0))
	d *= 1.0 - mejora_valor("defensa") / 200.0
	if mejora_valor("bloqueo") > 0.0:
		Son.ef("bloqueo", jugador.global_position + Vector3(0, 1, 0))
		Kit.estallido(_escena(), jugador.global_position + Vector3(0, 1.2, 0) + _frente() * 0.9,
				[Color(1, 0.9, 0.5), Color(1, 1, 1)], 10, 3.0, 0.3, 0.1)
	var e := Estados.si_hay(jugador)
	if e:
		d = e.absorber(d)
	if mejora_valor("sin_ko") > 0.0 and jugador.vida >= 0.0 and d >= jugador.vida:
		d = maxf(0.0, jugador.vida - 1.0)
	return int(round(d))


func _ponerse_invisible(si: bool) -> void:
	jugador.invisible = si
	if is_instance_valid(jugador.get("vivo")) and jugador.vivo._se_borra:      # el gato negro con esqueleto se borra solo (personaje_vivo.gd)
		return
	jugador.modelo.visible = not si
	if si:
		if is_instance_valid(_invisible_nodo):
			_invisible_nodo.queue_free()
		_invisible_nodo = Recetas.cuerpo_invisible(jugador)
	else:
		if is_instance_valid(_invisible_nodo):
			_invisible_nodo.queue_free()
		_invisible_nodo = null


# ------------------------------------------------------------------ pasivas equipadas (las que actúan en un momento)

var _hechizos := 0
var _ultimo_brillo := {}


func _pasiva(slug: String) -> bool:
	if progreso == null:
		return false
	for id in progreso.pasivas:
		if str(id).ends_with("__" + slug):
			return true
	return false


## Número de la pasiva equipada según su rango (Progresion.PASIVAS_RANGO): 0 si no la tiene puesta.
func _pv(slug: String, clave := "a") -> float:
	return progreso.pasiva(slug, clave) if progreso else 0.0


## Mejora de rango (1,0..1,6) de la pasiva equipada con ese nombre; 0 si no la tiene.
func _mult_pasiva(slug: String) -> float:
	if progreso == null:
		return 0.0
	for id in progreso.pasivas:
		if str(id).ends_with("__" + slug):
			return progreso.mejora(str(id))
	return 0.0


## Lo que manda el servidor por una pasiva de otro (Aura serena, Corriente): la mejora de su rango. Un servidor
## viejo manda true (= rango 1); false, null o 0, que no la tiene.
static func _mult_red(x) -> float:
	if x is bool:
		return 1.0 if x else 0.0
	if x is float or x is int:
		return clampf(float(x), 0.0, Progresion.mejora_de_rango(Progresion.RANGO_MAX))
	return 0.0


## La pasiva actuó: su icono hexagonal brilla un instante sobre la cabeza (como mucho una vez por segundo).
func _brilla(slug: String) -> void:
	var ahora := _ahora()
	if float(_ultimo_brillo.get(slug, 0.0)) > ahora - 1.0:
		return
	_ultimo_brillo[slug] = ahora
	for id in progreso.pasivas:
		if str(id).ends_with("__" + slug):
			Recetas.brillo_pasiva(jugador, str(progreso.habilidad(id).get("icono", "")))
			return


# ------------------------------------------------------------------ pasivas de grupo y de momento

## Cada 0,25 s mira a los aliados cerca (CERCA bloques, sin KO):
## - Lealtad (raza del Pastor alemán): a sus aliados cerca, +5% defensa y +5% daño.
## - Aura serena (Angora, equipada): a sus aliados cerca, +8% defensa (× la mejora de su rango).
## - Formación (Pastor, equipada): +3% defensa por cada aliado cerca (hasta +15%), × la mejora de su rango.
## - Buen amigo (raza del Golden): sus aliados cerca recuperan 1% de vida por segundo.
## - Nariz de oro (raza del Beagle): los enemigos invisibles cerca se ven y se les puede apuntar.
## Las auras de varios del mismo tipo no se suman (dos Pastores cerca dan +5%, no +10%).
func _actualizar_auras() -> void:
	if jugador == null or not is_instance_valid(jugador):
		return
	var yo := jugador.global_position
	var lealtad := false
	var serena := 0.0                          # mejora de rango del Angora con Aura serena más alto cerca
	var amigo := false
	var cerca := 0
	for o in get_tree().get_nodes_in_group("aliado_combate"):
		if o == jugador or not is_instance_valid(o) or o.get("ko") == true:
			continue
		if _plano((o as Node3D).global_position - yo).length() > CERCA:
			continue
		cerca += 1
		var rz := str(o.get("raza")).trim_prefix("gato_").trim_prefix("perro_")
		lealtad = lealtad or rz == "pastor_aleman"
		amigo = amigo or rz == "golden_retriever"
		serena = maxf(serena, _mult_red(o.get("aura_serena")))
	var a := {}
	var defensa := 0.0
	if lealtad:
		defensa += 5.0
		a["danio"] = 5.0
	if serena > 0.0:
		defensa += Progresion.valor_pasiva_en("aura_serena", 1) * serena
	if _pasiva("formacion") and cerca > 0:
		defensa += minf(_pv("formacion", "b"), _pv("formacion") * cerca)
		if cerca > _formacion:
			_brilla("formacion")
	_formacion = cerca
	if defensa > 0.0:
		a["defensa"] = defensa
	_auras = a
	_buen_amigo = amigo
	if progreso != null and progreso.raza == "beagle":
		for o in get_tree().get_nodes_in_group("objetivo_combate"):
			if is_instance_valid(o) and "visto" in o:
				var ve: bool = o.get("invisible") == true and _plano((o as Node3D).global_position - yo).length() <= CERCA
				if ve and o.get("visto") != true:
					_brilla_raza()
				o.set("visto", ve)


## Gato negro (Siete vidas): un golpe que me dejaría KO me deja con 1 de vida, una vez cada 3 min.
## Devuelve si se usó ahora. Contra monstruos lo decide este cliente; en PvP, el servidor (siete_vidas_usada).
func usar_siete_vidas() -> bool:
	if progreso == null or progreso.raza != "gato_negro" or _ahora() < _siete_hasta:
		return false
	siete_vidas_usada()
	return true


func siete_vidas_usada() -> void:
	_siete_hasta = _ahora() + SIETE_VIDAS_CADA
	Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "¡Siete vidas!", Color(0.8, 0.6, 1.0), 52)
	_brilla_raza()


## Derroté a un enemigo (monstruo, bot o jugador). Hijo del Nilo (Mau egipcio): recupero 2% de vida.
## Sigue el rastro (Beagle): si era el que marqué con Marcar presa, Marcar presa queda lista otra vez.
func al_derrotar_enemigo(o: Node3D = null) -> void:
	if o != null and o.has_method("es_jugador_red") and jugador.get("vivo") != null and is_instance_valid(jugador.vivo):
		jugador.vivo.siente("gana")                       # a otro jugador; lo de los monstruos se lo cuenta monstruo3d.gd a todos los que peleaban
	if o != null and o == _marcado and _ahora() <= _marcado_hasta and _pasiva("sigue_el_rastro"):
		enfriamientos.erase(MARCAR_PRESA)
		_marcado = null
		_brilla("sigue_el_rastro")
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "¡Mira telescópica lista!", Color(1.0, 0.55, 0.5), 38)
	if not _pasiva("hijo_del_nilo") or jugador.ko:
		return
	var n := int(jugador.vida_max() * _pv("hijo_del_nilo") / 100.0)
	jugador.curar(n)
	Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "+%d" % n, Color(0.5, 1.0, 0.5), 44)
	_brilla("hijo_del_nilo")


## Es de noche en el mundo (lo pone el ciclo de día y noche: juego3d/ambiente/ciclo_dia_noche.gd).
static func es_de_noche() -> bool:
	return bool(Engine.get_meta("noche", false))


## Crítico extra de las pasivas (0..1): Mano firme (Mau, quieto 2 s) y Gato de la noche (de noche).
## Lo usan las habilidades (_calcular) y el ataque básico (jugador3d._tirar_danio).
func critico_pasivas() -> float:
	var c := 0.0
	if _pasiva("mano_firme") and _ahora() - _quieto_desde >= QUIETO_MANO_FIRME:
		c += _pv("mano_firme") / 100.0
		_brilla("mano_firme")
	if _pasiva("gato_de_la_noche") and es_de_noche():
		c += _pv("gato_de_la_noche", "b") / 100.0
		_brilla("gato_de_la_noche")
	return c


## Combo (Siamés): cada golpe seguido (menos de 2,5 s del anterior) suma +3% de daño, hasta +30%. Los golpes de
## un mismo instante (una habilidad que pega a varios) cuentan como uno.
func _combo() -> float:
	if not _pasiva("combo"):
		return 1.0
	var cuadro := Engine.get_process_frames()
	if cuadro == _combo_cuadro:
		return _combo_m
	_combo_cuadro = cuadro
	var ahora := _ahora()
	if ahora > _combo_hasta:
		_combo_n = 0
	_combo_m = 1.0 + minf(_pv("combo", "b"), _pv("combo") * _combo_n) / 100.0
	_combo_n += 1
	_combo_hasta = ahora + COMBO_SEGUIDO
	if _combo_n > 1:
		_brilla("combo")
	return _combo_m


## Botín y oro de más (Manos rápidas, Gato negro): 0,15 = +15%. El oro en línea lo suma el servidor.
func botin_extra() -> float:
	return _pv("manos_rapidas") / 100.0 if _pasiva("manos_rapidas") else 0.0


## Corriente (Golden): al curar, el curado gana +10% velocidad 3 s (m = mejora del rango del que cura).
func corriente(m := 1.0) -> void:
	var activa := mejoras.has("velocidad") and float(mejoras["velocidad"]["hasta"]) > _ahora()
	var pct := Progresion.valor_pasiva_en("corriente", 1) * m
	mejoras["velocidad"] = {"valor": maxf(pct, float(mejoras["velocidad"]["valor"]) if activa else 0.0),
			"hasta": maxf(_ahora() + 3.0, float(mejoras["velocidad"]["hasta"]) if activa else 0.0)}


## Mi cura (a mí) con Corriente equipada.
func _corriente_propia(mec: Dictionary) -> void:
	if (mec.has("cura") or mec.has("cura_s")) and _pasiva("corriente"):
		corriente(_mult_pasiva("corriente"))
		_brilla("corriente")


## La habilidad con lo que le cambian mis pasivas. Raíces (Golden): Tótem de vida dura 3 s más.
func mec_con_pasivas(id: String, mec: Dictionary) -> Dictionary:
	if id == "golden_retriever__totem_de_vida" and _pasiva("raices"):
		mec = mec.duplicate()
		mec["duracion"] = float(mec.get("duracion", 0.0)) + _pv("raices")
		_brilla("raices")
	return mec


## Cubrir aliado del Pastor sobre mí: de cada golpe, su parte (pct) se la lleva él. Devuelve lo que me queda.
## Solo contra monstruos: en PvP el servidor reparte el golpe (otro.cubierto).
func repartir_cubierto(final: int) -> int:
	if cubierto.is_empty() or float(cubierto["hasta"]) <= _ahora() or final <= 1:
		return final
	var pastor: Node3D = null
	for o in get_tree().get_nodes_in_group("aliado_combate"):
		if is_instance_valid(o) and str(o.get("id")) == str(cubierto["de"]) and o.get("ko") != true:
			pastor = o
	if pastor == null or _plano(pastor.global_position - jugador.global_position).length() > float(cubierto.get("lejos", 2.0 * CERCA)):
		return final
	var parte := int(final * float(cubierto["pct"]) / 100.0)
	if parte <= 0:
		return final
	Red.cubrir(str(cubierto["de"]), parte)
	return final - parte


# ------------------------------------------------------------------ lanzar

## Lanza la activa del slot (0..3). Devuelve si se lanzó (o si empezó a castearla); si no, el slot tiembla.
## Las que tienen "casteo" en su mecánica (las de los magos) primero se castean (_empezar_casteo): el maná y el
## enfriamiento se gastan al soltarla, y si el casteo se corta no se gasta nada. Lo acorta la Destreza.
func lanzar_slot(slot: int) -> bool:
	if progreso == null:
		return false
	var id: String = progreso.activas[slot]
	if canalizando():
		return false
	if casteando():
		if id != str(_casteo.get("id", "")):
			fallo.emit(slot)                    # casteando otra: no se puede lanzar nada más
		return false
	if not _puede_lanzar(slot, id):
		fallo.emit(slot)
		Son.ef("ui_error")
		return false
	if _tensando.size() > 0:
		return false                           # ya está tensando otra
	var mec: Dictionary = progreso.habilidad(id).get("mecanica", {})
	if mec.has("arma") and jugador.has_method("poner_modo_arma"):
		# Beagle: el arma toma la forma de la rama de la habilidad (escopeta, pistolas o fusil) y así queda el básico
		jugador.poner_modo_arma("" if str(mec["arma"]) == "escopeta" else str(mec["arma"]))
	var elem := str(progreso.habilidad(id).get("elemento", ""))
	if elem != "" and jugador.has_method("poner_elemento"):
		jugador.poner_elemento(elem)               # clases de magia: el golpe básico queda con el elemento de la última habilidad
	var segundos := progreso.tiempo_casteo(float(mec.get("casteo", 0.0)))
	if segundos > 0.0:
		_empezar_casteo(slot, id, mec, segundos)
		return true
	_soltar(slot, id)
	return true


## ¿Se puede lanzar ahora la activa `id` del slot? (maná, enfriamiento, estados y lo que pida la habilidad)
func _puede_lanzar(slot: int, id: String) -> bool:
	if estasis_activa():
		return false
	if id == "" or progreso.activas[slot] != id or jugador.ko or jugador.control_externo or not jugador.puede_atacar_estados:
		return false
	var h := progreso.habilidad(id)
	var mec: Dictionary = h.get("mecanica", {})
	if mec.get("mejora", {}).has("invisible") and _revelado():
		return false
	var costo := costo_mana(float(h.get("mana", 0)), progreso.nivel)
	if mec.get("canal_mantenido", false):
		costo = mana_max() * float(mec["mana_pct_s"]) * float(mec["cada"]) / 100.0
	if enfriamientos.has(id) or mana < costo or mec.is_empty():
		return false
	if mec.has("revive") and _aliado_ko(float(mec.get("alcance", 5))) == null:
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "No hay aliados KO cerca", Color(1, 0.6, 0.55), 40)
		return false
	if mec.has("duelo") and _mas_cercano(jugador.global_position, float(mec.get("alcance", 6)) + 0.5, [], jugador) == null:
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "No hay a quién retar", Color(1, 0.6, 0.55), 40)
		return false
	return true


## Gasta el maná, pone el enfriamiento y la lanza (ya revisada con _puede_lanzar).
func _soltar(slot: int, id: String) -> void:
	var h := progreso.habilidad(id)
	var mec: Dictionary = h.get("mecanica", {})
	var costo := costo_mana(float(h.get("mana", 0)), progreso.nivel)
	en_combate()
	if mec.get("canal_mantenido", false):
		_empezar_canal(slot, id, h, mec)
		return
	if mec.has("carga"):
		mana -= costo
		mana_cambiado.emit(int(mana), int(mana_max()))
		if jugador.has_method("desmontar"):
			jugador.desmontar()
			jugador.marcar_combate()
		_empezar_tension(slot, id, h, mec)
		return
	if _pasiva("sobrecarga"):
		_hechizos += 1
		if _hechizos > int(_pv("sobrecarga")):
			_hechizos = 0
			costo = 0.0
			_brilla("sobrecarga")
	mana -= costo
	mana_cambiado.emit(int(mana), int(mana_max()))
	var enf := maxf(1.0, float(h.get("enfriamiento", 1)) + progreso.enfriamiento_extra(id))   # mejoras del árbol
	if _pasiva("siete_oficios"):
		enf *= 0.9
	if _pasiva("disciplina") and (id.ends_with("__silbato") or id.ends_with("__persecucion")):
		enf *= 1.0 - _pv("disciplina") / 100.0
		_brilla("disciplina")
	enfriamientos[id] = enf
	enfriamiento_total[id] = enf
	if jugador.has_method("desmontar"):
		jugador.desmontar()                    # usar una habilidad baja de la montura
		jugador.marcar_combate()
	mec = mec_con_pasivas(id, mec)
	var ctx := ejecutar(jugador, id, mec, false)
	_tras_lanzar_ninja(id, mec)
	Samurai.al_lanzar(self, id, mec, ctx)
	Paladin.al_lanzar(self, id, mec, ctx)


# ------------------------------------------------------------------ casteo (las habilidades de los magos se castean antes de salir)

## Carga en curso: {slot, id, mec, total, hasta, efectos}. Vacío = no está cargando nada.
var _casteo := {}
const CORTA_SI_SE_MUEVE := 0.3                 # m/s en el suelo: caminar corta la carga

signal casteo_empezado(id: String, segundos: float)   # para la red: los demás lo ven cargar
signal casteo_cortado(id: String)


func casteando() -> bool:
	return not _casteo.is_empty()


## [segundos que faltan, total, nombre, color] de la carga en curso (barra del HUD); total 0 si no carga nada.
func casteo_estado() -> Array:
	if _casteo.is_empty():
		return [0.0, 0.0, "", Color.WHITE]
	var id := str(_casteo["id"])
	return [maxf(0.0, float(_casteo["hasta"]) - _ahora()), float(_casteo["total"]),
			str(progreso.habilidad(id).get("nombre", "")) if progreso else "", color_carga(id, _casteo["mec"])]


func _empezar_casteo(slot: int, id: String, mec: Dictionary, segundos: float) -> void:
	if jugador.has_method("desmontar"):
		jugador.desmontar()                    # cargar una habilidad baja de la montura
		jugador.marcar_combate()
	en_combate()
	_casteo = {"slot": slot, "id": id, "mec": mec, "total": segundos, "hasta": _ahora() + segundos,
		"efectos": mostrar_carga(jugador, id, mec, segundos)}
	casteo_empezado.emit(id, segundos)


## Corta la carga sin gastar nada (se movió, lo aturdieron, cayó o se bajó la habilidad del slot).
func cortar_casteo(motivo := "") -> void:
	if _casteo.is_empty():
		return
	var id := str(_casteo["id"])
	var slot := int(_casteo["slot"])
	quitar_carga(jugador, _casteo.get("efectos", []))
	_casteo = {}
	casteo_cortado.emit(id)
	fallo.emit(slot)
	if motivo != "" and is_instance_valid(jugador):
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), motivo, Color(1, 0.6, 0.55), 40)


func _seguir_casteo() -> void:
	if _casteo.is_empty():
		return
	var id := str(_casteo["id"])
	var slot := int(_casteo["slot"])
	if not is_instance_valid(jugador) or jugador.ko:
		cortar_casteo()
		return
	if jugador.control_externo or not jugador.puede_atacar_estados:
		cortar_casteo("Casteo cortado")
		return
	if jugador is CharacterBody3D and Vector2(jugador.velocity.x, jugador.velocity.z).length() > CORTA_SI_SE_MUEVE:
		cortar_casteo("Te moviste: casteo cortado")
		return
	if progreso.activas[slot] != id:
		cortar_casteo()
		return
	if _ahora() < float(_casteo["hasta"]):
		return
	var efectos: Array = _casteo.get("efectos", [])
	_casteo = {}
	quitar_carga(jugador, efectos, false)
	if _puede_lanzar(slot, id):
		_soltar(slot, id)
	else:
		casteo_cortado.emit(id)
		fallo.emit(slot)
		Son.ef("ui_error")


## Lo que se ve mientras alguien carga (el jugador local o uno remoto): la pose de lanzar con el arma arriba, un
## aura del color de la habilidad que lo envuelve y un círculo en el suelo. Devuelve los efectos (para quitarlos).
## elemento: el de la habilidad (para los remotos, que no son de mi raza); "" = se busca en mi árbol.
func mostrar_carga(quien: Node3D, id: String, mec: Dictionary, segundos: float, elemento := "") -> Array:
	if not is_instance_valid(quien):
		return []
	var c := color_carga(id, mec, elemento)
	var claro := c.lerp(Color.WHITE, 0.45)
	if quien.has_method("animar_golpe"):
		quien.animar_golpe(segundos, 1, segundos + 0.4, true)      # cuadro de preparación hasta soltarla
	if Recetas.RecetasEsfinge.tiene(id) and Recetas.con_esqueleto(id, quien):      # el Esfinge con esqueleto hace el gesto de ese hechizo y lo junta en la mano o en el bastón
		quien.vivo.cargar(id, segundos)
		Recetas.RecetasEsfinge.cargar(quien, id, segundos)
		Son.ef("hab_cargar", quien.global_position + Vector3(0, 1, 0), -6.0)
		return []
	if Recetas.RecetasAngora.tiene(id, quien):             # y el Angora, sus milagros
		quien.vivo.cargar(id, segundos)
		Recetas.RecetasAngora.cargar(quien, id, segundos)
		return []
	if Recetas.RecetasBrujo.tiene(id, quien):             # una sola receta visual por hechizo del Brujo
		if quien.get("vivo") != null and is_instance_valid(quien.vivo):
			if Recetas.RecetasLabrador.es_el(quien):
				quien.vivo.cargar(id, segundos)          # conserva su animación original
			else:
				quien.vivo.cantar(id, segundos, c)
		return Recetas.RecetasBrujo.cargar(_escena(), quien, id, segundos, c)
	if Recetas.RecetasBeagle.tiene(id, quien):             # y el Beagle, que apunta con el rifle
		quien.vivo.cantar(id, segundos, c)
		Recetas.RecetasBeagle.cargar(quien, id, segundos, self, mec)
		return []
	if quien.get("vivo") != null and is_instance_valid(quien.vivo):
		quien.vivo.cantar(id, segundos, c)
	var efectos := []
	if Recetas.RecetasGoldenClases.es_el(quien):
		efectos = Recetas.RecetasGoldenClases.carga(_escena(), quien, segundos, c)
	elif Recetas.RecetasGoldenHembraClases.es_ella(quien):
		efectos = Recetas.RecetasGoldenHembraClases.carga(_escena(), quien, segundos, c)
	elif Recetas.RecetasLabradorLuna.es_el(quien):
		efectos = Recetas.RecetasLabradorLuna.carga(_escena(), quien, segundos, c)
	elif Recetas.RecetasHuskyClases.es_el(quien):
		efectos = Recetas.RecetasHuskyClases.carga(_escena(), quien, segundos, c)
	else:
		efectos.append(Kit.aura(quien, [c, claro, Color(1, 1, 1, 0.9)], segundos, 0.75, 2.3, 0.035, 0.11))
		var pie := quien.global_position + Vector3(0, 0.06, 0)
		efectos.append(Kit.marca_suelo(_escena(), pie, 1.1, Color(c.r, c.g, c.b, 0.55), segundos, "circulo", true, 2.0))
	Son.ef("hab_cargar", quien.global_position + Vector3(0, 1, 0), -6.0)
	return efectos


## Quita lo que puso mostrar_carga (cortada: también vuelve a la pose normal).
func quitar_carga(quien: Node3D, efectos: Array, cortada := true) -> void:
	for e in efectos:
		if is_instance_valid(e) and e is Node:
			(e as Node).queue_free()
	if cortada and is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo):
		quien.vivo.dejar_de_cantar()
	if cortada and is_instance_valid(quien) and quien.get("_hab") != null:
		quien.set("_hab", [-100.0, 0.2, 1, 0.3])
		if quien.get("vivo") != null and is_instance_valid(quien.vivo):
			quien.vivo.cortar_carga()
			Recetas.RecetasEsfinge.cortar(quien)


## Color de la carga: el del elemento de la habilidad (o el de su efecto de arma).
func color_carga(id: String, mec: Dictionary, elemento := "") -> Color:
	var elem := elemento
	if elem == "" and progreso:
		elem = str(progreso.habilidad(id).get("elemento", ""))
	if elem != "":
		return Elementos.color(elem)
	return GolpeArma.color(id, mec)


# ------------------------------------------------------------------ cargar manteniendo apretado (Disparo cargado)

## Empieza a tensar: el gato levanta el arco con la flecha brillando y camina más lento.
func _empezar_tension(slot: int, id: String, h: Dictionary, mec: Dictionary) -> void:
	# el gato se queda con el arco tensado (cuadro "ataque1": el arco en la izquierda, la flecha entre las dos manos,
	# herramientas/personajes_v2.py POSES_DOS_MANOS) y la punta de la flecha brilla cada vez más; puede caminar, más lento
	jugador.pose_forzada = Razas.CUADRO_ATAQUE1
	var brillo := Kit.cubo(Color(0.6, 1.0, 0.55, 0.6), 0.3)
	jugador.modelo.add_child(brillo)
	brillo.position = PUNTA_FLECHA_TENSA
	if Recetas.con_esqueleto(id, jugador):               # el Mau egipcio con esqueleto tensa de verdad: en vez del cubito, el viento que se junta en su flecha
		brillo.mesh = null
		brillo.add_child(Recetas.RecetasMau.tension(jugador))
	_tensando = {"slot": slot, "id": id, "h": h, "mec": mec, "t": 0.0, "nodo": brillo, "brillo": brillo, "lleno": false}
	Son.ef("hab_cargar", jugador.global_position, -2.0, 0.8)


## Cuánto cargó (0..1) y el alcance y el % que tendría si se soltara ahora.
func _carga_actual() -> Array:
	var c: Dictionary = _tensando["mec"]["carga"]
	var f := clampf(float(_tensando["t"]) / float(c.get("max", 1.5)), 0.0, 1.0)
	var mec: Dictionary = _tensando["mec"]
	var alcance := lerpf(float(c.get("alcance_min", 7)), float(mec.get("alcance", 15)), f)
	var pct := lerpf(float(c.get("pct_min", 120)), float(mec.get("pct", 260)), f)
	return [f, alcance, pct]


## Cada cuadro mientras se tensa (lo llama _process).
func _seguir_tension(delta: float) -> void:
	if not is_instance_valid(jugador) or jugador.ko or jugador.control_externo or not jugador.puede_atacar_estados:
		_cancelar_tension()
		return
	_tensando["t"] = float(_tensando["t"]) + delta
	var c: Dictionary = _tensando["mec"]["carga"]
	var v := _carga_actual()
	var f: float = v[0]
	var d: Vector3 = jugador.frente_modelo()
	var pecho: Vector3 = jugador.global_position + Vector3(0, 1.1, 0) + d * 0.6
	var brillo: MeshInstance3D = _tensando["brillo"]
	brillo.scale = Vector3.ONE * (0.15 + 0.5 * f + 0.06 * sin(float(_tensando["t"]) * 40.0))
	if f >= 1.0 and not _tensando["lleno"]:
		_tensando["lleno"] = true                          # carga completa: destello y sonido
		if brillo.mesh != null:                            # el Mau con esqueleto trae su propio destello (recetas_mau.gd)
			Kit.destello(_escena(), pecho + d * 0.9, Color(0.8, 1.0, 0.7, 0.9), 1.2, 0.2)
		Son.ef("ui_punto", jugador.global_position, -4.0, 1.4)
	if float(_tensando["t"]) >= float(c.get("tope", 4.0)):
		soltar_slot(int(_tensando["slot"]))               # no se puede tener tensado para siempre: sale sola


## Soltó el botón (o la tecla): sale la flecha con lo que cargó y empieza el enfriamiento.
func soltar_slot(slot: int) -> void:
	if canalizando() and int(_canal["slot"]) == slot:
		_fin_canal()
		return
	if _tensando.is_empty() or int(_tensando["slot"]) != slot:
		return
	var v := _carga_actual()
	var id: String = _tensando["id"]
	var h: Dictionary = _tensando["h"]
	var mec: Dictionary = (_tensando["mec"] as Dictionary).duplicate(true)
	_quitar_visual_tension()
	mec["alcance"] = v[1]
	mec["pct"] = v[2]
	mec["retraso"] = 0.0
	var enf := maxf(1.0, float(h.get("enfriamiento", 1)) + progreso.enfriamiento_extra(id))
	if _pasiva("siete_oficios"):
		enf *= 0.9
	enfriamientos[id] = enf
	enfriamiento_total[id] = enf
	en_combate()
	mec = mec_con_pasivas(id, mec)
	ejecutar(jugador, id, mec, false)


# Una pulsación inicia el canal; cada pulso se paga por separado. Soltarlo no programa golpes futuros.
func canalizando() -> bool:
	return not _canal.is_empty()


func _empezar_canal(slot: int, id: String, h: Dictionary, mec: Dictionary) -> void:
	jugador.desmontar()
	jugador.marcar_combate()
	jugador._t_ataque = 0.0
	jugador._soltar_pendiente = false
	jugador._golpes_pendientes.clear()
	_canal = {"slot": slot, "id": id, "h": h, "mec": mec_con_pasivas(id, mec), "paso": 0,
		"siguiente": _ahora() + float(mec["cada"]), "vence": _ahora() + float(mec["duracion"]) + 0.1}
	lanzada.emit(id, {"canal": "inicio"})


func _fin_canal() -> void:
	if not canalizando():
		return
	var id: String = _canal["id"]
	var enf := maxf(1.0, float(_canal["h"]["enfriamiento"]) + progreso.enfriamiento_extra(id))
	_canal = {}
	enfriamientos[id] = enf
	enfriamiento_total[id] = enf
	lanzada.emit(id, {"canal": "fin"})


func _seguir_canal() -> void:
	if not canalizando():
		return
	var id: String = _canal["id"]
	if not is_instance_valid(jugador) or jugador.ko or jugador.control_externo or not jugador.puede_atacar_estados \
			or estasis_activa() or progreso.activas[int(_canal["slot"])] != id:
		_fin_canal()
		return
	var mec: Dictionary = _canal["mec"]
	if _ahora() > float(_canal["vence"]):
		_fin_canal()
		return
	if _ahora() < float(_canal["siguiente"]):
		return
	var costo := mana_max() * float(mec["mana_pct_s"]) * float(mec["cada"]) / 100.0
	if mana < costo:
		_fin_canal()
		return
	mana -= costo
	mana_cambiado.emit(int(mana), int(mana_max()))
	en_combate()
	var paso := int(_canal["paso"]) + 1
	_canal["paso"] = paso
	_canal["siguiente"] = maxf(float(_canal["siguiente"]) + float(mec["cada"]), _ahora() + float(mec["cada"]) - 0.05)
	var dir: Vector3 = jugador.frente_modelo()
	var pos: Vector3 = jugador.global_position
	lanzada.emit(id, {"canal":"pulso", "paso":paso, "x":pos.x, "z":pos.z, "dx":dir.x, "dz":dir.z})
	pulso_canal(jugador, id, mec, dir, false)
	if paso >= int(mec["golpes"]):
		_fin_canal()


func pulso_canal(quien: Node3D, id: String, mec: Dictionary, dir: Vector3, solo: bool) -> void:
	if not is_instance_valid(quien):
		return
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else _frente_de(quien)
	var ctx := {"id":id, "mec":mec, "quien":quien, "desde":quien.global_position, "dir":dir,
		"punto":quien.global_position + dir * float(mec["alcance"]), "principal":null,
		"escena":_escena(), "solo_visual":solo, "lanzador":self, "t_impacto":0.0, "objetivos":[], "color":Color.WHITE}
	Recetas.dibujar(id, ctx)
	if not solo:
		_golpear_varios(ctx, _en_cono(quien.global_position, dir, float(mec["alcance"]), float(mec["angulo"]), quien),
			float(mec["pct"]))


## Lo aturdieron o quedó KO mientras tensaba: se pierde el tiro (el maná ya se gastó).
func _cancelar_tension() -> void:
	if _tensando.is_empty():
		return
	var id: String = _tensando["id"]
	var h: Dictionary = _tensando["h"]
	_quitar_visual_tension()
	var enf := maxf(1.0, float(h.get("enfriamiento", 1)) * 0.5)
	enfriamientos[id] = enf
	enfriamiento_total[id] = enf


func _quitar_visual_tension() -> void:
	if is_instance_valid(jugador):
		jugador.pose_forzada = -1
	var nodo = _tensando.get("nodo")
	if nodo != null and is_instance_valid(nodo):
		(nodo as Node).queue_free()
	_tensando = {}


## Cuántos segundos lleva tensando; -1 si no está en eso.
func tension() -> float:
	return float(_tensando["t"]) if not _tensando.is_empty() else -1.0


func tensando() -> bool:
	return not _tensando.is_empty()


## Ninja: Sombra veloz tras una habilidad de Sombra; Iaidō sin golpe recibido corta al final de la guardia.
func _tras_lanzar_ninja(id: String, mec: Dictionary) -> void:
	if id in Ninja.RAMA_SOMBRA and _pasiva("sombra_veloz"):
		mejoras["velocidad"] = {"valor": maxf(_pv("sombra_veloz"), mejora_valor("velocidad")), "hasta": maxf(_ahora() + 3.0,
				float(mejoras.get("velocidad", {}).get("hasta", 0.0)))}
		_brilla("sombra_veloz")
	if id == "husky_siberiano__iaido":
		_iaido_resuelto = false
		_despues(float(mec.get("duracion", 1.0)), func() -> void:
			if _iaido_resuelto or jugador.ko:
				return
			mejoras.erase("iaido")
			var ctx := {"id": id, "mec": mec, "quien": jugador, "solo_visual": false, "escena": _escena()}
			if Recetas.RecetasHusky.es_husky(jugador):
				Recetas.RecetasHusky.corte_iaido(_escena(), jugador, false)
			else:
				Kit.corte_arco(_escena(), jugador.global_position, jugador.frente_modelo(), 2.0, -1.0, 1.0,
						[Color(1, 1, 1), Color(0.85, 0.9, 1.0)], 0.25, 1.0, 3, 0.15)
			for o in _en_cono(jugador.global_position, jugador.frente_modelo(), 2.4, 100.0, jugador):
				_golpe_directo(o, _calcular(ctx, o, float(mec.get("pct", 150))), id))


## Motor común: arma el contexto, llama a la receta visual y hace la mecánica (si no es solo_visual).
## quien = el que lanza (jugador local o remoto). dir_red / punto_red: lo que mandó el otro jugador.
func ejecutar(quien: Node3D, id: String, mec: Dictionary, solo_visual: bool, dir_red := Vector3.ZERO,
		punto_red := Vector3.INF) -> Dictionary:
	var desde := quien.global_position
	var forma := str(mec.get("forma", "propio"))
	var alcance := float(mec.get("alcance", 0.0))
	var radio := float(mec.get("radio", 0.0))
	# las habilidades salen hacia donde mira el MODELO del personaje (no la cámara) y solo eligen objetivos delante
	# (cono frontal); si el jugador está quieto y no hay nadie delante, se gira al más cercano dentro del alcance
	var es_jugador: bool = quien == jugador and jugador.has_method("frente_modelo")
	var frente: Vector3 = jugador.frente_modelo() if es_jugador else _frente_de(quien)
	var dir := dir_red if dir_red != Vector3.ZERO else frente
	var principal: Node3D = null
	var r_busca := maxf(alcance + radio, 2.0) + 0.5
	if not solo_visual and forma in ["proyectil", "linea", "cono", "area", "objetivo", "cadena", "carga", "muro", "trampa", "invocar"]:
		principal = _mas_cercano(desde, r_busca, [], quien, frente)
		if principal == null and es_jugador and not jugador._moviendo and not jugador.en_primera_persona():
			principal = _mas_cercano(desde, r_busca, [], quien)
		if principal:
			var hacia := principal.global_position - desde
			hacia.y = 0.0
			if hacia.length() > 0.05:
				dir = hacia.normalized()
				if es_jugador:
					jugador._angulo = atan2(dir.x, dir.z)
					jugador.modelo.rotation.y = jugador._angulo
	elif solo_visual:
		principal = _mas_cercano(desde, r_busca, [], quien, dir)
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else Vector3(0, 0, 1)
	var punto := desde + dir * alcance
	if punto_red != Vector3.INF:
		punto = punto_red
	elif principal and forma in ["area", "objetivo", "invocar"]:
		punto = principal.global_position
	if forma == "circulo" and not mec.has("mov"):
		punto = desde
	punto.y = _suelo(punto, desde.y)
	var ctx := {
		"id": id, "mec": mec, "quien": quien, "desde": desde, "dir": dir, "punto": punto, "principal": principal,
		"escena": _escena(), "solo_visual": solo_visual, "lanzador": self, "t_impacto": 0.0,
		"objetivos": [], "color": Color.WHITE,
	}
	# tiempo hasta el impacto (la receta lo usa para que el golpe coincida con lo que se ve)
	var retraso := float(mec.get("retraso", 0.0))
	match forma:
		"proyectil":
			var hasta := _impacto_linea(desde, dir, alcance, quien)
			ctx["punto"] = hasta[0]
			ctx["principal"] = hasta[1]
			ctx["t_impacto"] = retraso + desde.distance_to(hasta[0]) / VEL_PROYECTIL
		_:
			ctx["t_impacto"] = retraso
	if forma == "aliado":
		ctx["aliado"] = aliado_para(mec, quien)
		if ctx["aliado"] != null:
			ctx["punto"] = (ctx["aliado"] as Node3D).global_position
	if mec.get("mov", {}).get("tipo", "") == "detras" and principal:
		var v := _plano(principal.global_position - desde).normalized()
		ctx["destino"] = principal.global_position + v * (_radio(principal) + 0.9)
	if not solo_visual:
		# el aviso al servidor va antes que cualquier golpe (algunos son inmediatos)
		lanzada.emit(id, {"x": desde.x, "z": desde.z, "dx": ctx["dir"].x, "dz": ctx["dir"].z,
			"px": ctx["punto"].x, "pz": ctx["punto"].z})
	_sonidos_al_lanzar(quien, id, mec)
	# habilidades de arma: el personaje anima el golpe (o el lanzamiento) con el efecto en el arma, y la receta y el
	# daño esperan al cuadro del golpe (golpe_arma.gd); las que mueven al personaje ya llegan a tiempo
	if quien.get("vivo") != null and is_instance_valid(quien.vivo):
		quien.vivo.habilidad(str(mec.get("animacion", id)), GolpeArma.color(id, mec))      # el que tiene esqueleto hace el gesto de esa habilidad
	var espera := GolpeArma.empezar(quien, id, mec, ctx)
	if espera > 0.0:
		_despues(espera, func() -> void:
			if is_instance_valid(quien):
				Recetas.dibujar(id, ctx)
				_mecanica(ctx))
	else:
		Recetas.dibujar(id, ctx)
		_mecanica(ctx)
	return ctx


# ------------------------------------------------------------------ mecánica por forma

func _pulso(ctx: Dictionary) -> void:
	var elem := str(progreso.habilidad(str(ctx.id)).get("elemento", "")) if progreso else ""
	var calidad := int(jugador.get("_calidad_visual")) if is_instance_valid(jugador) and jugador.get("_calidad_visual") != null else 2
	preload("res://juego3d/astra/pulso.gd").lanzar(ctx, elem, calidad)


func _mecanica(ctx: Dictionary) -> void:
	if not Recetas.con_esqueleto(str(ctx["id"]), ctx["quien"]):
		_pulso(ctx)                                    # las de los que tienen esqueleto ya traen su luz
	var mec: Dictionary = ctx["mec"]
	var quien: Node3D = ctx["quien"]
	var forma := str(mec.get("forma", "propio"))
	var solo = bool(ctx["solo_visual"])
	var dur := float(mec.get("duracion", 0.0))
	# movimiento del que lanza
	if mec.has("mov") and not solo:
		_mover(ctx)
	elif forma == "carga" and not solo:
		_dash(ctx["dir"], float(mec.get("alcance", 5)), 0.4, 0.0, ctx)
	# mejoras, curas, escudos, maná propios
	if not solo and forma in ["propio", "circulo", "aliado", "area"] and quien == jugador:
		if mec.get("estasis", false):
			_poner_mejoras({"estasis": 1}, 3.0)
		if mec.has("mejora") and forma != "aliado":
			_poner_mejoras(Paladin.con_rango(mec["mejora"], _mejora(ctx)), maxf(dur, 0.5))
		if mec.has("escudo"):
			if ctx.has("color_escudo"):
				Estados.de(jugador).escudo(float(mec["escudo"]) / 100.0 * jugador.vida_max() * _mejora(ctx), dur, ctx["color_escudo"], ctx["borde_escudo"])
			else:
				Estados.de(jugador).escudo(float(mec["escudo"]) / 100.0 * jugador.vida_max() * _mejora(ctx), dur)
		if mec.has("cura_s") and forma == "propio":
			_curas.append([float(mec["cura_s"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura(), _ahora() + dur, 0.0])
		if mec.has("cura") and forma == "propio":
			var t_cura := float(mec.get("duracion", 0.0)) if mec.get("canaliza", false) else 0.0
			_despues(t_cura, func() -> void:
				jugador.curar(int(float(mec["cura"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura()))
				if mec.has("mana"):
					mana = minf(mana_max(), mana + float(mec["mana"]) / 100.0 * mana_max())
				Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "+%d" % int(float(mec["cura"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura()), Color(0.5, 1.0, 0.5), 56))
			if mec.get("canaliza", false):
				jugador.control_externo = true
				_despues(t_cura, func() -> void: jugador.control_externo = false)
	match forma:
		"circulo" when mec.has("canta"):
			Paladin.cantar(self, ctx)
		"circulo":
			_golpes_en_zona(ctx, func() -> Vector3: return quien.global_position, float(mec.get("radio", 2.0)))
			if mec.get("aliados", false) and not solo:
				_zona_aliados(ctx, quien.global_position)
		"area":
			if mec.has("meteoros"):
				_lluvia_meteoros(ctx)
			elif mec.has("congela_al"):
				_ventisca(ctx)
			else:
				_golpes_en_zona(ctx, func() -> Vector3: return ctx["punto"], float(mec.get("radio", 2.0)))
			if mec.get("aliados", false) and not solo:
				_despues(float(mec.get("retraso", 0.0)), func() -> void: _zona_aliados(ctx, ctx["punto"]))
		"cono":
			_despues(float(ctx["t_impacto"]), func() -> void:
				var objs = _en_cono(quien.global_position, ctx["dir"], float(mec.get("alcance", 3)), float(mec.get("angulo", 90)), quien)
				_golpear_varios(ctx, objs, float(mec.get("pct", 0))))
		"linea" when mec.has("vel_onda"):
			_ondas_viajeras(ctx)
		"linea" when mec.has("vuelve"):
			Paladin.puerta_voladora(self, ctx)
		"cruz":
			Paladin.gran_cruz(self, ctx)
		"objetivo" when mec.get("sigue", false):
			Paladin.cae_la_cumbre(self, ctx)
		"linea" when mec.has("carga"):
			# flecha tensada: atraviesa; cada enemigo recibe el golpe cuando la flecha llega y un poco menos que el anterior
			var objs = _en_linea(quien.global_position, ctx["dir"], float(mec.get("alcance", 15)), float(mec.get("ancho", ANCHO_LINEA)), quien)
			var cae := float(mec["carga"].get("cae", 15)) / 100.0
			for i in objs.size():
				var o: Node3D = objs[i]
				var pct_i := float(mec.get("pct", 0)) * maxf(0.33, 1.0 - cae * i)
				var t := _plano(o.global_position - quien.global_position).length() / VEL_FLECHA_TENSA
				_despues(t, func() -> void:
					if is_instance_valid(o):
						_golpear_varios(ctx, [o], pct_i))
		"linea":
			_despues(float(ctx["t_impacto"]), func() -> void:
				var objs = _en_linea(quien.global_position, ctx["dir"], float(mec.get("alcance", 6)), float(mec.get("ancho", ANCHO_LINEA)), quien)
				if not mec.get("perfora", false) and objs.size() > 1:
					objs = [objs[0]]
				_golpear_varios(ctx, objs, float(mec.get("pct", 0))))
		"proyectil" when mec.has("golpes"):
			_bola_de_golpes(ctx)
		"proyectil":
			_despues(float(ctx["t_impacto"]), func() -> void:
				var objs := []
				if float(mec.get("radio", 0.0)) > 0.0:
					objs = _en_circulo(ctx["punto"], float(mec["radio"]), quien)
				elif ctx["principal"] != null and is_instance_valid(ctx["principal"]):
					objs = [ctx["principal"]]
				_golpear_varios(ctx, objs, float(mec.get("pct", 0))))
		"objetivo":
			var golpes := int(mec.get("golpes", 1))
			for g in golpes:
				_despues(float(ctx["t_impacto"]) + g * float(mec.get("cada", 0.15)), func() -> void:
					var obj: Node3D = ctx["principal"]
					var al := float(mec.get("alcance", 2)) + 0.6
					# solo pega delante del personaje: si el objetivo quedó atrás (se fue arrancando), busca otro delante
					if obj == null or not is_instance_valid(obj) or not obj.is_in_group("objetivo_combate") \
							or not _delante(quien, obj, al + 0.4):
						obj = _mas_cercano(quien.global_position, al, [], quien, _frente_de(quien))
					if obj:
						_golpear_varios(ctx, [obj], float(mec.get("pct", 0)), g == golpes - 1))
		"cadena":
			var golpeados := []
			var actual: Node3D = ctx["principal"]
			var desde_p := quien.global_position
			for k in int(mec.get("rebotes", 0)) + 1:
				if actual == null:
					break
				golpeados.append(actual)
				var obj := actual
				var de := desde_p
				_despues(0.12 + k * 0.18, func() -> void:
					if not is_instance_valid(quien) or not is_instance_valid(obj):
						return
					if ctx.has("al_saltar"):
						(ctx["al_saltar"] as Callable).call(de, obj, k)
					_golpear_varios(ctx, [obj], float(mec.get("pct", 0))))
				desde_p = actual.global_position
				var excluir := golpeados.duplicate()
				if mec.get("limita_cadena", false):
					for o in _enemigos(quien):
						if _plano(o.global_position - quien.global_position).length() > float(mec.get("alcance", 7)) + _radio(o):
							excluir.append(o)
				actual = _mas_cercano(actual.global_position, float(mec.get("alcance", 6)), excluir, quien)
		"carga":
			pass                              # el golpe lo da _mover al chocar
		"muro":
			if mec.get("bloquea_enemigos", false):
				MuroFuego.crear(ctx, jugador)
			var centro: Vector3 = ctx["punto"]
			var lado = Vector3(ctx["dir"].z, 0, -ctx["dir"].x)
			var ticks := int(float(mec.get("duracion", 5)) / float(mec.get("cada", 1)))
			for k in ticks:
				_despues(0.3 + k * float(mec.get("cada", 1)), func() -> void:
					var objs := []
					for o in _enemigos(quien):
						var v: Vector3 = o.global_position - centro
						if absf(v.dot(lado)) <= float(mec.get("largo", 5)) / 2.0 + _radio(o) and absf(v.dot(ctx["dir"])) <= 0.9 + _radio(o):
							objs.append(o)
					_golpear_varios(ctx, objs, float(mec.get("pct", 0)), false))
		"trampa":
			if not solo:
				_trampa(ctx)
		"invocar":
			_invocar(ctx)
		"aliado":
			if not solo:
				_despues(float(mec.get("retraso", 0.0)) if mec.get("herido", false) else 0.0, func() -> void: _sobre_aliado(ctx))
		"propio":
			pass


## Trueno de Júpiter (Esfinge, como el Jupitel Thunder del Ragnarok): la bola llega al primero que encuentra y le
## pega `golpes` veces, una cada `cada` s; cada golpe lo empuja `empuja` bloques hacia atrás (desde el que lanzó).
func _bola_de_golpes(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var quien: Node3D = ctx["quien"]
	var golpes := int(mec.get("golpes", 1))
	for g in golpes:
		_despues(float(ctx["t_impacto"]) + g * float(mec.get("cada", 0.12)), func() -> void:
			var o: Node3D = ctx["principal"]
			if o == null or not is_instance_valid(o) or not is_instance_valid(quien):
				return
			if mec.get("triple_flecha", false) and (o.get("ko") == true or not o.is_in_group("objetivo_combate")):
				return
			_golpear_varios(ctx, [o], float(mec.get("pct", 0)), g == golpes - 1)
			if bool(ctx["solo_visual"]) or not mec.has("empuja"):
				return
			var e := Estados.de(o)
			if e:
				e.aplicar("empujado", float(mec.get("cada", 0.12)) * 0.9, float(mec["empuja"]), quien.global_position, quien))


## Lluvia de meteoros (Esfinge, como el Meteor Storm del Ragnarok): `meteoros` caen uno tras otro (cada `cada` s) en
## puntos al azar del área; cada uno pega en `radio_golpe` alrededor de donde cae. Los puntos salen de una semilla del
## punto elegido, así el que lanza y los que miran ven caer los meteoros en el mismo lugar (puntos_meteoros).
func _lluvia_meteoros(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var pts := puntos_meteoros(ctx)
	for k in pts.size():
		var p: Vector3 = pts[k]
		_despues(float(ctx["t_impacto"]) + k * float(mec.get("cada", 0.4)), func() -> void:
			_golpear_varios(ctx, _en_circulo(p, float(mec.get("radio_golpe", 2.0)), ctx["quien"]), float(mec.get("pct", 0)),
					k == pts.size() - 1))


## Dónde cae cada meteoro de la Lluvia de meteoros (el primero, en el centro). Lo usa también la receta visual.
static func puntos_meteoros(ctx: Dictionary) -> Array:
	if ctx.has("puntos_meteoro"):
		return ctx["puntos_meteoro"]
	var mec: Dictionary = ctx["mec"]
	var c: Vector3 = ctx["punto"]
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector2i(roundi(c.x * 4.0), roundi(c.z * 4.0)))
	var lista := []
	var radio := float(mec.get("radio", 3.0))
	for k in int(mec.get("meteoros", 1)):
		var ang := rng.randf() * TAU
		var r := 0.0 if k == 0 else lerpf(0.35, 1.0, sqrt(rng.randf())) * radio
		lista.append(c + Vector3(cos(ang) * r, 0.0, sin(ang) * r))
	ctx["puntos_meteoro"] = lista
	return lista


## Ventisca (Esfinge, como el Storm Gust del Ragnarok): golpe cada `cada` s durante `duracion`; cada golpe sacude al
## enemigo hacia un lado al azar (`empuja` bloques) y al golpe número `congela_al` queda congelado `congela_s` s.
## Mientras está congelado no recibe más golpes de la ventisca (como en el Ragnarok); al deshelarse vuelve a contar.
func _ventisca(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var quien: Node3D = ctx["quien"]
	var cada := float(mec.get("cada", 0.45))
	var golpes := int(round(float(mec.get("duracion", 4.5)) / cada))
	var cuenta := {}
	for g in golpes:
		_despues(float(ctx["t_impacto"]) + g * cada, func() -> void:
			if not is_instance_valid(quien):
				return
			var pegar := []
			for o in _en_circulo(ctx["punto"], float(mec.get("radio", 3.0)), quien):
				var e := Estados.de(o)
				if e and e.tiene("congelado"):
					continue
				pegar.append(o)
			_golpear_varios(ctx, pegar, float(mec.get("pct", 0)), false)
			if bool(ctx["solo_visual"]):
				return
			for o in pegar:
				if not is_instance_valid(o):
					continue
				var e := Estados.de(o)
				if e == null:
					continue
				var n := int(cuenta.get(o.get_instance_id(), 0)) + 1
				cuenta[o.get_instance_id()] = n
				if n % int(mec.get("congela_al", 3)) == 0:
					e.aplicar("congelado", float(mec.get("congela_s", 2)) * _mejora(ctx), 0.0, quien.global_position, quien)
				else:
					var ang := randf() * TAU
					e.aplicar("empujado", cada * 0.7, float(mec.get("empuja", 0.7)),
							o.global_position - Vector3(cos(ang), 0, sin(ang)), quien))


## Ondas perforantes independientes: la dirección y el origen no cambian después del lanzamiento.
func _ondas_viajeras(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var quien: Node3D = ctx["quien"]
	var origen := quien.global_position
	var dir: Vector3 = ctx["dir"]
	var alcance := float(mec.get("alcance", 6))
	var ancho := float(mec.get("ancho", ANCHO_LINEA))
	var vel := maxf(1.0, float(mec["vel_onda"]))
	for g in int(mec.get("golpes", 1)):
		_despues(float(ctx["t_impacto"]) + g * float(mec.get("cada", 0.25)), func() -> void:
			if not is_instance_valid(quien):
				return
			for o in _en_linea(origen, dir, alcance, ancho, quien):
				var objetivo: Node3D = o
				var dist := clampf(_plano(objetivo.global_position - origen).dot(dir), 0.0, alcance)
				_despues(dist / vel, func() -> void:
					if is_instance_valid(quien) and is_instance_valid(objetivo) and objetivo in _en_linea(origen, dir, alcance, ancho, quien):
						_golpear_varios(ctx, [objetivo], float(mec.get("pct", 0)), g == int(mec.get("golpes", 1)) - 1)))


## Golpes en una zona (círculo o área): uno, varios seguidos, o cada `cada` segundos durante `duracion`.
func _golpes_en_zona(ctx: Dictionary, centro: Callable, radio: float) -> void:
	var mec: Dictionary = ctx["mec"]
	var pct := float(mec.get("pct", 0))
	var tiene_efecto := pct > 0.0 or mec.has("estado") or mec.has("marca")
	if not tiene_efecto:
		return
	var golpes := int(mec.get("golpes", 1))
	var cada := float(mec.get("cada", 0.0))
	if mec.has("duracion") and cada > 0.0 and not mec.has("golpes"):
		golpes = int(float(mec["duracion"]) / cada)
	var t0 = float(ctx["t_impacto"])
	for g in golpes:
		_despues(t0 + g * cada, func() -> void:
			var objs = _en_circulo(centro.call(), radio, ctx["quien"])
			if mec.has("max_objetivos"):          # Danza de la luna: salta solo entre los primeros N
				if not ctx.has("grupo"):
					ctx["grupo"] = objs.slice(0, int(mec["max_objetivos"]))
				objs = objs.filter(func(o) -> bool: return o in ctx["grupo"])
			if mec.get("reparte", false):
				objs = [objs.pick_random()] if not objs.is_empty() else []
			_golpear_varios(ctx, objs, pct, g == golpes - 1))


## Aplica el golpe a cada objetivo (daño, estado, robo de vida) y avisa a la receta (al_golpe).
func _golpear_varios(ctx: Dictionary, objs: Array, pct: float, ultimo := true) -> void:
	var mec: Dictionary = ctx["mec"]
	var quien: Node3D = ctx["quien"]
	for o in objs:
		if o == null or not is_instance_valid(o):
			continue
		if ctx.has("al_golpe"):
			(ctx["al_golpe"] as Callable).call(o)
		var solo: bool = ctx["solo_visual"]
		if not solo:
			if mec.has("marca"):
				Ninja.marcar(self, o, int(mec["marca"]))
			if mec.has("jala"):
				Ninja.jalar(self, o, float(mec["jala"]))
		if not solo and mec.get("carga_velocidad", false):
			Ninja.sumar_carga(self)
		if solo and (o == jugador or _es_remoto(o)):
			continue                          # a los jugadores los estados les llegan por la red
		if pct > 0.0 and not solo:
			var d := _calcular(ctx, o, pct)
			var vida_antes = o.get("vida")
			_golpe_directo(o, d, str(ctx["id"]))
			if mec.get("reinicia_al_matar", false) and quien == jugador:
				_tras_golpe_que_reinicia(str(ctx["id"]), o, d, vida_antes)
			if _pasiva("filo_dentado"):
				var ef := Estados.de(o)
				if ef:
					ef.aplicar("debilitado", 3.0, _pv("filo_dentado"))
					_brilla("filo_dentado")
			if _pasiva("luz_que_pega") and quien == jugador:
				jugador.curar(int(d * _pv("luz_que_pega") / 100.0))
				_brilla("luz_que_pega")
			if _pasiva("brasas") and str(progreso.habilidad(str(ctx["id"])).get("elemento", "")) == "fuego":
				var eb := Estados.de(o)
				if eb:
					eb.aplicar("quemado", 3.0, _pv("brasas") / 100.0 * _poder())
					_brilla("brasas")
			if mec.has("robo") and quien == jugador:
				jugador.curar(int(d * float(mec["robo"]) / 100.0))
			if quien == jugador:
				Samurai.robo(self, d)
			if _pasiva("vinculo_de_almas") and quien == jugador:
				jugador.curar(maxi(1, int(d * _pv("vinculo_de_almas") / 100.0)))
				_brilla("vinculo_de_almas")
		if (mec.get("revela", false) or mec.has("revela_s")) and not solo:
			var er := Estados.de(o)
			if er:
				er._revelar(float(mec.get("revela_s", 0.5)))
		var est: Dictionary = mec.get("estado", {})
		if mec.has("estado_ultimo") and ultimo:
			est = mec["estado_ultimo"]
		var prob_estado := float(est.get("prob", 100.0))
		if str(est.get("tipo", "")) == "congelado" and _pasiva("escarcha"):
			prob_estado = minf(100.0, prob_estado + _pv("escarcha"))
			if not solo:
				_brilla("escarcha")
		if not est.is_empty() and (not est.has("prob") or randf() * 100.0 < prob_estado):
			var e := Estados.de(o)
			if e:
				var valor := float(est.get("valor", 0))
				if str(est["tipo"]) in ["quemado", "veneno", "maldito"]:
					valor = valor / 100.0 * _poder(mec) * _mejora(ctx)
				e.aplicar(str(est["tipo"]), float(est["s"]) * _mejora(ctx), valor, quien.global_position, quien)
				if str(ctx["id"]) == MARCAR_PRESA and quien == jugador:       # Sigue el rastro
					_marcado = o
					_marcado_hasta = _ahora() + float(est["s"]) * _mejora(ctx)
				if mec.has("estado2"):
					var e2: Dictionary = mec["estado2"]
					var valor2 := float(e2.get("valor", 0))
					if str(e2["tipo"]) in ["quemado", "veneno", "maldito"]:
						valor2 = valor2 / 100.0 * _poder(mec) * _mejora(ctx)
					e.aplicar(str(e2["tipo"]), float(e2["s"]) * _mejora(ctx), valor2, quien.global_position, quien)
	ctx["objetivos"] = objs


## Pesos de AD/AP relativos al pct de la habilidad; sin pesos, conserva la curva de su clase.
func _poder(mec: Dictionary = {}) -> float:
	if progreso == null:
		return 40.0
	var v := progreso.valores()
	if mec.has("escala_ad") or mec.has("escala_ap"):
		return float(v["ad"]) * float(mec.get("escala_ad", 0.0)) + float(v["ap"]) * float(mec.get("escala_ap", 0.0))
	return float(v["ap"] if progreso.stat_poder() == "inteligencia" else v["ad"])


func _mejora(ctx: Dictionary) -> float:
	return progreso.mejora(str(ctx["id"])) if progreso else 1.0


## Daño de habilidad: % × poder × rango × mejoras; crítico como el ataque (o siempre, si la habilidad lo dice).
func _calcular(ctx: Dictionary, o: Node3D, pct: float) -> int:
	var mec: Dictionary = ctx["mec"]
	var d := pct / 100.0 * _poder(mec) * _mejora(ctx)
	d *= 1.0 + mejora_valor("danio") / 100.0
	d *= _combo()
	var datos = o.get("datos")
	if mec.has("jefes") and datos is Dictionary and str(datos.get("rango", "normal")) != "normal":
		d *= 1.0 + float(mec["jefes"]) / 100.0
	var est := Estados.si_hay(o)
	if est:
		d *= est.mult_danio_recibido()
	if mec.has("ejecuta"):
		var vida_o = o.get("vida")
		var max_o = Ninja._vida_max(o)
		if vida_o != null and max_o != null and float(max_o) > 0.0 and float(vida_o) / float(max_o) < float(mec["ejecuta"]) / 100.0:
			d *= 2.0
	var elem_mago := str(progreso.habilidad(str(ctx["id"])).get("elemento", "")) if progreso else ""
	if elem_mago == "fuego" and _pasiva("llama_viva"):
		d *= 1.0 + _pv("llama_viva") / 100.0
		_brilla("llama_viva")
	elif elem_mago == "electrico" and _pasiva("conductor"):
		d *= 1.0 + _pv("conductor") / 100.0
		_brilla("conductor")
	if est and (est.tiene("aturdido") or est.tiene("derribado")) and _pasiva("sin_reglas"):
		d *= 1.15
		_brilla("sin_reglas")
	if est and est.tiene("marcado") and _pasiva("ojo_de_rastreador"):
		d *= 1.0 + _pv("ojo_de_rastreador") / 100.0
		_brilla("ojo_de_rastreador")
	d *= _cazador_de_almas(est)
	d *= _golpe_al_indefenso(est)
	d *= Samurai.mult(self, o)
	d *= Paladin.mult(self, ctx, o)
	var icono := str(progreso.habilidad(str(ctx["id"])).get("icono", "")) if progreso else ""
	if icono == "naturaleza" and _pasiva("hermano_del_bosque"):
		d *= 1.0 + _pv("hermano_del_bosque") / 100.0
		_brilla("hermano_del_bosque")
	if _pasiva("oscuridad_profunda") and _de_sombra(str(ctx["id"])):
		_brilla("oscuridad_profunda")
	if _pasiva("mientras_mas_duele") and jugador.vida >= 0.0:
		var falta: float = 1.0 - float(jugador.vida) / maxf(1.0, float(jugador.vida_max()))
		if falta > 0.1:
			d *= 1.0 + _pv("mientras_mas_duele") / 100.0 * falta
			_brilla("mientras_mas_duele")
	if _pasiva("puntos_debiles") and _por_la_espalda(o):
		d *= 1.0 + _pv("puntos_debiles") / 100.0
		_brilla("puntos_debiles")
	# elemento de la habilidad contra el del monstruo (juego3d/combate/elementos.gd); en PvP no cuenta
	var elem := str(progreso.habilidad(str(ctx["id"])).get("elemento", "")) if progreso else ""
	var m_elem := Elementos.multiplicador_objetivo(elem, o) if not _es_remoto(o) else 1.0
	if m_elem != 1.0:
		d *= m_elem
		Kit.texto(_escena(), o.global_position + Vector3(0, 3.1, 0), "¡Eficaz!" if m_elem > 1.0 else "Resiste",
				Elementos.color(elem) if m_elem > 1.0 else Color(0.7, 0.7, 0.72), 34, 0.7)
	var v := progreso.valores() if progreso else {"prob_critico": 0.05, "danio_critico": 1.5}
	var prob := float(v["prob_critico"]) + mejora_valor("critico") / 100.0 + Samurai.critico_extra(self) + critico_pasivas()
	if _pasiva("oscuridad_profunda") and _de_sombra(str(ctx["id"])):
		prob += _pv("oscuridad_profunda") / 100.0
	var critico: bool = mec.get("critico", false) or randf() < prob or Samurai.mente_en_calma(self)
	if critico:
		d *= float(v["danio_critico"])
		if _pasiva("filo_del_leon"):
			d *= 1.0 + _pv("filo_del_leon") / 100.0
			_brilla("filo_del_leon")
		if _pasiva("sangre_fria"):
			for k in enfriamientos.keys():
				enfriamientos[k] = float(enfriamientos[k]) - _pv("sangre_fria")
			_brilla("sangre_fria")
		Kit.texto(_escena(), o.global_position + Vector3(0, 2.6, 0), "¡Crítico!", Color(1.0, 0.85, 0.3), 40, 0.7)
		robo_critico(d)
	_critico_ultimo = critico                   # _golpe_directo lo manda con el golpe (el crítico ignora defensa)
	# Usa la misma tirada y el mismo instante del daño, incluso en cadenas y contraataques.
	if not ctx.get("solo_visual",false) and o.is_in_group("objetivo_combate") and o.get("esperando_red")!=true and o.get("ko")!=true:
		var calidad := int(jugador.get("_calidad_visual")) if is_instance_valid(jugador) and jugador.get("_calidad_visual")!=null else 2
		var alto := float(datos.get("alto",2.0)) if datos is Dictionary else 2.0
		var centro := o.global_position + Vector3.UP*clampf(alto*0.55,0.38,2.1)
		if not preload("res://juego3d/habilidades/recetas_golden_clases.gd").impacto(_escena(), centro, critico, calidad, elem, jugador) and not preload("res://juego3d/habilidades/recetas_golden_hembra_clases.gd").impacto(_escena(), centro, critico, calidad, elem, jugador) and not Recetas.RecetasHuskyClases.impacto(_escena(), centro, critico, calidad, elem, jugador) and not Recetas.RecetasLabradorLuna.impacto(_escena(), centro, critico, calidad, elem, jugador):
			preload("res://juego3d/astra/impacto.gd").emitir(_escena(),centro,critico,calidad,elem)
	return maxi(1, int(round(d)))


## El objetivo mira hacia el otro lado (el que lanza está a su espalda).
func _por_la_espalda(o: Node3D) -> bool:
	var a = o.get("_angulo")
	if a == null:
		return false
	var frente := Vector3(sin(float(a)), 0, cos(float(a)))
	var hacia_mi := _plano(jugador.global_position - o.global_position).normalized()
	return frente.dot(hacia_mi) < -0.4


## Golpe ya calculado. A otro jugador de verdad el daño va por la red (con el id de la habilidad, para que el
## servidor lo valide; sin id es daño que sigue a otro golpe) y él aplica sus defensas, como un monstruo. Si el
## _calcular de este golpe fue crítico va marcado: el servidor le quita parte de la reducción (stat Suerte).
func _golpe_directo(o: Node3D, d: int, id := "") -> void:
	var critico := _critico_ultimo
	_critico_ultimo = false
	var compa = jugador.get("mascota")
	if is_instance_valid(compa):
		compa.ayuda_con(o)
	if _es_remoto(o):
		if not (o.get("ko") == true):
			if id == "":
				o.recibir_golpe(d)
			else:
				Red.golpe_habilidad(id, str(o.get("id")), d, critico)
		return
	o.recibir_golpe(d)


## El último _calcular fue crítico (lo usa el golpe que sigue).
var _critico_ultimo := false


## Robo de vida de los críticos (stat Suerte: 0,5% del daño por punto, tope 15%), habilidades y ataque básico.
func robo_critico(danio: float) -> void:
	if progreso == null or not is_instance_valid(jugador) or jugador.ko:
		return
	var r := float(progreso.valores()["critico_robo"])
	var cura := int(round(danio * r))
	if cura >= 1:
		jugador.curar(cura)


## Otro jugador de verdad, conectado. Los bots (sin conexión) se golpean aquí mismo.
func _es_remoto(o: Node) -> bool:
	return o != jugador and o.has_method("es_jugador_red") and o.es_jugador_red()


# ------------------------------------------------------------------ aliados, curas en zona, revivir

func _aliados(quien: Node3D) -> Array:
	var r := [quien]
	for a in get_tree().get_nodes_in_group("aliado_combate"):
		if a != quien and is_instance_valid(a):
			r.append(a)
	return r


func _aliado_ko(alcance: float) -> Node3D:
	for a in get_tree().get_nodes_in_group("aliado_combate"):
		if is_instance_valid(a) and (a.get("ko") == true) and _plano(a.global_position - jugador.global_position).length() <= alcance + 0.5:
			return a
	return null


func _zona_aliados(ctx: Dictionary, centro: Vector3) -> void:
	var mec: Dictionary = ctx["mec"]
	var radio := float(mec.get("radio", 3))
	if mec.has("cura_s"):
		_curas.append([float(mec["cura_s"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura(), _ahora() + float(mec.get("duracion", 1)), 0.0])
		_corriente_propia(mec)
	if mec.has("cura") and _plano(jugador.global_position - centro).length() <= radio:
		var n := int(float(mec["cura"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura())
		jugador.curar(n)
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "+%d" % n, Color(0.5, 1.0, 0.5), 56)
		_corriente_propia(mec)
	if mec.has("mejora"):
		_poner_mejoras(Paladin.con_rango(mec["mejora"], _mejora(ctx)), float(mec.get("duracion", 1)))
	if mec.has("max_aliados") or mec.has("detras"):            # Cordada y Refugio: solo algunos
		for a in Paladin.aliados(self, mec, centro, ctx["dir"]):
			Red.apoyo_habilidad(str(ctx["id"]), str(a.get("id")))
		return
	for a in _aliados(jugador):
		if a != jugador and _plano(a.global_position - centro).length() <= radio:
			Red.apoyo_habilidad(str(ctx["id"]), str(a.get("id")))


func _gracia() -> float:
	if _pasiva("gracia") and jugador.vida >= 0.0 and jugador.vida < jugador.vida_max() * 0.35:
		_brilla("gracia")
		return 1.0 + _pv("gracia") / 100.0
	return 1.0


func _sobre_aliado(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var obj: Node3D = ctx.get("aliado", jugador)
	if obj == jugador or obj == null:
		if mec.has("cura"):
			var n := int(float(mec["cura"]) / 100.0 * jugador.vida_max() * _mejora(ctx) * _mult_cura() * _gracia())
			jugador.curar(n)
			Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "+%d" % n, Color(0.5, 1.0, 0.5), 56)
			_corriente_propia(mec)
		if mec.get("quita_estados", false):
			var e := Estados.si_hay(jugador)
			if e:
				e.quitar_malos()
	else:
		var lista := [obj]
		if mec.get("todos", false):
			lista = []
			for a in get_tree().get_nodes_in_group("aliado_combate"):
				if is_instance_valid(a) and (a.get("ko") == true) and _plano(a.global_position - jugador.global_position).length() <= float(mec.get("alcance", 6)) + 0.5:
					lista.append(a)
		for a in lista:
			Red.apoyo_habilidad(str(ctx["id"]), str(a.get("id")))
			if mec.has("revive") and a.has_method("poner_ko"):
				a.poner_ko(false)


## Lo que suben mis curaciones, a mí y a los aliados: 10% con Pelaje sagrado, la pasiva fija del Clérigo (a ellos se lo suma el servidor).
func _mult_cura() -> float:
	return 1.1 if progreso != null and str(progreso.pasiva_clase().get("id", "")).ends_with("__pelaje_sagrado") else 1.0


## Un aliado me tiró una habilidad de apoyo (llega por la red): se aplica igual que las mías, con su mejora de rango
## (m). Revivir lo hace el servidor. extra (lo pone el servidor según las pasivas del que la tiró): de (su id),
## du (s de más: Raíces), co (Corriente: mejora del rango de su pasiva; +10% velocidad 3 s en el rango 1), cu (lo que suben sus curaciones: Pelaje
## sagrado).
func aplicar_apoyo(mec: Dictionary, m: float, extra := {}) -> void:
	if estasis_activa():
		return
	var dur := float(mec.get("duracion", 1)) + clampf(float(extra.get("du", 0.0)), 0.0, 5.0)
	var co := _mult_red(extra.get("co", 0.0))
	var cu := clampf(float(extra.get("cu", 1.0)), 1.0, 1.5)
	if co > 0.0:
		corriente(co)
	if mec.has("cubre"):
		cubierto = {"de": str(extra.get("de", "")), "hasta": _ahora() + dur, "pct": clampf(float(mec["cubre"]), 0.0, 100.0),
				"lejos": maxf(2.0 * CERCA, float(mec.get("radio", 0.0)) + CERCA)}
	if mec.has("cura"):
		var n := int(float(mec["cura"]) / 100.0 * jugador.vida_max() * m * cu)
		jugador.curar(n)
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "+%d" % n, Color(0.5, 1.0, 0.5), 56)
	if mec.has("cura_s"):
		_curas.append([float(mec["cura_s"]) / 100.0 * jugador.vida_max() * m * cu, _ahora() + dur, 0.0])
	if mec.has("escudo"):
		Estados.de(jugador).escudo(float(mec["escudo"]) / 100.0 * jugador.vida_max() * m, dur)
	if mec.has("mejora"):
		_poner_mejoras(Paladin.con_rango(mec["mejora"], m), dur)
	if mec.get("quita_estados", false):
		var e := Estados.si_hay(jugador)
		if e:
			e.quitar_malos()
	if mec.has("canta"):                                        # Canto de la montaña: `v` dice qué bendición tocó
		var bendice: Array = mec["canta"]["bendice"]
		Paladin.bendecir(self, bendice[clampi(int(extra.get("v", 0)), 0, bendice.size() - 1)], m, cu)


## El aliado al que apunta una habilidad de apoyo: el KO más cercano (revivir), el herido más cercano o uno mismo.
func aliado_para(mec: Dictionary, quien: Node3D) -> Node3D:
	if mec.has("revive"):
		return _aliado_ko(float(mec.get("alcance", 5)))
	if mec.get("herido", false):
		return Paladin.el_que_esta_peor(self, mec, quien)
	var mejor: Node3D = quien
	var mejor_d := float(mec.get("alcance", 6)) + 0.5
	for a in get_tree().get_nodes_in_group("aliado_combate"):
		if is_instance_valid(a) and a != quien and not (a.get("ko") == true):
			var d := _plano(a.global_position - quien.global_position).length()
			if d < mejor_d:
				mejor = a
				mejor_d = d
	return mejor


# ------------------------------------------------------------------ movimiento del que lanza

func _mover(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var mov: Dictionary = mec["mov"]
	var tipo := str(mov.get("tipo", "adelante"))
	var dist := float(mov.get("dist", 3))
	var dir: Vector3 = ctx["dir"]
	var inicio := jugador.global_position
	match tipo:
		"detras":
			var obj: Node3D = ctx["principal"]
			if obj == null:
				return
			var v := _plano(obj.global_position - inicio).normalized()
			var dest := obj.global_position + v * (_radio(obj) + 0.9)
			_despues(float(ctx.get("t_mov", 0.25)), func() -> void:
				_teletransportar(dest)
				jugador.mirar_a(obj.global_position if is_instance_valid(obj) else dest - v))
			ctx["t_impacto"] = float(ctx.get("t_mov", 0.25)) + 0.05
		"al_objetivo", "al_aliado":
			var obj2: Node3D = ctx["principal"] if tipo == "al_objetivo" else ctx.get("aliado")
			if obj2 == null or obj2 == jugador:
				return
			var v2 := _plano(obj2.global_position - inicio)
			var largo := maxf(0.0, v2.length() - _radio(obj2) - 0.8)
			ctx["mirar_al_final"] = obj2               # termina mirando al objetivo (o al aliado que cubre)
			_dash(v2.normalized(), largo, float(mec.get("retraso", 0.45)), 1.6 if tipo == "al_objetivo" else 1.0, ctx)
		"adelante", "atras", "salto":
			var d := dir if tipo != "atras" else -dir
			if mec.get("forma") == "carga":
				dist = float(mec.get("alcance", 5))
			var t = float(ctx.get("t_mov", 0.35 if tipo != "salto" else float(mec.get("retraso", 0.5))))
			var alto := 1.6 if tipo == "salto" else (0.8 if tipo == "atras" else 0.0)
			if mec.get("mejora", {}).has("invulnerable") and float(mec.get("duracion", 0)) < 0.5:
				pass
			if str(ctx["id"]).ends_with("teletransporte"):
				var destino := inicio + d * dist
				_despues(0.25, func() -> void: _teletransportar(destino))
				return
			_dash(d, dist, t, alto, ctx)


func _dash(d: Vector3, dist: float, t: float, alto: float, ctx: Dictionary) -> void:
	jugador.control_externo = true
	var recorrido := [0.0]
	var choco := [false]
	var carga = str(ctx["mec"].get("forma", "")) == "carga"
	var a := Kit.animado(_escena(), jugador.global_position, t)
	a.paso = func(_n: Kit.Animado, f: float, dt: float) -> void:
		if choco[0]:
			return
		var paso := d * (dist / t) * dt
		if MuroFuego.bloquea(jugador, jugador.global_position, jugador.global_position + paso, true):
			choco[0] = true
			return
		if carga and ctx["mec"].get("perfora", false):
			# atraviesa: golpea una vez a cada uno que toca y sigue (Corte relámpago)
			var golpeados: Array = ctx.get("golpeados", [])
			var otro := _mas_cercano(jugador.global_position, 1.1, golpeados, jugador)
			if otro:
				golpeados.append(otro)
				ctx["golpeados"] = golpeados
				_golpear_varios(ctx, [otro], float(ctx["mec"].get("pct", 0)))
		elif carga:
			var obj := _mas_cercano(jugador.global_position, 1.1, [], jugador)
			if obj:
				choco[0] = true
				ctx["principal"] = obj
				ctx["punto"] = obj.global_position
				if ctx.has("al_chocar"):
					(ctx["al_chocar"] as Callable).call(obj)
				_golpear_varios(ctx, [obj], float(ctx["mec"].get("pct", 0)))
				return
		var col = (jugador as CharacterBody3D).move_and_collide(paso)
		if col:
			if ctx["mec"].get("mov", {}).get("sin_escalon", false):
				choco[0] = true
				return
			(jugador as CharacterBody3D).move_and_collide(Vector3(0, 1.0, 0))
			(jugador as CharacterBody3D).move_and_collide(paso)
		recorrido[0] += paso.length()
		jugador.modelo.position.y = sin(f * PI) * alto
	a.al_final = func(_n: Kit.Animado) -> void:
		jugador.modelo.position.y = 0.0
		jugador.control_externo = false
		jugador.velocity = Vector3.ZERO
		# termina mirando a quien chocó / al que fue a buscar (Embestida, Persecución, A buscar, Salto furioso, Cubrir aliado)
		var mira = ctx.get("mirar_al_final")
		if carga and choco[0]:
			mira = ctx.get("principal")
		if mira != null and is_instance_valid(mira) and mira != jugador:
			jugador.mirar_a((mira as Node3D).global_position)
		if carga and not choco[0] and ctx.has("al_chocar"):
			(ctx["al_chocar"] as Callable).call(null)


## Corte relámpago (reinicia_al_matar): si el golpe derriba a un enemigo, sea el que sea (monstruo, minijefe, jefe,
## bot o jugador del otro bando), el enfriamiento se reinicia. Lo de este cliente se sabe al instante; a los monstruos
## compartidos los derriba el servidor (llega la señal derrotado) y a los jugadores lo avisa sincronia._golpe.
func _tras_golpe_que_reinicia(id: String, o: Node3D, d: int, vida_antes) -> void:
	if _es_remoto(o) or vida_antes == null or float(vida_antes) <= 0.0:
		return
	if o.get("ko") == true or o.get("_estado") == "ko" or (o.get("vida") != null and float(o.get("vida")) <= 0.0):
		reiniciar_al_matar(id)
		return
	if float(d) < float(vida_antes) or not o.has_signal("derrotado"):
		return
	# el golpe lo derriba, pero el KO lo decide el servidor: cuenta si cae en los próximos segundos
	var ahora := _ahora()
	for k in _corte_letal.keys():
		if float(_corte_letal[k]) < ahora:
			_corte_letal.erase(k)
	var clave := o.get_instance_id()
	var nuevo := not _corte_letal.has(clave)
	_corte_letal[clave] = ahora + VENTANA_REINICIO
	if nuevo:
		var al_caer := func(_m: Node3D) -> void:
			if float(_corte_letal.get(clave, 0.0)) >= _ahora():
				reiniciar_al_matar(id)
			_corte_letal.erase(clave)
		o.connect("derrotado", al_caer, CONNECT_ONE_SHOT)


## Una habilidad con reinicia_al_matar derribó a alguien: queda lista otra vez (solo el enfriamiento; el maná se paga igual).
func reiniciar_al_matar(id: String) -> void:
	if progreso == null or not enfriamientos.has(id):
		return
	if not bool(progreso.habilidad(id).get("mecanica", {}).get("reinicia_al_matar", false)):
		return
	enfriamientos.erase(id)
	if is_instance_valid(jugador) and not jugador.ko:
		var nombre := str(progreso.habilidad(id).get("nombre", ""))
		Kit.texto(_escena(), jugador.global_position + Vector3(0, 2.4, 0), "¡%s listo!" % nombre, Color(1, 0.4, 0.35), 40, 0.7)


func _teletransportar(destino: Vector3) -> void:
	if MuroFuego.bloquea(jugador, jugador.global_position, destino, true):
		return
	destino.y = _suelo(destino, jugador.global_position.y) + 0.05
	jugador.global_position = destino
	jugador.velocity = Vector3.ZERO


# ------------------------------------------------------------------ invocaciones y trampas

## Invocaciones (halcón, sombras, gatos callejeros): la receta da el modelo (ctx.crear_invocacion) y su
## llegada; aquí persiguen al enemigo más cercano y golpean cada `cada` s con pct% del ataque.
func _invocar(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var inv: Dictionary = mec.get("invoca", {})
	var quien: Node3D = ctx["quien"]
	var dur := float(mec.get("duracion", 10))
	for i in int(inv.get("n", 1)):
		if not ctx.has("crear_invocacion"):
			return
		var nodo: Node3D = (ctx["crear_invocacion"] as Callable).call(i)
		var vuela := str(inv.get("tipo", "")) == "halcon"
		var fase := TAU * i / maxf(1.0, float(inv.get("n", 1)))
		var acum := [0.0, 0.8, false]          # tiempo, espera del próximo golpe, ya dio el primero
		var a := Kit.animado(_escena(), quien.global_position + (Vector3(0, 12, 0) if vuela else Vector3.ZERO), dur)
		a.add_child(nodo)
		a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
			if not is_instance_valid(quien):
				return
			var obj := _mas_cercano(quien.global_position, float(mec.get("alcance", 8)) + 2.0, [], quien)
			var centro: Vector3 = obj.global_position if obj else quien.global_position + Vector3(cos(fase), 0, sin(fase)) * 1.6
			acum[0] += dt
			if vuela:
				var ang: float = acum[0] * 2.0 + fase
				var meta := centro + Vector3(cos(ang) * 1.8, 3.0, sin(ang) * 1.8)
				if f < 0.08:
					meta = centro + Vector3(0, 3.0, 0)
				n.global_position = n.global_position.lerp(meta, clampf(6.0 * dt, 0.0, 1.0))
				nodo.rotation.y = ang + PI
			else:
				var meta2 := centro - _plano(centro - quien.global_position).normalized() * 0.9 + Vector3(cos(fase), 0, sin(fase)) * 0.5
				var v := _plano(meta2 - n.global_position)
				if v.length() > 0.2:
					n.global_position += v.normalized() * minf(5.0 * dt, v.length())
					nodo.rotation.y = atan2(v.x, v.z)
				n.global_position.y = _suelo(n.global_position, n.global_position.y)
			acum[1] -= dt
			if obj and acum[1] <= 0.0 and _plano(obj.global_position - n.global_position).length() < (4.5 if vuela else 1.6) + _radio(obj):
				acum[1] = float(inv.get("cada", 1))
				if ctx.has("golpe_invocacion"):
					(ctx["golpe_invocacion"] as Callable).call(nodo, obj)
				if inv.has("aterroriza") and not acum[2] and not ctx["solo_visual"]:
					var et := Estados.de(obj)          # Manada espectral: el primer golpe de cada lobo aterroriza
					if et:
						et.aplicar("aterrorizado", float(inv["aterroriza"]), 2.0, n.global_position, quien)
				acum[2] = true
				if not ctx["solo_visual"]:
					var v2 := progreso.valores() if progreso else {"ataque_min": 40, "ataque_max": 55}
					var d := (float(v2["ataque_min"]) + float(v2["ataque_max"])) / 2.0 * float(inv.get("pct", 40)) / 100.0 * _mejora(ctx)
					_golpe_directo(obj, maxi(1, int(d)), str(ctx["id"]))
		a.al_final = func(n: Kit.Animado) -> void:
			Kit.estallido(_escena(), n.global_position + Vector3(0, 0.6, 0), [Color(0.6, 0.6, 0.65), Color(1, 1, 1)], 14, 2.0, 0.5)


## Trampa: la receta da el modelo (ctx.modelo_trampa) y lo que pasa al saltar (ctx.al_activar_trampa).
func _trampa(ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var n := int(mec.get("trampas", 1))
	if n == 1 and ctx["quien"] == jugador:
		_tope_trampas()
	for k in n:
		var pos: Vector3 = ctx["quien"].global_position + ctx["dir"] * float(mec.get("alcance", 2))
		if n > 1:
			var ang := TAU * k / n
			pos = ctx["quien"].global_position + Vector3(cos(ang), 0, sin(ang)) * 2.2
		pos.y = _suelo(pos, pos.y)
		var modelo: Node3D = (ctx["crear_trampa"] as Callable).call(k) if ctx.has("crear_trampa") else \
				(ctx["modelo_trampa"] if ctx.has("modelo_trampa") and k == 0 else Node3D.new())
		var t := _una_trampa(ctx, pos, modelo)
		if n == 1 and ctx["quien"] == jugador:
			_trampas_vivas.append(t)


## Tope de trampas sueltas puestas a la vez (Cepo, Trampa de humo): 2, o las de Cazador astuto (Beagle).
## Campo minado no cuenta: pone las suyas de una vez. Al pasar el tope se va la más vieja.
func limite_trampas() -> int:
	return int(_pv("cazador_astuto")) if _pasiva("cazador_astuto") else TRAMPAS_BASE


func _tope_trampas() -> void:
	_trampas_vivas = _trampas_vivas.filter(func(t) -> bool: return is_instance_valid(t) and t.t < t.dur)
	while _trampas_vivas.size() >= limite_trampas():
		var vieja = _trampas_vivas.pop_front()
		vieja.dur = vieja.t
	if _pasiva("cazador_astuto") and _trampas_vivas.size() >= TRAMPAS_BASE:
		_brilla("cazador_astuto")


func _una_trampa(ctx: Dictionary, pos: Vector3, nodo: Node3D) -> Kit.Animado:
	var mec: Dictionary = ctx["mec"]
	var a := Kit.animado(_escena(), pos, float(mec.get("duracion", 20)))
	a.add_child(nodo)
	var listo := [false]
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if listo[0]:
			return
		for o in _enemigos(ctx["quien"]):
			if _plano(o.global_position - n.global_position).length() <= float(mec.get("radio", 1)) + _radio(o):
				listo[0] = true
				if ctx.has("al_activar_trampa"):
					(ctx["al_activar_trampa"] as Callable).call(n.global_position, o, nodo)
				_golpear_varios(ctx, [o], float(mec.get("pct", 0)))
				n.dur = n.t + 1.0
				return
	return a


# ------------------------------------------------------------------ búsqueda de objetivos

func _enemigos(quien: Node3D) -> Array:
	var r := []
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o != quien and is_instance_valid(o) and not (o.get("ko") == true):
			r.append(o)
	return r


func _radio(o: Node) -> float:
	var r = o.get("radio")
	return float(r) if r != null else RADIO_DEFECTO


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _mas_cercano(c: Vector3, alcance: float, excluir: Array = [], quien: Node3D = null, cono := Vector3.ZERO) -> Node3D:
	var mejor: Node3D = null
	var mejor_d := alcance
	for o in _enemigos(quien if quien else jugador):
		if o in excluir or (o.get("invisible") == true and o.get("visto") != true):
			continue                                   # a un jugador invisible no se le apunta (las áreas sí lo tocan)
		var v := _plano(o.global_position - c)
		if cono != Vector3.ZERO and v.length() > 0.3 and v.normalized().dot(cono) < 0.5:
			continue                                   # detrás o al lado: fuera del cono frontal (120°)
		var d := v.length() - _radio(o)
		if d <= mejor_d:
			mejor = o
			mejor_d = d
	return mejor


func _en_circulo(c: Vector3, r: float, quien: Node3D) -> Array:
	var res := []
	for o in _enemigos(quien):
		if _plano(o.global_position - c).length() <= r + _radio(o):
			res.append(o)
	return res


## Enemigos dentro de un círculo (para recetas que marcan a cada uno).
func en_circulo(c: Vector3, r: float, quien: Node3D) -> Array:
	return _en_circulo(c, r, quien)


func _en_cono(c: Vector3, dir: Vector3, r: float, angulo: float, quien: Node3D) -> Array:
	var res := []
	for o in _enemigos(quien):
		var v := _plano(o.global_position - c)
		if v.length() <= r + _radio(o) and (v.length() < 0.6 or rad_to_deg(v.normalized().angle_to(dir)) <= angulo / 2.0 + 10.0):
			res.append(o)
	return res


## Enemigos en la línea, ordenados del más cercano al más lejano.
func _en_linea(c: Vector3, dir: Vector3, largo: float, ancho: float, quien: Node3D) -> Array:
	var res := []
	for o in _enemigos(quien):
		var v := _plano(o.global_position - c)
		var a := v.dot(dir)
		if a >= -0.3 and a <= largo + _radio(o) and (v - dir * a).length() <= ancho / 2.0 + _radio(o):
			res.append([a, o])
	res.sort_custom(func(x, y) -> bool: return x[0] < y[0])
	return res.map(func(x): return x[1])


## [punto de choque, enemigo o null]: el primero en la línea o el final del alcance.
func _impacto_linea(c: Vector3, dir: Vector3, alcance: float, quien: Node3D) -> Array:
	var objs := _en_linea(c, dir, alcance, ANCHO_LINEA, quien)
	if objs.is_empty():
		return [c + dir * alcance + Vector3(0, 0, 0), null]
	return [objs[0].global_position, objs[0]]


# ------------------------------------------------------------------ utilidades

func _escena() -> Node:
	return get_tree().current_scene


func _frente() -> Vector3:
	return _frente_de(jugador)


## Sonidos al lanzar (local y remotos): el de su icono (hab_fuego, hab_hielo...) y los de lo que hace
## (curar, mejora, invocar, trampa, carrera, cargar). El del arma lo pone golpe_arma.gd al bajar el arma.
static var _iconos := {}


func _sonidos_al_lanzar(quien: Node3D, id: String, mec: Dictionary) -> void:
	var pos := quien.global_position + Vector3(0, 1, 0)
	var icono := icono_de(id)
	# varias capas a la vez (icono + arma + impacto + estado): cada una un poco más baja para no saturar
	if icono != "":
		Son.ef("hab_" + icono, pos, -3.0)
	var forma := str(mec.get("forma", ""))
	if mec.has("cura") or mec.has("cura_s") or mec.has("revive"):
		Son.ef("hab_curar", pos, -3.0)
	if mec.has("mejora") and forma in ["propio", "aliado", "circulo"]:
		Son.ef("hab_mejora", pos, -3.0)
	if mec.has("invoca"):
		Son.ef("hab_invocar", pos, -3.0)
	if forma == "trampa":
		Son.ef("hab_trampa", pos, -3.0)
	if mec.has("mov") or forma == "carga":
		Son.ef("hab_carrera", pos, -4.0)
	if float(mec.get("retraso", 0.0)) >= 0.4 or mec.get("canaliza", false):
		Son.ef("hab_cargar", pos, -4.0)


## Icono de una habilidad por id (de juego/datos/habilidades.json; sirve también para los remotos).
static func icono_de(id: String) -> String:
	if _iconos.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/habilidades.json"))
		_juntar_iconos(d)
	return str(_iconos.get(id, ""))


static func _juntar_iconos(o) -> void:
	if o is Dictionary:
		if o.has("id") and o.has("icono"):
			_iconos[str(o["id"])] = str(o["icono"])
		for v in o.values():
			_juntar_iconos(v)
	elif o is Array:
		for v in o:
			_juntar_iconos(v)


## ¿`o` está delante de `q` (cono frontal de 120°) y a menos de `alcance`?
func _delante(q: Node3D, o: Node3D, alcance: float) -> bool:
	var v := _plano(o.global_position - q.global_position)
	if v.length() - _radio(o) > alcance:
		return false
	return v.length() < 0.35 or v.normalized().dot(_frente_de(q)) >= 0.5


func _frente_de(q: Node3D) -> Vector3:
	var a: float = q.angulo() if q.has_method("angulo") else (q.get("_angulo") if q.get("_angulo") != null else 0.0)
	return Vector3(sin(a), 0, cos(a))


func _suelo(p: Vector3, y_defecto: float) -> float:
	if mundo != null and mundo.has_method("celda_de") and mundo.has_method("superficie"):
		var h = mundo.superficie(mundo.celda_de(p))
		if h != null and float(h) > -100.0:
			return float(h)
	return y_defecto


func _despues(t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		get_tree().create_timer(t).timeout.connect(f)
