extends Node3D
## Montura bajo el modelo de un personaje (jugador local, otros jugadores): sus 3 cuadros de vóxeles
## (arte3d/monturas/<id>/{quieto,camina1,camina2}.glb, herramientas/monturas.py) y su animación al trotar.
## El origen del modelo es el centro de la silla, a la altura del suelo: el jinete se sube SILLA bloques.
## Las reglas de montar y desmontar están en jugador3d.gd (montar / desmontar).

const CUADROS := ["quieto", "camina1", "camina2", "vuela1", "vuela2"]   # vuela1/2 solo en las que vuelan
const TIEMPO_PASO := 0.12          # trota más rápido de lo que camina el personaje (0,16 s)
const TIEMPO_ALETEO := 0.22        # en el aire: alas arriba / abajo

## Las monturas son las mismas para todas las razas y los dos bandos: juego/datos/forja.json "monturas"
## (herramientas/forja.py): id, nombre, nivel para montarla, velocidad (multiplica la del personaje),
## silla (bloques que sube el jinete), receta (materiales de montura que sueltan los jefes) y texto.
static var _datos := {}

var id := ""
var _cuadros: Array[Node3D] = []
var _t := 0.0
var _paso := 0


static func datos(m: String) -> Dictionary:
	if _datos.is_empty():
		for d in Progresion.forja().get("monturas", []):
			_datos[str(d["id"])] = d
	return _datos.get(m, {})


## Todas, en el orden de forja.json (de la primera a la más rápida).
static func todas() -> Array:
	return Progresion.forja().get("monturas", [])


static func existe(m: String) -> bool:
	return not datos(m).is_empty()


static func nombre(m: String) -> String:
	return str(datos(m).get("nombre", m))


static func velocidad(m: String) -> float:
	return float(datos(m).get("velocidad", 1.0))


static func silla(m: String) -> float:
	return float(datos(m).get("silla", 0.0))


## Las que vuelan (forja.json "vuela"): el salto despega y se sube manteniéndolo (jugador3d.gd, vuelo).
static func vuela(m: String) -> bool:
	return bool(datos(m).get("vuela", false))


## Las especiales (regalos) usan el modelo de otra montura (forja.json "modelo").
static func modelo(m: String) -> String:
	return str(datos(m).get("modelo", m))


static func nivel(m: String) -> int:
	return int(datos(m).get("nivel", 1))


## Carga los cuadros de la montura `m` como hijos de este nodo. `material`: el compartido de los otros jugadores.
func cargar(m: String, material: ShaderMaterial = null) -> void:
	id = m
	for c in _cuadros:
		c.queue_free()
	_cuadros.clear()
	if material == null:
		material = ShaderMaterial.new()
		material.shader = load("res://juego3d/materiales/voxel.gdshader")
	for cuadro in CUADROS:
		var ruta := "res://arte3d/monturas/%s/%s.glb" % [modelo(m), cuadro]
		if not ResourceLoader.exists(ruta):
			if cuadro.begins_with("vuela"):
				break                                    # no vuela: solo quieto, camina1, camina2
			continue
		var n: Node3D = (load(ruta) as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = material
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		n.visible = cuadro == "quieto"
		add_child(n)
		_cuadros.append(n)


## Alterna camina1 / camina2 mientras `anda`; quieta si no. Devuelve si dio un paso (para el sonido).
## `en_vuelo`: aletea (vuela1 / vuela2) ande o no; sin pasos.
func animar(anda: bool, delta: float, en_vuelo := false) -> bool:
	var paso_dado := false
	if en_vuelo and _cuadros.size() >= 5:
		_t += delta
		if _t >= TIEMPO_ALETEO:
			_t = 0.0
			_paso = 1 - _paso
		for i in _cuadros.size():
			_cuadros[i].visible = i == 3 + _paso
		return false
	if anda:
		_t += delta
		if _t >= TIEMPO_PASO:
			_t = 0.0
			_paso = 1 - _paso
			paso_dado = _paso == 0
	else:
		_t = 0.0
		_paso = 0
	var activo := 0 if not anda else (1 if _paso == 0 else 2)
	for i in _cuadros.size():
		_cuadros[i].visible = i == activo
	return paso_dado


## Calidad visual (CalidadAuto): sombras solo en 0 y 1, como el personaje.
func poner_calidad_visual(nivel: int) -> void:
	for raiz in _cuadros:
		for mi in raiz.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nivel < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var mat := (mi as MeshInstance3D).material_override as ShaderMaterial
			if mat != null:
				mat.set_shader_parameter("calidad", nivel)
