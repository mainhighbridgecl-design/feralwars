extends RefCounted
## Misma posición que la ficha de aventura, el mapa y el servidor. Frente al sur (+Z).
const SUELOS := {
	"piramide":0xd5af54, "cripta":0x918d87, "cueva":0xb3cedc,
	"torre_rayo":0x777c95, "nido":0x628454, "abismo":0x514369, "volcan":0x4c3938
}
const ALCANCE := 9.0
# Eje de la garganta de Carbón: hacia la subida del noreste.
const GIRO_VOLCAN := 1.965

static func centro(p: Dictionary) -> Vector3:
	return Vector3(p.x + 0.5, p.y, p.z + 0.5)

static func puede_entrar(p: Dictionary, posicion: Vector3) -> bool:
	var local := posicion - centro(p)
	if p.get("estilo","")=="volcan":
		local = local.rotated(Vector3.UP,-GIRO_VOLCAN)
	elif p.get("estilo","")=="cueva":
		# El frente de la bóveda queda en Z=168.026, 10.5 m delante del centro.
		return absf(local.y)<=1.8 and absf(local.x)<=2.5 and local.z>=9.5 and local.z<=12.5
	return (absf(local.y) <= 1.8 and local.z >= -0.1 and absf(local.x) <= 3.7
			and Vector2(local.x,local.z).length_squared() <= ALCANCE * ALCANCE)

## Retirar los volúmenes anteriores antes de generar la geometría y las
## colisiones. Sólo reponer columnas que pertenecen a esta parte del mapa.
## La cripta se extiende sobre dos partes que se cargan independientemente.
static func despejar(d: Dictionary, p: Dictionary, arboles: Dictionary) -> void:
	var origen := Vector2i(int(p.x)-1,int(p.z)-1)
	var columnas := {}
	for campo in ["cubos", "losas"]:
		var paso := 8 if campo == "cubos" else 9
		var antes: Array = d[campo]
		var salida := []
		var inicio := 0
		for i in range(0,antes.size(),paso):
			var dx := float(antes[i])-origen.x
			if dx < -12 or dx >= 15:
				continue
			var dz := float(antes[i+2])-origen.y
			# El mosaico violeta de la pirámide está fuera de la base.
			var mosaico: bool = p.estilo=="piramide" and dx>=0 and dx<3 and dz>=15 and dz<18 and (int(antes[i+paso-1])&3)==3
			if (dz < -12 or dz >= 15) and not mosaico:
				continue
			if antes[i+3] == 3 and antes[i+1] == 0:
				columnas[Vector2i(int(antes[i]),int(antes[i+2]))] = true
			if i > inicio:
				salida.append_array(antes.slice(inicio,i))
			inicio = i+paso
		salida.append_array(antes.slice(inicio))
		d[campo] = salida
	var altura := int(p.y)
	var color: int = SUELOS[p.estilo]
	for celda in columnas:
		arboles.erase(celda+Vector2i.ONE)
		for y in range(0,altura,3):
			var tapa := color << 2 if y+3 == altura else 0
			d.cubos.append_array([celda.x,y,celda.y,3,color>>16,(color>>8)&255,color&255,tapa])
	var conservar := []
	for l in d.luces:
		var x := absf(float(l[0])-p.x-0.5)
		var z: float = float(l[2])-p.z-0.5
		if (x <= 13.5 and absf(z) <= 13.5) or (p.estilo=="piramide" and x<1 and absf(z-15.5)<0.1):
			continue
		conservar.append(l)
	d.luces = conservar
	# La fachada nueva ya tiene un cuerpo. El viejo obstáculo de 1 × 3 taparía la puerta.
	var objetos := []
	for obj in d.objetos:
		if obj.tipo != "mazmorra" or obj.x != p.x or obj.z != p.z:
			objetos.append(obj)
	d.objetos = objetos
