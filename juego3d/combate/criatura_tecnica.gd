extends "res://juego3d/combate/criatura_comun.gd"
## Monstruos que pelean con muchas técnicas: Sapo Ninja, Lince Comando y Halcón Piloto. Lo que hace cada ataque (daño, estados, a qué distancia,
## cuánto avisa, cada cuánto lo repite) no está acá: sale de juego/datos/ataques_monstruos.json, que escribe herramientas/ataques_monstruos.py.
##
## Cómo corre un ataque:
##   apunta     gira hacia el jugador mientras se prepara; el clip va más lento o más rápido para que el golpe llegue justo cuando dice la tabla
##   fija       ahí decide el lugar y ya no lo cambia. Si no es un golpe básico, lo marca en el suelo. Desde ese momento alcanza el tiempo para salir
##              caminando (lo revisa la herramienta de la tabla)
##   pega       daño y estados al que siga adentro. Los estados entran solo si el golpe le dolió: esquivarlo o taparlo también los evita
##   agarra     algunos toman al jugador: su cuerpo sigue el camino que hacía el rival de los videos. Si el estado no le entra (está firme, es
##              inmune) o se le pasa antes, se suelta
## Entre un ataque y otro respira, y mientras el jugador no puede moverse no empieza ninguno. La regla de los 2 segundos vive en estados.gd.

const TABLA := "res://juego/datos/ataques_monstruos.json"
const ROJO := Color(1.0, 0.26, 0.16, 0.95)
const CADERA := 0.80                 # a qué altura tiene la cadera el jugador (bloques): de ahí lo toman
const BRAZO := 0.30                  # hasta acá (medidas del modelo) no se estira nada: es su propio cuerpo
const CERCA := 1.0                   # más cerca que esto del jugador no se queda parado
const SALTO := 0.45                  # bloques en el aire para pasar por encima de una barrida
const CONTROLAN := ["aturdido", "derribado", "elevado"]

static var _todas := {}

var _quien := ""                      # su nombre en la tabla y en sus sonidos (en el mapa puede llamarse distinto: el Sapo Ninja es «sapo»)
var tabla := {}
var ataques := {}
var escala := 1.0

var _a := {}                         # el ataque en curso
var _dio: Array[bool] = []           # cuáles de sus golpes alcanzaron
var _i := 0                          # en qué apuntada va
var _fijo := false
var _salio := Vector3.INF            # de dónde partió al correrse
var _dir := Vector3.BACK
var _lugar := Vector3.ZERO           # donde va a pegar
var _llega := Vector3.ZERO           # donde queda parado él
var _largo := 1.0                    # cuánto se estira lo que sale volando
var _espera := {}                    # ataque o grupo -> segundos que faltan
var _respira := 0.8
var _previo := ""
var _atras := 0.0                    # hace poco le pegaron por la espalda
var _contesta := false
var _huye := 0.0                     # segundos que le quedan de apartarse para atacar de lejos
var _huida := Vector3.ZERO
var _raiz := -1
var _hueso_cadera := -1
var _cadera0 := 0.6
var _hijos := []                     # huesos sueltos en el mundo: los que se pueden estirar
var _resto := 0.0
var _voz_ataque: Node = null

var _presa: Node3D = null
var _cuerpo: Node3D = null
var _cuerpo_base := Transform3D.IDENTITY
var _cuerpo_desde := Transform3D.IDENTITY
var _agarro := 0.0
var _vuelve := -1.0


func preparar(monstruo: Node3D, kit: String) -> void:
	super(monstruo, kit)
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	_quien = kit
	tabla = _todas[kit]
	ataques = tabla["ataques"]
	escala = float(m.datos.get("escala", 1.0))
	v_camina = float(tabla["camina"])
	v_corre = float(tabla["corre"])
	desde_corre = float(tabla["corre_desde"])
	espera_pelea = tabla["quieto"]
	con_efectos = tabla["con_efectos"]
	for g in tabla["gestos"]:
		gestos[g] = [float(tabla["gestos"][g]), ""]
	for q in ["sorpresa", "gana"]:
		var x: Array = tabla[q]
		acciones[q] = [x[0], x[1], x[2], ""]
	for id in ataques:
		acciones[id] = [ataques[id]["clip"], ataques[id]["ritmos"][0][1], ataques[id]["corta"], ""]
	r_muerte = 1.15
	cuanto_cae = 4.2
	rebote = 0.80
	process_priority = 100                                 # después del jugador: al que lleva agarrado lo ubica él
	m.set_meta("sus_tics_duelen", true)                    # su veneno quita vida (estados.gd)


func _montar() -> void:
	super()
	if esq == null:
		return
	_raiz = esq.find_bone(str(tabla["raiz"]))
	_hueso_cadera = esq.find_bone("Cadera")
	_cadera0 = float(tabla["cadera"])
	_hijos.clear()
	for h in esq.get_bone_children(_raiz):
		_hijos.append(h)


# ------------------------------------------------------------------ elegir

func intentar(dist: float) -> bool:
	if _huye > 0.0 and _que < GOLPE and _estado != "paseo":
		return true                                        # se está apartando (lo mueve _vivir)
	return super(dist)


func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if _respira > 0.0 or j == null or not m._alcanza_altura():
		return false
	var e := Estados.si_hay(j)
	if e != null and e.racha() > 0.0:
		return false                                       # no lo remata mientras no se puede mover: espera a que se pare
	var firme: bool = e != null and e.firme_hasta > e._ahora()
	var puede := {}
	for id in ataques:
		var a: Dictionary = ataques[id]
		if float(a["peso"]) <= 0.0 or dist < float(a["de"]) or dist > float(a["hasta"]) or not _listo(id):
			continue
		var peso := float(a["peso"])
		if a.get("cuando", "") == "atras":
			if _atras <= 0.0:
				continue
			peso *= 4.0
		if firme and float(a["sin_mando"]) > 0.0:
			peso *= 0.3                                    # firme no lo puede controlar: prefiere los que solo pegan
		puede[id] = [peso]
	if puede.is_empty():
		return false
	return _hacer(_sortear(puede, 0, _previo), 0.10)


func _listo(id: String) -> bool:
	var a: Dictionary = ataques[id]
	return float(_espera.get(_turno(id), 0.0)) <= 0.0 and float(m.vida) <= float(m.vida_max) * float(a["vida"])


func _turno(id: String) -> String:
	return str(ataques[id].get("grupo", id))


func _visto(accion: String, _puntos: Array) -> void:
	if ataques.has(accion):
		_espera[_turno(accion)] = float(ataques[accion]["espera"])


func _dura() -> float:
	return float(_a["dura"]) if not _a.is_empty() else super()


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	if anim == null or not acciones.has(nombre):
		return false
	_a = {}
	if ataques.has(nombre):
		_a = ataques[nombre]
		_previo = nombre
		_espera[_turno(nombre)] = float(_a["espera"]) * float(m.mult_cadencia_estados)
		_dio.clear()
		for g in _a["golpes"]:
			_dio.append(false)
		_i = 0
		_fijo = false
		_salio = Vector3.INF
		_largo = 1.0
		_contesta = false
		_huye = 0.0
		var j := _jugador()
		_dir = _hacia(j.global_position) if j != null else _frente()
	if not super(nombre, mezcla):
		return false
	if not _a.is_empty():
		_fin = minf(_fin, float(_a["corta"]))
		if not _a.has("contra"):
			_que_suene(nombre)
	return true


# ------------------------------------------------------------------ el ataque, cuadro por cuadro

func _paso(accion: String, delta: float) -> void:
	if not ataques.has(accion):
		return
	if _a.has("contra") and not _en_guardia(delta):
		return
	_apuntar(delta)
	var golpes: Array = _a["golpes"]
	if _a.has("agarre") and _pasa(float(_a["agarre"]["t"])):
		_tratar_de_agarrar()
	for i in golpes.size():
		if _a.is_empty():
			return                                         # se le escapó: ya no sigue
		if _pasa(float(golpes[i]["t"])):
			_golpe(i, golpes[i])
	if _a.is_empty():
		return
	var fijas: Array = _a["fijas"]
	if _i + 1 < fijas.size() and _t >= float(golpes[int(fijas[_i + 1]["golpe"]) - 1]["t"]):      # pegó todo lo de ese lugar: apunta de nuevo
		_i += 1
		_fijo = false
		_salio = Vector3.INF
	if _a.has("agarre"):
		_cuidar_agarre()
		if _a.is_empty():
			return
	oculto = _a.has("oculto") and _t >= float(_a["oculto"][0]) and _t < float(_a["oculto"][1])
	var ritmo := 1.0
	for q in _a["ritmos"]:
		if _t >= float(q[0]):
			ritmo = float(q[1])
	if ritmo != _ritmo:
		_ritmo = ritmo
		anim.speed_scale = ritmo


## Defensa 360: espera con los brazos arriba; si no le pegan, los baja y sigue peleando. Que contesta lo decide el que lo maneja; las copias
## esperan ese aviso un momento antes de bajar los brazos.
func _en_guardia(delta: float) -> bool:
	var c: Dictionary = _a["contra"]
	var hasta := float(c["hasta"])
	if _t < hasta and not _contesta:
		_mirar_jugador()
	if _contesta and _t < hasta:
		_t = hasta
		_que_suene(_nombre)
	elif not _contesta and m.replica and _t >= hasta - 0.02 and _paciencia < 0.3:
		_paciencia += delta
		_t = hasta - 0.02
	elif not _contesta and _pasa(hasta):
		_soltar()
		return false
	return true


func _apuntar(_delta: float) -> void:
	var fijas: Array = _a["fijas"]
	if _i >= fijas.size():
		return
	var f: Dictionary = fijas[_i]
	var g: Dictionary = _a["golpes"][int(f["golpe"])]
	var j := _jugador()
	if not _fijo:
		if j != null:
			_calcular(j.global_position)
			m._mirar(_dir)
		if _t >= float(f["t"]):
			_fijo = true
			_marcar(f, g)
	else:
		m._mirar(_dir)
	var va: Array = f["va"]
	if _t >= float(va[0]) and (_fijo or f.has("sigue")) and (_t0 < float(va[1]) or _salio == Vector3.INF):
		if _salio == Vector3.INF:
			_salio = m.global_position
			_calcular(_lugar if _fijo else (j.global_position if j != null else _lugar))
		var k := smoothstep(0.0, 1.0, clampf((_t - float(va[0])) / maxf(0.02, float(va[1]) - float(va[0])), 0.0, 1.0))
		var p := _salio.lerp(_llega, k)
		m.global_position = Vector3(p.x, lerpf(_salio.y, _suelo(_llega), k), p.z)


## Con el jugador en `donde`: hacia qué lado va, dónde se para y dónde cae el golpe.
func _calcular(donde: Vector3) -> void:
	var sale := _salio if _salio != Vector3.INF else m.global_position
	var d := _plano(donde - sale)
	_dir = d.normalized() if d.length() > 0.12 else _frente()
	var alcance := float(_a["z"]) * escala
	_largo = clampf(d.length() / alcance, 0.55, float(_a["estira"])) if _a.has("estira") else 1.0
	alcance *= _largo
	var corre := d.length() - alcance
	corre = clampf(corre, -minf(1.4, float(_a["entra"])), float(_a["entra"]))
	if _forma() == "propio":
		corre = 0.0
	_llega = sale
	for k in [1.0, 0.75, 0.5, 0.25]:
		var p := sale + _dir * corre * float(k)
		if _celda_ok(p, sale):
			_llega = p
			break
	_llega.y = _suelo(_llega)
	_lugar = _llega + _dir * alcance
	_lugar.y = _suelo(_lugar)


func _forma() -> String:
	return str(_a["golpes"][int(_a["fijas"][mini(_i, _a["fijas"].size() - 1)]["golpe"])]["forma"])


## El aviso en el suelo. Los golpes básicos no lo llevan: esos se leen en el cuerpo.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if _a.get("grupo", "") == "basico" or _a.has("contra") or not _se_ve:
		return
	var dura := float(f["s"]) + 0.06
	var alto_ := Vector3.UP * 0.06
	match str(g["forma"]):
		"zona":
			var r := float(_a["agarre"]["r"]) if _a.has("agarre") and int(f["golpe"]) == 0 else float(g["r"])
			Luz.marca(_mundo(), _lugar + alto_, r * 0.97, dura, ROJO)
		"propio":
			Luz.marca(_mundo(), m.global_position + alto_, float(g["r"]) * 0.97, dura, ROJO)
		"franja":
			var a: Vector3 = m.global_position + alto_ + _dir * 0.4
			Luz.franja(_mundo(), a, m.global_position + alto_ + _dir * float(g["largo"]), float(g["ancho"]), dura, ROJO)


func _golpe(i: int, g: Dictionary) -> void:
	var j := _jugador()
	var ok := false
	if j != null:
		if _a.has("agarre"):
			ok = _presa == j
		elif g.has("si"):
			ok = _dio[int(g["si"])] and _plano(j.global_position - m.global_position).length() < 6.0
		else:
			ok = _alcanza(g, j) and m._alcanza_altura()
		if ok and g.has("salta") and j.global_position.y - _suelo(j.global_position) > SALTO:
			ok = false
	_dio[i] = ok
	_se_nota(i, g, j, ok)
	if _a.has("deja") and i == 0:
		_dejar_nube(_lugar, _a["deja"])
	if m.replica or not ok:
		return
	if float(g["mult"]) > 0.0 and not _daniar(j, float(g["mult"])):
		_dio[i] = false                                    # lo esquivó o lo tapó: tampoco le pone nada
		return
	for e in g["estados"]:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	var p := _plano(j.global_position - m.global_position)
	match str(g["forma"]):
		"propio":
			return p.length() <= float(g["r"])
		"franja":
			var l := p.dot(_dir)
			return l > -0.3 and l <= float(g["largo"]) and absf(p.dot(_dir.cross(Vector3.UP))) <= float(g["ancho"])
	return _plano(j.global_position - _lugar).length() <= float(g["r"])


## Daño igual al del golpe normal, por `mult`. true = le quitó vida.
func _daniar(j: Node3D, mult: float) -> bool:
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var base: float = float(m.datos["ataque"]) * mult * float(m.mult_danio_estados)
	var danio := maxi(1, int(round(randf_range(base * 0.9, base * 1.1))))
	if not j.has_method("recibir_danio"):
		return false
	var antes := float(j.get("vida"))                      # -1 = todavía no recibió ningún golpe
	j.recibir_danio(danio, m)
	if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
		Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	var ahora := float(j.get("vida"))
	return ahora < antes or (antes < 0.0 and ahora >= 0.0)


func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	if j.get("ko") == true:
		return
	var e := Estados.de(j)
	if e == null:
		return
	var desde := m.global_position
	if tipo == "veneno":
		valor *= float(m.datos["ataque"])
	elif tipo == "atraido":                                # lo trae hasta delante suyo, no más
		desde = m.global_position + _dir * float(_a.get("trae", 1.5))
		valor = _plano(j.global_position - desde).length()
	elif tipo == "empujado" and _forma() == "zona" and float(_a["z"]) > 1.6:
		desde = m.global_position - _dir                   # los golpes de lejos empujan hacia donde venían
	e.aplicar(tipo, s, valor, desde, m)


# ------------------------------------------------------------------ agarres

func _tratar_de_agarrar() -> void:
	if m.replica:
		return                                             # si lo agarró, lo avisa el que lo maneja
	var g: Dictionary = _a["agarre"]
	var j := _jugador()
	var cerca: bool = j != null and _plano(j.global_position - _lugar).length() <= float(g["r"]) and m._alcanza_altura()
	if cerca:
		var e := Estados.de(j)
		var cual := str(g["estado"])
		if e != null:
			e.aplicar(cual, float(g["s"]) + 0.06, -1.0 if cual == "elevado" else 0.0, m.global_position, m)
		if e != null and e.tiene(cual):
			_agarrar(j)
			m.avisar_acto("+agarra")
			return
		_daniar(j, float(_a["golpes"][0]["mult"]))         # firme o inmune: le pega, pero no se lo lleva
	else:
		_sonar("blandir_punos", 0.0, 0.9)
	m.avisar_acto("")                                      # que los demás no se queden esperando si lo agarró
	_soltar()


func _agarrar(j: Node3D) -> void:
	var c := j.get("modelo" if j.get("modelo") != null else "_modelo") as Node3D
	if c == null or c == j:
		return
	_presa = j
	_cuerpo = c
	c.set_meta(&"en_manos", get_instance_id())             # si otro lo venía soltando, desde ahora lo ubica este
	# Su lugar es siempre de pie y sobre sí mismo. Copiar el que tiene ahora lo dejaba corrido para siempre si otro lo estaba soltando.
	_cuerpo_base = Transform3D(Basis(Vector3.UP, c.rotation.y).scaled(c.scale), Vector3.ZERO)
	_cuerpo_desde = c.global_transform
	_agarro = _t
	_vuelve = -1.0
	_sonar("hab_garras", -4.0, 0.8)


## Mientras lo lleva: si se le pasa el estado antes (Vitalidad, una cura, quedó KO), lo suelta y corta el ataque.
func _cuidar_agarre() -> void:
	var g: Dictionary = _a["agarre"]
	if _presa == null:
		if m.replica and _t > float(g["t"]) + 0.30 and _t < float(g["hasta"]):
			_soltar()                                      # no llegó el aviso: no lo agarró
		return
	var fuera: bool = not is_instance_valid(_presa) or _presa.get("ko") == true
	if not fuera and not m.replica and _t < float(g["hasta"]) - 0.05:
		var e := Estados.si_hay(_presa)
		fuera = e == null or not e.tiene(str(g["estado"]))
	if fuera:
		_soltar()
	elif _pasa(float(g["hasta"])):
		_suelta_presa()


## Pone el cuerpo del jugador donde iba el del rival de los videos.
func _llevar_presa(delta: float) -> void:
	if _cuerpo == null:
		return
	if not is_instance_valid(_presa) or not is_instance_valid(_cuerpo) or _en_otras_manos():
		_presa = null
		_cuerpo = null
		_vuelve = -1.0
		return
	if _vuelve >= 0.0:                                     # lo soltó: vuelve a su lugar
		_vuelve += delta / 0.16
		var meta := _presa.global_transform * _cuerpo_base
		var e := Estados.si_hay(_presa)
		if e != null and e.tiene("derribado"):
			meta.basis = meta.basis * Basis(Vector3.BACK, PI / 2.2)
		if _vuelve >= 1.0:
			_dejar_cuerpo()
			return
		_cuerpo.global_transform = _cuerpo_desde.orthonormalized().interpolate_with(meta.orthonormalized(), smoothstep(0.0, 1.0, _vuelve))
		return
	if _a.is_empty() or not _a.has("agarre"):
		_suelta_presa()
		return
	var k: Array = _a["agarre"]["claves"]
	var n := 0
	while n < k.size() - 2 and _t > float(k[n + 1][0]):
		n += 1
	var a: Array = k[n]
	var b: Array = k[n + 1]
	var f := clampf((_t - float(a[0])) / maxf(0.001, float(b[0]) - float(a[0])), 0.0, 1.0)
	var p := Vector3(a[1], a[2], a[3]).lerp(Vector3(b[1], b[2], b[3]), f) * escala
	var q := Quaternion(a[4], a[5], a[6], a[7]).normalized().slerp(Quaternion(b[4], b[5], b[6], b[7]).normalized(), f)
	var giro := Basis(Vector3.UP, modelo.rotation.y)
	var base := giro * Basis(q)
	var cadera := m.global_position + giro * p
	var va := Transform3D(base, cadera - base * Vector3(0.0, CADERA, 0.0))
	_cuerpo.global_transform = _cuerpo_desde.orthonormalized().interpolate_with(va, smoothstep(0.0, 0.16, _t - _agarro))
	if not m.replica:                                      # y el jugador de verdad va debajo: ahí cae
		var e := Estados.si_hay(_presa)
		if e != null:
			e._mover_objetivo(_plano(cadera - _presa.global_position) * clampf(delta * 14.0, 0.0, 1.0))
		_cuerpo.global_transform = _cuerpo_desde.orthonormalized().interpolate_with(va, smoothstep(0.0, 0.16, _t - _agarro))


func _suelta_presa() -> void:
	if _presa == null:
		return
	if is_instance_valid(_presa) and is_instance_valid(_cuerpo) and _presa.get("ko") != true and is_inside_tree():
		_cuerpo_desde = _cuerpo.global_transform
		_vuelve = 0.0
		_presa_suelta()
	else:
		_dejar_cuerpo()


func _presa_suelta() -> void:
	if not m.replica and _a.has("agarre"):                 # lo que lo sujetaba termina acá, aunque le quedara una pizca
		var e := Estados.si_hay(_presa)
		var cual := str(_a["agarre"]["estado"])
		if e != null and e.activos.has(cual) and float(e.activos[cual]["hasta"]) - e._ahora() < 0.12:
			e.activos[cual]["hasta"] = e._ahora()


## Entre tres soldados puede pasar que uno lo agarre mientras otro todavía lo está dejando en su lugar: manda el último.
func _en_otras_manos() -> bool:
	return int(_cuerpo.get_meta(&"en_manos", 0)) != get_instance_id()


func _dejar_cuerpo() -> void:
	if _cuerpo != null and is_instance_valid(_cuerpo) and not _en_otras_manos():
		_cuerpo.remove_meta(&"en_manos")
		_cuerpo.transform = _cuerpo_base
		if _presa != null and is_instance_valid(_presa):
			var e := Estados.si_hay(_presa)
			if _presa.get("ko") == true:
				_cuerpo.rotation.x = -PI / 2.0              # quedó KO en sus manos: tendido, como siempre
			elif e != null and e.tiene("derribado"):
				_cuerpo.rotation.z = PI / 2.2               # ya tumbado (estados.gd lo levanta cuando se le pasa)
	_presa = null
	_cuerpo = null
	_vuelve = -1.0


func _exit_tree() -> void:
	_dejar_cuerpo()


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+agarra":
		var j := _jugador()
		if j != null and _a.has("agarre") and _presa == null:
			_t = maxf(_t, float(_a["agarre"]["t"]))
			_agarrar(j)
		return
	if nombre == "+contesta":
		_contesta = _a.has("contra")
		return
	super(nombre, puntos)


## Le pegaron con los brazos arriba.
func _contestar() -> void:
	if _contesta or m.replica:
		return
	_contesta = true
	m.avisar_acto("+contesta")


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if m._estado == "ko" or anim == null:
		return danio
	var j: Node3D = m.jugador
	if not de_bot and j != null and is_instance_valid(j) and _hacia(j.global_position).dot(_frente()) < -0.15:
		_atras = 3.0
	if _que == ACCION and not _a.is_empty():
		if _a.has("contra") and _t >= float(_a["contra"]["desde"]) and _t < float(_a["contra"]["hasta"]):
			_contestar()
			Son.ef("bloqueo", m.global_position, 0.0, 0.9)
			Luz.destello(_mundo(), m.global_position + _frente() * 0.6 * escala + Vector3.UP * alto * 0.6 * escala, 1.0, 0.16, Color(1.0, 0.95, 0.8, 0.9))
			return maxi(1, int(round(danio * (1.0 - float(_a["contra"]["reduce"])))))
		if _a.has("abierto") and _t >= float(_a["abierto"][0]) and _t < float(_a["abierto"][1]):
			return int(round(danio * 1.25))
		return danio
	if m.replica or _que >= GOLPE or not m.puede_mover_estados or not m.puede_atacar_estados:
		return danio
	for id in ataques:
		if ataques[id].has("reaccion") and danio >= float(m.vida_max) * float(ataques[id]["reaccion"]) and _listo(id):
			m._empezar_caza()
			_estado = "caza"
			_hacer(id, 0.04)
			return maxi(1, int(round(danio * 0.25)))
	return danio


func _doler(cuanto: float, primera: bool) -> void:
	if _que == ACCION and _a.has("contra") and _t >= float(_a["contra"]["desde"]) and _t < float(_a["contra"]["hasta"]):
		_contestar()                                       # el golpe fue de otro jugador: acá solo se ve que le bajó la vida
	super(cuanto, primera)


# ------------------------------------------------------------------ terminar y moverse

func _soltar() -> void:
	var venia := not _a.is_empty()
	var clip := _clip
	_suelta_presa()
	if is_instance_valid(_voz_ataque) and _t < float(_a.get("corta", 0.0)) - 0.3:
		_voz_ataque.volume_db = -60.0                      # se lo cortaron (termina sola: así Sonido la descuenta)
	_voz_ataque = null
	super()
	if not venia:
		return
	_a = {}
	_salio = Vector3.INF
	var r: Array = tabla["respiro"]
	_respira = randf_range(float(r[0]), float(r[1]))
	_absorber()
	if m._estado != "ko" and clip == _clip and m.puede_atacar_estados:
		_tocar(str(espera_pelea[0]), 0.26, float(espera_pelea[1]))
	if not m.replica and m._estado == "caza" and randf() < 0.35:
		_apartarse()


## El clip dejó el cuerpo corrido de su lugar (el tacle termina más adelante): el monstruo pasa a estar ahí.
func _absorber() -> void:
	if _raiz < 0:
		return
	var p := _corrido()
	if p.length() < 0.06 or not _celda_ok(m.global_position + p, m.global_position):
		return
	m.global_position += p
	m.global_position.y = _suelo(m.global_position)
	_antes = m.global_position
	_resto = 0.40


## Cuánto lo tiene corrido la animación, en el mundo.
func _corrido() -> Vector3:
	return Basis(Vector3.UP, modelo.rotation.y) * _plano(esq.get_bone_pose_position(_raiz)) * escala


## Si está encima del jugador y tiene listo algo de lejos, corre a buscar distancia.
func _apartarse() -> void:
	var j := _jugador()
	if j == null or _plano(j.global_position - m.global_position).length() > 2.6:
		return
	for id in ataques:
		if float(ataques[id]["de"]) >= 1.8 and float(ataques[id]["peso"]) > 0.0 and _listo(id):
			var fuera := -_hacia(j.global_position)
			for k in 6:
				var d := fuera.rotated(Vector3.UP, randf_range(-0.5, 0.5) * (1.0 + k * 0.5))
				var p: Vector3 = m.global_position + d * randf_range(3.0, 4.2)
				if _celda_ok(p, m.global_position) and _celda_ok(m.global_position + d * 1.5, m.global_position):
					_huida = p
					_huye = 1.7
					return
			return


func _vivir(delta: float) -> void:
	m._enfriamiento = 9.0                                  # el golpe suelto de siempre no lo usa: pega con sus técnicas
	_atras -= delta
	if _que != ACCION:
		_respira -= delta                                  # también mientras le duele: si no, pegándole seguido no atacaría nunca
	if m._estado == "caza":
		for k in _espera:
			_espera[k] = float(_espera[k]) - delta
		_separarse(delta)
	elif m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_espera.clear()
	if _huye > 0.0:
		_huye -= delta
		if _que >= GOLPE or m._estado != "caza" or not m.puede_mover_estados or _plano(_huida - m.global_position).length() < 0.25 \
				or not _celda_ok(m.global_position + _hacia(_huida) * 0.6, m.global_position):
			_huye = 0.0
		else:
			m._caminar(_huida, float(m.datos["velocidad"]) * 1.25 * float(m.mult_estados), delta)
		if _huye <= 0.0:
			_respira = minf(_respira, 0.1)


## Después de un agarre quedan uno encima del otro: da un paso atrás sin darle la espalda.
func _separarse(delta: float) -> void:
	var j := _jugador()
	if _que == ACCION or _huye > 0.0 or m.replica or j == null or not m.puede_mover_estados:
		return
	var d := _plano(m.global_position - j.global_position)
	if d.length() >= CERCA:
		return
	var p: Vector3 = m.global_position + (d.normalized() if d.length() > 0.05 else -_frente()) * minf(1.8 * delta, CERCA - d.length())
	if _celda_ok(p, m.global_position):
		m.global_position = Vector3(p.x, _suelo(p), p.z)
		_antes = m.global_position


func _hacia(p: Vector3) -> Vector3:
	var d := _plano(p - m.global_position)
	return d.normalized() if d.length() > 0.05 else _frente()


# ------------------------------------------------------------------ dibujo

func _animar(delta: float) -> void:
	if _que == ACCION and not _a.is_empty() and anim.current_animation != "":      # el clip va exactamente en el segundo que dice el ataque
		_debe = maxf(0.0, (_t - anim.current_animation_position) / maxf(0.05, anim.speed_scale)) - delta
	super(delta)
	if _se_ve and absf(_largo - 1.0) > 0.01 and not _a.is_empty():
		for h in _hijos:
			var p := esq.get_bone_pose_position(h)
			if p.z > BRAZO and _estira(esq.get_bone_name(h)):
				p.z = _mas_lejos(p.z)
				esq.set_bone_pose_position(h, p)
	if _resto > 0.0:                                       # mientras se mezcla con lo que sigue, el cuerpo no patina
		_resto -= delta
		var c := _corrido() if _resto > 0.0 else Vector3.ZERO
		m._modelo.position = Vector3(-c.x, m._modelo.position.y, -c.z)
	if _hueso_cadera >= 0 and _que == ACCION and _tam > 0.03:
		sube = maxf(0.0, esq.get_bone_global_pose(_hueso_cadera).origin.y - _cadera0 - 0.12) * escala
	_llevar_presa(delta)


func _estira(nombre: String) -> bool:
	for p in _a.get("piezas", []):
		if nombre.begins_with(p):
			return true
	return false


## Dónde va una pieza para que el ataque llegue justo hasta el jugador: lo que está junto al blanco (la explosión) se corre entero, sin
## deformarse; lo que viaja hacia él se reparte por el camino.
func _mas_lejos(z: float) -> float:
	var blanco := float(_a["z"])
	var junto := maxf(BRAZO + 0.1, blanco - 0.5)
	var corre := blanco * (_largo - 1.0)
	if z >= junto:
		return z + corre
	return BRAZO + (z - BRAZO) * (junto + corre - BRAZO) / (junto - BRAZO)


## Lo que se ve y se oye cuando llega un golpe. El clip ya trae sus estelas y nubes: acá va lo que depende de si alcanzó.
func _se_nota(_n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	var fuerte := float(g["mult"])
	var gran: bool = str(g["forma"]) != "franja" and float(g["r"]) >= 1.4
	if gran and _calidad < 3 and _se_ve:
		var c: Vector3 = _lugar if str(g["forma"]) == "zona" else m.global_position
		Luz.onda(_mundo(), c + Vector3.UP * 0.08, 0.4, float(g["r"]) * 1.15, 0.42, Color(1.0, 0.72, 0.45, 0.7))
		Luz.soltar(_mundo(), c + Vector3.UP * 0.12, {"tex": "humo", "tapa": 1.0, "n": 16, "vida": 0.8, "forma": "anillo", "r": float(g["r"]) * 0.45,
				"afuera": true, "alza": 0.35, "abre": 18.0, "vel": [1.4, 3.0], "freno": 4.0, "tam": [0.4, 0.95], "curva": "crece", "color": Luz.POLVO})
	if fuerte >= 1.0 or gran:
		_sacudir(0.05 + 0.05 * fuerte, 0.22)
	if not ok or j == null:
		return
	var p := j.global_position + Vector3.UP * 0.9
	var son := _quien
	if fuerte >= 0.7:
		_sonar(son + "_golpazo", 0.0, 0.92 if fuerte >= 1.2 else 1.0)
	elif fuerte > 0.0:
		_sonar(son + "_pega", 0.0 if fuerte >= 0.3 else -4.0, 1.0)
	if _calidad < 3 and fuerte > 0.0:
		Luz.destello(_mundo(), p - _dir * 0.3, 0.55 + 0.6 * minf(fuerte, 1.5), 0.13, Color(1.0, 0.93, 0.75, 0.9))


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 9.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## La nube que queda en el lugar: envenena y frena al que esté adentro. Sigue aunque él ya no esté.
func _dejar_nube(donde: Vector3, d: Dictionary) -> void:
	var r := float(d["r"])
	var s := float(d["s"])
	var verde := [[0.0, Color(0.55, 0.82, 0.36, 0.0)], [0.2, Color(0.55, 0.82, 0.36, 0.55)], [1.0, Color(0.42, 0.62, 0.42, 0.0)]]
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.35, {"tex": "humo", "tapa": 1.0, "n": 34 if _calidad < 3 else 12, "vida": 1.5, "dura": s, "forma": "caja", "caja": Vector3(r * 0.7, 0.25, r * 0.7),
			"abre": 180.0, "vel": [0.1, 0.4], "freno": 0.4, "grav": Vector3(0, 0.25, 0), "tam": [0.7, 1.5], "curva": "crece", "color": verde})
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r, s, Color(0.45, 0.85, 0.30, 0.8))
	if m.replica:
		return
	var quien: WeakRef = weakref(m)
	var a := Kit.animado(_mundo(), donde, s)
	a.paso = _tic_nube.bind(quien, donde, d, [0.0])


static func _tic_nube(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	var mo = quien.get_ref()
	if lleva[0] < float(d["cada"]) or mo == null:
		return
	lleva[0] = 0.0
	var j = mo.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true or Vector2(j.global_position.x - donde.x, j.global_position.z - donde.z).length() > float(d["r"]) \
			or absf(j.global_position.y - donde.y) > 2.0:
		return
	var e := Estados.de(j)
	if e != null:
		e.aplicar("frenado", 0.8, float(d["freno"]), donde, mo)
		if not e.tiene("veneno"):                          # no se suma sin fin: mientras siga adentro, sigue envenenado
			e.aplicar("veneno", 1.5, float(d["veneno"]) * 3.0 * float(mo.datos["ataque"]), donde, mo)


## La pista de sonido del ataque entero (si el monstruo trae las suyas).
func _que_suene(nombre: String) -> void:
	var son := "%s_%s" % [_quien, nombre]
	if not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % son):
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_to(m.global_position) < 30.0:
		_voz_ataque = Son.ef(son, m.global_position, 0.0, 1.0, 0.0)
