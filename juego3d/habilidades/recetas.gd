extends RefCounted
class_name Recetas
## Cómo se ve cada habilidad activa, compuesta con el Kit (juego3d/habilidades/kit.gd), siguiendo su campo
## "efecto" de juego/datos/habilidades.json. Una función por habilidad (nombre = parte del id tras "__").
## Recibe ctx (Lanzador.ejecutar): quien, desde, dir, punto, principal, aliado, destino, t_impacto, mec, escena,
## solo_visual. Puede dejar en ctx funciones que el motor llama en el momento justo:
##   al_golpe(obj)  al_saltar(desde, obj, n)  al_chocar(obj)  crear_invocacion(i) -> Node3D
##   golpe_invocacion(nodo, obj)  modelo_trampa / crear_trampa(k)  al_activar_trampa(pos, obj, modelo)
## Las recetas de los perros están en recetas_perros.gd.

const RecetasLeon := preload("res://juego3d/habilidades/recetas_leon.gd")
const RecetasGolden := preload("res://juego3d/habilidades/recetas_golden.gd")
const RecetasGoldenClases := preload("res://juego3d/habilidades/recetas_golden_clases.gd")
const RecetasGoldenHembra := preload("res://juego3d/habilidades/recetas_golden_hembra.gd")
const RecetasGoldenHembraClases := preload("res://juego3d/habilidades/recetas_golden_hembra_clases.gd")
const RecetasMau := preload("res://juego3d/habilidades/recetas_mau.gd")
const RecetasNegro := preload("res://juego3d/habilidades/recetas_negro.gd")
const RecetasNegroMonje := preload("res://juego3d/habilidades/recetas_negro_monje.gd")
const RecetasBobtail := preload("res://juego3d/habilidades/recetas_bobtail.gd")
const RecetasSiames := preload("res://juego3d/habilidades/recetas_siames.gd")
const RecetasHusky := preload("res://juego3d/habilidades/recetas_husky.gd")
const RecetasHuskyClases := preload("res://juego3d/habilidades/recetas_husky_clases.gd")
const RecetasEsfinge := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const RecetasAngora := preload("res://juego3d/habilidades/recetas_angora_clerigo.gd")
const RecetasLabrador := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")      # ella
const RecetasLabradorLuna := preload("res://juego3d/habilidades/recetas_labrador_luna.gd")      # y él, de Brujo
const RecetasLabradorLunaClases := preload("res://juego3d/habilidades/recetas_labrador_luna_clases.gd")      # y de Chamán o de Rastreador
const RecetasBrujo := preload("res://juego3d/habilidades/recetas_brujo.gd")
const RecetasBeagle := preload("res://juego3d/habilidades/recetas_beagle_rastreador.gd")
const RecetasMontana := preload("res://juego3d/habilidades/recetas_montana.gd")
const RecetasPaladin := preload("res://juego3d/habilidades/recetas_paladin.gd")
const RecetasYunta := preload("res://juego3d/habilidades/recetas_yunta.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Son := preload("res://juego3d/audio/son.gd")
static var _yo: Recetas = null

# colores por elemento (planos, como los personajes)
const BLANCO := Color(1, 1, 1)
const PLATA := [Color(0.86, 0.88, 0.93), Color(1, 1, 1), Color(0.7, 0.73, 0.8)]
const ORO := [Color(1.0, 0.82, 0.3), Color(1.0, 0.92, 0.55), Color(0.93, 0.7, 0.2)]
const FUEGO := [Color(1.0, 0.55, 0.12), Color(1.0, 0.82, 0.22), Color(0.95, 0.3, 0.1)]
const ROJOS := [Color(0.92, 0.2, 0.15), Color(0.75, 0.12, 0.1), Color(1.0, 0.4, 0.2)]
const HIELO := [Color(0.62, 0.88, 1.0), Color(0.85, 0.96, 1.0), Color(0.45, 0.75, 0.95)]
const RAYO := [Color(1.0, 0.95, 0.3), Color(1.0, 1.0, 0.7), Color(1.0, 0.85, 0.2)]
const AZUL_CHISPA := [Color(0.4, 0.65, 1.0), Color(0.7, 0.85, 1.0)]
const VIOLETA := [Color(0.6, 0.3, 0.85), Color(0.78, 0.5, 1.0), Color(0.45, 0.2, 0.7)]
const VIOLETA_OSC := [Color(0.38, 0.15, 0.55), Color(0.5, 0.22, 0.7), Color(0.28, 0.1, 0.42)]
const VERDE := [Color(0.35, 0.72, 0.3), Color(0.5, 0.85, 0.38), Color(0.25, 0.55, 0.22)]
const VERDE_CLARO := [Color(0.62, 0.95, 0.55), Color(0.78, 1.0, 0.68)]
const POLVO := [Color(0.78, 0.68, 0.52), Color(0.66, 0.56, 0.42), Color(0.86, 0.78, 0.64)]
const TIERRA := [Color(0.55, 0.38, 0.22), Color(0.42, 0.28, 0.16), Color(0.62, 0.46, 0.28)]
const GRISES := [Color(0.55, 0.55, 0.58), Color(0.7, 0.7, 0.72), Color(0.42, 0.42, 0.46)]
const HUMO := [Color(0.42, 0.4, 0.42), Color(0.55, 0.53, 0.55), Color(0.32, 0.3, 0.33)]
const NARANJA := [Color(1.0, 0.6, 0.2), Color(1.0, 0.72, 0.3), Color(0.95, 0.48, 0.12)]
const CELESTE := [Color(0.55, 0.85, 1.0), Color(0.75, 0.93, 1.0)]
const AZUL := [Color(0.3, 0.5, 1.0), Color(0.5, 0.7, 1.0), Color(0.22, 0.38, 0.9)]
const BEIGE := [Color(0.92, 0.84, 0.66), Color(0.85, 0.75, 0.55), Color(0.97, 0.9, 0.75)]

# glifos de pixel art (X = color principal, o = secundario, w = blanco, k = negro)
const G_CRUZ := [".X.", "XXX", ".X."]
const G_ESTRELLA := ["..X..", ".XXX.", "XXXXX", ".XXX.", "X...X"]
const G_CORAZON := [".X.X.", "XXXXX", "XXXXX", ".XXX.", "..X.."]
const G_MONEDA := [".XX.", "XooX", "XooX", ".XX."]
const G_EXCLAMA := ["X", "X", "X", ".", "X"]
const G_PREGUNTA := ["XXX", "..X", ".XX", ".X.", "...", ".X."]
const G_HOJA := [".XX", "XXX", "XX."]
const G_PLUMA := ["..X", ".XX", ".X.", "X.."]
const G_COPO := ["X.X", ".X.", "X.X"]
const G_CORONA := ["X.X.X", "XXXXX", "XoXoX", "XXXXX"]
const G_OJO := ["..XXXXX..", ".XwwwwwX.", "XwwoookwX", "XwwokkowX", "XwwoookwX", ".XwwwwwX.", "..XXXXX.."]
const G_PALMA := [".X.X.X.", ".X.X.X.", "XXXXXX.", "XXXXXXX", "XXXXXX.", ".XXXX..", ".XXXX.."]
const G_PUNO := [".XXXX", "XXXXX", "XXXXX", "XXXX.", ".XX.."]
const G_LEON := ["..ooooooo..", ".ooXXXXXoo.", "ooXXXXXXXoo", "oXkXXXXXkXo", "oXXXXXXXXXo", "oXXXwwwXXXo",
		"ooXXwkwXXoo", ".ooXwwwXoo.", "..oo.w.oo..", "...ooooo..."]
const G_TREBOL := [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "XXXXXXX", "XXX.XXX", ".X.o.X.", "...o...", "..o...."]
const G_PEZ := ["..XXX..X", ".XXXXXXX", "XkXXXXX.", ".XXXXXXX", "..XXX..X"]
const G_POW := ["XXX..XX..X...X", "X..X.X..X.X...X", "XXX.X..X.X.X.X", "X...X..X.X.X.X", "X....XX...X.X."]
const G_NOTA := ["..XX", "..X.", "..X.", "XXX.", "XX.."]
const G_ALA := ["....XX", "...XXX", "..XXXX", ".XXXXX", "XXXXX.", "XXXX..", "XX...."]
const G_GATO_SUERTE := ["X.....X.", "XX...XX.", "XXXXXXX.", "XkXXXkX.", "XXXoXXX.", "XXXXXXX.", ".XXXXX..",
		"XXoXXXX.", "XXXXXXX.", ".XX.XX.."]
const G_GATO_SUERTE_2 := ["X.....X.X", "XX...XXXX", "XXXXXXX.X", "XkXXXkX..", "XXXoXXX..", "XXXXXXX..",
		".XXXXX...", "XXoXXXX..", "XXXXXXX..", ".XX.XX..."]


# ------------------------------------------------------------------ entrada

## ¿Esta habilidad la hace alguien con esqueleto (personaje_vivo.gd) que tiene su propia versión? Las del Paladín son las mismas para todos los modelos.
static func con_esqueleto(id: String, quien) -> bool:
	if RecetasBrujo.tiene(id, quien):
		return true
	if RecetasPaladin.tiene(id):
		return true
	if RecetasLabradorLuna.tiene(id, quien) or RecetasLabradorLunaClases.tiene(id, quien) or RecetasGoldenClases.tiene(id, quien) or RecetasGoldenHembraClases.tiene(id, quien) or RecetasNegroMonje.tiene(id, quien) or RecetasBobtail.tiene(id, quien) or RecetasSiames.tiene(id, quien) or RecetasAngora.tiene(id, quien) or RecetasLabrador.tiene(id, quien) or RecetasBeagle.tiene(id, quien) or RecetasHusky.tiene(id, quien) or RecetasHuskyClases.tiene(id, quien) or RecetasYunta.tiene(id, quien):
		return true
	return (RecetasLeon.tiene(id) or RecetasGolden.tiene(id) or RecetasMontana.tiene(id) or RecetasEsfinge.tiene(id) or RecetasMau.tiene(id) or RecetasNegro.tiene(id)) and is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo)


static func dibujar(id: String, ctx: Dictionary) -> void:
	if RecetasBrujo.tiene(id, ctx["quien"]):
		RecetasBrujo.dibujar(id, ctx)
		return
	var nombre := str(ctx["mec"].get("receta", id.get_slice("__", 1)))
	if id == "maine_coon__corte_del_rey" and ctx["mec"].has("vel_onda"):
		var m: Dictionary = ctx["mec"]
		preload("res://juego3d/habilidades/rediseno_vfx.gd").mostrar(ctx["escena"], ctx["quien"].global_position, ctx["dir"],
				{"forma": "equis", "paleta": "fuego", "radio": m["alcance"], "duracion": 1.0,
				"repeticiones": m["golpes"], "intervalo": m["cada"], "velocidad": m["vel_onda"]})
		return
	if RecetasPaladin.tiene(id):
		RecetasPaladin.dibujar(id, ctx)
		return
	if con_esqueleto(id, ctx["quien"]):
		if RecetasLabradorLuna.tiene(id, ctx["quien"]):      # el Labrador, de Brujo
			RecetasLabradorLuna.dibujar(id, ctx)
			return
		if RecetasLabradorLunaClases.tiene(id, ctx["quien"]):      # y de Chamán o de Rastreador
			RecetasLabradorLunaClases.dibujar(id, ctx)
			return
		if RecetasGoldenClases.tiene(id, ctx["quien"]):      # el Golden Retriever, de Guardián o de Rastreador
			RecetasGoldenClases.dibujar(id, ctx)
			return
		if RecetasGoldenHembraClases.tiene(id, ctx["quien"]):      # ella, de Guardiana o de Rastreadora
			RecetasGoldenHembraClases.dibujar(id, ctx)
			return
		if RecetasGoldenHembra.tiene(id, ctx["quien"]):      # y de Chamán: las mismas habilidades que él, dibujadas a su manera
			RecetasGoldenHembra.dibujar(id, ctx)
			return
		if RecetasYunta.tiene(id, ctx["quien"]):             # el Rottweiler, de Berserker
			RecetasYunta.dibujar(id, ctx)
			return
		if RecetasAngora.tiene(id, ctx["quien"]):            # los milagros del Angora, de Clérigo
			RecetasAngora.dibujar(id, ctx)
			return
		if RecetasLabrador.tiene(id, ctx["quien"]):          # los maleficios de la Labradora, de Bruja
			RecetasLabrador.dibujar(id, ctx)
			return
		if RecetasBeagle.tiene(id, ctx["quien"]):            # los tiros del Beagle, de Rastreador
			RecetasBeagle.dibujar(id, ctx)
			return
		if RecetasBobtail.tiene(id, ctx["quien"]):           # el Bobtail japonés, el samurái
			RecetasBobtail.dibujar(id, ctx)
			return
		if RecetasNegroMonje.tiene(id, ctx["quien"]):        # el gato negro, de Monje
			RecetasNegroMonje.dibujar(id, ctx)
			return
		if RecetasSiames.tiene(id, ctx["quien"]):            # el Siamés
			RecetasSiames.dibujar(id, ctx)
			return
		if RecetasHusky.tiene(id, ctx["quien"]):             # el Husky siberiano, de Ninja
			RecetasHusky.dibujar(id, ctx)
			return
		if RecetasHuskyClases.tiene(id, ctx["quien"]):       # y de Brujo o de Berserker
			RecetasHuskyClases.dibujar(id, ctx)
			return
		if RecetasGolden.tiene(id):
			RecetasGolden.dibujar(id, ctx)
			return
		if RecetasEsfinge.tiene(id):
			RecetasEsfinge.dibujar(id, ctx)
			return
		if RecetasMau.tiene(id):
			RecetasMau.dibujar(id, ctx)
			return
		if RecetasNegro.tiene(id):
			RecetasNegro.dibujar(id, ctx)
			return
		(RecetasLeon if RecetasLeon.tiene(id) else RecetasMontana).dibujar(id, ctx)      # el Maine Coon y el Mastín tibetano con esqueleto tienen las suyas
		return
	if ctx["mec"].get("triple_flecha", false) or id == "mau_egipcio__flecha_perforante":
		generico(ctx)
		return
	if ctx["mec"].get("canal_mantenido", false):
		generico(ctx)
		return
	if ctx["mec"].get("estasis", false):
		preload("res://juego3d/habilidades/rediseno_vfx.gd").mostrar(ctx["escena"], ctx["quien"].global_position, ctx["dir"],
				{"forma": "escudo", "paleta": "hielo", "radio": 1.3, "duracion": 3.0, "repeticiones": 6, "intervalo": 0.5})
		return
	if ctx["mec"].has("revela_s"):
		preload("res://juego3d/habilidades/rediseno_vfx.gd").mostrar(ctx["escena"], ctx["quien"].global_position, ctx["dir"],
				{"forma": "onda", "paleta": "fuego", "radio": ctx["mec"]["radio"], "duracion": 0.85})
		return
	if _yo == null:
		_yo = Recetas.new()
	var perros = RecetasPerros.new()
	if _yo.has_method(nombre):
		_yo.call(nombre, ctx)
	elif perros.has_method(nombre):
		perros.call(nombre, ctx)
	else:
		generico(ctx)


# ------------------------------------------------------------------ efecto genérico (habilidades sin receta propia)

static var _colores_hab := {}            # id -> colores, sacados del elemento y el ícono de habilidades.json

const COLORES_ICONO := {
	"fuego": FUEGO, "hielo": HIELO, "agua": CELESTE + AZUL, "electricidad": RAYO, "tierra": TIERRA, "piedra": GRISES + TIERRA,
	"naturaleza": VERDE + VERDE_CLARO, "luz": ORO, "sombra": VIOLETA_OSC + VIOLETA, "maldicion": VIOLETA,
	"veneno": VERDE, "viento": [BLANCO] + CELESTE, "escudo": GRISES + AZUL_CHISPA, "espiritu": CELESTE,
	"hueso": BEIGE, "alma": CELESTE, "flecha": PLATA, "garras": PLATA, "devocion": ORO + ROJOS,
}


static func _colores(id: String) -> Array:
	if _colores_hab.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/habilidades.json"))
		for r in (d.get("razas", []) if d is Dictionary else []):
			for rama in r["ramas"]:
				for h in rama["habilidades"]:
					_colores_hab[str(h["id"])] = COLORES_ICONO.get(str(h.get("icono", "")), PLATA)
	return _colores_hab.get(id, PLATA)


## Efecto armado con la forma de la habilidad (mecanica) y los colores de su ícono: así toda activa se ve, aunque
## no tenga su propia receta (las nuevas del árbol de dic 2026, herramientas/habilidades_extra.py).
static func generico(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx.get("mec", {})
	var col := _colores(str(ctx["id"]))
	var d: Vector3 = ctx["dir"]
	var punto: Vector3 = ctx.get("punto", q.global_position)
	var o = ctx.get("principal")
	var hay_obj: bool = o != null and is_instance_valid(o)
	var retraso := float(mec.get("retraso", 0.0))
	var golpes := int(mec.get("golpes", 1))
	var cada := float(mec.get("cada", 0.25))
	match str(mec.get("forma", "propio")):
		"circulo":
			var r := float(mec.get("radio", 2.5))
			for k in golpes:
				_tras(ctx, retraso + k * cada, func() -> void:
					Kit.anillo(_e(ctx), q.global_position, 0.3, r, col, 0.45, 26, 0.15, 1, 1.0)
					Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.8, 0), col, 10, 3.0, 0.35))
			if mec.has("duracion"):
				Kit.marca_suelo(_e(ctx), q.global_position, r, (col[0] as Color) * Color(1, 1, 1, 0.4), float(mec["duracion"]))
		"cono":
			Kit.corte_arco(_e(ctx), q.global_position, d, float(mec.get("alcance", 3)) * 0.6, -0.8, 0.8, col, 0.3, 1.0, 3, 0.16)
			Kit.corte_arco(_e(ctx), q.global_position, d, float(mec.get("alcance", 3)), -0.9, 0.9, col, 0.4, 0.9, 2, 0.14)
		"linea":
			var largo := float(mec.get("alcance", 5))
			for k in int(largo / 0.5):
				var pos := q.global_position + d * (0.6 + k * 0.5) + Vector3(0, 1.0, 0)
				_tras(ctx, 0.02 * k, func() -> void: Kit.estallido(_e(ctx), pos, col, 4, 1.2, 0.3, 0.1, 1.0, 0.2))
		"proyectil":
			var hasta: Vector3 = _pecho(o, 1.0) if hay_obj else q.global_position + d * float(mec.get("alcance", 8)) + Vector3(0, 1, 0)
			var n := golpes if mec.get("triple_flecha", false) else 1
			for i in n:
				_tras(ctx, i * cada, func() -> void:
					Kit.rayo(_e(ctx), _pecho(q), hasta, col, 0.0, 0.3, 0.14, 4.0))
				_tras(ctx, float(ctx.get("t_impacto", 0.3)) + i * cada, func() -> void:
					Kit.estallido(_e(ctx), hasta, col, 16 if float(mec.get("radio", 1)) > 1.2 else 8, 3.5, 0.45))
		"cadena":
			if hay_obj:
				Kit.rayo(_e(ctx), _pecho(q), _pecho(o), col, 0.35, 0.35)
		"area", "trampa":
			var r2 := float(mec.get("radio", 2.0))
			Kit.marca_suelo(_e(ctx), punto, r2, (col[0] as Color) * Color(1, 1, 1, 0.45), maxf(retraso, 0.4) + float(mec.get("duracion", 0.6)))
			for k in maxi(golpes, 1 if not mec.has("duracion") else int(float(mec["duracion"]) / maxf(0.25, float(mec.get("cada", 1))))):
				_tras(ctx, retraso + k * float(mec.get("cada", cada)), func() -> void:
					Kit.estallido(_e(ctx), punto + Vector3(0, 0.4, 0), col, 14, 3.5, 0.5)
					Kit.anillo(_e(ctx), punto, 0.2, r2, col, 0.4, 20, 0.14, 1, 0.6))
		"aliado":
			var p2: Vector3 = (ctx["aliado"] as Node3D).global_position if ctx.get("aliado") != null and is_instance_valid(ctx.get("aliado")) else q.global_position
			Kit.chispas_suben(_e(ctx), p2, col, 16, 0.8, 2.2, 1.0)
			Kit.destello(_e(ctx), p2 + Vector3(0, 1.1, 0), (col[0] as Color) * Color(1, 1, 1, 0.7), 1.2, 0.3)
		"objetivo", "carga":
			if str(mec.get("forma")) == "carga":
				Kit.estela(q, _e(ctx), col, 0.4, 0.02, 0.35, 0.16, 0.6)
			for k in golpes:
				_tras(ctx, float(ctx.get("t_impacto", 0.15)) + k * cada, func() -> void:
					var p3: Vector3 = _pecho(o) if o != null and is_instance_valid(o) else _pecho(q) + d * 1.4
					Kit.destello(_e(ctx), p3, (col[0] as Color) * Color(1, 1, 1, 0.8), 0.9, 0.18)
					Kit.estallido(_e(ctx), p3, col, 10, 2.8, 0.35))
		_:                                   # propio (y lo que falte): aura y chispas que suben
			Kit.aura(q, col, maxf(0.8, float(mec.get("duracion", 1.0))), 0.7, 2.0, 0.05, 0.12)
			Kit.chispas_suben(_e(ctx), q.global_position, col, 14, 0.9, 2.2, 1.0)


# ------------------------------------------------------------------ ayudas

## Los callbacks guardados en ctx no deben capturar el propio diccionario.
static func _datos_visuales(ctx: Dictionary) -> Dictionary:
	return {"escena":ctx["escena"], "dir":ctx.get("dir",Vector3.ZERO)}


static func _e(ctx: Dictionary) -> Node:
	return ctx["escena"]


static func _pecho(n: Node3D, alto := 1.1) -> Vector3:
	# justo después del lanzamiento con arma, lo que sale "del pecho" sale de la punta del arma (golpe_arma.gd)
	if alto >= 0.9 and n.has_meta("origen_arma") and float(n.get_meta("origen_arma_hasta", 0.0)) > Time.get_ticks_msec() / 1000.0:
		return n.get_meta("origen_arma")
	return n.global_position + Vector3(0, alto, 0)


static func _modelo(n: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		var m = n.get(p)
		if m is Node3D:
			return m
	return n


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	if t <= 0.0:
		f.call()
	else:
		(ctx["escena"] as Node).get_tree().create_timer(t).timeout.connect(f)


static func _alto(n: Node3D) -> float:
	var d = n.get("datos")
	if d is Dictionary and d.has("alto"):
		return float(d["alto"])
	return 1.9


static func _g(patron: Array, colores: Dictionary, tam := 0.1, grosor := 2) -> Node3D:
	return Kit.glifo(patron, colores, tam, grosor)


static func _flecha(colores := [Color(0.55, 0.38, 0.22)], punta := Color(0.85, 0.88, 0.95), plumas := Color(0.95, 0.95, 0.95)) -> Node3D:
	var c: Color = colores[0]
	return Kit.vox([[0, 0, 0, 1, 1, 9, c], [0, 0, 9, 1, 1, 2, punta], [-1, 0, 0, 3, 1, 2, plumas]], 0.09)


static func _orbita(nodo: Node3D, escena: Node, cosas: Array, dur: float, radio: float, alto: float, vueltas := 1.0,
		sube := 0.0) -> Kit.Animado:
	var a := Kit.animado(nodo, nodo.global_position, dur)
	for c in cosas:
		a.add_child(c)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		for i in cosas.size():
			var ang := TAU * (f * vueltas * dur + float(i) / cosas.size())
			(cosas[i] as Node3D).position = Vector3(cos(ang) * radio, alto + sube * f + 0.15 * sin(ang * 2.0 + i), sin(ang) * radio)
			(cosas[i] as Node3D).rotation.y = -ang
	return a


## Cubos que llegan desde todos lados al centro (rearmarse).
static func _implosion(escena: Node, centro: Vector3, colores: Array, n := 30, radio := 1.4, dur := 0.35) -> void:
	var a := Kit.animado(escena, centro, dur)
	var cubos := []
	for i in n:
		var c := Kit.cubo(Kit.al_azar(colores), 0.14)
		var desde := Vector3(randf_range(-1, 1), randf_range(-0.6, 1.2), randf_range(-1, 1)).normalized() * radio
		a.add_child(c)
		cubos.append([c, desde])
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		for it in cubos:
			(it[0] as Node3D).position = (it[1] as Vector3) * (1.0 - ease(f, 0.4))


## Anillo vertical (perpendicular a dir): túneles de luz, anillos de viento.
static func _anillo_vertical(escena: Node, centro: Vector3, dir: Vector3, radio: float, colores: Array, dur := 0.5,
		crece := 1.6) -> void:
	var a := Kit.animado(escena, centro, dur)
	a.rotation.y = atan2(dir.x, dir.z)
	var cubos := []
	for i in 16:
		var c := Kit.cubo(Kit.al_azar(colores), 0.13)
		a.add_child(c)
		cubos.append([c, TAU * i / 16.0])
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		var r := radio * lerpf(1.0, crece, f)
		for it in cubos:
			(it[0] as Node3D).position = Vector3(cos(it[1]) * r, sin(it[1]) * r, 0)
			(it[0] as Node3D).scale = Vector3.ONE * 0.13 * (1.0 - f)


## Cúpula de cubos translúcidos (fortaleza, santuario).
static func _cupula(nodo_o_pos, escena: Node, radio: float, color: Color, borde: Color, dur: float, n := 60) -> Kit.Animado:
	var pos: Vector3 = nodo_o_pos.global_position if nodo_o_pos is Node3D else nodo_o_pos
	var a := Kit.animado(nodo_o_pos if nodo_o_pos is Node3D else escena, pos, dur)
	var cubos := []
	for i in n:
		var ang := randf() * TAU
		var el := acos(randf())
		var p := Vector3(cos(ang) * sin(el), cos(el), sin(ang) * sin(el)) * radio
		var c := Kit.cubo(color if i % 4 else borde, 0.45 if i % 4 else 0.2)
		c.position = p
		c.rotation = Vector3(randf(), randf(), randf())
		a.add_child(c)
		cubos.append(c)
	a.paso = func(n2: Kit.Animado, f: float, dt: float) -> void:
		if nodo_o_pos is Node3D:
			n2.position = Vector3.ZERO
		var s := clampf(f * 10.0, 0.0, 1.0) * clampf((1.0 - f) * 8.0, 0.0, 1.0)
		n2.scale = Vector3.ONE * maxf(0.01, s)
		n2.rotation.y += dt * 0.3
	return a


## Pasiva que actúa: su icono hexagonal (arte/hud/pasiva_<icono>.png) brilla un instante sobre la cabeza.
static func brillo_pasiva(q: Node3D, icono: String) -> void:
	var ruta := "res://arte/hud/pasiva_%s.png" % icono
	if not ResourceLoader.exists(ruta):
		return
	var sp := Sprite3D.new()
	sp.texture = load(ruta)
	sp.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sp.no_depth_test = true
	sp.pixel_size = 0.006
	sp.shaded = false
	var a := Kit.animado(q, q.global_position, 0.9)
	a.add_child(sp)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3(0.9, 2.5 + 0.3 * f, 0)
		var s := clampf(f * 8.0, 0.0, 1.0)
		sp.scale = Vector3.ONE * (0.6 + 0.5 * s + 0.15 * sin(f * 25.0))
		sp.modulate = Color(1.3, 1.3, 1.1, clampf((1.0 - f) * 3.0, 0.0, 1.0))


# ================================================================== MAINE COON

## ---- Maine Coon, talentos nuevos (dic 2026)

## Una franja recta de luz plateada que sale de la punta del mandoble y se deshace en cubitos.
static func estocada_del_leon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	for k in 8:
		var pos := q.global_position + d * (0.6 + k * 0.45) + Vector3(0, 1.0, 0)
		_tras(ctx, 0.025 * k, func() -> void:
			Kit.estallido(_e(ctx), pos, PLATA, 5, 1.2, 0.3, 0.1, 1.0, 0.2))
	Kit.destello(_e(ctx), q.global_position + d * 4.0 + Vector3(0, 1.0, 0), Color(0.9, 0.95, 1.0, 0.8), 1.0, 0.2)


## El mandoble cae de arriba con un arco dorado y salta un anillo de cubitos de tierra al chocar.
static func golpe_partidor(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.6, -0.25, 0.25, ORO + [BLANCO], 0.35, 1.0, 3, 0.17, PI / 2.0)
	_tras(ctx, 0.18, func() -> void:
		var c: Vector3 = q.global_position + ctx["dir"] * 1.6
		Kit.anillo(_e(ctx), c, 0.2, 2.2, TIERRA, 0.45, 24, 0.15, 1, 1.0)
		Kit.estallido(_e(ctx), c + Vector3(0, 0.3, 0), TIERRA + ORO, 18, 3.5, 0.5))


## Destello blanco corto en el pecho del enemigo y estrellitas que le giran sobre la cabeza.
static func golpe_de_pomo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var o = ctx["principal"]
	var p: Vector3 = _pecho(o) if o != null and is_instance_valid(o) else _pecho(q) + ctx["dir"] * 1.2
	Kit.destello(_e(ctx), p, Color(1, 1, 1, 0.85), 1.1, 0.2)
	Kit.estallido(_e(ctx), p, [BLANCO, ORO[1]], 10, 2.5, 0.35)
	if o != null and is_instance_valid(o):
		for i in 3:
			var ang := TAU * i / 3.0
			_tras(ctx, 0.1 * i, func() -> void:
				Kit.chispas_suben(_e(ctx), o.global_position + Vector3(cos(ang) * 0.5, _alto(o) + 0.3, sin(ang) * 0.5), ORO, 3, 0.2, 0.4, 0.8))


## Hojas verdes que suben en espiral alrededor del gato y un brillo verde en el pecho.
static func segundo_aliento(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.chispas_suben(_e(ctx), q.global_position, VERDE_CLARO + [Color(0.35, 0.8, 0.35)], 22, 1.0, 2.4, 1.2)
	Kit.destello(_e(ctx), _pecho(q), Color(0.5, 1.0, 0.5, 0.7), 1.3, 0.35)


## Dos medias lunas plateadas cruzadas, una tras otra, frente al gato.
static func tajo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.5, -0.8, 0.8, PLATA, 0.25, 1.1, 3, 0.15, 0.5)
	_tras(ctx, 0.2, func() -> void:
		Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.5, -0.8, 0.8, PLATA, 0.25, 0.9, 3, 0.15, -0.5))


## Anillo plateado que gira cinco veces alrededor del gato soltando chispas.
static func torbellino_de_acero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	var r0 := m.rotation.y
	var a := Kit.animado(q, q.global_position, 1.5)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.rotation.y = r0 + TAU * 5.0 * f
	for k in 5:
		_tras(ctx, 0.3 * k, func() -> void:
			Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 2.3, 0.0, TAU, PLATA, 0.3, 0.9, 2, 0.15)
			Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.9, 0), [BLANCO], 6, 3.0, 0.3, 0.08, 2.0))


## Media luna plateada que da una vuelta completa alrededor del gato, con chispitas blancas.
static func tajo_giratorio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 2.0, 0.0, TAU, PLATA, 0.45, 0.9, 3, 0.17)
	var m := _modelo(q)
	var r0 := m.rotation.y
	var a := Kit.animado(q, q.global_position, 0.35)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.rotation.y = r0 + TAU * f
	for i in 8:
		var ang := TAU * i / 8.0
		_tras(ctx, 0.05 * i, func() -> void:
			Kit.estallido(_e(ctx), q.global_position + Vector3(cos(ang) * 2.0, 0.9, sin(ang) * 2.0), [BLANCO], 4, 1.5, 0.35, 0.09, 2.0))


## Estela de cubitos de polvo detrás y un destello dorado al chocar.
static func embestida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.estela(q, _e(ctx), POLVO, 0.4, 0.02, 0.35, 0.16, 0.6)
	var vista_al_chocar := _datos_visuales(ctx)
	ctx["al_chocar"] = func(obj) -> void:
		var p: Vector3 = _pecho(obj) if obj else _pecho(q) + vista_al_chocar["dir"] * 0.8
		Kit.destello(_e(vista_al_chocar), p, Color(1.0, 0.85, 0.3, 0.8), 1.6, 0.3)
		Kit.estallido(_e(vista_al_chocar), p, ORO, 18, 4.5, 0.45)
	if ctx["solo_visual"]:
		_tras(ctx, 0.35, func() -> void: (ctx["al_chocar"] as Callable).call(ctx["principal"]))


## La espada brilla dorada, deja un abanico de luz gigante y una corona de cubitos dorados sobre la cabeza.
static func corte_del_rey(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.aura(q, ORO, 0.45, 0.5, 1.6, 0.02, 0.13)
	_tras(ctx, 0.2, func() -> void:
		for k in 4:
			Kit.corte_arco(_e(ctx), q.global_position, ctx["dir"], 1.3 + k * 0.9, -0.95, 0.95,
					[ORO[0], ORO[1], BLANCO] if k < 3 else [BLANCO], 0.55, 0.6 + k * 0.08, 2, 0.2)
		Kit.estallido(_e(ctx), q.global_position + ctx["dir"] * 3.0 + Vector3(0, 0.8, 0), ORO, 22, 3.0, 0.6))
	Kit.sobre_cabeza(q, _g(G_CORONA, {"X": ORO[0], "o": Color(0.95, 0.25, 0.25)}, 0.11, 2), 1.4, 2.5, 0.2)


## Onda roja que sale del pecho en anillo y un signo de exclamación rojo sobre cada enemigo.
static func grito_de_guerra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.anillo(_e(ctx), q.global_position, 0.4, 5.0, ROJOS, 0.55, 36, 0.2, 1, 1.2)
	Kit.anillo(_e(ctx), q.global_position, 0.2, 3.5, ROJOS, 0.45, 26, 0.15, 1, 1.0)
	for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 5.0, q):
		Kit.sobre_cabeza(o, _g(G_EXCLAMA, {"X": Color(0.95, 0.15, 0.12)}, 0.14, 2), 4.0, _alto(o) + 0.7, 0.1, 0.15)


## Escudo cuadrado de placas grises translúcidas frente al gato; chispas al recibir golpes.
static func muro_de_acero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var placas := []
	for x in 3:
		for y in 4:
			placas.append([x * 4 - 6, y * 4, 0, 4, 4, 1, Color(0.62, 0.65, 0.72, 0.55) if (x + y) % 2 else Color(0.72, 0.75, 0.82, 0.55)])
	var muro := Kit.vox(placas, 0.1, false)
	(muro.get_child(0) as MultiMeshInstance3D).material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var a := Kit.animado(q, q.global_position, 3.0)
	a.add_child(muro)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		var d := Vector3(sin(_modelo(q).rotation.y), 0, cos(_modelo(q).rotation.y))
		n.global_position = q.global_position + d * 0.9 + Vector3(0, 0.25, 0)
		n.rotation.y = _modelo(q).rotation.y
		n.scale = Vector3.ONE * clampf(f * 12.0, 0.01, 1.0) * clampf((1.0 - f) * 10.0, 0.01, 1.0)
	Kit.estallido(_e(ctx), _pecho(q) + ctx["dir"] * 0.9, GRISES, 10, 2.5, 0.3)


## Cúpula de bloques de piedra transparentes y cubitos verdes que suben mientras cura.
static func fortaleza(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	_cupula(q, _e(ctx), 1.7, Color(0.6, 0.6, 0.62, 0.35), Color(0.75, 0.75, 0.78, 0.6), 6.0, 70)
	Kit.aura(q, VERDE_CLARO + [Color(0.4, 0.9, 0.4)], 6.0, 0.7, 2.0, 0.05, 0.12)


## Cabeza de león hecha de cubitos naranjas que ruge y se desarma; aura naranja que titila.
static func rugido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var leon := _g(G_LEON, {"X": Color(1.0, 0.62, 0.2), "o": Color(0.85, 0.42, 0.12), "k": Color(0.15, 0.08, 0.05), "w": Color(1, 0.95, 0.85)}, 0.14, 2)
	var pos: Vector3 = q.global_position + ctx["dir"] * 0.6 + Vector3(0, 3.2, 0)
	var a := Kit.animado(_e(ctx), pos, 0.9)
	var c := Kit.Cartel.new()
	c.add_child(leon)
	a.add_child(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		c.scale = Vector3.ONE * (0.4 + 0.8 * ease(minf(f * 2.0, 1.0), 0.3) + 0.08 * sin(f * 40.0))
	a.al_final = func(_n: Kit.Animado) -> void:
		Kit.estallido(_e(ctx), pos, NARANJA, 50, 3.5, 0.8, 0.15, 6.0, 0.2)
	Kit.anillo(_e(ctx), q.global_position, 0.5, 2.5, NARANJA, 0.4, 20, 0.15, 1, 2.6)
	var aura := Kit.aura(q, NARANJA, 6.0, 0.6, 1.8, 0.05, 0.12)
	var paso_aura := aura.paso
	aura.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		paso_aura.call(n, f, dt)
		n.visible = fmod(f * 6.0 * 8.0, 2.0) < 1.4


## Sombra que crece en el suelo y al caer un anillo de bloques de tierra que saltan y se hunden.
static func salto_aplastante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var t: float = float(ctx["t_impacto"])
	var caida: Vector3 = q.global_position + ctx["dir"] * 2.0
	var sombra := Kit.marca_suelo(_e(ctx), caida, 1.0, Color(0.05, 0.05, 0.08, 0.55), t + 0.1, "circulo", false)
	var paso_s := sombra.paso
	sombra.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		paso_s.call(n, f, dt)
		n.scale = Vector3.ONE * lerpf(0.3, 1.4, f)
	_tras(ctx, t, func() -> void:
		var p := q.global_position
		Kit.anillo(_e(ctx), p, 0.6, 2.6, TIERRA, 0.7, 26, 0.35, 2, 0.1, 0.9)
		Kit.estallido(_e(ctx), p, TIERRA + POLVO, 26, 4.0, 0.6, 0.18, 12.0, 0.8))


## Melena en llamas naranjas, hojas verdes girando alrededor y el arma con borde de fuego.
static func furia_del_bosque(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var melena := Kit.aura(q, FUEGO, 10.0, 0.45, 0.6, 0.03, 0.13)
	melena.get_child(0).position.y = 1.4
	var hojas := []
	for i in 6:
		hojas.append(_g(G_HOJA, {"X": VERDE[i % 3]}, 0.09, 1))
	_orbita(q, _e(ctx), hojas, 10.0, 1.1, 1.0, 0.25)
	var arma := Kit.aura(q, FUEGO, 10.0, 0.15, 1.4, 0.04, 0.1)
	arma.get_child(0).position = Vector3(0.55, 0.3, 0.4)


# ================================================================== ESFINGE

## Esfera de cubitos naranjas y amarillos con cola de humo; al chocar, estallido de cubos rojos.
static func bola_de_fuego(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var bola := Kit.vox([[-1, -1, -1, 3, 3, 3, FUEGO[0]], [-2, -1, -1, 1, 3, 3, FUEGO[1]], [2, -1, -1, 1, 3, 3, FUEGO[1]],
			[-1, -2, -1, 3, 1, 3, FUEGO[1]], [-1, 2, -1, 3, 1, 3, FUEGO[2]], [-1, -1, -2, 3, 3, 1, FUEGO[1]], [-1, -1, 2, 3, 3, 1, FUEGO[0]]], 0.11)
	var desde: Vector3 = _pecho(q, 1.2) + ctx["dir"] * 0.5
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	var al_llegar := func() -> void:
		Kit.estallido(_e(ctx), hasta, ROJOS + [FUEGO[0]], 36, 5.0, 0.55, 0.18, 6.0)
		Kit.destello(_e(ctx), hasta, Color(1.0, 0.6, 0.2, 0.7), 2.0, 0.25)
	Kit.proyectil(_e(ctx), bola, desde, hasta, Lanzador.VEL_PROYECTIL, HUMO, al_llegar, 0.0, Vector3(4, 6, 0), 0.16)


## Fila de 5 columnas de fuego de vóxeles que suben y bajan como olas.
static func muro_de_llamas(ctx: Dictionary) -> void:
	var centro: Vector3 = ctx["punto"]
	var lado: Vector3 = Vector3(ctx["dir"].z, 0, -ctx["dir"].x)
	var dur: float = float(ctx["mec"].get("duracion", 5))
	var a := Kit.animado(_e(ctx), centro, dur)
	var columnas := []
	for i in 5:
		var col := []
		for k in 8:
			var c := Kit.cubo(FUEGO[k % 3] if k < 6 else FUEGO[1], 0.45 - k * 0.03)
			c.position = lado * (i - 2) + Vector3(0, 0.2 + k * 0.38, 0)
			a.add_child(c)
			col.append(c)
		columnas.append(col)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		var t := f * dur
		var apagar := clampf((1.0 - f) * dur * 2.0, 0.0, 1.0) * clampf(f * dur * 4.0, 0.0, 1.0)
		for i in columnas.size():
			var alto := int((5.0 + 3.0 * sin(t * 5.0 - i * 1.1)) * apagar)
			for k in columnas[i].size():
				var c: Node3D = columnas[i][k]
				c.visible = k < alto
				c.position.x = (lado * (i - 2)).x + sin(t * 9.0 + k) * 0.05
	Kit.estallido(_e(ctx), centro + Vector3(0, 0.3, 0), FUEGO, 24, 3.0, 0.5, 0.15, 4.0, 1.0)


## Lluvia de meteoros (como el Meteor Storm del Ragnarok): círculo mágico rojo que gira en el suelo y cielo rojizo
## encima; caen rocas en llamas en diagonal, una tras otra, en los puntos de Lanzador.puntos_meteoros (los mismos que
## golpean). Antes de cada una se marca dónde cae; al chocar: destello, llamarada que sube, onda de escombros, humo
## negro y suelo quemado.
static func meteoro(ctx: Dictionary) -> void:
	var c: Vector3 = ctx["punto"]
	var mec: Dictionary = ctx["mec"]
	var lz: Lanzador = ctx["lanzador"]
	var radio := float(mec.get("radio", 3.5))
	var cada := float(mec.get("cada", 0.4))
	var t0 := float(ctx["t_impacto"])
	var pts := Lanzador.puntos_meteoros(ctx)
	var total := t0 + cada * pts.size() + 0.8
	# círculo mágico: disco rojo, borde que gira y un anillo de runas que gira al revés
	Kit.marca_suelo(_e(ctx), c, radio + 0.3, Color(0.9, 0.12, 0.08, 0.32), total, "circulo", true, 1.2)
	Kit.marca_suelo(_e(ctx), c, radio * 0.55, Color(1.0, 0.4, 0.1, 0.22), total, "cuadro", true, -2.0)
	Kit.chispas_suben(_e(ctx), c, FUEGO + ROJOS, 30, radio, 2.5, total, 0.1)
	# cielo rojizo y humo oscuro sobre el área
	Kit.nube(_e(ctx), c + Vector3(-2.5, 9.0, -2.0), radio + 1.5,
			[Color(0.35, 0.1, 0.08, 0.85), Color(0.5, 0.15, 0.08, 0.85), Color(0.22, 0.08, 0.07, 0.85)], total + 0.6, 1.2, 46, 1.0)
	var roca := func() -> Node3D:
		return Kit.vox([[-3, -3, -3, 6, 6, 6, Color(0.3, 0.1, 0.06)], [-2, -2, -4, 4, 4, 1, Color(1.0, 0.5, 0.12)],
				[-4, -2, -2, 1, 4, 4, Color(0.95, 0.32, 0.08)], [3, -1, -2, 1, 3, 3, Color(1.0, 0.62, 0.18)],
				[-2, 3, -2, 4, 1, 4, Color(0.85, 0.22, 0.06)], [-1, -1, 3, 2, 2, 1, Color(1.0, 0.8, 0.3)]], 0.2)
	const VIAJE := 0.7
	for k in pts.size():
		var p: Vector3 = pts[k]
		p.y = lz._suelo(p, c.y)
		var t_choque := t0 + k * cada
		var desde := p + Vector3(-4.5, 13.0, -3.5)
		_tras(ctx, maxf(0.0, t_choque - VIAJE - 0.35), func() -> void:     # aviso de dónde cae
			Kit.marca_suelo(_e(ctx), p, float(mec.get("radio_golpe", 2.0)), Color(1.0, 0.3, 0.1, 0.45), 0.35 + VIAJE + 0.1, "circulo", true))
		var choque := func() -> void:
			Son.ef("hab_fuego", p, 2.0, randf_range(0.75, 0.95))
			Son.ef("impacto_contundente", p, 0.0, randf_range(0.7, 0.9))
			Kit.destello(_e(ctx), p + Vector3(0, 0.8, 0), Color(1.0, 0.75, 0.3, 0.85), 3.4, 0.3)
			Kit.destello(_e(ctx), p + Vector3(0, 1.1, 0), Color(1.0, 0.45, 0.1, 0.75), 2.4, 0.45)
			Kit.nube(_e(ctx), p + Vector3(0, 0.3, 0), 1.1, [Color(1.0, 0.55, 0.12, 0.85), Color(1.0, 0.8, 0.25, 0.85),
					Color(0.95, 0.28, 0.08, 0.85)], 0.7, 1.8, 20, 0.6)
			Kit.estallido(_e(ctx), p + Vector3(0, 0.4, 0), FUEGO + ROJOS, 70, 9.0, 0.9, 0.24, 9.0, 0.9)
			Kit.estallido(_e(ctx), p + Vector3(0, 0.3, 0), TIERRA + [Color(0.2, 0.15, 0.12)], 26, 7.0, 0.9, 0.2, 16.0, 0.7)
			Kit.anillo(_e(ctx), p, 0.4, float(mec.get("radio_golpe", 2.0)) + 0.4, FUEGO + TIERRA, 0.5, 30, 0.26, 2, 0.1, 0.6)
			Kit.nube(_e(ctx), p + Vector3(0, 0.6, 0), 1.2, [Color(0.3, 0.27, 0.27, 0.6), Color(0.45, 0.42, 0.42, 0.55)], 1.4, 1.8, 14, 0.5)
			Kit.marca_suelo(_e(ctx), p, 1.3, Color(0.12, 0.06, 0.04, 0.75), 3.5, "circulo", false)
			Kit.marca_suelo(_e(ctx), p, 0.8, Color(1.0, 0.45, 0.1, 0.8), 1.8, "circulo", false)
		_tras(ctx, maxf(0.0, t_choque - VIAJE), func() -> void:
			Kit.proyectil(_e(ctx), roca.call(), desde, p + Vector3(0, 0.4, 0), desde.distance_to(p) / VIAJE,
					FUEGO + ROJOS + [HUMO[0], HUMO[2]], choque, 0.0, Vector3(4, 3, 1), 0.3))


## Carámbano celeste largo que atraviesa en línea dejando escarcha blanca en el suelo.
static func lanza_de_hielo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo: float = float(ctx["mec"].get("alcance", 8))
	var lanza := Kit.vox([[-1, -1, 0, 2, 2, 10, HIELO[0]], [0, 0, 10, 1, 1, 3, HIELO[1]], [-1, -1, -2, 2, 2, 2, HIELO[2]]], 0.1)
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.5
	var hasta: Vector3 = desde + ctx["dir"] * largo
	Kit.proyectil(_e(ctx), lanza, desde, hasta, 24.0, [BLANCO, HIELO[1]], Callable(), 0.0, Vector3.ZERO, 0.1)
	for i in int(largo / 0.7):
		var pos: Vector3 = q.global_position + ctx["dir"] * (0.8 + i * 0.7) + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
		_tras(ctx, i * 0.7 / 24.0, func() -> void:
			Kit.marca_suelo(_e(ctx), pos, 0.28, Color(0.92, 0.97, 1.0, 0.85), 1.8, "cuadro", false))


## Anillo de cristales de hielo que se expande; los enemigos quedan dentro de un cubo de hielo.
static func nova_helada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.anillo(_e(ctx), q.global_position, 0.4, 3.2, HIELO, 0.55, 30, 0.22, 3, 0.1)
	Kit.anillo(_e(ctx), q.global_position, 0.2, 2.4, [BLANCO], 0.45, 18, 0.14, 1, 0.3)
	Kit.estallido(_e(ctx), _pecho(q, 0.5), HIELO, 20, 4.0, 0.5, 0.13, 3.0, 0.2, true)


## Ventisca (como el Storm Gust del Ragnarok): torbellino de viento helado sobre el área. Astillas de hielo y nieve
## dan vueltas a distintas alturas y velocidades, sube y baja niebla blanca, el suelo se escarcha y en cada golpe
## sale una ráfaga en anillo. Los congelados quedan en su bloque de hielo (Estados).
static func ventisca(ctx: Dictionary) -> void:
	var c: Vector3 = ctx["punto"]
	var mec: Dictionary = ctx["mec"]
	var radio := float(mec.get("radio", 3.5))
	var dur := float(mec.get("duracion", 4.5)) + 0.4
	var cada := float(mec.get("cada", 0.45))
	Kit.marca_suelo(_e(ctx), c, radio + 0.2, Color(0.9, 0.97, 1.0, 0.7), dur + 0.8, "circulo", true, 0.8)
	Kit.nube(_e(ctx), c + Vector3(0, 0.1, 0), radio, [Color(0.92, 0.96, 1.0, 0.45), Color(0.8, 0.9, 1.0, 0.4)], dur, 1.4, 34, 0.9)
	Kit.nube(_e(ctx), c + Vector3(0, 5.2, 0), radio + 0.8, [Color(0.62, 0.68, 0.78), Color(0.75, 0.8, 0.88), Color(0.52, 0.58, 0.68)], dur, 0.9, 40, 0.8)
	# el torbellino: cada pieza gira alrededor del centro (ángulo, radio, altura, velocidad, sube y baja)
	var a := Kit.animado(_e(ctx), c, dur)
	var piezas := []
	var hielo := Kit.Lote.new(true, 140)
	a.add_child(hielo)
	for i in 140:
		var es_astilla := i < 70
		var color: Color = Kit.al_azar(HIELO) if es_astilla else Color(1, 1, 1, 0.9)
		var it := [color, randf() * TAU, lerpf(0.4, 1.0, sqrt(randf())) * radio, randf() * 4.0,
				randf_range(2.5, 4.5) * (1.0 if randf() < 0.85 else -1.0), randf() * TAU, es_astilla,
				randf_range(0.14, 0.22) if es_astilla else randf_range(0.06, 0.1)]
		piezas.append(it)
		hielo.agregar(it, Transform3D(Basis.from_scale(Vector3.ONE * 0.01), Vector3.ZERO))
	a.paso = func(_n: Kit.Animado, f: float, dt: float) -> void:
		var entra := clampf(f * 6.0, 0.0, 1.0) * clampf((1.0 - f) * 6.0, 0.0, 1.0)
		for i in piezas.size():
			var it: Array = piezas[i]
			it[1] += float(it[4]) * dt * (1.4 - float(it[2]) / radio * 0.6)
			it[5] += dt * 3.0
			var alto := fposmod(float(it[3]) + sin(f * 9.0 + float(it[5])) * 0.4 + f * 2.5, 4.0) + 0.2
			var r := float(it[2]) * (0.85 + 0.15 * sin(f * 12.0 + float(it[5])))
			var pos := Vector3(cos(it[1]) * r, alto, sin(it[1]) * r)
			var tam := float(it[7]) * entra
			var b := Basis(Vector3.UP, -float(it[1])).rotated(Vector3.FORWARD, float(it[5]) * 0.3)
			if it[6]:
				b = b.scaled(Vector3(tam, tam, tam * 3.2))
			else:
				b = b.scaled(Vector3.ONE * tam)
			hielo.multimesh.set_instance_transform(i, Transform3D(b, pos))
	# copos que cruzan en diagonal con el viento
	var copo := func() -> Node3D: return Kit.cubo(Kit.al_azar([BLANCO, HIELO[1]]), 0.1)
	Kit.lluvia(_e(ctx), c, radio, dur, 0.025, copo, 4.5, 9.0, Vector3(0.9, 0, 0.5))
	# una ráfaga por golpe y el silbido del viento
	var golpes := int(round(float(mec.get("duracion", 4.5)) / cada))
	for g in golpes:
		_tras(ctx, float(ctx["t_impacto"]) + g * cada, func() -> void:
			Kit.anillo(_e(ctx), c, 0.6, radio + 0.3, [Color(0.95, 0.98, 1.0, 0.75)] + CELESTE, 0.4, 26, 0.14, 1, 0.5)
			if g % 3 == 0:
				Son.ef("hab_viento", c, 0.0, randf_range(0.8, 0.95))
			if g % 4 == 1:
				Son.ef("hab_hielo", c, -3.0, randf_range(0.9, 1.1)))
	var vista := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		Kit.estallido(_e(vista), obj.global_position + Vector3(0, 1.0, 0), HIELO + [BLANCO], 8, 3.0, 0.35, 0.1, 2.0, 0.3)


## Rayo amarillo en zigzag que salta de enemigo en enemigo con un chasquido azul.
static func chispa(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var vista_al_saltar := _datos_visuales(ctx)
	ctx["al_saltar"] = func(desde: Vector3, obj: Node3D, n: int) -> void:
		var a := desde + Vector3(0, 1.2, 0) if n > 0 else _pecho(q, 1.2)
		Kit.rayo(_e(vista_al_saltar), a, _pecho(obj, 1.0), RAYO, 0.3, 0.3, 0.12)
		Kit.estallido(_e(vista_al_saltar), _pecho(obj, 1.0), AZUL_CHISPA + [BLANCO], 12, 3.5, 0.25, 0.1, 0.0, 0.0)
		Kit.destello(_e(vista_al_saltar), _pecho(obj, 1.0), Color(0.5, 0.7, 1.0, 0.7), 0.9, 0.15)
	if ctx["principal"] == null:
		Kit.rayo(_e(ctx), _pecho(q, 1.2), _pecho(q, 1.2) + ctx["dir"] * 4.0, RAYO, 0.3, 0.3, 0.12)


## El gato se deshace en cubitos violetas y se rearma en el destino con un destello.
static func teletransporte(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	Kit.estallido(_e(ctx), _pecho(q, 0.9), RAYO, 50, 2.5, 0.5, 0.14, -1.0, 0.3)
	m.visible = false
	var destino: Vector3 = q.global_position + ctx["dir"] * float(ctx["mec"]["mov"]["dist"])
	_tras(ctx, 0.2, func() -> void: _implosion(_e(ctx), destino + Vector3(0, 0.9, 0), RAYO, 45, 1.6, 0.3))
	_tras(ctx, 0.5, func() -> void:
		m.visible = true
		Kit.destello(_e(ctx), _pecho(q, 0.9), Color(1.0, 0.93, 0.6, 0.8), 2.0, 0.25))


## Nubes negras chicas sobre cada enemigo y rayos verticales amarillos con destello blanco.
static func tormenta_electrica(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 6.0, q):
		Kit.nube(_e(ctx), o.global_position + Vector3(0, _alto(o) + 2.6, 0), 0.9,
				[Color(0.15, 0.15, 0.2), Color(0.25, 0.25, 0.3)], 2.3, 0.3, 12, 0.45)
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		var arriba := obj.global_position + Vector3(0, _alto(obj) + 2.6, 0)
		Kit.nube(_e(vista_al_golpe), arriba, 0.8, [Color(0.15, 0.15, 0.2), Color(0.25, 0.25, 0.3)], 0.6, 0.3, 8, 0.4)
		Kit.rayo(_e(vista_al_golpe), arriba, obj.global_position + Vector3(0, 0.3, 0), RAYO, 0.18, 0.25, 0.16)
		Kit.destello(_e(vista_al_golpe), _pecho(obj, 0.8), Color(1, 1, 1, 0.8), 1.4, 0.2)
		Kit.estallido(_e(vista_al_golpe), obj.global_position + Vector3(0, 0.2, 0), RAYO + [BLANCO], 10, 3.0, 0.3, 0.1, 6.0)


## Trueno de Júpiter (id esfinge__descarga; como el Jupitel Thunder del Ragnarok): una esfera redonda de rayo
## (capa azul translúcida que late, núcleo blanco, halo) con cubitos que le giran alrededor, arcos que chisporrotean
## y una lluvia de chispas detrás. Al tocar, la esfera se queda pegada al enemigo, crece en cada golpe y lo rodean
## arcos y destellos mientras el golpe lo va echando atrás.
static func descarga(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.6
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	var t_vuelo := maxf(0.08, float(ctx["t_impacto"]))
	var golpes := int(mec.get("golpes", 1))
	var t_golpes := golpes * float(mec.get("cada", 0.12)) + 0.25
	_destello_redondo(_e(ctx), desde, Color(0.55, 0.75, 1.0, 0.8), 0.7, 0.2)
	_implosion(_e(ctx), desde, AZUL_CHISPA + [BLANCO], 20, 1.2, 0.2)
	Son.ef("hab_electricidad", desde, 0.0, 1.3)
	var bola := _esfera_trueno(_e(ctx), t_vuelo + 0.05, 0.42)
	Kit.proyectil(_e(ctx), bola, desde, hasta, desde.distance_to(hasta) / t_vuelo, AZUL_CHISPA + [BLANCO], Callable(),
			0.0, Vector3.ZERO, 0.14)
	if ctx["principal"] == null:
		_tras(ctx, t_vuelo, func() -> void:
			_destello_redondo(_e(ctx), hasta, Color(0.6, 0.8, 1.0, 0.7), 1.2, 0.25)
			Kit.estallido(_e(ctx), hasta, AZUL_CHISPA + [BLANCO], 30, 5.0, 0.4, 0.1, 0.0, 0.0))
	var vista := _datos_visuales(ctx)
	var n := [0]
	var pegada: Array = [null]
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		var c := _pecho(obj, 1.0)
		n[0] += 1
		if n[0] == 1:                                   # la esfera se queda sobre el enemigo
			var b := _esfera_trueno(_e(vista), t_golpes, 0.55, obj)
			b.position = Vector3(0, 1.0, 0)
			pegada[0] = b
			Kit.aura(obj, AZUL_CHISPA + [BLANCO], t_golpes, 0.7, 2.2, 0.015, 0.1)
		if is_instance_valid(pegada[0]):
			(pegada[0] as Node3D).scale = Vector3.ONE * (1.0 + 0.12 * n[0])
		for k in 9:
			var ang := randf() * TAU
			var fuera := c + Vector3(cos(ang), randf_range(-0.8, 1.0), sin(ang)) * randf_range(1.4, 2.6)
			var amarillo := k % 3 != 0
			Kit.rayo(_e(vista), c, fuera, FURIA if amarillo else (AZUL_CHISPA + [BLANCO]), 0.4, 0.14,
					0.1 if amarillo else 0.07, 6.0)
		Kit.rayo(_e(vista), c + Vector3(randf_range(-0.5, 0.5), 5.0, randf_range(-0.5, 0.5)), c, FURIA, 0.5, 0.16, 0.14, 4.0)
		Kit.estallido(_e(vista), c, FURIA, 14, 6.0, 0.25, 0.08, 0.0, 0.2)
		_destello_redondo(_e(vista), c, Color(0.75, 0.88, 1.0, 0.6), 1.1, 0.16)
		Kit.anillo(_e(vista), obj.global_position, 0.3, 1.4, AZUL_CHISPA + [BLANCO], 0.25, 18, 0.1, 1, 0.9)
		Kit.estallido(_e(vista), c, AZUL_CHISPA + FURIA, 16, 5.0, 0.3, 0.08, 0.0, 0.2)
		if n[0] % 2 == 1:
			Son.ef("hab_electricidad", c, -1.0, randf_range(1.0, 1.3))


## Destello redondo: una esfera translúcida que crece y se apaga (el de Kit.destello es un cubo).
static func _destello_redondo(e: Node, pos: Vector3, color: Color, radio: float, dur: float) -> void:
	var a := Kit.animado(e, pos, dur)
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = 18
	sm.rings = 9
	mi.mesh = sm
	var m := Kit.mat_propio(color)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		mi.scale = Vector3.ONE * radio * (0.4 + f)
		m.albedo_color.a = color.a * (1.0 - f)


## Esfera de rayo: capa azul translúcida que late, núcleo blanco, halo grande y suave, cubitos que giran alrededor en
## dos órbitas cruzadas, arcos cortos que chisporrotean y chispas que se desprenden. Se borra sola a los `dur` s.
## escena: donde quedan las chispas; padre: a quién se pega (null = suelta, para Kit.proyectil).
static func _esfera_trueno(escena: Node, dur: float, radio: float, padre: Node = null) -> Node3D:
	var raiz := Kit.Animado.new()
	raiz.dur = maxf(0.01, dur)
	if padre != null:
		padre.add_child(raiz)
	var capas := []
	for d in [[radio * 1.9, Color(0.45, 0.65, 1.0, 0.18)], [radio, Color(0.5, 0.72, 1.0, 0.55)], [radio * 0.55, Color(1, 1, 1, 0.95)]]:
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = d[0]
		sm.height = d[0] * 2.0
		sm.radial_segments = 20
		sm.rings = 10
		mi.mesh = sm
		mi.material_override = Kit.mat_propio(d[1])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		raiz.add_child(mi)
		capas.append(mi)
	var orbita := []
	for i in 14:
		var cu := Kit.cubo(Kit.al_azar(AZUL_CHISPA + [BLANCO, RAYO[1]]), randf_range(0.07, 0.13))
		raiz.add_child(cu)
		orbita.append([cu, randf() * TAU, radio * randf_range(1.15, 1.6), 1.0 if i % 2 == 0 else -1.0, randf_range(5.0, 9.0)])
	var chispas := Kit.particulas(escena, Vector3.ZERO)
	chispas.mantener = true
	var acum := [0.0, 0.0]
	raiz.paso = func(nodo: Kit.Animado, f: float, dt: float) -> void:
		if not nodo.is_inside_tree():
			return
		var late := 1.0 + 0.12 * sin(nodo.t * 30.0)
		(capas[0] as Node3D).scale = Vector3.ONE * (1.0 + 0.2 * sin(nodo.t * 12.0))
		(capas[1] as Node3D).scale = Vector3.ONE * late
		(capas[2] as Node3D).scale = Vector3.ONE * (1.1 - 0.15 * sin(nodo.t * 40.0))
		for o in orbita:
			o[1] += o[4] * dt * o[3]
			var v := Vector3(cos(o[1]) * o[2], 0.0, sin(o[1]) * o[2])
			v = v.rotated(Vector3.RIGHT, 0.9 if o[3] > 0 else -0.9)
			(o[0] as Node3D).position = v
			(o[0] as Node3D).rotation += Vector3(4, 3, 0) * dt
		acum[0] += dt
		while acum[0] > 0.02:
			acum[0] -= 0.02
			var d := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
			chispas.agregar(nodo.global_position + d * radio, d * randf_range(2.0, 4.5), Kit.al_azar(AZUL_CHISPA + [BLANCO]),
					0.07, 0.3)
		acum[1] += dt
		while acum[1] > 0.035:
			acum[1] -= 0.035
			var a := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
			var b := (a + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.9).normalized()
			var amarillo := randf() < 0.6
			Kit.rayo(nodo, nodo.global_position + a * radio * 0.8, nodo.global_position + b * radio * randf_range(2.0, 3.2),
					FURIA if amarillo else ([BLANCO] + AZUL_CHISPA), 0.22, 0.1, 0.07 if amarillo else 0.05, 8.0)
	raiz.al_final = func(_n: Kit.Animado) -> void:
		chispas.mantener = false
	return raiz


## Lord of Vermilion (id esfinge__campo_estatico; como en el Ragnarok): nubes negras sobre el área y en cada oleada
## una explosión de puro trueno: en un instante caen decenas de rayos por todo el círculo a la vez, saltan arcos de
## rayo entre puntos del suelo, un domo de luz azul y blanca estalla y se abre un anillo eléctrico con chispas.
## Amarillo eléctrico fuerte (los rayos de furia).
const FURIA := [Color(1.0, 0.85, 0.05), Color(1.0, 0.95, 0.3), Color(1.0, 0.72, 0.0), Color(1, 1, 0.85)]
const TRUENO := [Color(0.6, 0.8, 1.0), Color(1, 1, 1), Color(0.35, 0.55, 1.0), Color(1.0, 1.0, 0.65)]

static func campo_estatico(ctx: Dictionary) -> void:
	var c: Vector3 = ctx["punto"]
	var mec: Dictionary = ctx["mec"]
	var radio := float(mec.get("radio", 3.5))
	var cada := float(mec.get("cada", 0.9))
	var olas := int(mec.get("golpes", 4))
	var t0 := float(ctx["t_impacto"])
	var total := t0 + olas * cada + 0.6
	Kit.nube(_e(ctx), c + Vector3(0, 7.5, 0), radio + 1.5,
			[Color(0.1, 0.1, 0.16), Color(0.18, 0.17, 0.26), Color(0.06, 0.06, 0.1)], total, 1.0, 50, 1.0)
	Kit.marca_suelo(_e(ctx), c, radio + 0.2, Color(0.45, 0.5, 0.95, 0.35), total, "circulo", true, 1.5)
	# aviso: chispas que suben del suelo antes de la primera explosión
	Kit.chispas_suben(_e(ctx), c, TRUENO, 26, radio, 1.5, t0 + 0.2, 0.08)
	for w in olas:
		_tras(ctx, t0 + w * cada, func() -> void: _explosion_trueno(ctx, c, radio))
	var vista := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		Kit.rayo(_e(vista), obj.global_position + Vector3(0, 7.0, 0), _pecho(obj, 1.0), TRUENO, 0.4, 0.2, 0.15, 3.0)
		Kit.estallido(_e(vista), _pecho(obj, 1.0), TRUENO, 10, 4.0, 0.3, 0.09, 0.0, 0.2)


## Una oleada del Lord of Vermilion: todo el círculo estalla en truenos a la vez.
static func _explosion_trueno(ctx: Dictionary, c: Vector3, radio: float) -> void:
	var e := _e(ctx)
	Son.ef("hab_electricidad", c, 3.0, randf_range(0.6, 0.75))
	Son.ef("impacto_magia", c, 2.0, randf_range(0.7, 0.85))
	Son.ef("hab_electricidad", c, 0.0, randf_range(1.1, 1.3))
	# domo de luz: un destello grande azul y otro blanco más chico adentro
	Kit.destello(e, c + Vector3(0, 1.2, 0), Color(0.55, 0.65, 1.0, 0.45), radio * 2.4, 0.3)
	Kit.destello(e, c + Vector3(0, 0.8, 0), Color(1, 1, 1, 0.6), radio * 1.3, 0.2)
	Kit.anillo(e, c, 0.4, radio + 0.6, TRUENO, 0.35, 36, 0.22, 2, 0.15, 0.5)
	# rayos del cielo por todo el círculo, casi a la vez (más en el centro y en el borde para que se lea el círculo)
	for k in 44:
		var ang := randf() * TAU
		var r := (radio * randf_range(0.85, 1.0)) if k % 3 == 0 else sqrt(randf()) * radio
		var p := c + Vector3(cos(ang) * r, 0.0, sin(ang) * r)
		var amarillo := k % 2 == 0
		_tras(ctx, randf() * 0.4, func() -> void:
			Kit.rayo(e, p + Vector3(randf_range(-1.0, 1.0), randf_range(5.5, 8.0), randf_range(-1.0, 1.0)), p + Vector3(0, 0.1, 0),
					FURIA if amarillo else TRUENO, 0.75, 0.24, 0.2 if amarillo else 0.15, 3.0)
			Kit.estallido(e, p + Vector3(0, 0.2, 0), FURIA + TRUENO, 7, 5.0, 0.3, 0.09, 8.0, 0.6))
	# arcos de trueno que saltan por el suelo entre puntos del círculo
	for k in 22:
		var a1 := randf() * TAU
		var a2 := a1 + randf_range(0.6, 2.2)
		var p1 := c + Vector3(cos(a1), 0, sin(a1)) * sqrt(randf()) * radio + Vector3(0, 0.4, 0)
		var p2 := c + Vector3(cos(a2), 0, sin(a2)) * sqrt(randf()) * radio + Vector3(0, 0.4, 0)
		_tras(ctx, randf() * 0.45, func() -> void: Kit.rayo(e, p1, p2, FURIA, 0.6, 0.22, 0.16, 3.5))
	# chispas que saltan hacia afuera
	Kit.estallido(e, c + Vector3(0, 0.4, 0), TRUENO + FURIA + FURIA, 70, radio * 2.8, 0.5, 0.12, 4.0, 0.3, true)
	Kit.destello(e, c + Vector3(0, 0.6, 0), Color(1.0, 0.95, 0.4, 0.4), radio * 1.8, 0.22)
	# rayos amarillos que salen disparados del centro hacia el borde, como una explosión
	for k in 10:
		var ang := TAU * k / 10.0 + randf_range(-0.2, 0.2)
		var fin := c + Vector3(cos(ang), 0, sin(ang)) * radio * randf_range(0.9, 1.15) + Vector3(0, 0.3, 0)
		_tras(ctx, randf() * 0.12, func() -> void: Kit.rayo(e, c + Vector3(0, 0.8, 0), fin, FURIA, 0.55, 0.22, 0.18, 3.0))


# ================================================================== MAU EGIPCIO

## Disparo cargado (como la Q de Varus): la carga se ve mientras se mantiene el botón (lanzador.gd, _seguir_tension);
## al soltar sale la flecha tensada con estela verde y anillo de viento, más grande cuanto más lejos llega.
static func disparo_cargado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = (ctx["punto"] as Vector3) - q.global_position   # los demás jugadores lo ven por el punto de la red
	var largo := Vector2(p.x, p.z).length()
	if largo < 1.0:
		largo = float(ctx["mec"].get("alcance", 10))
	var f := clampf((largo - 7.0) / 8.0, 0.0, 1.0)              # cuánto se cargó (7 a 15 bloques)
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.6
	var hasta: Vector3 = desde + (ctx["dir"] as Vector3) * largo
	_anillo_vertical(_e(ctx), desde, ctx["dir"], 0.4 + 0.4 * f, [BLANCO, VERDE_CLARO[0]], 0.4, 1.6 + 1.4 * f)
	if f >= 0.99:
		Kit.destello(_e(ctx), desde, Color(0.8, 1.0, 0.7, 0.9), 1.6, 0.2)
	var flecha := _flecha()
	flecha.scale = Vector3.ONE * (1.0 + 0.6 * f)
	var brillo := Kit.cubo(Color(0.6, 1.0, 0.55, 0.7), 0.3)
	brillo.position = Vector3(0, 0, 0.9)
	brillo.scale = Vector3.ONE * (0.4 + 0.6 * f)
	flecha.add_child(brillo)
	Kit.proyectil(_e(ctx), flecha, desde, hasta, Lanzador.VEL_FLECHA_TENSA, VERDE_CLARO + VERDE)


## Flecha con punta de luz que deja un túnel de anillos blancos en su camino.
static func flecha_perforante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo: float = float(ctx["mec"].get("alcance", 10))
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.5
	var flecha := _flecha([Color(0.55, 0.38, 0.22)], Color(1, 1, 0.85))
	var luz := Kit.cubo(Color(1, 1, 0.85, 0.7), 0.3)
	luz.position = Vector3(0, 0, 1.0)
	flecha.add_child(luz)
	Kit.proyectil(_e(ctx), flecha, desde, desde + ctx["dir"] * largo, 22.0, [BLANCO])
	for i in int(largo / 1.0):
		var c = desde + ctx["dir"] * (0.8 + i)
		_tras(ctx, (0.8 + i) / 22.0, func() -> void: _anillo_vertical(_e(ctx), c, ctx["dir"], 0.45, [BLANCO, Color(0.92, 0.96, 1.0)], 0.7, 1.2))


## Ojo dorado gigante sobre el gato por un instante; flechas con estela dorada todo el rato.
static func ojo_del_halcon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.sobre_cabeza(q, _g(G_OJO, {"X": ORO[2], "w": Color(1, 0.95, 0.7), "o": ORO[0], "k": Color(0.1, 0.07, 0.05)}, 0.16, 2), 1.0, 3.0, 0.2)
	Kit.aura(q, ORO, float(ctx["mec"].get("duracion", 8)), 0.5, 1.2, 0.08, 0.1)


## Abanico de 5 flechas con estelas verdes claras.
static func flecha_multiple(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.5
	for i in 5:
		var d: Vector3 = (ctx["dir"] as Vector3).rotated(Vector3.UP, deg_to_rad(-30.0 + i * 15.0))
		Kit.proyectil(_e(ctx), _flecha(), desde, desde + d * float(ctx["mec"].get("alcance", 8)), 18.0, VERDE_CLARO)


## Remolino de hojas en el lugar donde estaba y flecha que sale en el aire.
static func salto_atras(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var donde := q.global_position
	var hojas := []
	for i in 10:
		hojas.append(_g(G_HOJA, {"X": VERDE[i % 3]}, 0.09, 1))
	var marca := Kit.animado(_e(ctx), donde, 1.0)
	_orbita(marca, _e(ctx), hojas, 1.0, 0.8, 0.3, 1.5, 1.5)
	_tras(ctx, 0.18, func() -> void:
		var desde := _pecho(q, 1.6)
		var hasta: Vector3 = ctx["principal"].global_position + Vector3(0, 1.0, 0) if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else desde + ctx["dir"] * 8.0
		Kit.proyectil(_e(ctx), _flecha(), desde, hasta, Lanzador.VEL_PROYECTIL, VERDE_CLARO, func() -> void:
			Kit.estallido(_e(ctx), hasta, VERDE_CLARO, 10, 2.5, 0.3)))


## Flechas que suben al cielo y caen como lluvia en un círculo marcado en verde.
static func lluvia_de_flechas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = ctx["punto"]
	var dur: float = float(ctx["mec"].get("duracion", 5))
	for i in 5:
		var f := _flecha()
		f.rotation.x = -PI / 2.0
		var raiz := Node3D.new()
		raiz.add_child(f)
		Kit.proyectil(_e(ctx), raiz, _pecho(q, 1.3), _pecho(q, 1.3) + Vector3(randf_range(-0.5, 0.5), 9, randf_range(-0.5, 0.5)), 22.0, VERDE_CLARO)
	Kit.marca_suelo(_e(ctx), p, 3.0, Color(0.3, 0.85, 0.3, 0.35), dur, "circulo", true, 0.5)
	var crear := func() -> Node3D:
		var r := Node3D.new()
		var fl := _flecha()
		fl.rotation.x = PI / 2.0
		r.add_child(fl)
		return r
	var al_caer := func(pos: Vector3) -> void:
		Kit.estallido(_e(ctx), pos + Vector3(0, 0.1, 0), POLVO, 3, 1.5, 0.25, 0.08, 6.0)
	_tras(ctx, 0.4, func() -> void: Kit.lluvia(_e(ctx), p, 3.0, dur - 0.4, 0.06, crear, 8.0, 20.0, Vector3.ZERO, al_caer))


## Flecha con hojas; al pegar brotan enredaderas de cubitos verdes que amarran al enemigo.
static func flecha_de_enredadera(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var flecha := _flecha([Color(0.4, 0.3, 0.15)], VERDE[0], VERDE[1])
	for i in 3:
		var h := _g(G_HOJA, {"X": VERDE[i]}, 0.06, 1)
		h.position = Vector3(0.12 * (i - 1), 0.1, 0.25 * i)
		flecha.add_child(h)
	var desde: Vector3 = _pecho(q, 1.1) + ctx["dir"] * 0.5
	var hasta: Vector3 = ctx["punto"] + Vector3(0, 1.0, 0)
	Kit.proyectil(_e(ctx), flecha, desde, hasta, Lanzador.VEL_PROYECTIL, VERDE, func() -> void:
		Kit.estallido(_e(ctx), hasta, VERDE + VERDE_CLARO, 22, 3.0, 0.5, 0.13, 4.0, 0.6))


## Flor de espinas escondida en el pasto que se abre de golpe con espinas marrones.
static func trampa_de_espinas(ctx: Dictionary) -> void:
	var flor := Kit.vox([[-1, 0, -1, 3, 1, 3, VERDE[2]], [0, 1, 0, 1, 1, 1, Color(0.85, 0.35, 0.45)], [-2, 0, 0, 1, 1, 1, VERDE[0]],
			[2, 0, 0, 1, 1, 1, VERDE[0]], [0, 0, -2, 1, 1, 1, VERDE[0]], [0, 0, 2, 1, 1, 1, VERDE[0]]], 0.1)
	ctx["modelo_trampa"] = flor
	var vista_al_activar_trampa := _datos_visuales(ctx)
	ctx["al_activar_trampa"] = func(pos: Vector3, _obj: Node3D, _modelo_t: Node3D) -> void:
		flor.visible = false
		var espinas := []
		for i in 10:
			var ang := TAU * i / 10.0
			espinas.append([int(round(cos(ang) * 4)), 0, int(round(sin(ang) * 4)), 1, 6, 1, TIERRA[i % 2]])
			espinas.append([int(round(cos(ang) * 6)), 0, int(round(sin(ang) * 6)), 1, 3, 1, TIERRA[1]])
		var e := Kit.vox(espinas, 0.12)
		var a := Kit.animado(_e(vista_al_activar_trampa), pos, 1.2)
		a.add_child(e)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			e.scale = Vector3(1, clampf(f * 10.0, 0.05, 1.0) * clampf((1.0 - f) * 4.0, 0.05, 1.0), 1)
		Kit.estallido(_e(vista_al_activar_trampa), pos + Vector3(0, 0.3, 0), VERDE + TIERRA, 20, 3.5, 0.5)
	Kit.estallido(_e(ctx), ctx["quien"].global_position + ctx["dir"] * 2.0, VERDE, 8, 1.5, 0.3, 0.1, 4.0)


## Halcón de vóxeles que baja en picada del cielo y vuela en círculos sobre el objetivo.
static func halcon_companero(ctx: Dictionary) -> void:
	ctx["crear_invocacion"] = func(_i: int) -> Node3D:
		var cafe := Color(0.5, 0.33, 0.18)
		var h := Kit.vox([[-1, 0, -2, 3, 2, 5, cafe], [-1, 1, 3, 3, 2, 2, Color(0.95, 0.92, 0.85)], [0, 1, 5, 1, 1, 1, ORO[0]],
				[-6, 1, -1, 5, 1, 3, Color(0.42, 0.28, 0.15)], [2, 1, -1, 5, 1, 3, Color(0.42, 0.28, 0.15)],
				[-1, 0, -4, 3, 1, 2, Color(0.35, 0.22, 0.12)], [0, 2, 4, 1, 1, 1, Color(0.1, 0.08, 0.05)]], 0.11)
		var raiz := Node3D.new()
		raiz.add_child(h)
		var a := Kit.animado(raiz, Vector3.ZERO, 15.0)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			h.scale.x = 1.0 + 0.25 * sin(f * 15.0 * 14.0)       # aleteo
		return raiz
	var vista_golpe_invocacion := _datos_visuales(ctx)
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		var a := Kit.animado(nodo, nodo.global_position, 0.35)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			nodo.get_child(0).position.y = -2.2 * sin(f * PI)
		Kit.estallido(_e(vista_golpe_invocacion), _pecho(obj, 1.2), [Color(0.95, 0.92, 0.85), Color(0.6, 0.42, 0.25)], 8, 2.5, 0.4, 0.1, 2.0)


# ================================================================== ANGORA

## Columna de luz dorada suave sobre el aliado y cruces doradas chicas que suben.
static func luz_curativa(ctx: Dictionary) -> void:
	var obj: Node3D = ctx.get("aliado", ctx["quien"])
	if obj == null:
		obj = ctx["quien"]
	Kit.columna(_e(ctx), obj.global_position, Color(1.0, 0.88, 0.45, 0.4), 0.7, 7.0, 1.1)
	for i in 6:
		_tras(ctx, i * 0.12, func() -> void:
			var c := _g(G_CRUZ, {"X": ORO[i % 2]}, 0.09, 1)
			var ang := randf() * TAU
			Kit.proyectil(_e(ctx), c, obj.global_position + Vector3(cos(ang) * 0.6, 0.4, sin(ang) * 0.6),
					obj.global_position + Vector3(cos(ang) * 0.6, 2.6, sin(ang) * 0.6), 2.6))


## Círculo dorado en el suelo con runas cuadradas que giran y chispitas que suben.
static func circulo_de_luz(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["quien"].global_position
	var dur: float = float(ctx["mec"].get("duracion", 6))
	Kit.marca_suelo(_e(ctx), p, 3.0, Color(1.0, 0.85, 0.35, 0.35), dur, "circulo", true, 0.6)
	var runas := Kit.marca_suelo(_e(ctx), p, 2.0, Color(1.0, 0.9, 0.5, 0.0), dur, "cuadro", true, -0.9)
	runas.scale = Vector3.ONE
	var a := Kit.animado(_e(ctx), p, dur)
	var acum := [0.0]
	a.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
		acum[0] += dt
		if acum[0] > 0.35:
			acum[0] = 0.0
			Kit.chispas_suben(_e(ctx), n.global_position, ORO + [BLANCO], 5, 2.8, 2.0, 1.0, 0.1)


## Alas de luz blancas que envuelven al aliado KO; las estrellitas de KO se vuelven doradas y se elevan.
static func renacer(ctx: Dictionary) -> void:
	var obj: Node3D = ctx.get("aliado", null)
	if obj == null:
		return
	for lado in [-1, 1]:
		var ala := _g(G_ALA, {"X": Color(1, 1, 1, 1)}, 0.16, 1)
		if lado < 0:
			ala.scale.x = -1
		var a := Kit.animado(obj, obj.global_position, 1.4)
		var c := Kit.Cartel.new()
		c.add_child(ala)
		a.add_child(c)
		a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
			n.position = Vector3(0, 1.2, 0)
			ala.position.x = lado * lerpf(1.4, 0.35, ease(minf(f * 1.8, 1.0), 0.5))
			ala.rotation.z = lado * (0.6 - 0.5 * f)
			c.scale = Vector3.ONE * clampf((1.0 - f) * 4.0, 0.01, 1.0)
	for i in 3:
		var e := _g(G_ESTRELLA, {"X": ORO[0]}, 0.08, 1)
		Kit.proyectil(_e(ctx), e, obj.global_position + Vector3(cos(i * 2.1) * 0.6, 1.4, sin(i * 2.1) * 0.6),
				obj.global_position + Vector3(cos(i * 2.1) * 0.6, 4.0, sin(i * 2.1) * 0.6), 2.2, ORO, Callable(), 0.0, Vector3(0, 3, 0))
	Kit.columna(_e(ctx), obj.global_position, Color(1, 1, 1, 0.35), 0.8, 6.0, 1.2, false)


## Burbuja dorada transparente con borde de cubitos brillantes que se agrieta al gastarse (Estados.escudo).
static func escudo_de_luz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.estallido(_e(ctx), _pecho(q, 1.0), ORO + [BLANCO], 20, 2.5, 0.4, 0.12, 0.0, 0.0)
	if ctx["solo_visual"]:
		Estados.de(q).escudo(1.0, float(ctx["mec"].get("duracion", 6)))


## Gotas de agua celeste que caen y lavan; los efectos malos salen como humito gris.
static func purificar(ctx: Dictionary) -> void:
	var obj: Node3D = ctx.get("aliado", ctx["quien"])
	if obj == null:
		obj = ctx["quien"]
	var a := Kit.animado(obj, obj.global_position, 0.9)
	var gota := func() -> Node3D: return Kit.cubo(Kit.al_azar(CELESTE), 0.1)
	Kit.lluvia(a, obj.global_position, 0.8, 0.8, 0.03, gota, 3.5, 9.0)
	_tras(ctx, 0.5, func() -> void:
		Kit.nube(_e(ctx), obj.global_position + Vector3(0, 1.8, 0), 0.6, HUMO, 1.0, 1.2, 10, 0.25)
		Kit.chispas_suben(_e(ctx), obj.global_position, [HUMO[1], HUMO[0]], 10, 0.5, 2.5, 1.0, 0.14))


## Gran cúpula blanca con un pilar de luz al centro; plumas blancas cayendo.
static func santuario(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["quien"].global_position
	var dur: float = float(ctx["mec"].get("duracion", 5))
	_cupula(p, _e(ctx), 4.0, Color(1, 1, 1, 0.22), Color(1, 1, 0.9, 0.6), dur, 110)
	Kit.columna(_e(ctx), p, Color(1, 1, 0.92, 0.45), 0.6, 10.0, dur, true)
	var pluma := func() -> Node3D:
		var pl := _g(G_PLUMA, {"X": BLANCO}, 0.08, 1)
		pl.rotation = Vector3(randf(), randf(), randf())
		return pl
	Kit.lluvia(_e(ctx), p, 3.8, dur, 0.18, pluma, 5.0, 2.2, Vector3(0.3, 0, 0))


## Rayo blanco y dorado recto desde el bastón, con destello en forma de estrella al pegar.
static func rayo_sagrado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var desde: Vector3 = q.global_position + Vector3(0, 1.6, 0) + ctx["dir"] * 0.5
	var hasta: Vector3 = _pecho(ctx["principal"], 1.0) if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else desde + ctx["dir"] * 8.0
	Kit.rayo(_e(ctx), desde, hasta, [BLANCO], 0.0, 0.35, 0.22)
	Kit.rayo(_e(ctx), desde + Vector3(0, 0.12, 0), hasta + Vector3(0, 0.12, 0), [ORO[1]], 0.0, 0.35, 0.12)
	var e := _g(G_ESTRELLA, {"X": ORO[1]}, 0.16, 2)
	var c := Kit.Cartel.new()
	c.add_child(e)
	var a := Kit.animado(_e(ctx), hasta, 0.45)
	a.add_child(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		c.scale = Vector3.ONE * (0.3 + 1.2 * ease(f, 0.3)) * clampf((1.0 - f) * 3.0, 0.0, 1.0)
		e.rotation.z = f * 2.0


## Martillo dorado de luz que baja del cielo y golpea el suelo con onda dorada.
static func martillo_de_luz(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	var t: float = float(ctx["t_impacto"])
	var martillo := Kit.vox([[-1, 0, -1, 2, 9, 2, ORO[2]], [-4, 9, -2, 8, 4, 4, ORO[0]], [-4, 10, -2, 1, 2, 4, ORO[1]]], 0.14)
	martillo.rotation.x = PI
	var raiz := Node3D.new()
	raiz.add_child(martillo)
	Kit.proyectil(_e(ctx), raiz, p + Vector3(0, 10, 0), p + Vector3(0, 1.8, 0), 8.2 / maxf(0.1, t), ORO, func() -> void:
		Kit.anillo(_e(ctx), p, 0.4, 2.8, ORO + [BLANCO], 0.5, 30, 0.2, 2, 0.1, 0.4)
		Kit.destello(_e(ctx), p + Vector3(0, 0.5, 0), Color(1, 0.88, 0.4, 0.8), 2.2, 0.25)
		Kit.estallido(_e(ctx), p + Vector3(0, 0.2, 0), ORO, 20, 3.5, 0.4, 0.13, 8.0, 0.6))


## Columna gigante de luz blanca desde el cielo y anillo dorado que sana a los aliados.
static func juicio(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	Kit.marca_suelo(_e(ctx), p, 3.0, Color(1, 1, 0.9, 0.3), float(ctx["t_impacto"]) + 0.2, "circulo", true, 1.0)
	_tras(ctx, float(ctx["t_impacto"]) - 0.15, func() -> void:
		Kit.columna(_e(ctx), p, Color(1, 1, 1, 0.6), 1.6, 16.0, 1.1, true)
		_tras(ctx, 0.15, func() -> void:
			Kit.anillo(_e(ctx), p, 0.6, 4.0, ORO, 0.7, 36, 0.22, 1, 0.15)
			Kit.estallido(_e(ctx), p + Vector3(0, 0.4, 0), [BLANCO] + ORO, 36, 5.0, 0.6, 0.15, 6.0, 0.6)
			for i in 5:
				var c := _g(G_CRUZ, {"X": Color(0.5, 1.0, 0.5)}, 0.09, 1)
				var ang := TAU * i / 5.0
				Kit.proyectil(_e(ctx), c, p + Vector3(cos(ang) * 2.5, 0.4, sin(ang) * 2.5), p + Vector3(cos(ang) * 2.5, 2.4, sin(ang) * 2.5), 2.5)))


# ================================================================== GATO NEGRO

## Dos cortes cruzados en X de color violeta oscuro.
static func doble_punalada(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var centro: Vector3 = ctx["principal"].global_position if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else q.global_position + ctx["dir"] * 1.2
	var base: Vector3 = centro - ctx["dir"] * 1.1
	Kit.corte_arco(_e(ctx), base, ctx["dir"], 1.1, -0.8, 0.8, VIOLETA_OSC, 0.3, 1.0, 2, 0.13, 0.75)
	_tras(ctx, 0.15, func() -> void:
		Kit.corte_arco(_e(ctx), base, ctx["dir"], 1.1, 0.8, -0.8, VIOLETA_OSC, 0.3, 1.0, 2, 0.13, -0.75))


## Seis dagas plateadas que salen en estrella girando.
static func abanico_de_dagas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for i in 6:
		var ang := TAU * i / 6.0
		var d := Vector3(cos(ang), 0, sin(ang))
		var daga := Kit.vox([[0, 0, 0, 1, 1, 5, PLATA[0]], [-1, 0, -1, 3, 1, 1, Color(0.75, 0.6, 0.25)], [0, 0, -3, 1, 1, 2, Color(0.35, 0.22, 0.15)]], 0.1)
		Kit.proyectil(_e(ctx), daga, _pecho(q, 1.0) + d * 0.4, _pecho(q, 1.0) + d * 4.2, 14.0, [Color(0.8, 0.82, 0.9, 0.7)], Callable(), 0.0, Vector3(0, 18, 0), 0.08)


## El gato se vuelve una silueta negra que salta entre enemigos dejando cortes violetas.
static func danza_de_cuchillas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	var dur: float = float(ctx["mec"].get("golpes", 10)) * float(ctx["mec"].get("cada", 0.3)) + 0.2
	var sil := Kit.silueta(m, Color(0.06, 0.04, 0.09, 0.92))
	var ojos := Kit.vox([[-2, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)], [1, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)]], 0.08, false)
	ojos.position = Vector3(0, 1.55, 0.42)
	sil.add_child(ojos)
	var a := Kit.animado(_e(ctx), q.global_position, dur)
	a.add_child(sil)
	sil.rotation.y = m.rotation.y
	m.visible = false
	var meta := [q.global_position, sil]       # la silueta va en la lista: puede borrarse antes del último golpe
	var vista_al_golpe := _datos_visuales(ctx)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		if not is_instance_valid(meta[1]) or not is_instance_valid(obj):
			return
		var lado := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
		meta[0] = obj.global_position + lado * (0.9 + float(obj.get("radio") if obj.get("radio") != null else 0.3))
		(meta[1] as Node3D).rotation.y = atan2(-lado.x, -lado.z)
		Kit.corte_arco(_e(vista_al_golpe), obj.global_position, -lado, 0.9, -0.9, 0.9, VIOLETA, 0.25, 1.0, 2, 0.12, randf_range(-0.9, 0.9))
	a.paso = func(n: Kit.Animado, f: float, dt: float) -> void:
		n.global_position = n.global_position.lerp(meta[0], clampf(18.0 * dt, 0.0, 1.0))
		sil.position.y = absf(sin(f * dur * 10.0)) * 0.6
	a.al_final = func(_n: Kit.Animado) -> void:
		m.visible = true
		Kit.estallido(_e(ctx), _pecho(q, 0.9), VIOLETA_OSC, 16, 2.5, 0.4)
	if ctx["solo_visual"] and ctx["principal"] != null:
		for i in 6:
			_tras(ctx, i * 0.4, func() -> void:
				if is_instance_valid(ctx["principal"]):
					(ctx["al_golpe"] as Callable).call(ctx["principal"]))


## Charco negro bajo el gato, desaparece y sale del charco que aparece detrás del enemigo.
static func paso_sombrio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	Kit.marca_suelo(_e(ctx), q.global_position, 0.8, Color(0.05, 0.03, 0.08, 0.85), 0.7, "circulo", false)
	var y0 := m.position.y
	var baja := Kit.animado(q, q.global_position, 0.22)
	baja.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.position.y = y0 - 2.0 * f
	var destino: Vector3 = ctx.get("destino", q.global_position + ctx["dir"] * 3.0)
	_tras(ctx, 0.15, func() -> void:
		Kit.marca_suelo(_e(ctx), destino, 0.8, Color(0.05, 0.03, 0.08, 0.85), 0.8, "circulo", false))
	_tras(ctx, 0.26, func() -> void:
		var sube := Kit.animado(q, q.global_position, 0.25)
		sube.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: m.position.y = -2.0 * (1.0 - f)
		sube.al_final = func(_n: Kit.Animado) -> void: m.position.y = 0.0
		Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.2, 0), VIOLETA_OSC + [Color(0.05, 0.03, 0.08)], 14, 2.0, 0.4, 0.12, 2.0))


## El gato se vuelve casi transparente con borde violeta; solo se ven sus ojos amarillos.
static func invisible(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.estallido(_e(ctx), _pecho(q, 0.9), VIOLETA, 16, 2.0, 0.4, 0.1, 0.0, 0.1)
	if ctx["solo_visual"]:
		var m := _modelo(q)
		m.visible = false
		var cuerpo := cuerpo_invisible(q)
		_tras(ctx, float(ctx["mec"].get("duracion", 5)), func() -> void:
			m.visible = true
			if is_instance_valid(cuerpo):
				cuerpo.queue_free())


## Cuerpo casi transparente con borde violeta y ojos amarillos (Invisible). Lo usa también el Lanzador.
static func cuerpo_invisible(q: Node3D) -> Node3D:
	var m := _modelo(q)
	var vis := m.visible
	m.visible = true
	var raiz := Node3D.new()
	var borde := Kit.silueta(m, Color(0.65, 0.35, 0.95, 0.22))
	borde.scale = Vector3.ONE * 1.05
	raiz.add_child(borde)
	var cuerpo := Kit.silueta(m, Color(0.85, 0.8, 0.95, 0.08))
	raiz.add_child(cuerpo)
	var ojos := Kit.vox([[-2, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)], [1, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)]], 0.08, false)
	ojos.position = Vector3(0.04, 1.55, 0.42)
	raiz.add_child(ojos)
	m.visible = vis
	var seguidor := Kit.animado(q, q.global_position, 3600.0)
	seguidor.add_child(raiz)
	seguidor.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		raiz.rotation.y = m.rotation.y
	return seguidor


## Tres copias negras con ojos amarillos que se despegan de su sombra.
static func mil_sombras(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	ctx["crear_invocacion"] = func(_i: int) -> Node3D:
		var sil := Kit.silueta(m, Color(0.05, 0.03, 0.08, 0.95))
		var ojos := Kit.vox([[-2, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)], [1, 0, 0, 1, 1, 1, Color(1, 0.9, 0.2)]], 0.08, false)
		ojos.position = Vector3(0.04, 1.55, 0.42)
		sil.add_child(ojos)
		var raiz := Node3D.new()
		raiz.add_child(sil)
		var a := Kit.animado(raiz, Vector3.ZERO, 0.6)
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			sil.position.y = -1.6 * (1.0 - ease(f, 0.4))
			sil.scale = Vector3(1, maxf(0.05, f), 1)
		return raiz
	var vista_golpe_invocacion := _datos_visuales(ctx)
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		Kit.corte_arco(_e(vista_golpe_invocacion), obj.global_position, (obj.global_position - nodo.global_position).normalized(), 0.7, -0.7, 0.7, VIOLETA_OSC, 0.25, 1.0, 1, 0.1)
	Kit.marca_suelo(_e(ctx), q.global_position, 1.4, Color(0.05, 0.03, 0.08, 0.7), 0.8, "circulo", false)


## Las dagas gotean cubitos verdes y dejan burbujas verdes en el enemigo.
static func dagas_envenenadas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur: float = float(ctx["mec"].get("duracion", 8))
	for lado in [-1, 1]:
		var a := Kit.animado(q, q.global_position, dur)
		var p := Kit.Particulas.new()
		p.gravedad = 6.0
		p.mantener = true
		a.add_child(p)
		var acum := [0.0]
		a.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
			n.position = Vector3.ZERO
			acum[0] += dt
			if acum[0] > 0.12:
				acum[0] = 0.0
				var r := _modelo(q).rotation.y
				var mano := Vector3(lado * 0.55, 0.75, 0.25).rotated(Vector3.UP, r)
				p.agregar(mano, Vector3(0, -0.5, 0), Kit.al_azar(VERDE_CLARO + [VERDE[0]]), 0.09, 0.5)
	Kit.estallido(_e(ctx), _pecho(q, 0.8), VERDE + VERDE_CLARO, 14, 2.0, 0.4)


## Nube gris de cubos que se infla; adentro los enemigos tienen signos de pregunta.
static func bomba_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	Kit.nube(_e(ctx), q.global_position, 3.0, HUMO + [Color(0.62, 0.6, 0.62)], float(ctx["mec"].get("duracion", 4)), 2.2, 55, 0.75)
	Kit.estallido(_e(ctx), q.global_position + Vector3(0, 0.3, 0), HUMO, 20, 3.0, 0.5, 0.25, 0.0, 0.2, true)


## Trébol de cuatro hojas dorado que aparece y estalla en monedas.
static func golpe_de_suerte(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var obj: Node3D = ctx["principal"] if ctx["principal"] != null and is_instance_valid(ctx["principal"]) else null
	var p: Vector3 = (obj.global_position + Vector3(0, _alto(obj) + 0.9, 0)) if obj else _pecho(q, 2.6) + ctx["dir"] * 1.2
	var trebol := _g(G_TREBOL, {"X": ORO[0], "o": ORO[2]}, 0.12, 2)
	var c := Kit.Cartel.new()
	c.add_child(trebol)
	var a := Kit.animado(_e(ctx), p, 0.55)
	a.add_child(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		c.scale = Vector3.ONE * (0.2 + ease(f, 0.3)) * (1.0 + 0.1 * sin(f * 40.0))
	a.al_final = func(_n: Kit.Animado) -> void:
		var pm := Kit.particulas(_e(ctx), p, 9.0, 0.5)
		for i in 16:
			var mon := _g(G_MONEDA, {"X": ORO[2], "o": ORO[1]}, 0.06, 1)
			var raiz := Kit.Animado.new()
			raiz.dur = 1.0
			raiz.add_child(mon)
			var v := Vector3(randf_range(-1, 1), randf_range(0.6, 1.4), randf_range(-1, 1)) * 3.5
			_e(ctx).add_child(raiz)
			raiz.global_position = p
			raiz.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
				v.y -= 9.0 * dt
				n.global_position += v * dt
				mon.rotation.y += dt * 9.0
		pm.queue_free()


# ================================================================== SIAMÉS

## Muchos puños fantasma naranjas al frente, uno tras otro.
static func rafaga_de_punos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	for i in int(ctx["mec"].get("golpes", 5)) + 2:
		_tras(ctx, i * 0.08, func() -> void:
			var puno := _g(G_PUNO, {"X": Color(1.0, 0.6, 0.2, 1.0)}, 0.09, 2)
			var lado: Vector3 = Vector3(ctx["dir"].z, 0, -ctx["dir"].x) * randf_range(-0.45, 0.45)
			var desde: Vector3 = _pecho(q, 1.0 + randf_range(-0.2, 0.3)) + lado + ctx["dir"] * 0.3
			Kit.proyectil(_e(ctx), puno, desde, desde + ctx["dir"] * 1.6, 9.0, [Color(1.0, 0.7, 0.35)], func() -> void:
				Kit.estallido(_e(ctx), desde + ctx["dir"] * 1.6, NARANJA + [BLANCO], 5, 2.0, 0.2, 0.08, 0.0, 0.0)))


## Estela naranja en arco y círculo de impacto con cubitos blancos.
static func patada_voladora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var t: float = float(ctx["t_impacto"])
	Kit.estela(q, _e(ctx), NARANJA, t, 0.015, 1.4, 0.16, 0.45)
	_tras(ctx, t, func() -> void:
		Kit.anillo(_e(ctx), q.global_position + ctx["dir"] * 0.6, 0.3, 1.8, NARANJA, 0.4, 22, 0.18, 1, 0.12)
		Kit.estallido(_e(ctx), q.global_position + ctx["dir"] * 0.6 + Vector3(0, 0.5, 0), [BLANCO], 22, 4.0, 0.4, 0.12, 6.0, 0.6))


## Dragón chino de cubitos naranjas que sale del puño y avanza en línea.
static func puno_del_dragon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo: float = float(ctx["mec"].get("alcance", 10))
	var desde: Vector3 = _pecho(q, 1.0) + ctx["dir"] * 0.5
	var lado: Vector3 = Vector3(ctx["dir"].z, 0, -ctx["dir"].x)
	var dur := 0.9
	var a := Kit.animado(_e(ctx), desde, dur + 0.4)
	var cabeza := Kit.vox([[-2, -1, 0, 4, 3, 4, NARANJA[0]], [-2, -1, 4, 4, 2, 2, NARANJA[1]], [-2, 2, 1, 1, 2, 1, Color(1, 0.9, 0.4)],
			[1, 2, 1, 1, 2, 1, Color(1, 0.9, 0.4)], [-2, 1, 3, 1, 1, 1, Color(0.1, 0.05, 0.02)], [1, 1, 3, 1, 1, 1, Color(0.1, 0.05, 0.02)],
			[-3, -1, 4, 1, 1, 2, Color(1, 0.85, 0.3)], [2, -1, 4, 1, 1, 2, Color(1, 0.85, 0.3)]], 0.12)
	cabeza.rotation.y = atan2(ctx["dir"].x, ctx["dir"].z)
	a.add_child(cabeza)
	var cuerpo := []
	for i in 14:
		var c := Kit.cubo(NARANJA[i % 3] if i % 4 else Color(1, 0.85, 0.3), 0.32 - i * 0.012)
		a.add_child(c)
		cuerpo.append(c)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		var avance := clampf(f * (dur + 0.4) / dur, 0.0, 1.0) * largo
		for i in cuerpo.size():
			var d := maxf(0.0, avance - (i + 1) * 0.35)
			(cuerpo[i] as Node3D).position = ctx["dir"] * d + lado * sin(d * 1.6) * 0.45 + Vector3(0, cos(d * 1.6) * 0.25, 0)
			(cuerpo[i] as Node3D).visible = avance > (i + 1) * 0.35 and f < 0.97
		cabeza.position = ctx["dir"] * avance + lado * sin(avance * 1.6) * 0.45 + Vector3(0, cos(avance * 1.6) * 0.25, 0)
		cabeza.visible = f < 0.97
	a.al_final = func(_n: Kit.Animado) -> void:
		Kit.estallido(_e(ctx), desde + ctx["dir"] * largo, NARANJA, 26, 3.5, 0.5)


## Remolino de viento blanco con hojas que gira alrededor del monje.
static func torbellino(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur: float = float(ctx["mec"].get("duracion", 2))
	var cosas := []
	for i in 24:
		cosas.append(Kit.cubo(Color(1, 1, 1, 0.85) if i % 4 else Color(0.92, 0.96, 1.0), 0.15))
	for i in 6:
		cosas.append(_g(G_HOJA, {"X": VERDE[i % 3]}, 0.08, 1))
	var a := Kit.animado(q, q.global_position, dur)
	for c in cosas:
		a.add_child(c)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3.ZERO
		for i in cosas.size():
			var k := float(i) / cosas.size()
			var ang := TAU * (f * dur * 2.2 + k * 3.0)
			var r := 1.2 + 1.6 * fmod(k * 3.0, 1.0)
			(cosas[i] as Node3D).position = Vector3(cos(ang) * r, 0.2 + 2.0 * k, sin(ang) * r)
		n.scale = Vector3.ONE * clampf((1.0 - f) * 6.0, 0.05, 1.0)


## El monje deja copias transparentes celestes detrás al correr.
static func paso_del_viento(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	for i in 6:
		_tras(ctx, i * 0.06, func() -> void:
			var sil := Kit.silueta(m, Color(0.55, 0.85, 1.0, 0.45))
			sil.rotation.y = m.rotation.y
			var a := Kit.animado(_e(ctx), q.global_position, 0.5)
			a.add_child(sil)
			var mat: StandardMaterial3D = sil.get_meta("material")
			a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void: mat.albedo_color.a = 0.45 * (1.0 - f))
	Kit.estela(q, _e(ctx), CELESTE + [BLANCO], 0.4, 0.03, 0.3, 0.1, 0.4)


## Tornado alto de cubitos grises y blancos que avanza levantando a los enemigos.
static func tornado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var largo: float = float(ctx["mec"].get("alcance", 10))
	var dur := 1.6
	var a = Kit.animado(_e(ctx), q.global_position + ctx["dir"] * 0.8, dur)
	var cubos := []
	for i in 70:
		var c := Kit.cubo(GRISES[i % 3] if i % 3 else Color(0.95, 0.95, 0.97), 0.2)
		a.add_child(c)
		cubos.append(c)
	var inicio: Vector3 = q.global_position + ctx["dir"] * 0.8
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.global_position = inicio + ctx["dir"] * largo * f
		for i in cubos.size():
			var k := float(i) / cubos.size()
			var ang := TAU * (f * 6.0 + k * 7.0)
			var r := 0.3 + 1.3 * k
			(cubos[i] as Node3D).position = Vector3(cos(ang) * r, k * 4.2, sin(ang) * r)
		n.scale = Vector3.ONE * clampf(f * 8.0, 0.1, 1.0) * clampf((1.0 - f) * 6.0, 0.1, 1.0)
	ctx["al_golpe"] = func(obj: Node3D) -> void:
		var vis := _modelo(obj)
		var y0 := vis.position.y
		var sube := Kit.animado(obj, obj.global_position, 0.9)
		sube.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			vis.position.y = y0 + 1.8 * sin(f * PI)
			vis.rotation.y += 0.3
	ctx["t_impacto"] = 0.4


## El monje flota en posición de loto con aura celeste y círculos de agua bajo él.
static func meditacion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur: float = float(ctx["mec"].get("duracion", 2))
	var m := _modelo(q)
	var a := Kit.animado(q, q.global_position, dur)
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		m.position.y = 0.55 * clampf(f * 6.0, 0.0, 1.0) * clampf((1.0 - f) * 6.0, 0.0, 1.0) + 0.06 * sin(f * 20.0)
	a.al_final = func(_n: Kit.Animado) -> void: m.position.y = 0.0
	Kit.aura(q, CELESTE + [BLANCO], dur, 0.7, 2.0, 0.04, 0.12)
	for i in 4:
		_tras(ctx, i * dur / 4.0, func() -> void:
			Kit.anillo(_e(ctx), q.global_position, 0.3, 1.8, [Color(0.4, 0.7, 1.0), Color(0.6, 0.85, 1.0)], 0.7, 20, 0.12, 1, 0.08))


## Huella de una palma azul que atraviesa al enemigo y sale por detrás.
static func palma_interior(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var palma := _g(G_PALMA, {"X": Color(0.35, 0.55, 1.0)}, 0.11, 1)
	var desde: Vector3 = _pecho(q, 1.0) + ctx["dir"] * 0.4
	var hasta: Vector3 = desde + ctx["dir"] * 4.0
	var raiz := Node3D.new()
	raiz.add_child(palma)
	Kit.proyectil(_e(ctx), raiz, desde, hasta, 12.0, AZUL, func() -> void:
		Kit.estallido(_e(ctx), hasta, AZUL, 10, 2.0, 0.3))


## Lluvia de palmas azules que caen desde arriba sobre el área.
static func mil_palmas(ctx: Dictionary) -> void:
	var p: Vector3 = ctx["punto"]
	Kit.marca_suelo(_e(ctx), p, 3.0, Color(0.3, 0.5, 1.0, 0.25), 1.8, "circulo", true)
	var palma := func() -> Node3D:
		var pa := _g(G_PALMA, {"X": Kit.al_azar(AZUL)}, 0.1, 1)
		pa.rotation.x = -PI / 2.0
		var r := Node3D.new()
		r.add_child(pa)
		return r
	var al_caer := func(pos: Vector3) -> void:
		Kit.estallido(_e(ctx), pos + Vector3(0, 0.1, 0), AZUL, 5, 2.0, 0.25, 0.1, 4.0)
	Kit.lluvia(_e(ctx), p, 2.6, 1.6, 0.09, palma, 6.0, 16.0, Vector3.ZERO, al_caer)
# ================================================================== GATO RUBIO (SAMURÁI)
## Colores del samurái: pétalos de cerezo, oro de la armadura, rojo del sol naciente y el blanco del filo.
## (La energía en la katana, la estela del tajo y el impacto los pone golpe_arma.gd.)

const SAKURA := [Color(1.0, 0.63, 0.82), Color(1.0, 0.8, 0.9), Color(0.95, 0.5, 0.72)]
const FILO := [Color(1, 1, 1), Color(1.0, 0.86, 0.94), Color(1.0, 0.63, 0.82)]
const SOL := [Color(0.88, 0.12, 0.16), Color(1.0, 0.3, 0.28)]
const G_EQUIS := ["X...X", ".X.X.", "..X..", ".X.X.", "X...X"]
const G_ESTANDARTE := ["kwwwwwww", "kwwwrrww", "kwwrrrrw", "kwwrrrrw", "kwwwrrww", "kwwwwwww", "k.......", "k.......",
		"k......."]


## Pétalo de cerezo de cubitos (2 × 1, uno más claro).
static func _petalo(tam := 0.07) -> Node3D:
	return Kit.vox([[0, 0, 0, 2, 1, 1, SAKURA[0]], [1, 0, 0, 1, 1, 1, SAKURA[1]]], tam, false)


## Puñado de pétalos que salen de `pos` y caen flotando.
static func _lluvia_petalos(escena: Node, pos: Vector3, n := 14, rapidez := 2.5, vida := 1.2) -> void:
	Kit.estallido(escena, pos, SAKURA, n, rapidez, vida, 0.08, 0.8, 0.6)


## Tajo del cerezo: abanico rosa de 120° delante y pétalos que vuelan en la dirección del corte.
static func tajo_del_cerezo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dir: Vector3 = ctx["dir"]
	var alc: float = float(ctx["mec"].get("alcance", 2.5))
	Kit.corte_arco(_e(ctx), q.global_position, dir, alc, -1.05, 1.05, FILO, 0.32, 1.0, 3, 0.16)
	Kit.corte_arco(_e(ctx), q.global_position, dir, alc * 0.7, -0.9, 0.9, [SAKURA[1], SAKURA[0]], 0.28, 0.85, 2, 0.12)
	for i in 5:
		var ang := lerpf(-1.0, 1.0, i / 4.0)
		var d := dir.rotated(Vector3.UP, ang)
		_lluvia_petalos(_e(ctx), q.global_position + d * alc * 0.8 + Vector3(0, 1.0, 0), 5, 2.0, 1.0)


## Corte en cruz: dos tajos dorados que se cruzan; en el enemigo queda una X que se rompe en chispas.
static func corte_en_cruz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var cada: float = float(ctx["mec"].get("cada", 0.25))
	for i in 2:
		_tras(ctx, i * cada, func() -> void:
			var obj: Node3D = ctx["principal"]
			var dir: Vector3 = ctx["dir"]
			if obj != null and is_instance_valid(obj):
				dir = Vector3(obj.global_position.x - q.global_position.x, 0, obj.global_position.z - q.global_position.z).normalized()
			Kit.corte_arco(_e(ctx), q.global_position, dir, 1.9, -0.8, 0.8, [Color(1, 1, 1)] + ORO, 0.22, 1.0, 3, 0.14,
					0.8 if i == 0 else -0.8)
			if i == 1 and obj != null and is_instance_valid(obj):
				var x := _g(G_EQUIS, {"X": ORO[0]}, 0.12, 2)
				var c := Kit.Cartel.new()
				c.add_child(x)
				var a := Kit.animado(_e(ctx), _pecho(obj, 1.0), 0.45)
				a.add_child(c)
				a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
					c.scale = Vector3.ONE * (0.6 + 0.6 * ease(f, 0.3))
				a.al_final = func(n: Kit.Animado) -> void:
					Kit.estallido(_e(ctx), n.global_position, ORO + [BLANCO], 22, 4.0, 0.45, 0.09))


## Tormenta de cerezos: remolino de pétalos alrededor, tajos rosas por todos lados y, al envainar, "¡clac!" con
## un destello blanco y una onda de pétalos (el corte final del 150% lo hace samurai.gd a la vez).
static func tormenta_de_cerezos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var dur := float(mec.get("duracion", 3))
	var r := float(mec.get("radio", 3))
	var petalos := []
	for i in 22:
		petalos.append(_petalo(0.08))
	_orbita(q, _e(ctx), petalos, dur, r * 0.75, 0.9, 0.7, 0.8)
	var petalos2 := []
	for i in 14:
		petalos2.append(_petalo(0.07))
	_orbita(q, _e(ctx), petalos2, dur, r * 0.45, 1.6, -0.9, -0.6)
	Kit.marca_suelo(_e(ctx), q.global_position, r, Color(1.0, 0.63, 0.82, 0.35), dur, "circulo", true, 1.5)
	var golpes := int(mec.get("golpes", 8))
	var cada := float(mec.get("cada", 0.375))
	for g in golpes:
		_tras(ctx, g * cada, func() -> void:
			if not is_instance_valid(q):
				return
			var ang := randf() * TAU
			Kit.corte_arco(_e(ctx), q.global_position, Vector3(sin(ang), 0, cos(ang)), r * 0.9, -0.8, 0.8, FILO, 0.25,
					randf_range(0.6, 1.3), 2, 0.13, randf_range(-0.6, 0.6)))
	_tras(ctx, dur + 0.1, func() -> void:
		if not is_instance_valid(q):
			return
		var p := q.global_position
		Kit.texto(_e(ctx), p + Vector3(0, 2.6, 0), "¡Clac!", BLANCO, 56, 0.7)
		Kit.destello(_e(ctx), p + Vector3(0, 1.1, 0), Color(1, 1, 1, 0.85), r * 1.4, 0.22)
		Kit.anillo(_e(ctx), p + Vector3(0, 0.15, 0), 0.4, r + 0.4, SAKURA, 0.45, 36)
		Kit.estallido(_e(ctx), p + Vector3(0, 1.0, 0), SAKURA, 26, 5.0, 0.7, 0.1, 2.0, 0.8))


## Guardia de acero: la katana en guardia y un anillo dorado girando alrededor durante la guardia.
static func guardia_de_acero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 2))
	var anillo := []
	for i in 16:
		anillo.append(Kit.cubo(ORO[i % 2], 0.12))
	_orbita(q, _e(ctx), anillo, dur, 0.95, 1.0, 1.2)
	var anillo2 := []
	for i in 10:
		anillo2.append(Kit.cubo(ORO[1], 0.08))
	_orbita(q, _e(ctx), anillo2, dur, 0.8, 0.35, -1.0)
	Kit.destello(_e(ctx), _pecho(q, 1.1), Color(1.0, 0.85, 0.35, 0.6), 1.6, 0.25)
	Kit.estallido(_e(ctx), _pecho(q, 1.1) + ctx["dir"] * 0.6, ORO + [BLANCO], 14, 3.0, 0.3, 0.09)


## Kiai: el grito levanta ondas rojas de sol naciente en el suelo (anillos y rayos) y aturde alrededor.
static func kiai(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var r := float(ctx["mec"].get("radio", 2.5))
	var p := q.global_position
	Kit.texto(_e(ctx), p + Vector3(0, 2.5, 0), "¡Kiai!", SOL[1], 60, 0.8)
	for i in 3:
		_tras(ctx, i * 0.12, func() -> void:
			Kit.anillo(_e(ctx), p + Vector3(0, 0.08, 0), 0.3, r + 0.2, [SOL[0], SOL[1], BLANCO] if i == 0 else SOL, 0.5, 32))
	# rayos del sol naciente: tiras de cubos rojos y blancos que salen desde los pies
	var a := Kit.animado(_e(ctx), p + Vector3(0, 0.06, 0), 0.7)
	var rayos := []
	for k in 12:
		var ang := TAU * k / 12.0
		for j in 6:
			var c := Kit.cubo(SOL[0] if k % 2 == 0 else BLANCO, 0.16)
			a.add_child(c)
			rayos.append([c, Vector3(sin(ang), 0, cos(ang)), 0.4 + j * (r - 0.4) / 5.0])
	a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
		for it in rayos:
			var lejos: float = it[2]
			var vis: bool = lejos <= 0.4 + f * 1.8 * r
			(it[0] as Node3D).visible = vis
			(it[0] as Node3D).position = (it[1] as Vector3) * lejos
			(it[0] as Node3D).scale = Vector3.ONE * 0.16 * clampf((1.0 - f) * 3.0, 0.0, 1.0)
	Kit.chispas_suben(_e(ctx), p, ORO, 10, 0.6, 1.6, 1.0)


## Voluntad inquebrantable: aura dorada con borde rojo mientras dura.
static func voluntad_inquebrantable(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dur := float(ctx["mec"].get("duracion", 6))
	Kit.aura(q, [ORO[0], ORO[1], ORO[0], SOL[0]], dur, 0.75, 2.2, 0.035, 0.11)
	Kit.columna(_e(ctx), q.global_position, Color(1.0, 0.82, 0.3, 0.5), 0.7, 3.0, 0.5, false)
	Kit.chispas_suben(_e(ctx), q.global_position, ORO + SOL, 20, 0.8, 2.6, 1.0)


## Paso fugaz: queda una silueta dorada donde estaba y una estela de pétalos en el camino.
static func paso_fugaz(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var m := _modelo(q)
	if m != null:
		var sil := Kit.silueta(m, Color(1.0, 0.84, 0.35, 0.55))
		var a := Kit.animado(_e(ctx), q.global_position, 0.6)
		a.add_child(sil)
		sil.rotation.y = m.rotation.y
		var mat: StandardMaterial3D = sil.get_meta("material")
		a.paso = func(_n: Kit.Animado, f: float, _dt: float) -> void:
			mat.albedo_color.a = 0.55 * (1.0 - f)
	Kit.estela(q, _e(ctx), SAKURA + [BLANCO], 0.45, 0.02, 0.6, 0.11, 0.8)
	_tras(ctx, 0.35, func() -> void:
		if is_instance_valid(q):
			_lluvia_petalos(_e(ctx), _pecho(q, 0.9), 10, 2.0, 0.9))


## Onda de filo: hoja de energía dorada en forma de media luna que vuela recto, dejando pétalos.
static func onda_de_filo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dir: Vector3 = ctx["dir"]
	var alc := float(ctx["mec"].get("alcance", 6))
	var cajas := []
	for i in 9:
		var y := i - 4
		var x := int(round(2.0 - 0.18 * y * y))      # media luna: el centro adelantado, las puntas atrás
		cajas.append([x - 1, y, 0, 1, 1, 1, BLANCO])
		cajas.append([x - 2, y, 0, 1, 1, 1, ORO[0]])
		if absi(y) < 3:
			cajas.append([x - 3, y, 0, 1, 1, 1, ORO[2]])
	var hoja := Kit.vox(cajas, 0.11, false)
	var raiz := Node3D.new()
	hoja.rotation.y = -PI / 2.0                       # la curva mira hacia adelante
	raiz.add_child(hoja)
	var desde := _pecho(q, 1.0)
	var hasta := q.global_position + Vector3(0, 1.0, 0) + dir * alc
	Kit.proyectil(_e(ctx), raiz, desde, hasta, 22.0, SAKURA + [ORO[1]], func() -> void:
		Kit.estallido(_e(ctx), hasta, ORO + SAKURA, 14, 3.0, 0.4, 0.09), 0.0, Vector3.ZERO, 0.1)


## Duelo de honor: círculo de sol naciente bajo el enemigo y un estandarte sobre su cabeza mientras dura.
static func duelo_de_honor(ctx: Dictionary) -> void:
	var obj: Node3D = ctx["principal"]
	if obj == null or not is_instance_valid(obj):
		return
	var dur := float(ctx["mec"].get("duelo", 8))
	var a := Kit.animado(obj, obj.global_position, dur)
	var disco := Node3D.new()
	a.add_child(disco)
	for k in 12:
		var ang := TAU * k / 12.0
		for j in 4:
			var c := Kit.cubo(SOL[0] if k % 2 == 0 else BLANCO, 0.14)
			c.position = Vector3(sin(ang), 0, cos(ang)) * (0.55 + j * 0.17)
			disco.add_child(c)
	for k in 10:
		var ang2 := TAU * k / 10.0
		var c2 := Kit.cubo(SOL[1], 0.16)
		c2.position = Vector3(sin(ang2), 0, cos(ang2)) * 0.3
		disco.add_child(c2)
	a.paso = func(n: Kit.Animado, f: float, _dt: float) -> void:
		n.position = Vector3(0, 0.06, 0)
		disco.rotation.y = f * dur * 0.6
		disco.scale = Vector3.ONE * clampf(f * dur * 4.0, 0.05, 1.0)
	var est := _g(G_ESTANDARTE, {"w": BLANCO, "r": SOL[0], "k": Color(0.3, 0.2, 0.12)}, 0.07, 1)
	Kit.sobre_cabeza(obj, est, dur, _alto(obj) + 0.5, 0.0)
	Kit.texto(_e(ctx), _pecho(obj, 2.4), "¡Duelo!", SOL[1], 48, 0.9)
