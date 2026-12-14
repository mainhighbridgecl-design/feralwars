extends RefCounted
## Fachadas fuera del área transitable. Los siete motivos usan dos lotes de cubos.
const TEMAS := {
	"rata_desierto":["503340","cc8140","ffd466","32fff0",["100000001","110000011","111111111","111111111","100111001","110010011","111111111","011101110","001111100"]],
	"cabra_hielo":["193451","559bc4","b5ebff","82faff",["001010100","000111000","101010101","010010010","111111111","010010010","101010101","000111000","001010100"]],
	"rata_ruinas":["252134","806e66","d5af72","ffbd56",["000010000","100111001","110010011","111010111","111111111","011111110","000000000","011111110","000000000"]],
	"sapo_venenoso":["112d32","307766","acbf64","55ffab",["010000010","011000110","001111100","111111111","100111001","010111010","001111100","001010100","000111000"]],
	"cuervo_sombras":["1c1435","60398e","b67dde","ff7ddd",["000010000","000101000","011000110","100010001","100111001","100010001","011000110","000101000","000010000"]],
	"gaviota_tormenta":["182340","475b9e","8ca7fc","fff574",["000011110","000111100","001111000","011110000","111111111","000011110","000111100","000111000","001100000"]],
	"salamandra_ignea":["281c2a","713543","e65e30","ff941e",["000010000","000011000","000111010","010111110","011101111","111000111","110010011","011010110","001111100"]]
}
# Dos vectores contiguos por lote en vez de un Array nuevo por bloque.
class Lote:
	var formas: Array[Transform3D] = []
	var colores := PackedColorArray()

var piedra := Lote.new()
var luz := Lote.new()
var giro := Basis.IDENTITY

func pieza(x: float,y: float,z: float,w: float,h: float,d: float,c: Color,brilla := false,angulo := 0.0) -> void:
	var forma := Basis.from_scale(Vector3(w,h,d)) if angulo==0.0 else Basis(Vector3.BACK,angulo).scaled_local(Vector3(w,h,d))
	var lista := luz if brilla else piedra
	lista.formas.append(Transform3D(giro*forma,giro*Vector3(x,y,z)))
	lista.colores.append(c)

func decorar(sala: Node3D, puerta: Dictionary, nivel: int) -> void:
	var clave: String = puerta.get("salas",["cabra_hielo"])[0]
	var tema: Array = TEMAS.get(clave,TEMAS["cabra_hielo"])
	var fondo := Color(tema[0])
	var medio := Color(tema[1])
	var oro := Color(tema[2])
	var fuego := Color(tema[3])
	pieza(0,-0.52,0,25,1,25,fondo.darkened(0.55))
	# Las 529 baldosas comparten tamaño y solo diez tonos distintos.
	var base := Basis.from_scale(Vector3(0.976,0.12,0.976))
	var tonos := PackedColorArray()
	for i in 5:
		var tono := fondo.lerp(medio,0.22+0.045*i)
		tonos.append(tono)
		tonos.append(tono.lerp(oro,0.24))
	for x in range(-11,12):
		for z in range(-11,12):
			var r := Vector2(x,z).length()
			var indice := 2*posmod(x*13+z*7+x*z,5)
			if absf(r-(4+nivel))<0.45 or r<2.4:
				indice += 1
			piedra.formas.append(Transform3D(base,Vector3(x,-0.06,z)))
			piedra.colores.append(tonos[indice])
	for i in 64:
		giro = Basis(Vector3.UP,i*TAU/64)
		pieza(0,0.009,-4-nivel,0.28 if i%4 else 0.10,0.008,0.045 if i%4 else 0.38,oro,i%4==0)
	for lado in 4:
		giro = Basis(Vector3.UP,lado*PI/2)
		for x in range(-11,12):
			var a := absi(x)
			if a<4:
				continue
			var alto := 4.0+posmod(x*x+lado,3)*0.5
			if clave=="rata_desierto":
				alto = 9.5-0.65*a
			elif clave=="salamandra_ignea":
				alto = 3.0+posmod(x*17+lado,7)
			elif clave=="cuervo_sombras":
				alto = 3.5+absf(sin(x*0.48))*4
			pieza(x,alto/2,-12.75,1,alto,1.5,fondo.lerp(medio,0.08*posmod(x,4)))
			pieza(x,alto,-12.75,1,0.18,1.6,oro)
			if clave=="cabra_hielo" or clave=="sapo_venenoso":
				var h := 2.0+posmod(x*7+lado,5)
				var y := alto if clave=="cabra_hielo" else 1.8
				pieza(x,y+h*0.38,-13,0.77,h,0.87,medio.lerp(oro,0.35),false,x*0.032)
				pieza(x,y+h*0.8,-13,0.53,1.75,0.75,oro,false,PI/4)
				if clave=="sapo_venenoso":
					for k in 3:
						pieza(x,y+h-0.6*k,-13.6,1.5+k,0.8,2.5,medio.darkened(k*0.16))
			if a%4==0:
				var altura := 5.0+nivel if clave!="gaviota_tormenta" else 10.0
				pieza(x,altura/2,-12.12,1.18,altura,0.8,medio)
				for y in [0.5,1.0,altura-0.5,altura]:
					pieza(x,y,-12.12,1.42,0.22,1.12,oro)
				pieza(x,altura*0.51,-11.68,0.10,altura-3,0.08,fuego,true)
				pieza(x,altura+0.68,-12,0.7,0.7,0.7,fuego,true,PI/4)
			elif clave=="salamandra_ignea":
				var caida := 0.75+posmod(x,3)*0.65
				pieza(x,caida/2,-11.93,0.96,caida,0.11,oro,true)
				pieza(x,caida/4,-11.84,0.97,caida/2,0.08,fuego,true)
				for k in 3:
					pieza(x+0.31*(k-1),caida+0.18*k,-11.9,0.23,0.6*k+0.1,0.12,oro,true)
			elif clave=="gaviota_tormenta":
				for k in 5:
					pieza(x+0.15*(k%2),k+0.5,-11.94,0.12,1.06,0.1,fuego,true,0.16 if k%2 else -0.16)
			elif clave=="rata_ruinas":
				pieza(x,2,-11.89,0.7,3.7,0.2,fondo.darkened(0.6))
				pieza(x,2,-11.74,0.09,2.5,0.1,oro)
		pieza(12.5,4,-12.5,2,8,2,medio)
		pieza(12.5,8,-12.5,2,0.32,2,oro)
		# Relieve central y marcas de progresión.
		for i in 4:
			pieza(0,3.1+i*0.45,-12.38-i*0.04,7.0-i*1.15,6.2+i*0.90,1.1,fondo.lerp(medio,0.19*i))
			pieza(0,6.22+i*0.90,-12.35-i*0.04,7.2-i*1.15,0.20,1.32,oro)
		pieza(0,3.6,-11.79,5.6,5.8,0.18,fondo.darkened(0.5))
		for s in [-1,1]:
			pieza(3*s,3.25,-11.71,0.25,6.5,0.3,oro)
			for y in [1.0,3.25,5.5]:
				pieza(3*s,y,-11.60,0.42,0.42,0.1,fuego,true,PI/4)
		for y in 9:
			for x in 9:
				if tema[4][y][x]=="1":
					pieza((x-4)*0.49,3.85+(4-y)*0.49,-11.64,0.46,0.46,0.21,fuego,true)
		for i in 3:
			pieza(i-1,1,-11.62,0.42,0.42,0.16,oro,i<nivel,PI/4)
		for i in 10:
			pieza(i-4.5,0.008,-10.6,0.95,0.016,0.10,fuego,true)
	_lote(sala,piedra,false)
	_lote(sala,luz,true)
	# Polvo de luz junto al borde. Un solo lote sin partículas físicas.
	var motas := MultiMeshInstance3D.new()
	var shader := ShaderMaterial.new()
	shader.shader = preload("res://juego3d/astra/brasas.gdshader")
	shader.set_shader_parameter("tinte",fuego)
	shader.set_shader_parameter("sentido",-1.0 if clave in ["cabra_hielo","sapo_venenoso"] else 1.0)
	var cubo := BoxMesh.new()
	cubo.size = Vector3.ONE*0.055
	cubo.material = shader
	var mm := MultiMesh.new()
	mm.mesh = cubo
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.instance_count = 144
	for i in mm.instance_count:
		var eje := Basis(Vector3.UP,(i%4)*PI/2)
		var pos := Vector3(posmod(i*13,37)*0.56-10,3.2,-10+sin(i*1.71))
		mm.set_instance_transform(i,Transform3D(eje,eje*pos))
	mm.custom_aabb = AABB(Vector3(-12,0,-12),Vector3(24,7,24))
	motas.multimesh = mm
	motas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sala.add_child(motas)

func _lote(sala: Node3D, lista: Lote, emite: bool) -> void:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	if emite:
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var caja := BoxMesh.new()
	caja.material = mat
	var mm := MultiMesh.new()
	mm.mesh = caja
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.instance_count = lista.formas.size()
	for i in lista.formas.size():
		mm.set_instance_transform(i,lista.formas[i])
		mm.set_instance_color(i,lista.colores[i])
	var nodo := MultiMeshInstance3D.new()
	nodo.multimesh = mm
	if emite:
		nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sala.add_child(nodo)
