extends "res://juego3d/mundo/rocas_arbustos.gd"
## Dos lotes animados por trozo como máximo. Sin proceso ni física por planta.
const BRISA := preload("res://juego3d/materiales/brisa.gdshader")
const Distribucion := preload("res://juego3d/mundo/distribucion.gd")
var _material_viento: ShaderMaterial
var _nivel := 2
var _copas := []
var _hierbas := []
var _petalos := []
var _cerca: MultiMeshInstance3D
var _cantidad_hierba := 0
var _cantidad_petalos := 0

func _mover_desde(inicio: int, destino: Array, datos: Color) -> void:
	for i in range(inicio,_lotes[0].size()):
		var pieza: Array = _lotes[0][i]
		destino.append([pieza[0],pieza[1],datos])
	_lotes[0].resize(inicio)

func plantar(pos: Vector3, zona: String, gatos: bool, alto: int, nieve: bool, especie := 0) -> void:
	var inicio: int = _lotes[0].size()
	super.plantar(pos,zona,gatos,alto,nieve,especie)
	# La misma fase en toda la copa mantiene unidas las piezas. El tronco queda fijo.
	var fase := fposmod(pos.x*0.37+pos.z*0.26,TAU)
	_mover_desde(inicio+1,_copas,Color(pos.y,fase,alto,1))
	if nieve or not felina or (especie==0 and (alto==8 or zona=="c_sombra")):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector2i(pos.x,pos.z))
	for i in 8:
		var angulo := i*2.4
		var h := alto*0.62
		var centro := pos+Vector3(cos(angulo)*1.68,h,sin(angulo)*1.68)
		var base := Basis(Vector3.UP,angulo).rotated(Vector3.RIGHT,angulo*0.4)
		var forma := Transform3D(base.scaled_local(Vector3(0.135,0.048,0.087)),centro)
		_petalos.append([forma,Color("ffb6d6") if i%2 else Color("ff83b2"),Color(pos.y,rng.randf()*TAU,h,2)])

func sembrar(pasto: Dictionary, grupos: Array, mundo) -> void:
	for item in grupos:
		var p: Vector3 = item[1]
		pasto.erase(Vector2i(floori(p.x/3),floori(p.z/3)))
	var rng := RandomNumberGenerator.new()
	for celda in pasto:
		var c: Vector2i = celda*3+Vector2i.ONE
		if mundo._distribucion.reservas.has(celda) or mundo._bloqueadas.has(c):
			continue
		var indice: int = mundo.zona_en(c)
		if indice<0:
			continue
		var zona: Dictionary = mundo.zonas[indice]
		if zona.bando=="arena" or zona.id in ["c_glaciar","c_volcan","c_desierto","c_canon","c_crater"]:
			continue
		rng.seed = hash(Vector3i(c.x,391,c.y))
		var cerca := false
		var cerezo := false
		for d in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var vecino: Vector2i = c+d*3
			if mundo._arboles.has(vecino):
				cerca = true
				var arbol: Dictionary = mundo._arboles[vecino]
				cerezo = arbol.get("especie",0)==3 or (arbol.get("especie",0)==0 and arbol.alto!=8 and not arbol.get("nieve",false) and cerezal(zona.id,vecino.x,vecino.y))
				break
		var claro := false
		for centro in Distribucion.CLAROS:
			if c.distance_to(centro)<33:
				claro = true
		if rng.randf()>(0.12 if claro else (0.64 if cerca else 0.26)):
			continue
		var pos := Vector3(c.x+0.5,pasto[celda],c.y+0.5)
		_origen = Transform3D(Basis(Vector3.UP,rng.randf()*TAU),pos)
		if cerca and not claro:
			_hojarasca(rng,cerezo)
			if rng.randf()<0.105:
				_tronco()
				continue
			if rng.randf()<0.24:
				_hongos()
				continue
		_prado(rng,pos,zona.bando=="perros",claro,cerezo)

func _prado(rng: RandomNumberGenerator, pos: Vector3, seco: bool, claro: bool, cerezo: bool) -> void:
	var inicio: int = _lotes[0].size()
	var tonos := ["518545","8db74d","b8cd65"] if seco else ["327360","59a575","92c76e"]
	var flores := ["ffe078","fff6da","ff9863"] if seco else ["f9f2dc","c4adff","ff9fc3"]
	var tono: String = "ffa6cd" if cerezo else flores[rng.randi_range(0,2)]
	var florido := rng.randf()<0.32
	var escala := 0.68 if claro else 1.0
	for j in rng.randi_range(2,4):
		var x := rng.randf_range(-0.8,0.8)
		var z := rng.randf_range(-0.8,0.8)
		var h := rng.randf_range(0.24,0.48)*escala
		for i in 3:
			b(x+(i-1)*0.125,0,z+0.075*(i%2),0.11,h*(1.0 if i==1 else 0.63),0.105,tonos[i])
		if florido and j<2:
			b(x,0,z,0.065,h+0.12,0.065,tonos[0])
			flor(x,h+0.1,z,tono,0.92)
	_mover_desde(inicio,_hierbas,Color(pos.y,fposmod(pos.x*0.37+pos.z*0.26,TAU),0.54,0))

func _hojarasca(rng: RandomNumberGenerator, cerezo: bool) -> void:
	var colores := ["f4a2b8","f8c1cf","e2789f"] if cerezo else ["c28344","ad6437","e6af58"]
	for i in 6:
		b(rng.randf_range(-0.86,0.86),0.01,rng.randf_range(-0.86,0.86),0.22,0.032,0.13,colores[i%3],i*2.4)

func _hongos() -> void:
	for i in 3:
		var k := 1.0-i*0.21
		var x := i*0.38
		var z := (i%2)*0.36
		b(x,0,z,0.16*k,0.33*k,0.16*k,"f1dbad")
		b(x,0.26*k,z,0.47*k,0.15*k,0.44*k,"ca4940")
		b(x,0.41*k,z,0.33*k,0.09*k,0.32*k,"eb704b")
		b(x+0.07*k,0.5*k,z,0.1*k,0.025,0.1*k,"ffedcc")

func _tronco() -> void:
	b(0,0,0,1.91,0.49,0.51,"684133")
	b(0,0.49,0,1.76,0.08,0.32,"825037")
	for lado in [-1,1]:
		b(lado*0.97,0.055,0,0.04,0.38,0.4,"e4b273")
		b(lado,0.135,0,0.035,0.22,0.24,"ac6c43")
	b(-0.41,0.56,0,0.68,0.09,0.35,"769342")
	b(0.32,0.46,0,0.19,0.33,0.2,"684133")

func _lote_vivo(piezas: Array, nombre: String) -> MultiMeshInstance3D:
	if _material_viento==null:
		_material_viento = ShaderMaterial.new()
		_material_viento.shader = BRISA
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = true
	m.use_custom_data = true
	m.mesh = BoxMesh.new()
	m.instance_count = piezas.size()
	for i in piezas.size():
		m.set_instance_transform(i,piezas[i][0])
		m.set_instance_color(i,piezas[i][1])
		m.set_instance_custom_data(i,piezas[i][2])
	var lote := MultiMeshInstance3D.new()
	lote.name = nombre
	lote.multimesh = m
	lote.material_override = _material_viento
	add_child(lote)
	piezas.clear()
	return lote

func terminar(padre: Node3D) -> void:
	if _copas.is_empty() and _hierbas.is_empty() and _petalos.is_empty():
		super.terminar(padre)
		return
	if not _copas.is_empty():
		_lote_vivo(_copas,"Copas").extra_cull_margin = 0.3
	_cantidad_hierba = _hierbas.size()
	_cantidad_petalos = _petalos.size()
	if _cantidad_hierba+_cantidad_petalos>0:
		# Intercalar por árbol mantiene pétalos en todos los cerezos al reducir calidad.
		for i in 8:
			for j in range(i,_cantidad_petalos,8):
				_hierbas.append(_petalos[j])
		_petalos.clear()
		_cerca = _lote_vivo(_hierbas,"Sotobosque")
		_cerca.extra_cull_margin = 9.0
		_cerca.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		poner_calidad(_nivel)
	_agrupar()
	padre.add_child(self)

func poner_calidad(n: int) -> void:
	_nivel = clampi(n,0,3)
	if _cerca!=null:
		_cerca.visibility_range_end = [56.0,48.0,38.0,28.0][_nivel]
		_cerca.multimesh.visible_instance_count = _cantidad_hierba+(_cantidad_petalos>>maxi(0,_nivel-1))
