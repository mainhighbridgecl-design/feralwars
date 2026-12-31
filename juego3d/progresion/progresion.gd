extends RefCounted
class_name Progresion
## Progresión del personaje: nivel (máximo 80), experiencia, puntos de stats y de habilidades,
## árbol de habilidades de su raza (juego/datos/habilidades.json) y lo equipado (4 activas; las pasivas aprendidas van todas puestas).
##
## Reglas:
##  - Cada vez que sube de nivel gana 3 puntos de stat (reglas.stats.puntos_por_nivel) y 1 punto de habilidad (al empezar, en nivel 1, ya tiene 1 de habilidad).
##  - Stats (dic 2026, las 6 de Ragnarok): fuerza, agilidad, vitalidad, inteligencia, destreza, suerte. Un punto va a
##    cualquiera. Cada raza parte con stat_base() (10) en las 6, más o menos lo suyo (habilidades.json "stats", suman 0): eso
##    no se guarda ni se reparte, sale de la raza. El poder de las habilidades sale del stat de la clase ("stat_poder":
##    Fuerza cuerpo a cuerpo, Destreza tiro, Inteligencia magia). Los personajes con las 7 de antes (vida, fuerza,
##    habilidad, defensa, resistencia, agilidad, crítico) reciben todos sus puntos de vuelta para repartirlos de nuevo
##    (desde_diccionario; el servidor hace lo mismo).
##  - Árbol: 3 ramas por raza. En cada rama: activa (nv 1) -> activa (nv 10) -> pasiva (nv 20) -> definitiva (nv 30);
##    cada una pide el nivel y la anterior de su rama. Desbloquear cuesta 1 punto; cada punto más sube el rango (máx 5).
##  - Se equipan 4 activas (slots alrededor del botón de ataque); las pasivas aprendidas están siempre puestas (sin slots).
##    La pasiva de la raza siempre está activa y no ocupa slot.
##
##  - Equipo: piezas de juego/datos/equipo.json (las viejas, que ya no se sueltan) y las que se forjan
##    (juego/datos/forja.json, herramientas/forja.py): 8 tramos de 10 niveles, 4 rarezas según la receta.
##  - Bolsa: materiales y usables apilados {id: cantidad} (no ocupan el inventario de equipo). Los monstruos
##    sueltan materiales y usables; con los materiales se forja (forjar) y los usables se usan (usar).
##  - Cartas: una por monstruo, muy raras. Van en la bolsa hasta que se ponen en una ranura de una pieza
##    (poner_carta; las ranuras dependen de la rareza). Una pieza con cartas se guarda como "id|carta_a|carta_b"
##    (en el equipo y en el inventario). Sacar una carta la rompe. Sus efectos: efectos_cartas().
##
## Se guarda dentro del personaje: personaje["progreso"] = a_diccionario().
## La UI (pantalla de stats, árbol, slots) solo llama a estas funciones y escucha `cambio` / `nivel_subido`.

const Clases := preload("res://juego3d/progresion/clases.gd")

signal cambio                       # cualquier cosa cambió (exp, puntos, stats, árbol, equipo)
signal nivel_subido(nivel: int)
signal equipo_cambiado              # cambió lo que lleva puesto (para el modelo 3D)
signal clase_cambiada               # eligió su clase, o está probando otra (o devolvió la prestada)

const RUTA_HABILIDADES := "res://juego/datos/habilidades.json"
const RUTA_EQUIPO := "res://juego/datos/equipo.json"
const ANILLOS := ["anillo_1", "anillo_2"]
const SLOTS_EQUIPO := ["casco", "armadura", "pantalones", "zapatos", "arma",
		"lentes", "boca", "mochila", "capa", "guantes", "arma_izquierda", "talisman"] + ANILLOS
const INVENTARIO_MAX := 40
const NIVEL_MAX := 80
const RUTA_FORJA := "res://juego/datos/forja.json"
const RUTA_BATALLA := "res://juego/datos/battleground.json"
const RANGO_MAX := 5
const SLOTS_ACTIVAS := 4
const SLOTS_PASIVAS := 2
const STATS := ["fuerza", "agilidad", "vitalidad", "inteligencia", "destreza", "suerte"]
const NOMBRE_STAT := {
	"fuerza": "Fuerza", "agilidad": "Agilidad", "vitalidad": "Vitalidad", "inteligencia": "Inteligencia",
	"destreza": "Destreza", "suerte": "Suerte",
}
## Stats de antes (equipo o cartas viejas que todavía los traigan): cuentan en la stat nueva más parecida.
const STAT_VIEJA := {
	"vida": "vitalidad", "defensa": "vitalidad", "habilidad": "inteligencia", "resistencia": "inteligencia",
	"critico": "suerte", "velocidad": "agilidad",
}
## Altura de salto de cada raza en bloques (sin agilidad). Caminando se sube solo 1 bloque; para 2 o más hay que
## saltar (Espacio / botón). Todas pasan 2 bloques; los gatos ágiles saltan más y los perros pesados menos.
const SALTO_RAZA := {
	"maine_coon": 2.4, "esfinge": 2.5, "mau_egipcio": 2.9, "angora": 2.5, "gato_negro": 3.0, "siames": 3.0, "gato_rubio": 2.7,
	"mastin_tibetano": 2.2, "golden_retriever": 2.4, "labrador": 2.4, "beagle": 2.6, "rottweiler": 2.2,
	"pastor_aleman": 2.5, "husky_siberiano": 2.7,
}
## Lo que da cada punto está en un solo lugar: juego/datos/habilidades.json → reglas → stats (lo leen también el servidor y las pruebas):
##   Fuerza: ataque cuerpo a cuerpo. Agilidad: ASPD (velocidad de ataque), esquive, movimiento y salto. Vitalidad: vida y cuánto se recupera,
##   defensa y resistir estados físicos. Inteligencia: maná y cuánto se recupera, defensa mágica y resistir estados mentales. Destreza:
##   casteo, precisión, un poco de ASPD y golpes más parejos. Suerte: crítico, esquive perfecto y defensa contra críticos.
## El stat de la clase da además el poder de las habilidades. Como en el Ragnarok, cada decena completa suma un premio en ataque y poder
## (la decena al cuadrado: 99 da 81), y el equipo tiene lo suyo aparte del stat (defensa en %, ataque, vida, velocidad).
## Con las armas a distancia (ataque_basico.gd A_DISTANCIA) el golpe sale del stat de la clase: Destreza con el arco y las armas de fuego.
## Con bastón, tótem y báculo suma una parte del poder (golpe_magico.gd).
const ESTADOS_FISICOS := ["aturdido", "paralizado", "derribado", "elevado", "congelado", "enredado", "frenado", "veneno", "quemado"]
const ESTADOS_MENTALES := ["cegado", "aterrorizado", "maldito", "petrificado", "provocado", "debilitado", "eclipsado"]
const ESTADOS_OTROS := ["marcado", "pulgas"]     # malos que no acorta ningún stat (con los dos de arriba, Estados.MALOS completo)
## Los que se pueden resistir del todo. Los empujones, derribos y demás golpes que lo mueven no: esos solo duran menos.
const RESISTIBLES_FISICOS := ["aturdido", "paralizado", "congelado", "enredado", "veneno", "quemado"]
const RESISTIBLES_MENTALES := ["cegado", "aterrorizado", "maldito", "petrificado", "debilitado", "eclipsado"]
const SUBE_CAMINANDO := 1.0          # bloques que se suben sin saltar
## Qué da cada punto, aparte del poder de las habilidades (para mostrarlo en la pantalla de stats: texto_stat()). {clave} = reglas.stats.
const TEXTO_STAT := {
	"fuerza": "+{ataque} de ataque cuerpo a cuerpo, y un premio en cada decena",
	"agilidad": "golpeas {aspd_agilidad}% más seguido, +1 de esquive, +{movimiento}% de movimiento y saltas más alto",
	"vitalidad": "+{vida} de vida, +{regen_vida} de vida por segundo, +{defensa_vitalidad} de defensa y resistes mejor aturdido, veneno y otros físicos",
	"inteligencia": "+{mana} de maná, +{regen_mana} de maná por segundo, +{resistencia_inteligencia} de defensa mágica y resistes mejor los estados mentales",
	"destreza": "casteo más corto (con {casteo_instantaneo} sale al instante), +1 de precisión y golpeas {aspd_destreza}% más seguido",
	"suerte": "+{critico}% de crítico, +{critico_danio}% de su daño, +{esquive_perfecto}% de esquive perfecto y te hacen menos críticos",
}
const TEXTO_GOLPE := {              # lo que cambia si su golpe sale de ese stat
	"destreza": "+{ataque} de ataque, y un premio en cada decena; casteo más corto, +1 de precisión y golpeas {aspd_destreza}% más seguido",
	"inteligencia": "+{golpe} de ataque, +{mana} de maná (+{regen_mana} por segundo), +{resistencia_inteligencia} de def. mágica, menos estados mentales",
}

static var _reglas := {}             # habilidades.json reglas.stats
static var _datos := {}             # habilidades.json, se lee una vez
static var _objetos := {}           # equipo.json + piezas de forja.json: id -> objeto
static var _forja := {}             # forja.json
static var _cosas := {}             # materiales y usables: id -> datos
static var _batalla := {}           # battleground.json (modos, tienda)

var raza := ""                      # id corto: "maine_coon", "husky_siberiano"... Es el cuerpo: stats y pasiva de raza, salto
var clase_id := ""                  # su clase (clases.json: "mago"); "" = la de siempre de su raza. De ahí salen árbol, arma, ropa y stat: casa()
var jurada := false                 # ya la eligió en la quest: es para siempre
var propio := {}                    # mientras prueba una clase prestada: lo suyo (Clases.prestado), que vuelve al terminar
var nivel := 1
var experiencia := 0
var puntos_stat := 0
var puntos_habilidad := 1
var stats := {}                     # stat -> puntos puestos
var rangos := {}                    # id de habilidad -> rango (1..3)
var activas: Array = ["", "", "", ""]
var pasivas: Array = []            # todas las pasivas aprendidas: están siempre puestas (sin slots desde dic 2026)
var equipo := {}                    # slot -> id de objeto (juego/datos/equipo.json)
var inventario: Array = []          # ids de objetos guardados
var bolsa := {}                     # materiales y usables: id -> cantidad
var monturas: Array = []            # monturas creadas (ids de forja.json "monturas"), las mismas para todas las razas
var montura := ""                   # la elegida para montar (G / botón de montura); "" = ninguna
var barras := {}                    # barra de carta por monstruo: id -> 0..999 (al llegar a BARRA_LLENA da la carta)
const BARRA_LLENA := 1000


## raza_juego: "gato_maine_coon" o "maine_coon".
static func nueva(raza_juego: String, d: Dictionary = {}) -> Progresion:
	var p := Progresion.new()
	p.raza = raza_juego.trim_prefix("gato_").trim_prefix("perro_")
	for s in STATS:
		p.stats[s] = 0
	p.desde_diccionario(d)
	return p


# ------------------------------------------------------------------ experiencia y nivel

## Experiencia que pide el nivel actual para pasar al siguiente (0 en el máximo).
static func exp_para_nivel(n: int) -> int:
	if n >= NIVEL_MAX:
		return 0
	return int(round(100.0 * pow(float(n), 1.6) / 10.0)) * 10


func exp_para_subir() -> int:
	return exp_para_nivel(nivel)


func en_nivel_max() -> bool:
	return nivel >= NIVEL_MAX


## Suma experiencia; sube los niveles que alcance. Devuelve cuántos niveles subió.
func sumar_exp(cantidad: int) -> int:
	if cantidad <= 0 or en_nivel_max():
		return 0
	experiencia += cantidad
	var subidos := 0
	while not en_nivel_max() and experiencia >= exp_para_subir():
		experiencia -= exp_para_subir()
		nivel += 1
		puntos_stat += puntos_por_nivel()
		puntos_habilidad += 1
		subidos += 1
		nivel_subido.emit(nivel)
	if en_nivel_max():
		experiencia = 0
	cambio.emit()
	return subidos


# ------------------------------------------------------------------ stats

## Pone hasta `n` puntos libres en un stat, sin pasar del tope. Devuelve si entró alguno.
func subir_stat(s: String, n := 1) -> bool:
	n = mini(n, puede_subir(s))
	if n <= 0:
		return false
	stats[s] = int(stats.get(s, 0)) + n
	puntos_stat -= n
	cambio.emit()
	return true


## Cuántos puntos más le caben a un stat ahora: los libres, hasta que llega a 99 (el tope no cuenta raza, equipo ni cartas).
func puede_subir(s: String) -> int:
	if prestada():
		return 0
	return maxi(0, mini(puntos_stat, tope_puntos() - int(stats.get(s, 0)))) if s in STATS else 0


static func tope_puntos() -> int:
	return int(regla("tope")) - stat_base()


## Con lo que parte cada stat antes de sumar lo de la raza. Es lo neutro: valores() cuenta cuánto pasa (o falta) de aquí. El servidor: P.R.base.
static func stat_base() -> int:
	return int(regla("base"))


static func puntos_por_nivel() -> int:
	return int(regla("puntos_por_nivel"))


## Los puntos de stat que ha ganado en total un personaje de ese nivel. El servidor revisa que cuadren (gatos_vs_perros.lua P.puntos_de).
static func puntos_de_nivel(n: int) -> int:
	return puntos_por_nivel() * (n - 1)


## Un número de habilidades.json → reglas → stats.
static func regla(clave: String) -> float:
	if _reglas.is_empty():
		_reglas = datos().get("reglas", {}).get("stats", {})
	return float(_reglas[clave])


## Lo que la raza le suma o le resta a un stat (habilidades.json "stats").
func stat_raza(s: String) -> int:
	return int(datos_raza(raza).get("stats", {}).get(s, 0))


## Con cuánto parte la raza en un stat, sin puntos ni equipo: Maine Coon, 16 de Fuerza y 4 de Agilidad.
func stat_inicial(s: String) -> int:
	return stat_base() + stat_raza(s)


## El stat de donde sale el poder de las habilidades de su clase.
func stat_poder() -> String:
	return str(arbol().get("stat_poder", "inteligencia"))


## Su clase de hoy: "Mago", "Guerrero"...
func clase() -> String:
	return str(arbol().get("clase", ""))


## El nombre corto con que se busca todo lo de su clase (árbol, arma, ropa, stat): la raza que nació con ella (clases.gd).
func casa() -> String:
	return raza if clase_id == "" else Clases.casa(raza, clase_id)


# ------------------------------------------------------------------ elegir clase (la quest; en línea lo hace el servidor)

## ¿Está probando una clase con el arma prestada? Mientras tanto los puntos y el equipo son los del préstamo y no se tocan.
func prestada() -> bool:
	return not propio.is_empty()


## "" si puede probar o elegir esa clase.
func motivo_no_clase(id: String) -> String:
	if jurada:
		return "Ya elegiste tu clase."
	if not id in Clases.de_raza(raza):
		return "Esa clase no es de tu raza."
	if nivel < Clases.nivel_minimo():
		return "Necesitas nivel %d." % Clases.nivel_minimo()
	return ""



## Prueba una clase con un arma prestada: puntos, habilidades y equipo listos. Lo suyo queda guardado en `propio`.
func prestar(id: String) -> bool:
	if motivo_no_clase(id) != "":
		return false
	if not prestada():
		var mio := {"nivel": nivel, "clase": clase_id, "stats": stats, "puntos_stat": puntos_stat, "rangos": rangos, "puntos_habilidad": puntos_habilidad,
				"activas": activas, "equipo": equipo}
		propio = mio.duplicate(true)
	_ponerse(Clases.prestado(id, nivel))
	return true


## Devuelve el arma prestada: vuelve a ser como era, con los puntos de los niveles que subió mientras tanto.
func devolver() -> bool:
	if not prestada():
		return false
	var mio := propio
	propio = {}
	var subio := nivel - int(mio["nivel"])
	mio["puntos_stat"] = int(mio["puntos_stat"]) + puntos_por_nivel() * subio
	mio["puntos_habilidad"] = int(mio["puntos_habilidad"]) + subio
	_ponerse(mio)
	return true


func _ponerse(d: Dictionary) -> void:
	clase_id = str(d["clase"])
	stats = (d["stats"] as Dictionary).duplicate()
	puntos_stat = int(d["puntos_stat"])
	rangos = (d["rangos"] as Dictionary).duplicate()
	puntos_habilidad = int(d["puntos_habilidad"])
	activas = (d["activas"] as Array).duplicate()
	equipo = (d["equipo"] as Dictionary).duplicate()
	if casa() == "esfinge" and not arbol_valido():
		_migrar_arbol_mago()
	else:
		_poner_pasivas()
	clase_cambiada.emit()
	equipo_cambiado.emit()
	cambio.emit()


## Las piezas que lleva puestas (las suyas, no las prestadas) y que esa clase no puede usar: al elegirla van al inventario.
func no_le_sirven(id: String) -> Array:
	var r := []
	var suyo: Dictionary = propio["equipo"] if prestada() else equipo
	for slot in suyo:
		if not Clases.casa(raza, id) in objeto(str(suyo[slot])).get("razas", []):
			r.append(str(slot))
	return r


## "" si ya puede jurar esa clase: que se pueda y que le quepan el arma nueva y lo que no le sirve.
func motivo_no_jurar(id: String) -> String:
	var m := motivo_no_clase(id)
	if m != "":
		return m
	var faltan := inventario.size() + no_le_sirven(id).size() + 1 - INVENTARIO_MAX
	return "" if faltan <= 0 else "Deja %d espacio%s más en tu inventario." % [faltan, "" if faltan == 1 else "s"]


## Elige su clase, para siempre: recibe un arma normal de su clase, todos sus puntos vuelven a estar libres y lo que ya no le sirve va al inventario.
func jurar(id: String) -> bool:
	if motivo_no_jurar(id) != "":
		return false
	devolver()
	var fuera := no_le_sirven(id)
	clase_id = id
	jurada = true
	for slot in fuera:
		inventario.append(equipo[slot])
		equipo.erase(slot)
	var arma := str(Clases.prestado(id, nivel)["equipo"].get("arma", ""))
	if equipo.has("arma"):
		inventario.append(arma)
	else:
		equipo["arma"] = arma
	reiniciar_stats()
	reiniciar_talentos()
	clase_cambiada.emit()
	equipo_cambiado.emit()
	cambio.emit()
	return true


## Los elementos del golpe básico de su clase y lo que puede dejar cada uno; {} si no es de magia (golpe_magico.gd).
func golpe_magico() -> Dictionary:
	return GolpeMagico.de_clase(clase())


## El elemento de su golpe antes de usar ninguna habilidad: el de la rama donde puso más puntos; sin puntos, el primero de su clase.
func elemento_inicial() -> String:
	var mios := golpe_magico()
	var puntos := {}
	for id in rangos:
		var e := GolpeMagico.normal(str(habilidad(str(id)).get("elemento", "")))
		if mios.has(e):
			puntos[e] = int(puntos.get(e, 0)) + int(rangos[id])
	var mejor := ""
	for e in mios:
		if mejor == "" or int(puntos.get(e, 0)) > int(puntos.get(mejor, 0)):
			mejor = str(e)
	return mejor


## Qué da cada punto de ese stat a este personaje. Los de magia pegan con una parte de su poder: a ellos la Destreza no les da ataque.
func texto_stat(s: String) -> String:
	var t := str(TEXTO_GOLPE.get(s, TEXTO_STAT[s]) if s == stat_poder() and s != "fuerza" else TEXTO_STAT[s])
	var n := {"golpe": regla("poder") * GolpeMagico.parte_poder()}
	for k in _reglas:
		if k != "que_es": n[k] = _reglas[k]
	for k in n:
		t = t.replace("{%s}" % k, numero_corto(float(n[k])))
	return ("+%s de poder, " % numero_corto(regla("poder")) if s == stat_poder() else "") + t


## Puntos de stat ya puestos (los que vuelven al reiniciar).
func puntos_puestos() -> int:
	var n := 0
	for s in STATS:
		n += int(stats.get(s, 0))
	return n


## Oro que cuesta reiniciar las stats: tanto por punto puesto (juego/datos/mercado.json "reiniciar_stats_por_punto";
## el servidor cobra lo mismo, gatos_vs_perros.lua reiniciar_stats).
func costo_reinicio() -> int:
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mercado.json"))
	var por_punto := int(d.get("reiniciar_stats_por_punto", 10)) if d is Dictionary else 10
	return puntos_puestos() * por_punto


## Devuelve todos los puntos de stat a "puntos libres" (el oro lo cobra quien llama: el servidor o Red sin conexión).
func reiniciar_stats() -> int:
	if prestada():
		return 0
	var n := puntos_puestos()
	for s in STATS:
		stats[s] = 0
	puntos_stat += n
	cambio.emit()
	return n


## El premio del Ragnarok por llegar a decenas altas: la decena del stat al cuadrado.
static func premio(stat: int) -> float:
	return regla("premio") * pow(maxi(0, stat) / 10, 2)


## Poder ofensivo de habilidad (no daño del ataque básico). Misma curva para AD y AP.
func _poder_de_stat(stat: String, t: Dictionary, e: Dictionary, ec: Dictionary) -> int:
	return int(round((40 + regla("poder") * (int(t[stat]) - stat_base()) + premio(int(t[stat]))
			+ regla("poder_equipo") * int(e[stat]) + 2 * (nivel - 1)) * (1.0 + ec["poder"] / 100.0)))


## Valores finales que usa el combate y el HUD.
func valores() -> Dictionary:
	var t := stats_totales()                                # todo se cuenta desde la base: puede dar menos que 0
	var e := stats_equipo()                                 # lo que de eso trae el equipo puesto
	var ag := int(t["agilidad"]) - stat_base()
	var vi := int(t["vitalidad"]) - stat_base()
	var it := int(t["inteligencia"]) - stat_base()
	var de := int(t["destreza"]) - stat_base()
	var su := int(t["suerte"]) - stat_base()
	var nv := nivel - 1                                     # un poco de crecimiento por nivel, aparte de los puntos
	var b := bonos_pasivas()                               # % de las pasivas que suben stats (raza + equipadas)
	var ec := efectos_cartas()                             # % de las cartas puestas
	var sp := stat_poder()                                  # el stat de la clase: de ahí sale el poder
	var poder := _poder_de_stat(sp, t, e, ec)               # compatible con las habilidades antiguas
	var ad := _poder_de_stat("destreza" if sp == "destreza" else "fuerza", t, e, ec)
	var ap := _poder_de_stat("inteligencia", t, e, ec)
	var suyo := 1.0 + ajuste_clase("danio") / 100.0         # lo que su clase hace de más o de menos: el golpe y las habilidades
	# el ataque básico: sube con Fuerza o, en las de tiro, con Destreza; las de magia le suman solo una parte de su poder (golpe_magico.gd)
	var sg := stat_golpe()
	var golpe := GolpeMagico.parte_poder() * poder if sg == "inteligencia" \
			else regla("ataque") * (int(t[sg]) - stat_base()) + premio(int(t[sg])) + regla("ataque_equipo") * int(e[sg])
	var at_max := int(round((55 + golpe + 2 * nv) * (1.0 + b["ataque"] / 100.0) * suyo))
	var at_min := mini(at_max, int(round((40 + golpe + regla("ataque_minimo") * de + 2 * nv) * (1.0 + b["ataque"] / 100.0) * suyo)))
	# ASPD: Agilidad y un poco de Destreza acortan el tiempo entre golpes; lo del equipo va aparte
	var entre := maxf(0.05, 1.0 - (regla("aspd_agilidad") * ag + regla("aspd_destreza") * de) / 100.0) \
			* (1.0 - minf(regla("aspd_equipo_tope"), regla("aspd_equipo") * int(e["agilidad"])) / 100.0)
	var va := minf(golpes_por_s(regla("aspd_tope")), (1.0 + b["velocidad"] / 200.0) * (1.0 + ec["vel_ataque"] / 100.0) / entre)
	# defensa: la del equipo quita un % y la del stat resta un número fijo (danio_tras_defensa)
	var mitad := regla("defensa_mitad") + regla("defensa_mitad_nivel") * nivel
	var m := regla("defensa_base") + int(e["vitalidad"])
	var mr := regla("defensa_base") + regla("resistencia_equipo_inteligencia") * int(e["inteligencia"]) + regla("resistencia_equipo_vitalidad") * int(e["vitalidad"])
	var tope_def := regla("defensa_tope") / 100.0
	return {
		"vida_max": int(round((600 + regla("vida") * vi + regla("vida_equipo") * int(e["vitalidad"]) + 20 * nv) * (1.0 + (b["vida"] + ec["vida"]) / 100.0))),
		"mana_max": int(round((200 + regla("mana") * it + regla("mana_equipo") * int(e["inteligencia"]) + 5 * nv) * (1.0 + (b["mana"] + ec["mana"]) / 100.0))),
		"ataque_min": at_min,
		"ataque_max": at_max,
		"poder": int(round(poder * suyo)),
		"ad": int(round(ad * suyo)),
		"ap": int(round(ap * suyo)),
		"reduccion_golpes": minf(tope_def, 1.0 - mitad / (m + mitad) * (1.0 - b["defensa"] / 100.0)),   # defensa del equipo, en %
		"reduccion_habilidades": minf(tope_def, mr / (mr + mitad)),                                      # defensa mágica del equipo
		"defensa_fija": maxf(0.0, regla("defensa_vitalidad") * vi),
		"resistencia_fija": maxf(0.0, regla("resistencia_inteligencia") * it),
		"velocidad": minf(1.6, (1.0 + (regla("movimiento") * ag + regla("movimiento_equipo") * int(e["agilidad"])) / 100.0)
				* (1.0 + (b["velocidad"] + b["movimiento"] + ec["velocidad"]) / 100.0)),   # movimiento (tope +60%)
		"velocidad_ataque": va,                                                                          # golpes por segundo con un arma normal
		"aspd": 200.0 - 50.0 * (GolpeMagico.cadencia() if sg == "inteligencia" else 1.0) / va,           # como se muestra
		"salto": float(SALTO_RAZA.get(raza, 2.4)) + regla("salto") * ag + regla("salto_equipo") * int(e["agilidad"]) + salto_pasivas() + ec["salto"],   # bloques que alcanza a subir de un salto
		"sube_caminando": SUBE_CAMINANDO,
		"esquive": nivel + int(t["agilidad"]),                                          # contra la precisión del que pega: prob_esquivar()
		"precision": nivel + int(t["destreza"]),
		"resiste_fisicos": clampf(regla("duracion") * vi, 0.0, regla("duracion_tope")) / 100.0,   # estados físicos más cortos
		"resiste_mentales": clampf(regla("duracion") * it, 0.0, regla("duracion_tope")) / 100.0,  # estados mentales más cortos
		"resiste_estados": b["estados"] / 100.0,                                        # Pelaje de seda: todos los malos más cortos
		"casteo": maxf(0.0, (regla("casteo_instantaneo") - int(t["destreza"])) / (regla("casteo_instantaneo") - stat_base())),   # lo que tardan las cargas: 1 = lo normal, 0 = instantáneas
		"regen_vida": maxf(0.0, regla("regen_vida") * vi),                              # por segundo, además de lo del nivel
		"regen_mana": maxf(0.0, regla("regen_mana") * it),
		"resistir_fisicos": clampf(regla("estado") * vi + regla("estado_suerte") * su, 0.0, regla("estado_tope")) / 100.0,   # probabilidad de no caer
		"resistir_mentales": clampf(regla("estado") * it + regla("estado_suerte") * su, 0.0, regla("estado_tope")) / 100.0,
		"esquive_perfecto": clampf(regla("esquive_perfecto") * su, 0.0, regla("esquive_perfecto_tope")) / 100.0,   # la precisión no lo baja y salva hasta de críticos
		"evita_critico": clampf(regla("evita_critico") * su, 0.0, 30.0) / 100.0,        # PvP (lo tira el servidor): el crítico te entra como golpe normal
		"prob_critico": minf(0.6, 0.05 + (regla("critico") * su + regla("critico_equipo") * int(e["suerte"]) + b["critico"]) / 100.0),         # tope 60%
		"danio_critico": (1.5 + (regla("critico_danio") * su + regla("critico_danio_equipo") * int(e["suerte"])) / 100.0) * (1.0 + ec["critico_danio"] / 100.0),
		"critico_ignora": clampf(regla("critico_ignora") * su, 0.0, 30.0) / 100.0,      # parte de la defensa del otro (PvP)
		"critico_robo": clampf(regla("critico_robo") * su, 0.0, 15.0) / 100.0,          # parte del daño crítico que te cura
		"resiste_critico": clampf(regla("resiste_critico") * su, 0.0, 15.0) / 100.0,    # menos daño de los críticos (PvP)
	}


## ASPD -> golpes por segundo, como en el Ragnarok: 150 = 1, 190 = 5, 195 = 10.
static func golpes_por_s(aspd: float) -> float:
	return 50.0 / (200.0 - aspd)


## Lo que queda de un golpe después de la defensa (golpes y habilidades de las clases de Fuerza y Destreza) o de la defensa mágica: la del
## equipo quita un % y la del stat resta un número fijo, que nunca pasa de la mitad de lo que quedaba. El servidor: P.tras_defensa.
## Al final va lo que su clase recibe de más o de menos (ajuste_clase). ignora: parte de la defensa que no cuenta (0..1).
func danio_tras_defensa(danio: float, fisico := true, ignora := 0.0) -> int:
	var v := valores()
	var queda := danio * (1.0 - float(v["reduccion_golpes" if fisico else "reduccion_habilidades"]) * (1.0 - ignora))
	queda -= minf(queda / 2.0, float(v["defensa_fija" if fisico else "resistencia_fija"]) * (1.0 - ignora))
	return maxi(1, int(round(queda * (1.0 + ajuste_clase("recibe") / 100.0))))


## El ajuste de su clase, en % (habilidades.json → reglas → equilibrio): "danio", lo que hace; "recibe", lo que le quitan. Para que ninguna clase
## gane siempre; vale igual contra monstruos y contra jugadores.
func ajuste_clase(que: String) -> float:
	return float(datos()["reglas"]["equilibrio"]["clases"].get(clase(), {}).get(que, 0))


## Probabilidad de esquivar un golpe básico de alguien con esa precisión, o de que te esquive si se dan vuelta los dos números.
static func prob_esquivar(esquive: float, precision: float) -> float:
	return clampf(regla("esquive") * (esquive - precision), 0.0, regla("esquive_tope")) / 100.0


## El nivel de un monstruo (monstruo3d.gd, "datos"); 0 si no es uno (otro jugador, un bot, el muñeco de práctica).
static func nivel_de_monstruo(o: Node) -> int:
	var d = o.get("datos") if o != null and is_instance_valid(o) else null
	return int(d.get("nivel", 0)) if d is Dictionary and d.has("ataque") else 0


## El esquive y la precisión de un monstruo de ese nivel (los dos iguales).
static func esquive_monstruo(n: int) -> float:
	return n + stat_base() + regla("monstruo_por_nivel") * n


## De qué stat sale el golpe básico: con su arma a distancia, del de su clase (Destreza con arco y armas de fuego; Inteligencia con
## bastón, tótem y báculo); cuerpo a cuerpo o sin arma (zarpazos), de la Fuerza. El servidor: stat_golpe de gatos_vs_perros.lua.
func stat_golpe() -> String:
	return stat_poder() if a_distancia() else "fuerza"


## true si ataca a distancia con el arma puesta. Sin arma se pelea con zarpazos, cuerpo a cuerpo.
func a_distancia() -> bool:
	if str(equipo.get("arma", "")) == "":
		return false
	var A := preload("res://juego3d/combate/ataque_basico.gd")
	return A.a_distancia("gato_" + casa()) or A.a_distancia("perro_" + casa())


## Cuánto acorta la Vitalidad (estados físicos) o la Inteligencia (mentales) un estado: multiplica su duración. Pelaje de seda
## (Angora) acorta además todos los malos.
func mult_estado(tipo: String) -> float:
	var v := valores()
	var m := 1.0
	if tipo in ESTADOS_FISICOS:
		m = 1.0 - float(v["resiste_fisicos"])
	elif tipo in ESTADOS_MENTALES:
		m = 1.0 - float(v["resiste_mentales"])
	elif tipo not in ESTADOS_OTROS:
		return 1.0
	return m * (1.0 - float(v["resiste_estados"]))


## Segundos que tarda en cargar una habilidad de `carga` segundos, con la Destreza que tiene (0 = instantánea).
func tiempo_casteo(casteo: float) -> float:
	if casteo <= 0.0:
		return 0.0
	return casteo * float(valores()["casteo"])


## Probabilidad de resistir del todo un estado: la tira jugador3d.gd con los de los monstruos y el servidor con los de otro jugador.
func prob_resistir(tipo: String) -> float:
	if tipo in RESISTIBLES_FISICOS:
		return float(valores()["resistir_fisicos"])
	if tipo in RESISTIBLES_MENTALES:
		return float(valores()["resistir_mentales"])
	return 0.0


## Pasivas que suben stats siempre (la de raza y las equipadas en los slots hexagonales), en %:
## {vida, mana, ataque, defensa, velocidad (moverse y atacar), movimiento (solo moverse), critico, estados (cuánto menos duran los
## malos), regen_mana}. Las equipadas suben con su rango (mejora: ×1,15 por rango, como
## PASIVAS_RANGO; mismos números). El servidor tiene la misma tabla (gatos_vs_perros.lua P.PASIVAS_*). Las que actúan en un momento están en juego3d/habilidades/lanzador.gd.
const PASIVAS_STATS := {
	# de raza
	"maine_coon__melena_de_leon": {"vida": 8},
	"esfinge__mente_antigua": {"mana": 10},
	"mastin_tibetano__muralla_viva": {"vida": 15},
	"rottweiler__mandibula_de_hierro": {"ataque": 10},
	"mau_egipcio__patas_del_nilo": {"movimiento": 8},
	"angora__pelaje_de_seda": {"estados": 15},
	"gato_rubio__gato_de_la_fortuna": {"critico": 5},
	"husky_siberiano__aguante_de_trineo": {"regen_mana": 20},
	# equipables
	"piel_dura": {"defensa": 10},
	"carcaj_ligero": {"velocidad": 10},
	"pies_ligeros": {"velocidad": 12},
	"cuerpo_templado": {"vida": 10, "defensa": 10},
	"brazos_fuertes": {"ataque": 10},
	"duro_de_roer": {"vida": 12},
	"fe": {"vida": 6},
}


func bonos_pasivas() -> Dictionary:
	var b := {"vida": 0.0, "mana": 0.0, "ataque": 0.0, "defensa": 0.0, "velocidad": 0.0, "movimiento": 0.0, "critico": 0.0, "estados": 0.0,
			"regen_mana": 0.0}
	var ids: Array = [str(pasiva_raza().get("id", ""))]
	for id in pasivas:
		ids.append(str(id))
	for t in rangos:                          # mejoras del árbol que suben un stat ("stat", "pct" por rango)
		var mj: Dictionary = habilidad(str(t)).get("mejora", {})
		if mj.has("stat") and b.has(str(mj["stat"])):
			b[str(mj["stat"])] = float(b[str(mj["stat"])]) + float(mj.get("pct", 0)) * int(rangos[t])
	for id in ids:
		if id == "":
			continue
		var clave: String = id if PASIVAS_STATS.has(id) else id.get_slice("__", 1)
		if id == str(pasiva_raza().get("id", "")) and not PASIVAS_STATS.has(id):
			continue                          # una pasiva de raza solo cuenta con su id completo
		var m := mejora(id) if id in pasivas else 1.0       # las equipadas suben con su rango; la de raza no
		for k in PASIVAS_STATS.get(clave, {}):
			b[k] = float(b[k]) + float(PASIVAS_STATS[clave][k]) * m
	return b


## Bloques de salto extra de las pasivas equipadas (Husky: Agarre firme +1).
const PASIVAS_SALTO := {}


func salto_pasivas() -> float:
	var extra := 0.0
	for id in pasivas:
		extra += float(PASIVAS_SALTO.get(str(id), 0.0)) * mejora(str(id))
	return extra


## Con lo que parte su raza + los puntos repartidos + los bonos del equipo puesto + las cartas.
func stats_totales() -> Dictionary:
	var t := stats_equipo()
	for s in STATS:
		t[s] = int(t[s]) + stat_inicial(s) + int(stats.get(s, 0))
	var ef := efectos_cartas()
	for s in ef["stats"]:
		var k: String = STAT_VIEJA.get(s, s)
		t[k] = int(t.get(k, 0)) + int(ef["stats"][s])
	return t


## Los puntos de stat que trae el equipo puesto, con su refinado (sin las cartas).
func stats_equipo() -> Dictionary:
	var t := {}
	for s in STATS:
		t[s] = 0
	for slot in equipo:
		var o := objeto(str(equipo[slot]))
		var b: Dictionary = o.get("bonos", {})
		var r := refinado_de(str(equipo[slot]))
		var suma := {}
		for s in b:
			var k: String = STAT_VIEJA.get(s, s)             # equipo con stats de antes: la nueva más parecida
			suma[k] = int(suma.get(k, 0)) + int(b[s])
		for k in suma:
			t[k] = int(t.get(k, 0)) + bono_refinado(int(suma[k]), r)
	return t


# ------------------------------------------------------------------ equipo

static func objetos() -> Dictionary:
	if _objetos.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_EQUIPO))
		if d is Dictionary:
			for o in d.get("objetos", []):
				_objetos[str(o["id"])] = o
		for o in forja().get("piezas", []):
			_objetos[str(o["id"])] = o
		for o in batalla().get("piezas", []):         # equipo de batalla (tienda del Battleground)
			_objetos[str(o["id"])] = o
	return _objetos


static func batalla() -> Dictionary:
	if _batalla.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_BATALLA))
		_batalla = d if d is Dictionary else {"modos": {}, "piezas": [], "usables": []}
	return _batalla


# ------------------------------------------------------------------ forja y bolsa

static func forja() -> Dictionary:
	if _forja.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_FORJA))
		_forja = d if d is Dictionary else {"piezas": [], "materiales": [], "usables": [], "tramos": []}
	return _forja


## Material o usable: {id, tipo: "material"|"usable", nombre, texto, tramo, color, ...} o {}.
static func cosa(id: String) -> Dictionary:
	if _cosas.is_empty():
		for c in forja().get("materiales", []) + forja().get("materiales_montura", []) + forja().get("usables", []) \
				+ forja().get("cartas", []) + batalla().get("usables", []):
			_cosas[str(c["id"])] = c
	return _cosas.get(id, {})


## Tramo de un nivel de monstruo: 1..10 -> 1, 11..20 -> 2, ... (máx 8).
static func tramo_de_nivel(n: int) -> int:
	return clampi(1 + (maxi(1, n) - 1) / 10, 1, forja().get("tramos", []).size())


func cuantos(id: String) -> int:
	return int(bolsa.get(id, 0))


## Suma a la bolsa (tope pila_max). Devuelve cuántos entraron.
func recibir_cosa(id: String, n := 1) -> int:
	if cosa(id).is_empty() or n <= 0:
		return 0
	var tope := int(forja().get("pila_max", 999))
	var entra := mini(n, tope - cuantos(id))
	if entra <= 0:
		return 0
	bolsa[id] = cuantos(id) + entra
	cambio.emit()
	return entra


func _gastar(id: String, n: int) -> bool:
	if cuantos(id) < n:
		return false
	bolsa[id] = cuantos(id) - n
	if int(bolsa[id]) <= 0:
		bolsa.erase(id)
	return true


## Piezas que su clase puede forjar en un tramo (todas las rarezas), en orden de slot y rareza.
func piezas_forjables(tramo: int) -> Array:
	var r := []
	for o in forja().get("piezas", []):
		if int(o["tramo"]) == tramo and casa() in o.get("razas", []):
			r.append(o)
	return r


## "" si se puede forjar; si no, el motivo para la UI.
func motivo_no_forjar(id: String) -> String:
	var o := objeto(id)
	if o.is_empty() or not o.has("receta"):
		return "Eso no se forja."
	if not casa() in o.get("razas", []):
		return "Tu clase no puede usarlo."
	if str(o.get("rareza", "normal")) != "normal":
		return "La forja solo hace piezas normales."      # las demás rarezas salen de los monstruos
	var receta: Dictionary = o["receta"]
	for m in receta:
		if cuantos(str(m)) < int(receta[m]):
			return "Faltan materiales."
	if inventario.size() >= INVENTARIO_MAX:
		return "Inventario lleno."
	return ""


## Gasta la receta y deja la pieza en el inventario (no se la pone sola: puede pedir más nivel).
func forjar(id: String) -> bool:
	if motivo_no_forjar(id) != "":
		return false
	var receta: Dictionary = objeto(id)["receta"]
	for m in receta:
		_gastar(str(m), int(receta[m]))
	inventario.append(id)
	cambio.emit()
	return true


# ------------------------------------------------------------------ monturas

static func montura_datos(id: String) -> Dictionary:
	for m in forja().get("monturas", []):
		if str(m["id"]) == id:
			return m
	return {}


## "" si se puede crear; si no, el motivo para la UI.
func motivo_no_crear_montura(id: String) -> String:
	var m := montura_datos(id)
	if m.is_empty():
		return "Esa montura no existe."
	if id in monturas:
		return "Ya la tienes."
	if bool(m.get("especial", false)):
		return "Solo se consigue como regalo."
	var receta: Dictionary = m.get("receta", {})
	for c in receta:
		if cuantos(str(c)) < int(receta[c]):
			return "Faltan materiales."
	return ""


## Gasta los materiales y la deja en las monturas; si no tenía ninguna elegida, queda elegida.
func crear_montura(id: String) -> bool:
	if motivo_no_crear_montura(id) != "":
		return false
	var receta: Dictionary = montura_datos(id)["receta"]
	for c in receta:
		_gastar(str(c), int(receta[c]))
	monturas.append(id)
	if montura == "":
		montura = id
	cambio.emit()
	return true


## "" si puede montar esa (la tiene y le da el nivel); si no, el motivo.
func motivo_no_montar(id: String) -> String:
	if id == "" or not id in monturas:
		return "Crea una montura en la pestaña Monturas"
	var nv := int(montura_datos(id).get("nivel", 1))
	if nivel < nv:
		return "Esa montura pide nivel %d" % nv
	return ""


func elegir_montura(id: String) -> void:
	if id in monturas and id != montura:
		montura = id
		cambio.emit()


## Usa un usable de la bolsa: lo descuenta y devuelve sus datos (el efecto lo hace quien llama: curar, volver a
## la base). {} si no tiene.
func usar(id: String) -> Dictionary:
	var c := cosa(id)
	if c.get("tipo", "") != "usable" or not _gastar(id, 1):
		return {}
	cambio.emit()
	return c


## {id, nombre, slot, rareza, razas, nivel, bonos} o {}.
static func objeto(id: String) -> Dictionary:
	return objetos().get(id.get_slice("|", 0), {})


static var _iconos := {}

## Ícono de cualquier cosa (pieza de equipo, material, usable o carta): arte/iconos/<nombre>.png de
## herramientas/iconos.gd e iconos_cartas.py, o null si no hay. Las piezas comparten ícono por forma: la del tramo
## (f3_..., bg2_...) usa el de su slot y estilo (o su tipo de arma) y su rareza.
static func icono(id: String) -> Texture2D:
	var base := id.get_slice("|", 0)
	if _iconos.has(base):
		return _iconos[base]
	var nombre := base
	var o := objeto(base)
	if not o.is_empty() and o.has("slot"):
		var rareza := str(o.get("rareza", "normal"))
		var slot := str(o["slot"])
		if o.get("accesorio", false):
			_iconos[base] = preload("res://juego/hud/iconos_viaje.gd").crear(slot)
			return _iconos[base]
		if slot == "arma":
			var tipo := base
			var prefijo := RegEx.create_from_string("^(f|bg)\\d+_")
			tipo = prefijo.sub(tipo, "")
			tipo = tipo.trim_prefix("arma_")
			for r in ["_normal", "_superior", "_epico", "_legendario"]:
				tipo = tipo.trim_suffix(r)
			nombre = "arma_%s_%s" % [tipo, rareza]
		else:
			nombre = "%s_%s_%s" % [slot, str(o.get("estilo", "pesado")), rareza]
	var ruta := "res://arte/iconos/%s.png" % nombre
	var t: Texture2D = load(ruta) if ResourceLoader.exists(ruta) else null
	_iconos[base] = t
	return t


# ------------------------------------------------------------------ cartas

## Pieza con refinado y cartas: "id|+3|carta_a|carta_b" -> "id", 3 y ["carta_a", "carta_b"].
static func base_de(pieza: String) -> String:
	return pieza.get_slice("|", 0)


static func cartas_de(pieza: String) -> Array:
	var r := Array(pieza.split("|"))
	r.remove_at(0)
	return r.filter(func(c): return c != "" and not str(c).begins_with("+"))


## Nivel de refinado de una pieza (0 si no tiene).
static func refinado_de(pieza: String) -> int:
	var partes := pieza.split("|")
	for i in range(1, partes.size()):
		if partes[i].begins_with("+") and partes[i].substr(1).is_valid_int():
			return clampi(int(partes[i].substr(1)), 0, refinado_max())
	return 0


## Arma la pieza: "id", "id|+3", "id|+3|carta_a" (el refinado siempre antes de las cartas; igual en el servidor).
static func armar_pieza(base: String, refino: int, cartas: Array) -> String:
	var partes := [base]
	if refino > 0:
		partes.append("+%d" % refino)
	for c in cartas:
		partes.append(str(c))
	return "|".join(partes)


## Nombre para mostrar: "Casco de cuero +3".
static func nombre_pieza(pieza: String) -> String:
	var n := str(objeto(pieza).get("nombre", base_de(pieza)))
	var r := refinado_de(pieza)
	return n + (" +%d" % r if r > 0 else "")


# ------------------------------------------------------------------ refinado (forja.json "refinado")

static func refinado_datos() -> Dictionary:
	return forja().get("refinado", {})


static func refinado_max() -> int:
	return int(refinado_datos().get("max", 10))


## Bono de una stat con refinado (el servidor hace lo mismo en P.bono_refinado): cada nivel suma bono_por_nivel del
## bono, redondeado; solo a los positivos.
static func bono_refinado(b: int, refino: int) -> int:
	if refino <= 0 or b <= 0:
		return b
	return b + int(floor(b * float(refinado_datos().get("bono_por_nivel", 0.1)) * refino + 0.5))


## Bonos de una pieza con su refinado ({stat: n}, con las stats de antes pasadas a las nuevas si está refinada).
static func bonos_de(pieza: String) -> Dictionary:
	var b: Dictionary = objeto(pieza).get("bonos", {})
	var r := refinado_de(pieza)
	if r <= 0:
		return b
	var suma := {}
	for s in b:
		var k: String = STAT_VIEJA.get(s, s)
		suma[k] = int(suma.get(k, 0)) + int(b[s])
	for k in suma:
		suma[k] = bono_refinado(int(suma[k]), r)
	return suma


## Tramo de una pieza: el suyo, o el de su nivel (equipo viejo y de batalla).
static func tramo_pieza(pieza: String) -> int:
	var o := objeto(pieza)
	if o.has("tramo"):
		return int(o["tramo"])
	return clampi(1 + (maxi(1, int(o.get("nivel", 1))) - 1) / 10, 1, 8)


## Costo de subir la pieza un nivel: {oro, materiales: {id: n}, prob}.
static func costo_refinar(pieza: String) -> Dictionary:
	var d := refinado_datos()
	var t := tramo_pieza(pieza)
	var destino := refinado_de(pieza) + 1
	var mats := {"mat_%d_a" % t: int(d.get("comun_por_nivel", 2)) * destino}
	if destino >= int(d.get("esencia_desde", 6)):
		mats["mat_%d_esencia" % t] = 1
	var exito: Array = d.get("exito", [])
	var prob := float(exito[destino - 1]) if destino - 1 < exito.size() else 0.0
	return {"oro": int(d.get("oro_por_nivel", 10)) * destino * t, "materiales": mats, "prob": prob}


## "" si se puede refinar (oro aparte: lo ve el panel con Red.oro); si no, el motivo para la UI.
func motivo_no_refinar(pieza: String) -> String:
	if objeto(pieza).is_empty():
		return "No se puede."
	if refinado_de(pieza) >= refinado_max():
		return "Ya está en +%d." % refinado_max()
	var c := costo_refinar(pieza)
	for id in c["materiales"]:
		if cuantos(str(id)) < int(c["materiales"][id]):
			return "Te faltan materiales."
	return ""


## Refinado sin conexión (en línea lo hace el servidor: Red.refinar). Gasta los materiales (el oro lo gasta Red) y
## sortea. Devuelve {ok, nivel} o {} si no se pudo.
func refinar(de: String, clave) -> Dictionary:
	var pieza := _pieza_en(de, clave)
	if pieza == "" or motivo_no_refinar(pieza) != "":
		return {}
	var c := costo_refinar(pieza)
	for id in c["materiales"]:
		_gastar(str(id), int(c["materiales"][id]))
	var antes := refinado_de(pieza)
	var ok := randf() < float(c["prob"])
	var r := antes + 1 if ok else maxi(0, antes - int(refinado_datos().get("falla_baja", 1)))
	_poner_pieza(de, clave, armar_pieza(base_de(pieza), r, cartas_de(pieza)))
	return {"ok": ok, "nivel": r}


## Oro para sacar la carta n de una pieza sin romperla (sacar_carta_oro x tramo de la carta).
static func costo_sacar_carta(pieza: String, n: int) -> int:
	var cs := cartas_de(pieza)
	if n < 0 or n >= cs.size():
		return 0
	return int(forja().get("sacar_carta_oro", 50)) * int(carta(str(cs[n])).get("tramo", 1))


# ------------------------------------------------------------------ barras de carta

## Derrotas con botín para llenar la barra de ese rango.
static func derrotas_barra(rango: String) -> int:
	return maxi(1, int(forja().get("barra_carta", {}).get(rango, 500)))


## Suma una derrota a la barra del monstruo. Devuelve true si se llenó (y vuelve a 0: la carta la entrega quien llama).
func sumar_barra(monstruo: String, rango: String) -> bool:
	if carta("carta_" + monstruo).is_empty():
		return false
	var paso := int(round(float(BARRA_LLENA) / derrotas_barra(rango)))
	var v := int(barras.get(monstruo, 0)) + maxi(1, paso)
	if v >= BARRA_LLENA:
		barras.erase(monstruo)
		return true
	barras[monstruo] = v
	return false


## 0..1 de la barra de carta de un monstruo.
func barra(monstruo: String) -> float:
	return float(barras.get(monstruo, 0)) / BARRA_LLENA


static func ranuras(pieza: String) -> int:
	return int(forja().get("ranuras", {}).get(str(objeto(pieza).get("rareza", "normal")), 1))


static func carta(id: String) -> Dictionary:
	var c := cosa(id)
	return c if c.get("tipo", "") == "carta" else {}


## "" si esa carta se puede poner en esa pieza; si no, el motivo para la UI.
static func motivo_no_carta(pieza: String, id: String) -> String:
	var c := carta(id)
	var o := objeto(pieza)
	if c.is_empty() or o.is_empty():
		return "No se puede."
	if str(c["pieza"]) != "cualquiera" and str(c["pieza"]) != str(o["slot"]):
		return "Esa carta va en %s." % str(c["pieza"])
	if cartas_de(pieza).size() >= ranuras(pieza):
		return "No quedan ranuras."
	if bool(c.get("jefe", false)) and id in cartas_de(pieza):
		return "Esa carta de jefe ya está en la pieza."
	return ""


## Pone una carta de la bolsa en una pieza. de: "equipo" (clave = slot) o "inventario" (clave = índice).
func poner_carta(de: String, clave, id: String) -> bool:
	var pieza := _pieza_en(de, clave)
	if pieza == "" or cuantos(id) <= 0 or motivo_no_carta(pieza, id) != "":
		return false
	_gastar(id, 1)
	_poner_pieza(de, clave, pieza + "|" + id)
	return true


## Saca la carta n de una pieza y la devuelve a la bolsa (sin conexión: el oro lo gasta Red; en línea lo hace el
## servidor). false si no se pudo (no hay carta o no cabe en la bolsa).
func sacar_carta(de: String, clave, n: int) -> bool:
	var pieza := _pieza_en(de, clave)
	var cs := cartas_de(pieza)
	if pieza == "" or n < 0 or n >= cs.size():
		return false
	var id := str(cs[n])
	if cuantos(id) >= int(forja().get("pila_max", 999)):
		return false
	cs.remove_at(n)
	_poner_pieza(de, clave, armar_pieza(base_de(pieza), refinado_de(pieza), cs))
	recibir_cosa(id, 1)
	return true


func _pieza_en(de: String, clave) -> String:
	if de == "equipo":
		return "" if prestada() else str(equipo.get(str(clave), ""))          # a lo prestado no se le ponen cartas ni se refina
	var i := int(clave)
	return str(inventario[i]) if i >= 0 and i < inventario.size() else ""


func _poner_pieza(de: String, clave, pieza: String) -> void:
	if de == "equipo":
		equipo[str(clave)] = pieza
		equipo_cambiado.emit()
	else:
		inventario[int(clave)] = pieza
	cambio.emit()


## Efectos sumados de las cartas puestas (las de jefe cuentan una sola vez). Se recalcula cuando cambia el equipo.
var _cache_cartas := {}
var _cache_clave := ""


func efectos_cartas() -> Dictionary:
	var clave := str(equipo)
	if clave == _cache_clave and not _cache_cartas.is_empty():
		return _cache_cartas
	var r := {"stats": {}, "vida": 0.0, "mana": 0.0, "velocidad": 0.0, "vel_ataque": 0.0, "poder": 0.0, "danio": 0.0,
		"recibido": 0.0, "critico_danio": 0.0, "salto": 0.0, "materiales": 0.0, "pociones": 0.0, "exp": 0.0,
		"cura_pociones": 0.0, "robo_vida": 0.0, "contra_control": 0.0, "noche": 0.0, "espinas": 0.0, "esquivar": 0.0,
		"regeneracion": 1.0, "quemado_doble": false, "procs": [], "rayos": [], "invisible": [], "escudos": [],
		"inmune": {}, "duracion": {}}
	var jefes := {}
	for slot in equipo:
		for id in cartas_de(str(equipo[slot])):
			var c := carta(str(id))
			if c.is_empty() or (bool(c.get("jefe", false)) and jefes.has(id)):
				continue
			jefes[id] = true
			var e: Dictionary = c["efectos"]
			for k in e:
				match k:
					"stats":
						for s2 in e[k]:
							r["stats"][s2] = int(r["stats"].get(s2, 0)) + int(e[k][s2])
					"proc": r["procs"].append(e[k])
					"rayo": r["rayos"].append(e[k])
					"invisible": r["invisible"].append(e[k])
					"escudo": r["escudos"].append(e[k])
					"inmune":
						for t in e[k]:
							r["inmune"][t] = true
					"duracion":
						for t in e[k]:
							r["duracion"][t] = float(r["duracion"].get(t, 1.0)) * float(e[k][t])
					"regeneracion": r["regeneracion"] = float(r["regeneracion"]) * float(e[k])
					"quemado_doble": r["quemado_doble"] = true
					_: r[k] = float(r.get(k, 0.0)) + float(e[k])
	_cache_cartas = r
	_cache_clave = clave
	return r


## Objetos que puede usar su clase (para botín).
func objetos_de_mi_raza() -> Array:
	var r := []
	for id in objetos():
		if casa() in objetos()[id].get("razas", []):
			r.append(id)
	return r


## "" si puede ponérselo; si no, el motivo para la UI.
func motivo_no_equipar(id: String) -> String:
	var o := objeto(id)
	if o.is_empty():
		return "Ese objeto no existe."
	if prestada():
		return "Tu equipo te espera: el que llevas es prestado."
	if not casa() in o.get("razas", []):
		return "Tu clase no puede usarlo."
	if nivel < int(o.get("nivel", 1)):
		return "Necesitas nivel %d." % int(o["nivel"])
	return ""


static func compatible(tipo: String, slot: String) -> bool:
	return slot in SLOTS_EQUIPO and (tipo == slot or (tipo in ANILLOS and slot in ANILLOS))


## Los anillos comparten tipo, pero cada copia ocupa exactamente un lugar.
func destino_equipo(id: String, preferido := "") -> String:
	var tipo := str(objeto(id).get("slot", ""))
	if preferido != "":
		return preferido if compatible(tipo, preferido) else ""
	if tipo in ANILLOS:
		for slot in ANILLOS:
			if not equipo.has(slot):
				return slot
	return tipo if tipo in SLOTS_EQUIPO else ""


## Se pone un objeto del inventario; lo que tenía en ese slot vuelve al inventario.
func equipar_objeto(id: String, preferido := "") -> bool:
	if motivo_no_equipar(id) != "" or not id in inventario:
		return false
	var slot := destino_equipo(id, preferido)
	if slot == "":
		return false
	inventario.erase(id)
	if equipo.has(slot):
		inventario.append(equipo[slot])
	equipo[slot] = id
	equipo_cambiado.emit()
	cambio.emit()
	return true


## Tira un objeto del inventario (se pierde).
func tirar_objeto(id: String) -> bool:
	if not id in inventario:
		return false
	inventario.erase(id)
	cambio.emit()
	return true


func quitar_objeto(slot: String) -> bool:
	if prestada() or not equipo.has(slot) or inventario.size() >= INVENTARIO_MAX:
		return false
	inventario.append(equipo[slot])
	equipo.erase(slot)
	equipo_cambiado.emit()
	cambio.emit()
	return true


## Botín: si el slot está vacío o el objeto es de mejor rareza y lo puede usar, se lo pone solo;
## si no, va al inventario (si hay espacio). Devuelve "equipado", "guardado" o "lleno".
func recibir_objeto(id: String) -> String:
	var slot := destino_equipo(id)
	if slot == "":
		return "lleno"
	var orden := ["normal", "superior", "epico", "legendario"]
	var actual := objeto(str(equipo.get(slot, "")))
	var mejor := actual.is_empty() or orden.find(objeto(id)["rareza"]) > orden.find(actual.get("rareza", "normal"))
	if motivo_no_equipar(id) == "" and mejor:
		if not actual.is_empty():
			if inventario.size() >= INVENTARIO_MAX:
				return "lleno"
			inventario.append(equipo[slot])
		equipo[slot] = id
		equipo_cambiado.emit()
		cambio.emit()
		return "equipado"
	if inventario.size() >= INVENTARIO_MAX:
		return "lleno"
	inventario.append(id)
	cambio.emit()
	return "guardado"


## {slot: rareza} para el modelo 3D. Los anillos usan su diseño, independiente de la mano.
func rarezas_puestas() -> Dictionary:
	var r := {}
	for slot in equipo:
		var o := objeto(str(equipo[slot]))
		if not o.is_empty():
			r[slot] = str(o["slot"]) if slot in ANILLOS else str(o["rareza"])
	return r


# ------------------------------------------------------------------ árbol de habilidades

static func datos() -> Dictionary:
	if _datos.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_HABILIDADES))
		_datos = d if d is Dictionary else {"razas": []}
	return _datos


static var _por_raza := {}


## Una raza en habilidades.json: {nombre, clase, stats, stat_poder, pasiva_raza, pasiva_clase (Mau, Angora, Bobtail y Husky), ramas: [{nombre, icono, habilidades: [...]}]}.
static func datos_raza(corta: String) -> Dictionary:
	if _por_raza.is_empty():
		for r in datos().get("razas", []):
			_por_raza[r["id"]] = r
	return _por_raza.get(corta, {})


## Lo de su clase en habilidades.json (el árbol, stat_poder, pasiva_clase): la entrada de la raza que nació con ella.
func arbol() -> Dictionary:
	return datos_raza(casa())


func pasiva_raza() -> Dictionary:
	return datos_raza(raza).get("pasiva_raza", {})


## Una habilidad de cualquier clase por su id (que empieza con la raza que nació con esa clase); {} si no existe.
static func habilidad_de(id: String) -> Dictionary:
	for rama in datos_raza(id.get_slice("__", 0)).get("ramas", []):
		for h in rama["habilidades"]:
			if h["id"] == id:
				return h
	return {}


## % que da la pasiva de raza en `k` (una clave de PASIVAS_STATS), sin sacar todas las cuentas: para lo que se pregunta en cada cuadro.
func pct_raza(k: String) -> float:
	return float(PASIVAS_STATS.get(str(pasiva_raza().get("id", "")), {}).get(k, 0))


## La fija de su clase, en las que la tienen aparte de la de raza ({} si no): Ojo de cazador, Pelaje sagrado...
func pasiva_clase() -> Dictionary:
	return arbol().get("pasiva_clase", {})


## Habilidad por id, con "rama" (0..2) y "pos" (0..3) agregados.
func habilidad(id: String) -> Dictionary:
	var ramas: Array = arbol().get("ramas", [])
	for i in ramas.size():
		var lista: Array = ramas[i]["habilidades"]
		for j in lista.size():
			if lista[j]["id"] == id:
				var h: Dictionary = lista[j].duplicate()
				h["rama"] = i
				h["pos"] = j
				return h
	return {}


func rango(id: String) -> int:
	return int(rangos.get(id, 0))


## Árbol de talentos como el del WoW (herramientas/habilidades.py): la fila f de una rama se abre con
## PUNTOS_FILA·f puntos gastados en las filas de arriba de esa rama; "requiere" pide la de la flecha.
const PUNTOS_FILA := 5


func rango_max(id: String) -> int:
	return int(habilidad(id).get("rango_max", RANGO_MAX))


## Puntos gastados en la rama i, en las filas de arriba de `antes_de_fila` (-1: en toda la rama).
func puntos_en_rama(i: int, antes_de_fila := -1) -> int:
	var ramas: Array = arbol().get("ramas", [])
	if i < 0 or i >= ramas.size():
		return 0
	var n := 0
	for h in ramas[i]["habilidades"]:
		if antes_de_fila < 0 or int(h.get("fila", 0)) < antes_de_fila:
			n += rango(str(h["id"]))
	return n


## true si los rangos cumplen las reglas del árbol (filas y flechas). Si no (un árbol viejo con las reglas de
## antes), desde_diccionario devuelve todos los puntos.
func arbol_valido() -> bool:
	for id in rangos:
		var h := habilidad(str(id))
		if h.is_empty() or rango(str(id)) > rango_max(str(id)):
			return false
		if puntos_en_rama(int(h["rama"]), int(h.get("fila", 0))) < PUNTOS_FILA * int(h.get("fila", 0)):
			return false
		if str(h.get("requiere", "")) != "" and rango(str(h["requiere"])) <= 0:
			return false
	return true


## El árbol del Mago cambió de filas, no de identificadores. Conserva los talentos que
## satisfacen la nueva estructura; devuelve solo los que no pueden mantenerse.
func _migrar_arbol_mago() -> void:
	while not arbol_valido():
		var quitar_ids: Array[String] = []
		for id in rangos:
			var h := habilidad(str(id))
			if h.is_empty() or rango(str(id)) > rango_max(str(id)) or \
					puntos_en_rama(int(h["rama"]), int(h.get("fila", 0))) < PUNTOS_FILA * int(h.get("fila", 0)) or \
					(str(h.get("requiere", "")) != "" and rango(str(h["requiere"])) <= 0):
				quitar_ids.append(str(id))
		if quitar_ids.is_empty():
			break
		for id in quitar_ids:
			puntos_habilidad += rango(id)
			rangos.erase(id)
	activas = _slots(activas, SLOTS_ACTIVAS, "activa")
	_poner_pasivas()


## Devuelve todos los puntos de habilidad y vacía los slots.
func reiniciar_talentos() -> void:
	if prestada():
		return
	for id in rangos:
		puntos_habilidad += int(rangos[id])
	rangos = {}
	activas = ["", "", "", ""]
	pasivas = []
	cambio.emit()


func desbloqueada(id: String) -> bool:
	return rango(id) > 0


## "" si se puede desbloquear o subir de rango; si no, el motivo para mostrarlo en la UI.
func motivo_no_desbloquear(id: String) -> String:
	var h := habilidad(id)
	if h.is_empty():
		return "Esa habilidad no es de tu clase."
	if prestada():
		return "Las habilidades prestadas vienen listas."
	if rango(id) >= rango_max(id):
		return "Ya está en el rango máximo."
	var fila := int(h.get("fila", 0))
	var faltan := PUNTOS_FILA * fila - puntos_en_rama(int(h["rama"]), fila)
	if faltan > 0:
		return "Gasta %d punto%s más en %s." % [faltan, "" if faltan == 1 else "s", str(arbol()["ramas"][int(h["rama"])]["nombre"])]
	var req := str(h.get("requiere", ""))
	if req != "" and not desbloqueada(req):
		return "Primero aprende %s." % str(habilidad(req).get("nombre", ""))
	if puntos_habilidad <= 0:
		return "No tienes puntos de habilidad. Sube de nivel."
	return ""


## Desbloquea (rango 1) o sube un rango. Gasta 1 punto. Si es nueva y hay un slot libre del tipo, la equipa sola.
func desbloquear(id: String) -> bool:
	if motivo_no_desbloquear(id) != "":
		return false
	var es_nueva := not desbloqueada(id)
	rangos[id] = rango(id) + 1
	puntos_habilidad -= 1
	if es_nueva and habilidad(id)["tipo"] == "activa":       # mejoras y pasivas no van en slots: están siempre puestas
		var libre := activas.find("")
		if libre >= 0:
			activas[libre] = id
	_poner_pasivas()
	cambio.emit()
	return true


## Todas las pasivas aprendidas quedan puestas (ya no hay slots de pasivas).
func _poner_pasivas() -> void:
	pasivas = []
	for id in rangos:
		if str(habilidad(str(id)).get("tipo", "")) == "pasiva":
			pasivas.append(str(id))
	pasivas.sort()


## Pone una activa desbloqueada en un slot (0..3). Si ya estaba en otro slot, se cambian.
func equipar(id: String, slot: int) -> bool:
	if not desbloqueada(id) or habilidad(id)["tipo"] != "activa":
		return false
	var lista := activas
	if slot < 0 or slot >= lista.size():
		return false
	var antes := lista.find(id)
	if antes >= 0:
		lista[antes] = lista[slot]
	lista[slot] = id
	cambio.emit()
	return true


func quitar(tipo: String, slot: int) -> void:
	if tipo != "activa":
		return
	var lista := activas
	if slot >= 0 and slot < lista.size():
		lista[slot] = ""
		cambio.emit()


## Multiplicador de efecto por rango: 1.0, 1.15, 1.30, 1.45, 1.60 (activas y pasivas equipables); más lo que suman
## las mejoras del árbol que apuntan a esa habilidad ("danio": % por rango).
func mejora(id: String) -> float:
	var m := mejora_de_rango(rango(id))
	for t in _mejoras_de(id):
		m += float(t[0].get("danio", 0)) / 100.0 * float(t[1])
	return m


const MEJORA_POR_RANGO := 0.15


static func mejora_de_rango(r: int) -> float:
	return 1.0 + MEJORA_POR_RANGO * maxi(0, r - 1)


# ------------------------------------------------------------------ pasivas por rango

## Pasivas equipables: suben con el rango igual que las activas (+15 % por rango, ×1,6 en el rango 5).
## "v": sus números en el rango 1 (los mismos del texto de habilidades.json).
## "baja": los que bajan con el rango en vez de subir (esperas, hechizos que hay que juntar): base / mejora.
## "entero": los que se redondean (no hay medio hechizo).
## "t": cómo se ve el efecto en la ficha del panel, con {a}, {b}... por el valor del rango.
## Las de raza no tienen rango: van siempre igual. Peso pesado, Inamovible y Sigue el rastro no tienen número
## (sí o no), así que no están aquí: hacen lo mismo en cualquier rango.
const PASIVAS_RANGO := {
	"filo_del_leon": {"v": {"a": 12}, "t": "+{a}% daño crítico con el mandoble"},
	"piel_dura": {"v": {"a": 10}, "t": "+{a}% defensa"},
	"sangre_fria": {"v": {"a": 1}, "t": "cada crítico: -{a} s de enfriamiento"},
	"llama_viva": {"v": {"a": 15}, "t": "+{a}% daño de habilidades de fuego"},
	"conductor": {"v": {"a": 15}, "t": "+{a}% daño de habilidades eléctricas"},
	"brasas": {"v": {"a": 30}, "t": "habilidades de fuego: quema {a}% AP en 3 s"},
	"escarcha": {"v": {"a": 10}, "t": "+{a} puntos de probabilidad de congelar con habilidades"},
	"sobrecarga": {"v": {"a": 5}, "baja": ["a"], "entero": ["a"], "t": "cada {a} hechizos, el siguiente gratis"},
	"carcaj_ligero": {"v": {"a": 10}, "t": "+{a}% velocidad de ataque y movimiento"},
	"hijo_del_nilo": {"v": {"a": 2}, "t": "+{a}% de vida por enemigo derrotado"},
	"gracia": {"v": {"a": 20}, "t": "+{a}% curación a quien tiene poca vida"},
	"aura_serena": {"v": {"a": 8}, "t": "aliados cerca: +{a}% defensa"},
	"luz_que_pega": {"v": {"a": 8}, "t": "te curas {a}% del daño que haces"},
	"puntos_debiles": {"v": {"a": 20}, "t": "+{a}% daño por la espalda"},
	"pies_ligeros": {"v": {"a": 12}, "t": "+{a}% velocidad de movimiento"},
	"cuerpo_templado": {"v": {"a": 10, "b": 10}, "t": "+{a}% vida y +{b}% defensa"},
	"filo_afilado": {"v": {"a": 10}, "t": "+{a}% de crítico con la katana"},
	"honor": {"v": {"a": 20}, "t": "+{a}% daño con menos de 30% de vida"},
	"mente_en_calma": {"v": {"a": 8}, "baja": ["a"], "t": "crítico seguro tras {a} s sin daño"},
	"bloqueo": {"v": {"a": 20}, "t": "{a}% de bloquear la mitad de un golpe"},
	"puerta_maciza": {"v": {"a": 50}, "t": "suma el {a}% de tu defensa a los golpes con la puerta"},
	"fe": {"v": {"a": 6, "b": 12}, "t": "+{a}% vida; {b}% más daño a la Oscuridad y {b}% menos de ella"},
	"raices": {"v": {"a": 3}, "t": "tus tótems duran {a} s más"},
	"corriente": {"v": {"a": 10}, "t": "al curar, +{a}% velocidad 3 s"},
	"hermano_del_bosque": {"v": {"a": 10}, "t": "+{a}% daño de naturaleza"},
	"oscuridad_profunda": {"v": {"a": 15}, "t": "+{a}% crítico con hechizos de sombra"},
	"contagio": {"v": {"a": 15}, "t": "{a}% de petrificar en cada tic"},
	"vinculo_de_almas": {"v": {"a": 10}, "t": "te curas {a}% del daño mágico"},
	"ojo_de_rastreador": {"v": {"a": 15}, "t": "+{a}% daño a marcados"},
	"filo_dentado": {"v": {"a": 10}, "t": "el enemigo queda {a}% más débil 3 s"},
	"mientras_mas_duele": {"v": {"a": 40}, "t": "hasta +{a}% daño con poca vida"},
	"duro_de_roer": {"v": {"a": 12}, "t": "+{a}% vida máxima"},
	"formacion": {"v": {"a": 3, "b": 15}, "t": "+{a}% defensa por aliado (hasta +{b}%)"},
	"disciplina": {"v": {"a": 15}, "t": "-{a}% espera de Silbato y Persecución"},
	"veneno_concentrado": {"v": {"a": 25}, "t": "el estallido de 5 marcas hace +{a}%"},
	"golpe_al_indefenso": {"v": {"a": 15}, "t": "+{a}% daño a enemigos con control"},
	"sombra_veloz": {"v": {"a": 20}, "t": "+{a}% velocidad 3 s tras Sombra"},
	"mano_firme": {"v": {"a": 15}, "t": "+{a}% de crítico tras 2 s quieto"},
	"gato_de_la_noche": {"v": {"a": 10, "b": 10}, "t": "de noche: +{a}% velocidad y +{b}% crítico"},
	"manos_rapidas": {"v": {"a": 15}, "t": "+{a}% de oro y de botín"},
	"combo": {"v": {"a": 3, "b": 30}, "t": "cada golpe seguido +{a}% daño (hasta +{b}%)"},
	"cazador_astuto": {"v": {"a": 15}, "t": "+{a}% velocidad de ataque con las pistolas"},   # Gatillo fácil (Beagle)
	"alcance": {"v": {"a": 1}, "t": "la lanza llega {a} bloques más lejos"},
}


## Nombre corto de una pasiva ("siames__pies_ligeros" -> "pies_ligeros").
static func slug_pasiva(id: String) -> String:
	return id.get_slice("__", 1) if id.contains("__") else id


## Número {clave} de una pasiva en el rango r (0 si la pasiva no lo tiene).
static func valor_pasiva_en(slug: String, r: int, clave := "a") -> float:
	var p: Dictionary = PASIVAS_RANGO.get(slug, {})
	var v: Dictionary = p.get("v", {})
	if not v.has(clave):
		return 0.0
	var m := mejora_de_rango(maxi(1, r))
	var x := float(v[clave]) / m if clave in p.get("baja", []) else float(v[clave]) * m
	return roundf(x) if clave in p.get("entero", []) else x


## Número {clave} de la pasiva equipada con ese nombre, según su rango; 0 si no está puesta en un slot.
func pasiva(slug: String, clave := "a") -> float:
	for id in pasivas:
		if str(id).ends_with("__" + slug):
			return valor_pasiva_en(slug, rango(str(id)), clave)
	return 0.0


## Texto del efecto de una pasiva en el rango r ("+13,8% velocidad de movimiento"); "" si no sube con el rango.
static func texto_pasiva_en(id: String, r: int) -> String:
	var slug := slug_pasiva(id)
	var p: Dictionary = PASIVAS_RANGO.get(slug, {})
	if p.is_empty():
		return ""
	var t := str(p["t"])
	for k in p["v"]:
		t = t.replace("{%s}" % k, numero_corto(valor_pasiva_en(slug, r, k)))
	return t


## 13.8 -> "13,8"; 12.0 -> "12"; 0.46 -> "0,46" (un decimal, dos bajo 1 para que se note el cambio; coma decimal).
static func numero_corto(x: float) -> String:
	var dec := 2 if absf(x) < 1.0 else 1
	var f := pow(10.0, dec)
	var r := roundf(x * f) / f
	if is_equal_approx(r, roundf(r)):
		return str(int(roundf(r)))
	var t := ("%." + str(dec) + "f") % r
	if dec == 2 and t.ends_with("0"):
		t = t.left(-1)
	return t.replace(".", ",")


## Segundos que las mejoras le quitan (negativo) al enfriamiento de la habilidad.
func enfriamiento_extra(id: String) -> float:
	var s := 0.0
	for t in _mejoras_de(id):
		s += float(t[0].get("enfriamiento", 0)) * float(t[1])
	return s


## [[datos de la mejora, rango], ...] de las mejoras aprendidas que apuntan a la habilidad `id`.
func _mejoras_de(id: String) -> Array:
	var r := []
	for t in rangos:
		var h := habilidad(str(t))
		if str(h.get("tipo", "")) == "mejora" and str(h.get("mejora", {}).get("habilidad", "")) == id:
			r.append([h["mejora"], int(rangos[t])])
	return r


# ------------------------------------------------------------------ guardar / cargar

func a_diccionario() -> Dictionary:
	var d := _a_diccionario()
	if clase_id != "":
		d["clase"] = clase_id
	if jurada:
		d["jurada"] = true
	if prestada():
		d["propio"] = propio.duplicate(true)
	return d


func _a_diccionario() -> Dictionary:
	return {
		"nivel": nivel, "exp": experiencia, "puntos_stat": puntos_stat, "puntos_habilidad": puntos_habilidad,
		"stats": stats.duplicate(), "rangos": rangos.duplicate(),
		"activas": activas.duplicate(), "pasivas": pasivas.duplicate(),
		"equipo": equipo.duplicate(), "inventario": inventario.duplicate(), "bolsa": bolsa.duplicate(),
		"monturas": monturas.duplicate(), "montura": montura, "barras": barras.duplicate(),
	}


func desde_diccionario(d: Dictionary) -> void:
	if d.is_empty():
		return
	nivel = clampi(int(d.get("nivel", 1)), 1, NIVEL_MAX)
	experiencia = maxi(0, int(d.get("exp", 0)))
	var era := casa()
	clase_id = str(d.get("clase", "")) if str(d.get("clase", "")) in Clases.de_raza(raza) else ""
	jurada = clase_id != "" and d.get("jurada") == true
	propio = _propio_de(d.get("propio"))
	puntos_stat = maxi(0, int(d.get("puntos_stat", 0)))
	puntos_habilidad = maxi(0, int(d.get("puntos_habilidad", 0)))
	var st: Dictionary = d.get("stats", {})
	var de_antes := false                     # stats de antes de las 6 nuevas (dic 2026): se devuelven todos los puntos
	for s in st:
		if not str(s) in STATS:
			de_antes = true
	for s in STATS:
		stats[s] = 0 if de_antes else clampi(int(st.get(s, 0)), 0, tope_puntos())
		puntos_stat += 0 if de_antes else maxi(0, int(st.get(s, 0)) - tope_puntos())       # lo que pase del tope vuelve a los libres
	if de_antes:
		for s in st:
			puntos_stat += maxi(0, int(st[s]))
	if nivel > 1 and puntos_stat + puntos_puestos() == nivel - 1:      # de cuando se ganaba 1 punto por nivel (hasta dic 2026): recibe todos
		for s in STATS:                                                # los de ahora, libres y sin costo. El servidor hace lo mismo.
			stats[s] = 0
		puntos_stat = puntos_de_nivel(nivel)
	rangos = {}
	var rg: Dictionary = d.get("rangos", {})
	for id in rg:
		if not habilidad(str(id)).is_empty():
			rangos[str(id)] = clampi(int(rg[id]), 1, RANGO_MAX)    # si pasa del máximo de su tipo, arbol_valido lo ve
		else:
			# habilidad que ya no existe (el Labrador pasó de Lanzador de huesos a Brujo): se devuelven sus puntos
			puntos_habilidad += clampi(int(rg[id]), 0, RANGO_MAX)
	activas = _slots(d.get("activas", []), SLOTS_ACTIVAS, "activa")
	if not arbol_valido():
		if casa() == "esfinge":
			_migrar_arbol_mago()
		else:
			reiniciar_talentos()
	_poner_pasivas()
	equipo = {}
	var eq = d.get("equipo", {})
	if not eq is Dictionary:
		eq = {}
	for slot in eq:
		var o := objeto(str(eq[slot]))
		if not o.is_empty() and compatible(str(o["slot"]), str(slot)) and casa() in o.get("razas", []):
			equipo[str(slot)] = _limpiar_cartas(str(eq[slot]))
	inventario = []
	for id in d.get("inventario", []):
		if not objeto(str(id)).is_empty() and inventario.size() < INVENTARIO_MAX:
			inventario.append(_limpiar_cartas(str(id)))
	bolsa = {}
	var bl = d.get("bolsa", {})
	if not bl is Dictionary:           # el servidor puede mandar una bolsa vacía como lista
		bl = {}
	for id in bl:
		var n := clampi(int(bl[id]), 0, int(forja().get("pila_max", 999)))
		if n > 0 and not cosa(str(id)).is_empty():
			bolsa[str(id)] = n
	monturas = []
	var mo = d.get("monturas", [])
	for id in (mo if mo is Array else []):
		if not montura_datos(str(id)).is_empty() and not str(id) in monturas:
			monturas.append(str(id))
	montura = str(d.get("montura", ""))
	if not montura in monturas:
		montura = "" if monturas.is_empty() else str(monturas[0])
	barras = {}
	var ba = d.get("barras", {})
	if ba is Dictionary:                # vacía puede llegar del servidor como lista
		for id in ba:
			var v := int(ba[id])
			if v > 0 and v < BARRA_LLENA and not carta("carta_" + str(id)).is_empty():
				barras[str(id)] = v
	if casa() != era:                                       # el servidor le cambió la clase: también su ropa y su arma
		clase_cambiada.emit()
		equipo_cambiado.emit()


## Lo suyo mientras prueba una clase (viene del guardado o del servidor, que puede mandar un diccionario vacío como lista).
static func _propio_de(p) -> Dictionary:
	if not p is Dictionary or p.is_empty():
		return {}
	var r := {"nivel": int(p.get("nivel", 1)), "clase": str(p.get("clase", "")), "puntos_stat": int(p.get("puntos_stat", 0)), "puntos_habilidad": int(p.get("puntos_habilidad", 0))}
	for k in ["stats", "rangos", "equipo"]:
		r[k] = (p[k] as Dictionary).duplicate() if p.get(k) is Dictionary else {}
	r["activas"] = (p["activas"] as Array).duplicate() if p.get("activas") is Array else ["", "", "", ""]
	return r


## Deja el refinado y solo las cartas que existen y caben en la pieza.
static func _limpiar_cartas(pieza: String) -> String:
	var r := armar_pieza(base_de(pieza), refinado_de(pieza), [])
	for c in cartas_de(pieza):
		if motivo_no_carta(r, str(c)) == "":
			r += "|" + str(c)
	return r


func _slots(guardado: Array, n: int, tipo: String) -> Array:
	var r := []
	for i in n:
		var id := str(guardado[i]) if i < guardado.size() else ""
		r.append(id if desbloqueada(id) and habilidad(id).get("tipo", "") == tipo else "")
	return r
