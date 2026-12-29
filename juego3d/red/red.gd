extends Node
## Cliente de red (autoload "Red"): cuenta, personaje y partida del mundo en Nakama.
## Usa la API REST de Nakama (HTTPRequest) y su socket en tiempo real (WebSocketPeer, formato JSON),
## sin librerías externas. Ver servidor/LEEME.md.
## Modo sin conexión: el personaje vive en user://personaje_local.json y no se abre ninguna conexión.
## "Recordar mi cuenta": guarda en el equipo (user://sesion.cfg, cifrado con el id del equipo) el token de refresco
## de Nakama, nunca la contraseña. Al abrir el juego se canjea por una sesión nueva (/v2/account/session/refresh);
## el servidor puede rechazarlo (vencido, cuenta borrada o bloqueada) y "Cerrar sesión" lo anula (/v2/session/logout).
## Dura session.refresh_token_expiry_sec (servidor/docker-compose*.yml: 30 días) desde la última vez que entró.

signal estado(lista: Array)            # todos los jugadores del mundo, 10 veces por segundo
signal golpe(datos: Dictionary)        # {atacante, objetivo, danio, vida}
signal ko(datos: Dictionary)           # {atacante, objetivo}
signal reaparecer(datos: Dictionary)   # {objetivo}
signal desconectado
signal reconectado
signal reconexion_agotada
var _ciclo_mundo := 0
signal exp_ganada(cantidad: int)       # el servidor dio experiencia (KO en PvP)
signal revivir(datos: Dictionary)          # {objetivo}: un aliado lo levantó del KO
signal habilidad_vista(datos: Dictionary)   # otro jugador lanzó una habilidad: {lanzador, id, x, z, dx, dz, px, pz}
signal golpe_entrante(datos: Dictionary)    # me pegó otro jugador: {n, atacante, danio, habilidad, fisico, ignora, ejecuta, pr}
signal estado_puesto(datos: Dictionary)     # otro jugador le puso un estado a alguien: {atacante, objetivo, tipo, s, v, x, z}
signal apoyo_entrante(datos: Dictionary)    # un aliado me tiró una habilidad de apoyo: {id, de, m, du, co}
signal cubrir_entrante(datos: Dictionary)   # Cubrir aliado: me llega la parte de un golpe de monstruo del que cubro {de, d}
signal progreso_servidor(progreso: Dictionary, motivo: String)   # el servidor rechazó lo enviado: este es el válido
# Battleground (servidor/modulos/gatos_vs_perros.lua, juego3d/battleground/battleground.gd)
signal bg_cola(datos: Dictionary)          # {modo, gatos, perros, min}: cómo va la cola ("" = no estoy en cola)
signal bg_listo(datos: Dictionary)         # {match_id, modo}: hay equipos, a la arena
signal bg_inicio(datos: Dictionary)        # {modo, bando, x, y, z}: entré a la partida
signal bg_estado(datos: Dictionary)        # marcador, banderas, altares, cristales, tiempo
signal bg_aviso(texto: String)
signal bg_fin(datos: Dictionary)           # {ganador, puntos, monedas, ganadas}
signal monedas_bg(n: int)
# oro y mercado
signal oro_cambio(oro: int, ganado: int)
signal mercado_lista(lista: Array)
signal mercado_aviso(datos: Dictionary)    # {texto, accion, cosa, n, oro}
signal refinado(datos: Dictionary)         # {ok, nivel}: salió (o no) el refinado de una pieza
signal look_cambiado(datos: Dictionary)    # {ok, ojos, boca, tonos}: cómo quedó en la peluquería (ok = false: no le alcanzó el oro)
signal botin_servidor(cosas: Array, llenas: Array)   # botín que sorteó el servidor: [{id, n}] que entraron y ids que no cupieron
# chat, party y gremio
signal chat_msg(datos: Dictionary)          # {canal, id, nombre, bando, texto}
signal banco(datos: Dictionary)
var revision_bolsa := 0
signal social(datos: Dictionary)            # {party: {lider, miembros}, gremio: {nombre, lider, miembros}}
signal invitacion(datos: Dictionary)        # {tipo: "party"|"gremio", de, nombre}

const OP_MOVER := 1
const OP_ATACAR := 2
const OP_PROGRESO := 3
const OP_EXP_MONSTRUO := 7         # derroté a un monstruo (el servidor suma su exp, validada)
const OP_HABILIDAD := 4            # lancé una habilidad (los demás la ven)
const OP_HABILIDAD_GOLPE := 5      # una habilidad mía le pegó a otro jugador (con el daño que calculé)
const OP_HABILIDAD_APOYO := 6      # una habilidad de apoyo mía tocó a un aliado (cura, escudo, revivir)
const OP_HABILIDAD_VISTA := 16
const OP_REVIVIR := 17
const OP_GOLPE_RESULTADO := 8      # cuánto me quitó de verdad un golpe de otro jugador (tras mis defensas)
const OP_CURA := 9                 # me curé (el servidor lo acepta hasta lo que permiten mis habilidades y pociones)
const OP_ESTADO_PVP := 18          # le puse un estado a otro jugador / alguien le puso un estado a alguien
const OP_GOLPE_ENTRANTE := 19      # otro jugador me pegó: aplico lo mío y contesto con OP_GOLPE_RESULTADO
const OP_APOYO_ENTRANTE := 28      # un aliado me curó, me protegió o me dio una mejora
const OP_CUBRIR := 29               # me cubre un Pastor: le paso su parte de un golpe de monstruo
const OP_CUBRIR_ENTRANTE := 45      # cubro a un aliado: me llega su parte de un golpe de monstruo
const OP_ESTADO := 10
const OP_GOLPE := 11
const OP_KO := 12
const OP_REAPARECER := 13
const OP_PROGRESO_SERVIDOR := 14
const OP_EXP := 15
const OP_BG_COLA := 20
const OP_BG_COMPRAR := 21
const OP_USAR := 22
const OP_BG_CRISTAL := 23
const OP_BG_COLA_ESTADO := 30
const OP_BG_LISTO := 31
const OP_BG_INICIO := 32
const OP_BG_ESTADO := 33
const OP_BG_FIN := 34
const OP_BG_MONEDAS := 35
const OP_BG_AVISO := 36
const OP_MERCADO_VER := 24
const OP_MERCADO_PUBLICAR := 25
const OP_MERCADO_COMPRAR := 26
const OP_MERCADO_RETIRAR := 27
const OP_MERCADO_LISTA := 37
const OP_ORO := 38
const OP_MERCADO_AVISO := 39
const OP_REINICIAR_STATS := 46     # pide devolver los puntos de stat a cambio de oro (vuelve OP_PROGRESO_SERVIDOR "reinicio")
const OP_REFINAR := 47             # pide refinar una pieza (vuelve OP_PROGRESO_SERVIDOR "refinado" y OP_REFINADO)
const OP_SACAR_CARTA := 48         # pide sacar una carta sin romperla, pagando oro (vuelve OP_PROGRESO_SERVIDOR "carta")
const OP_REFINADO := 49            # resultado del refinado: {ok, nivel}
const OP_BOTIN := 50               # botín de una derrota sorteado por el servidor: {cosas, llenas, bolsa, barras, revision_bolsa}
const OP_PREMIO_MISION := 52      # cumplí la misión i de la historia: el servidor paga su premio una vez (vuelve OP_PROGRESO_SERVIDOR "mision" y OP_ORO)
const OP_PELUQUERIA := 53         # cambiarse la cara y los colores pagando oro (vuelve por aquí mismo {ok, tonos, ojos, boca} y OP_ORO)
const OP_CLASE := 54               # probar una clase con un arma prestada, devolverla o elegirla (vuelve OP_PROGRESO_SERVIDOR "clase")
const OP_CHAT := 40
const OP_SOCIAL_ACCION := 41
const OP_CHAT_MSG := 42
const OP_SOCIAL := 43
const OP_INVITACION := 44
const DOMINIO_CORREO := "@gatosvsperros.juego"   # la cuenta es usuario + contraseña; Nakama pide un correo
const RUTA_LOCAL := "user://personaje_local.json"
const RUTA_SESION := "user://sesion.cfg"               # "Recordar mi cuenta" (ver arriba)
const NOMBRE_SIN_CONEXION := "Jugador"                 # sin cuenta no hay nombre de usuario
const Razas := preload("res://juego3d/jugador/razas.gd")
const Google := preload("res://juego3d/red/google.gd")

# Servidor en internet (Contabo, EE. UU. Este; lo instaló servidor/instalar_vps.sh), con candado (https y wss):
# Caddy (servidor/web/Caddyfile) recibe en el 443 del dominio y lo pasa a Nakama. Las versiones viejas del juego
# siguen entrando sin candado por 45.66.139.11:7350.
# Para probar con el servidor de tu PC: godot -- --servidor=127.0.0.1 --clave_servidor=defaultkey
# (--servidor= pasa a http/ws en el puerto 7350; --puerto= y --seguro=1 lo cambian)
var servidor := "feralwar.duckdns.org"
var puerto := 443
var seguro := true                     # https / wss
var clave_servidor := "25fcb36a8739e0a20554f1dc6b17e81d"

var token := ""
var refresco := ""                     # token de refresco de Nakama (solo se guarda en el equipo si recordar = true)
var recordar := true                   # casilla "Recordar mi cuenta" (se guarda la última elección)
var usuario_id := ""
var nombre := ""
var personaje := {}                    # {bando, raza, sexo, ojos, boca, tonos, nivel, x, y, z}  (sexo: "macho" o "hembra"; sin él, macho; ojos y boca: Razas.cara_de)
var partida_id := ""
var en_mundo := false
var progreso: Progresion = null       # nivel, stats y habilidades del personaje en juego (va en personaje["progreso"])
var sin_conexion := false              # jugando sin servidor (personaje local)
var en_batalla := false                # en una partida de Battleground (no en la del mundo)
var al_volver := ""                    # al salir del mundo por Opciones: "personajes" (la lista) o "inicio" (entrar)
var monedas := 0                       # monedas de batalla (las manda el servidor)
var cola := {}                         # último estado de la cola del Battleground {modo, gatos, perros, min}
var oro := 0                           # oro (en línea lo manda el servidor; sin conexión va en el personaje local)
var mercado: Array = []                # última lista del mercado [{id, vendedor, nombre, de, cosa, n, precio, tipo}]
var social_actual := {}                # mi party y mi gremio (lo manda el servidor)

var _ws: WebSocketPeer = null
var _cid := 0
var _respuestas := {}                  # cid -> respuesta del socket


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--servidor="):
			servidor = a.get_slice("=", 1)
			seguro = false
			puerto = 7350
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--seguro="):
			seguro = a.get_slice("=", 1) == "1"
		elif a.begins_with("--puerto="):
			puerto = int(a.get_slice("=", 1))
		elif a.begins_with("--clave_servidor="):
			clave_servidor = a.get_slice("=", 1)
	var cfg := _abrir_sesion()
	recordar = bool(cfg.get_value("opciones", "recordar", true))


func conectado() -> bool:
	return token != ""


# ------------------------------------------------------------------ cuenta y personaje

## Entra (o crea la cuenta si crear = true). Devuelve "" si salió bien, o el error para mostrar.
func entrar(usuario: String, clave: String, crear: bool) -> String:
	usuario = usuario.strip_edges()
	if usuario.length() < 3 or usuario.length() > 20 or not usuario.is_valid_identifier():
		return "El usuario debe tener de 3 a 20 letras o números (sin espacios ni tildes)."
	if clave.length() < 8:
		return "La contraseña debe tener 8 caracteres o más."
	var ruta := "/v2/account/authenticate/email?create=%s" % ("true" if crear else "false")
	if crear:
		ruta += "&username=" + usuario.uri_encode()
	var cuerpo := JSON.stringify({"email": usuario.to_lower() + DOMINIO_CORREO, "password": clave})
	var r := await _pedir(ruta, cuerpo, true)
	if r.has("error"):
		var c: int = r.get("codigo", 0)
		if c == 409:
			return "Ese usuario ya existe."
		if c == 401 or c == 404:
			return "Usuario o contraseña incorrectos." if not crear else str(r["error"])
		return str(r["error"])
	_tomar_sesion(r, usuario, "clave")
	return ""


## Entra con Gmail (id_token de Google: juego3d/red/google.gd). Si es la primera vez, crea la cuenta con un usuario
## sacado del correo (sin repetir). Devuelve "" si salió bien, o el error para mostrar.
func entrar_google(id_token: String) -> String:
	var correo := str(Google.datos_token(id_token).get("email", ""))
	var base := ""
	for ch in correo.get_slice("@", 0):
		if (ch >= "a" and ch <= "z") or (ch >= "A" and ch <= "Z") or (ch >= "0" and ch <= "9") or ch == "_":
			base += ch
	base = base.left(16) if base.length() >= 3 else "jugador"
	var cuerpo := JSON.stringify({"token": id_token})
	var r := {}
	for intento in 4:
		var nombre_u := base if intento == 0 else base + str(randi_range(10, 9999))
		r = await _pedir("/v2/account/authenticate/google?create=true&username=" + nombre_u.uri_encode(), cuerpo, true)
		if not (r.has("error") and str(r["error"]).to_lower().contains("username")):
			break                                   # el usuario ya existía: se prueba con números
	if r.has("error"):
		if str(r["error"]).to_lower().contains("email"):
			return "Ese Gmail ya está en otra cuenta. Entra con tu usuario y clave y toca \"Unir Gmail\"."
		return str(r["error"])
	_tomar_sesion(r, base, "gmail")
	return ""


## Entra con Gmail solo si ya hay una cuenta con ese Gmail (para borrarla: no crea una nueva).
func entrar_google_existente(id_token: String) -> String:
	var r := await _pedir("/v2/account/authenticate/google?create=false", JSON.stringify({"token": id_token}), true)
	if r.has("error"):
		if int(r.get("codigo", 0)) == 404:
			return "No hay ninguna cuenta de Feral Wars con ese Gmail."
		return str(r["error"])
	_tomar_sesion(r, "", "gmail")
	return ""


## Une Gmail a la cuenta con la que ya entró (usuario y clave): desde ahí puede entrar con cualquiera de las dos.
func unir_google(id_token: String) -> String:
	var r := await _pedir("/v2/account/link/google", JSON.stringify({"token": id_token}), false)
	if r.has("error"):
		if str(r["error"]).to_lower().contains("in use") or int(r.get("codigo", 0)) == 409:
			return "Ese Gmail ya está unido a otra cuenta."
		return str(r["error"])
	return ""


var _via := ""                         # cómo entró: "clave" o "gmail" (para llenar el usuario si la sesión vence)


func _tomar_sesion(r: Dictionary, nombre_por_defecto: String, via: String) -> void:
	token = str(r.get("token", ""))
	refresco = str(r.get("refresh_token", ""))
	sin_conexion = false
	var carga := _jwt(token)
	usuario_id = str(carga.get("uid", ""))
	nombre = str(carga.get("usn", nombre_por_defecto))
	if via != "":
		_via = via


# ------------------------------------------------------------------ recordar la cuenta

## Después de entrar: si si = true guarda el token de refresco en el equipo; si no, borra el que hubiera.
## También guarda la elección de la casilla para la próxima vez.
func recordar_sesion(si: bool) -> void:
	recordar = si
	var cfg := _abrir_sesion()
	cfg.set_value("opciones", "recordar", si)
	if cfg.has_section("sesion"):
		cfg.erase_section("sesion")
	if si and refresco != "":
		cfg.set_value("sesion", "refresco", refresco)
		cfg.set_value("sesion", "uid", usuario_id)
		cfg.set_value("sesion", "usuario", nombre)
		cfg.set_value("sesion", "via", _via)
	_guardar_cfg(cfg)


## {usuario, via} de la cuenta recordada, o {} si no hay.
func sesion_guardada() -> Dictionary:
	var cfg := _abrir_sesion()
	if str(cfg.get_value("sesion", "refresco", "")) == "":
		return {}
	return {"usuario": str(cfg.get_value("sesion", "usuario", "")), "via": str(cfg.get_value("sesion", "via", ""))}


## Entra con la cuenta recordada, sin usuario ni contraseña. "" si salió bien.
## Si el servidor ya no la acepta (venció, se cerró la sesión, la cuenta se borró o se bloqueó) la olvida.
func reanudar_sesion() -> String:
	var cfg := _abrir_sesion()
	var rt := str(cfg.get_value("sesion", "refresco", ""))
	if rt == "":
		return "No hay ninguna cuenta recordada."
	var r := await _pedir("/v2/account/session/refresh", JSON.stringify({"token": rt}), true)
	if r.has("error"):
		var c := int(r.get("codigo", 0))
		if c >= 400 and c < 500:
			olvidar_sesion()
			return "Tu sesión guardada venció. Entra otra vez con tu cuenta."
		return str(r["error"])
	_via = str(cfg.get_value("sesion", "via", ""))
	_tomar_sesion(r, str(cfg.get_value("sesion", "usuario", "")), "")
	recordar_sesion(true)                   # el servidor da un refresco nuevo: vuelven a correr los 30 días
	return ""


## Borra la cuenta recordada del equipo (la casilla queda como estaba).
func olvidar_sesion() -> void:
	var cfg := _abrir_sesion()
	if cfg.has_section("sesion"):
		cfg.erase_section("sesion")
		_guardar_cfg(cfg)


## True si la cuenta recordada es la del usuario uid.
func sesion_guardada_es(uid: String) -> bool:
	return uid != "" and str(_abrir_sesion().get_value("sesion", "uid", "")) == uid


## "Cerrar sesión": la olvida en el equipo y le pide al servidor que anule la sesión y el refresco.
func cerrar_sesion() -> void:
	var t := token
	var rt := refresco
	olvidar_sesion()
	salir_mundo()
	token = ""
	refresco = ""
	usuario_id = ""
	personaje = {}
	if t != "":
		await _pedir("/v2/session/logout", JSON.stringify({"token": t, "refresh_token": rt}), false, t)


## La clave del cifrado sale del id del equipo: el archivo copiado a otro equipo no sirve.
func _clave_cfg() -> String:
	return "feral-wars-sesion:" + OS.get_unique_id()


func _abrir_sesion() -> ConfigFile:
	var cfg := ConfigFile.new()
	if FileAccess.file_exists(RUTA_SESION) and cfg.load_encrypted_pass(RUTA_SESION, _clave_cfg()) != OK:
		cfg = ConfigFile.new()             # dañado o de otro equipo: como si no hubiera
	return cfg


func _guardar_cfg(cfg: ConfigFile) -> void:
	cfg.save_encrypted_pass(RUTA_SESION, _clave_cfg())


## Lee el personaje guardado en el servidor ({} si aún no tiene).
func cargar_personaje() -> String:
	var r := await rpc_servidor("personaje_obtener", {})
	if r.has("error"):
		return str(r["error"])
	personaje = r
	_normalizar_progreso(personaje)
	monedas = int(personaje.get("monedas_bg", 0))
	oro = int(personaje.get("oro", 0))
	if str(personaje.get("nombre", "")) != "":
		nombre = str(personaje["nombre"])          # el nombre del personaje (los de antes: el usuario de la cuenta)
	return ""


## Los hasta 3 personajes de la cuenta: {activa (0 si no tiene), ranuras: [{nombre, bando, raza, sexo, nivel} o {}] x3}.
func personajes_lista() -> Dictionary:
	return await rpc_servidor("personajes_lista", {})


## Deja el personaje de la ranura (1..3) como el activo y lo carga.
func elegir_personaje(ranura: int) -> String:
	var r := await rpc_servidor("personaje_elegir", {"ranura": ranura})
	if r.has("error"):
		return str(r["error"])
	return await cargar_personaje()


## Borra para siempre el personaje de la ranura (hay que escribir su nombre).
func borrar_personaje(ranura: int, nombre_escrito: String) -> String:
	var r := await rpc_servidor("personaje_borrar", {"ranura": ranura, "nombre": nombre_escrito})
	return str(r["error"]) if r.has("error") else ""


## cara: {"ojos": n, "boca": n, "tonos": [...]} (Razas.cara_de; el servidor la vuelve a revisar).
func crear_personaje(bando: String, raza: String, nombre_pj := "", sexo := "macho", cara := {}) -> String:
	var c := Razas.cara_de(cara)
	var r := await rpc_servidor("personaje_crear", {"bando": bando, "raza": raza, "nombre": nombre_pj,
		"sexo": Razas.sexo_valido(sexo), "ojos": c["ojos"], "boca": c["boca"], "tonos": c["tonos"]})
	if r.has("error"):
		return str(r["error"])
	personaje = r
	_normalizar_progreso(personaje)
	monedas = 0
	oro = 0
	if str(personaje.get("nombre", "")) != "":
		nombre = str(personaje["nombre"])
	return ""


## Borra la cuenta con la que entró (y su personaje, para siempre; lo pide Google Play) y cierra la sesión.
func borrar_cuenta() -> String:
	var r := await rpc_servidor("borrar_mi_cuenta", {"confirmar": "BORRAR"})
	if r.has("error"):
		return str(r["error"])
	salir_mundo()
	if sesion_guardada_es(usuario_id):
		olvidar_sesion()
	token = ""
	refresco = ""
	usuario_id = ""
	personaje = {}
	return ""


func rpc_servidor(id: String, datos: Dictionary) -> Dictionary:
	var r := await _pedir("/v2/rpc/" + id, JSON.stringify(JSON.stringify(datos)), false)
	if r.has("error"):
		return r
	var p = JSON.parse_string(str(r.get("payload", "{}")))
	return p if p is Dictionary else {}


# ------------------------------------------------------------------ sin conexión

## Personaje guardado en este equipo ({} si no hay).
func leer_personaje_local() -> Dictionary:
	if not FileAccess.file_exists(RUTA_LOCAL):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_LOCAL))
	if not d is Dictionary or not Razas.BANDOS.has(str(d.get("bando", ""))) \
			or not str(d.get("raza", "")) in Razas.BANDOS[str(d["bando"])]:
		return {}
	d["nivel"] = int(d.get("nivel", 1))
	_normalizar_progreso(d)
	return d


func hay_personaje_local() -> bool:
	return not leer_personaje_local().is_empty()


## Pasa a jugar sin servidor con el personaje local (si existe). No abre conexiones.
func entrar_sin_conexion() -> void:
	salir_mundo()
	token = ""
	sin_conexion = true
	personaje = leer_personaje_local()
	nombre = NOMBRE_SIN_CONEXION


func crear_personaje_local(bando: String, raza: String, sexo := "macho", cara := {}) -> String:
	if not Razas.BANDOS.has(bando) or not raza in Razas.BANDOS[bando]:
		return "La raza no es de ese bando."
	var c := Razas.cara_de(cara)
	personaje = {"bando": bando, "raza": raza, "sexo": Razas.sexo_valido(sexo), "ojos": c["ojos"], "boca": c["boca"], "tonos": c["tonos"], "nivel": 1}
	nombre = NOMBRE_SIN_CONEXION
	return guardar_personaje_local()


## Guarda el personaje local; con `posicion` actualiza también x, y, z.
func guardar_personaje_local(posicion = null) -> String:
	if posicion is Vector3:
		personaje["x"] = snappedf(posicion.x, 0.01)
		personaje["y"] = snappedf(posicion.y, 0.01)
		personaje["z"] = snappedf(posicion.z, 0.01)
	var f := FileAccess.open(RUTA_LOCAL, FileAccess.WRITE)
	if f == null:
		return "No se pudo guardar el personaje en este equipo."
	f.store_string(JSON.stringify(personaje))
	return ""


# ------------------------------------------------------------------ mundo en tiempo real

func unirse_mundo() -> String:
	_ciclo_mundo += 1
	return await _unir(_ciclo_mundo)


func _url_mundo() -> String:
	return _base("wss" if seguro else "ws") + "/ws?lang=es&status=false&format=json&token=" + token


func _unir(ciclo: int) -> String:
	var r := await rpc_servidor("mundo_unirse", {})
	if ciclo != _ciclo_mundo:
		return "Conexión cancelada."
	if r.has("error"):
		return str(r["error"])
	var partida := str(r.get("match_id", ""))
	if partida.is_empty():
		return "No hay mundo disponible."
	var socket := WebSocketPeer.new()
	_ws = socket
	if socket.connect_to_url(_url_mundo()) != OK:
		return "No se pudo abrir la conexión en tiempo real."
	var hasta := Time.get_ticks_msec() + 6000
	while ciclo == _ciclo_mundo and socket.get_ready_state() == WebSocketPeer.STATE_CONNECTING and Time.get_ticks_msec() < hasta:
		await get_tree().process_frame
	if ciclo != _ciclo_mundo or socket.get_ready_state() != WebSocketPeer.STATE_OPEN:
		socket.close()
		return "No se pudo conectar en tiempo real."
	partida_id = partida
	var resp := await _pedir_socket({"match_join": {"match_id": partida}})
	if ciclo != _ciclo_mundo or socket.get_ready_state() != WebSocketPeer.STATE_OPEN or not resp.has("match"):
		socket.close()
		return str(resp.get("error",{}).get("message","No se pudo entrar al mundo."))
	revision_bolsa = 0
	en_mundo = true
	return ""


func _recuperar_mundo(ciclo: int) -> void:
	for espera in [1.0,2.0,4.0,8.0,15.0]:
		await get_tree().create_timer(espera,true,false,true).timeout
		if ciclo != _ciclo_mundo or en_mundo or en_batalla or sin_conexion or token.is_empty():
			return
		var error := await _unir(ciclo)
		if ciclo != _ciclo_mundo:
			return
		if error.is_empty():
			reconectado.emit()
			return
	reconexion_agotada.emit()


## golpes: cuántos ataques básicos lleva (los demás animan el golpe cuando cambia); dur: lo que dura la animación.
## punto: adonde fue el último ataque (los demás ven volar el proyectil hasta ahí).
## modo_arma: la forma del arma del Beagle ("" escopeta, "pistolas", "rifle"; jugador3d.modo_arma) o, en las clases de magia, el elemento
## de su golpe básico (jugador3d.elemento_golpe).
func enviar_movimiento(p: Vector3, angulo: float, caminando: bool, golpes := 0, dur := 0.8, punto := Vector3.ZERO,
		montura := "", vuela := false, invisible := false, modo_arma := "") -> void:
	_enviar_dato(OP_MOVER, {"x": snappedf(p.x, 0.01), "y": snappedf(p.y, 0.01), "z": snappedf(p.z, 0.01),
		"a": snappedf(angulo, 0.01), "m": caminando, "g": golpes, "gd": snappedf(dur, 0.01),
		"gx": snappedf(punto.x, 0.01), "gz": snappedf(punto.z, 0.01), "mo": montura, "vu": vuela, "iv": invisible,
		"ma": modo_arma})


## PvP: mi ataque básico le pegó a otro jugador con este daño (calculado como contra un monstruo).
## extra: {"corte": true} (4.º golpe del Samurái), {"ejecuta": true} (Pacto de sombra), {"cr": true} (fue crítico).
func atacar(objetivo_id: String, danio: int, extra := {}) -> void:
	var d := {"objetivo": objetivo_id, "danio": danio}
	d.merge(extra)
	_enviar_dato(OP_ATACAR, d)


## PvP: daño que sigue a un golpe mío (quemado, veneno, maldición, marcas, espinas, 2.º objetivo...).
func golpe_efecto(objetivo_id: String, danio: int) -> void:
	_enviar_dato(OP_ATACAR, {"objetivo": objetivo_id, "danio": danio, "e": true})


## PvP: lo que me quitó de verdad el golpe n que me llegó (0 si lo esquivé, lo bloqueé o lo absorbió un escudo).
func golpe_resultado(n: int, danio: int) -> void:
	_enviar_dato(OP_GOLPE_RESULTADO, {"n": n, "danio": danio})


## PvP: le puse un estado a otro jugador (él lo aplica con sus inmunidades; los demás lo ven).
## de_golpe: es de un golpe básico de magia (golpe_magico.gd): el servidor no deja que se encadenen.
## desde: hacia dónde lo tira, de dónde lo empuja o dónde le clavaron la sombra, si no es desde mí.
func estado_pvp(objetivo_id: String, tipo: String, s: float, valor: float, de_golpe := false, desde := Vector3.INF) -> void:
	var d := {"objetivo": objetivo_id, "tipo": tipo, "s": snappedf(s, 0.01), "v": snappedf(valor, 0.01)}
	if de_golpe:
		d["b"] = true
	if desde != Vector3.INF:
		d["cx"] = snappedf(desde.x, 0.01)
		d["cz"] = snappedf(desde.z, 0.01)
	_enviar_dato(OP_ESTADO_PVP, d)


## Me curé esta cantidad (para que el servidor lleve la misma vida que yo en PvP).
func cura(cantidad: int) -> void:
	_enviar_dato(OP_CURA, {"c": cantidad})


## Cubrir aliado: la parte de un golpe de monstruo que se lleva el Pastor que me cubre (a = su id).
func cubrir(a: String, danio: int) -> void:
	_enviar_dato(OP_CUBRIR, {"a": a, "d": danio})


## Habilidades: el lanzamiento (para que los demás lo vean), los golpes a jugadores y los apoyos a aliados.
func lanzar_habilidad(id: String, d: Dictionary) -> void:
	var datos := d.duplicate()
	datos["id"] = id
	for k in ["x", "z", "dx", "dz", "px", "pz"]:
		datos[k] = snappedf(float(datos.get(k, 0.0)), 0.01)
	_enviar_dato(OP_HABILIDAD, datos)


func exp_monstruo(monstruo_id: String) -> void:
	_enviar_dato(OP_EXP_MONSTRUO, {"monstruo": monstruo_id})


## critico: el golpe fue crítico (el servidor le quita al otro parte de su resistencia según mi stat Suerte).
func golpe_habilidad(id: String, objetivo_id: String, danio := 0, critico := false) -> void:
	var d := {"id": id, "objetivo": objetivo_id, "danio": danio}
	if critico:
		d["cr"] = true
	_enviar_dato(OP_HABILIDAD_GOLPE, d)


## Empecé a cargar una habilidad (segundos de carga): los demás me ven cargarla y el servidor anota desde cuándo.
## segundos = 0: la carga se cortó.
func cargar_habilidad(id: String, segundos: float) -> void:
	_enviar_dato(OP_HABILIDAD, {"id": id, "c": snappedf(segundos, 0.01) if segundos > 0.0 else 0})


## v: cuál de las bendiciones del Canto de la montaña le tocó (paladin.gd).
func apoyo_habilidad(id: String, objetivo_id: String, v := -1) -> void:
	var d := {"id": id, "objetivo": objetivo_id}
	if v >= 0:
		d["v"] = v
	_enviar_dato(OP_HABILIDAD_APOYO, d)


## Manda el progreso al servidor (al subir de nivel, al gastar puntos y al salir). El servidor lo valida.
## Misión i (desde 0) de la historia cumplida: en línea el servidor paga su premio (juego/datos/historia.json).
## Devuelve false si no hay conexión (entonces el premio lo da quien llama).
func premio_mision(i: int) -> bool:
	if not en_mundo or sin_conexion:
		return false
	enviar_progreso()
	_enviar_dato(OP_PREMIO_MISION, {"i": i})
	return true


func enviar_progreso() -> void:
	if progreso != null:
		personaje["progreso"] = progreso.a_diccionario()
		personaje["nivel"] = progreso.nivel
		var envio: Dictionary = personaje["progreso"].duplicate()
		envio["revision_bolsa"] = revision_bolsa
		_enviar_dato(OP_PROGRESO, envio)


## El JSON del servidor puede traer un diccionario vacío como [] (Lua no distingue): se deja como {}.
static func _normalizar_progreso(p: Dictionary) -> void:
	var pr = p.get("progreso", null)
	if not pr is Dictionary:
		p.erase("progreso")
		return
	for k in ["stats", "rangos"]:
		if not pr.get(k, {}) is Dictionary:
			pr[k] = {}
	for k in ["activas", "pasivas"]:
		if not pr.get(k, []) is Array:
			pr[k] = []


# ------------------------------------------------------------------ Battleground

# ------------------------------------------------------------------ oro y mercado

## Suma oro sin conexión (en línea lo da el servidor con OP_ORO).
func sumar_oro_local(n: int) -> void:
	oro += n
	personaje["oro"] = oro
	oro_cambio.emit(oro, n)


## Elegir clase (la quest «El arma que te elige»). que: "prestar" (probar esa clase con un arma prestada), "devolver" (vuelve a lo suyo) o "jurar" (la
## elige, una sola vez y para siempre). En línea lo hace el servidor (el progreso nuevo llega por progreso_servidor); sin conexión, aquí.
## Devuelve "" o por qué no se puede.
func clase(que: String, id := "") -> String:
	if progreso == null:
		return "Todavía no."
	var no := ""
	match que:
		"prestar": no = progreso.motivo_no_clase(id)
		"jurar": no = progreso.motivo_no_jurar(id)
	if no != "":
		return no
	if en_mundo and not sin_conexion:
		enviar_progreso()                 # primero lo último que hice, para que el servidor guarde lo mío como está
		_enviar_dato(OP_CLASE, {"op": que, "id": id})
		return ""
	match que:
		"prestar": progreso.prestar(id)
		"devolver": progreso.devolver()
		"jurar": progreso.jurar(id)
	return ""


## Reiniciar los atributos: en línea lo cobra el servidor (el progreso nuevo llega por progreso_servidor);
## sin conexión se cobra aquí. Devuelve false si no alcanza el oro o no hay puntos puestos.
func reiniciar_stats() -> bool:
	if progreso == null or progreso.puntos_puestos() <= 0 or progreso.prestada():
		return false
	var costo := progreso.costo_reinicio()
	if oro < costo:
		return false
	if en_mundo and not sin_conexion:
		enviar_progreso()                 # primero lo último que puse, para que el servidor cobre lo justo
		_enviar_dato(OP_REINICIAR_STATS, {})
	else:
		progreso.reiniciar_stats()
		sumar_oro_local(-costo)
	return true


## Refinar la pieza de `de` ("equipo": clave = slot; "inventario": clave = índice). En línea lo cobra y sortea el
## servidor (la pieza nueva llega por progreso_servidor y el resultado por la señal refinado); sin conexión, aquí.
## Devuelve false si no alcanza el oro o faltan materiales.
func refinar(de: String, clave) -> bool:
	if progreso == null:
		return false
	var pieza := progreso._pieza_en(de, clave)
	if pieza == "" or progreso.motivo_no_refinar(pieza) != "":
		return false
	var costo := int(Progresion.costo_refinar(pieza)["oro"])
	if oro < costo:
		return false
	if en_mundo and not sin_conexion:
		enviar_progreso()                 # primero lo último que tengo, para que el servidor vea la pieza y los materiales
		_enviar_dato(OP_REFINAR, {"de": de, "clave": clave, "pieza": pieza})
	else:
		var r := progreso.refinar(de, clave)
		if r.is_empty():
			return false
		sumar_oro_local(-costo)
		refinado.emit(r)
	return true


## Sacar la carta n de una pieza sin romperla: cuesta oro (Progresion.costo_sacar_carta) y la carta vuelve a la bolsa.
func sacar_carta(de: String, clave, n: int) -> bool:
	if progreso == null:
		return false
	var pieza := progreso._pieza_en(de, clave)
	var costo := Progresion.costo_sacar_carta(pieza, n)
	if pieza == "" or costo <= 0 or oro < costo:
		return false
	if en_mundo and not sin_conexion:
		enviar_progreso()
		_enviar_dato(OP_SACAR_CARTA, {"de": de, "clave": clave, "pieza": pieza, "n": n})
	else:
		var cs := Progresion.cartas_de(pieza)
		if not progreso.sacar_carta(de, clave, n):
			return false
		sumar_oro_local(-costo)
		mercado_aviso.emit({"accion": "carta_sacada", "cosa": str(cs[n]), "n": 1, "oro": costo})
	return true


## Cambiarse el look en la peluquería (juego3d/mundo/peluqueria.gd). c: la cara completa (Razas.cara_de). En línea lo cobra el servidor y contesta
## con look_cambiado; sin conexión se cobra aquí. Devuelve false si no alcanza el oro.
func cambiar_look(c: Dictionary, costo: int) -> bool:
	if oro < costo:
		return false
	c = Razas.cara_de(c)
	if en_mundo and not sin_conexion:
		_enviar_dato(OP_PELUQUERIA, c)
	else:
		sumar_oro_local(-costo)
		c["ok"] = true
		_al_cambiar_look(c)
	return true


func _al_cambiar_look(datos: Dictionary) -> void:
	personaje.merge(Razas.cara_de(datos), true)       # como quedó de verdad: si no alcanzó el oro, vuelve la de antes
	look_cambiado.emit(datos)


func mercado_ver() -> void:
	_enviar_dato(OP_MERCADO_VER, {})


## de: "inventario" (cosa = la pieza tal cual, con sus cartas) o "bolsa" (cosa = id, n = cuántos).
func mercado_publicar(de: String, cosa: String, n: int, precio: int) -> void:
	enviar_progreso()                     # primero lo que tengo, para que el servidor vea la cosa
	_enviar_dato(OP_MERCADO_PUBLICAR, {"de": de, "cosa": cosa, "n": n, "precio": precio})


func mercado_comprar(id: String) -> void:
	enviar_progreso()
	_enviar_dato(OP_MERCADO_COMPRAR, {"id": id})


func mercado_retirar(id: String) -> void:
	enviar_progreso()
	_enviar_dato(OP_MERCADO_RETIRAR, {"id": id})


# ------------------------------------------------------------------ chat, party y gremio

func chatear(canal: String, texto: String) -> void:
	_enviar_dato(OP_CHAT, {"canal": canal, "texto": texto.left(140)})


## que: party_invitar / party_aceptar / party_salir / gremio_crear / gremio_invitar / gremio_aceptar / gremio_salir
func operar_banco(accion: String, gremio: String, revision: int, recurso: String, cantidad: int) -> void:
	if recurso!="oro":
		enviar_progreso()
	_enviar_dato(OP_SOCIAL_ACCION, {"que":accion,"gremio":gremio,"revision":revision,
		"recurso":recurso,"cantidad":cantidad})


func accion_social(que: String, nombre := "") -> void:
	_enviar_dato(OP_SOCIAL_ACCION, {"que": que, "nombre": nombre})


## Reparto de la party (solo el líder): exp "individual"/"compartida", botin "individual"/"turnos".
func reparto_party(exp: String, botin: String) -> void:
	_enviar_dato(OP_SOCIAL_ACCION, {"que": "party_reparto", "exp": exp, "botin": botin})


func bg_entrar_cola(modo: String) -> void:
	_enviar_dato(OP_BG_COLA, {"modo": modo})


func bg_comprar(id: String) -> void:
	enviar_progreso()                     # primero lo que tengo (botín nuevo), para que el servidor no lo pise
	_enviar_dato(OP_BG_COMPRAR, {"id": id})


## Poción: el servidor cura la vida del PvP (primero se manda la bolsa al día).
func usar(id: String) -> void:
	enviar_progreso()
	_enviar_dato(OP_USAR, {"id": id})


func bg_golpe_cristal(bando: String) -> void:
	_enviar_dato(OP_BG_CRISTAL, {"bando": bando})


## Deja la partida actual y entra a otra por el mismo socket (mundo -> arena y arena -> mundo).
func cambiar_partida(match_id: String) -> String:
	if _ws == null or _ws.get_ready_state() != WebSocketPeer.STATE_OPEN:
		return "Sin conexión."
	enviar_progreso()
	_enviar({"match_leave": {"match_id": partida_id}})
	partida_id = match_id
	var resp := await _pedir_socket({"match_join": {"match_id": match_id}})
	if resp.has("error"):
		return str(resp["error"].get("message", "No se pudo entrar."))
	return ""


func entrar_batalla(match_id: String) -> String:
	var e := await cambiar_partida(match_id)
	en_batalla = e == ""
	return e


func volver_al_mundo() -> String:
	en_batalla = false
	var r := await rpc_servidor("mundo_unirse", {})
	if r.has("error"):
		return str(r["error"])
	return await cambiar_partida(str(r.get("match_id", "")))


func salir_mundo() -> void:
	_ciclo_mundo += 1
	if not en_mundo and _ws != null:
		_ws.close()
	elif _ws != null and _ws.get_ready_state() == WebSocketPeer.STATE_OPEN:
		enviar_progreso()
		_enviar({"match_leave": {"match_id": partida_id}})
		_ws.poll()
		_ws.close()
	en_mundo = false


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		salir_mundo()


func _process(_delta: float) -> void:
	if _ws == null:
		return
	_ws.poll()
	while _ws.get_available_packet_count() > 0:
		var m = JSON.parse_string(_ws.get_packet().get_string_from_utf8())
		if m is Dictionary:
			_recibir(m)
	if en_mundo and _ws.get_ready_state() == WebSocketPeer.STATE_CLOSED:
		en_mundo = false
		var ciclo := _ciclo_mundo
		desconectado.emit()
		if not en_batalla and not sin_conexion and not token.is_empty():
			_recuperar_mundo(ciclo)


func _recibir(m: Dictionary) -> void:
	if m.has("cid") and _respuestas.has(str(m["cid"])):
		_respuestas[str(m["cid"])] = m
	if not m.has("match_data"):
		return
	var md: Dictionary = m["match_data"]
	var datos = JSON.parse_string(Marshalls.base64_to_utf8(str(md.get("data", ""))))
	match int(md.get("op_code", 0)):
		OP_ESTADO:
			if datos is Array:
				estado.emit(datos)
		OP_GOLPE:
			if datos is Dictionary:
				golpe.emit(datos)
		OP_KO:
			if datos is Dictionary:
				ko.emit(datos)
		OP_REAPARECER:
			if datos is Dictionary:
				reaparecer.emit(datos)
		OP_REVIVIR:
			if datos is Dictionary:
				revivir.emit(datos)
		OP_HABILIDAD_VISTA:
			if datos is Dictionary:
				habilidad_vista.emit(datos)
		OP_GOLPE_ENTRANTE:
			if datos is Dictionary:
				golpe_entrante.emit(datos)
		OP_ESTADO_PVP:
			if datos is Dictionary:
				estado_puesto.emit(datos)
		OP_APOYO_ENTRANTE:
			if datos is Dictionary:
				apoyo_entrante.emit(datos)
		OP_CUBRIR_ENTRANTE:
			if datos is Dictionary:
				cubrir_entrante.emit(datos)
		OP_EXP:
			if datos is Dictionary:
				exp_ganada.emit(int(datos.get("cantidad", 0)))
		OP_ORO:
			if datos is Dictionary:
				oro = int(datos.get("oro", 0))
				personaje["oro"] = oro
				oro_cambio.emit(oro, int(datos.get("ganado", 0)))
		OP_MERCADO_LISTA:
			if datos is Dictionary:
				var l = datos.get("lista", [])
				mercado = l if l is Array else []
				oro = int(datos.get("oro", oro))
				mercado_lista.emit(mercado)
		OP_MERCADO_AVISO:
			if datos is Dictionary:
				mercado_aviso.emit(datos)
		OP_REFINADO:
			if datos is Dictionary:
				refinado.emit(datos)
		OP_PELUQUERIA:
			if datos is Dictionary:
				_al_cambiar_look(datos)
		OP_BOTIN:
			if datos is Dictionary:
				_al_botin(datos)
		OP_CHAT_MSG:
			if datos is Dictionary:
				chat_msg.emit(datos)
		76:
			if datos is Dictionary:
				banco.emit(datos)
		OP_SOCIAL:
			if datos is Dictionary:
				social_actual = datos
				social.emit(datos)
		OP_INVITACION:
			if datos is Dictionary:
				invitacion.emit(datos)
		OP_BG_COLA_ESTADO:
			if datos is Dictionary:
				cola = datos
				bg_cola.emit(datos)
		OP_BG_LISTO:
			if datos is Dictionary:
				bg_listo.emit(datos)
		OP_BG_INICIO:
			if datos is Dictionary:
				bg_inicio.emit(datos)
		OP_BG_ESTADO:
			if datos is Dictionary:
				bg_estado.emit(datos)
		OP_BG_AVISO:
			if datos is Dictionary:
				bg_aviso.emit(str(datos.get("texto", "")))
		OP_BG_FIN:
			if datos is Dictionary:
				bg_fin.emit(datos)
		OP_BG_MONEDAS:
			if datos is Dictionary:
				monedas = int(datos.get("monedas", 0))
				personaje["monedas_bg"] = monedas
				monedas_bg.emit(monedas)
		OP_PROGRESO_SERVIDOR:
			if datos is Dictionary and datos.get("progreso") is Dictionary:
				revision_bolsa = int(datos.get("revision_bolsa",revision_bolsa))
				var p := {"progreso": datos["progreso"]}
				_normalizar_progreso(p)
				progreso_servidor.emit(p["progreso"], str(datos.get("motivo", "")))


## Botín que sorteó el servidor: deja la bolsa y la barra de carta como las tiene él y avisa qué entró.
func _al_botin(datos: Dictionary) -> void:
	revision_bolsa = int(datos.get("revision_bolsa", revision_bolsa))
	if progreso == null:
		return
	var bolsa = datos.get("bolsa", {})
	if bolsa is Dictionary:
		for id in bolsa:
			var n := int(bolsa[id])
			if n > 0:
				progreso.bolsa[str(id)] = n
			else:
				progreso.bolsa.erase(str(id))
	var barras = datos.get("barras", {})
	if barras is Dictionary:
		for id in barras:
			var v := int(barras[id])
			if v > 0:
				progreso.barras[str(id)] = v
			else:
				progreso.barras.erase(str(id))
	var cosas = datos.get("cosas", [])
	var llenas = datos.get("llenas", [])
	progreso.cambio.emit()
	botin_servidor.emit(cosas if cosas is Array else [], llenas if llenas is Array else [])


func _enviar_dato(op: int, datos: Dictionary) -> void:
	if not en_mundo:
		return
	_enviar({"match_data_send": {"match_id": partida_id, "op_code": str(op),
		"data": Marshalls.utf8_to_base64(JSON.stringify(datos))}})


func _enviar(sobre: Dictionary) -> String:
	_cid += 1
	sobre["cid"] = str(_cid)
	_ws.send_text(JSON.stringify(sobre))
	return str(_cid)


func _pedir_socket(sobre: Dictionary) -> Dictionary:
	var socket := _ws
	var cid := _enviar(sobre)
	_respuestas[cid] = null
	var hasta := Time.get_ticks_msec() + 6000
	while _respuestas[cid] == null and socket == _ws and socket.get_ready_state() == WebSocketPeer.STATE_OPEN and Time.get_ticks_msec() < hasta:
		await get_tree().process_frame
	var respuesta = _respuestas[cid]
	_respuestas.erase(cid)
	return respuesta if respuesta != null else {"error": {"message": "El servidor no respondió."}}


# ------------------------------------------------------------------ HTTP

## con: otro token en vez del de la sesión (cerrar_sesion ya lo borró).
func _pedir(ruta: String, cuerpo: String, basica: bool, con := "") -> Dictionary:
	var h := HTTPRequest.new()
	h.timeout = 8.0
	add_child(h)
	var auth := ("Basic " + Marshalls.utf8_to_base64(clave_servidor + ":")) if basica else ("Bearer " + (con if con != "" else token))
	var err := h.request(_base("https" if seguro else "http") + ruta,
		["Content-Type: application/json", "Accept: application/json", "Authorization: " + auth], HTTPClient.METHOD_POST, cuerpo)
	if err != OK:
		h.queue_free()
		return {"error": "No se pudo conectar al servidor."}
	var r: Array = await h.request_completed
	h.queue_free()
	if r[0] != HTTPRequest.RESULT_SUCCESS:
		return {"error": "No se pudo conectar al servidor (%s)." % _base("https" if seguro else "http")}
	var datos = JSON.parse_string((r[3] as PackedByteArray).get_string_from_utf8())
	if not datos is Dictionary:
		datos = {}
	if int(r[1]) >= 400:
		return {"error": str(datos.get("message", "Error %d" % r[1])), "codigo": int(r[1])}
	return datos


## "https://feralwar.duckdns.org" (sin el puerto si es el de siempre: 443 con candado, 80 sin él).
func _base(esquema: String) -> String:
	var normal := 443 if seguro else 80
	return "%s://%s%s" % [esquema, servidor, "" if puerto == normal else ":%d" % puerto]


func _jwt(t: String) -> Dictionary:
	var partes := t.split(".")
	if partes.size() < 2:
		return {}
	var b := partes[1].replace("-", "+").replace("_", "/")
	while b.length() % 4 != 0:
		b += "="
	var d = JSON.parse_string(Marshalls.base64_to_utf8(b))
	return d if d is Dictionary else {}
