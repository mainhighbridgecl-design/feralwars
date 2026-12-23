extends Node3D
## La tropa del Gallo Espartano: cinco pollitos hoplitas que siguen a su general y hacen lo que él hace, a destiempo y como pueden.
##
## preparar(gallo, carpeta)   trae a los cinco (Pollito_<Nombre>.glb)
## haz("Estocada")            el general empezó esa acción: cada pollito recibe sus órdenes
## avanza(delta)              en cada cuadro
##
## Los lugares van en metros respecto del general, que mira a +Z; +X es su izquierda. Cada pollito tiene su demora: Pulga llega siempre al final.

const QUIENES := ["Chispa", "Nuez", "Casquete", "Bandera", "Pulga"]
const DEMORA := [0.0, 0.12, 0.22, 0.06, 0.36]
const LUGARES := {
	"calma": [[1.85, 1.25, 215], [-1.95, 0.70, 115], [1.20, 2.25, 195], [-1.10, 2.10, 160], [2.45, -0.15, 255]],
	"duermen": [[1.85, 1.25, -28], [-1.95, 0.70, 18], [1.20, 2.25, -34], [-1.10, 2.10, 8], [2.45, -0.15, -12]],
	"fila": [[-1.80, 2.75, 172], [-0.90, 2.85, 176], [0.0, 2.90, 180], [0.90, 2.85, 184], [1.80, 2.75, 188]],
	"pelea": [[-1.40, -0.85, 4], [1.50, -0.75, -4], [-2.25, -1.65, 8], [2.35, -1.55, -8], [0.15, -2.15, 0]],
	"muralla": [[-1.32, 0.95, 0], [1.72, 0.95, 0], [-2.62, 0.85, 0], [3.02, 0.85, 0], [0.10, -1.25, 0]],
	"tortuga": [[-0.62, 0.42, 0], [0.62, 0.42, 0], [-0.70, -0.42, 0], [0.70, -0.42, 0], [0.0, -0.86, 0]],
	"estallan": [[-3.3, 1.5, 0], [3.4, 1.3, 0], [-3.2, -2.0, 0], [3.1, -2.2, 0], [0.3, -3.9, 0]],
	"espian": [[1.05, -1.15, 0], [0.45, -1.45, 0], [-0.35, -1.45, 0], [-1.0, -1.15, 0], [0.05, -2.05, 0]],
	"curiosos": [[0.85, 2.05, 200], [-0.95, 2.0, 160], [0.0, 2.45, 180], [1.65, 1.60, 225], [-1.75, 1.45, 130]],
	"columna": [[-0.75, -1.90, 0], [0.75, -1.95, 0], [-0.75, -2.85, 0], [0.75, -2.90, 0], [0.0, -3.80, 0]],
	"huyen": [[-1.95, -2.20, 20], [1.95, -2.15, -20], [-2.35, -0.95, 60], [2.35, -0.95, -60], [0.35, -3.10, 0]],
	"empujan": [[-0.75, -2.30, 0], [0.75, -2.30, 0], [-0.25, -2.50, 0], [0.28, -2.55, 0], [0.0, -3.05, 0]],
	"velan": [[-1.75, 1.75, 135], [-0.75, 2.20, 160], [0.35, 2.30, 180], [1.45, 2.00, 205], [2.35, 1.20, 235]],
	"cargan": [[-2.27, 0.72, 0], [-1.27, -0.78, 0], [0.55, -0.23, 0], [1.23, -0.70, 0], [1.68, -0.92, 0]],          # dos llevan la lanza, dos el escudo, y Pulga la cabeza (no alcanza)
	"buscan": [[-1.05, 5.15, 60], [-1.90, -1.30, 6], [2.30, -1.30, -6], [1.00, 5.25, -60], [0.15, -2.15, 0]]}
## [segundo, quiénes ([] = todos), orden, ...]. Órdenes: "van" lugar, qué hacen al llegar, velocidad · "haz" gesto, qué hacen después · "monta" pieza · "baja"
const ORDENES := {
	"Idle": [[0.0, [], "van", "calma", "Descanso", 1.5]],
	"Guardia": [[0.0, [], "van", "pelea", "Guardia", 3.2]],
	"Caminar": [[0.0, [], "van", "columna", "Marcha", 2.2]],
	"Avanzar": [[0.0, [], "van", "columna", "Guardia", 2.2]],
	"Correr": [[0.0, [], "van", "columna", "Carrera", 4.6]],
	"Revista": [[0.0, [], "van", "fila", "Firme", 3.0], [1.3, [4], "haz", "", "Dormido"], [4.10, [4], "haz", "Susto", "Firme"], [4.22, [0, 1, 2, 3], "haz", "Au", "Firme"], [5.15, [], "haz", "Saludo", "Firme"]],
	"Lustrar": [[0.0, [], "van", "calma", "Descanso", 1.5], [3.4, [0], "haz", "Saludo", "Descanso"]],
	"Dibujo": [[1.5, [], "van", "espian", "Descanso", 0.9], [5.28, [], "haz", "Susto", "Descanso"], [5.95, [], "van", "calma", "Firme", 4.2]],
	"Maiz": [[0.0, [], "van", "calma", "Descanso", 1.5], [2.2, [], "van", "curiosos", "Firme", 1.6], [4.75, [], "haz", "Saludo", "Firme"]],
	"Escarbar": [[0.0, [], "van", "calma", "Descanso", 1.5], [1.9, [], "van", "curiosos", "Descanso", 2.4]],
	"Recluta": [[0.0, [], "van", "calma", "Descanso", 1.5]],
	"Siesta": [[0.0, [], "van", "calma", "Descanso", 1.5], [1.2, [], "van", "duermen", "Dormido", 1.5], [4.95, [], "haz", "Susto", "Firme"], [5.7, [], "van", "fila", "Firme", 4.4]],
	"Ejercicio": [[0.0, [], "van", "columna", "Guardia", 3.0], [1.22, [], "haz", "Estocada", "Guardia"], [3.20, [], "haz", "Au", "Firme"]],
	"Alerta": [[0.05, [], "haz", "Susto", "Guardia"], [0.55, [], "van", "pelea", "Guardia", 4.4], [1.45, [], "haz", "Au", "Guardia"]],
	"Descansar": [[0.3, [], "haz", "", "Festejo"], [1.5, [], "van", "calma", "Descanso", 1.8]],
	"Estocada": [[0.10, [], "haz", "Estocada", "Guardia"]],
	"Barrido": [[0.30, [], "haz", "Estocada", "Guardia"]],
	"Escudazo": [[0.12, [], "haz", "Estocada", "Guardia"]],
	"Doble": [[0.10, [], "haz", "Estocada", "Guardia"], [0.80, [0, 1, 3], "haz", "Estocada", "Guardia"]],
	"Patada": [[0.16, [], "haz", "Au", "Guardia"], [1.45, [], "haz", "Salto", "Festejo"], [2.3, [], "haz", "", "Guardia"]],
	"Espolonazo": [[0.55, [], "haz", "", "Festejo"], [1.55, [], "haz", "Salto", "Guardia"]],
	"Falange": [[0.30, [], "van", "muralla", "Guardia", 4.6], [1.02, [], "haz", "Estocada", "Guardia"], [1.77, [], "haz", "Estocada", "Guardia"], [2.52, [], "haz", "Estocada", "Guardia"], [3.2, [], "van", "pelea", "Guardia", 4.0]],
	"Lluvia": [[0.42, [], "haz", "Lanzar", "Guardia"], [1.50, [], "haz", "", "Techo"], [2.75, [], "haz", "", "Festejo"], [3.6, [], "haz", "", "Guardia"]],
	"Jabalina": [[0.0, [0, 3], "van", "buscan", "Empuja", 4.6], [2.36, [0, 3], "haz", "Lanzar", "Festejo"], [2.95, [], "van", "pelea", "Guardia", 4.6]],
	"Escudo_volador": [[0.62, [2], "monta", "Escudo"], [1.82, [2], "baja"], [1.0, [0, 1, 3, 4], "haz", "", "Festejo"], [2.1, [0, 1, 3, 4], "haz", "", "Guardia"]],
	"Testudo": [[0.0, [], "van", "tortuga", "Techo", 4.6], [2.72, [], "ruedan", "estallan"], [3.45, [], "haz", "", "Mareado"], [4.3, [], "van", "pelea", "Guardia", 3.6]],
	"Canto": [[0.0, [], "van", "pelea", "Firme", 3.0], [3.86, [], "haz", "Susto", "Festejo"], [5.45, [], "haz", "", "Festejo"], [6.4, [], "haz", "", "Guardia"]],
	"Furia": [[0.24, [], "haz", "Au", "Guardia"], [1.36, [], "haz", "Susto", "Festejo"], [2.5, [], "haz", "", "Guardia"]],
	"Impacto": [[0.04, [0, 4], "haz", "Susto", "Guardia"]],
	"Impacto_fuerte": [[0.06, [], "haz", "Susto", "Firme"], [0.30, [], "van", "huyen", "Firme", 4.4], [1.45, [], "van", "empujan", "Empuja", 3.2], [2.55, [], "van", "pelea", "Guardia", 3.4]],
	"Aturdido": [[0.0, [], "van", "pelea", "Firme", 3.0], [0.5, [0, 3], "haz", "Susto", "Lloro"], [0.4, [1, 2], "haz", "", "Mareado"]],
	"Victoria": [[0.0, [], "van", "curiosos", "Festejo", 4.2], [0.62, [], "haz", "Au", "Festejo"], [2.6, [], "haz", "Au", "Festejo"], [4.3, [], "haz", "", "Descanso"]],
	"Muerte": [[0.05, [], "haz", "Susto", "Firme"], [0.75, [], "van", "velan", "Firme", 3.4], [2.15, [], "haz", "Saludo", "Firme"], [3.46, [], "haz", "Susto", "Lloro"]],
	"Derrotado": [[0.0, [], "van", "cargan", "Carga", 2.6]],
	"Aparecer": [[0.0, [], "van", "velan", "Descanso", 3.0], [0.45, [], "haz", "", "Firme"], [1.42, [], "haz", "Susto", "Festejo"], [2.9, [], "van", "calma", "Descanso", 2.0]]}
const PASA := ["tortuga", "cargan", "empujan", "espian"]                       # lugares pegados al general: ahí no hay que esquivarlo

var jefe: Node3D; var hueso: Skeleton3D; var pollos: Array = []; var reloj := 0.0; var estorbos: Array = []       # estorbos: [Vector2, radio]

func preparar(general: Node3D, carpeta: String) -> void:
	jefe = general; var sk := jefe.find_children("*", "Skeleton3D", true, false); hueso = sk[0] if sk.size() > 0 else null
	for i in QUIENES.size():
		var ruta: String = carpeta + "/Pollito_" + QUIENES[i] + ".glb"; var n: Node3D
		if ruta.begins_with("res://"): n = (load(ruta) as PackedScene).instantiate()
		else: var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(ruta, s); n = d.generate_scene(s, 60)
		add_child(n); var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.deterministic = true; bucles(ap)          # deterministic: lo que el gesto nuevo no mueve vuelve a su reposo (las Z del que dormía)
		pollos.append({"n": n, "ap": ap, "i": i, "x": Vector2.ZERO, "y": 0.0, "vy": 0.0, "giro": 0.0, "v": 0.0, "vel": 3.0, "lugar": "calma", "al": "Descanso", "una": "", "quedan": 0.0, "pend": [], "anda": false, "monta": "", "ruedan": false, "clip": "", "ritmo": 1.0})
	al_lugar("calma", "Descanso")

static func bucles(ap: AnimationPlayer) -> void:                                 # los .glb leídos directo traen «_loop» en el nombre
	for b in ap.get_animation_library_list():
		var lib := ap.get_animation_library(b)
		for a in lib.get_animation_list():
			if str(a).ends_with("_loop"): lib.get_animation(a).loop_mode = Animation.LOOP_LINEAR; lib.rename_animation(a, str(a).trim_suffix("_loop"))

func _punto(l: Array) -> Vector2: var p := jefe.global_transform * Vector3(l[0], 0, l[1]); return Vector2(p.x, p.z)
func _rumbo() -> float: var z := jefe.global_basis.z; return atan2(z.x, z.z)
## Pone a todos en su lugar de una vez, sin caminar.
func al_lugar(lugar: String, al: String) -> void:
	for p in pollos: p["lugar"] = lugar; p["al"] = al; p["x"] = _punto(LUGARES[lugar][p["i"]]); p["giro"] = _rumbo() + deg_to_rad(float(LUGARES[lugar][p["i"]][2])); p["una"] = ""; p["pend"] = []; p["y"] = 0.0; p["vy"] = 0.0; p["monta"] = ""; p["ruedan"] = false; p["v"] = 0.0; p["anda"] = false; _toca(p, al, 1.0); p["ap"].seek(p["i"] * 0.37, true); _acomoda(p)
func haz(accion: String) -> void:
	reloj = 0.0
	for p in pollos:
		var L: Array = []
		for o in ORDENES.get(accion, []): if o[1].is_empty() or o[1].has(p["i"]): L.append([float(o[0]) + (DEMORA[p["i"]] if accion != "Testudo" else 0.15 * DEMORA[p["i"]])] + o.slice(2))
		L.sort_custom(func(a, b): return a[0] < b[0]); p["pend"] = L
func _orden(p: Dictionary, o: Array) -> void:
	match str(o[1]):
		"van": p["lugar"] = o[2]; p["al"] = o[3]; p["vel"] = float(o[4]); p["ruedan"] = false
		"ruedan": p["lugar"] = o[2]; p["al"] = "Bola"; p["vel"] = 6.0; p["ruedan"] = true; p["una"] = ""
		"haz":
			p["al"] = o[3]; p["ruedan"] = false
			if str(o[2]) != "": p["una"] = o[2]; p["quedan"] = p["ap"].get_animation(o[2]).length; p["clip"] = ""; _toca(p, o[2], 1.0)
		"monta": p["monta"] = o[2]; p["una"] = ""
		"baja": p["monta"] = ""; p["vy"] = 1.4; p["una"] = "Mareado"; p["quedan"] = 1.5; _toca(p, "Mareado", 1.0)
func _toca(p: Dictionary, a: String, ritmo: float) -> void:
	p["ritmo"] = ritmo
	if p["clip"] != a: p["clip"] = a; p["ap"].play(a, 0.10)

func avanza(dt: float) -> void:
	reloj += dt
	for p in pollos:
		while not p["pend"].is_empty() and p["pend"][0][0] <= reloj: _orden(p, p["pend"].pop_front())
		if p["monta"] != "" and hueso != null:                                      # arriba del escudo, dando vueltas como en un carrusel
			var t := hueso.global_transform * hueso.get_bone_global_pose(hueso.find_bone(p["monta"])); var arriba := -t.basis.z.normalized(); var c := t.origin + arriba * 0.19; p["x"] = Vector2(c.x, c.z); p["y"] = c.y; p["giro"] += dt * 15.0; _toca(p, "Festejo", 1.2); p["ap"].advance(dt * 1.2)
			var f := Vector3(sin(p["giro"]), 0, cos(p["giro"])); var d := arriba.cross(f).normalized(); p["n"].global_transform = Transform3D(Basis(d, arriba, d.cross(arriba)), c); continue
		if p["y"] > 0.0 or p["vy"] > 0.0: p["vy"] -= 9.8 * dt; p["y"] = maxf(0.0, p["y"] + p["vy"] * dt); if p["y"] <= 0.0: p["vy"] = 0.0
		if p["una"] != "": p["quedan"] -= dt; if p["quedan"] <= 0.0: p["una"] = ""
		var L: Array = LUGARES[p["lugar"]][p["i"]]; var d2: Vector2 = _punto(L) - p["x"]; var dist := d2.length()
		if p["una"] == "" and dist > (0.05 if p["anda"] else 0.12):
			p["anda"] = true; p["v"] = lerpf(p["v"], clampf(dist * 5.0, 0.35, p["vel"]), 1.0 - exp(-dt * 10.0)); p["x"] += d2 / dist * minf(p["v"] * dt, dist); p["giro"] = lerp_angle(p["giro"], atan2(d2.x, d2.y), 1.0 - exp(-dt * 13.0))
			if p["ruedan"]: _toca(p, "Bola", clampf(p["v"] / 2.4, 0.6, 2.2))
			elif p["al"] == "Carga": _toca(p, "Carga", clampf(p["v"] / 0.34, 0.8, 2.4))
			elif p["v"] > 1.10: _toca(p, "Carrera", clampf(p["v"] / 1.08, 0.9, 2.7))
			else: _toca(p, "Marcha", clampf(p["v"] / 0.40, 0.7, 2.4))
			if not PASA.has(p["lugar"]):
				for q in estorbos + [[Vector2(jefe.global_position.x, jefe.global_position.z), 0.85]]:
					var s: Vector2 = p["x"] - q[0]; if s.length() < float(q[1]): var lado := s.normalized() if s.length() > 0.01 else Vector2(1, 0); p["x"] = q[0] + (lado + Vector2(-d2.y, d2.x).normalized() * 0.25 * signf(lado.dot(Vector2(-d2.y, d2.x)) + 0.001)).normalized() * float(q[1])
		else:
			p["anda"] = false; p["v"] = 0.0; p["giro"] = lerp_angle(p["giro"], _rumbo() + deg_to_rad(float(L[2])), 1.0 - exp(-dt * 9.0))
			if p["una"] == "": _toca(p, p["al"], 1.0)
		for q in pollos:                                                           # no se pisan
			if q["i"] < p["i"] and q["monta"] == "": var s2: Vector2 = p["x"] - q["x"]; if s2.length() < 0.44 and s2.length() > 0.001: p["x"] += s2.normalized() * (0.44 - s2.length()) * minf(1.0, dt * 9.0)
		p["ap"].advance(dt * p["ritmo"]); _acomoda(p)
func _acomoda(p: Dictionary) -> void: p["n"].global_transform = Transform3D(Basis(Vector3.UP, p["giro"]), Vector3(p["x"].x, p["y"], p["x"].y))
