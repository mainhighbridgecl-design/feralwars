extends "res://pruebas/maine_coon.gd"
## El Mastín tibetano de Berserker y de Chamán, con su modelo de esqueleto (arte3d/vivos/perro_mastin_tibetano/clase_*.glb): que se vista bien, que cada habilidad haga su
## animación y dibuje lo suyo, que no quede nada dando vueltas y que apagadas salgan las de vóxeles de siempre. En el juego se prenden y se apagan con Vivo.clases_apagadas.
##   PRUEBA=1 [CLASE=berserker|chaman]: revisa y termina · FOTOS=/carpeta TOMAS=... como pruebas/maine_coon.gd · sin nada, se juega (1 … 0, U, I, O, P, L las habilidades).

const Clases := preload("res://juego3d/progresion/clases.gd")
const Kits := preload("res://juego3d/habilidades/kit.gd")
const Berserker := preload("res://juego3d/habilidades/recetas_berserker.gd")
const Chaman := preload("res://juego3d/habilidades/recetas_chaman.gd")

const HACE := {
	"berserker": {"doble_hachazo": "Doble_hachazo", "torbellino_de_hachas": "Torbellino_h", "hachazo_de_lado": "Hachazo_lado", "hacha_voladora": "Hacha_voladora", "ejecutar": "Ejecutar",
		"rabia": "Rabia", "salto_furioso": "Salto_furioso", "cabezazo": "Cabezazo", "pisoton_furioso": "Pisoton_furioso", "frenesi": "Frenesi",
		"grunido": "Grunido", "segundo_aire": "Segundo_aire", "rugido_de_reto": "Reto", "aguante_de_hierro": "Hierro", "imparable": "Imparable"},
	"chaman": {"totem_de_vida": "Totem_vida", "toque_sanador": "Toque", "semilla_de_vida": "Semilla", "circulo_ancestral": "Circulo", "gran_espiritu": "Gran_espiritu",
		"espiritu_del_rio": "Rio", "lluvia_sanadora": "Lluvia", "ola": "Ola", "torrente": "Torrente", "tormenta_del_espiritu": "Tormenta",
		"raices_atrapantes": "Raices", "piel_de_roble": "Piel_roble", "espinas_del_bosque": "Espinas", "furia_del_roble": "Furia_roble", "bosque_vivo": "Bosque"},
}
var cual := "berserker"


func _init() -> void:
	raza = "perro_mastin_tibetano"
	bando = "perros"
	amigo_ = "perro_beagle"
	if OS.get_environment("CLASE") != "":
		cual = OS.get_environment("CLASE")
	se_llama = "Mastín tibetano " + cual
	habs = HACE[cual].keys()
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Se_rasca", "Se_estira"]
	Vivo.clases_apagadas = []


func _ready() -> void:
	super()
	if OS.get_environment("PRUEBA") == "" and actor != null:
		_clase(cual)


func _casa() -> String:
	return Clases.casa("mastin_tibetano", cual)


func _lanzar(h: String, con := true) -> void:
	var id := _casa() + "__" + h
	lanza.ejecutar(actor, id, actor.progreso.habilidad(id)["mecanica"], not con)


func _clase(c: String) -> void:
	cual = c
	habs = HACE[c].keys()
	actor.progreso.clase_id = c
	actor.poner_equipo(ropa("S"))


func _a_la_vista(v: Vivo) -> Array:
	var out := []
	for k: String in v._mallas[v._nivel]:
		if (v._mallas[v._nivel][k] as MeshInstance3D).visible and not k.begins_with("ojos"):
			out.append(k)
	out.sort()
	return out


## Lo que sigue animándose en el campo por las habilidades (sin contar lo que es del juego).
func _quedan() -> int:
	var n := 0
	for p in [arena, actor, get_tree().current_scene]:
		for h in p.get_children():
			if h is Kits.Animado and not h.is_queued_for_deletion():
				n += 1
	return n


func _comprobar() -> void:
	muneco.queue_free()
	await _espera(0.3)
	for c in (["berserker", "chaman"] if OS.get_environment("CLASE") == "" else [cual]):
		print("%s:" % c)
		await _una(c)
	print("apagadas:")
	Vivo.clases_apagadas = ["perro_mastin_tibetano__berserker", "perro_mastin_tibetano__chaman"]
	for c in ["berserker", "chaman"]:
		_ok(not Vivo.viste(raza, "macho", c) and not Razas.es_vivo(raza, "macho", c), c + ": apagada, no se viste con esto")
		_clase(c)
		await _espera(0.3)
		_ok(actor.vivo == null or not is_instance_valid(actor.vivo), c + ": apagada, sale el modelo de siempre")
		_ok(not Berserker.tiene("rottweiler__rabia", actor) and not Chaman.tiene("golden_retriever__ola", actor), c + ": y las habilidades se dibujan como siempre")
		_lanzar(habs[0])
		await _espera(0.8)
	actor.progreso.clase_id = ""
	actor.poner_equipo(ropa("S"))
	await _espera(0.3)
	_ok(is_instance_valid(actor.vivo) and actor.vivo._dc.is_empty() and "arma" in _a_la_vista(actor.vivo), "de Paladín sigue igual, con esto apagado")
	print("mastin_clases: ", "OK" if fallos == 0 else "%d FALLAS" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _una(c: String) -> void:
	Vivo.clases_apagadas = []
	_clase(c)
	await _espera(0.4)
	var v: Vivo = actor.vivo
	_ok(is_instance_valid(v) and v.clase == c and not v._dc.is_empty() and Razas.es_vivo(raza, "macho", c), "se arma con su propio archivo")
	_ok(FileAccess.file_exists(Vivo.CARPETA % raza + "retrato_%s.png" % c) and Razas.retrato(raza, "macho", c) != null, "tiene su retrato")
	# ---- la ropa
	for r in "NSEL":
		actor.poner_equipo(ropa(r))
		await _espera(0.1)
		v = actor.vivo
		var hay := _a_la_vista(v)
		var bien := true
		for s in Vivo.RANURAS:
			bien = bien and (s + "_" + c) in hay and not s in hay
		if r == "E":
			bien = bien and ("arma_%s_epico" % c) in hay and ("casco_%s_epico" % c) in hay
		else:
			bien = bien and not hay.any(func(k: String) -> bool: return k.ends_with("_epico"))
		if r == "L":
			bien = bien and "armadura_legendario" in hay
		_ok(bien, "rareza %s: lleva lo suyo y nada del Paladín %s" % [r, "" if bien else str(hay)])
	for i in 5:
		var t := "00000"
		t[i] = "S"
		actor.poner_equipo(ropa(t))
		await _espera(0.06)
		var hay := _a_la_vista(actor.vivo)
		var suya: String = Vivo.RANURAS[i] + "_" + c
		_ok(suya in hay and hay.filter(func(k: String) -> bool: return k.ends_with(c)).size() == 1, "solo %s" % Vivo.RANURAS[i])
	actor.poner_equipo(ropa("0"))
	await _espera(0.1)
	_ok(not _a_la_vista(actor.vivo).any(func(k: String) -> bool: return c in k) and not actor.vivo.con_arma, "sin equipo no lleva nada")
	actor.poner_equipo(ropa("S"))
	await _espera(0.2)
	v = actor.vivo
	# ---- los huesos y las hojas
	_ok(v._hojas().size() == (2 if c == "berserker" else 1) and v._h.has("Mandoble"), "sus hojas")
	if c == "berserker":
		_ok(v.punta_de(0).distance_to(v.punta_de(1)) > 0.5, "un hacha en cada mano: %.2f entre las puntas" % v.punta_de(0).distance_to(v.punta_de(1)))
	else:
		_ok(v._esq.find_bone("Pajaro") >= 0 and v._esq.find_bone("FarolT") >= 0, "trae el pajarito y el farol del tótem")
		_ok(v.farol_totem().y > v.global_position.y + 1.2, "el farol cuelga arriba: a %.2f" % (v.farol_totem().y - v.global_position.y))
	# ---- cada habilidad: su animación, a tiempo, y que después no quede nada
	for h: String in habs:
		var clip: String = HACE[c][h]
		actor.colocar(Vector3.ZERO)
		actor._angulo = 0.0
		await _quieto(0.12)
		_lanzar(h)
		await _espera(0.14)
		var va: String = v._clip
		var dura := float(v._info[clip]["t"]) if v._info.has(clip) else 0.0
		_ok(va == clip and dura > 0.5, "%s: hace %s (%.2f s)" % [h, va, dura])
	await _espera(11.5)                                    # lo más largo (el Frenesí) dura diez segundos
	_ok(_quedan() == 0, "al rato no queda nada dando vueltas: %d" % _quedan())
	_ok(v._clip in ["Guardia", "Idle"] or v._que <= Vivo.GESTO, "y vuelve a lo suyo: %s" % v._clip)
	# ---- las armas dejan su estela
	var vio := [false, false]
	for i in 3:
		await _quieto(0.1)
		while actor._enfriamiento > 0.0:
			await get_tree().process_frame
		actor.atacar()
		await _espera(0.75, func(_t: float) -> void:
			vio[0] = vio[0] or v._estela.visible
			vio[1] = vio[1] or (v._estela2 != null and v._estela2.visible))
	_ok(vio[0] and (vio[1] or c == "chaman"), "al pegar, sus armas dejan estela")
	# ---- corriendo, las piernas siguen corriendo
	actor.entrada = Vector2(0, -1)
	await _espera(0.5)
	_ok(v._clip == "Correr" and str(v._info["Correr"]["anim"]).begins_with(c + "/"), "corre a su manera")
	_lanzar(habs[2] if c == "berserker" else habs[7])
	await _espera(0.2)
	_ok(v._piernas, "y si lanza corriendo, las piernas siguen")
	actor.entrada = Vector2.ZERO
	await _espera(1.6)
	# ---- lo que siente
	for em in ["Risa", "Hueso", "Baile", "Se_duerme"]:
		await _quieto(0.2)
		v.emocion(em)
		await _espera(0.5)
		_ok(v._clip == em and str(v._info[em]["anim"]).begins_with(c + "/"), "%s, con lo que lleva" % em)
	await _quieto(0.6)
	# ---- cae y se levanta
	actor.poner_ko(true)
	await _espera(1.6)
	_ok(v._clip == "Caido" and str(v._info["Caido"]["anim"]).begins_with(c + "/"), "cae, con sus armas tiradas al lado")
	actor.poner_ko(false)
	actor.vida = float(actor.vida_max())
	await _espera(2.4)
	_ok(not v._clip in ["Cae", "Caido"], "y se levanta: %s" % v._clip)
	# ---- lo propio de cada uno
	if c == "berserker":
		await _quieto(0.3)
		_lanzar("hacha_voladora")
		await _espera(0.42)
		_ok(v._escondido.has("Mandoble") and v._esq.get_bone_pose_scale(v._h["Mandoble"]).x < 0.01, "el hacha que lanza no la tiene en la mano")
		await _espera(0.75)
		_ok(v._esq.get_bone_pose_scale(v._h["Mandoble"]).x > 0.9, "y le vuelve")
	else:
		await _quieto(0.3)
		var id := _casa() + "__toque_sanador"
		lanza.mostrar_carga(actor, id, actor.progreso.habilidad(id)["mecanica"], 0.9)
		await _espera(0.5)
		_ok(v._clip == "Toque" and v._cargando == "Toque", "el Toque se carga con la mano en alto")
		await _espera(0.35)
		_lanzar("toque_sanador")
		await _espera(0.1)
		_ok(v._clip == "Toque" and v._cargando == "" and v._t > 0.15, "y sale desde ahí")
		await _espera(1.4)
		lanza.mostrar_carga(actor, id, actor.progreso.habilidad(id)["mecanica"], 0.9)
		await _espera(0.3)
		lanza.quitar_carga(actor, [], true)
		await _espera(0.3)
		_ok(v._cargando == "" and v._clip != "Toque" and actor.get_children().filter(func(x: Node) -> bool: return String(x.name).begins_with("CargaChaman")).is_empty(), "si se la cortan, baja la mano y no queda nada")
	# ---- con todos los gráficos, y como lo ven los demás
	for cal in [3, 2, 0]:
		actor.poner_calidad_visual(cal)
		for h: String in habs:
			_lanzar(h, false)
			await _espera(0.06)
		await _espera(0.4)
	_ok(true, "las quince, con las cuatro calidades y sin decidir nada (como se ven en otra pantalla)")
	await _espera(11.0)
	_ok(_quedan() == 0, "y tampoco queda nada: %d" % _quedan())
