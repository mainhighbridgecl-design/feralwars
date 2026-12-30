extends Node3D
## Pose ociosa: cuando el personaje lleva unos segundos sin hacer nada se pone como un animal de verdad.
##   Gatos: se sientan y se lamen la pata, se lavan la cara, se lamen la pierna y se estiran en cuatro patas.
##   Perros: se sientan y se rascan la oreja con la pata de atrás, olfatean y se sacuden en cuatro patas y, después
##           de un rato, se persiguen la cola dando vueltas.
##   Después de un minuto sin hacer nada se echan a dormir: el gato hecho pan (las cuatro patas metidas, la cola al
##   costado y la cabeza derecha) y el perro en la pose de la esfinge (los antebrazos estirados al frente y la cabeza
##   que baja sobre ellos); respiran y cierran los ojos. El gato también cierra los ojos casi todo el rato al lamerse.
##   Para eso el esqueleto tiene codo (brazo / antebrazo), rodilla (pierna / pie) y tobillo (pie / planta).
##
## No dobla la malla (eso deforma los vóxeles): parte una copia del cuadro "quieto" en piezas rígidas (cuerpo, cabeza,
## brazos, piernas con su pie y cola), cada una colgada de su punto de giro, y las mueve enteras, como bloques. El arma se esconde.
## Las piezas se reconocen por la posición de cada triángulo, con las medidas de herramientas/personajes_v2.py
## (1 vóxel = 1/24 de bloque, frente hacia +Z, cadera a 11 vóxeles, cuello a 24, hombros a 21,5).
## herramientas/pose_ociosa_vista.py dibuja las mismas poses para revisarlas sin abrir Godot.

const SON := preload("res://juego3d/audio/son.gd")
const ESPERA := 20.0                 # segundos quieto antes de empezar
const DORMIR := 120.0                # segundos quieto antes de echarse a dormir
const OJOS_CERRADOS := 0.12          # alto de los ojos al cerrarse (se aplastan; cerrados del todo se cambian por párpados)
const ACOMODARSE := 2.6              # segundos de la vuelta que se da antes de echarse a dormir
const MEZCLA := 0.55                 # segundos para pasar de una pose a otra
const V := 1.0 / 24.0
## Esqueleto: muslo (pierna) -> rodilla -> pierna de abajo (pie) -> tobillo -> planta; brazo -> codo -> antebrazo.
const PADRE := {"cuerpo": "", "pierna_i": "", "pierna_d": "", "pie_i": "pierna_i", "pie_d": "pierna_d",
		"planta_i": "pie_i", "planta_d": "pie_d", "cabeza": "cuerpo", "brazo_i": "cuerpo", "brazo_d": "cuerpo",
		"antebrazo_i": "brazo_i", "antebrazo_d": "brazo_d", "cola": "cuerpo"}
const ORDEN := ["cuerpo", "pierna_i", "pierna_d", "pie_i", "pie_d", "planta_i", "planta_d", "cabeza", "brazo_i", "brazo_d",
		"antebrazo_i", "antebrazo_d", "cola"]
const CODO := 16.0                   # alturas de las articulaciones en vóxeles (las mismas de herramientas/exportar_ocio.py)
const RODILLA := 5.0
const TOBILLO := 2.0
const MUSLO := -1.82                 # sentado: el muslo hacia adelante y un poco arriba; el pie queda vertical en el suelo
const ACCIONES_GATO := {"lamer_pata": 4.6, "lavar_cara": 4.0, "lamer_pierna": 4.4, "estirarse": 3.4}
const ACCIONES_PERRO := {"rascar_oreja": 3.4, "olfatear": 3.2, "sacudirse": 1.6, "perseguir_cola": 3.2}
const TARDE := {"estirarse": 30.0, "perseguir_cola": 34.0}   # estas, solo después de un rato sin hacer nada

var gato := true
var fuente: Node3D = null            # el cuadro del que salió la copia (si cambia, hay que rehacerla)
var _raiz := Node3D.new()            # sube y baja para que siempre apoye en el suelo; gira al perseguir la cola
var _nodos := {}                     # parte -> Node3D (su punto de giro)
var _piv := {}                       # parte -> Vector3 en vóxeles (espacio del cuadro)
var _cajas := {}                     # parte -> AABB en vóxeles relativa a su punto de giro
var _ancho := 7.5
var _largo_brazo := 10.5
var _a4 := 1.5                       # inclinación del torso en cuatro patas
var _ab := 0.0                       # cuánto se adelantan las patas delanteras sentado
var _ts := 0.8                       # inclinación del torso sentado (las patas de adelante justo tocan el suelo)
var _rng := RandomNumberGenerator.new()

var _meta := "sentado"               # pose (o acción) a la que va
var _t := 0.0                        # tiempo dentro de la acción
var _dur := 0.0
var _mezcla := 1.0
var _desde := {}                     # parte -> Quaternion al empezar la mezcla
var _actual := {}                    # parte -> Quaternion
var _lado := 1.0                     # 1: brazo / pierna derecha, -1: izquierda
var _quieto := 0.0                   # tiempo total sin hacer nada (para las acciones "tarde")
var _anterior := ""
var _t_son := 0.0
var _giro := 0.0                     # vueltas de la cola (rad)
var _ojos: Node3D = null             # la copia de los ojos (Cara_ojos) que va con la cabeza
var _ojos_base := Transform3D.IDENTITY
var _ojos_centro := Vector3.ZERO     # centro de los ojos en su espacio (para aplastarlos sobre él)
var _cierre := 0.0                   # 0 abiertos .. 1 cerrados
var _parpados: Node3D = null         # ojos cerrados: el pelo tapa el ojo y queda una rayita oscura (uno por ojo)


const ROMPE := 0.05                  # margen para no clasificar por la cara compartida de dos vóxeles

## Copia `cuadro` partida en piezas. raza: "gato_*" / "perro_*".
func preparar(cuadro: Node3D, raza: String) -> void:
	fuente = cuadro
	gato = raza.begins_with("gato")
	_ancho = 8.5 if raza.begins_with("perro_mastin_tibetano") else (8.0 if raza.begins_with("perro_rottweiler") else 7.5)
	_rng.randomize()
	var a := _ancho
	_piv = {"cuerpo": Vector3(0, 11, 0), "pierna_i": Vector3(-(a - 3.5), 11, 0), "pierna_d": Vector3(a - 3.5, 11, 0),
			"pie_i": Vector3(-(a - 3.5), RODILLA, 0), "pie_d": Vector3(a - 3.5, RODILLA, 0),
			"planta_i": Vector3(-(a - 3.5), TOBILLO, 0), "planta_d": Vector3(a - 3.5, TOBILLO, 0),
			"cabeza": Vector3(0, 24, 0), "brazo_i": Vector3(-(a + 2.5), 21.5, 0), "brazo_d": Vector3(a + 2.5, 21.5, 0),
			"antebrazo_i": Vector3(-(a + 2.5), CODO, 0), "antebrazo_d": Vector3(a + 2.5, CODO, 0), "cola": Vector3(0, 11, -4)}
	add_child(_raiz)
	for n in ORDEN:
		var nodo := Node3D.new()
		nodo.name = n
		_nodos[n] = nodo
		var padre: String = PADRE[n]
		if padre == "":
			_raiz.add_child(nodo)
			nodo.position = _piv[n] * V
		else:
			_nodos[padre].add_child(nodo)
			nodo.position = (_piv[n] - _piv[padre]) * V
		_actual[n] = Quaternion.IDENTITY
		_desde[n] = Quaternion.IDENTITY
	var min_brazo := 99.0
	var cajas := {}
	# las piezas puestas: cada hijo del cuadro es un .glb (cuerpo, casco, armadura...) o la cara; el modelo vestido
	# (sin equipo) es el cuadro mismo
	var piezas: Array = [cuadro] if str(cuadro.scene_file_path) != "" else cuadro.get_children()
	var caras: Array = []
	for h in cuadro.get_children():
		if str(h.name).begins_with("Cara_"):
			caras.append(h)
	for pieza in piezas:
		if not pieza is Node3D or str(pieza.name).begins_with("Cara_") or str(pieza.name) == "Arma":
			continue
		if pieza.name == "Accesorios":
			# Conserva las piezas enteras. El corte del cuerpo confundiría la capa con la cola.
			for mi in pieza.get_children():
				var parte := "cuerpo"
				if mi.name.begins_with("Viaje_lentes") or mi.name.begins_with("Viaje_boca"):
					parte = "cabeza"
				elif mi.name.begins_with("Viaje_guantes") or mi.name.begins_with("Viaje_anillo") or mi.name.begins_with("Viaje_arma_izquierda"):
					parte = "antebrazo_d" if mi.position.x > 0 else "antebrazo_i"
				var copia := mi.duplicate() as MeshInstance3D
				copia.position -= _piv[parte] * V
				_nodos[parte].add_child(copia)
			continue
		var ruta := str(pieza.scene_file_path)
		if ruta.get_file().begins_with("arma_"):
			continue                                        # el arma se esconde mientras está en cuatro patas
		var mat: Material = null
		for mi in (pieza as Node).find_children("*", "MeshInstance3D", true, false):
			mat = (mi as MeshInstance3D).material_override
			break
		var rel := _relativo(pieza, cuadro) if pieza != cuadro else Transform3D.IDENTITY
		var ocio := str(pieza.get_meta("ocio", _ruta_ocio(ruta)))
		if ocio != "" and ResourceLoader.exists(ocio):
			# herramientas/exportar_ocio.py: un nodo cerrado por pieza (sin agujeros donde se tocaban)
			var escena: Node = (load(ocio) as PackedScene).instantiate()
			for mi in escena.find_children("*", "MeshInstance3D", true, false):
				var m := mi as MeshInstance3D
				var parte := str(m.name)
				if not _piv.has(parte):
					continue
				var nuevo := MeshInstance3D.new()
				nuevo.mesh = m.mesh
				nuevo.material_override = mat
				nuevo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				nuevo.transform = Transform3D(Basis.IDENTITY, -_piv[parte] * V) * rel
				_nodos[parte].add_child(nuevo)
				var caja := _caja(m.mesh.get_aabb(), rel, parte)
				cajas[parte] = caja if not cajas.has(parte) else (cajas[parte] as AABB).merge(caja)
				if parte == "brazo_d" or parte == "antebrazo_d":
					min_brazo = minf(min_brazo, caja.position.y + _piv[parte].y)
			escena.free()
			continue
		# sin su versión en piezas (no debería pasar): se parte la malla acá
		for mi in (pieza as Node).find_children("*", "MeshInstance3D", true, false):
			if mi.get_parent() is Node3D and str(mi.get_parent().name).begins_with("Cara_"):
				continue
			var m := mi as MeshInstance3D
			if m.mesh == null:
				continue
			var rel_m := _relativo(m, cuadro)
			for s in m.mesh.get_surface_count():
				var por_parte := _partir(m.mesh.surface_get_arrays(s), rel_m)
				for parte in por_parte:
					var malla := ArrayMesh.new()
					malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, por_parte[parte])
					var nuevo := MeshInstance3D.new()
					nuevo.mesh = malla
					nuevo.material_override = m.material_override
					nuevo.position = -_piv[parte] * V
					_nodos[parte].add_child(nuevo)
					var caja := _caja(malla.get_aabb(), Transform3D.IDENTITY, parte)
					cajas[parte] = caja if not cajas.has(parte) else (cajas[parte] as AABB).merge(caja)
	# la cara (ojos y boca) va entera con la cabeza
	for c in caras:
		var copia := (c as Node3D).duplicate() as Node3D
		copia.transform = Transform3D(Basis.IDENTITY, -_piv["cabeza"] * V) * _relativo(c, cuadro)
		_nodos["cabeza"].add_child(copia)
		if str(c.name) == "Cara_ojos":
			_ojos = copia
			_ojos_base = copia.transform
			var caja := AABB()
			var hay := false
			for mi in copia.find_children("*", "MeshInstance3D", true, false):
				var m := mi as MeshInstance3D
				if m.mesh == null:
					continue
				var ca := _relativo(m, copia) * m.mesh.get_aabb()
				caja = ca if not hay else caja.merge(ca)
				hay = true
			_ojos_centro = caja.get_center() if hay else Vector3.ZERO
	_armar_parpados()
	_cajas = cajas
	_largo_brazo = 21.5 - min_brazo if min_brazo < 99.0 else 10.5
	_a4 = acos(clampf((_largo_brazo - 11.0) / 10.5, -0.3, 0.6))
	# sentado como gato: el trasero en el suelo (cadera a ~3,5 vóxeles), los pies de atrás planos un poco adelante y
	# las patas de adelante rectas al suelo; el torso se inclina lo justo para que lleguen
	_ts = acos(clampf((_largo_brazo - 3.5) / 10.5, cos(0.96), cos(0.26)))
	_ab = 0.0
	_meta = "sentado"
	_mezcla = 0.0
	visible = false


## cuerpo_quieto.glb -> cuerpo_ocio.glb, armadura_epico_quieto.glb -> armadura_epico_ocio.glb,
## casco_epico.glb -> casco_epico_ocio.glb, quieto.glb (vestido) -> ocio.glb. "" si no tiene.
static func _ruta_ocio(ruta: String) -> String:
	if ruta == "":
		return ""
	var dir := ruta.get_base_dir()
	var f := ruta.get_file().get_basename()
	if f == "quieto":
		return dir + "/ocio.glb"
	if f.ends_with("_quieto_dos"):                     # con el arma de dos manos: en la pose el arma no va
		return dir + "/" + f.trim_suffix("_quieto_dos") + "_ocio.glb"
	if f.contains("_quieto_dos_"):                     # el arma que cambia de forma (Beagle): "_quieto_dos_<forma>"
		return dir + "/" + f.get_slice("_quieto_dos_", 0) + "_ocio.glb"
	if f.ends_with("_quieto"):
		return dir + "/" + f.trim_suffix("_quieto") + "_ocio.glb"
	if f.begins_with("casco_"):
		return dir + "/" + f + "_ocio.glb"
	return ""


## Caja de una malla (metros, espacio de la pieza) en vóxeles, relativa al punto de giro de `parte`.
func _caja(aabb: AABB, rel: Transform3D, parte: String) -> AABB:
	var c := rel * aabb
	return AABB(c.position / V - _piv[parte], c.size / V)


static func _es_arma(n: Node, hasta: Node) -> bool:
	while n != null and n != hasta:
		if str(n.name) == "Arma":
			return true
		n = n.get_parent()
	return false


static func _relativo(n: Node3D, hasta: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var p: Node = n
	while p != null and p != hasta:
		if p is Node3D:
			t = (p as Node3D).transform * t
		p = p.get_parent()
	return t


## Reparte los triángulos de una superficie por pieza. Devuelve {parte: arrays de malla}.
func _partir(arrays: Array, rel: Transform3D) -> Dictionary:
	var vs: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ns = arrays[Mesh.ARRAY_NORMAL]
	var cs = arrays[Mesh.ARRAY_COLOR]
	var uvs = arrays[Mesh.ARRAY_TEX_UV]
	var idx = arrays[Mesh.ARRAY_INDEX]
	var n_tri: int = (idx.size() if idx != null else vs.size()) / 3
	var base := rel.basis
	var datos := {}                      # parte -> [verts, normales, colores, uvs, indices, mapa]
	for t in n_tri:
		var i0: int = idx[t * 3] if idx != null else t * 3
		var i1: int = idx[t * 3 + 1] if idx != null else t * 3 + 1
		var i2: int = idx[t * 3 + 2] if idx != null else t * 3 + 2
		var a := rel * vs[i0]
		var b := rel * vs[i1]
		var c := rel * vs[i2]
		var nn := (b - a).cross(c - a)
		if nn.length_squared() < 1e-12:
			continue
		var centro := (a + b + c) / 3.0 / V - nn.normalized() * 0.5   # centro del vóxel dueño de la cara
		var parte := _parte(centro)
		if not datos.has(parte):
			datos[parte] = [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedVector2Array(), PackedInt32Array(), {}]
		var d: Array = datos[parte]
		for i in [i0, i1, i2]:
			var mapa: Dictionary = d[5]
			if not mapa.has(i):
				mapa[i] = (d[0] as PackedVector3Array).size()
				d[0].append(rel * vs[i])
				d[1].append((base * (ns[i] as Vector3)).normalized() if ns != null else nn.normalized())
				if cs != null:
					d[2].append(cs[i])
				if uvs != null:
					d[3].append(uvs[i])
			d[4].append(mapa[i])
	var out := {}
	for parte in datos:
		var d: Array = datos[parte]
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = d[0]
		arr[Mesh.ARRAY_NORMAL] = d[1]
		if cs != null:
			arr[Mesh.ARRAY_COLOR] = d[2]
		if uvs != null:
			arr[Mesh.ARRAY_TEX_UV] = d[3]
		arr[Mesh.ARRAY_INDEX] = d[4]
		out[parte] = arr
	return out


## Pieza de un vóxel (centro en vóxeles, espacio del cuadro).
func _parte(c: Vector3) -> String:
	if c.z < -4.6 and absf(c.x) < 3.6 and c.y < 26.0:
		return "cola"
	if absf(c.x) >= _ancho and c.y >= 7.0 and c.y < 24.6:
		if c.y < CODO:
			return "antebrazo_d" if c.x > 0.0 else "antebrazo_i"
		return "brazo_d" if c.x > 0.0 else "brazo_i"
	if c.y >= 24.0:
		return "cabeza"
	if c.y < TOBILLO:
		return "planta_d" if c.x > 0.0 else "planta_i"
	if c.y < RODILLA:
		return "pie_d" if c.x > 0.0 else "pie_i"
	if c.y < 11.0:
		return "pierna_d" if c.x > 0.0 else "pierna_i"
	return "cuerpo"


# ------------------------------------------------------------------ cada cuadro

## quieto: el dueño sigue sin hacer nada. Devuelve true mientras hay que mostrar la pose (y esconder los cuadros).
func animar(delta: float, quieto: bool, nodo_sonido: Node3D) -> bool:
	if not quieto:
		# se mueve, ataca o lo golpean: se levanta al instante (el juego manda)
		_quieto = 0.0
		if visible:
			visible = false
			_reiniciar()
		return false
	_quieto += delta
	if _quieto < ESPERA:
		return false
	visible = true
	_t += delta
	_mezcla = minf(1.0, _mezcla + delta / MEZCLA)
	# fin de la acción: vuelve a la pose de descanso y después elige otra
	if _dur > 0.0 and _t >= _dur and _meta != "acomodarse":
		_cambiar("sentado" if _meta != "perseguir_cola" or gato else "cuatro", 0.0)
		_dur = -_rng.randf_range(2.5, 5.0)             # descanso (negativo = descansando)
	elif _dur < 0.0 and _t >= -_dur:
		_empezar_accion()
	elif _dur == 0.0 and _mezcla >= 1.0 and _t > 1.2:
		_dur = -_rng.randf_range(0.8, 2.0)             # recién sentado: espera un poco antes de la primera
	# al rato sin hacer nada se da una vuelta acomodándose, como los animales de verdad, y se echa a dormir (y se queda
	# así hasta que se mueva)
	if _meta == "acomodarse" and _t >= _dur:
		_cambiar("dormir", 1e9)
	elif _quieto >= DORMIR and _meta != "dormir" and _meta != "acomodarse" and _dur <= 0.0:
		_cambiar("acomodarse", ACOMODARSE)
	var meta := _pose(_meta, _t)
	var f := smoothstep(0.0, 1.0, _mezcla)
	for n in ORDEN:
		var q: Quaternion = (_desde[n] as Quaternion).slerp(meta.get(n, Quaternion.IDENTITY), f)
		_actual[n] = q
		(_nodos[n] as Node3D).quaternion = q
	_apoyar()
	_cerrar_ojos(delta)
	if _meta == "perseguir_cola":
		_giro += delta * TAU / 0.95 * -_lado * minf(1.0, _t / 0.6)
		_raiz.rotation.y = _giro
		_raiz.position.x = sin(_giro) * 0.12
		_raiz.position.z = cos(_giro) * 0.12 - 0.12
	elif _meta == "acomodarse":
		# una vuelta entera en su lugar (termina mirando adonde miraba: no hay que volver a girar)
		_giro = -_lado * TAU * smoothstep(0.0, _dur, _t)
		_raiz.rotation.y = _giro
		_raiz.position.x = sin(_giro) * 0.1
		_raiz.position.z = cos(_giro) * 0.1 - 0.1
	else:
		_raiz.rotation.y = lerp_angle(_raiz.rotation.y, 0.0, 1.0 - exp(-6.0 * delta))
		_giro = _raiz.rotation.y
		_raiz.position.x = lerpf(_raiz.position.x, 0.0, 1.0 - exp(-6.0 * delta))
		_raiz.position.z = lerpf(_raiz.position.z, 0.0, 1.0 - exp(-6.0 * delta))
	_sonidos(delta, nodo_sonido)
	return true


func _reiniciar() -> void:
	_meta = "sentado"
	_t = 0.0
	_dur = 0.0
	_mezcla = 0.0
	_giro = 0.0
	_cierre = 0.0
	if is_instance_valid(_ojos):
		_ojos.transform = _ojos_base
		_ojos.visible = true
	if is_instance_valid(_parpados):
		_parpados.visible = false
	_raiz.rotation = Vector3.ZERO
	_raiz.position = Vector3.ZERO
	for n in ORDEN:
		_actual[n] = Quaternion.IDENTITY
		_desde[n] = Quaternion.IDENTITY
		(_nodos[n] as Node3D).quaternion = Quaternion.IDENTITY


func _cambiar(meta: String, dur: float) -> void:
	for n in ORDEN:
		_desde[n] = _actual[n]
	_meta = meta
	_t = 0.0
	_dur = dur
	_mezcla = 0.0
	_t_son = 0.4


func _empezar_accion() -> void:
	var lista: Dictionary = ACCIONES_GATO if gato else ACCIONES_PERRO
	var opciones := []
	for a in lista:
		if a != _anterior and _quieto >= float(TARDE.get(a, 0.0)):
			opciones.append(a)
	if opciones.is_empty():
		opciones = lista.keys()
	var accion: String = opciones[_rng.randi() % opciones.size()]
	_anterior = accion
	_lado = 1.0 if _rng.randf() < 0.5 else -1.0
	_cambiar(accion, float(lista[accion]) * _rng.randf_range(0.95, 1.3))


## Sube o baja la pose para que lo más bajo toque el suelo.
func _apoyar() -> void:
	var minimo := 1e9
	for n in ORDEN:
		if not _cajas.has(n):
			continue
		var t := _global(n)
		var caja: AABB = _cajas[n]
		for i in 8:
			var p := t * (caja.get_endpoint(i))
			minimo = minf(minimo, p.y)
	if minimo < 1e8:
		_raiz.position.y = -minimo * V


## Transformación de una pieza respecto de la raíz, en vóxeles.
func _global(n: String) -> Transform3D:
	var padre: String = PADRE[n]
	var propia := Transform3D(Basis(_actual[n]), _piv[n] if padre == "" else _piv[n] - _piv[padre])
	return propia if padre == "" else _global(padre) * propia


# ------------------------------------------------------------------ las poses

static func _e(x: float, y: float, z: float) -> Quaternion:
	return Quaternion.from_euler(Vector3(x, y, z))


## Rotación que hace apuntar en `dir` (espacio del padre) a una pieza que cuelga hacia abajo (brazo, pierna).
static func _apuntar(dir: Vector3) -> Quaternion:
	return Quaternion(Vector3.DOWN, dir.normalized())


## La pose de cada acción en el tiempo t. Los ángulos están probados en herramientas/pose_ociosa_vista.py.
func _pose(que: String, t: float) -> Dictionary:
	var L := _lado
	var ts := _ts                                  # torso sentado
	var a4 := _a4
	var ab := _ab
	var brazo := "brazo_d" if L > 0.0 else "brazo_i"
	var otro_brazo := "brazo_i" if L > 0.0 else "brazo_d"
	var pierna := "pierna_d" if L > 0.0 else "pierna_i"
	var pie := "pie_d" if L > 0.0 else "pie_i"
	var hombro := Vector3(L * (_ancho + 2.5), 10.5, 0.0)   # hombro en el espacio del cuerpo
	var r := {}
	match que:
		"sentado":
			_sentado(r, t)
		"cuatro":
			_cuatro(r, t)
		"lamer_pata":
			# sube la pata a la boca y se la lame: la cabeza baja hacia ella con cada lengüetazo
			_sentado(r, t)
			var lamida := maxf(0.0, sin(t * 8.5))
			var cab := Vector3(-ts + 0.45 + 0.12 * lamida, 0.45 * L, -0.12 * L)
			r["cabeza"] = _e(cab.x, cab.y, cab.z)
			var boca := Vector3(0, 13, 0) + Basis.from_euler(cab) * Vector3(0, 3.0, 7.5)
			r[brazo] = _apuntar(boca + Vector3(1.5 * L, -1.0 + 0.6 * lamida, 0.5) - hombro)
		"lavar_cara":
			# se moja la pata y se la pasa por la cara hasta detrás de la oreja, una y otra vez
			_sentado(r, t)
			var ciclo := fmod(t, 1.6) / 1.6
			var lamer := ciclo < 0.45
			var barrido := smoothstep(0.45, 0.95, ciclo)
			var lamida := maxf(0.0, sin(t * 9.0)) if lamer else 0.0
			var cab := Vector3(-ts + (0.45 + 0.12 * lamida if lamer else 0.15), (0.45 if lamer else 0.2) * L, (-0.12 if lamer else -0.3) * L)
			r["cabeza"] = _e(cab.x, cab.y, cab.z)
			var boca := Vector3(0, 13, 0) + Basis.from_euler(cab) * Vector3(0, 3.0, 7.5) + Vector3(1.5 * L, -1.0, 0.5)
			var oreja := Vector3(0, 13, 0) + Basis.from_euler(cab) * Vector3(5.5 * L, 11.0, 3.0)
			var hasta := boca if lamer else boca.lerp(oreja, barrido)
			r[brazo] = _apuntar(hasta - hombro)
		"lamer_pierna":
			# levanta una pierna bien alto, como los gatos, y se la lame inclinado sobre ella
			_sentado(r, t)
			var lamida := maxf(0.0, sin(t * 8.0))
			r["cuerpo"] = _e(0.15, 0, 0)
			r["cabeza"] = _e(0.6 + 0.1 * lamida, 0.45 * L, 0)
			r[pierna] = _e(-2.6, 0, 0.5 * L)
			r[pie] = _e(0.5, 0, 0)
			_dedos(r, pierna, Vector3(0.1 * L, 1.0, 0.35))          # la punta del pie hacia arriba, no hacia atrás
			r[otro_brazo] = _e(-0.4, 0, 0)
			r[brazo] = _e(-0.75, 0, 0.2 * L)
		"estirarse":
			# en cuatro patas estira las de adelante, baja el pecho, levanta la cola y la cabeza
			_cuatro(r, t)
			var e := smoothstep(0.0, 0.9, t) * (1.0 - smoothstep(_dur - 0.8, _dur, t))
			r["cuerpo"] = _e(a4 + 0.35 * e, 0, 0)
			r["brazo_i"] = _e(-a4 - 1.4 * e, 0, 0)
			r["brazo_d"] = _e(-a4 - 1.4 * e, 0, 0)
			r["cabeza"] = _e(-a4 - 0.7 * e, 0, 0)
			r["cola"] = _e(-0.6 - 1.0 * e, 0.15 * sin(t * 2.0), 0)
			r["pierna_i"] = _e(0.12 * e, 0, 0)
			r["pierna_d"] = _e(0.12 * e, 0, 0)
		"rascar_oreja":
			# sentado, sube la pata de atrás por el costado y se rasca la oreja rapidísimo con la cabeza ladeada
			_sentado(r, t)
			var rasca := sin(t * 28.0)
			r["cuerpo"] = _e(ts, 0, -0.22 * L)
			r[pierna] = _e(-1.55, 0, (1.25 + 0.12 * rasca) * L)
			r[pie] = _e(0.6, 0, 0)
			_dedos(r, pierna, Vector3(0.25 * L, 1.0, 0.45))
			r["cabeza"] = _e(-ts + 0.25, 0.15 * L, 0.65 * L + 0.04 * rasca)
			r[brazo] = _e(-ts - ab, 0, 0.25 * L)
			r["cola"] = _e(-1.2, 0.35 * sin(t * 7.0), 0)
		"olfatear":
			# en cuatro patas, la nariz al suelo: olfatea a un lado y al otro moviendo la cola
			_cuatro(r, t)
			r["cabeza"] = _e(-a4 + 0.45 + 0.05 * sin(t * 15.0) * maxf(0.0, sin(t * 2.3)), 0.4 * sin(t * 1.3), 0)
			r["cola"] = _e(-0.9, 0.5 * sin(t * 11.0), 0)
		"sacudirse":
			# se sacude entero como al salir del agua: la cabeza, el cuerpo y la cola, cada uno un poco después
			_cuatro(r, t)
			var fuerza := sin(PI * clampf(t / maxf(0.2, _dur - 0.2), 0.0, 1.0))
			r["cuerpo"] = _e(a4, 0, 0.32 * sin(t * 30.0 - 0.6) * fuerza)
			r["cabeza"] = _e(-a4, 0.35 * sin(t * 30.0) * fuerza, 0.25 * sin(t * 30.0 - 0.3) * fuerza)
			r["cola"] = _e(-0.6, 0.7 * sin(t * 30.0 - 1.4) * fuerza, 0)
		"acomodarse":
			# en cuatro patas, olfateando el suelo, da una vuelta pisando corto antes de echarse
			_cuatro(r, t)
			var paso := sin(t * 14.0)
			r["cabeza"] = _e(-a4 + 0.35, 0.3 * L, 0)
			r["cuerpo"] = _e(a4, 0.15 * L, 0)
			r["pierna_i"] = _e(0.3 * paso, 0, 0)
			r["pierna_d"] = _e(-0.3 * paso, 0, 0)
			r["brazo_i"] = _e(-a4 - 0.3 * paso, 0, 0)
			r["brazo_d"] = _e(-a4 + 0.3 * paso, 0, 0)
			r["cola"] = _e(-0.7, 0.3 * sin(t * 3.0), 0)
		"dormir":
			if gato:
				_pan(r, t)
			else:
				_acostado(r, t)
		"perseguir_cola":
			# en cuatro patas mira hacia atrás a su cola y gira persiguiéndola (la raíz da las vueltas)
			_cuatro(r, t)
			var paso := sin(t * 16.0)
			r["cuerpo"] = _e(a4, 0.25 * L, 0)
			r["cabeza"] = _e(-a4 + 0.1, 1.0 * L, 0)
			r["cola"] = _e(-0.4, 0.9 * L + 0.2 * sin(t * 12.0), 0)
			r["pierna_i"] = _e(0.4 * paso, 0, 0)
			r["pierna_d"] = _e(-0.4 * paso, 0, 0)
			r["brazo_i"] = _e(-a4 - 0.4 * paso, 0, 0)
			r["brazo_d"] = _e(-a4 + 0.4 * paso, 0, 0)
	return r


func _sentado(r: Dictionary, t: float) -> void:
	var ts := _ts
	r["cuerpo"] = _e(ts, 0, 0)
	r["cabeza"] = _e(-ts, 0.22 * sin(t * 0.55), 0)
	r["brazo_i"] = _e(-ts - _ab, 0, 0)
	r["brazo_d"] = _e(-ts - _ab, 0, 0)
	r["pierna_i"] = _e(MUSLO, 0, 0.1)
	r["pierna_d"] = _e(MUSLO, 0, -0.1)
	r["pie_i"] = (r["pierna_i"] as Quaternion).inverse()       # el pie vuelve a quedar vertical, plano en el suelo
	r["pie_d"] = (r["pierna_d"] as Quaternion).inverse()
	r["cola"] = _e(-1.2, (0.25 * sin(t * 1.1)) if gato else (0.5 * sin(t * 9.0)), 0)


## Gato pan (como los gatos de verdad: panza al suelo, las cuatro patas metidas, la cola alrededor y la cabeza derecha):
## el cuerpo horizontal; los brazos van hacia adentro y los antebrazos se doblan en el codo, con las manos escondidas
## bajo el torso; los
## muslos hacia adelante bajo la panza, la pierna de abajo doblada hacia atrás en la rodilla y la planta en el tobillo;
## la cola rodea el costado. Respira despacio. Probado en herramientas/pose_ociosa_vista.py.
func _pan(r: Dictionary, t: float) -> void:
	var g := {}
	var th := 1.5 + 0.025 * sin(t * 1.7)
	_poner(r, g, "cuerpo", _e(th, 0, 0))
	_poner(r, g, "cabeza", _e(-th + 0.15, 0.06 * sin(t * 0.3), 0))
	for L in [1.0, -1.0]:
		var s := "_d" if L > 0.0 else "_i"
		_dirigir(r, g, "brazo" + s, Vector3(-1.0 * L, -0.15, -0.35))      # hacia adentro, bajo el torso
		_dirigir(r, g, "antebrazo" + s, Vector3(-0.35 * L, -0.05, -1.0))  # las manos escondidas bajo el pecho
		_dirigir(r, g, "pierna" + s, Vector3(0.0, -0.1, 1.0))
		_dirigir(r, g, "pie" + s, Vector3(0.0, -0.1, -1.0))
		_poner(r, g, "planta" + s, (g["pie" + s] as Quaternion).inverse())   # suela abajo y punta adelante
	_dirigir(r, g, "cola", Vector3(0.8, -0.55, 0.35 + 0.04 * sin(t * 0.9)), Vector3.UP)


## Perro echado: panza al suelo, los antebrazos estirados al frente y juntos bajo la pera, las patas de atrás dobladas
## bajo el cuerpo con la punta del pie hacia adelante y la cola atrás en el suelo. Primero con la cabeza en alto; a los
## pocos segundos recuesta la pera sobre las manos y se duerme.
func _acostado(r: Dictionary, t: float) -> void:
	var g := {}
	var th := 1.6 + 0.03 * sin(t * 1.9)              # el pecho un poco más abajo que la cadera
	var dormido := smoothstep(3.5, 5.5, t)
	_poner(r, g, "cuerpo", _e(th, 0, 0))
	# despierto mira al frente; dormido apoya la pera sobre las manos
	_poner(r, g, "cabeza", _e(-th - 0.1 + 0.3 * dormido, 0.08 * sin(t * 0.25) * (1.0 - dormido), 0))
	for L in [1.0, -1.0]:
		var s := "_d" if L > 0.0 else "_i"
		_dirigir(r, g, "brazo" + s, Vector3(-0.3 * L, -0.55, 0.8))
		_dirigir(r, g, "antebrazo" + s, Vector3(-0.2 * L, -0.02, 1.0))      # las manos juntas bajo la pera
		_dirigir(r, g, "pierna" + s, Vector3(0.12 * L, -0.12, 1.0))         # las de atrás dobladas bajo el cuerpo
		_dirigir(r, g, "pie" + s, Vector3(-0.12 * L, -0.08, -1.0))
		_poner(r, g, "planta" + s, (g["pie" + s] as Quaternion).inverse())   # suela abajo y punta adelante
	var meneo := maxf(0.0, sin(t * 0.4)) * sin(t * 7.0) * (1.0 - dormido)
	_dirigir(r, g, "cola", Vector3(0.3 + 0.3 * meneo, -0.5, -1.0), Vector3.UP)


## Gira la planta del pie (en el tobillo) para que la punta apunte a `dir` (espacio de la raíz) sin importar cómo
## quedaron el muslo y la pierna: así la punta nunca queda mirando hacia atrás. `pierna`: "pierna_d" o "pierna_i".
func _dedos(r: Dictionary, pierna: String, dir: Vector3) -> void:
	var s := pierna.substr(pierna.length() - 2)
	var gp: Quaternion = (r.get(pierna, Quaternion.IDENTITY) as Quaternion) * (r.get("pie" + s, Quaternion.IDENTITY) as Quaternion)
	r["planta" + s] = gp.inverse() * Quaternion(Vector3.BACK, dir.normalized())


## Pone la rotación local de una pieza y guarda su rotación respecto de la raíz en g (para las piezas hijas).
func _poner(r: Dictionary, g: Dictionary, parte: String, q: Quaternion) -> void:
	var padre: String = PADRE[parte]
	r[parte] = q
	g[parte] = (g.get(padre, Quaternion.IDENTITY) as Quaternion) * q if padre != "" else q


## Gira una pieza para que su eje de reposo (abajo: brazos y piernas; arriba: la cola) apunte a `dir` en el espacio
## de la raíz, sin importar cómo están girados sus padres.
func _dirigir(r: Dictionary, g: Dictionary, parte: String, dir: Vector3, eje := Vector3.DOWN) -> void:
	var padre: String = PADRE[parte]
	var gp: Quaternion = g.get(padre, Quaternion.IDENTITY) if padre != "" else Quaternion.IDENTITY
	_poner(r, g, parte, Quaternion(eje, (gp.inverse() * dir).normalized()))


## Ojos: cerrados al dormir y casi todo el rato mientras el gato se lame (cierra los ojos como los gatos de verdad);
## se aplastan en una línea sobre su centro.
func _cerrar_ojos(delta: float) -> void:
	if not is_instance_valid(_ojos):
		return
	var quiere := 0.0
	match _meta:
		"dormir":
			quiere = 1.0 if (gato or _t > 4.0) else 0.0      # el perro se queda mirando un rato y después duerme
		"lamer_pata", "lamer_pierna":
			quiere = 1.0 if fmod(_t, 2.4) < 2.0 else 0.0     # los abre un momento cada tanto
		"lavar_cara":
			quiere = 1.0 if fmod(_t, 1.6) < 1.1 else 0.0
	_cierre = move_toward(_cierre, quiere, delta * 8.0)
	var sy := lerpf(1.0, OJOS_CERRADOS, _cierre)
	var b := Basis.from_scale(Vector3(1.0, sy, 1.0))
	_ojos.transform = _ojos_base * Transform3D(b, _ojos_centro - b * _ojos_centro)
	# cerrados del todo: en vez del ojo aplastado (que parecía entreabierto) va el párpado con su rayita
	var cerrados := _cierre >= 0.85 and is_instance_valid(_parpados)
	_ojos.visible = not cerrados
	if is_instance_valid(_parpados):
		_parpados.visible = cerrados


## Párpados para los ojos cerrados: por cada ojo, una tapa del color del pelo de arriba del ojo y una rayita oscura
## en la parte de abajo, como un ojo cerrado. Se arman con los vértices de los ojos (Cara_ojos) y los de la cabeza.
func _armar_parpados() -> void:
	if not is_instance_valid(_ojos):
		return
	var cab: Node3D = _nodos["cabeza"]
	# los vértices de los ojos en el espacio de la cabeza, separados en izquierdo y derecho
	var puntos := []
	for mi in _ojos.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		var tr := _ojos_base * _relativo(m, _ojos)
		for si in m.mesh.get_surface_count():
			for v in (m.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				puntos.append(tr * v)
	if puntos.is_empty():
		return
	var cx := 0.0
	for p in puntos:
		cx += (p as Vector3).x
	cx /= puntos.size()
	_parpados = Node3D.new()
	_parpados.name = "Parpados"
	_parpados.visible = false
	cab.add_child(_parpados)
	for lado in [-1.0, 1.0]:
		var caja := AABB()
		var hay := false
		for p in puntos:
			if ((p as Vector3).x - cx) * lado <= 0.0:
				continue
			caja = AABB(p, Vector3.ZERO) if not hay else caja.expand(p)
			hay = true
		if not hay or caja.size.x < V * 0.5:
			continue
		var frente := caja.end.z
		var pelo := _color_pelo(Vector3(caja.get_center().x, caja.end.y + V * 0.5, frente))
		var tapa := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(caja.size.x, caja.size.y, V * 0.9)
		tapa.mesh = bm
		tapa.material_override = _mat_parpado(pelo)
		tapa.position = Vector3(caja.get_center().x, caja.get_center().y, frente - V * 0.45 + 0.002)
		_parpados.add_child(tapa)
		var raya := MeshInstance3D.new()
		var bm2 := BoxMesh.new()
		bm2.size = Vector3(caja.size.x, V, V * 0.9)
		raya.mesh = bm2
		raya.material_override = _mat_parpado(Color(0.12, 0.08, 0.08))
		raya.position = Vector3(caja.get_center().x, caja.position.y + V * 0.5, frente - V * 0.45 + 0.004)
		_parpados.add_child(raya)


func _mat_parpado(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 1.0
	return m


## Color del pelo de la cabeza más cerca de `donde` (espacio de la cabeza), mirando las caras que dan al frente.
func _color_pelo(donde: Vector3) -> Color:
	var mejor := Color(0.82, 0.76, 0.68)
	var dist := 1e9
	for mi in (_nodos["cabeza"] as Node3D).get_children():
		if not mi is MeshInstance3D or (mi as MeshInstance3D).mesh == null:
			continue
		var m := mi as MeshInstance3D
		for si in m.mesh.get_surface_count():
			var arr := m.mesh.surface_get_arrays(si)
			var cols = arr[Mesh.ARRAY_COLOR]
			var nors = arr[Mesh.ARRAY_NORMAL]
			if cols == null or (cols as PackedColorArray).is_empty():
				continue
			var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			for i in vs.size():
				if nors != null and (nors as PackedVector3Array).size() > i and (m.transform.basis * (nors as PackedVector3Array)[i]).z < 0.5:
					continue
				var d := (m.transform * vs[i]).distance_squared_to(donde)
				if d < dist:
					dist = d
					mejor = (cols as PackedColorArray)[i]
	return mejor


func _cuatro(r: Dictionary, t: float) -> void:
	r["cuerpo"] = _e(_a4, 0, 0)
	r["cabeza"] = _e(-_a4, 0.2 * sin(t * 0.6), 0)
	r["brazo_i"] = _e(-_a4, 0, 0)
	r["brazo_d"] = _e(-_a4, 0, 0)
	r["pierna_i"] = Quaternion.IDENTITY
	r["pierna_d"] = Quaternion.IDENTITY
	r["cola"] = _e(-0.6, (0.2 * sin(t * 1.2)) if gato else (0.55 * sin(t * 10.0)), 0)


func _sonidos(delta: float, nodo: Node3D) -> void:
	_t_son -= delta
	if _t_son > 0.0 or _mezcla < 0.6 or nodo == null or not nodo.is_inside_tree():
		return
	var donde := nodo.global_position + Vector3(0, 0.6, 0)
	match _meta:
		"lamer_pata", "lamer_pierna":
			SON.ef("gato_lamer", donde, -6.0, _rng.randf_range(0.9, 1.15))
			_t_son = _rng.randf_range(0.6, 0.9)
		"lavar_cara":
			SON.ef("gato_lamer", donde, -7.0, _rng.randf_range(0.95, 1.2))
			_t_son = 1.6
		"rascar_oreja":
			SON.ef("perro_rascar", donde, -5.0, _rng.randf_range(0.9, 1.1))
			_t_son = 1.0
		"sacudirse":
			SON.ef("perro_sacudir", donde, -4.0)
			_t_son = 99.0
		"olfatear":
			SON.ef("perro_olfatear", donde, -6.0, _rng.randf_range(0.95, 1.1))
			_t_son = _rng.randf_range(0.9, 1.4)
		"perseguir_cola", "acomodarse":
			SON.ef("paso_pasto", donde, -9.0, 1.3)
			_t_son = 0.18 if _meta == "perseguir_cola" else 0.3
		_:
			_t_son = 99.0
