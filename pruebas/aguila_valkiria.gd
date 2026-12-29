extends "res://pruebas/elite.gd"
## El Águila valkiria (minijefe de los Picos del Aullido, id aguila_cumbres). Cómo se usa: ver pruebas/elite.gd.


func _init() -> void:
	quien = "aguila_cumbres"
	titulo = "Águila valkiria"
	dist = 10.0
	normales = ["Estocada", "Barrido", "Escudazo"]
	# [a qué distancia, cuántas veces su ataque quita a uno quieto, hacia dónde se esquiva, segundos corriendo, desde qué segundos (si no, cuando fija)]
	quita = {
		"tres": [2.2, 1.65, Vector3.RIGHT, 0.6], "media_luna": [2.2, 1.5, Vector3.BACK, 0.8], "trineo": [2.6, 1.6, Vector3.RIGHT, 0.6],
		"picada": [3.0, 1.8, Vector3.RIGHT, 0.7], "digno": [2.2, 1.4, Vector3.RIGHT, 0.6], "alas": [2.2, 1.35, Vector3.BACK, 0.9],
		"trenzas": [2.2, 1.4, Vector3.BACK, 0.8], "lanza": [3.0, 1.65, Vector3.RIGHT, 0.6], "rayo": [2.8, 1.75, Vector3.RIGHT, 0.6],
		"runas": [2.6, 1.65, Vector3.BACK, 1.0], "telar": [2.6, 1.35, Vector3(1, 0, 1).normalized(), 0.42, [0.62, 1.95]], "escudos": [2.4, 1.5, Vector3.RIGHT, 0.4],
		"ojo": [3.0, 1.8, Vector3.RIGHT, 0.6], "huevo": [2.6, 1.75, Vector3.RIGHT, 0.8], "lluvia": [2.6, 1.7, Vector3.RIGHT, 0.8],
		"cabalgata": [3.0, 2.6, Vector3.RIGHT, 0.6],
	}
	cae = [6.2, 7.2]                                          # se cae, se despide y se va por el puente


## Vuela cuando persigue rápido o vuelve a su nido: las dos marchas cuentan como usadas.
func _que_no_falte(kit) -> void:
	kit.corre_con = "Volar"
	super(kit)
	kit.corre_con = "Correr"


func _lo_suyo() -> void:
	print("lo suyo:")
	await _dignos()
	await _huecos()
	await _vuela()
	await _sale_y_vuelve()


## «¿Digno?» es un aturdido de 1 segundo y nada más: pase lo que pase, el jugador vuelve a su lugar y puede moverse.
func _dignos() -> void:
	for como in ["entero", "la aturden", "la derrotan", "desaparece", "se libra", "lo derrotan"]:
		_nuevo()
		var kit = raton._kit
		_acomodar(2.2)
		await _espera(0.4)
		var cuerpo: Node3D = kit._cuerpo_de(actor)
		var antes := cuerpo.position
		var donde := actor.global_position
		kit._hacer("digno", 0.12)
		var tuvo := [0.0, 0.0, 0.0]                               # segundos aturdido, cuánto subió su modelo, cuánto se movió él mientras colgaba
		var hecho := [false]
		await _espera(4.2, func(t: float) -> void:
			var e: Node = actor.get_node_or_null("Estados")
			if e != null and e.tiene("aturdido"):
				tuvo[0] += get_process_delta_time()
				tuvo[2] = maxf(tuvo[2], (actor.global_position - donde).length())
			tuvo[1] = maxf(tuvo[1], cuerpo.position.y)
			if t > 1.75 and not hecho[0]:
				hecho[0] = true
				_le_pasa(como, e))
		var e2: Node = actor.get_node_or_null("Estados")
		_ok(tuvo[0] > 0.3 and tuvo[0] <= 1.12 and tuvo[1] > 0.8 and tuvo[2] < 0.05 and cuerpo.position.is_equal_approx(antes) and (e2 == null or not e2.tiene("aturdido")),
				"¿Digno? (%s): %.2f s sin moverse, sube %.1f bloques y vuelve a su lugar" % [como, tuvo[0], tuvo[1]])
		actor.vida = actor.vida_max()


func _le_pasa(como: String, e: Node) -> void:
	match como:
		"la aturden":
			raton.get_node("Estados").aplicar("aturdido", 0.8)
		"la derrotan":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		"desaparece":
			raton.free()
		"lo derrotan":
			actor.recibir_danio(99999)
		"se libra":
			e.activos["aturdido"]["hasta"] = -1.0


## Los que cubren mucho suelo dejan dónde pararse, y ahí no pasa nada.
func _huecos() -> void:
	var u := 1.60
	for q in [["runas: donde ya cayó la primera", "runas", [[0.0, Vector3(0.95, 0, 3.4)], [1.65, Vector3(-0.62 * u, 0, 1.33 * u)]]],
			["telar: adentro de un cuadro, y después en el otro", "telar", [[0.0, Vector3(0.54 * u, 0, (1.75 + 0.52) * u)], [1.85, Vector3(-0.02, 0, (1.75 - 0.02) * u)]]],
			["muro de escudos: entre dos líneas", "escudos", [[0.0, Vector3(sin(PI / 8.0), 0, cos(PI / 8.0)) * 2.6]]],
			["lluvia: donde ya cayó una, lejos de la grande", "lluvia", [[0.0, Vector3(0.95 * u, 0, 0.75 * u)], [2.55, Vector3(0.95 * u, 0, (1.75 + 0.75) * u)]]],
			["cabalgata: el centro, después el carril de la izquierda", "cabalgata", [[0.0, Vector3(1.9, 0, 3.0)], [2.75, Vector3(-1.45, 0, 3.0)]]]]:
		_nuevo()
		var kit = raton._kit
		_acomodar(2.45)
		await _espera(0.4)
		var v0: float = actor.vida
		kit._hacer(q[1], 0.12)
		var pasos: Array = q[2].duplicate()
		var hubo := [0]
		await _espera(7.0, func(_t: float) -> void:
			kit._pausa = 99.0
			if kit._nombre == q[1] and not pasos.is_empty() and kit._t >= maxf(float(pasos[0][0]), float(kit.plan[q[1]][0]) + 0.05):
				actor.colocar(_piso(centro + pasos.pop_front()[1]))
				hubo[0] += 1)
		_ok(hubo[0] == q[2].size() and actor.vida == v0, "%s: %.2f veces su ataque" % [q[0], (v0 - actor.vida) / float(ficha.ataque)])


func _vuela() -> void:
	_nuevo()
	var kit = raton._kit
	_acomodar(3.0)
	raton._estado = "vuelta"
	kit._estado = "vuelta"
	raton.origen = centro + Vector3(0, 0, 16)
	raton._destino = raton.origen
	actor.colocar(_piso(centro + Vector3(9, 0, 0)))
	var visto := {}
	var alto := [0.0]
	await _espera(9.0, func(_t: float) -> void:
		visto[kit._clip] = true
		alto[0] = maxf(alto[0], kit.sube))
	_ok(visto.has("Volar") and alto[0] > 0.5 and kit.sube == 0.0, "vuelve a su nido volando (a %.1f bloques) y aterriza; hizo %s" % [alto[0], str(visto.keys())])


## En los que se va con el cuerpo, el monstruo de verdad la acompaña: vuelve a su lugar, y si se lo cortan se queda donde se la ve.
func _sale_y_vuelve() -> void:
	for a in ["trineo", "picada", "trenzas"]:
		for corta in ["", "aturdido", "congelado", "la derrotan"]:
			_nuevo()
			var kit = raton._kit
			_acomodar(3.0)
			await _espera(0.4)
			var p0: Vector3 = raton.global_position
			kit._hacer(a, 0.12)
			var fue := [0.0, 0.0, false, -1.0]                       # lo más que se alejó; el mayor salto entre dos cuadros de lo que se ve; ya se lo cortaron; dónde terminó
			var ve := [Vector3.INF]
			await _espera(4.4, func(_t: float) -> void:
				kit._pausa = 99.0
				var lejos: float = kit._plano(raton.global_position - p0).length()
				fue[0] = maxf(fue[0], lejos)
				if kit._nombre != a and fue[3] < 0.0:
					fue[3] = lejos
				var ahora: Vector3 = kit.esq.global_transform * kit.esq.get_bone_global_pose(kit._cadera).origin
				if ve[0] != Vector3.INF and (corta == "" or not fue[2] or _t < 3.0):
					fue[1] = maxf(fue[1], kit._plano(ahora - ve[0]).length())
				ve[0] = ahora
				if corta != "" and not fue[2] and kit._t > {"trineo": 1.55, "picada": 1.75, "trenzas": 1.25}[a]:
					fue[2] = true
					if corta == "la derrotan":
						raton.recibir_golpe(int(raton.vida_max) + 1)
					else:
						raton.get_node("Estados").aplicar(corta, 0.6))
			var suelto: float = Vector2(raton._pivote.position.x, raton._pivote.position.z).length()
			_ok(fue[1] < 0.5 and (suelto < 0.02 or corta == "la derrotan") and absf(raton.global_position.y - _piso(raton.global_position).y) < 0.1 and (corta != "" or fue[3] < 1.2),
					"%s %s: se aleja %.1f y termina a %.1f; el salto más grande a la vista, %.2f" % [a, corta, fue[0], fue[3], fue[1]])
