extends RefCounted
## Contorno de la cara mojada, en las coordenadas del plano original.
## El generador de piedras y el de espuma usan la misma referencia.
const MURO:=143.58
const TORRES:=[Vector3(145.6,425.6,5.0),Vector3(145.6,459,3.8),Vector3(145.6,490.9,3.4),Vector3(145.6,508.1,3.4)]
const TALUD:=0.43
const PUENTE:=494.74

static func distancia(p:Vector2)->float:
	var d:=minf(MURO-p.x,PUENTE-p.y)
	for torre in TORRES:
		if absf(torre.y-p.y)>torre.z+4.0:continue
		d=minf(d,p.distance_to(Vector2(torre.x,torre.y))-torre.z-TALUD)
	return d
