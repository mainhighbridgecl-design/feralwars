extends Node3D
## Prototipos 3D independientes del daño. Nunca aplicar estados, daño, curas ni movimiento aquí.
## La escena de combate podrá llamar a mostrar con el punto y la dirección reales al integrar cada receta.

const PALETAS := {
	"acero": "80cfff", "oro": "ffce68", "fuego": "ff7844", "cerezo": "ff8fc4",
	"espiritu": "a7e7ff", "hielo": "85deff", "rayo": "fff18b", "naturaleza": "8cda65",
	"cielo": "b6e5ff", "vida": "72f4b4", "sombra": "9e80de", "veneno": "abd94e",
	"rojo": "f57359", "cuatro": "c3e4ff"
}
const FORMAS := ["barrido","impacto","ascenso","corte","equis","onda","escudo","aura",
	"vinculo","marca","campo","proyectil","muro","haz","lluvia","cono","bestia","trampa",
	"columna","nube","dragon","martillo"]

var _perfil: Dictionary
var _tiempo := 0.0
var _duracion := 1.0
var _dir := Vector3.FORWARD
var _r := 2.0
var _color := Color.WHITE
var _forma := ""
var _cantidad := 1
var _siguiente := 0
var _intervalo := 0.0
var _piezas: Array[Dictionary] = []


static func mostrar(padre: Node, pos: Vector3, direccion: Vector3, perfil: Dictionary) -> Node3D:
	var n := new()
	n._perfil = perfil.duplicate(true)
	padre.add_child(n)
	n.global_position = pos
	n._iniciar(direccion)
	return n


func _iniciar(direccion: Vector3) -> void:
	_dir = Vector3(direccion.x, 0, direccion.z).normalized()
	if _dir.length_squared() < 0.01:
		_dir = Vector3.FORWARD
	rotation.y = atan2(_dir.x, _dir.z)
	_duracion = clampf(float(_perfil.get("duracion", 1)), 0.3, 12)
	_r = clampf(float(_perfil.get("radio", 2)), 0.5, 10)
	_color = Color(str(PALETAS.get(str(_perfil.get("paleta", "acero")), "ffffff")))
	_forma = str(_perfil.get("forma", "onda"))
	_cantidad = clampi(int(_perfil.get("repeticiones", 1)), 1, 12)
	_intervalo = maxf(0.05, float(_perfil.get("intervalo", _duracion / _cantidad)))
	_emitir(0)
	_siguiente = 1


func _material(c: Color, alfa: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(c, alfa)
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 1.3
	return m


func _pieza(mesh: Mesh, pos: Vector3, giro: Vector3, escala: Vector3, viaje: Vector3,
		vida: float, c: Color, alfa := 0.9, crece := 0.35) -> void:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = _material(c, alfa)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	n.position = pos
	n.rotation = giro
	n.scale = escala
	_piezas.append({"n": n, "ini": _tiempo, "vida": vida, "pos": pos, "escala": escala,
		"viaje": viaje, "alfa": alfa, "crece": crece})


func _arco(apertura: float, ancho: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segmentos := 48
	for i in segmentos:
		var a := -apertura * 0.5 + apertura * float(i) / segmentos
		var b := -apertura * 0.5 + apertura * float(i + 1) / segmentos
		var p := Vector3(sin(a), 0, cos(a))
		var q := Vector3(sin(b), 0, cos(b))
		var w := ancho * (0.2 + 0.8 * sin(PI * float(i) / segmentos))
		var v := ancho * (0.2 + 0.8 * sin(PI * float(i+1) / segmentos))
		for x in [p, q, p*(1-w), p*(1-w), q, q*(1-v)]:
			st.add_vertex(x)
	return st.commit()


## Hoja curva y afilada en el plano vertical perpendicular al viaje: las dos diagonales forman X.
func _filo_diagonal(signo: float, ancho: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 24:
		var a := float(j) / 24.0
		var b := float(j+1) / 24.0
		var p := Vector3(lerpf(-1,1,a), signo*lerpf(-0.8,0.8,a), 0.22*sin(PI*a))
		var q := Vector3(lerpf(-1,1,b), signo*lerpf(-0.8,0.8,b), 0.22*sin(PI*b))
		var pa := p+Vector3(-signo,1,0)*ancho*sin(PI*a)
		var qa := q+Vector3(-signo,1,0)*ancho*sin(PI*b)
		for v in [p, q, pa, pa, q, qa]:
			st.add_vertex(v)
	return st.commit()


func _bola() -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = 0.5
	m.height = 1.0
	m.radial_segments = 12
	m.rings = 6
	return m


func _onda(pos: Vector3, radio: float, vida: float, c: Color) -> void:
	_pieza(_arco(TAU, 0.035), pos, Vector3.ZERO, Vector3.ONE * radio, Vector3.ZERO, vida, c, 0.7, 0.6)


func _chispas(pos: Vector3, radio: float, c: Color, indice: int) -> void:
	var m := BoxMesh.new()
	m.size = Vector3.ONE
	for i in 10:
		var a := TAU * float(i) / 10 + indice * 0.7
		var d := Vector3(sin(a)*radio, 0.5 + float(i % 3)*0.4, cos(a)*radio)
		_pieza(m, pos, Vector3(a, a, a), Vector3(0.045, 0.15, 0.045), d, 0.48, c, 0.9, -0.6)


func _corte(pos: Vector3, apertura: float, inclinacion: float, radio: float, vida: float, c: Color, viaje := Vector3.ZERO) -> void:
	_pieza(_arco(apertura, 0.21), pos, Vector3(0, 0, inclinacion), Vector3.ONE*radio, viaje, vida, c)
	_pieza(_arco(apertura, 0.043), pos+Vector3.UP*0.025, Vector3(0,0,inclinacion), Vector3.ONE*radio, viaje, vida*0.7, Color.WHITE, 0.95)


func _emitir(i: int) -> void:
	var c := _color
	if str(_perfil.get("paleta")) == "cuatro":
		c = Color(str(PALETAS[["hielo","rayo","naturaleza","fuego"][i % 4]]))
	var paso := maxf(0.22, _duracion / _cantidad)
	var centro := Vector3.UP * 0.9
	var punta := Vector3(0, 0.8, minf(_r, 2.8))
	match _forma:
		"equis" when _perfil.has("velocidad"):
			var vida := _r / maxf(1.0, float(_perfil["velocidad"]))
			var signo := -1.0 if i % 2 == 0 else 1.0
			var viaje := Vector3(0,0,_r)
			_pieza(_filo_diagonal(signo,0.28), centro+Vector3.UP*0.25, Vector3.ZERO, Vector3.ONE*1.0, viaje, vida, c, 0.98, 0.08)
			_pieza(_filo_diagonal(signo,0.055), centro+Vector3.UP*0.25, Vector3.ZERO, Vector3.ONE*1.0, viaje, vida, Color("fff2be"), 1.0, 0.08)
			_chispas(centro, 1.6, c, i)
		"corte", "equis", "barrido", "ascenso":
			var inclinacion := (-0.65 if i % 2 == 0 else 0.65)
			var apertura := TAU if _forma == "barrido" else 2.35
			var viaje := Vector3(0, 0.7, _r*0.65) if _forma == "ascenso" or _forma == "equis" else Vector3.ZERO
			_corte(centro, apertura, inclinacion if _forma != "barrido" else 0.02, minf(_r,3.2), minf(0.65,paso+0.22), c, viaje)
			_chispas(centro, minf(_r,2.5), c, i)
		"impacto", "onda", "trampa":
			var p := punta if _forma == "impacto" else Vector3.ZERO
			_onda(Vector3(p.x, 0.045, p.z), _r, 0.52, c)
			_pieza(_bola(), p+Vector3.UP*0.2, Vector3.ZERO, Vector3.ONE*0.55, Vector3.UP*0.3, 0.44, c)
			_chispas(p, _r, c, i)
		"escudo", "aura", "campo", "marca", "bestia", "nube":
			var dt := minf(_duracion, maxf(0.45, paso+0.18))
			var pos := punta if _forma == "marca" else Vector3.ZERO
			_onda(pos+Vector3.UP*0.04, _r, dt, c)
			_onda(pos+Vector3.UP*1.25, _r*0.65, dt, c)
			if _forma == "escudo" or _forma == "nube":
				_pieza(_bola(), pos+Vector3.UP, Vector3.ZERO, Vector3(_r*1.4,2.5,_r*1.4), Vector3.ZERO, dt, c, 0.19, 0.04)
			_chispas(pos+Vector3.UP*0.4, minf(_r,3), c, i)
		"proyectil", "cono", "dragon", "haz", "vinculo", "martillo":
			var n := 7 if _forma == "dragon" else 3 if _forma == "cono" else 1
			for j in n:
				var x := (float(j)-float(n-1)*0.5)*0.26
				var viaje := Vector3(x*_r, 0.15*sin(j), _r)
				var p := centro-Vector3(0,0,float(j)*0.23)
				var vida := minf(0.9, paso+0.3)
				var ancho := 0.32 if _forma == "dragon" else 0.16
				_pieza(_bola(), p, Vector3.ZERO, Vector3(ancho,ancho,0.7), viaje, vida, c)
				_pieza(_bola(), p, Vector3.ZERO, Vector3(ancho*0.4,ancho*0.4,0.35), viaje, vida, Color.WHITE)
			if _forma == "martillo":
				_chispas(Vector3(0,1,_r*0.7), 1.5, c, i)
		"lluvia", "columna", "muro":
			var cantidad := 5 if _forma == "muro" else 1
			for j in cantidad:
				var pos := Vector3((j-2)*_r/5, 0, _r*0.55) if _forma == "muro" else Vector3(sin(i*2.4)*_r*0.65,0,cos(i*2.4)*_r*0.65)
				if _forma == "columna":
					pos = Vector3.ZERO
				_pieza(_bola(), pos+Vector3.UP*3.5, Vector3.ZERO, Vector3(0.38,1.8,0.38), Vector3.DOWN*3, minf(0.75,paso+0.25), c)
				_onda(pos+Vector3.UP*0.04, minf(_r,1.7), 0.65, c)
				_chispas(pos, 1.2, c, i)


func _process(delta: float) -> void:
	_tiempo += delta
	while _siguiente < _cantidad and _tiempo >= _siguiente * _intervalo:
		_emitir(_siguiente)
		_siguiente += 1
	for i in range(_piezas.size()-1, -1, -1):
		var d := _piezas[i]
		var n: MeshInstance3D = d["n"]
		var f := clampf((_tiempo-float(d["ini"]))/float(d["vida"]),0,1)
		if f >= 1.0:
			n.queue_free()
			_piezas.remove_at(i)
			continue
		n.position = Vector3(d["pos"]) + Vector3(d["viaje"]) * f
		n.scale = Vector3(d["escala"]) * maxf(0.12, 1.0+float(d["crece"])*f)
		var mat := n.material_override as StandardMaterial3D
		var c := mat.albedo_color
		c.a = float(d["alfa"]) * minf(1.0, f*8.0+0.1) * (1.0-smoothstep(0.6,1.0,f))
		mat.albedo_color = c
	if _tiempo > _duracion+1 and _piezas.is_empty():
		queue_free()
