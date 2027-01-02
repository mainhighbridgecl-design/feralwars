extends SceneTree
## godot --headless --path . --script pruebas/brujo_vfx.gd
const HUSKY := ["rayo_oscuro", "mirada_de_piedra", "plaga"]
const DEFINITIVAS := {
	"eclipse": {"Luna": 1, "Corona": 2, "Sombra": 1},
	"maldicion_ancestral": {"Calavera": 2, "Runa0": 2},
	"manada_espectral": {"LoboT": 4},
}

class ActorPrueba extends Node3D:
	var vivo
	var _calidad_visual := 1
	var oficio := ""
	var _hab := []

var clases
var razas
var recetas
var arma
var ataque
var lanzador
var referencias := {}
var errores := 0
var combinaciones := 0
var ultimas := 0
var tiros := 0

func _initialize() -> void:
	call_deferred("_probar")

func _comprobar(ok: bool, mensaje: String) -> void:
	if not ok:
		push_error(mensaje)
		errores += 1

func _probar() -> void:
	# Cargar tras inicializar los autoloads del juego (Red).
	clases = load("res://juego3d/progresion/clases.gd")
	razas = load("res://juego3d/jugador/razas.gd")
	arma = load("res://juego3d/habilidades/golpe_arma.gd")
	recetas = load("res://juego3d/habilidades/recetas.gd")
	ataque = load("res://juego3d/combate/ataque_basico.gd")
	lanzador = load("res://juego3d/habilidades/lanzador.gd").new()
	var escena := Node3D.new()
	root.add_child(escena)
	current_scene = escena
	escena.add_child(lanzador)
	var datos = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/habilidades.json"))
	var activas := []
	for raza in datos["razas"]:
		if raza["id"] == "labrador":
			for rama in raza["ramas"]:
				for h in rama["habilidades"]:
					if h["tipo"] == "activa":
						activas.append(h)
	_comprobar(activas.size() == 15, "Catálogo incompleto del Brujo")
	var variantes := 0
	for raza in clases.datos()["razas"]:
		if "brujo" in clases.datos()["razas"][raza]:
			for sexo in ["", "_hembra"]:
				_variante("perro_" + raza, sexo, activas)
				variantes += 1
	_variante("perro_labrador", "", activas, false)
	variantes += 1
	for id in ["husky_siberiano__kawarimi", "labrador__desconocido", "labrador__eclipse__otro"]:
		_comprobar(recetas.RecetasBrujo.familia(id) == "", "Se interceptó " + id)
	_comprobar(variantes >= 7 and combinaciones == variantes * activas.size(), "Faltan variantes")
	_comprobar(ultimas == 2 * variantes * DEFINITIVAS.size() and tiros == 2 * variantes, "Prueba incompleta")
	if errores == 0:
		print("OK Brujo: %d asignaciones, %d definitivas con carga e impacto, %d disparos" % [combinaciones, ultimas, tiros])
	quit(1 if errores else 0)

func _variante(raza: String, sexo: String, activas: Array, con_modelo := true) -> void:
	var q := ActorPrueba.new()
	q.name = raza + sexo + ("" if con_modelo else "_sin_modelo")
	q.oficio = clases.oficio(raza, "brujo")
	current_scene.add_child(q)
	var forma := "hembra" if sexo != "" else "macho"
	if con_modelo and razas.es_vivo(raza, forma, "brujo"):
		var cuadros: Array = razas.Vivo.montar(raza, q, {"arma": "normal"}, {}, forma, "brujo")
		q.vivo = razas.Vivo.de(cuadros)
		_comprobar(q.vivo != null and q.vivo._es_brujo(), "Modelo equivocado en %s" % q.name)
		for clip in q.vivo._habilidades.values() + q.vivo._carga.values():
			_comprobar(clip not in q.vivo._con_efectos, "Efecto duplicado en %s, %s" % [q.name, clip])
		_comprobar("Idle" in q.vivo._con_efectos, "Se perdieron los gestos de descanso en %s" % q.name)
	print("Variante ", q.name, " con esqueleto" if q.vivo else " sin esqueleto")
	_comprobar(not recetas.con_esqueleto("labrador__eclipse__otro", q), "Se aceptó una variante sin registrar")
	for h in activas:
		var id: String = h.id
		var nombre := id.get_slice("__", 1)
		var familia := "husky" if nombre in HUSKY else "labrador"
		_comprobar(recetas.RecetasBrujo.familia(id) == familia and recetas.con_esqueleto(id, q), "%s en %s" % [id, q.name])
		combinaciones += 1
		if h.get("definitiva", false):
			for remoto in [false, true]:
				_definitiva(q, h, nombre, remoto)
	for elemento in ["oscuridad", "naturaleza"]:
		_tiro(q, elemento)
	var cerca: float = ataque.disparar(current_scene, q.oficio, "normal", Vector3.UP, Vector3.UP + Vector3.BACK * 0.2, Callable(), "oscuridad", q)
	var minimo := 0.06 if q.vivo != null and raza == "perro_husky_siberiano" else 0.05
	_comprobar(is_equal_approx(cerca, minimo), "Cambió el tiempo mínimo de impacto en %s" % q.name)
	current_scene.get_child(-1).free()
	q.free()

# Misma escena, instante y calidad. Se comparan las piezas visibles y sus materiales compartidos.
func _comparar(m, fase: String, esperadas: Dictionary = {}) -> void:
	var piezas := {}
	for k in m._mm:
		var mm: MultiMesh = m._mm[k].multimesh
		if mm.visible_instance_count > 0:
			piezas[k] = [mm.visible_instance_count, mm.mesh]
	for k in esperadas:
		_comprobar(piezas.has(k) and piezas[k][0] == esperadas[k], "Falta %s en %s" % [k, fase])
	if not referencias.has(fase):
		referencias[fase] = piezas
	_comprobar(not piezas.is_empty() and piezas == referencias[fase], "VFX distintos en %s para %s" % [fase, m.quien.name])

func _definitiva(q: ActorPrueba, h: Dictionary, nombre: String, remoto: bool) -> void:
	var dur := float(h.mecanica.casteo)
	var efectos: Array = lanzador.mostrar_carga(q, h.id, h.mecanica, dur, h.get("elemento", ""))
	var carga = q.get_meta("magia_cargando", null)
	if not is_instance_valid(carga):
		_comprobar(false, "Sin carga de " + nombre)
		return
	carga._process(dur)
	carga._process(0.1)
	_comprobar(is_equal_approx(carga.t, carga.sale - 0.2), "Carga desfasada de %s en %s" % [nombre, q.name])
	_comparar(carga, nombre + "_carga")
	lanzador.quitar_carga(q, efectos)
	_comprobar(carga.is_queued_for_deletion() and not q.has_meta("magia_cargando"), "Carga sin cancelar en %s" % q.name)
	efectos = lanzador.mostrar_carga(q, h.id, h.mecanica, dur, h.get("elemento", ""))
	carga = q.get_meta("magia_cargando")
	carga._process(dur)
	lanzador.quitar_carga(q, efectos, false)
	carga._process(0.1)
	_comprobar(is_equal_approx(carga.t, carga.sale - 0.1), "La carga quedó detenida en %s" % q.name)
	var objetivo := Node3D.new()
	current_scene.add_child(objetivo)
	objetivo.position = Vector3(0, 0, 4)
	var ctx := {"id": h.id, "quien": q, "mec": h.mecanica, "escena": current_scene,
		"lanzador": lanzador, "dir": Vector3.BACK, "punto": objetivo.position, "principal": objetivo,
		"t_impacto": h.mecanica.get("retraso", 0.0), "solo_visual": remoto}
	var espera: float = arma.empezar(q, h.id, h.mecanica, ctx)
	if espera > 0.0:
		var adicional = current_scene.get_child(-1)
		_comprobar(is_instance_of(adicional, arma.Efecto) and adicional._chispas == null, "Brillo adicional en %s" % q.name)
		adicional.free()
	recetas.dibujar(h.id, ctx)
	var m = current_scene.get_child(-1)
	_comprobar(m.get("que") == nombre and not q.has_meta("magia_cargando"), "Efecto equivocado de " + nombre)
	if m.get("que") != nombre:
		return
	if nombre == "manada_espectral":
		for i in int(h.mecanica.invoca.n):
			var lobo: Node3D = ctx.crear_invocacion.call(i)
			objetivo.add_child(lobo)
			lobo.position.x = i - 1.5
	else:
		ctx.al_golpe.call(objetivo)
	m._process(0.8)
	m._process(0.1)
	_comparar(m, nombre, DEFINITIVAS[nombre])
	m.free()
	objetivo.free()
	ultimas += 1

func _tiro(q: ActorPrueba, elemento: String) -> void:
	var desde := Vector3(0, 1.5, 0)
	var hasta := desde + Vector3.BACK * 5.0
	var golpes := []
	var tiempo: float = ataque.disparar(current_scene, q.oficio, "normal", desde, hasta, func(): golpes.append(1), elemento, q)
	var m = current_scene.get_child(-1)
	if m.get("que") != "tiro":
		_comprobar(false, "Proyectil de otra receta en %s" % q.name)
		return
	if q.vivo == null:
		_comprobar(m.to_global(m.a).is_equal_approx(desde), "Origen sin báculo en %s" % q.name)
	else:
		var hueso := "Frasco" if q.vivo.clase == "brujo" else "LuzB"
		_comprobar(m.to_global(m.a).is_equal_approx(q.vivo.lugar(hueso).origin), "Origen del báculo en %s" % q.name)
	m._process(tiempo * 0.5)
	_comparar(m, elemento, {"Roca0" if elemento == "naturaleza" else "Orbe": 1})
	_comprobar(golpes.is_empty() and is_equal_approx(tiempo, 5.0 / ataque.RAPIDEZ.baculo), "Velocidad del báculo")
	m._process(tiempo * 0.5)
	m._process(0.1)
	_comparar(m, elemento + "_impacto")
	_comprobar(golpes.size() == 1, "Impacto del báculo en %s" % q.name)
	m.free()
	tiros += 1
