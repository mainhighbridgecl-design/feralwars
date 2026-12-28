extends "res://pruebas/elite.gd"
## El Dragón Esmeralda (jefe de los Picos del Aullido). Cómo se usa: ver pruebas/elite.gd.
## Además de lo que revisa esa: que solo «Bajo la garra» aturda y que siempre se suelte, que cada ataque grande deje por dónde pasar, su huevo, y que no deje
## cristales ni luces sueltas. SOLO=raices,prisma prueba esos ataques nada más; SOLO=propio, lo propio.

const Kit := preload("res://juego3d/combate/dragon_esmeralda.gd")
const ENCIERRA := ["aturdido", "derribado", "enredado", "congelado"]

var _pisado := {}                     # estados que le puso al jugador, con cuánto duró cada uno


func _init() -> void:
	quien = "dragon_esmeralda"
	titulo = "Dragón Esmeralda"
	dist = 16.0
	mira_a = 2.8
	cae = [9.0, 12.0]
	normales = ["Manotazo", "Mordisco"]
	# Vector3.ZERO: por dónde se sale lo dice _salida()
	quita = {
		"zarpazo": [4.3, 1.0, Vector3(0, 0, 1), 1.0], "dentellada": [5.0, 1.25, Vector3(1, 0, 0), 0.9], "coletazo": [4.5, 1.15, Vector3(0, 0, 1), 1.2], "derrumbe": [3.4, 1.5, Vector3(0, 0, 1), 1.4],
		"aletazo": [5.0, 0.5, Vector3(0, 0, 1), 1.1], "embestida": [7.0, 1.4, Vector3(1, 0, 0), 1.0], "picada": [7.0, 1.6, Vector3.ZERO, 1.5], "garra": [4.2, 0.9, Vector3(1, 0, 0), 0.8],
		"aliento": [7.0, 1.2, Vector3(-1, 0, 0), 1.8], "raices": [7.0, 1.15, Vector3(1, 0, 0), 0.6], "lluvia": [7.0, 0.8, Vector3.ZERO, 3.0], "prisma": [8.4, 1.25, Vector3(1, 0, 0), 1.0],
		"muralla": [6.0, 1.35, Vector3.ZERO, 1.6], "estrella": [5.0, 1.24, Vector3.ZERO, 4.0], "reflejo": [4.3, 1.7, Vector3.ZERO, 2.4], "corazon": [6.0, 2.4, Vector3.ZERO, 3.6],
	}


func _process(delta: float) -> void:
	super(delta)
	var e: Node = actor.get_node_or_null("Estados") if is_instance_valid(actor) else null
	if e != null:
		for q in ENCIERRA:
			if e.activos.has(q) and float(e.activos[q]["hasta"]) > EstadosReloj.reloj:
				_pisado[q] = float(_pisado.get(q, 0.0)) + delta


## Hacia dónde sale uno que mira las marcas: a un lugar, no a un lado.
func _andar(dir: Vector3) -> void:
	var kit = raton._kit if is_instance_valid(raton) else null
	if kit == null or not quita.has(kit._nombre) or quita[kit._nombre][2] != Vector3.ZERO:
		super(dir)
		return
	var va: Vector3 = kit._plano(_salida(kit) - actor.global_position)
	if va.length() > 0.15:
		super(va.normalized())


func _salida(kit) -> Vector3:
	var yo: Vector3 = kit._plano(actor.global_position - raton.global_position)
	match kit._nombre:
		"picada":                                               # al costado de la marca
			return kit._desde + kit._dir * kit._corre_ + kit._dir.cross(Vector3.UP) * 5.0
		"lluvia":
			return _claro(kit)
		"muralla":
			return kit._a(kit._pasillo(), yo.length())
		"estrella":                                             # camina con los rayos, al medio de dos
			var signo := -1.0 if kit._ang0 > 0.0 else 1.0
			var medio: float = kit._ang0 + signo * (deg_to_rad(kit.GIRA_ESTRELLA) * clampf(kit._t + 0.15 - 1.30, 0.0, 2.3) + PI / 6.0)
			return kit._a(medio, 4.2)
		"reflejo":                                              # atrás, y después lejos del que apareció al costado
			var p: Vector3 = raton.global_position + kit._dir * 7.4
			if is_instance_valid(kit._copia) and kit._t > 1.25:
				p = kit._copia.global_position + kit._copia_dir * 7.0 + kit._dir * 1.5
			return p
		"corazon":
			return kit._a(kit._tapados()[0], 7.2)
	return actor.global_position


## El lugar más cercano al centro de la lluvia que queda fuera de todos los círculos.
func _claro(kit) -> Vector3:
	var mejor: Vector3 = actor.global_position
	var libre := -99.0
	for r in [0.0, 1.8, 2.2, 2.6, 3.0, 3.4]:
		for k in 24:
			var p: Vector3 = kit._centro_lluvia + Vector3(cos(TAU * k / 24.0), 0, sin(TAU * k / 24.0)) * r
			var d := 99.0
			for i in kit.ESQUIRLAS:
				d = minf(d, kit._plano(p - kit._esquirla(i)).length() - 1.3)
			d = minf(d, 0.30) - r * 0.01                          # con 0,30 de aire alcanza: el más cerca
			if d > libre:
				libre = d
				mejor = p
	return mejor


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	var solo_ := OS.get_environment("SOLO").split(",", false)
	_mirar(centro + Vector3(0, mira_a, 0), -0.8, 0.3, 14.0)
	await get_tree().process_frame
	var kit = raton._kit
	if not solo_.is_empty() and "propio" not in solo_:
		for k in quita:
			if k in solo_:
				await _un_ataque(kit, k, ataque)
		get_tree().quit()
		return
	if solo_.is_empty():
		_ok(kit != null and str(kit.get_script().resource_path).ends_with("dragon_esmeralda.gd") and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and str(raton._mat.shader.resource_path).ends_with("esmeralda.gdshader"),
				"tiene su script, su esqueleto (%d huesos), %d animaciones, %d mallas y su material" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), raton._mallas.size()])
		var gestos: Dictionary = kit.gestos.duplicate()
		for q in ["Dormido", "Ternura"]:                         # estas dos las usa por su cuenta (_cuidar), no salen de una tabla
			kit.gestos[q] = [0.0, ""]
		_que_no_falte(kit)
		kit.gestos = gestos
		var falta := float(ficha.alcance) - float(ficha.radio)
		_ok(falta <= Basico.ALCANCE_CUERPO - 0.1, "el que pelea cuerpo a cuerpo lo alcanza sin acercarse más (queda a %.2f de su cuerpo; llega a %.2f)" % [falta, Basico.ALCANCE_CUERPO])
		await _golpes_normales(kit, ataque)
		print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
		for k in quita:
			await _un_ataque(kit, k, ataque)
		await _cortado(kit)
		print("qué malla se dibuja:")
		await _que_malla()
		await _muere_y_vuelve()
		await _pelea_entera(ataque)
	await _lo_suyo()
	print("OK %s" % titulo if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _golpes_normales(kit, ataque: float) -> void:
	print("golpes normales, con el jugador quieto:")
	var llega: float = kit.dura_aviso * raton.CONTACTO
	for g in normales:
		_acomodar(float(ficha.alcance) * 0.8)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0, 0.0]
		_golpe(g)
		await _espera(2.2, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				cuando[1] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - llega) < 0.06, "%-11s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], cuando[1], float(kit.golpes[g][0]), q])


func _sueltos(kit) -> int:
	var n := 0
	for q in kit._haces + kit._cristales + kit._estelas + kit._marcas:
		if is_instance_valid(q) and not q.is_queued_for_deletion():
			n += 1
	return n + (1 if is_instance_valid(kit._copia) else 0)


func _cortado(kit) -> void:
	print("lo interrumpen en pleno ataque:")
	for q in [["aturdido", "corazon", 2.0], ["congelado", "aliento", 1.8], ["derribado", "estrella", 1.8], ["aturdido", "picada", 1.4], ["congelado", "reflejo", 1.4], ["aturdido", "prisma", 2.0], ["derribado", "embestida", 1.3]]:
		_acomodar(5.0)
		await _espera(0.3)
		kit._hacer(q[1], 0.12)
		await _espera(float(q[2]))
		var iba: bool = kit.ocupado()
		var v1: float = actor.vida
		raton.get_node("Estados").aplicar(q[0], 0.9, 0.0, actor.global_position)
		await _espera(0.25)
		var clip: String = kit._clip
		var callado: bool = kit._voz == null and kit._globo == null
		var quedan := _sueltos(kit)
		await _espera(2.4, func(_t: float) -> void: kit._pausa = 999.0)
		_ok(iba and not kit.ocupado() and actor.vida == v1 and callado and quedan == 0 and kit._clip == "Guardia" and absf(raton._modelo.rotation.z) < 0.05 and kit.sube == 0.0,
				"%s en pleno %s: lo pierde, se calla, se le apaga todo (%d), hace %s y después sigue (%s)" % [q[0], q[1], quedan, clip, kit._clip])


func _muere_y_vuelve() -> void:
	print("muere, reaparece y lo encuentra:")
	raton.free()
	raton = _otro()
	await _espera(0.4)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var clips := []
	var gema := [0.0]
	var t: float = await _hasta(13.0, func() -> bool:
		if is_instance_valid(raton):
			gema[0] = maxf(gema[0], float(raton._mat.get_shader_parameter("gema")) if raton._mat.get_shader_parameter("gema") != null else 0.0)
			if clips.is_empty() or clips[-1] != raton._kit._clip:
				clips.append(raton._kit._clip)
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and t > cae[0] and t < cae[1] and gema[0] > 0.98, "%s, se vuelve esmeralda y se va en luz a los %.1f s" % [str(clips), t])
	raton = _otro(Vector3.ZERO, {}, true)
	var kit = raton._kit
	_ok(kit._clip == "Despierta", "vuelve despertándose (%s)" % kit._clip)
	await _espera(6.0)
	_ok(float(raton._mat.get_shader_parameter("disuelve")) == 0.0 and float(raton._mat.get_shader_parameter("gema")) == 0.0, "y queda entero, sin piedra encima")
	actor.colocar(_piso(centro + Vector3(0, 0, 5.0)))
	raton._estado = "paseo"
	kit._estado = "paseo"
	kit._soltar()
	raton.recibir_golpe(5)
	await _espera(0.15)
	_ok(kit._nombre == "sorpresa", "lo tocan y se da cuenta (%s)" % kit._clip)


func _lo_suyo() -> void:
	print("lo que encierra:")
	_nuevo()
	var kit = raton._kit
	for k in quita:
		_pisado = {}
		_acomodar(float(quita[k][0]))
		await _espera(0.3)
		kit._hacer(k, 0.12)
		await _hasta(9.0, func() -> bool: return kit._nombre != k)
		await _espera(1.2)
		var sigue := false
		for q in ENCIERRA:
			sigue = sigue or (actor.get_node("Estados").activos.has(q) and float(actor.get_node("Estados").activos[q]["hasta"]) > EstadosReloj.reloj)
		if k == "garra":
			_ok(_pisado.keys() == ["aturdido"] and float(_pisado["aturdido"]) < 1.1 and not sigue, "garra lo aprieta %s segundos y lo suelta" % str(_pisado))
		elif not _pisado.is_empty():
			_ok(false, "%s no tiene que encerrar: %s" % [k, str(_pisado)])
	_ok(float(kit.ataques["garra"][2]) >= 12.0, "entre una garra y otra pasan %.0f segundos" % float(kit.ataques["garra"][2]))
	for como in ["muere", "lo aturden", "desaparece"]:              # si a él le pasa algo mientras lo aprieta, el jugador se suelta igual
		_nuevo()
		kit = raton._kit
		_acomodar(4.2)
		await _espera(5.0)                                       # el juego no deja aturdir de nuevo a uno que recién se soltó
		_pisado = {}
		_acomodar(4.2)
		await _espera(0.3)
		kit._hacer("garra", 0.12)
		var agarro: float = await _hasta(4.0, func() -> bool: return not _pisado.is_empty())
		_ok(agarro > 0.0, "  lo agarró")
		match como:
			"muere":
				raton.recibir_golpe(int(raton.vida_max) + 1)
			"lo aturden":
				raton.get_node("Estados").aplicar("aturdido", 1.0, 0.0, actor.global_position)
			"desaparece":
				raton.free()
		await _espera(1.3)
		_ok(float(_pisado.get("aturdido", 0.0)) < 1.1 and float(actor.get_node("Estados").activos.get("aturdido", {"hasta": -1.0})["hasta"]) <= EstadosReloj.reloj, "garra, y él %s: el jugador queda libre (%.2f s)" % [como, float(_pisado.get("aturdido", 0.0))])

	print("por dónde se pasa:")
	_nuevo()
	kit = raton._kit
	var sin_claro := 0
	for i in 60:
		_acomodar(7.0)
		kit._dir = Vector3(0, 0, 1)
		kit._semilla = i * 131
		kit._semilla_en = -1
		kit._esquirla(0)
		var p := _claro(kit)
		var d := 99.0
		for k in kit.ESQUIRLAS:
			d = minf(d, kit._plano(p - kit._esquirla(k)).length() - 1.3)
		if d < 0.12 or kit._plano(p - kit._centro_lluvia).length() > 3.4:
			sin_claro += 1
	_ok(sin_claro == 0, "en la lluvia siempre hay un claro a menos de 3,4 bloques (60 lluvias, sin claro: %d)" % sin_claro)
	var bien := 0
	for i in 40:
		kit._semilla = i * 97
		var ancho: float = 6.0 * kit.PASILLO * 2.0
		if absf(kit._pasillo()) * 6.0 < 4.2 and ancho > 2.4:
			bien += 1
	_ok(bien == 40, "la muralla siempre deja su pasillo (%.1f bloques de ancho a 6 de él)" % (6.0 * kit.PASILLO * 2.0))
	for salta in [false, true]:
		_acomodar(4.5)
		await _espera(0.3)
		var v0: float = actor.vida
		kit._hacer("coletazo", 0.12)
		await _hasta(6.0, func() -> bool:
			if salta and actor.is_on_floor() and kit._t > 0.95 and kit._t < 1.75:
				_saltar()
			return kit._nombre != "coletazo")
		_ok((actor.vida < v0) != salta, "el coletazo %s" % ("se pasa saltando" if salta else "pega al que se queda parado"))

	print("su huevo:")
	_nuevo()
	kit = raton._kit
	_ok(is_instance_valid(kit._nido) and absf(kit._plano(kit._nido.global_position - raton.origen).length() - 7.0) < 1.0, "está al lado de donde vive (a %.1f bloques)" % kit._plano(kit._nido.global_position - raton.origen).length())
	actor.colocar(_piso(centro + Vector3(0, 0, 15.0)))
	raton._estado = "paseo"
	var lo_visita: float = await _hasta(60.0, func() -> bool: return kit._clip == "Ternura")
	_ok(lo_visita > 0.0, "lo va a ver y le echa el aliento tibio (a los %.0f s)" % lo_visita)
	actor.colocar(_piso(centro + Vector3(0, 0, 30.0)))
	var duerme: float = await _hasta(60.0, func() -> bool: return kit._clip == "Dormido")
	actor.colocar(_piso(raton.global_position + Vector3(0, 0, 15.5)))
	var despierta: float = await _hasta(8.0, func() -> bool: return kit._clip == "Despierta")
	_ok(duerme > 0.0 and despierta > 0.0, "si no hay nadie cerca se duerme (a los %.0f s) y si alguien llega se levanta (a los %.1f s)" % [duerme, despierta])
	var nido = kit._nido
	raton.free()
	await _espera(4.5)
	var sobran := []
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level or n is OmniLight3D or str(n.get_script()).contains("esmeraldas") or n.has_method("quebrar"):
			sobran.append(n)
	_ok(sobran.is_empty() and not is_instance_valid(nido), "se va y no deja cristales, luces ni huevo (%s)" % str(sobran))


func _saltar() -> void:
	actor.saltar()
