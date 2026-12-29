class_name GolpeMagico
extends RefCounted
## Golpe básico de las clases de magia (Mago, Brujo, Clérigo y Chamán) con su arma puesta: bastón, báculo o tótem. Pedido del dueño, 27 dic 2026.
##   - Suma solo una parte de su poder (parte_poder, %) y pega más lento que los demás (cadencia).
##   - Lleva el elemento de la última habilidad que usó. Antes de la primera, el de la rama donde puso más puntos (Progresion.elemento_inicial).
##   - Cada elemento tiene una probabilidad de dejar su estado. Los que hacen daño (quemado, veneno) quitan "valor" % de ese golpe en total.
##   - Congelado, paralizado, aturdido, petrificado y enredado (raíces del Chamán) no se encadenan: después de uno, a ese objetivo ningún golpe básico lo vuelve a controlar
##     por inmune_s segundos (Estados.control_de_golpe). Entre jugadores lo revisa además el servidor (P.estado_pvp).
## TODOS los números están en un solo lugar: juego/datos/habilidades.json → reglas → golpe_magico. Los leen el juego y el servidor.

const ElementosG := preload("res://juego3d/combate/elementos.gd")
const ARMAS := ["baston", "totem", "baculo"]
## Cómo se llama el golpe y sus colores [principal, claro, oscuro] por elemento.
const ASPECTO := {
	"fuego": ["fuego", Color8(255, 120, 40), Color8(255, 210, 90), Color8(200, 50, 20)],
	"agua": ["hielo", Color8(120, 205, 255), Color8(236, 250, 255), Color8(60, 130, 220)],
	"electrico": ["rayo", Color8(255, 226, 70), Color8(255, 255, 225), Color8(240, 170, 30)],
	"oscuridad": ["veneno", Color8(120, 50, 170), Color8(110, 255, 140), Color8(40, 24, 56)],
	"naturaleza": ["piedra", Color8(150, 140, 124), Color8(206, 198, 180), Color8(96, 84, 68)],
	"luz": ["luz", Color8(255, 236, 120), Color8(255, 255, 230), Color8(255, 196, 70)],
}


static func tabla() -> Dictionary:
	return Progresion.datos().get("reglas", {}).get("golpe_magico", {})


## {elemento: {estado, prob, s, valor}} de esa clase; {} si no es de magia.
static func de_clase(clase: String) -> Dictionary:
	return tabla().get("clases", {}).get(clase, {})


static func parte_poder() -> float:
	return float(tabla().get("parte_poder", 40)) / 100.0


static func cadencia() -> float:
	return float(tabla().get("cadencia", 1.3))


static func inmune_s() -> float:
	return float(tabla().get("inmune_s", 6))


## "tierra" -> "naturaleza", "hielo" -> "agua": como en elementos.gd.
static func normal(elemento: String) -> String:
	return str(ElementosG.PARTE_DE.get(elemento, elemento))


## Cómo se llama en pantalla: "hielo", "rayo"... El Chamán pega con agua y naturaleza donde el Mago tiene hielo y el Brujo, piedra. El del Mastín
## tibetano, además, con tierra y con sombra.
static func nombre(elemento: String, clase := "") -> String:
	if clase == "Chamán" and elemento in ["naturaleza", "oscuridad"]:
		return "tierra" if elemento == "naturaleza" else "sombra"
	if clase.begins_with("Chamán") and elemento in ["agua", "naturaleza"]:
		return elemento
	return str(ASPECTO.get(elemento, [elemento])[0])


static func color(elemento: String) -> Color:
	return ASPECTO[elemento][1] if ASPECTO.has(elemento) else Color.WHITE


## El golpe entró con `danio` (ya con su crítico y sus cartas, antes de las defensas del otro): ¿deja su estado?
static func tras_golpe(quien: Node3D, obj: Node3D, danio: int, elemento: String, clase: String) -> void:
	var d: Dictionary = de_clase(clase).get(elemento, {})
	if d.is_empty() or obj == null or not is_instance_valid(obj) or obj.get("ko") == true:
		return
	if randf() * 100.0 >= float(d.get("prob", 0)):
		return
	var tipo := str(d.get("estado", ""))
	if tipo in Estados.CONTROL:
		Estados.de(obj).control_de_golpe(tipo, float(d.get("s", 0.5)), quien)
	else:
		Estados.de(obj).aplicar(tipo, float(d.get("s", 3)), float(d.get("valor", 0)) / 100.0 * danio, quien.global_position, quien)


## "Fuego: 25% quema", una línea por elemento: para la pantalla de habilidades.
static func texto(clase: String) -> String:
	const HACE := {"quemado": "quema", "congelado": "congela", "paralizado": "paraliza", "veneno": "envenena", "petrificado": "petrifica",
			"aturdido": "aturde", "enredado": "enreda", "frenado": "frena", "debilitado": "debilita"}
	var t: Array[String] = []
	var c := de_clase(clase)
	for e in c:
		t.append("%s: %d%% %s" % [nombre(e, clase).capitalize(), int(c[e]["prob"]), HACE.get(str(c[e]["estado"]), str(c[e]["estado"]))])
	return "\n".join(t)
