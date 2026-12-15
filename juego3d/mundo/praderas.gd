extends RefCounted
## Modifica la copia local antes de construir columnas, mallas y colisiones.
## Los mismos datos sirven para un trozo aislado y para la precarga en hilo.
const RUTA := "res://juego/datos/praderas.json"

static func aplicar(d: Dictionary, plano: Dictionary) -> Dictionary:
	var cubos := []
	var losas := []
	for campo in ["cubos","losas"]:
		var origen: Array = d[campo]
		if origen.is_empty():
			continue
		var paso := 8 if campo=="cubos" else 9
		var destino := cubos if paso==8 else losas
		var marcas := Marshalls.base64_to_raw(plano[campo]).decompress(origen.size()/paso,FileAccess.COMPRESSION_DEFLATE)
		if marcas.size()*paso!=origen.size():
			push_error("Plano de praderas inválido en "+str(d.id))
			return {}
		# 0 conserva el bloque, 1 lo retira, 2+h reconstruye la columna.
		var inicio := 0
		for i in marcas.size():
			var marca := int(marcas[i])
			if marca==0:
				continue
			var j := i*paso
			if j>inicio:
				destino.append_array(origen.slice(inicio,j))
			inicio = j+paso
			if marca>1:
				var h := marca-2
				var x := int(origen[j])
				var z := int(origen[j+2])
				var tapa := int(origen[inicio-1])
				var base := h-h%3
				for y in range(0,base,3):
					cubos.append_array([x,y,z,3,112,87,69,tapa if y+3==h else 0])
				if h>base:
					losas.append_array([x,base,z,3,h-base,112,87,69,tapa])
		destino.append_array(origen.slice(inicio))
	var arboles := {}
	var plantas: Array = plano.plantas
	for i in range(0,plantas.size(),5):
		var x := int(plantas[i])
		var z := int(plantas[i+1])
		var y := int(plantas[i+2])
		var especie := int(plantas[i+3])
		var alto := int(plantas[i+4])
		arboles[Vector2i(x,z)] = {"y":y,"especie":especie,"alto":alto,"copa":alto,"nieve":false}
		# Solo el tronco bloquea el paso. La copa no detiene al jugador ni la cámara.
		for nivel in range(y,y+ceili(alto*0.54)):
			cubos.append_array([x,nivel,z,1,87,49,57,0])
	d.cubos = cubos
	d.losas = losas
	return arboles
