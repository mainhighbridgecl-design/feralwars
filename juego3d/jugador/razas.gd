extends RefCounted
## Razas jugables por bando. La clave es la carpeta de arte3d/personajes. Cada una puede elegir entre 3 clases (progresion/clases.gd): donde estas
## funciones piden `clase`, es la que eligió ("mago") y "" es la de siempre de su raza, la que está acá en DATOS.

const Clases := preload("res://juego3d/progresion/clases.gd")

const BANDOS := {
	"gatos": ["gato_maine_coon", "gato_esfinge", "gato_mau_egipcio", "gato_angora", "gato_gato_negro", "gato_siames", "gato_gato_rubio"],
	"perros": ["perro_mastin_tibetano", "perro_golden_retriever", "perro_labrador", "perro_beagle", "perro_rottweiler", "perro_pastor_aleman", "perro_husky_siberiano"],
}

const DATOS := {
	"gato_maine_coon": ["Maine Coon", "Guerrero"],
	"gato_esfinge": ["Esfinge", "Mago"],
	"gato_mau_egipcio": ["Mau egipcio", "Arquero"],
	"gato_angora": ["Angora", "Clérigo"],
	"gato_gato_negro": ["Bombay", "Ladrón"],
	"gato_siames": ["Siamés", "Monje"],
	"gato_gato_rubio": ["Bobtail japonés", "Samurái"],
	"perro_mastin_tibetano": ["Mastín tibetano", "Paladín"],
	"perro_golden_retriever": ["Golden retriever", "Chamán sanador"],
	"perro_labrador": ["Labrador", "Brujo"],
	"perro_beagle": ["Beagle", "Rastreador"],
	"perro_rottweiler": ["Rottweiler", "Berserker"],
	"perro_pastor_aleman": ["Pastor alemán", "Guardián"],
	"perro_husky_siberiano": ["Husky siberiano", "Ninja"],
}


## Sexo del personaje (dic 2026): cada raza tiene macho y hembra. La raza (clase, habilidades, equipo) es la misma;
## solo cambia el modelo. El macho es la carpeta de siempre; la hembra, <raza>_hembra (herramientas/sexos.py).
const SEXOS := ["macho", "hembra"]
const SEXO_NOMBRE := {"macho": "Macho", "hembra": "Hembra"}


## "macho" o "hembra"; cualquier otro valor (personajes de antes, sin sexo) es macho.
static func sexo_valido(sexo) -> String:
	return "hembra" if str(sexo) == "hembra" else "macho"


## Cara (dic 2026): los ojos y la boca se eligen al crear el personaje. Son piezas aparte que van sobre el cuerpo
## (arte3d/caras/<carpeta>/, herramientas/caras.py); el cuerpo ya no trae esa parte de la cara. 0 = la cara de siempre.
## El servidor guarda el número: las opciones nuevas van al final de la lista (el mismo orden que personajes_v2.OJOS / BOCAS).
const OJOS := ["Clásicos", "Grandes", "Afilados", "Dormilones", "Fieros", "Felices"]
const BOCAS := ["Normal", "Sonrisa", "Colmillos", "Lengua afuera", "Seria", "Abierta"]


static func _opcion(n, cuantas: int) -> int:
	var i := int(n) if typeof(n) in [TYPE_INT, TYPE_FLOAT] else 0
	return i if i >= 0 and i < cuantas else 0


## Cómo es cada uno, a partir de cualquier diccionario (personaje, estado del servidor): {"ojos": n, "boca": n, "tonos": [n, n, ...]}. Sin datos, todo en 0.
static func cara_de(d) -> Dictionary:
	if not d is Dictionary:
		d = {}
	return {"ojos": _opcion(d.get("ojos", 0), OJOS.size()), "boca": _opcion(d.get("boca", 0), BOCAS.size()), "tonos": tonos_de(d.get("tonos"))}


## Lo que eligió al personalizarlo (dic 2026), un número por rasgo en el orden de Vivo.RASGOS: [pelaje, color de las rayas, modelo de las rayas, ojos, pecho y patas,
## nariz, marcas, melena, modelo de los ojos]. Solo cambia cómo se ve, y solo en las razas que ya tienen su modelo con esqueleto (Vivo.tonos). El servidor los guarda como números de 0 a
## TONOS_MAX, hasta 16 rasgos: los rasgos nuevos van al final de RASGOS y las opciones nuevas, al final de cada lista. Al que le falten (creado antes), son 0.
const TONOS_MAX := 63


static func tonos_de(t) -> Array:
	var out := []
	for i in Vivo.RASGOS.size():
		out.append(_opcion(t[i] if t is Array and i < t.size() else 0, TONOS_MAX + 1))
	return out


static var _indice := {}


## ¿Sale con su modelo con esqueleto? Con una clase que en ese modelo todavía no tiene su ropa, su arma ni sus gestos, no: sigue con sus cuadros de vóxeles, que sí
## los tienen. Los tiene si esa mezcla no está en arte3d/clases/indice.json (el Maine Coon), si trae archivo propio y ya está prendida (Vivo.viste: el Mastín tibetano)
## o si su raza trae las suyas (Vivo.PROPIO, «clases»: el Golden Retriever). Las mezclas del Golden siguen en el índice: de ahí se viste la hembra, que todavía es de vóxeles.
static func es_vivo(raza: String, sexo := "macho", clase := "") -> bool:
	return Vivo.tiene(raza, sexo) and (not Vivo.de_su_clase(Vivo.cual(raza, sexo), clase).is_empty() or _carpeta_clase(raza, sexo, clase) == "")


## La carpeta de esa raza con una clase que no es la de siempre: "gato_siames__clerigo" ("" si es la de siempre, o si lleva esqueleto: al Maine Coon
## lo viste personaje_vivo.gd).
static func _carpeta_clase(raza: String, sexo: String, clase: String) -> String:
	return "" if clase == "" or Vivo.viste(raza, sexo, clase) else _mezcla(raza, sexo, clase)


## Los cuadros de vóxeles de esa raza con esa clase, si los hay, aunque también tenga su modelo con esqueleto (la ropa del macho la usa la hembra).
static func _mezcla(raza: String, sexo: String, clase: String) -> String:
	if clase == "" or clase == Clases.de_siempre(raza):
		return ""
	if _indice.is_empty():
		_indice = JSON.parse_string(FileAccess.get_file_as_string("res://arte3d/clases/indice.json"))
	var c := carpeta(raza + "__" + clase, sexo)
	return c if _indice.has(c) else ""


## Dónde dice el índice que está ese modelo ("" = esa mezcla no lo lleva).
static func _del_indice(c: String, archivo: String) -> String:
	var donde = _indice[c]["archivos"][archivo]
	if donde is bool:
		return ""
	return "res://arte3d/%s.glb" % (donde if donde != "" else "clases/%s/%s" % [c, archivo])


## Dónde está un modelo por piezas ("cuerpo_quieto", "casco_normal", "armadura_epico_ataque1"...) de esa raza, sexo y clase.
## El cuerpo es de la raza y la ropa y el arma son de la clase; lo que hubo que hacer aparte para la mezcla lo dice arte3d/clases/indice.json
## (herramientas/clases_modelos.py). La hembra tiene su cuerpo, su casco y su arma (la mano lleva su pelaje); el resto es la ropa del macho.
static func ruta_modelo(raza: String, sexo: String, clase: String, archivo: String) -> String:
	var suyo := archivo.begins_with("cuerpo_") or archivo.begins_with("casco_") or archivo.begins_with("arma_")
	var s := sexo if suyo else "macho"
	var c := _mezcla(raza, s, clase)
	if c != "" and _indice[c]["archivos"].has(archivo):
		return _del_indice(c, archivo)
	if archivo.begins_with("cuerpo_"):
		return "res://arte3d/personajes/%s/%s.glb" % [carpeta(raza, s), archivo]
	return "res://arte3d/equipo/%s/%s.glb" % [carpeta(Clases.oficio(raza, clase) if c != "" else raza, s), archivo]


## El mismo modelo partido en piezas para la pose de descanso (herramientas/exportar_ocio.py), "" si no tiene.
static func _archivo_ocio(archivo: String) -> String:
	if archivo.begins_with("arma_"):
		return ""
	if archivo.begins_with("casco_"):
		return archivo + "_ocio"
	var i := archivo.find("_quieto")
	return archivo.left(i) + "_ocio" if i > 0 else ""


static var _con_casco = null


## Con el casco puesto algunas partes van con la opción 0 porque el casco las tapa (la máscara del ninja tapa la boca).
static func _cara_con_casco(c: String, cara: Dictionary, c_clase := "") -> Dictionary:
	if _con_casco == null:
		_con_casco = {}
		var f := FileAccess.open("res://arte3d/caras/con_casco.json", FileAccess.READ)
		if f != null:
			var j = JSON.parse_string(f.get_as_text())
			if j is Dictionary:
				_con_casco = j
	var out := cara.duplicate()
	var tapa = _con_casco.get(c, {}) if c_clase == "" else _indice[c_clase].get("con_casco", {})
	if tapa is Dictionary:
		for parte in tapa:
			out[parte] = int(tapa[parte])
	return out


## Pone los ojos y la boca elegidos sobre un cuadro. vestida: el modelo con ropa (<cuadro>.glb) lleva sus propias piezas.
static func _poner_cara(cuadro: Node3D, c: String, cara: Dictionary, material: ShaderMaterial, vestida: bool, c_clase := "") -> void:
	for parte in ["ojos", "boca"]:
		var archivo := "%s%s_%d" % ["vestida_" if vestida else "", parte, int(cara.get(parte, 0))]
		var ruta := "res://arte3d/caras/%s/%s.glb" % [c, archivo]
		if vestida and c_clase != "" and _indice[c_clase]["archivos"].has(archivo):
			ruta = _del_indice(c_clase, archivo)
		if ruta == "" or not ResourceLoader.exists(ruta):
			continue                                 # esa parte no cambia en esta raza (la máscara del ninja tapa la boca)
		var n: Node3D = (load(ruta) as PackedScene).instantiate()
		n.name = "Cara_" + parte
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = material
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		cuadro.add_child(n)


## Carpeta del modelo y del retrato: arte3d/personajes/<carpeta>, arte/personajes/<carpeta>.
static func carpeta(raza: String, sexo := "macho") -> String:
	return raza + "_hembra" if sexo_valido(sexo) == "hembra" else raza


static func nombre(raza: String) -> String:
	return DATOS.get(raza, [raza, ""])[0]


## El nombre de su clase: la que eligió o, sin ninguna, la de siempre de su raza.
static func clase(raza: String, id := "") -> String:
	return DATOS.get(raza, ["", ""])[1] if id == "" else str(Clases.como(raza, id)["nombre"])


static func retrato(raza: String, sexo := "macho", clase := "") -> Texture2D:
	var c := carpeta(raza, sexo)
	var con_clase := _carpeta_clase(raza, sexo, clase)
	if con_clase != "" and not es_vivo(raza, sexo, clase):
		return load("res://arte/personajes/%s/%s_frente_izq_quieto.png" % [con_clase, con_clase])
	if Vivo.tiene(raza, sexo):
		return load(Vivo.CARPETA % c + ("retrato_%s.png" % clase if Vivo.con_retrato(c, clase) else "retrato.png"))
	return load("res://arte/personajes/%s/%s_frente_izq_quieto.png" % [c, c])


## Cuadros de cada personaje, en este orden (índice en la lista de modelos): ataque1 = preparación, ataque2 = golpe.
const CUADROS := ["quieto", "camina1", "camina2", "ataque1", "ataque2"]
# Armas a dos manos (herramientas/personajes_v2.py ARMAS_DOS_MANOS): con el arma puesta, el cuerpo y la ropa van con
# los brazos al medio tomándola (cuerpo_<cuadro>_dos.glb, <slot>_<rareza>_<cuadro>_dos.glb).
const DOS_MANOS := ["gato_maine_coon", "gato_gato_rubio", "gato_mau_egipcio", "perro_beagle"]
## Arma que cambia de forma según la rama de la última habilidad (personajes_v2.MODOS_ARMA): sus formas aparte de la
## de siempre. Modelos: cuerpo_<cuadro>_dos_<forma>.glb, <slot>_<rareza>_<cuadro>_dos_<forma>.glb, arma_<rareza>_<cuadro>_<forma>.glb.
const MODOS_ARMA := {"perro_beagle": ["pistolas", "rifle"]}
const CUADRO_ATAQUE1 := 3
const CUADRO_ATAQUE2 := 4
## Ninja (Husky): de lejos lanza el shuriken con su propio par de cuadros (solo se mueve ese brazo); de cerca usa
## ataque1 / ataque2 (solo el brazo del ninjatō). Van detrás de CUADROS, y solo si la raza los tiene
## (herramientas/personajes_v2.py: POSES_LANZA). Las demás razas siguen con 5 cuadros.
const CUADROS_LANZA := ["lanza1", "lanza2"]
const CUADRO_LANZA1 := 5
const CUADRO_LANZA2 := 6


## ¿Esta carpeta trae los cuadros del lanzamiento (lanza1 / lanza2)?
static func tiene_lanza(c: String) -> bool:
	return ResourceLoader.exists("res://arte3d/personajes/%s/lanza1.glb" % c)


## El cuadro de ataque que se ve: si lanza (shuriken del ninja) y los modelos traen esos cuadros, el del lanzamiento.
static func cuadro_ataque(cuadro: int, lanza: bool, modelos: int) -> int:
	if lanza and modelos > CUADRO_LANZA2 and (cuadro == CUADRO_ATAQUE1 or cuadro == CUADRO_ATAQUE2):
		return cuadro + (CUADRO_LANZA1 - CUADRO_ATAQUE1)
	return cuadro


## Las razas que ya tienen su modelo con esqueleto (personaje_vivo.gd) salen con ese; estas funciones devuelven igual los cinco cuadros, vacíos.
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const ROPA_DE_FOTO := {"casco": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior", "arma": "superior"}

static var _compartido: ShaderMaterial = null


## Un solo material para todos los otros jugadores y bots (menos cambios de material al dibujar).
static func material_compartido() -> ShaderMaterial:
	if _compartido == null:
		_compartido = ShaderMaterial.new()
		_compartido.shader = load("res://juego3d/materiales/voxel.gdshader")
	return _compartido


## El personaje quieto y vestido con los colores de su clase, con la cara que eligió: para elegir clase y para la lista de personajes. Uno solo: no se anima.
static func modelo_vestido(raza: String, sexo := "macho", cara := {}, clase := "") -> Node3D:
	var c_clase := _carpeta_clase(raza, sexo, clase)
	var c := carpeta(raza, sexo)
	var n: Node3D = (load("res://arte3d/%s/quieto.glb" % ("personajes/" + c if c_clase == "" else "clases/" + c_clase)) as PackedScene).instantiate()
	var material := ShaderMaterial.new()
	material.shader = load("res://juego3d/materiales/voxel.gdshader")
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = material
	_poner_cara(n, c, cara_de(cara), material, true, c_clase)
	return n


## Los modelos de vóxeles (CUADROS) de una raza, como hijos de `padre`. cara: {"ojos": n, "boca": n} (cara_de).
static func cargar_modelos(raza: String, padre: Node3D, sexo := "macho", cara := {}, clase := "") -> Array[Node3D]:
	if _carpeta_clase(raza, sexo, clase) != "":
		return cargar_modelos_equipo(raza, padre, ROPA_DE_FOTO, null, sexo, cara, "", clase)
	var c := carpeta(raza, sexo)
	cara = cara_de(cara)
	if Vivo.tiene(raza, sexo):
		return Vivo.montar(raza, padre, ROPA_DE_FOTO, cara, sexo, clase)
	var material := ShaderMaterial.new()
	material.shader = load("res://juego3d/materiales/voxel.gdshader")
	var lista: Array[Node3D] = []
	for cuadro in CUADROS + (CUADROS_LANZA if tiene_lanza(c) else []):
		var n: Node3D = (load("res://arte3d/personajes/%s/%s.glb" % [c, cuadro]) as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = material
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON   # sombra del personaje
		_poner_cara(n, c, cara, material, true)
		n.visible = cuadro == "quieto"
		padre.add_child(n)
		lista.append(n)
	return lista


## Igual que cargar_modelos, pero con el cuerpo desnudo (sin ropa ni arma) y las piezas de equipo encima ({slot: rareza}).
## Sin arma equipada no lleva arma: se ve solo lo que el jugador tiene puesto. Piezas: arte3d/equipo/<raza>/ (herramientas/exportar_equipo.py).
## `material`: si se da, todas las mallas usan ese (los otros jugadores y bots comparten material_compartido()).
## Hembra: su cuerpo, su casco y su arma (la mano lleva su pelaje) van en <raza>_hembra; armadura, pantalones y zapatos son los del macho (ruta_modelo).
## modo: la forma del arma que cambia de forma (Beagle: "" escopeta, "pistolas", "rifle"; jugador3d.modo_arma).
## cara.probando: deja a mano todos los rasgos que cambian la forma, para cambiárselos sin armarlo de nuevo (Vivo.pintar; solo la pantalla de personalizar).
static func cargar_modelos_equipo(raza: String, padre: Node3D, equipo: Dictionary, material: ShaderMaterial = null, sexo := "macho", cara := {}, modo := "", clase := "") -> Array[Node3D]:
	var c := carpeta(raza, sexo)
	var c_clase := _carpeta_clase(raza, sexo, clase)
	var oficio := raza if c_clase == "" else Clases.oficio(raza, clase)      # de quién son las poses del arma
	var probando: bool = cara.get("probando", false)
	cara = cara_de(cara)
	if es_vivo(raza, sexo, clase):
		if probando:
			cara["probando"] = true
		return Vivo.montar(raza, padre, equipo, cara, sexo, clase, modo)
	if equipo.has("casco"):
		cara = _cara_con_casco(c, cara, c_clase)
	if material == null:
		material = ShaderMaterial.new()
		material.shader = load("res://juego3d/materiales/voxel.gdshader")
	var material_arma := ShaderMaterial.new()       # el filo brilla, como en el arte conceptual
	material_arma.shader = load("res://juego3d/materiales/voxel.gdshader")
	material_arma.set_shader_parameter("brillo_extra", 0.6)
	var eq := equipo.duplicate()          # sin nada equipado: el animal desnudo y sin arma (así parte el jugador)
	var lista: Array[Node3D] = []
	var sin_arma := not eq.has("arma")
	var materiales := {}
	for slot in eq:
		var base := material_arma if slot == "arma" else material
		var estilo := base.duplicate() as ShaderMaterial
		var brillo := {"normal": 0.0, "superior": 0.15, "epico": 0.33, "legendario": 0.56}
		var tono := {"superior": Color("63baff"), "epico": Color("c287ff"), "legendario": Color("ffbb43")}
		estilo.set_shader_parameter("aura", brillo.get(eq[slot], 0.0))
		estilo.set_shader_parameter("tinte_aura", tono.get(eq[slot], Color.WHITE))
		materiales[slot] = estilo
	# sin arma no hay shuriken: los cuadros del lanzamiento no van (ataca con el zarpazo)
	for cuadro in CUADROS + (CUADROS_LANZA if tiene_lanza(oficio) and not sin_arma else []):
		var raiz := Node3D.new()
		var tag: String = cuadro
		if sin_arma and cuadro.begins_with("ataque"):
			tag = "zarpazo" + cuadro.substr(6)       # sin arma: la pose del zarpazo con las garras afuera
		# con un arma de dos manos puesta, los brazos van al medio (salvo el zarpazo, que es sin arma)
		var dos := "_dos" if (not sin_arma and oficio in DOS_MANOS and not tag.begins_with("zarpazo")) else ""
		var forma := ("_" + modo) if (dos != "" and modo != "" and oficio in MODOS_ARMA) else ""
		dos += forma
		var archivos := ["cuerpo_%s%s" % [tag, dos]]
		for slot in eq:
			if slot == "casco":
				archivos.append("casco_%s" % eq[slot])
			elif slot == "arma":
				archivos.append("arma_%s_%s%s" % [eq[slot], tag, forma])
			else:
				archivos.append("%s_%s_%s%s" % [slot, eq[slot], tag, dos])
		for archivo: String in archivos:
			var ruta := ruta_modelo(raza, sexo, clase, archivo)
			if not ResourceLoader.exists(ruta):
				continue
			var n: Node3D = (load(ruta) as PackedScene).instantiate()
			var pieza := archivo.get_slice("_", 0)
			if pieza == "arma":
				n.name = "Arma"                  # las habilidades de arma le ponen el efecto (golpe_arma.gd)
			if cuadro == "quieto" and pieza != "arma":
				n.set_meta("ocio", ruta_modelo(raza, sexo, clase, _archivo_ocio(archivo)))      # pose_ociosa.gd
			for mi in n.find_children("*", "MeshInstance3D", true, false):
				(mi as MeshInstance3D).material_override = materiales.get(pieza, material)
				(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON   # sombra del personaje (solo si el sol tiene sombras)
			raiz.add_child(n)
		_poner_cara(raiz, c, cara, material, false)
		raiz.visible = cuadro == "quieto"
		padre.add_child(raiz)
		lista.append(raiz)
	return lista
