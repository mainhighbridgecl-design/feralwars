extends RefCounted
## El agua conserva su volumen físico. Las tapas comparten muestras de altura,
## normales, corriente y distancia a la ribera en los límites de cada trozo.
const ZONA := Rect2i(135, 438, 9, 57)
const N := 12
const PASO := 3.0 / N
const MARCA := 25.0
const Perfil:=preload("res://juego3d/mundo/perfil_canal.gd")
var niveles := {}
var rejilla := {}
var filas := {}
var ladera
var activo := true

# Centros, radio y altura de los cantos que quiebran la corriente.
const CANTOS:=[
	Vector4(136.02,474.08,0.815,1.80), Vector4(136.93,474.61,0.413,0.72),
	Vector4(138.15,471.31,0.65,1.39), Vector4(138.7,471.03,0.351,0.68),
	Vector4(138.6,466.05,0.54,1.26), Vector4(138.05,465.44,0.83,1.84),
	Vector4(139.31,462.24,0.67,1.63), Vector4(141.19,458.4,0.71,1.57),
	Vector4(140.36,457.54,0.51,1.62), Vector4(137.84,452.57,0.59,1.55),
	Vector4(138.40,452.16,0.45,0.91), Vector4(136.21,449.83,0.87,1.77)
]

func _init(mundo,loma) -> void:
	ladera=loma
	# En mapas personalizados se conserva el agua normal si falta una losa.
	for z in range(438,495,3):
		for x in range(135,144,3):
			var p := Vector2i(x,z)
			var losa = mundo._losa_en.get(p)
			if losa == null or int(losa[2]) != 1:
				activo = false
				return
			niveles[p] = float(losa[0]+losa[1])

func nivel(x:int,z:int) -> float:
	return niveles[Vector2i(clampi(x,135,141),clampi(z,438,492))]

func altura(p:Vector2) -> float:
	# La línea del vertedero se estrecha junto a la tierra y serpentea
	# hacia el centro. Solo se deforman las uniones entre láminas de agua.
	var u := p.x-135.0
	var v := p.y-450.0
	var q := p + Vector2(
		0.38*sin(v*0.88)+0.19*sin(v*1.98+u*1.36),
		0.31*sin(u*1.8+0.37*v)+0.13*cos(u*4.16+0.73*v))
	var x := floori((q.x-1.5)/3.0)*3
	var z := floori((q.y-1.5)/3.0)*3
	var fx := smoothstep(2.12,3.80,q.x-x)
	var fz := smoothstep(2.12,3.80,q.y-z)
	var a := lerpf(nivel(x,z),nivel(x+3,z),fx)
	var b := lerpf(nivel(x,z+3),nivel(x+3,z+3),fx)
	var h := lerpf(a,b,fz)
	# La orilla ya tiene un perfil compartido con los cantos mojados.
	if u<1.58:
		if not filas.has(p.y):filas[p.y]=ladera.perfil_orilla(p.y)
		h=lerpf(filas[p.y].y,h,smoothstep(0.45,1.58,u))
	return h

func muestra(k:Vector2i) -> Array:
	if rejilla.has(k):return rejilla[k]
	var q := Vector2(k)*PASO
	var h := altura(q)
	var dx := Vector2(0.12,0)
	var dz := Vector2(0,0.12)
	var n := Vector3(altura(q-dx)-altura(q+dx),0.24,altura(q-dz)-altura(q+dz)).normalized()
	if not filas.has(q.y):filas[q.y]=ladera.perfil_orilla(q.y)
	var orilla:float=q.x-135.0-filas[q.y].z*0.93
	orilla=minf(orilla,Perfil.distancia(q))
	var rapidez := smoothstep(0.08,0.62,Vector2(n.x,n.z).length())
	var rompe:=0.0
	for roca in CANTOS:
		if absf(roca.y-q.y)>1.72:continue
		var dist:float=q.distance_to(Vector2(roca.x,roca.y))
		rompe=maxf(rompe,1.0-smoothstep(roca.z*0.71,roca.z+0.58,dist))
	var dato := [Vector3(q.x,h,q.y), n, Vector2(orilla,rapidez),rompe]
	rejilla[k]=dato
	return dato

func tapa(st:SurfaceTool,x:int,z:int,c:Color) -> void:
	var origen := Vector2i(x,z)*4
	# Lejos de las caídas no hace falta la densidad de la zona turbulenta.
	# En todos los límites horizontales se usa el mismo número de muestras.
	var paso_z := 1 if z>=447 and z<=474 else 4
	for j in range(0,N,paso_z):
		for i in N:
			var k := origen+Vector2i(i,j)
			var a := muestra(k)
			var b := muestra(k+Vector2i.RIGHT)
			var d := muestra(k+Vector2i(0,paso_z))
			var e := muestra(k+Vector2i(1,paso_z))
			for m in [a,b,e,a,e,d]:
				st.set_normal(m[1])
				st.set_color(c)
				st.set_uv(m[2])
				st.set_uv2(Vector2(MARCA,m[3]))
				st.add_vertex(m[0])
