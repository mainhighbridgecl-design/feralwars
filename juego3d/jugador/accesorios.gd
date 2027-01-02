extends RefCounted
## Cada accesorio se dibuja con una sola malla compartida. Los puntos de apoyo se
## calculan por personaje en reposo y siguen los huesos del modelo original.
const RANURAS := ["lentes", "boca", "talisman", "capa", "mochila", "guantes", "arma_izquierda", "anillo_1", "anillo_2"]
const ORO := "edac47"
const LUZ := "ffdf86"
const CUERO := "733d30"
const AZUL := "154055"
const JADE := "30c8aa"
const FUEGO := "ef6336"

static var _cache := {}
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _i := PackedInt32Array()


func _sumar(pieza: PrimitiveMesh, tinte: String, pos: Vector3, giro: Vector3) -> void:
	var a := pieza.get_mesh_arrays()
	var base := _v.size()
	var rot := Basis.from_euler(giro)
	var color := Color(tinte)
	for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
		_v.append(pos + rot * v)
		_c.append(color)
	for n: Vector3 in a[Mesh.ARRAY_NORMAL]:
		_n.append(rot * n)
	for indice in a[Mesh.ARRAY_INDEX]:
		_i.append(base + indice)


func _caja(color: String, pos: Vector3, tam: Vector3, giro := Vector3.ZERO) -> void:
	var m := BoxMesh.new()
	m.size = tam
	_sumar(m, color, pos, giro)


func _cil(color: String, pos: Vector3, alto: float, arriba: float, abajo: float, giro := Vector3.ZERO, lados := 8) -> void:
	var m := CylinderMesh.new()
	m.radial_segments = lados
	m.rings = 0
	m.height = alto
	m.top_radius = arriba
	m.bottom_radius = abajo
	_sumar(m, color, pos, giro)


func _aro(color: String, pos: Vector3, radio: float, grosor: float, giro := Vector3.ZERO) -> void:
	var m := TorusMesh.new()
	m.rings = 12
	m.ring_segments = 5
	m.inner_radius = radio - grosor
	m.outer_radius = radio + grosor
	_sumar(m, color, pos, giro)


func _componer(tipo: String) -> ArrayMesh:
	match tipo:
		"lentes":
			_caja(ORO, Vector3(0, 0.017, 0.008), Vector3(0.066, 0.016, 0.02))
			for l in [-1, 1]:
				var centro := Vector3(0.094 * l, 0, 0)
				var giro := Vector3(PI / 2, l * 0.28, 0)
				_aro(AZUL, centro, 0.078, 0.018, giro)
				_aro(LUZ, centro + Vector3(0, 0, 0.013), 0.077, 0.009, giro)
				_caja(CUERO, Vector3(l * 0.195, 0.004, -0.1), Vector3(0.032, 0.034, 0.18), Vector3(0, -l * 0.33, 0))
				_caja(JADE, Vector3(l * 0.168, 0, -0.009), Vector3.ONE * 0.029, Vector3(0, 0, PI / 4))
		"boca":
			_caja(LUZ, Vector3(0.113, -0.041, 0.058), Vector3(0.305, 0.009, 0.009), Vector3(0, -0.49, -0.32))
			for j in 6:
				var l := -1 if j % 2 else 1
				_cil("ffcb56" if l > 0 else "c7802d", Vector3(0.181 + 0.016 * j, -0.066 - 0.006 * j + l * 0.011, 0.1 + 0.008 * j),
						0.054, 0.002, 0.017, Vector3(0, -0.48, -1.9 + l * 0.55), 5)
			_cil("6d963f", Vector3(0.145, -0.086, 0.074), 0.118, 0.025, 0.001, Vector3(0, -0.5, 0.67), 5)
		"mochila":
			_caja(CUERO, Vector3.ZERO, Vector3(0.36, 0.35, 0.185))
			_caja("ae6236", Vector3(0, -0.03, -0.066), Vector3(0.33, 0.265, 0.117))
			_caja(AZUL, Vector3(0, 0.071, -0.111), Vector3(0.37, 0.13, 0.062))
			_cil("347c82", Vector3(0, 0.202, 0), 0.44, 0.069, 0.069, Vector3(0, 0, PI / 2))
			for l in [-1, 1]:
				_cil(CUERO, Vector3(l * 0.119, 0.202, 0), 0.035, 0.073, 0.073, Vector3(0, 0, PI / 2))
				_caja(CUERO, Vector3(l * 0.119, 0, -0.138), Vector3(0.035, 0.292, 0.018))
				_caja(ORO, Vector3(l * 0.119, -0.011, -0.15), Vector3(0.049, 0.044, 0.017))
			_caja(LUZ, Vector3(0, 0.062, -0.151), Vector3(0.056, 0.056, 0.018), Vector3(0, 0, PI / 4))
		"capa":
			for j in range(-3, 4):
				var h := 0.62 - 0.037 * absf(j)
				var z := -0.09 + 0.012 * absf(j)
				var giro := Vector3(0.29, -0.07 * j, 0.082 * j)
				_caja("a62339" if j % 2 else "741a38", Vector3(0.077 * j, -h * 0.46, z), Vector3(0.118, h, 0.037), giro)
				_caja(ORO, Vector3(0.077 * j, -h * 0.46, z) + Basis.from_euler(giro) * Vector3(0, -h * 0.433, 0), Vector3(0.119, 0.026, 0.042), giro)
			_caja("cf3841", Vector3(0, 0, 0.032), Vector3(0.549, 0.095, 0.15))
		"talisman":
			for l in [-1, 1]:
				_caja(ORO, Vector3(l * 0.078, 0.092, -0.055), Vector3(0.018, 0.27, 0.019), Vector3(-0.52, 0, -0.7 * l))
			_caja(ORO, Vector3.ZERO, Vector3(0.139, 0.139, 0.033), Vector3(0, 0, PI / 4))
			_cil(LUZ, Vector3(0, 0, 0.023), 0.029, 0.064, 0.075, Vector3(PI / 2, 0, 0))
			_cil(FUEGO, Vector3(0, 0, 0.051), 0.036, 0.018, 0.055, Vector3(PI / 2, 0, 0))
		"guantes":
			_cil(CUERO, Vector3(0, -0.003, 0), 0.14, 0.089, 0.108)
			_cil(AZUL, Vector3(0, 0.031, 0), 0.09, 0.104, 0.097)
			_cil(ORO, Vector3(0, 0.079, 0), 0.016, 0.107, 0.107)
			_cil(ORO, Vector3(0, -0.019, 0), 0.014, 0.103, 0.103)
		"arma_izquierda":
			_caja(AZUL, Vector3(-0.098, -0.026, 0), Vector3(0.061, 0.162, 0.072))
			_caja(ORO, Vector3(-0.108, -0.095, 0), Vector3(0.062, 0.031, 0.178))
			_cil("c0ebff", Vector3(-0.123, -0.236, 0), 0.292, 0.064, 0.002, Vector3(0, 0, -0.115), 4)
			_caja(JADE, Vector3(-0.133, -0.007, 0), Vector3(0.018, 0.048, 0.048), Vector3(PI / 4, 0, 0))
		"anillo_1", "anillo_2":
			_aro(LUZ, Vector3.ZERO, 0.039, 0.01)
			_cil(ORO, Vector3(0, 0, 0.039), 0.018, 0.031, 0.03, Vector3(PI / 2, 0, 0))
			_cil(FUEGO if tipo == "anillo_1" else JADE, Vector3(0, 0, 0.054), 0.024, 0.013, 0.027, Vector3(PI / 2, 0, 0))
	var datos := []
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX] = _v
	datos[Mesh.ARRAY_NORMAL] = _n
	datos[Mesh.ARRAY_COLOR] = _c
	datos[Mesh.ARRAY_INDEX] = _i
	var malla := ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, datos)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 0.58
	malla.surface_set_material(0, mat)
	return malla


static func _pieza(padre: Node3D, tipo: String, punto: Vector3, escala: float, giro := Basis.IDENTITY) -> void:
	if not _cache.has(tipo):
		_cache[tipo] = new()._componer(tipo)
	var m := MeshInstance3D.new()
	m.mesh = _cache[tipo]
	m.name = "Viaje_" + tipo
	m.transform = Transform3D(giro.scaled(Vector3.ONE * escala), punto)
	padre.add_child(m, true)


static func _apoyo(esq: Skeleton3D, nombre: String) -> BoneAttachment3D:
	var ancla := BoneAttachment3D.new()
	ancla.name = "Equipo_" + nombre
	esq.add_child(ancla)
	ancla.bone_idx = esq.find_bone(nombre)
	return ancla


static func _reposo(esq: Skeleton3D, nombre: String) -> Vector3:
	var indice := esq.find_bone(nombre)
	return esq.get_bone_global_rest(indice).origin if indice >= 0 else Vector3.ZERO


static func _tipo_anillo(eq: Dictionary, slot: String) -> String:
	return eq[slot] if eq[slot] in ["anillo_1", "anillo_2"] else slot


## mano_izq: en qué hueso va el arma de la mano izquierda ("ManoI" es la que lleva el arma principal en los que tienen esqueleto; "" = no se dibuja, ya tiene las dos ocupadas).
static func vestir(esq: Skeleton3D, eq: Dictionary, palmas: Dictionary, raza: String, mano_izq := "I") -> void:
	if not RANURAS.any(func(s): return eq.has(s)):
		return
	var cabeza := _reposo(esq, "Cabeza")
	var escala := cabeza.y / 1.20
	var ancho := clampf(_reposo(esq, "BrazoD").x / 0.269, 0.8, 1.32)
	if eq.has("lentes") or eq.has("boca"):
		var cara := _apoyo(esq, "Cabeza")
		var nariz := _reposo(esq, "Nariz")
		if eq.has("lentes"):
			var ojo := _reposo(esq, "PupilaD")
			var talla := clampf(absf(ojo.x) / 0.093, 0.83, 1.12)
			_pieza(cara, "lentes", Vector3(0, ojo.y, maxf(ojo.z + 0.076, nariz.z - 0.074)) - cabeza, talla)
		if eq.has("boca"):
			var comisura := _reposo(esq, "ComisuraD")
			var punto := Vector3(0.056, comisura.y, maxf(nariz.z - 0.018, comisura.z))
			_pieza(cara, "boca", punto - cabeza, escala)
	if eq.has("talisman") or eq.has("mochila") or eq.has("capa"):
		var pecho := _apoyo(esq, "Pecho")
		var melena := raza.begins_with("gato_maine") or raza.begins_with("perro_mastin")
		if eq.has("talisman"):
			_pieza(pecho, "talisman", Vector3(0, -0.04, 0.326 if melena else 0.253) * ancho, ancho)
		if eq.has("capa"):
			_pieza(pecho, "capa", Vector3(0, 0.088, -0.202 * ancho), ancho)
		if eq.has("mochila"):
			var fondo := -0.342 if eq.has("capa") else -0.258
			_pieza(pecho, "mochila", Vector3(0, -0.056, fondo) * ancho, ancho)
	for lado in ["D", "I"]:
		var slot := "anillo_1" if lado == "D" else "anillo_2"
		var daga: bool = lado == mano_izq and eq.has("arma_izquierda")
		if not daga and not eq.has("guantes") and not eq.has(slot):
			continue
		var mano := _apoyo(esq, "Mano" + lado)
		var a: Array = palmas[lado]
		var palma := Vector3(a[0], a[1], a[2])
		var giro := Basis(Quaternion(Vector3.DOWN, palma.normalized()))
		var talla := clampf(palma.length() / 0.097, 0.82, 1.16)
		if eq.has("guantes"):
			_pieza(mano, "guantes", Vector3.ZERO, talla, giro)
		if daga:
			_pieza(mano, "arma_izquierda", Vector3.ZERO, talla, giro)
		if eq.has(slot):
			var dedo := Vector3(0.038 if lado == "D" else -0.038, -0.026, 0.061)
			_pieza(mano, _tipo_anillo(eq, slot), palma + giro * dedo * talla, talla, giro)


## Las razas sin esqueleto usan cuadros independientes de 24 vóxeles por unidad.
## Tomamos el centro de los ojos y del hocico de su variante de cara.
static func _centro(cuadro: Node3D, parte: String, defecto: Vector3) -> Vector3:
	var cara := cuadro.get_node_or_null("Cara_" + parte)
	if cara != null:
		for mi: MeshInstance3D in cara.find_children("*", "MeshInstance3D", true, false):
			var caja: AABB = cara.transform * mi.transform * mi.get_aabb()
			var punto := caja.get_center()
			punto.z = caja.end.z
			return punto
	return defecto


static func vestir_cuadro(cuadro: Node3D, eq: Dictionary, raza: String, oficio: String, pose: String, modo: String) -> void:
	if not RANURAS.any(func(s): return eq.has(s)):
		return
	var grupo := Node3D.new()
	grupo.name = "Accesorios"
	cuadro.add_child(grupo)
	if eq.has("lentes"):
		var ojos := _centro(cuadro, "ojos", Vector3(0, 1.33, 0.27))
		_pieza(grupo, "lentes", ojos + Vector3(0, 0, 0.039), 1.28)
	if eq.has("boca"):
		var boca := _centro(cuadro, "boca", Vector3(0, 1.08, 0.35))
		_pieza(grupo, "boca", boca + Vector3(0.045, 0, 0), 1.0)
	if eq.has("talisman"):
		_pieza(grupo, "talisman", Vector3(0, 0.829, 0.245), 1.0)
	if eq.has("capa"):
		_pieza(grupo, "capa", Vector3(0, 0.97, -0.175), 1.0)
	if eq.has("mochila"):
		_pieza(grupo, "mochila", Vector3(0, 0.786, -0.325 if eq.has("capa") else -0.247), 1.0)
	for lado in [-1, 1]:
		var slot := "anillo_1" if lado == 1 else "anillo_2"
		var mano := _mano_voxel(raza, oficio, pose, lado, modo)
		var giro := mano.basis
		var centro := mano.origin
		if eq.has("guantes"):
			_pieza(grupo, "guantes", centro + giro * Vector3(0, 0.056, 0), 1.24, giro)
		if lado == -1 and eq.has("arma_izquierda"):
			_pieza(grupo, "arma_izquierda", centro + giro * Vector3(0, 0.063, 0), 1.15, giro)
		if eq.has(slot):
			_pieza(grupo, _tipo_anillo(eq, slot), centro + giro * Vector3(0.031 * lado, -0.027, 0.102), 1.0, giro)


## Mismos ángulos, alcance y empuñaduras que los cuadros de herramientas/personajes_v2.py.
## Cada par indica el giro de los brazos derecho e izquierdo respecto al hombro.
const GOLPES := {
	"perro_rottweiler": [Vector2(60, -150), Vector2(-150, 60)],
	"gato_siames": [Vector2(92, -25), Vector2(-25, 92)],
	"gato_gato_negro": [Vector2(90, -35), Vector2(-35, 90)],
	"perro_pastor_aleman": [Vector2(5, 40), Vector2(85, 25)],
	"perro_mastin_tibetano": [Vector2(-140, 35), Vector2(55, 25)],
	"perro_husky_siberiano": [Vector2(-150, 0), Vector2(65, 0)]
}
const DOBLES := ["perro_rottweiler", "gato_gato_negro", "gato_siames"]


static func _mano_voxel(raza: String, oficio: String, pose: String, lado: int, modo: String) -> Transform3D:
	var x := 11.0 if raza == "perro_mastin_tibetano" else (10.5 if raza == "perro_rottweiler" else 10.0)
	var hombro := Vector3(lado * x, 21.5, 0)
	var sube := 3.0 if raza.begins_with("gato") else 0.0
	var mano := Vector3(hombro.x, 9 + sube, 0)
	var fase := 1 if pose.ends_with("2") else 0
	var giro := Basis.IDENTITY
	if pose.begins_with("zarpazo") or pose.begins_with("lanza") or (pose.begins_with("ataque") and modo == ""):
		var angulos: Vector2 = GOLPES.get(oficio, [Vector2(-120, 0), Vector2(75, 0)])[fase]
		if pose.begins_with("zarpazo"):
			angulos = [Vector2(75, -150), Vector2(-150, 75)][fase] if oficio in DOBLES else [Vector2(-150, 20), Vector2(75, -20)][fase]
		elif pose.begins_with("lanza"):
			angulos = Vector2(0, 95 if fase else -60)
		giro = Basis(Vector3.RIGHT, -deg_to_rad(angulos.x if lado > 0 else angulos.y))
		mano = hombro + giro * (mano - hombro)
	elif modo != "":
		var f := fase + 2 if pose.begins_with("ataque") else (1 if pose.begins_with("camina") else 0)
		var meta := _agarre(oficio, modo, f, lado)
		meta += Vector3(0, sube, -5.5)
		giro = Basis(Quaternion(Vector3.DOWN, (meta - hombro).normalized()))
		mano = hombro + giro * (mano - hombro)
	elif pose.begins_with("camina"):
		mano.z = lado if fase == 0 else -lado
	return Transform3D(giro, mano / 24.0)


static func _agarre(oficio: String, modo: String, f: int, lado: int) -> Vector3:
	if oficio == "gato_mau_egipcio":
		var tensa: float = [2, 2, 7, 0][f]
		return Vector3(-1, 13 if f < 2 else 19, (14 if f == 3 else 13) - lado * (4 + tensa) * 0.5)
	if oficio == "perro_beagle":
		if modo == "_dos_pistolas":
			return Vector3(lado * 4, [11, 11, 17, 18][f], [13, 13, 14, 13][f])
		var rifle := modo == "_dos_rifle"
		var centro := Vector3(0 if f < 2 else 1, [11, 11, 19, 20][f], [14, 14, 13, 12][f])
		if rifle and f >= 2:
			centro.z -= 1
		var elevacion: float = ([-0.3, -0.3, 0, 0.22] if rifle else [-0.25, -0.25, 0, 0.2])[f]
		return centro + Vector3(lado * 2.5, 0, 0) + Vector3(0, -lado, -lado * 5).rotated(Vector3.RIGHT, -atan(elevacion))
	var centro := Vector3(2.5 * lado, [12, 12, 29, 13][f], [14, 14, 7, 16][f])
	var hoja: Vector3 = [Vector3(0, 1, 0.3), Vector3(0, 1, 0.38), Vector3(0, 0.55, -0.85), Vector3(0, -0.3, 1)][f]
	return centro + hoja.normalized() * 1.5 * lado
