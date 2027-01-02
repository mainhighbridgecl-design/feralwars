extends "res://pruebas/golden_retriever.gd"
## El Husky siberiano: la misma prueba que el Golden Retriever (teclas, PRUEBA=1, FOTOS, POSES, RETRATO, LUCE y CLASE), con él puesto. CLASE=brujo o berserker lo pone de esa clase;
## sin nada, Ninja. Está prendido en el juego desde el 31-dic-2026; para apagarlo, poner "perro_husky_siberiano" en Vivo.apagadas (juego3d/jugador/personaje_vivo.gd). Acá sale prendido igual.

const Ninja := preload("res://juego3d/habilidades/ninja.gd")
const HU := preload("res://juego3d/habilidades/recetas_husky.gd")
const LAS_SUYAS := {
	"": ["abanico_de_shuriken", "bomba_de_sapo", "dardo_de_sapo", "niebla_toxica", "lluvia_de_mil_estrellas", "corte_relampago", "iaido", "corte_rapido", "tajo_del_viento_norte",
		"danza_de_la_luna", "kawarimi", "kunai_con_cuerda", "humo_ninja", "clones_de_sombra", "pacto_sombra"],
	"brujo": ["orbe_sombrio", "garras_del_abismo", "rayo_oscuro", "vacio", "eclipse", "maldicion_de_pulgas", "mirada_de_piedra", "mal_de_ojo", "plaga", "maldicion_ancestral",
		"hueso_fantasma", "sello_de_piedra", "espiritu_guardian", "aullido_fantasma", "manada_espectral"],
	"berserker": ["doble_hachazo", "torbellino_de_hachas", "hachazo_de_lado", "hacha_voladora", "ejecutar", "rabia", "salto_furioso", "cabezazo", "pisoton_furioso", "frenesi",
		"grunido", "segundo_aire", "rugido_de_reto", "aguante_de_hierro", "imparable"]}


var _reloj: FileAccess                  # RELOJ=/archivo con reloj.so (herramientas/maine_coon_pelicula) y --fixed-fps: las fotos salen en el segundo pedido, tarde lo que tarde
var _van := 0.0


func _enter_tree() -> void:
	if OS.get_environment("RELOJ") != "":
		_reloj = FileAccess.open(OS.get_environment("RELOJ"), FileAccess.READ_WRITE)


func _process(delta: float) -> void:
	_van += delta
	if _reloj:
		_reloj.seek(0)
		_reloj.store_64(int(_van * 1e6) + 1)
		_reloj.flush()
	super(delta)
	if OS.get_environment("SOL") != "":                        # SOL=-40: de dónde le pega (grados, contados como el giro de la cámara)
		for l: DirectionalLight3D in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
			l.rotation_degrees = Vector3(-42, float(OS.get_environment("SOL")), 0)


func _init() -> void:
	super()
	raza = "perro_husky_siberiano"
	se_llama = "Husky siberiano"
	marco_ = [Vector2i(1272, 1532), {"": 2.60, "brujo": 2.72, "berserker": 2.72}[clase_], Vector3(0.0, {"": 1.02, "brujo": 1.08, "berserker": 1.06}[clase_], 0.0), -0.30]
	habs = LAS_SUYAS[clase_]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", {"brujo": "Cuenta_secretos", "berserker": "Su_cola"}.get(clase_, "Don_tronco"),
		{"brujo": "Cuaderno_g", "berserker": "Lame_hielo"}.get(clase_, "Secreto"), "Aulla", "Huellas"]


## Sus seis ojos: parte con Botón clásico, uno celeste y uno miel.
func _ojos_de() -> Array:
	return ["Botón clásico", "Luna", "Cachorro", "Eclipse", "Brillo de sol", "Globo"]


func _propias() -> void:
	await _ojos()
	var v: Vivo = actor.vivo
	if clase_ == "":
		await _ninja(v)
		return
	print("los gestos de siempre, con su arma:")
	var ap := "_b" if clase_ == "brujo" else "_k"
	var de: Array = v._d["solo_arma"][clase_]
	_ok(de.size() >= 14 and de.all(func(c: String) -> bool: return str(v._info[c]["anim"]).trim_suffix("_x2") == c + ap), "%d gestos cambian por dónde queda el arma" % de.size())
	var a: Animation = v._ap.get_animation(str(v._info["Saludo"]["anim"]))
	var b: Animation = v._ap.get_animation(str(v._de_siempre["Saludo" + ap]["anim"]))
	_ok(a == b and a.get_track_count() > 60, "y siguen siendo el gesto entero (%d pistas)" % a.get_track_count())
	if clase_ == "berserker":
		print("las dos hachas:")
		muneco.global_position = actor.global_position + Vector3(0, 0, 1.4)
		await _quieto(1.0)
		var visto := {}
		var antes: int = muneco.vida if muneco.get("vida") != null else 0
		actor.atacar()
		await _espera(0.75, func(_t: float) -> void:
			if v._estela._seguia:
				visto["la derecha"] = v._t
			if v._estela2 != null and v._estela2._seguia:
				visto["la izquierda"] = v._t)
		_ok(visto.size() == 2, "%s deja estela con las dos: %s" % [v._clip, str(visto)])
		_ok(muneco.get("vida") == null or muneco.vida < antes, "y pega")


func _ninja(v: Vivo) -> void:
	print("maestro de armas:")
	for q in [[4.2, "Lanza"], [1.3, "Ataque"]]:
		await _quieto(1.0)
		muneco.global_position = actor.global_position + Vector3(0, 0, q[0])
		while actor._enfriamiento > 0.0:
			await get_tree().process_frame
		actor.atacar()
		await _espera(0.1)
		_ok(v._clip.begins_with(q[1]), "a %.1f bloques: %s (%s)" % [q[0], v._clip, actor.modo_ninja])
	print("lo que hace cuando le pegan:")
	for q in [["kawarimi", "Kawarimi_sale"], ["iaido", "Iaido_contra"]]:
		await _quieto(1.5)
		muneco.global_position = actor.global_position + Vector3(0, 0, 1.6)
		_lanzar(q[0])
		await _espera(0.5)
		var estaba := actor.global_position
		if q[0] == "kawarimi":
			Ninja.kawarimi(lanza, muneco)
		else:
			Ninja.iaido_contra(lanza, muneco)
		await _espera(0.05)
		_ok(v._clip == q[1], "%s: %s" % [q[0], v._clip])
		await _espera(0.5)
		if q[0] == "kawarimi":
			_ok(actor.global_position.distance_to(estaba) > 1.5, "ya no estaba ahí (se corrió %.1f)" % actor.global_position.distance_to(estaba))
	print("marcas de sapo:")
	await _quieto(1.5)
	Ninja.marcar(lanza, muneco, 3)
	await _espera(0.2)
	var m := muneco.get_node_or_null("MarcasSapo")
	_ok(m != null and m.del_husky and m.marcas.size() == 3, "tres sapitos sobre el otro")
	print("lo que lleva a la espalda:")
	for s in ["capa", "mochila"]:
		var eq: Dictionary = ropa("S")
		eq[s] = "superior"
		var aparte := Node3D.new()
		add_child(aparte)
		aparte.global_position = actor.global_position                        # donde mira la cámara: al que no se ve, el juego no lo anima
		var otro: Vivo = Vivo.de(Razas.cargar_modelos_equipo(raza, aparte, eq, null, "macho"))
		await _espera(0.3)
		_ok(otro != null and otro._esq.get_bone_pose_scale(otro._esq.find_bone("Tronco")).x < 0.01, "con %s, Don Tronco va guardado" % s)
		aparte.queue_free()
	var con_daga: Dictionary = ropa("S")
	con_daga["arma_izquierda"] = "superior"
	var dos := Node3D.new()
	add_child(dos)
	dos.global_position = actor.global_position
	var el: Vivo = Vivo.de(Razas.cargar_modelos_equipo(raza, dos, con_daga, null, "macho"))
	await _espera(0.3)
	_ok(el != null and el._esq.get_bone_pose_scale(el._esq.find_bone("Shuriken")).x < 0.01, "con una daga en la mano izquierda, guarda el copo")
	dos.queue_free()


## Las variantes con el báculo (_b) y con las hachas (_k) solo vienen en el modelo de esa clase.
func _de_otra(c: String) -> bool:
	return super(c) or (c.ends_with("_b") and clase_ != "brujo") or (c.ends_with("_k") and clase_ != "berserker")
