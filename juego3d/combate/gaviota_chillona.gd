extends "res://juego3d/combate/criatura_comun.gd"
## Gaviota chillona ("kit": "gaviota" en monstruos.json), la pregonera del muelle de Puerto Sardina: grita por un cucurucho de diario, lleva un
## gorro de barquito de papel con un cangrejo capitán encima, pañuelo marinero, pito y salvavidas de cinturón. Lo común a todos está en
## criatura_comun.gd; lo suyo:
##   golpe normal   picotazo o aletazo. El mismo daño y al mismo ritmo de siempre: solo cambia el gesto
##   el grito       toma aire y grita por el cucurucho: las ondas salen en línea recta hacia adelante. La franja queda marcada en rojo un segundo
##                  antes. Al que alcanza le pega lo de un golpe y lo deja aturdido un momento (0,8 s); se suelta solo
##   la bandada     grita al cielo y tres gaviotas bajan en picada sobre un círculo marcado delante suyo. Entre las tres pegan lo de un golpe
##   la picada      sube con dos aletazos y cae en picada con el pico por delante sobre el lugar marcado. Pega lo de un golpe
## Cada ataque propio va en lugar de un golpe, uno cada tanto, y todos se esquivan saliendo de la marca. Los segundos son los de las
## animaciones (herramientas/gaviota_clips.py); los sonidos, de gaviota_sonido.py juego.

const ROJO := Color(1.0, 0.30, 0.18, 0.95)
const GRITO_MARCA := 0.12            # desde acá deja de apuntar y la franja queda marcada
const GRITO_PEGA := 1.20             # las ondas llegan
const GRITO_DESDE := 0.25            # la franja: de cuánto delante suyo...
const GRITO_HASTA := 2.4             # ...a cuánto (bloques)
const GRITO_ANCHO := 0.62            # medio ancho
const GRITO_ATURDE := 0.8
const BANDADA_MARCA := 0.55
const BANDADA_ADELANTE := 1.70
const BANDADA_RADIO := 0.80
const BANDADA_PEGA := [1.77, 2.03, 2.29]
const PICADA_MARCA := 0.30
const PICADA_PEGA := 1.20
const PICADA_ADELANTE := 0.85
const PICADA_RADIO := 0.72

var _especial := 6.0                 # segundos de pelea que faltan para el próximo ataque propio
var _donde := Vector3.ZERO
var _dir := Vector3.FORWARD


func _init() -> void:
	v_camina = 0.90
	v_corre = 3.5
	espera_pelea = ["Idle", 1.4]
	gestos = {
		"Anuncia": [2.5, "gaviota_anuncia"], "Acicala": [2.0, "gaviota_acicala"], "Pisotea": [1.5, "gaviota_pisotea"],
		"Ladea": [2.0, "gaviota_ladea"], "Rie": [1.0, "gaviota_rie"],
	}
	golpes = {"Picotazo": [0.47, 3.0, "gaviota_picotazo"], "Aletazo": [0.52, 2.0, "gaviota_aletazo"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.0, 1.4, "gaviota_te_vio"], "gana": ["Baila", 1.0, 3.6, "gaviota_baila"], "burla": ["Rie", 1.0, 2.2, "gaviota_rie"],
		"grito": ["Grito", 1.0, 2.5, "gaviota_grito"], "bandada": ["Bandada", 1.0, 3.2, "gaviota_bandada"], "picada": ["Picada", 1.0, 2.1, "gaviota_picada"],
	}
	con_efectos = ["Anuncia", "Pisotea", "Rie", "Te_vio", "Picotazo", "Aletazo", "Grito", "Bandada", "Picada", "Impacto", "Impacto_fuerte",
		"Aturdido", "Baila", "Muerte"]
	voz = {"herido": ["gaviota_herido_1", "gaviota_herido_2", "gaviota_herido_3"], "alerta": [""], "muere": ["gaviota_muere"]}
	paso_sonido = "gaviota_paso"
	r_muerte = 1.0
	cuanto_cae = 2.75
	rebote = 0.80


func _vivir(delta: float) -> void:
	if m._estado == "caza":
		_especial -= delta


func _visto(accion: String, _puntos: Array) -> void:
	if accion in ["grito", "bandada", "picada"]:
		_especial = randf_range(9.0, 14.0)


func _elegir_especial(dist: float) -> bool:
	if _especial > 0.0 or not m._alcanza_altura():
		return false
	var hay := []
	if dist < GRITO_HASTA - 0.3:
		hay.append("grito")
	if dist > 0.9 and dist < 2.6:
		hay.append("bandada")
	if dist < 1.6:
		hay.append("picada")
	if hay.is_empty():
		return false
	_especial = randf_range(9.0, 14.0)
	m._enfriamiento = float(m.datos["enfriamiento"]) * float(m.mult_cadencia_estados)      # va en lugar de un golpe
	return _hacer(str(hay[randi() % hay.size()]))


func _paso(accion: String, _delta: float) -> void:
	var esc := float(m._escala)
	match accion:
		"grito":
			if _t < GRITO_MARCA:
				_mirar_jugador()                           # apunta hasta que toma aire
			if _pasa(GRITO_MARCA):
				_dir = _frente()
				var a := m.global_position + _dir * GRITO_DESDE * esc
				var b := m.global_position + _dir * GRITO_HASTA * esc
				Luz.franja(_mundo(), Vector3(a.x, _suelo(a) + 0.05, a.z), Vector3(b.x, _suelo(b) + 0.05, b.z), GRITO_ANCHO * 2.0 * esc,
						GRITO_PEGA - GRITO_MARCA, ROJO)
			if _pasa(GRITO_PEGA):
				var j := _jugador()
				if j != null and _en_franja(j.global_position, esc) and _golpear_zona(j.global_position, 0.05):
					golpe_visual(j.global_position)
					if not m.replica and j.get("ko") != true:
						var e := Estados.de(j)
						if e != null:
							e.aplicar("aturdido", GRITO_ATURDE, 0.0, m.global_position, m)      # corto, y se suelta solo
		"bandada":
			if _t < BANDADA_MARCA:
				_mirar_jugador()
			if _pasa(BANDADA_MARCA):
				_donde = m.global_position + _frente() * BANDADA_ADELANTE * esc
				Luz.marca(_mundo(), Vector3(_donde.x, _suelo(_donde) + 0.05, _donde.z), BANDADA_RADIO * esc, float(BANDADA_PEGA[0]) - BANDADA_MARCA, ROJO)
			for s in BANDADA_PEGA:
				if _pasa(float(s)) and _golpear_zona(_donde, BANDADA_RADIO * esc, 0.34):
					golpe_visual(m.victima().global_position)
		"picada":
			if _t < PICADA_MARCA:
				_mirar_jugador()
			if _pasa(PICADA_MARCA):
				_donde = m.global_position + _frente() * PICADA_ADELANTE * esc
				Luz.marca(_mundo(), Vector3(_donde.x, _suelo(_donde) + 0.05, _donde.z), PICADA_RADIO * esc, PICADA_PEGA - PICADA_MARCA, ROJO)
			sube = maxf(0.0, 0.7 * sin(PI * clampf((_t - 0.2) / 1.0, 0.0, 1.0))) * esc if _t < PICADA_PEGA else 0.0      # el nombre sube con ella
			if _pasa(PICADA_PEGA) and _golpear_zona(_donde, PICADA_RADIO * esc):
				golpe_visual(m.victima().global_position)


## ¿Está dentro de la franja del grito? (marcada al tomar aire: aunque el jugador se mueva, la franja no lo sigue)
func _en_franja(p: Vector3, esc: float) -> bool:
	var d := _plano(p - m.global_position)
	var largo := d.dot(_dir)
	var lado := absf(d.dot(Vector3(_dir.z, 0, -_dir.x)))
	return largo > GRITO_DESDE * esc - 0.3 and largo < GRITO_HASTA * esc and lado < GRITO_ANCHO * esc
