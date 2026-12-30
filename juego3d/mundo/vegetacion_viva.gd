extends "res://juego3d/mundo/rocas_arbustos.gd"
## Lotes de instancias compartidos por trozo. Sin proceso ni física por planta.
const BRISA := preload("res://juego3d/materiales/brisa.gdshader")
const Distribucion := preload("res://juego3d/mundo/distribucion.gd")
const EMISORES:=40
var _material_viento: ShaderMaterial
static var _material_flor: ShaderMaterial
var _nivel := 2
var _manchas:={}
const Flora:=preload("res://juego3d/mundo/flora_baja.gd")
var _mundo_flora
var restos:=[]
var _apoyo
var _suelo_muestreado:={}
func preparar_flora(m)->void:
	_mundo_flora=m

func apoyar(p:Vector3)->Vector3:
	# Intersección con el bisel real, solo en las cubiertas remodeladas.
	var celda:=Vector2i(floori(p.x/3.),floori(p.z/3.))*3
	if not _mundo_flora._relieve.has(celda):return p
	var h:Vector4i=_mundo_flora._relieve[celda]
	if absf(p.y-h.y)>.01:return p
	if _apoyo==null:
		_apoyo=preload("res://juego3d/mundo/relieve.gd").new()
		_apoyo.mundo=_mundo_flora
		_apoyo.mapa=_mundo_flora._relieve
	if not _suelo_muestreado.has(celda):
		var desde:int=_apoyo.idx.size()
		_apoyo.panel(Vector3i(celda.x*4/3,h.y,celda.y*4/3),Vector3i.RIGHT,Vector3i.BACK,4)
		_suelo_muestreado[celda]=desde
	var inicio:int=_suelo_muestreado[celda]
	var indices:PackedInt32Array=_apoyo.idx
	var vertices:PackedVector3Array=_apoyo.v
	# Si queda en el aire tras redondear el canto, recogerla dentro de su celda.
	var centro:=Vector3(celda.x+1.5,h.y,celda.y+1.5)
	for t in [0.,.12,.24,.4,.6]:
		var q:=p.lerp(centro,t)+Vector3.UP*1.2
		for j in range(inicio,inicio+96,3):
			var b=Geometry3D.ray_intersects_triangle(q,Vector3.DOWN,vertices[indices[j]],vertices[indices[j+1]],vertices[indices[j+2]])
			if b!=null:return b
	return p

func agrupar_planta(id:int,p:Vector3,base:Basis)->void:
	if not _manchas.has(id):_manchas[id]=[]
	var tinta:Color=_mundo_flora._transicion.vegetacion(p)
	if id==18:tinta=Color.WHITE
	if id<9 or id==12 or id==13:tinta=Color.WHITE.lerp(tinta,.37)
	_manchas[id].append([Transform3D(base,p),tinta])

func modelo(id,pos,k=1.0,g=0.0):
	if id==1 and _mundo_flora!=null and preload("res://juego3d/mundo/humedal.gd").propia(_mundo_flora,pos):
		# La roca de musgo se talla en el mismo lote que el suelo. Distribucion conserva su cuerpo.
		return
	if _mundo_flora!=null and id==0:
		agrupar_planta(18,apoyar(pos),Basis(Vector3.UP,g).scaled_local(Vector3.ONE*k))
		return
	if _mundo_flora!=null and id>=6 and id<=11:
		agrupar_planta(id+4,apoyar(pos),Basis(Vector3.UP,g).scaled_local(Vector3.ONE*k))
		return
	super.modelo(id,pos,k,g)

var _prados:=[]
var _brisa_rosa:MultiMeshInstance3D
var _lluvia:=[]
var _suelo_rosa:=[]
var _cayendo:=0
var _en_tierra:=0

const CopaViva:=preload("res://juego3d/mundo/copas_abiertas.gd")
const Sendero:=preload("res://juego3d/mundo/senda.gd")
const ORILLAS:=[Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i(1,1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(-1,-1)]
var _especies:={}

func _especie_local(c:Vector2i,especie:int,alto:int,mundo)->int:
	if _especies.has(c):return _especies[c]
	var semilla:=hash(c)
	var rosa:=especie==3 or (especie==0 and alto!=8 and posmod(semilla,97)<76)
	var tipo:=1 if rosa else 0
	# Solo orillas reales. Mantener despejada la ruta de la puerta oeste.
	var cerca:=Sendero.distancia(Vector2(c)+Vector2(0.5,0.5))<6.25
	if not cerca and posmod(semilla,5)<(3 if rosa else 4):
		for paso in [3,6,9]:
			for d in ORILLAS:
				var delta:Vector2i=paso*d
				if delta.length_squared()>81:continue
				var zona_agua:int=mundo.zona_en(c+delta)
				if zona_agua<0 or not mundo.zonas[zona_agua].id in ["bosque","pueblo"]:continue
				if mundo.clase_en(c+delta)==1:
					tipo=2
					break
			if tipo==2:break
	_especies[c]=tipo
	return tipo

# Se conserva la distribución aprobada del acceso oeste. Los demás
# sectores leen la especie del plano y los parches nativos de Astrava.
func _resolver(c:Vector2i,zona:String,especie:int,alto:int,nieve:bool,mundo)->int:
	if _especies.has(c):return _especies[c]
	if nieve or zona=="c_glaciar":return CopaViva.Tipo.PINO
	if zona in ["bosque","pueblo"]:return _especie_local(c,especie,alto,mundo)
	if especie==3:return CopaViva.Tipo.CEREZO
	if especie==2 or zona=="c_tormenta":return CopaViva.Tipo.PINO
	if especie==0 and alto!=8 and cerezal(zona,c.x,c.y):return CopaViva.Tipo.CEREZO
	var tipo:=CopaViva.Tipo.ROBLE
	if zona in ["pantano","p_cienaga","c_selva","puerto","p_puerto","p_prado","p_villa","fort","p_fort","c_paso_este","c_paso_oeste","c_ruinas"]:
		var probabilidad:=4 if zona in ["pantano","p_cienaga"] else 2
		if posmod(hash(c),5)<probabilidad:
			for paso in [3,6,9]:
				for d in ORILLAS:
					var delta:Vector2i=paso*d
					if delta.length_squared()>81:continue
					var q:=c+delta
					if mundo.zona_en(q)>=0 and mundo.clase_en(q)==1:
						tipo=CopaViva.Tipo.SAUCE
						break
				if tipo==CopaViva.Tipo.SAUCE:break
	_especies[c]=tipo
	return tipo

static func _paleta_region(zona:String,tipo:int,nieve:bool)->int:
	if zona in ["bosque","pueblo"] or tipo==CopaViva.Tipo.CEREZO:return 0
	if nieve or zona=="c_glaciar":return 1
	if zona=="c_sombra":return 2
	if zona in ["c_selva","pantano","p_cienaga"]:return 3
	if zona in ["p_prado","p_puerto","p_fort","p_villa","c_ruinas"]:return 4
	if zona in ["montana","p_picos","c_espinazo","c_tormenta"]:return 5
	if zona=="c_volcan":return 6
	return 0

func plantar_local(pos:Vector3,zona:String,_gatos:bool,alto:int,nieve:bool,especie:int,mundo)->void:
	# Vector2i truncaría -314.5 a -314. El índice del terreno usa el piso.
	var c:=Vector2i(floori(pos.x),floori(pos.z))
	var semilla:=hash(c)
	var tipo:=_resolver(c,zona,especie,alto,nieve,mundo)
	var giro:=float(posmod(semilla,359))*TAU/359.
	var forma:=posmod(semilla,3)
	var ancho:=0.84+0.17*float(posmod(semilla,23))/22.
	if zona in ["pueblo","bosque"]:
		if Sendero.distancia(Vector2(pos.x,pos.z))<5.1:ancho*=0.8
		if tipo==2 and Rect2i(176,514,122,40).has_point(c):
			forma=4
			ancho*=0.86
		if c==Vector2i(130,481):giro=PI*0.5
		if c==Vector2i(130,487):
			forma=3
			giro=0.
			ancho=0.81
	elif zona=="c_selva":
		ancho*=0.87
	elif Rect2i(2142,338,184,184).has_point(c):
		ancho*=0.86
		if tipo==CopaViva.Tipo.SAUCE:forma=4
	var paleta:=_paleta_region(zona,tipo,nieve)
	var copa:=CopaViva.new().instalar(self,pos,alto,tipo,giro,forma,ancho,paleta)
	copa.set_meta("bosque30",tipo)
	if tipo!=CopaViva.Tipo.CEREZO:return
	# Ocho flores reales del árbol actúan como puntos de caída.
	var origenes:PackedVector3Array=copa.mesh.get_meta("floraciones")
	var azar:=RandomNumberGenerator.new()
	azar.seed=semilla
	# Cinco pétalos por flor. Intercalar los turnos conserva el reparto
	# espacial, temporal y de resistencia al reducir calidad.
	var desfase:=azar.randf()
	var umbral:=azar.randf()
	for j in EMISORES:
		var q:Vector3=copa.transform*origenes[j%origenes.size()]
		var tam:=azar.randf_range(0.128,0.211)
		var forma_flor:=Transform3D(Basis.from_scale(Vector3(tam,tam,tam)),q)
		var tono:=Color("ff84ad").lerp(Color("fff1e8"),azar.randf())
		var fase:=fposmod(desfase+(float((j*13)%EMISORES)+azar.randf()*0.79)/EMISORES,1.)
		var resistencia:=fposmod(umbral+float(j)*0.618034,1.)
		_lluvia.append([forma_flor,tono,Color(pos.y,fase,q.y-pos.y,2.+resistencia)])

func detalle(pos:Vector3,lado:float,color:Color)->bool:
	if _mundo_flora!=null:
		if lado==1. and color==Color8(150,150,156):
			var p:=pos+Vector3(.5,0.,.5)
			var a:=float(posmod(hash(p),127))*TAU/127.
			agrupar_planta(18,apoyar(p),Basis(Vector3.UP,a).scaled_local(Vector3(.62,.85,.62)))
			return true
		# Las flores del norte del pantano usan una marca de 0,47 en el atlas.
		if is_equal_approx(lado,.47) and Rect2i(324,387,324,261).has_point(Vector2i(pos.x,pos.z)) and color in [Color8(250,190,170),Color8(255,220,200)]:
			var centro:=pos+Vector3(.235,0.,.235)
			var base:=Basis(Vector3.UP,float(posmod(hash(centro),357))*.0175).scaled_local(Vector3.ONE*.84)
			agrupar_planta(8 if color.r<1. else 5,apoyar(centro),base)
			return true
		if is_equal_approx(lado,.467) or (is_equal_approx(lado,.533) and color==Color8(80,158,66)):
			var id:=9 if lado>.5 else 5+Flora.MARCAS.find(color)
			if id>=5:
				var p:=pos+Vector3(lado*.5,0.,lado*.5)
				var numero:=hash(p)
				var alto:=.83+.38*float(posmod(numero,79))/78.
				var giro:=float(posmod(numero,573))*TAU/573.
				var escala:=.88+.24*float(posmod(numero,139))/138.
				agrupar_planta(id,apoyar(p),Basis(Vector3.UP,giro).scaled_local(Vector3(escala,alto,escala)))
				return true
		if is_equal_approx(lado,.4) and color in [Color8(70,150,70),Color8(110,140,80)]:
			# El atlas describe una guía con dos o tres marcas en la misma vertical.
			if not is_equal_approx(pos.y,roundf(pos.y)):return true
			var q:=Vector2i(floori(pos.x),floori(pos.z))
			var y:=roundi(pos.y)
			# La pradera pudo retirar la copa que sostenía la guía. Solo admitir
			# raíces actuales a la distancia y altura de la planta del atlas.
			if color==Color8(70,150,70):
				for d in [Vector2i(2,0),Vector2i(-2,0),Vector2i(0,2),Vector2i(0,-2),Vector2i(1,2),Vector2i(-1,2),Vector2i(1,-2),Vector2i(-1,-2),Vector2i(2,1),Vector2i(-2,1),Vector2i(2,-1),Vector2i(-2,-1)]:
					var arbol=_mundo_flora._arboles.get(q+d)
					if arbol==null or arbol.y!=y-4:continue
					var radial:=Vector3(-d.x,0.,-d.y)
					var eje:=radial.normalized()
					var forma:=17 if posmod(hash(q),4)==0 else 16
					agrupar_planta(forma,pos+Vector3(.2,.45,.2),Basis(radial,Vector3.UP,eje.cross(Vector3.UP)))
					break
			# Las parejas cortas de color oliva colgaban de las antiguas copas
			# sólidas, todas sustituidas en el exterior de esta versión.
			return true
	if color==Color8(64,140,64):
		var centro:=pos+Vector3(lado*.5,0.,lado*.5)
		if _mundo_flora!=null and preload("res://juego3d/mundo/humedal.gd").propia(_mundo_flora,centro):centro=apoyar(centro)
		var giro:=float(posmod(hash(centro),360))*TAU/360.
		if not _manchas.has(4):_manchas[4]=[]
		_manchas[4].append([Transform3D(Basis(Vector3.UP,giro),centro),Color.WHITE])
		return true
	return super.detalle(pos,lado,color)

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
				var i_vecino:int=mundo.zona_en(vecino)
				if i_vecino>=0:
					cerezo=_resolver(vecino,mundo.zonas[i_vecino].id,arbol.get("especie",0),arbol.alto,arbol.get("nieve",false),mundo)==CopaViva.Tipo.CEREZO
				break
		var claro := false
		for centro in Distribucion.CLAROS:
			if c.distance_to(centro)<33:
				claro = true
		if rng.randf()>(0.12 if claro else (0.64 if cerca else 0.45)):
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
		var variante:=0 if claro or rng.randf()<0.53 else rng.randi_range(1,3)
		if cerezo:variante=2
		var escala:=rng.randf_range(0.92,1.79) if not claro else 0.72
		var tono:=Color.WHITE
		if _mundo_flora!=null:tono=_mundo_flora._transicion.vegetacion(pos)
		if not _manchas.has(variante):_manchas[variante]=[]
		var base:=Basis(Vector3.UP,rng.randi_range(0,3)*PI/2.).scaled_local(Vector3(0.91,escala,0.91))
		_manchas[variante].append([Transform3D(base,pos),tono])

func _hojarasca(rng: RandomNumberGenerator, cerezo: bool) -> void:
	var colores := ["f4a2b8","f8c1cf","e2789f"] if cerezo else ["c28344","ad6437","e6af58"]
	for i in 6:
		var x:=rng.randf_range(-0.86,0.86)
		var z:=rng.randf_range(-0.86,0.86)
		if _mundo_flora!=null and preload("res://juego3d/mundo/humedal.gd").propia(_mundo_flora,_origen.origin):
			var hoja:=_origen*Transform3D(Basis(Vector3.UP,i*2.4),Vector3(x,0.,z))
			restos.append([hoja,2,Color(colores[i%3])])
			continue
		if cerezo:
			var base:=Basis(Vector3.UP,i*2.4).scaled_local(Vector3(0.157,0.077,0.164))
			var pos:=_origen*Transform3D(base,Vector3(x,0.033,z))
			_suelo_rosa.append([pos,Color(colores[i%3]),Color(0.,0.,0.,0.)])
		else:b(x,0,z,0.22,0.032,0.13,colores[i%3],i*2.4)

func _hongos() -> void:
	if _mundo_flora!=null and preload("res://juego3d/mundo/humedal.gd").propia(_mundo_flora,_origen.origin):
		restos.append([_origen,0])
		return
	for i in 3:
		var k := 1.0-i*0.21
		var x := i*0.38
		var z := (i%2)*0.36
		b(x,0,z,0.16*k,0.33*k,0.16*k,"f1dbad")
		b(x,0.26*k,z,0.47*k,0.15*k,0.44*k,"ca4940")
		b(x,0.41*k,z,0.33*k,0.09*k,0.32*k,"eb704b")
		b(x+0.07*k,0.5*k,z,0.1*k,0.025,0.1*k,"ffedcc")

func _tronco() -> void:
	if _mundo_flora!=null and preload("res://juego3d/mundo/humedal.gd").propia(_mundo_flora,_origen.origin):
		restos.append([_origen,1])
		return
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
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(_material_viento)
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = true
	m.use_custom_data = true
	var flores:=nombre=="PetalosMiraluna"
	if flores:
		if _material_flor==null:
			_material_flor=ShaderMaterial.new()
			_material_flor.shader=preload("res://juego3d/mundo/flor_viento.gdshader")
			preload("res://juego3d/mundo/viento_miraluna.gd").registrar(_material_flor,true)
		m.mesh=preload("res://juego3d/mundo/bordes_miraluna.gd").malla("petalo")
	else:
		m.mesh = BoxMesh.new()
	m.instance_count = piezas.size()
	for i in piezas.size():
		m.set_instance_transform(i,piezas[i][0])
		m.set_instance_color(i,piezas[i][1])
		m.set_instance_custom_data(i,piezas[i][2])
	var lote := MultiMeshInstance3D.new()
	lote.name = nombre
	lote.multimesh = m
	lote.material_override = _material_flor if flores else _material_viento
	add_child(lote)
	piezas.clear()
	return lote

func terminar(padre: Node3D) -> void:
	_apoyo=null
	_mundo_flora=null
	_suelo_muestreado.clear()
	if get_child_count()==0 and _manchas.is_empty() and _suelo_rosa.is_empty() and _lluvia.is_empty():
		super.terminar(padre)
		return
	_cayendo=_lluvia.size()
	_en_tierra=_suelo_rosa.size()
	if _cayendo+_en_tierra>0:
		# Agrupar por turno de emisión conserva flores en todos los cerezos
		# al bajar la calidad y no altera el lote de hierba del mismo sector.
		for i in EMISORES:
			for j in range(i,_cayendo,EMISORES):_suelo_rosa.append(_lluvia[j])
		_lluvia.clear()
		_brisa_rosa=_lote_vivo(_suelo_rosa,"PetalosMiraluna")
		_brisa_rosa.extra_cull_margin=16.
		_brisa_rosa.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		poner_calidad(_nivel)
	if not _manchas.is_empty():
		_prados=preload("res://juego3d/mundo/pradera.gd").poblar(self,_manchas)
		_manchas.clear()
		poner_calidad(_nivel)
	_agrupar()
	padre.add_child(self)

func poner_calidad(n: int) -> void:
	_nivel = clampi(n,0,3)
	if _brisa_rosa!=null:
		_brisa_rosa.visibility_range_end=[43.,37.,28.,21.][_nivel]
		_brisa_rosa.multimesh.visible_instance_count=_en_tierra+(_cayendo>>maxi(0,_nivel-1))
	for prado in _prados:
		prado.visibility_range_end=[53.,44.,33.,23.][_nivel]
