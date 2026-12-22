extends RefCounted
## Distribución estable en coordenadas del mundo, independiente del orden de carga.
## La zona de cada grupo mide 12 x 12. Solo se ocupa parte de ellas.
enum { RIO, MUSGO, LAJAS, BASALTO, CUARZO, LUNAR, MATA, BAYAS, AZALEA, RETAMA, HELECHO, OTONO }
const PRADO := [MATA,MATA,RIO,RETAMA,BAYAS]
const HUMEDAL := [RIO,HELECHO,MUSGO,HELECHO,MATA]
const BIOMAS := {
	"montana":[BASALTO,RIO,CUARZO,MUSGO,MATA],
	"p_picos":[BASALTO,BASALTO,CUARZO,RIO,OTONO],
	"pantano":HUMEDAL, "p_cienaga":HUMEDAL, "c_selva":HUMEDAL,
	"puerto":[RIO,RIO,MATA,RETAMA], "p_puerto":[RIO,LAJAS,RIO,RETAMA],
	"c_glaciar":[BASALTO,CUARZO,RIO,RIO],
	"c_sombra":[HELECHO,MUSGO,BASALTO,LUNAR,HELECHO,MUSGO],
	"c_tormenta":[BASALTO,CUARZO,RIO,HELECHO],
	"c_ruinas":[MUSGO,MATA,OTONO,LUNAR,MUSGO,RIO],
	"c_volcan":[BASALTO,BASALTO,LAJAS,CUARZO],
	"c_desierto":[LAJAS,LAJAS,RIO,RETAMA],
	# Astrava con relieve: el cráter de la Amatista y las tierras nuevas del norte y del sur
	"c_crater":[HELECHO,MUSGO,BASALTO,LUNAR,MUSGO],
	"c_espinazo":[BASALTO,CUARZO,RIO,MUSGO,MATA],
	"c_canon":[LAJAS,LAJAS,RIO,RETAMA],
	"c_islas":[MATA,MATA,RIO,BAYAS,AZALEA]
}
const CLAROS := [Vector2i(253,478),Vector2i(2224,484)]
var reservas := {}

func reservar(p: Dictionary, radio: int) -> void:
	var centro := Vector2i(floori(p.x/3.0),floori(p.z/3.0))
	for x in range(-radio,radio+1):
		for z in range(-radio,radio+1):
			reservas[centro+Vector2i(x,z)] = true

func configurar(indice: Dictionary, aventura: Dictionary) -> void:
	for p in indice.aparicion.values():
		reservar(p,7)
	for p in indice.monstruos:
		reservar(p,1)
	for p in aventura.puertas+aventura.puestos:
		reservar(p,2)
	reservar({"x":486,"z":517},10)
	# Las ciudades grandes: nada de matas sobre calles, plazas ni jardines.
	for celda in preload("res://juego3d/mundo/ciudad_grande.gd").reservas(indice):
		reservas[celda] = true
	# Los castillos reales: nada de matas en el podio ni alrededor.
	for celda in preload("res://juego3d/mundo/castillo_real.gd").reservas():
		reservas[celda] = true

# Una baldosa completa de 3 x 3 bajo cada grupo. Se excluyen las capas
# enterradas, los caminos de tierra, el agua, la lava y los objetos existentes.
static func terreno(cubos: Array, losas: Array, pasto := {}, pisos := {}) -> Dictionary:
	var tapas := {}
	var ocupadas := {}
	for lista in [cubos,losas]:
		for c in lista:
			var celda := Vector2i(floori(c[0]/3.0),floori(c[2]/3.0))
			if c[3]!=3:
				if c[3]>=0.7:
					ocupadas[celda] = true
				continue
			var y := int(c[1])+(3 if c.size()==8 else int(c[4]))
			if y<=absi(int(tapas.get(celda,0))):
				continue
			tapas[celda] = y
			var flags := int(c[-1])
			if (flags&3)==0:
				pisos[celda] = y
			else:
				pisos.erase(celda)
			var color := flags>>2
			var r := (color>>16)&255
			var g := (color>>8)&255
			var b := color&255
			if (flags&3)==0 and g>r*1.04 and g>b*1.08:
				pasto[celda] = y
			else:
				pasto.erase(celda)
			if (flags&3)!=0 or color==0 or (r>g*1.1 and g>b*1.14 and g<184):
				tapas[celda] = -y
	for celda in ocupadas:
		tapas.erase(celda)
		pasto.erase(celda)
	return tapas

func grupos(rect: Rect2i, cubos: Array, losas: Array, mundo, pasto := {}, pisos := {}) -> Array:
	var salida := []
	var tapas := terreno(cubos,losas,pasto,pisos)
	var rng := RandomNumberGenerator.new()
	for x in range(rect.position.x,rect.end.x,12):
		for z in range(rect.position.y,rect.end.y,12):
			rng.seed = hash(Vector3i(x,719,z))
			var celda := Vector2i(x/3+rng.randi_range(1,2),z/3+rng.randi_range(1,2))
			var y := int(tapas.get(celda,0))
			if y<=0 or reservas.has(celda):
				continue
			var centro := celda*3+Vector2i.ONE
			var indice: int = mundo.zona_en(centro)
			if indice<0 or mundo.zonas[indice].bando=="arena" or mundo._bloqueadas.has(centro):
				continue
			var zona: String = mundo.zonas[indice].id
			var claro := false
			var distancia := 10000.0
			for punto in CLAROS:
				distancia = minf(distancia,centro.distance_to(punto))
			if distancia<7.0:
				continue
			claro = distancia<33.0
			var tipo := 0
			var cerca := 100
			for dx in range(-6,7,3):
				for dz in range(-6,7,3):
					var vecino := centro+Vector2i(dx,dz)
					var d := dx*dx+dz*dz
					if d<cerca and mundo._arboles.has(vecino):
						cerca = d
						tipo = mundo._arboles[vecino].get("especie",1)
			if cerca<10 or rng.randf()>(0.48 if claro else 0.71):
				continue
			var opciones: Array = BIOMAS.get(zona,PRADO)
			if tipo==3:
				opciones = [AZALEA,AZALEA,MATA,MUSGO]
			elif tipo>0 and not BIOMAS.has(zona):
				opciones = [BAYAS,MATA,MUSGO,OTONO]
			elif zona=="bosque":
				opciones = [MATA,RIO,AZALEA,MATA,BAYAS,MUSGO]
			var id: int = opciones[rng.randi_range(0,opciones.size()-1)]
			var giro := rng.randf_range(-PI,PI)
			var pos := Vector3(centro.x+0.5,y,centro.y+0.5)
			var pareja := id not in [CUARZO,LUNAR] and rng.randf()<0.44
			var escala := rng.randf_range(0.66,1.07)
			if claro:
				escala *= 0.78
			if pareja:
				var paso := Vector3.RIGHT.rotated(Vector3.UP,giro)
				var otro := RIO if id>=MATA else MATA
				if zona in ["c_volcan","c_glaciar","c_desierto","c_canon"]:
					otro = RIO
				salida.append([otro,pos+paso*0.89,0.46,giro+1.2,false])
				pos -= paso*0.45
				escala = minf(escala,0.77)
			var solida := not claro and id in [MUSGO,LAJAS,BASALTO,CUARZO,LUNAR] and escala>=0.91
			salida.append([id,pos,escala,giro,solida])
	return salida

static func colocar(lote, padre: Node3D, grupos_locales: Array) -> void:
	for item in grupos_locales:
		lote.modelo(item[0],item[1],item[2],item[3])
		if not item[4]:
			continue
		var cuerpo := StaticBody3D.new()
		var forma := CollisionShape3D.new()
		var caja := BoxShape3D.new()
		var tam: Vector3 = {MUSGO:Vector3(1.45,1.16,1.08),LAJAS:Vector3(1.6,0.94,1.26),
			BASALTO:Vector3(1.4,1.17,0.92),CUARZO:Vector3(1.29,0.85,1.05),LUNAR:Vector3(1.08,1.44,0.74)}[item[0]]
		caja.size = tam*item[2]
		forma.shape = caja
		forma.position.y = caja.size.y/2.0
		cuerpo.position = item[1]
		cuerpo.rotation.y = item[3]
		cuerpo.add_child(forma)
		padre.add_child(cuerpo)
