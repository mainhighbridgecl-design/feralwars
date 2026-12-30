extends "res://juego3d/combate/criatura_tecnica.gd"
## Los monstruos que llegaron diseñados enteros (modelo, animaciones y tabla) y entran al juego con herramientas/diseno_al_juego.py: Rata de granero,
## Pulga Luchadora, Caracol Ermitaño, Armadillo Caballero, Heraldo Cabrío... Pelean como los demás monstruos de técnicas (criatura_tecnica.gd), con la
## tabla de juego/datos/ataques_<kit>.json. Acá está lo que sus tablas pueden pedir además, para no escribirlo de nuevo en cada uno:
##   cono       (ataque o golpe) grados que cubre un golpe 'propio': a su espalda no alcanza
##   en         (golpe) [costado, adelante] desde donde apuntó, en bloques: varios círculos con un solo aviso cada uno, que pegan cuando les toca
##   equis      (golpe) en vez de un círculo, dos tiras cruzadas: largo y ancho son medias medidas
##   huecos     (golpe) [grados, ...] por donde se pasa sin que toque; hueco = medio ancho de cada uno
##   dentro     (golpe) más cerca que esto no pega
##   mira       (golpe) solo le hace algo al que lo está mirando (grados)
##   cura       {de, a, parte, corta_con}: si llega al final se cura esa parte de su vida; tantos golpes se lo cortan y queda mareado
##   escudo     [desde, hasta, cuánto]: en ese rato recibe menos
##   charco     {golpe, r, s, estados}: deja en el piso algo que le hace eso al que lo pisa
##   abierto    [desde, hasta]: queda indefenso y recibe un cuarto más (criatura_tecnica.gd)
## `s` en cada golpe son los segundos entre que fija el lugar y que pega: lo que dura su aviso en el piso (lo calcula la herramienta).

const Hiena := preload("res://juego3d/combate/hiena_punk.gd")          # las formas de los avisos: abanico y tira
const Salamandra := preload("res://juego3d/combate/salamandra_malabarista.gd")      # y cómo se dibujan
const MAREADO := 1.8                 # segundos que queda mareado cuando le cortan algo

var _cortes := 0
var _colchon := 0.0                  # lo que se curó cuando la vida la lleva el servidor: se descuenta de los golpes que siguen
var _voz_gesto: Node = null


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_%s.json" % kit)))
	super(monstruo, kit)
	acciones["mareado"] = ["Aturdido", 1.0, MAREADO, ""]
	voz = {"herido": [kit + "_herido1", kit + "_herido2"], "alerta": [kit + "_alerta"], "muere": [kit + "_muere"]}
	for g in gestos:
		gestos[g][1] = kit + "_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = kit + "_te_vio"
	acciones["gana"][3] = kit + "_victoria"


## Si lo interrumpen en medio de un gesto, lo que venía sonando se calla.
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar_gesto()
	super(clip, que, mezcla, ritmo, planta, "", db, tono)
	if sonido == "" or not anim.has_animation(clip):
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(m.global_position) < 16.0:
		_voz_gesto = Son.ef(sonido, m.global_position, db, tono, 0.0)


func _callar_gesto() -> void:
	if is_instance_valid(_voz_gesto):
		_voz_gesto.volume_db = -60.0
	_voz_gesto = null


func _soltar() -> void:
	if _que == GESTO and _t < _fin - 0.3:
		_callar_gesto()
	super()


# ------------------------------------------------------------------ dónde pega

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_cortes = 0
	return super(nombre, mezcla)


## Dónde cae ese golpe: donde apuntó, corrido lo que diga la tabla.
func _centro(g: Dictionary) -> Vector3:
	if not g.has("en"):
		return _lugar
	var p := _lugar + _dir.cross(Vector3.UP) * -float(g["en"][0]) + _dir * float(g["en"][1])
	return Vector3(p.x, _suelo(p), p.z)


func _cono(g: Dictionary) -> float:
	return float(g.get("cono", _a.get("cono", 360.0)))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if g.has("equis"):
		var q := _plano(j.global_position - _centro(g))
		var a := _dir.rotated(Vector3.UP, PI / 4.0)
		var b := a.cross(Vector3.UP)
		return (absf(q.dot(a)) <= float(g["ancho"]) and absf(q.dot(b)) <= float(g["largo"])) or (absf(q.dot(b)) <= float(g["ancho"]) and absf(q.dot(a)) <= float(g["largo"]))
	if g.has("en"):
		return _plano(j.global_position - _centro(g)).length() <= float(g["r"])
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	if g.has("dentro") and p.length() < float(g["dentro"]):
		return false
	if str(g["forma"]) == "propio" and _cono(g) < 360.0 and p.length() > 0.3 and rad_to_deg(p.angle_to(_dir)) > _cono(g) * 0.5:
		return false
	if g.has("huecos"):
		var va := rad_to_deg(_dir.signed_angle_to(p.normalized(), Vector3.UP))
		for h in g["huecos"]:
			if absf(angle_difference(deg_to_rad(va), deg_to_rad(float(h)))) <= deg_to_rad(float(g["hueco"])):
				return false
	if g.has("mira"):
		return j.has_method("frente_modelo") and rad_to_deg((j.frente_modelo() as Vector3).angle_to(-_hacia(j.global_position))) <= float(g["mira"])
	return true


# ------------------------------------------------------------------ el aviso en el piso

## El borde del aviso es el borde del golpe: lo de adentro pega, lo de afuera no. Los golpes que caen en el mismo lugar llevan uno solo.
func _marcar(f: Dictionary, _g: Dictionary) -> void:
	if not _se_ve or _a.get("grupo", "") == "basico":
		return
	var hechos := {}
	var golpes: Array = _a["golpes"]
	for i in range(int(f["golpe"]), golpes.size()):
		var g: Dictionary = golpes[i]
		if i > int(f["golpe"]) and g.has("reapunta"):
			break
		if g.has("si"):
			continue
		var clave := "%s %s %s %s" % [g["forma"], g.get("en", ""), g["r"], g.get("largo", "")]
		if hechos.has(clave):
			continue
		hechos[clave] = true
		_dibujar(g, float(g["s"]) + 0.04)


func _dibujar(g: Dictionary, dura: float) -> void:
	var alza := Vector3.UP * 0.06
	var piso: Vector3 = m.global_position + alza
	var giro := atan2(_dir.x, _dir.z)
	if g.has("equis"):
		for s in [1.0, -1.0]:
			var d := _dir.rotated(Vector3.UP, s * PI / 4.0)
			Salamandra.dibujar_aviso(_mundo(), _centro(g) + alza - d * float(g["largo"]), Hiena._malla_tira(float(g["largo"]) * 2.0, float(g["ancho"])), 1.0, atan2(d.x, d.z), dura, ROJO)
	elif str(g["forma"]) == "franja":
		Salamandra.dibujar_aviso(_mundo(), piso, Hiena._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro, dura, ROJO)
	elif str(g["forma"]) == "zona":
		Salamandra.dibujar_aviso(_mundo(), _centro(g) + alza, Hiena._malla_abanico(360.0), float(g["r"]), giro, dura, ROJO)
	elif g.has("huecos"):                                  # lo que queda entre hueco y hueco
		var h: Array = g["huecos"].duplicate()
		h.sort()
		for k in h.size():
			var a := float(h[k]) + float(g["hueco"])
			var b := (float(h[k + 1]) if k + 1 < h.size() else float(h[0]) + 360.0) - float(g["hueco"])
			Salamandra.dibujar_aviso(_mundo(), piso, Hiena._malla_abanico(snappedf(b - a, 1.0)), float(g["r"]), giro + deg_to_rad((a + b) * 0.5), dura, ROJO)
	else:
		Salamandra.dibujar_aviso(_mundo(), piso, Hiena._malla_abanico(_cono(g)), float(g["r"]), giro, dura, ROJO)


# ------------------------------------------------------------------ lo que deja, lo que lo cura y lo que lo tapa

func _golpe(i: int, g: Dictionary) -> void:
	super(i, g)
	if not _a.is_empty() and _a.has("charco") and int(_a["charco"]["golpe"]) == i:
		var d: Dictionary = _a["charco"]
		var donde := _centro(g) if str(g["forma"]) == "zona" else m.global_position + _dir * float(d.get("z", 0.0))
		_dejar_charco(Vector3(donde.x, _suelo(donde), donde.z), d)


func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))      # como el veneno: veces su ataque


func _dejar_charco(donde: Vector3, d: Dictionary) -> void:
	var r := float(d["r"])
	var s := float(d["s"])
	var c := Color(str(d.get("color", "#6b4a2a")))
	if _se_ve:
		Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r, s, Color(c, 0.75))
		if _calidad < 3:
			Luz.soltar(_mundo(), donde + Vector3.UP * 0.1, {"tex": "suave", "tapa": 0.8, "n": 18, "vida": 1.1, "dura": s, "forma": "caja", "caja": Vector3(r * 0.65, 0.05, r * 0.65), "abre": 25.0, "vel": [0.2, 0.6],
					"grav": Vector3(0, 0.3, 0), "tam": [0.08, 0.2], "curva": "crece", "color": [[0.0, Color(c.lightened(0.3), 0.0)], [0.25, Color(c.lightened(0.25), 0.8)], [1.0, Color(c, 0.0)]]})
	if m.replica:
		return
	var a := Kit.animado(_mundo(), donde, s)
	a.add_to_group("charco_monstruo")
	a.paso = _tic_charco.bind(weakref(m), donde, d, [0.25])


static func _tic_charco(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	var mo = quien.get_ref()
	if lleva[0] < 0.3 or mo == null:
		return
	lleva[0] = 0.0
	var j = mo.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true or Vector2(j.global_position.x - donde.x, j.global_position.z - donde.z).length() > float(d["r"]) \
			or absf(j.global_position.y - donde.y) > 1.2:
		return
	var e := Estados.de(j)
	if e != null:
		for q in d["estados"]:
			e.aplicar(str(q["tipo"]), float(q["s"]), float(q["valor"]), donde, mo)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if accion == _nombre and not _a.is_empty() and _a.has("cura") and _pasa(float(_a["cura"]["a"])):
		_curarse(float(m.vida_max) * float(_a["cura"]["parte"]))


func _listo(id: String) -> bool:
	return super(id) and not (ataques[id].has("cura") and float(m.vida) >= float(m.vida_max) * 0.95)


func _curarse(cuanto: float) -> void:
	if int(m.generacion) >= 0:
		_colchon = cuanto
	else:
		m.vida = minf(float(m.vida_max), float(m.vida) + cuanto)
		_vida = float(m.vida)
		if m._barra:
			m._barra.value = m.vida
	if _se_ve:
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 2.0, 0.5, Color(0.45, 1.0, 0.6, 0.9))


func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "mareado":
		danio = int(round(danio * 1.25))
	elif _que == ACCION and not _a.is_empty() and _a.has("escudo") and _t >= float(_a["escudo"][0]) and _t < float(_a["escudo"][1]):
		Son.ef("bloqueo", m.global_position, -4.0, 1.1)
		danio = maxi(1, int(round(danio * (1.0 - float(_a["escudo"][2])))))
	danio = super(danio, de_bot)
	if _colchon > 0.0 and danio > 1:
		var tapa := minf(_colchon, float(danio) * 0.75)
		_colchon -= tapa
		danio -= int(tapa)
	return danio


func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or _a.is_empty() or not _a.has("cura") or _t < float(_a["cura"]["de"]) or _t >= float(_a["cura"]["a"]):
		return
	_cortes += 1
	if _cortes >= int(_a["cura"]["corta_con"]):
		_soltar()
		_huye = 0.0
		_hacer("mareado", 0.1)


# ------------------------------------------------------------------ cómo se ve el golpe

func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	if not g.has("en"):
		super(n, g, j, ok)
		return
	var antes := _lugar                                    # el polvo y la onda, donde cayó este
	_lugar = _centro(g)
	super(n, g, j, ok)
	_lugar = antes
	if _se_ve and _calidad < 3 and float(g["r"]) < 1.4:
		Luz.onda(_mundo(), _centro(g) + Vector3.UP * 0.07, 0.15, float(g["r"]) * 1.1, 0.3, Color(str(_a.get("color", "#ffc078")), 0.8))
