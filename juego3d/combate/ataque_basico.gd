class_name AtaqueBasico
extends RefCounted
## Ataque básico según el arma de la raza (herramientas/personajes_v2.py: RAZAS[...]["arma"]).
## Cuerpo a cuerpo: mandoble, maza, hachas, katana, dagas, puños y piolet (1,6 bloques); lanza 2,6.
## SAMURÁI (Gato rubio): katana; cada 4.º golpe seguido al mismo enemigo es un corte limpio (juego3d/habilidades/samurai.gd).
## A distancia, con un proyectil de vóxeles que vuela y hace el daño al llegar:
##   arco (Mau) 9 bloques: flecha.
##   BEAGLE: arma que cambia de forma con la rama de la última habilidad (jugador3d.modo_arma):
##     escopeta (id "ballesta") 4,5 bloques, ×1,5 de daño y los perdigones abren en cono (todos los del cono, igual);
##     dos Desert Eagle ("pistolas") 7,5 bloques, una bala por mano (dos armas: 2 × 60%), ritmo normal;
##     fusil de francotirador ("rifle") 13 bloques, ×2,3 de daño pero ataca 1,8 veces más lento.
##   bastón 8 (Esfinge, Angora), tótem 7 (Golden) y báculo 7 (Labrador brujo): pegan más lento y con el elemento de la última habilidad
##     que usaron (golpe_magico.gd): bolita de fuego, astilla de hielo, rayo, rayito de luz, orbe de sombra, roca o espíritu del bosque.
## Sin arma equipada todos atacan con ZARPAZO: cuerpo a cuerpo (1,6 bloques), tres rasguños blancos.
## Los de dos armas (Gato negro, Siamés, Rottweiler, y el Ninja) hacen ZARPAZO_DOBLE: una mano y luego la otra.
## NINJA (Husky): arma doble shuriken + ninjatō con cambio automático (juego3d/habilidades/ninja.gd): busca objetivos
##   hasta el alcance del shuriken (5,4 = 60% del arco); si está a distancia de espada pega con el ninjatō, si no
##   lanza un shuriken.
## Se pide con la "raza" especial "zarpazo" (jugador3d.raza_ataque(), jugador_remoto._raza_ataque()).
## El proyectil lleva el color de la rareza del arma (filo / gema): superior azul, épico violeta brillante,
## legendario dorado con chispitas. El servidor valida el mismo alcance (servidor/modulos/gatos_vs_perros.lua).

const RecetasMau := preload("res://juego3d/habilidades/recetas_mau.gd")
const RecetasEsfinge := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const RecetasAngora := preload("res://juego3d/habilidades/recetas_angora_clerigo.gd")
const RecetasLabrador := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")
const RecetasBeagle := preload("res://juego3d/habilidades/recetas_beagle_rastreador.gd")

const ARMA := {
	"gato_maine_coon": "mandoble", "gato_esfinge": "baston", "gato_mau_egipcio": "arco", "gato_angora": "baston",
	"gato_gato_negro": "dagas", "gato_siames": "punos", "gato_gato_rubio": "katana",
	"perro_mastin_tibetano": "maza_escudo", "perro_golden_retriever": "totem", "perro_labrador": "baculo",
	"perro_beagle": "ballesta", "perro_rottweiler": "hachas", "perro_pastor_aleman": "lanza_escudo",
	"perro_husky_siberiano": "ninja",
	"perro_beagle_pistolas": "pistolas", "perro_beagle_rifle": "rifle",     # el arma del Beagle cambia de forma
	"zarpazo": "zarpazo", "zarpazo_doble": "zarpazo_doble",
}
## Escopeta y fusil del Beagle: cuánto más pegan y cuánto más lento atacan (el servidor usa lo mismo).
const MULT_DANIO := {"ballesta": 1.5, "rifle": 2.3}
const CADENCIA := {"rifle": 1.8}
const DEL_GOLDEN := "res://juego3d/habilidades/recetas_golden_clases.gd"
const DE_LA_GOLDEN := "res://juego3d/habilidades/recetas_golden_hembra_clases.gd"
const DEL_LABRADOR := "res://juego3d/habilidades/recetas_labrador_luna.gd"
const DEL_LABRADOR_CLASES := "res://juego3d/habilidades/recetas_labrador_luna_clases.gd"
const DEL_HUSKY := "res://juego3d/habilidades/recetas_husky.gd"
const DEL_HUSKY_CLASES := "res://juego3d/habilidades/recetas_husky_clases.gd"
const ZARPAZO := "zarpazo"
const ZARPAZO_DOBLE := "zarpazo_doble"     # los de dos armas rasguñan con una mano y luego con la otra
const ALCANCE_CUERPO := 1.6
const ALCANCE := {"arco": 9.0, "ballesta": 4.5, "pistolas": 7.5, "rifle": 13.0, "baston": 8.0, "totem": 7.0, "baculo": 7.0, "lanza_escudo": 2.6, "ninja": 5.4}
const A_DISTANCIA := ["arco", "ballesta", "pistolas", "rifle", "baston", "totem", "baculo"]
## Dos armas (Gato negro, Siamés, Rottweiler): dos golpes por ataque, derecho (ataque1) e izquierdo (ataque2),
## cada uno con DANIO_DOS_ARMAS del daño normal y su propio crítico.
const DOS_ARMAS := ["dagas", "punos", "hachas", "zarpazo_doble", "pistolas"]
const DANIO_DOS_ARMAS := 0.6
const RAPIDEZ := {"ninja": 15.0, "arco": 12.0, "ballesta": 26.0, "pistolas": 24.0, "rifle": 45.0, "baston": 11.0, "totem": 9.0, "baculo": 10.0}   # bloques/s: que se alcancen a ver

# color del filo / gema por rareza (herramientas/equipo.py: PALETA_ARMA y G_EPI, G_EPI2, G_LEG, ORO)
const RAREZA := {
	"superior": [Color8(130, 200, 255), Color8(214, 226, 240)],
	"epico": [Color8(214, 130, 255), Color8(255, 196, 255)],
	"legendario": [Color8(255, 236, 150), Color8(246, 198, 72)],
}
# color propio de cada proyectil con el arma normal
const NORMAL := {
	"arco": [Color8(190, 192, 198), Color8(150, 150, 158)], "ballesta": [Color8(96, 98, 106), Color8(150, 150, 158)],
	"pistolas": [Color8(246, 198, 72), Color8(255, 236, 170)], "rifle": [Color8(255, 236, 170), Color8(246, 198, 72)],
	"gato_esfinge": [Color8(255, 120, 40), Color8(255, 200, 80)], "gato_angora": [Color8(255, 236, 120), Color8(255, 255, 220)],
	"totem": [Color8(120, 240, 140), Color8(200, 255, 210)], "baculo": [Color8(120, 50, 170), Color8(110, 255, 140)],
}
const MADERA := Color8(130, 86, 48)


## Sonido del golpe que entra según el arma (juego/audio/efectos).
const IMPACTO := {
	"mandoble": "impacto_corte", "dagas": "impacto_corte", "hachas": "impacto_corte", "lanza_escudo": "impacto_corte",
	"piolet": "impacto_corte", "katana": "impacto_corte", "garrote": "impacto_contundente", "maza_escudo": "impacto_contundente",
	"punos": "impacto_contundente", "arco": "impacto_flecha",
	"ballesta": "impacto_contundente", "pistolas": "impacto_contundente", "rifle": "impacto_contundente", "baston": "impacto_magia", "totem": "impacto_magia", "baculo": "impacto_magia",
	"zarpazo": "impacto_corte", "zarpazo_doble": "impacto_corte", "ninja": "impacto_corte",
}


## Tres rasguños blancos delante de `pos`, cruzados en diagonal (el ataque sin arma).
static func efecto_zarpazo(padre: Node, pos: Vector3, frente: Vector3) -> void:
	var f := Vector3(frente.x, 0.0, frente.z).normalized()
	if f == Vector3.ZERO:
		f = Vector3.FORWARD
	var lado := f.cross(Vector3.UP).normalized()
	for i in 3:
		var o := lado * (float(i) - 1.0) * 0.18 - f * 0.05
		var a := pos + o + lado * 0.28 + Vector3(0, 0.32, 0)
		var b := pos + o - lado * 0.28 - Vector3(0, 0.32, 0)
		Kit.rayo(padre, a, b, [Color.WHITE, Color(1, 0.92, 0.85), Color(1, 0.75, 0.7)], 0.0, 0.22, 0.07, 8.0)


static func sonido_impacto(raza: String) -> String:
	return str(IMPACTO.get(arma(raza), "impacto"))


static func arma(raza: String) -> String:
	return ARMA.get(raza, "mandoble")


## La "raza" del ataque con la forma del arma: ("perro_beagle", "rifle") -> "perro_beagle_rifle".
static func raza_con_modo(raza: String, modo: String) -> String:
	return raza + "_" + modo if modo != "" and ARMA.has(raza + "_" + modo) else raza


static func mult_danio(raza: String) -> float:
	return float(MULT_DANIO.get(arma(raza), 1.0))


static func cadencia(raza: String) -> float:
	if magica(raza):
		return GolpeMagico.cadencia()
	return float(CADENCIA.get(arma(raza), 1.0))


## Bastón, tótem y báculo: el golpe lleva un elemento (golpe_magico.gd).
static func magica(raza: String) -> bool:
	return arma(raza) in GolpeMagico.ARMAS


static func alcance(raza: String) -> float:
	return float(ALCANCE.get(arma(raza), ALCANCE_CUERPO))


static func dos_armas(raza: String) -> bool:
	return arma(raza) in DOS_ARMAS


static func a_distancia(raza: String) -> bool:
	return arma(raza) in A_DISTANCIA


## Colores del proyectil: [principal, secundario].
static func colores(raza: String, rareza: String) -> Array:
	if RAREZA.has(rareza):
		return RAREZA[rareza]
	var a := arma(raza)
	return NORMAL.get(raza, NORMAL.get(a, [Color.WHITE, Color.WHITE]))


## Lanza el proyectil del arma de `raza` de `desde` a `hasta`; al_llegar se llama cuando llega (ahí entra el daño).
## Devuelve lo que tarda en llegar. elemento: el del golpe, en las armas de magia. quien: el que dispara, si se lo está viendo.
static func disparar(padre: Node, raza: String, rareza: String, desde: Vector3, hasta: Vector3,
		al_llegar: Callable = Callable(), elemento := "", quien: Node3D = null) -> float:
	if quien != null and load(DEL_GOLDEN).es_el(quien):                      # el Golden Retriever con esqueleto lo dibuja con lo suyo, desde la boca del cañón o la punta del bastón
		var ya: float = load(DEL_GOLDEN).basico(padre, quien, arma(raza), desde, hasta, float(RAPIDEZ.get(arma(raza), 16.0)), RAREZA.get(rareza, []), al_llegar, elemento)
		if ya >= 0.0:
			return ya
	if quien != null and load(DE_LA_GOLDEN).es_ella(quien):                  # y la hembra, con lo de ella
		var ya: float = load(DE_LA_GOLDEN).basico(padre, quien, arma(raza), desde, hasta, float(RAPIDEZ.get(arma(raza), 16.0)), RAREZA.get(rareza, []), al_llegar, elemento)
		if ya >= 0.0:
			return ya
	if quien != null and load(DEL_LABRADOR).es_el(quien):                    # el Labrador macho: de Brujo, un pedazo de noche; de Chamán, la raspa o un hongo; de Rastreador, galletas
		var ya: float = load(DEL_LABRADOR if quien.vivo.clase == "" else DEL_LABRADOR_CLASES).basico(padre, quien, arma(raza), desde, hasta, float(RAPIDEZ.get(arma(raza), 16.0)), RAREZA.get(rareza, []), al_llegar, elemento)
		if ya >= 0.0:
			return ya
	if quien != null and load(DEL_HUSKY).es_husky(quien):                    # el Husky siberiano con esqueleto: de Ninja, un copo; de Brujo, un secreto
		var ya: float = -1.0
		if arma(raza) == "ninja":
			ya = load(DEL_HUSKY).basico(padre, quien, desde, hasta, float(RAPIDEZ["ninja"]), RAREZA.get(rareza, []), al_llegar)
		elif load(DEL_HUSKY_CLASES).es_el(quien):
			ya = load(DEL_HUSKY_CLASES).basico(padre, quien, arma(raza), desde, hasta, float(RAPIDEZ.get(arma(raza), 16.0)), RAREZA.get(rareza, []), al_llegar, elemento)
		if ya >= 0.0:
			return ya
	if raza == "gato_esfinge" and quien != null and quien.get("vivo") != null and is_instance_valid(quien.vivo):      # el Esfinge con esqueleto: de su bastón, a la misma velocidad
		var dist := desde.distance_to(hasta)
		var va := 40.0 if elemento == "electrico" else float(RAPIDEZ["baston"]) * (1.25 if elemento == "agua" else 1.0)
		return RecetasEsfinge.tiro(padre, quien, hasta, al_llegar, elemento, dist / va, rareza)
	if raza == "gato_angora" and RecetasAngora.es_el(quien):      # el Angora clérigo: una estrella de vidrio de su bastón, igual de rápida que el rayito de luz
		return RecetasAngora.tiro(padre, quien, hasta, al_llegar, desde.distance_to(hasta) / 40.0)
	if raza == "perro_labrador" and RecetasLabrador.es_el(quien):      # la Labradora bruja: un orbe de sombra (o una piedra) de la luna de su báculo, a la misma velocidad
		return RecetasLabrador.tiro(padre, quien, hasta, al_llegar, elemento, desde.distance_to(hasta) / float(RAPIDEZ["baculo"]))
	if raza.begins_with("perro_beagle") and RecetasBeagle.es_el(quien):      # el Beagle rastreador: desde la boca de su escopeta, de la pistola que toca o del rifle, a la misma velocidad
		var ya := RecetasBeagle.tiro(padre, quien, arma(raza), desde, hasta, desde.distance_to(hasta) / float(RAPIDEZ[arma(raza)]), al_llegar)
		if ya >= 0.0:
			return ya
	if arma(raza) == "arco" and quien != null and is_instance_valid(quien.vivo):      # el Mau egipcio con esqueleto: la flecha sale de su arco y tarda lo mismo
		var tarda := maxf(0.05, desde.distance_to(hasta) / float(RAPIDEZ["arco"]))
		RecetasMau.tiro(padre, quien, hasta, tarda)
		if al_llegar.is_valid():
			Kit.animado(padre, hasta, tarda).al_final = func(_n) -> void: al_llegar.call()
		return tarda
	if magica(raza) and GolpeMagico.ASPECTO.has(elemento):
		return _disparar_elemento(padre, raza, rareza, desde, hasta, al_llegar, elemento)
	var a := arma(raza)
	var c := colores(raza, rareza)
	var leg := rareza == "legendario"
	var brillo: Array = [c[0], c[1]] + ([Color8(255, 255, 255)] if leg else [])
	var rapidez := float(RAPIDEZ.get(a, 16.0))
	var impacto := func() -> void:
		Kit.estallido(padre, hasta, brillo, 18 if leg else 10, 3.5, 0.45)
		if al_llegar.is_valid():
			al_llegar.call()
	match a:
		"ballesta":
			# escopeta: fogonazo y humo en la boca del cañón, y un puñado de perdigones que vuela rápido
			var dir := (hasta - desde).normalized()
			Kit.destello(padre, desde + dir * 0.2, Color8(255, 190, 80), 0.9, 0.12)
			Kit.estallido(padre, desde + dir * 0.25, [Color8(255, 230, 140), Color8(255, 150, 50)], 8, 3.0, 0.12, 0.08, 0.0, 0.1)
			Kit.estallido(padre, desde + dir * 0.3, [Color8(190, 190, 186), Color8(140, 140, 138)], 7, 1.2, 0.5, 0.12, -1.0, 0.4)
			var perdigones := []
			for p in [[0, 0, 0], [-2, 1, -1], [2, -1, -2], [-1, -2, 1], [1, 2, -1], [0, -1, -3]]:
				perdigones.append([p[0], p[1], p[2], 1, 1, 1, c[0] if (p[0] + p[1]) % 2 == 0 else c[1]])
			var nube := Kit.vox(perdigones, 0.07, false)
			var estela_p: Array = brillo if rareza in ["epico", "legendario"] else [Color8(200, 200, 196), Color8(150, 150, 150)]
			return Kit.proyectil(padre, nube, desde, hasta, rapidez, estela_p, impacto, 0.0, Vector3.ZERO, 0.07)
		"pistolas", "rifle":
			# bala con estela de luz: chica y rápida (pistola) o larga y muy rápida (fusil), con su fogonazo
			var dir := (hasta - desde).normalized()
			var rifle := a == "rifle"
			Kit.destello(padre, desde + dir * 0.2, Color8(255, 200, 90), 1.0 if rifle else 0.6, 0.1)
			Kit.estallido(padre, desde + dir * 0.25, [Color8(255, 230, 140), Color8(255, 150, 50)], 8 if rifle else 4,
					3.0, 0.1, 0.07, 0.0, 0.1)
			if rifle:
				Kit.estallido(padre, desde + dir * 0.3, [Color8(200, 200, 196), Color8(150, 150, 150)], 8, 1.0, 0.6, 0.12, -1.0, 0.3)
				Kit.rayo(padre, desde, hasta, [c[1], Color.WHITE], 0.0, 0.18, 0.04, 6.0)     # el trazo de la bala
			var bala := Kit.vox([[0, 0, 0, 1, 1, 4 if rifle else 2, c[0]], [0, 0, 4 if rifle else 2, 1, 1, 1, c[1]]], 0.07, false)
			return Kit.proyectil(padre, bala, desde, hasta, rapidez, [c[1], Color8(255, 255, 230)], impacto, 0.0, Vector3.ZERO, 0.05)
		"arco":
			var largo := 9 if a == "arco" else 6
			var cajas := [[0, 0, 0, 1, 1, largo, MADERA], [0, 0, largo, 1, 1, 2, c[0]]]
			cajas.append([-1, 0, largo, 3, 1, 1, c[1]])                  # punta ancha
			if a == "arco":
				cajas.append([-1, 0, 0, 1, 1, 2, Color8(220, 80, 60)])   # plumas
				cajas.append([1, 0, 0, 1, 1, 2, Color8(240, 240, 230)])
			else:
				cajas.append([-1, 0, 0, 3, 1, 1, Color8(90, 90, 96)])
			var m := Kit.vox(cajas, 0.13, false)              # flecha de ~1,4 bloques: se ve bien desde la cámara
			m.position = Vector3(0, 0, -largo * 0.065)
			var n := Node3D.new()
			n.add_child(m)
			var estela: Array = brillo if rareza in ["epico", "legendario"] else [Color8(250, 250, 245), Color8(200, 200, 205)]
			return Kit.proyectil(padre, n, desde, hasta, rapidez, estela,
					impacto, 0.6 if a == "arco" else 0.15, Vector3.ZERO, 0.1)
		"baston":
			if raza == "gato_angora":
				# rayito de luz casi instantáneo
				Kit.rayo(padre, desde, hasta, [c[0], c[1], Color.WHITE], 0.12, 0.3, 0.12)
				Kit.destello(padre, hasta, c[0], 0.9, 0.2)
				var t := desde.distance_to(hasta) / 40.0
				Kit.animado(padre, hasta, t).al_final = func(_n) -> void: impacto.call()
				return t
			var bola := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [0, 0, 1, 1, 1, 1, c[1]]], 0.08, true)
			return Kit.proyectil(padre, bola, desde, hasta, rapidez, [c[0], c[1], Color8(255, 200, 80)] + brillo, impacto,
					0.0, Vector3(4, 6, 0), 0.1)
		"ninja":
			# shuriken: estrella de cuatro puntas plateada que gira, con estela gris
			var acero: Color = c[0] if RAREZA.has(rareza) else Color8(200, 205, 215)
			var filo: Color = c[1] if RAREZA.has(rareza) else Color8(240, 242, 248)
			var estrella := Kit.vox([[-1, 0, -1, 3, 1, 3, Color8(70, 72, 80)], [-3, 0, 0, 2, 1, 1, acero], [2, 0, 0, 2, 1, 1, acero],
					[0, 0, -3, 1, 1, 2, acero], [0, 0, 2, 1, 1, 2, acero], [-4, 0, 0, 1, 1, 1, filo], [4, 0, 0, 1, 1, 1, filo],
					[0, 0, -4, 1, 1, 1, filo], [0, 0, 4, 1, 1, 1, filo]], 0.06, false)
			return Kit.proyectil(padre, estrella, desde, hasta, rapidez, [Color8(200, 200, 210), Color8(150, 150, 160)] + brillo,
					impacto, 0.1, Vector3(0, 22, 0), 0.07)
		"totem":
			var esp := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [-1, 0, 2, 1, 1, 1, c[1]], [1, 0, 2, 1, 1, 1, c[1]]], 0.08, true)
			return Kit.proyectil(padre, esp, desde, hasta, rapidez, [c[0], c[1]] + brillo, impacto, 0.4, Vector3(0, 3, 0), 0.1)
		"baculo":
			# orbe de sombra: cáscara morada (o del color de la rareza) con el centro verde y humo negro detrás
			var orbe := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [0, 0, 1, 1, 1, 1, Color8(110, 255, 140)],
					[0, 0, -2, 1, 1, 1, Color8(40, 20, 60)]], 0.08, true)
			return Kit.proyectil(padre, orbe, desde, hasta, rapidez,
					[Color8(40, 24, 56), Color8(120, 50, 170), Color8(110, 255, 140)] + brillo, impacto, 0.15, Vector3(5, 7, 0), 0.1)
	if al_llegar.is_valid():
		al_llegar.call()
	return 0.0


## El golpe de las clases de magia: cada elemento vuela con su forma. La rareza del arma se ve en la estela (superior azul, épico violeta,
## legendario dorado con chispitas); el elemento, en el proyectil.
static func _disparar_elemento(padre: Node, raza: String, rareza: String, desde: Vector3, hasta: Vector3, al_llegar: Callable, elemento: String) -> float:
	var c: Array = GolpeMagico.ASPECTO[elemento].slice(1)
	var de_rareza: Array = RAREZA.get(rareza, [])
	var leg := rareza == "legendario"
	var impacto := func() -> void:
		Kit.estallido(padre, hasta, c + de_rareza, 20 if leg else 13, 3.5, 0.45)
		if al_llegar.is_valid():
			al_llegar.call()
	var estela: Array = [c[0], c[1]] + de_rareza
	var rapidez := float(RAPIDEZ.get(arma(raza), 11.0))
	match elemento:
		"agua":
			if arma(raza) == "totem":
				# gota de agua redonda que cae en arco
				var gota := Kit.vox([[-1, -1, -1, 3, 3, 3, c[2]], [0, 0, 1, 1, 1, 2, c[0]], [-1, 1, 0, 1, 1, 1, c[1]]], 0.08, true)
				return Kit.proyectil(padre, gota, desde, hasta, rapidez, estela, impacto, 0.4, Vector3(0, 3, 0), 0.1)
			# astilla de hielo: larga y con punta, casi recta
			var hielo := Kit.vox([[-1, -1, -3, 3, 3, 4, c[2]], [-1, 0, 1, 3, 1, 2, c[0]], [0, -1, 1, 1, 3, 2, c[0]], [0, 0, 3, 1, 1, 3, c[1]], [-2, 0, -2, 1, 1, 2, c[1]],
					[2, 0, -1, 1, 1, 2, c[1]]], 0.075, true)
			return Kit.proyectil(padre, hielo, desde, hasta, rapidez * 1.25, estela, impacto, 0.0, Vector3(0, 0, 5), 0.09)
		"electrico", "luz":
			# casi instantáneos: el rayo va quebrado y con una rama; el de luz, derecho
			var luz := elemento == "luz"
			Kit.rayo(padre, desde, hasta, [c[0], c[1], Color.WHITE] + de_rareza, 0.12 if luz else 0.3, 0.3, 0.12 if luz else 0.13)
			if not luz:
				var medio := desde.lerp(hasta, 0.55)
				Kit.rayo(padre, medio, medio + (hasta - desde).normalized().rotated(Vector3.UP, 0.8) * 1.1 + Vector3(0, 0.5, 0), [c[0], c[2]], 0.2, 0.22, 0.09)
				Kit.destello(padre, desde, c[1], 0.7, 0.12)
			Kit.destello(padre, hasta, c[0], 1.0, 0.2)
			var t := desde.distance_to(hasta) / 40.0
			Kit.animado(padre, hasta, t).al_final = func(_n) -> void: impacto.call()
			return t
		"oscuridad":
			var orbe := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [0, 0, 1, 1, 1, 1, c[1]], [0, 0, -2, 1, 1, 1, c[2]]], 0.08, true)
			return Kit.proyectil(padre, orbe, desde, hasta, rapidez, [c[2], c[0], c[1]] + de_rareza, impacto, 0.15, Vector3(5, 7, 0), 0.1)
		"naturaleza":
			if arma(raza) == "totem":
				var esp := Kit.vox([[-1, -1, -1, 3, 3, 3, Color8(120, 240, 140)], [-1, 0, 2, 1, 1, 1, Color8(200, 255, 210)], [1, 0, 2, 1, 1, 1, Color8(200, 255, 210)]], 0.08, true)
				return Kit.proyectil(padre, esp, desde, hasta, rapidez, [Color8(120, 240, 140), Color8(200, 255, 210)] + de_rareza, impacto, 0.4, Vector3(0, 3, 0), 0.1)
			# roca despareja que rueda en el aire
			var roca := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [-2, 0, 0, 1, 1, 2, c[2]], [1, 1, -1, 1, 1, 2, c[1]], [0, -2, 0, 2, 1, 1, c[2]], [0, 0, 2, 1, 1, 1, c[1]]], 0.08, true)
			return Kit.proyectil(padre, roca, desde, hasta, rapidez, [c[0], c[2]] + de_rareza, impacto, 0.35, Vector3(7, 3, 2), 0.1)
	# fuego
	var bola := Kit.vox([[-1, -1, -1, 3, 3, 3, c[0]], [0, 0, 1, 1, 1, 1, c[1]], [-1, 1, -2, 1, 1, 1, c[2]], [1, -1, -2, 1, 1, 1, c[2]]], 0.08, true)
	return Kit.proyectil(padre, bola, desde, hasta, rapidez, [c[0], c[1], c[2]] + de_rareza, impacto, 0.0, Vector3(4, 6, 0), 0.1)


## La "raza" del ataque básico: la propia con arma; sin arma, zarpazo (doble si su clase usa dos armas).
static func raza_sin_arma(raza: String) -> String:
	return ZARPAZO_DOBLE if dos_armas(raza) or arma(raza) == "ninja" else ZARPAZO


static func es_zarpazo(r: String) -> bool:
	return r == ZARPAZO or r == ZARPAZO_DOBLE
