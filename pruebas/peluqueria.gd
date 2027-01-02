extends Node
## La peluquería de Miraluna (juego3d/mundo/peluqueria.gd): dónde queda, a quién atiende, y que cobre bien, con servidor y sin él. Lo del servidor se prueba aparte:
## python3 pruebas/lua.py guardado
## Sin mirar: PRUEBA=1.

const Razas := preload("res://juego3d/jugador/razas.gd")
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const Peluqueria := preload("res://juego3d/mundo/peluqueria.gd")
const Ciudad := preload("res://juego3d/mundo/ciudad_grande.gd")
const RAZA := "gato_maine_coon"

var bien := true


class MundoFalso extends Node3D:
	var capital: Node3D
	var _sedes := {"gatos": Vector3i(202, 15, 496), "perros": Vector3i(2246, 15, 442)}


class HudFalso extends Node:
	var activos := true

	func _controles_activos(si: bool) -> void:
		activos = si


class JuegoFalso extends Node3D:
	var jugador: Node3D
	var mundo := MundoFalso.new()
	var hud := HudFalso.new()
	var camara := Camera3D.new()


func revisar(si: bool, que: String) -> void:
	print(("  OK   " if si else "  FALLA ") + que)
	bien = bien and si


func espera(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _llega(op: int, datos: Dictionary) -> void:
	Red._recibir({"match_data": {"op_code": str(op), "data": Marshalls.utf8_to_base64(JSON.stringify(datos))}})


func _ready() -> void:
	seed(5)
	var juego := JuegoFalso.new()
	add_child(juego)
	juego.add_child(juego.mundo)
	juego.add_child(juego.hud)
	juego.add_child(juego.camara)
	juego.jugador = load("res://juego3d/jugador/jugador3d.tscn").instantiate()
	juego.add_child(juego.jugador)
	juego.jugador.set_physics_process(false)
	juego.jugador.poner_raza(RAZA, "macho", {})
	juego.jugador.poner_equipo({})
	Red.look_cambiado.connect(func(d: Dictionary) -> void:          # lo que en el juego hace principal3d.gd
		if d.get("ok", false):
			juego.jugador.poner_cara(Razas.cara_de(d)))
	Red.sin_conexion = true
	Red.personaje = {"bando": "gatos", "raza": RAZA, "sexo": "macho", "oro": 60}
	var p := Peluqueria.new()
	p.juego = juego
	juego.add_child(p)

	print("1) El puesto")
	var ciudad := Ciudad.new()
	juego.mundo.add_child(ciudad)
	ciudad.construir("perros")
	juego.mundo.capital = ciudad
	await espera(90)
	revisar(not is_instance_valid(p._puesto), "en la ciudad de los perros no hay")
	ciudad.queue_free()
	ciudad = Ciudad.new()
	juego.mundo.add_child(ciudad)
	ciudad.construir("gatos")
	juego.mundo.capital = ciudad
	for i in 600:
		await get_tree().process_frame
		if is_instance_valid(p._puesto):
			break
	revisar(is_instance_valid(p._puesto) and p._puesto.get_parent() == ciudad, "se arma solo en Miraluna y cuelga de la ciudad")
	revisar(p._anima != null and p._anima.is_playing() and p._mallas.size() == 2, "está andando, y tiene su malla para verla de lejos")
	var choca := []
	for f: CollisionShape3D in ciudad._cuerpo.get_children():
		for s in Peluqueria.SOLIDOS:
			var suyo: Transform3D = f.global_transform.affine_inverse() * p._puesto.global_transform * Transform3D(Basis.IDENTITY, s[0])
			var a: Vector3 = (f.shape as BoxShape3D).size * 0.5
			var c := suyo.origin
			var m: Vector3 = (suyo.basis * (s[1] as Vector3)).abs() * 0.5
			if absf(c.x) < a.x + m.x - 0.02 and absf(c.y) < a.y + m.y - 0.02 and absf(c.z) < a.z + m.z - 0.02:
				choca.append(s[0])
	revisar(choca.is_empty(), "no se mete en ningún edificio ni farol %s" % str(choca))
	var cerca := 99.0
	for t in Ciudad.plano()["gatos"]["arboles"]:
		cerca = minf(cerca, Vector2(float(t[0]), float(t[1])).distance_to(Vector2(Peluqueria.LUGAR.x, Peluqueria.LUGAR.z)))
	revisar(cerca > 6.0, "ni en un árbol (el más cercano, a %.1f)" % cerca)
	var frente: Vector3 = ciudad.to_local(p._puesto.to_global(Vector3(0, 0, 2.2)))
	revisar(frente.z > 2.4 and frente.z < 5.0, "y deja libre la calle: le quedan %.1f bloques de los 9,5" % (frente.z + 4.5))
	revisar(p._vivo != null and p._vivo.cara["tonos"] == Peluqueria.LOOK["tonos"] and p._vivo.equipo.is_empty(), "Rulo está en su puesto, con su look")
	var marcas: Array = p.marcas()
	revisar(marcas.size() == 1 and Vector2(marcas[0].x, marcas[0].z).distance_to(Vector2(249, 504)) < 2.0, "sale en el mapa")
	Red.personaje["bando"] = "perros"
	revisar(p.marcas().is_empty(), "pero no en el de los perros")
	Red.personaje["bando"] = "gatos"

	print("2) A quién atiende")
	var r: Vector3 = p._rulo.global_position
	revisar(p.cercano(Vector2(r.x, r.z - 3.0)).get("atiende") == p and p.cercano(Vector2(r.x, r.z - 6.0)).is_empty(), "el botón sale de cerca, y de lejos no")
	juego.jugador.global_position = r + Vector3(0, 0, -3)
	juego.jugador.poner_raza("perro_rottweiler", "hembra", {})
	p.atender()
	await espera(2)
	revisar(p._pantalla == null and not juego.jugador.control_externo, "a la que todavía no trae rasgos para elegir le dice que no, y sigue jugando")
	juego.jugador.poner_raza(RAZA, "hembra", {})
	juego.jugador.poner_equipo({})
	Red.oro = Peluqueria.costo() + 1
	p.atender()
	await espera(3)
	revisar(p._pantalla != null and p._pantalla._botones.size() == 2, "a la hembra le cambia los ojos")
	p._pantalla.elegir("mirada", 1)
	p._pantalla._pagar()
	await espera(30)
	revisar(Red.oro == 1 and juego.jugador.cara["tonos"] == [0, 0, 0, 0, 0, 0, 0, 0, 1] and (juego.jugador.vivo._mallas[0] as Dictionary).has("ojos_cachorro") and not (juego.jugador.vivo._mallas[0] as Dictionary).has("ojos_siempre"), "y sale con los que eligió")
	await espera(120)
	juego.jugador.poner_raza(RAZA, "macho", {"ojos": 2, "boca": 1, "tonos": [3, 0, 0, 0]})
	juego.jugador.poner_equipo({})
	juego.jugador.ko = true
	p.atender()
	revisar(p._pantalla == null, "noqueado no")
	juego.jugador.ko = false

	print("3) Sin conexión")
	var precio := Peluqueria.costo()
	revisar(precio == int(JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mercado.json"))["peluqueria"]) and precio > 0, "cuesta lo que dice mercado.json: %d" % precio)
	Red.oro = precio - 10
	p.atender()
	await espera(3)
	var q: Control = p._pantalla
	revisar(q != null and q.tonos == [3, 0, 0, 0, 0, 0, 0, 0, 0], "abre la pantalla con el look que trae puesto")
	revisar(juego.jugador.control_externo and not juego.hud.activos and p.cercano(Vector2(r.x, r.z)).is_empty(), "mientras tanto el personaje se queda quieto")
	q.elegir("pelaje", 8)
	revisar(q._boton_si.disabled and "te faltan 10" in q._nota.text, "sin oro no deja: «%s»" % q._nota.text)
	q._pagar()
	revisar(Red.oro == precio - 10 and juego.jugador.cara["tonos"][0] == 3, "ni cobra ni cambia")
	q.cerrar()
	await espera(20)
	revisar(p._pantalla == null and not juego.jugador.control_externo and juego.hud.activos, "al salir sigue jugando")
	Red.oro = precio + 7
	p.atender()
	await espera(3)
	q = p._pantalla
	revisar(q._boton_si.disabled, "sin cambiar nada no se paga")
	q.elegir("pelaje", 8)
	q.elegir("melena", 3)
	revisar(not q._boton_si.disabled and str(precio) in q._boton_si.text, "con cambios sí: «%s»" % q._boton_si.text)
	q._como_estaba()
	revisar(q.tonos == [3, 0, 0, 0, 0, 0, 0, 0, 0] and q._boton_si.disabled, "«Como estaba» vuelve a como llegó")
	q.elegir("pelaje", 8)
	q.elegir("melena", 3)
	q._pagar()
	q._pagar()                                             # doble toque
	await espera(4)
	revisar(Red.oro == 7 and Red.personaje["oro"] == 7, "cobra una sola vez")
	revisar(juego.jugador.cara == {"ojos": 2, "boca": 1, "tonos": [8, 0, 0, 0, 0, 0, 0, 3, 0]} and Red.personaje["tonos"] == [8, 0, 0, 0, 0, 0, 0, 3, 0], "sale con su look nuevo, la misma cara, y queda guardado")
	revisar((juego.jugador.vivo._mallas[0] as Dictionary).has("var_trenza_atras") and (juego.jugador.vivo._con_pelo[0] as ShaderMaterial).get_shader_parameter("pintado") == true, "y se le ve")
	await espera(20)
	revisar(p._pantalla == null and not juego.jugador.control_externo, "y sigue jugando")

	print("4) Con servidor")
	Red.set_process(false)                                 # el servidor es de mentira: contesta esta prueba (_llega)
	Red._ws = WebSocketPeer.new()
	Red.sin_conexion = false
	Red.en_mundo = true
	Red.oro = precio * 3
	p.atender()
	await espera(3)
	q = p._pantalla
	q.elegir("raya", 4)
	q._pagar()
	revisar(Red.oro == precio * 3 and p._espera > 0.0 and juego.jugador.cara["tonos"][1] == 0, "espera a que el servidor cobre: antes no cambia nada")
	q.elegir("raya", 6)
	q._al_azar()
	revisar(q.tonos[1] == 4 and q._boton_si.disabled, "y mientras espera no se puede cambiar otra cosa ni pagar de nuevo")
	_llega(38, {"oro": 12, "ganado": 0})                  # justo se quedó sin oro (lo gastó en otro lado)
	_llega(53, {"ok": false, "tonos": [8, 0, 0, 0, 0, 0, 0, 3, 0], "ojos": 2, "boca": 1})
	await espera(2)
	revisar(p._pantalla == q and q._boton_si.disabled and juego.jugador.cara["tonos"][1] == 0, "si dice que no, avisa y no cambia")
	_llega(38, {"oro": precio, "ganado": 5})
	q.oro = Red.oro
	q._poner_al_dia()
	q._pagar()
	p._espera = 0.01
	await espera(3)
	revisar(p._pantalla == q and "no contestó" in q._nota.text and not q._boton_si.disabled, "si no contesta, lo dice y deja probar de nuevo")
	q._pagar()
	_llega(38, {"oro": 0, "ganado": -precio})
	_llega(53, {"ok": true, "tonos": [8.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 3.0], "ojos": 2.0, "boca": 1.0})
	await espera(3)
	revisar(Red.oro == 0 and juego.jugador.cara["tonos"] == [8, 4, 0, 0, 0, 0, 0, 3, 0] and p._pantalla == null, "si dice que sí, cambia y se cierra")
	_llega(53, {"ok": true, "ojos": 0, "boca": 0})          # sin tonos: los de siempre
	await espera(2)
	revisar(Red.personaje["tonos"] == [0, 0, 0, 0, 0, 0, 0, 0, 0] and juego.jugador.cara["ojos"] == 0, "y entiende que «sin colores» son los de siempre")
	Red.oro = precio
	p.atender()
	await espera(3)
	revisar(p._pantalla != null, "se abre otra vez")
	juego.jugador.ko = true
	await espera(3)
	revisar(p._pantalla == null and not juego.jugador.control_externo, "si lo noquean adentro, se cierra sola")
	Red.en_mundo = false
	ciudad.queue_free()
	await espera(40)
	revisar(not is_instance_valid(p._puesto) and p.cercano(Vector2(r.x, r.z)).is_empty(), "si se va de la ciudad, el puesto se va con ella")
	print("PELUQUERIA OK" if bien else "PELUQUERIA CON FALLAS")
	get_tree().quit(0 if bien else 1)
