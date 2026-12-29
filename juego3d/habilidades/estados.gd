extends Node3D
class_name Estados
## Efectos de estado sobre cualquier objetivo (jugador, jugador remoto, monstruo o muñeco). Se cuelga como hijo
## "Estados" del objetivo con Estados.de(objetivo). Lleva el tiempo de cada estado, su aspecto (cubitos, sin sangre)
## y lo que el objetivo debe consultar: mult_velocidad(), puede_mover(), puede_atacar(), prob_fallo().
##
##   frenado(valor %)   cubitos de escarcha en los pies; camina más lento
##   congelado          cubo de hielo translúcido alrededor; no se mueve ni ataca
##   aturdido           estrellitas girando sobre la cabeza; no se mueve ni ataca
##   derribado          se tumba de lado; no se mueve ni ataca
##   elevado(valor bloques) lo mandan por el aire: su modelo sube `valor` bloques (1,4 si no se dice), flota y cae; no se mueve, no salta ni
##                      ataca hasta que toca el suelo. Su cuerpo sigue abajo: los golpes le llegan igual. Con valor < 0 no lo sube: lo lleva
##                      quien lo agarró (criatura_tecnica.gd). Al que no se puede derribar, tampoco lo levantan.
##   paralizado         chispas de electricidad que le saltan por el cuerpo; no se mueve ni ataca (golpe de rayo del Mago)
##   enredado           enredaderas de cubitos verdes en las piernas; no se mueve (sí ataca)
##   quemado / veneno   llamitas naranjas / burbujas verdes que suben; daño cada 0,5 s (valor = daño total)
##   cegado(valor %)    "?" sobre la cabeza; falla ese % de sus golpes
##   provocado          (el "!" rojo lo dibuja la receta)
##   empujado / atraido se desliza (valor bloques) alejándose / acercándose a `desde`
##   debilitado(valor %) pega menos (flechita gris hacia abajo)   marcado(valor %) recibe más daño (mira roja)
##   escudo             burbuja que absorbe daño (ver escudo())
##   petrificado        estatua de piedra gris (copia del modelo en la pose del momento); no se mueve, no ataca, no usa
##                      habilidades; si estaba invisible queda a la vista. Al terminar: INMUNE a petrificar 3 s.
##   maldito            nube de chispas moradas y verdes; daño cada 1 s (valor = daño total). Con la pasiva Contagio
##                      (Brujo), cada tic puede petrificar 1 s y, si el maldito cae, la maldición salta a otro cercano.
##   pulgas(valor %)    pulguitas verdes saltando; ataca ese % más lento (mult_cadencia_estados)
##   aterrorizado       carita de fantasma encima; huye (se aleja de `desde` valor bloques) y no ataca
##   eclipsado          no ve el minimapa (lo consulta el HUD del jugador)
##   Del Chamán del Mastín tibetano (chaman.gd hace lo que hacen; recetas_maldicion.gd, cómo se ven):
##   mojado             una gota encima; la Corriente también lo alcanza
##   cuervo             lleva un cuervo en la cabeza: cada vez que ataca, lo pica
##   raton              es un ratoncito: camina, pero no ataca ni usa habilidades
##   clavado(valor)     tiene la sombra clavada en `desde`: no puede alejarse más de `valor` bloques; si lo intenta, lo trae de vuelta y lo marea
##   hilo               está atado a otros: lo que les haga el que los ató les llega a todos
##
## Aguante: los controles que le ponen a un jugador (CONTROL_TOTAL: los que le quitan el mando) no se encadenan sin fin, vengan de monstruos o de
## otros jugadores. Desde el primero corre una racha de RACHA_MAX segundos como mucho, aunque le peguen varios; cuando termina queda «firme»
## FIRME segundos: los golpes le duelen, pero ninguno lo vuelve a aturdir, levantar ni derribar. Entre jugadores conectados manda el servidor
## (gatos_vs_perros.lua P.aguantar, los mismos números); aquí se repite para que en todas las pantallas se vea lo mismo.
##
## PvP: un estado que el jugador le pone a otro jugador de la red se le manda (Red.estado_pvp) y él lo aplica en su
## juego con sus inmunidades y cartas (y los demás lo ven). Aquí queda la copia que se ve; el daño de quemado, veneno
## y maldito lo siguen contando estos tics, que le llegan como golpes (jugador_remoto.recibir_golpe).

const SonE := preload("res://juego3d/audio/son.gd")
const Estrellas := preload("res://juego3d/combate/estrellas.gd")
const BLOQUEAN_MOVER := ["congelado", "aturdido", "paralizado", "derribado", "elevado", "enredado", "petrificado", "aterrorizado"]
const BLOQUEAN_ATAQUE := ["congelado", "aturdido", "paralizado", "derribado", "elevado", "petrificado", "aterrorizado", "raton"]
const MALOS := ["frenado", "congelado", "aturdido", "paralizado", "derribado", "elevado", "enredado", "quemado", "veneno", "cegado", "provocado",
		"debilitado", "marcado", "petrificado", "maldito", "pulgas", "aterrorizado", "eclipsado", "mojado", "cuervo", "raton", "clavado", "hilo"]
const INMUNE_A := ["frenado", "congelado", "aturdido", "paralizado", "derribado", "elevado", "enredado", "empujado", "atraido", "petrificado",
		"aterrorizado", "raton", "clavado"]
## Control de estado (pasiva Cazador de almas del Brujo: +10% de daño a quien tenga alguno).
const CONTROL := ["aturdido", "congelado", "paralizado", "petrificado", "derribado", "elevado", "enredado", "aterrorizado", "raton", "clavado"]
## Los que le quitan el mando al jugador (ni se mueve ni ataca): entran en la regla del aguante. El enredado no: ahí todavía puede pelear. El ratón camina,
## pero no puede defenderse: también entra.
const CONTROL_TOTAL := ["aturdido", "congelado", "paralizado", "petrificado", "derribado", "elevado", "aterrorizado", "raton"]
const RACHA_MAX := 2.0               # lo más que un jugador pasa sin mando de una vez, contando desde el primer control
const RACHA_GRACIA := 0.25           # si entre un control y el siguiente pasa menos que esto, es la misma racha
const FIRME := 3.0                   # al recuperarse, segundos en que nadie lo puede volver a controlar
const NO_TUMBAN := ["derribado", "empujado", "elevado"]      # lo que no le entra al que está plantado (inderribable, Inamovible)
const ELEVADO_ALTO := 1.4            # bloques que sube si no se dice cuántos
const ELEVADO_SUBE := 0.20           # segundos de subida y de caída; en el medio flota
const ELEVADO_CAE := 0.24
const INMUNE_PETRIFICAR := 3.0       # al terminar una petrificación, no se puede volver a petrificar en 3 s
const DEL_CHAMAN := ["mojado", "cuervo", "raton", "clavado", "hilo"]      # las dibuja recetas_maldicion.gd
const TIRON_CADA := 1.4              # la sombra clavada: cada cuánto lo puede traer de vuelta
const PIEDRA := Color(0.58, 0.58, 0.6)
const COLORES_MALDICION := [Color(0.55, 0.25, 0.8), Color(0.4, 0.95, 0.45), Color(0.3, 0.12, 0.45)]

## true mientras se aplica un estado que llegó por la red (no se vuelve a mandar).
static var desde_red := false
## true mientras se aplica un control de un golpe básico de magia (golpe_magico.gd): el servidor lleva la espera de cada objetivo.
static var de_golpe := false

var objetivo: Node3D = null
var activos := {}            # tipo -> {hasta, valor, ...}
var _visual := {}            # tipo -> nodo
var _t := 0.0
var escudo_resto := 0.0
var _escudo_hasta := 0.0
var _escudo_nodo: Node3D = null
var _escudo_total := 0.0
var _alto := 2.0
var _rot_base := Vector3.ZERO
var _visual_obj: Node3D = null
var _sin_petrificar_hasta := 0.0
var _salto_maldicion := false
var firme_hasta := 0.0               # hasta cuándo no lo controlan los monstruos (el HUD o un kit lo pueden mirar)
var sin_golpe_hasta := 0.0           # hasta cuándo ningún golpe básico de magia lo vuelve a controlar
var _racha_desde := -1.0             # cuándo empezó la racha de controles en curso (-1 = ninguna)
var _racha_fin := 0.0                # cuándo se le pasa el último
var _dijo_firme := -9.0
var _aire := 0.0                     # a cuántos bloques del suelo va su modelo


static func de(obj: Node3D) -> Estados:
	if obj == null or not is_instance_valid(obj):
		return null
	var e := obj.get_node_or_null("Estados") as Estados
	if e == null:
		e = Estados.new()
		e.name = "Estados"
		e.objetivo = obj
		obj.add_child(e)
	return e


## El estado que tenga (o null) sin crear el nodo.
static func si_hay(obj: Node3D) -> Estados:
	return obj.get_node_or_null("Estados") as Estados if obj != null and is_instance_valid(obj) else null


func _ready() -> void:
	var a = objetivo.get("datos")
	if a is Dictionary and a.has("alto"):
		_alto = float(a["alto"])
	elif objetivo.has_method("cabeza"):
		_alto = objetivo.cabeza().y - objetivo.global_position.y
	elif objetivo.has_method("sobra"):
		_alto += objetivo.sobra()
	_visual_obj = _nodo_visual()
	if _visual_obj != null:
		_rot_base = _visual_obj.rotation


func _ahora() -> float:
	return Time.get_ticks_msec() / 1000.0


func tiene(tipo: String) -> bool:
	return activos.has(tipo) and float(activos[tipo]["hasta"]) > _ahora()


## Aplica un estado `s` segundos. valor: % (frenado, cegado), daño total (quemado, veneno) o bloques (empujado).
func aplicar(tipo: String, s: float, valor := 0.0, desde := Vector3.ZERO, quien: Node = null) -> void:
	if objetivo.has_method("mult_duracion_estado"):         # cartas del jugador: inmunidades y estados más cortos
		s *= float(objetivo.mult_duracion_estado(tipo))
	if s > 0.0 and not desde_red and objetivo.has_method("prob_resistir_estado") and randf() < float(objetivo.prob_resistir_estado(tipo)):
		resistido(tipo)                                        # Vitalidad, Inteligencia y Suerte (los de otro jugador los tira el servidor)
		return
	if quien != null and is_instance_valid(quien) and quien.has_method("mult_duracion_que_aplica"):
		s *= float(quien.mult_duracion_que_aplica(tipo))
	if s <= 0.0:
		return
	if _de_la_red() and not desde_red:
		Red.estado_pvp(str(objetivo.get("id")), tipo, s, valor, de_golpe,
				desde if tipo in ["atraido", "empujado", "clavado"] and quien is Node3D and (quien as Node3D).global_position.distance_to(desde) > 0.5 else Vector3.INF)
	if tipo in NO_TUMBAN and objetivo.get("inderribable_hasta") != null and float(objetivo.get("inderribable_hasta")) > _ahora():
		return
	if tipo in NO_TUMBAN and _inamovible():
		return
	if tipo in INMUNE_A and objetivo.get("inmune_hasta") != null and float(objetivo.get("inmune_hasta")) > _ahora():
		return
	if tipo in CONTROL_TOTAL and _tiene_aguante(quien):
		s = _aguantar(s)
		if s <= 0.0:
			return
	if tipo == "petrificado":
		if _ahora() < _sin_petrificar_hasta:
			Kit.texto(get_tree().current_scene, global_position + Vector3(0, _alto + 0.6, 0), "Inmune", Color(0.8, 0.8, 0.85), 34, 0.6)
			return
		_revelar()
		if not tiene("petrificado"):
			SonE.ef("impacto_contundente", global_position + Vector3(0, 1, 0), -4.0)
			Kit.estallido(get_tree().current_scene, global_position + Vector3(0, _alto * 0.5, 0),
					[PIEDRA, Color(0.45, 0.45, 0.48), Color(0.75, 0.75, 0.78)], 14, 2.5, 0.45, 0.14, 4.0)
	var hasta := _ahora() + s
	var d := {"hasta": hasta, "valor": valor, "desde": desde, "quien": quien, "t": 0.0, "dur": s}
	if tipo in ["quemado", "veneno"] and _lo_controla_un_monstruo(quien) and quien.has_meta("sus_tics_duelen") and objetivo.has_method("recibir_tic"):
		d["duele"] = true                                    # al jugador de este juego: solo el de los monstruos que lo piden (criatura_tecnica.gd)
	if activos.has(tipo) and tipo in ["quemado", "veneno"]:
		if d.has("duele") and activos[tipo].has("duele"):
			d["valor"] = valor + maxf(0.0, float(activos[tipo]["valor"]) - float(activos[tipo].get("pagado", 0.0)))      # lo que le quedaba por quitar
		else:
			d["valor"] = valor + float(activos[tipo]["valor"]) * maxf(0.0, (float(activos[tipo]["hasta"]) - _ahora()) / float(activos[tipo]["dur"]))
	if tipo == "elevado":
		d["valor"] = ELEVADO_ALTO if valor == 0.0 else valor
		d["de"] = _aire                                      # si ya iba por el aire, sigue desde ahí
		if objetivo.has_method("desmontar"):
			objetivo.desmontar()
		if valor >= 0.0 and not activos.has("elevado"):
			SonE.ef("salto", global_position + Vector3(0, 1, 0), 0.0, 1.25)
			Kit.anillo(get_tree().current_scene, global_position, 0.3, 1.1, [Color(0.85, 0.95, 1.0, 0.8), Color(1, 1, 1, 0.7)], 0.35, 18, 0.13)
	if tipo == "aturdido" and not activos.has("aturdido"):
		SonE.ef("hab_aturdido", global_position + Vector3(0, 1.5, 0), -3.0)
	if tipo == "maldito":
		if activos.has("maldito"):
			d["valor"] = valor + float(activos["maldito"]["valor"]) * maxf(0.0, (float(activos["maldito"]["hasta"]) - _ahora()) / float(activos["maldito"]["dur"]))
		var lz = quien.get("lanzador") if quien != null and is_instance_valid(quien) else null
		d["contagio"] = lz != null and lz.has_method("_pasiva") and lz._pasiva("contagio")
		d["contagio_p"] = lz._pv("contagio") / 100.0 if d["contagio"] else 0.0     # 15% en el rango 1, sube con el rango
		d["lanzador"] = lz
		_salto_maldicion = false
	if tipo == "aterrorizado" and valor <= 0.0:
		d["valor"] = 2.0
	activos[tipo] = d
	if quien == null or not load("res://juego3d/habilidades/recetas_golden_clases.gd").pone_estado(tipo, objetivo, quien, s):      # los que pone el Golden Retriever con esqueleto se ven a su manera
		_crear_visual(tipo)
	_sincronizar_objetivo()


## Congelado, paralizado, aturdido, petrificado o enredado por un golpe básico de magia. No se encadenan: después de uno, a este objetivo ningún
## golpe básico lo controla de nuevo por GolpeMagico.inmune_s(). Devuelve si entró.
func control_de_golpe(tipo: String, s: float, quien: Node3D) -> bool:
	if _ahora() < sin_golpe_hasta:
		return false
	espera_de_golpe(s)
	de_golpe = true
	aplicar(tipo, s, 0.0, quien.global_position if quien != null else global_position, quien)
	de_golpe = false
	return true


## No le entró: lo dice y, si ya se lo habíamos puesto en esta pantalla (otro jugador, el servidor avisa después), se lo saca.
func resistido(tipo: String) -> void:
	if activos.has(tipo):
		activos.erase(tipo)
		_quitar_visual(tipo)
		_sincronizar_objetivo()
	if is_inside_tree():
		Kit.texto(get_tree().current_scene, global_position + Vector3(0, _alto + 0.6, 0), "¡Resistido!", Color(0.8, 0.95, 1.0), 40, 0.7)


func espera_de_golpe(s: float) -> void:
	sin_golpe_hasta = _ahora() + s + GolpeMagico.inmune_s()


## Le saca esos estados, si los tiene. avisa: a otro jugador conectado se los saca también en su juego (las maldiciones que reventó la lechuza).
func quitar(tipos: Array, avisa := false) -> void:
	var habia := false
	for t in tipos:
		if activos.has(t):
			habia = true
			activos.erase(t)
			_quitar_visual(t)
	if habia:
		_sincronizar_objetivo()
		if avisa and _de_la_red():
			Red.estado_pvp(str(objetivo.get("id")), "sin_maldicion", 0.1, 0.0)


## Que se le pase antes: a lo más, en `s` segundos.
func acorta(tipo: String, s: float) -> void:
	if tiene(tipo):
		activos[tipo]["hasta"] = minf(float(activos[tipo]["hasta"]), _ahora() + s)


## El cuervo que lleva en la cabeza lo picotea.
func pica() -> void:
	var c = _visual.get("cuervo")
	if is_instance_valid(c) and c.has_method("pica"):
		c.pica()


func quitar_malos() -> void:
	for t in activos.keys():
		if t in MALOS:
			activos.erase(t)
			_quitar_visual(t)
			if t == "petrificado":
				_fin_petrificado()
	_racha_fin = minf(_racha_fin, _ahora())                # se los limpiaron: la racha termina ahí
	_sincronizar_objetivo()


## ¿Se lo está poniendo un monstruo a un jugador de este juego? (lo que llega por la red es de otro jugador)
func _lo_controla_un_monstruo(quien: Node) -> bool:
	return not desde_red and objetivo.has_method("mult_duracion_estado") and quien != null and is_instance_valid(quien) and quien.is_in_group("monstruos")


## ¿Entra en la regla del aguante? Un jugador (el de este juego, uno de la red o un bot) al que controla cualquiera que no sea él mismo.
func _tiene_aguante(quien: Node) -> bool:
	return (objetivo.has_method("mult_duracion_estado") or objetivo.has_method("es_jugador_red")) \
			and (desde_red or (quien != null and is_instance_valid(quien) and quien != objetivo))


## Cuánto de esos `s` segundos de control le entran de verdad: nada si está firme, y nunca más de lo que le queda a la racha.
func _aguantar(s: float) -> float:
	var ahora := _ahora()
	_cerrar_racha()
	if ahora < firme_hasta:
		_decir_firme()
		return 0.0
	if _racha_desde < 0.0:
		_racha_desde = ahora
		_racha_fin = ahora
	s = minf(s, _racha_desde + RACHA_MAX - ahora)
	if s < 0.08:
		return 0.0
	_racha_fin = maxf(_racha_fin, ahora + s)
	return s


func _decir_firme() -> void:
	if _ahora() - _dijo_firme > 0.8 and is_inside_tree():
		_dijo_firme = _ahora()
		Kit.texto(get_tree().current_scene, global_position + Vector3(0, _alto + 0.6, 0), "¡Firme!", Color(1.0, 0.88, 0.45), 40, 0.7)


## El servidor dice que está firme: ese control no le entró. En la pantalla del que se lo puso ya se veía, así que se lo saca.
func firme(tipo: String) -> void:
	if not objetivo.has_method("mult_duracion_estado") and activos.has(tipo):
		activos.erase(tipo)
		_quitar_visual(tipo)
		_sincronizar_objetivo()
	_decir_firme()


## Se le pasó el último control: desde ahí, firme.
func _cerrar_racha() -> void:
	if _racha_desde >= 0.0 and _ahora() > _racha_fin + RACHA_GRACIA:
		_racha_desde = -1.0
		firme_hasta = _racha_fin + FIRME
		if firme_hasta > _ahora() and is_inside_tree():
			var a := Kit.aura(self, [Color(1.0, 0.84, 0.35), Color(1.0, 0.96, 0.75)], firme_hasta - _ahora(), 0.62, 0.5, 0.09, 0.075)
			a.name = "Firme"


## Sin mando de una vez: cuánto lleva la racha en curso (0 = manda él).
func racha() -> float:
	return _ahora() - _racha_desde if _racha_desde >= 0.0 and _ahora() < _racha_fin else 0.0


func mult_velocidad() -> float:
	var m := 1.0
	if tiene("frenado"):
		m *= 1.0 - clampf(float(activos["frenado"]["valor"]) / 100.0, 0.0, 0.9)
	if tiene("raton"):
		m *= 0.75                                              # patas cortas
	return m


func puede_mover() -> bool:
	for t in BLOQUEAN_MOVER:
		if tiene(t):
			return false
	return true


func puede_atacar() -> bool:
	for t in BLOQUEAN_ATAQUE:
		if tiene(t):
			return false
	return true


## Daño que hace el objetivo (debilitado) y que recibe (marcado).
func mult_danio_hecho() -> float:
	return 1.0 - clampf(float(activos["debilitado"]["valor"]) / 100.0, 0.0, 0.9) if tiene("debilitado") else 1.0


func mult_danio_recibido() -> float:
	return 1.0 + float(activos["marcado"]["valor"]) / 100.0 if tiene("marcado") else 1.0


## ¿Tiene algún control de estado? (Cazador de almas)
func con_control() -> bool:
	for t in CONTROL:
		if tiene(t):
			return true
	return false


## Ataca más lento (Maldición de pulgas): multiplica el tiempo entre ataques.
func mult_cadencia() -> float:
	return 1.0 + clampf(float(activos["pulgas"]["valor"]) / 100.0, 0.0, 2.0) if tiene("pulgas") else 1.0


## Petrificado: si estaba invisible o en sigilo, queda a la vista.
func _revelar() -> void:
	if _de_la_red() and not desde_red:
		Red.estado_pvp(str(objetivo.get("id")), "revelar", 0.5, 0.0)
	if objetivo.get("invisible") != true:
		return
	var lz = objetivo.get("lanzador")
	if lz != null and lz.has_method("_ponerse_invisible"):
		lz.mejoras.erase("invisible")
		lz.mejoras.erase("primer_golpe")
		lz._ponerse_invisible(false)
	else:
		objetivo.set("invisible", false)
		if _visual_obj != null:
			_visual_obj.visible = true
	Kit.texto(get_tree().current_scene, global_position + Vector3(0, _alto + 0.8, 0), "¡Revelado!", Color(0.85, 0.85, 0.9), 40)


## Se rompe la piedra: cubitos grises y 3 s sin poder volver a petrificarlo.
func _fin_petrificado() -> void:
	_sin_petrificar_hasta = _ahora() + INMUNE_PETRIFICAR
	if is_inside_tree():
		Kit.estallido(get_tree().current_scene, global_position + Vector3(0, _alto * 0.5, 0),
				[PIEDRA, Color(0.45, 0.45, 0.48), Color(0.8, 0.8, 0.82)], 22, 3.5, 0.55, 0.14, 6.0)


## El maldito cayó: con Contagio, la maldición que le quedaba salta al enemigo más cercano (5 bloques).
func _saltar_maldicion() -> void:
	if _salto_maldicion or not activos.has("maldito"):
		return
	_salto_maldicion = true
	var d: Dictionary = activos["maldito"]
	var lz = d.get("lanzador")
	var quien = d.get("quien")
	if not bool(d.get("contagio", false)) or lz == null or not is_instance_valid(lz) or quien == null or not is_instance_valid(quien):
		return
	var resto := maxf(0.0, float(d["hasta"]) - _ahora())
	if resto < 0.5:
		return
	var mejor: Node3D = null
	for o in lz.en_circulo(global_position, 5.0, quien):
		if o != objetivo and is_instance_valid(o) and o.get("ko") != true and (mejor == null or
				o.global_position.distance_to(global_position) < mejor.global_position.distance_to(global_position)):
			mejor = o
	if mejor == null:
		return
	var valor := float(d["valor"]) * resto / float(d["dur"])
	Kit.rayo(get_tree().current_scene, global_position + Vector3(0, 1, 0), mejor.global_position + Vector3(0, 1, 0), COLORES_MALDICION, 0.3, 0.4, 0.1)
	Estados.de(mejor).aplicar("maldito", resto, valor, global_position, quien)
	lz._brilla("contagio")


func prob_fallo() -> float:
	return clampf(float(activos["cegado"]["valor"]) / 100.0, 0.0, 1.0) if tiene("cegado") else 0.0


## Cuánto le queda al escudo: 1 entero, 0 gastado o sin escudo.
func escudo_queda() -> float:
	return clampf(escudo_resto / _escudo_total, 0.0, 1.0) if _escudo_total > 0.0 and _escudo_hasta > 0.0 else 0.0


## Escudo que absorbe `cantidad` de daño por `s` segundos. Burbuja translúcida del color pedido; con alfa 0 no hay burbuja (la dibuja otro: la nieve del Mastín tibetano).
func escudo(cantidad: float, s: float, color := Color(1.0, 0.85, 0.35, 0.28), borde := Color(1.0, 0.92, 0.55)) -> void:
	escudo_resto = cantidad
	_escudo_total = cantidad
	_escudo_hasta = _ahora() + s
	if is_instance_valid(_escudo_nodo):
		_escudo_nodo.queue_free()
	_escudo_nodo = null
	if color.a <= 0.0:
		return
	_escudo_nodo = Node3D.new()
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 1.25
	sm.height = 2.5
	sm.radial_segments = 12
	sm.rings = 6
	mi.mesh = sm
	mi.material_override = Kit.mat_propio(color)
	mi.position.y = _alto * 0.5
	_escudo_nodo.add_child(mi)
	for i in 16:
		var c := Kit.cubo(borde, 0.16)
		var a := TAU * i / 16.0
		c.position = Vector3(cos(a) * 1.25, _alto * 0.5 + sin(a * 2.0) * 0.4, sin(a) * 1.25)
		_escudo_nodo.add_child(c)
	add_child(_escudo_nodo)


## Pasa el daño por el escudo; devuelve lo que queda. Si se gasta, la burbuja se agrieta y desaparece.
func absorber(danio: float) -> float:
	if escudo_resto <= 0.0 or _ahora() > _escudo_hasta:
		return danio
	var usa := minf(escudo_resto, danio)
	escudo_resto -= usa
	if usa > 0.0:
		SonE.ef("bloqueo", global_position + Vector3(0, 1, 0))
	if is_instance_valid(_escudo_nodo):
		_grietas(_escudo_nodo)
		if escudo_resto <= 0.0:
			Kit.estallido(get_tree().current_scene, global_position + Vector3(0, _alto * 0.5, 0),
					[Color(1.0, 0.92, 0.55), Color(1, 1, 1)], 26, 4.0, 0.5)
			_escudo_nodo.queue_free()
	return danio - usa


func _grietas(n: Node3D) -> void:
	# la burbuja se agrieta según cuánto se gastó: se apagan cubos del borde
	var f := escudo_resto / maxf(1.0, _escudo_total)
	var cubos := n.get_children().slice(1)
	for i in cubos.size():
		(cubos[i] as Node3D).visible = float(i) / cubos.size() < f + 0.1


func _process(delta: float) -> void:
	_t += delta
	var ahora := _ahora()
	var cambio := false
	for tipo in activos.keys():
		var d: Dictionary = activos[tipo]
		if float(d["hasta"]) <= ahora:
			if bool(d.get("duele", false)):                      # el último pedacito: en total quita lo que dice, ni más ni menos
				var falta := float(d["valor"]) - float(d.get("pagado", 0.0))
				if falta >= 1.0:
					objetivo.recibir_tic(int(round(falta)))
			activos.erase(tipo)
			_quitar_visual(tipo)
			if tipo == "petrificado":
				_fin_petrificado()
			cambio = true
			continue
		match tipo:
			"maldito":
				if objetivo.get("ko") == true or (objetivo.get("vida") != null and float(objetivo.get("vida")) <= 0.0):
					_saltar_maldicion()
					continue
				d["t"] = float(d["t"]) + delta
				if float(d["t"]) >= 1.0:
					d["t"] = 0.0
					var por_tic := float(d["valor"]) / maxf(1.0, float(d["dur"]))
					if por_tic >= 1.0 and objetivo.has_method("recibir_golpe"):
						objetivo.recibir_golpe(int(round(por_tic)))
					if bool(d.get("contagio", false)) and randf() < float(d.get("contagio_p", 0.15)) and not tiene("petrificado"):
						aplicar("petrificado", 1.0, 0.0, Vector3(d["desde"]), d.get("quien"))
						var lz = d.get("lanzador")
						if lz != null and is_instance_valid(lz):
							lz._brilla("contagio")
					if objetivo.get("ko") == true or (objetivo.get("vida") != null and float(objetivo.get("vida")) <= 0.0):
						_saltar_maldicion()
			"quemado", "veneno":
				d["t"] = float(d["t"]) + delta
				if float(d["t"]) >= 0.5:
					d["t"] = 0.0
					var por_tick := float(d["valor"]) / maxf(1.0, float(d["dur"]) / 0.5)
					if por_tick >= 1.0 and objetivo.has_method("recibir_golpe"):
						objetivo.recibir_golpe(int(round(por_tick)))
					elif por_tick >= 1.0 and bool(d.get("duele", false)):
						por_tick = minf(por_tick, float(d["valor"]) - float(d.get("pagado", 0.0)))
						if por_tick >= 1.0:
							objetivo.recibir_tic(int(round(por_tick)))
							d["pagado"] = float(d.get("pagado", 0.0)) + round(por_tick)
			"cuervo":
				load("res://juego3d/habilidades/chaman.gd").mira_el_cuervo(self, d)
			"clavado":
				_sujeta(d, delta)
			"empujado", "atraido", "aterrorizado":
				var v: Vector3 = objetivo.global_position - Vector3(d["desde"])
				v.y = 0.0
				if v.length() > 0.3:
					var signo := -1.0 if tipo == "atraido" else 1.0
					var paso := v.normalized() * signo * float(d["valor"]) / float(d["dur"]) * delta
					_mover_objetivo(paso)
	if _escudo_hasta > 0.0 and ahora > _escudo_hasta:
		_escudo_hasta = 0.0
		escudo_resto = 0.0
		if is_instance_valid(_escudo_nodo):
			_escudo_nodo.queue_free()
	if is_instance_valid(_escudo_nodo):
		_escudo_nodo.rotation.y += delta * 0.8
	_cerrar_racha()
	_volar()
	# el hielo sigue al objetivo, el derribo inclina su modelo
	if _visual.has("derribado") and _visual_obj != null and not _actua_solo():
		_visual_obj.rotation.z = lerp_angle(_visual_obj.rotation.z, PI / 2.2, clampf(12.0 * delta, 0.0, 1.0))
	if cambio:
		_sincronizar_objetivo()


## Elevado: sube rápido, flota moviendo las patas en el aire y cae cada vez más rápido. Se escribe en cada cuadro porque el jugador
## y los monstruos devuelven solos su modelo a su lugar.
func _volar() -> void:
	if not activos.has("elevado") or _visual_obj == null or not is_instance_valid(_visual_obj):
		return
	if objetivo.get("ko") == true:                            # cayó derrotado en el aire: al suelo, que ya se tumba solo
		activos.erase("elevado")
		_quitar_visual("elevado")
		_sincronizar_objetivo()
		return
	var d: Dictionary = activos["elevado"]
	if float(d["valor"]) < 0.0:
		return                                                # lo lleva el que lo agarró
	var dur := maxf(0.05, float(d["dur"]))
	var t := dur - (float(d["hasta"]) - _ahora())
	var sube := minf(ELEVADO_SUBE, dur * 0.4)
	var cae := minf(ELEVADO_CAE, dur * 0.45)
	var k := clampf(t / sube, 0.0, 1.0)
	_aire = lerpf(float(d["de"]), float(d["valor"]), 1.0 - (1.0 - k) * (1.0 - k)) + 0.06 * sin(t * 7.0) * k
	var c := clampf((t - (dur - cae)) / cae, 0.0, 1.0)
	_aire = maxf(0.0, _aire * (1.0 - c * c))
	_visual_obj.position.y = _aire
	_visual_obj.rotation.x = (-0.38 + 0.16 * sin(t * 11.0)) * k * (1.0 - c)


## Tocó el suelo.
func _aterrizar() -> void:
	_aire = 0.0
	if _visual_obj == null or not is_instance_valid(_visual_obj) or objetivo.get("ko") == true:
		return
	_visual_obj.position.y = 0.0
	_visual_obj.rotation.x = _rot_base.x
	if not is_inside_tree():
		return
	if objetivo.has_method("mult_duracion_estado"):
		_visual_obj.scale = Vector3(1.16, 0.78, 1.16)         # se aplasta al caer (jugador3d.gd lo devuelve a su tamaño)
	SonE.ef("aterrizar", global_position, 0.0, 0.9)
	Kit.estallido(get_tree().current_scene, global_position + Vector3(0, 0.15, 0),
			[Color(0.8, 0.74, 0.62), Color(0.66, 0.58, 0.46)], 14, 2.4, 0.45, 0.13, 6.0, 0.35, true)


## La sombra clavada: al llegar al borde, el elástico lo trae de vuelta y queda mareado un momento. Más allá del borde no pasa.
func _sujeta(d: Dictionary, delta: float) -> void:
	var v: Vector3 = objetivo.global_position - Vector3(d["desde"])
	v.y = 0.0
	var sobra := v.length() - float(d["valor"])
	if sobra <= 0.0 or tiene("elevado"):
		return
	_mover_objetivo(-v.normalized() * minf(sobra, (sobra * 12.0 + 1.5) * delta))
	if _ahora() - float(d.get("tiron", -9.0)) < TIRON_CADA:
		return
	d["tiron"] = _ahora()
	var c = _visual.get("clavado")
	if is_instance_valid(c) and c.has_method("tira"):
		c.tira()
	if not _de_la_red():                                       # al jugador conectado se lo hace su propio juego
		var q: Node = d["quien"] if is_instance_valid(d.get("quien")) else objetivo
		aplicar("atraido", 0.22, v.length() * 0.9, Vector3(d["desde"]), q)
		aplicar("aturdido", 0.6, 0.0, Vector3(d["desde"]), q)


## Otro jugador conectado (no un bot): sus estados los aplica su juego.
func _de_la_red() -> bool:
	return objetivo.has_method("es_jugador_red") and objetivo.es_jugador_red()


func _mover_objetivo(paso: Vector3) -> void:
	if objetivo.has_method("correrse"):                       # el muñeco de práctica: está clavado
		objetivo.correrse(paso)
		return
	if _de_la_red():
		return                                   # se mueve él (en su juego) y lo vemos por su posición
	if objetivo.has_method("recibir_golpe_bot"):
		objetivo.set("_p", objetivo.get("_p") + paso)      # bot: se mueve por su posición
	elif objetivo is CharacterBody3D:
		(objetivo as CharacterBody3D).move_and_collide(paso)
	else:
		objetivo.global_position += paso


## Propiedades simples que el objetivo puede leer sin conocer esta clase.
func _sincronizar_objetivo() -> void:
	if "mult_estados" in objetivo:
		objetivo.set("mult_estados", mult_velocidad())
	if "puede_mover_estados" in objetivo:
		objetivo.set("puede_mover_estados", puede_mover())
	if "puede_atacar_estados" in objetivo:
		objetivo.set("puede_atacar_estados", puede_atacar())
	if "fallo_estados" in objetivo:
		objetivo.set("fallo_estados", prob_fallo())
	if "mult_danio_estados" in objetivo:
		objetivo.set("mult_danio_estados", mult_danio_hecho())
	if "mult_cadencia_estados" in objetivo:
		objetivo.set("mult_cadencia_estados", mult_cadencia())


## Criaturas con animaciones propias para aturdirse y caerse (la ardilla: "cae_sola" en su kit): no hay que tumbarlas ni ponerles estrellitas.
func _actua_solo() -> bool:
	var k = objetivo.get("_kit") if is_instance_valid(objetivo) else null
	return k != null and is_instance_valid(k) and k.get("cae_sola") == true


func _nodo_visual() -> Node3D:
	for p in ["modelo", "_modelo"]:
		var n = objetivo.get(p)
		if n is Node3D:
			return n
	return objetivo


# ------------------------------------------------------------------ aspecto de cada estado

func _crear_visual(tipo: String) -> void:
	if _visual.has(tipo) and is_instance_valid(_visual[tipo]):
		return
	var n: Node3D = null
	if tipo in DEL_CHAMAN:
		_visual[tipo] = load("res://juego3d/habilidades/recetas_maldicion.gd").marca(self, tipo)
		return
	match tipo:
		"frenado":
			var a := Kit.aura(self, [Color(0.75, 0.92, 1.0), Color(1, 1, 1)], 600.0, 0.55, 0.4, 0.09, 0.1)
			n = a
		"congelado":
			n = Node3D.new()
			var mi := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(1.5, _alto + 0.4, 1.5)
			mi.mesh = bm
			mi.material_override = Kit.mat(Color(0.6, 0.88, 1.0, 0.45))
			mi.position.y = (_alto + 0.4) / 2.0
			n.add_child(mi)
			for i in 10:
				var c := Kit.cubo(Color(0.9, 0.98, 1.0), 0.16)
				c.position = Vector3(randf_range(-0.75, 0.75), randf_range(0.1, _alto + 0.3), [-0.76, 0.76].pick_random())
				n.add_child(c)
			add_child(n)
		"aturdido":
			n = Node3D.new()
			n.position.y = _alto - 1.9
			add_child(n)
			if not _actua_solo():
				n.add_child(Estrellas.new())
		"paralizado":
			n = _chispas()
		"derribado":
			n = Node3D.new()
			add_child(n)
		"elevado":
			n = Kit.aura(self, [Color(0.88, 0.96, 1.0), Color(0.7, 0.86, 1.0)], 600.0, 0.55, 0.5, 0.05, 0.09)      # el aire que lo sostiene
		"enredado":
			n = Node3D.new()
			var ya: bool = float(objetivo.get_meta("amarra_propia", 0.0)) > Time.get_ticks_msec() / 1000.0      # las ramas ya las dibuja otro (recetas_mau.gd)
			var verdes := [Color(0.28, 0.62, 0.25), Color(0.4, 0.75, 0.3), Color(0.2, 0.48, 0.2)]
			for i in (0 if ya else 34):
				var a := i * 0.62
				var c := Kit.cubo(verdes[i % 3], 0.17)
				c.position = Vector3(cos(a) * 0.55, 0.05 + i * 0.035, sin(a) * 0.55)
				n.add_child(c)
			for i in (0 if ya else 5):
				var hoja := Kit.cubo(Color(0.5, 0.85, 0.35), 0.14)
				hoja.position = Vector3(cos(i * 1.3) * 0.7, 0.3 + i * 0.22, sin(i * 1.3) * 0.7)
				n.add_child(hoja)
			add_child(n)
		"quemado":
			n = Kit.aura(self, [Color(1.0, 0.55, 0.15), Color(1.0, 0.82, 0.25), Color(0.9, 0.25, 0.1)], 600.0, 0.4, _alto, 0.06, 0.12)
		"veneno":
			n = Kit.aura(self, [Color(0.45, 0.85, 0.3), Color(0.65, 0.95, 0.4), Color(0.3, 0.65, 0.25)], 600.0, 0.4, _alto, 0.08, 0.13)
		"cegado":
			n = _sobre(Kit.glifo(["XXX", "..X", ".XX", ".X.", "...", ".X."], {"X": Color(0.95, 0.95, 1.0)}, 0.11, 2))
		"debilitado":
			n = _sobre(Kit.glifo([".X.", ".X.", "XXX", ".X."], {"X": Color(0.55, 0.55, 0.62)}, 0.1, 2))
			n.position.y = _alto + 0.5
		"marcado":
			n = _sobre(Kit.glifo(["..X..", ".XXX.", "XX.XX", ".XXX.", "..X.."], {"X": Color(0.95, 0.2, 0.18)}, 0.12, 1))
			var gira := Kit.animado(n, n.global_position if n.is_inside_tree() else Vector3.ZERO, 600.0)
			gira.paso = func(_a: Kit.Animado, _f: float, dt: float) -> void: n.get_child(0).rotation.z += dt * 2.0
		"provocado":
			pass                              # el "!" rojo lo pone la receta (Grito de guerra, Provocar)
		"petrificado":
			# estatua: copia opaca gris del modelo en la pose del momento, un poco más grande para taparlo
			n = Node3D.new()
			if _visual_obj != null and _visual_obj != objetivo and objetivo.get("_kit") == null:     # los de kit se vuelven piedra solos
				var est := Kit.silueta(_visual_obj, PIEDRA)
				var piedra := Kit.mat(PIEDRA)              # opaca: estatua, no fantasma
				for mi in est.get_children():
					(mi as MeshInstance3D).material_override = piedra
				est.scale = Vector3.ONE * 1.05
				est.position.y = -0.03
				_visual_obj.add_child(est)
				n.set_meta("estatua", est)
			for i in 8:
				var g := Kit.cubo([Color(0.42, 0.42, 0.45), Color(0.7, 0.7, 0.72)][i % 2], 0.12)
				var a := TAU * i / 8.0
				g.position = Vector3(cos(a) * 0.55, randf_range(0.1, _alto * 0.8), sin(a) * 0.55)
				n.add_child(g)
			add_child(n)
		"maldito":
			n = Kit.aura(self, COLORES_MALDICION, 600.0, 0.45, _alto, 0.1, 0.11)
		"pulgas":
			n = Kit.aura(self, [Color(0.35, 0.85, 0.3), Color(0.2, 0.55, 0.2)], 600.0, 0.35, 0.6, 0.06, 0.07)
			n.position.y = _alto - 0.7
		"aterrorizado":
			n = _sobre(Kit.glifo([".XXX.", "X.X.X", "XXXXX", "XXXXX", "X.X.X"], {"X": Color(0.75, 0.95, 1.0)}, 0.1, 2))
		"eclipsado":
			pass                              # lo dibuja la receta (Eclipse); el HUD esconde el minimapa
	if n != null:
		_visual[tipo] = n


## Paralizado: rayitos que le saltan de un lado a otro del cuerpo, cada uno en otro lugar, y un rayo sobre la cabeza.
func _chispas() -> Node3D:
	var n := Node3D.new()
	add_child(n)
	var luces := [Color(1.0, 0.9, 0.3), Color(1.0, 1.0, 0.85), Color(1.0, 0.72, 0.15)]
	var rayos: Array[Node3D] = []
	for i in 5:
		var r := Node3D.new()
		var p := Vector3(0, 0, 0)
		for k in 7:
			var c := Kit.cubo(luces[(i + k) % 3], 0.1 if k % 2 == 0 else 0.075)
			c.position = p
			p += Vector3(0.1 * (1.0 if k % 3 != 1 else -1.4), 0.13, 0.05 * (1.0 if k % 2 == 0 else -1.0))
			r.add_child(c)
		n.add_child(r)
		rayos.append(r)
	var salta := func() -> void:
		for r in rayos:
			var a := randf() * TAU
			r.visible = randf() < 0.75
			r.position = Vector3(cos(a) * 0.62, randf_range(0.15, maxf(0.4, _alto - 0.8)), sin(a) * 0.62)
			r.rotation = Vector3(randf_range(-0.5, 0.5), a, randf_range(-1.1, 1.1))
	salta.call()
	var reloj := Timer.new()
	reloj.wait_time = 0.07
	reloj.autostart = true
	reloj.timeout.connect(salta)
	n.add_child(reloj)
	var cartel := Kit.Cartel.new()
	cartel.add_child(Kit.glifo(["..XX", ".XX.", "XXXX", "..X.", ".X.."], {"X": Color(1.0, 0.88, 0.25)}, 0.1, 2))
	cartel.position.y = _alto + 0.6
	n.add_child(cartel)
	SonE.ef("hab_electricidad", global_position + Vector3(0, 1, 0), -7.0, 1.3)
	return n


func _sobre(g: Node3D) -> Node3D:
	var c := Kit.Cartel.new()
	c.add_child(g)
	c.position.y = _alto + 0.6
	add_child(c)
	return c


func _quitar_visual(tipo: String) -> void:
	if _visual.has(tipo):
		var n = _visual[tipo]
		if is_instance_valid(n):
			if n.has_meta("estatua") and is_instance_valid(n.get_meta("estatua")):
				(n.get_meta("estatua") as Node).queue_free()
			if n.has_method("irse"):
				n.irse()                                       # las del Chamán se despiden: el cuervo sale volando, los clavos saltan
			else:
				n.queue_free()
		_visual.erase(tipo)
	if tipo == "derribado" and _visual_obj != null:
		_visual_obj.rotation.z = _rot_base.z
	if tipo == "elevado":
		_aterrizar()


## Si el objetivo desaparece maldito (monstruo derrotado), la maldición alcanza a saltar (Contagio).
func _exit_tree() -> void:
	if activos.has("maldito") and not _salto_maldicion:
		var lz = activos["maldito"].get("lanzador")
		if lz != null and is_instance_valid(lz) and lz.is_inside_tree():
			_saltar_maldicion()


## Inamovible (Mastín tibetano): no lo empujan ni lo derriban mientras la tenga puesta.
func _inamovible() -> bool:
	var lz = objetivo.get("lanzador")
	if lz == null or not lz.has_method("_pasiva") or not lz._pasiva("inamovible"):
		return false
	lz._brilla("inamovible")
	return true
