extends RefCounted
## Una recta por par de orillas. Las claves identifican las losas del índice
## original, no la orientación del tablero. Tanto el fondo como la física
## utilizan las mismas estaciones para conservar la unión entre sectores.
const RUTAS:=[
	[Vector3(958.5,39.14,-1057.5),Vector3(1021.5,42.14,-1105.5),[
		Vector2i(960,-1062),Vector2i(963,-1065),Vector2i(966,-1065),Vector2i(969,-1068),Vector2i(972,-1071),
		Vector2i(975,-1074),Vector2i(978,-1074),Vector2i(981,-1077),Vector2i(984,-1080),Vector2i(987,-1083),
		Vector2i(990,-1083),Vector2i(993,-1086),Vector2i(996,-1089),Vector2i(999,-1089),Vector2i(1002,-1092),
		Vector2i(1005,-1095),Vector2i(1008,-1098),Vector2i(1011,-1098),Vector2i(1014,-1101),Vector2i(1017,-1104)]],
	[Vector3(1087.5,42.14,-1117.5),Vector3(1159.5,45.14,-1096.5),[
		Vector2i(1089,-1119),Vector2i(1092,-1116),Vector2i(1095,-1116),Vector2i(1098,-1116),Vector2i(1101,-1113),
		Vector2i(1104,-1113),Vector2i(1107,-1113),Vector2i(1110,-1113),Vector2i(1113,-1110),Vector2i(1116,-1110),
		Vector2i(1119,-1110),Vector2i(1122,-1110),Vector2i(1125,-1107),Vector2i(1128,-1107),Vector2i(1131,-1107),
		Vector2i(1134,-1107),Vector2i(1137,-1104),Vector2i(1140,-1104),Vector2i(1143,-1104),Vector2i(1146,-1101),
		Vector2i(1149,-1101),Vector2i(1152,-1101),Vector2i(1155,-1101)]],
	[Vector3(1108.5,48.14,-1267.5),Vector3(1189.5,51.14,-1258.5),[
		Vector2i(1110,-1269),Vector2i(1113,-1269),Vector2i(1116,-1269),Vector2i(1119,-1269),Vector2i(1122,-1266),
		Vector2i(1125,-1266),Vector2i(1128,-1266),Vector2i(1131,-1266),Vector2i(1134,-1266),Vector2i(1137,-1266),
		Vector2i(1140,-1266),Vector2i(1143,-1266),Vector2i(1146,-1263),Vector2i(1149,-1263),Vector2i(1152,-1263),
		Vector2i(1155,-1263),Vector2i(1158,-1263),Vector2i(1161,-1263),Vector2i(1164,-1263),Vector2i(1167,-1260),
		Vector2i(1170,-1260),Vector2i(1173,-1260),Vector2i(1176,-1260),Vector2i(1179,-1260),Vector2i(1182,-1260),
		Vector2i(1185,-1260)]],
	[Vector3(1216.5,45.14,-1009.5),Vector3(1246.5,17.14,-907.5),[
		Vector2i(1215,-1008),Vector2i(1215,-1005),Vector2i(1215,-1002),Vector2i(1215,-999),Vector2i(1215,-996),
		Vector2i(1215,-993),Vector2i(1215,-990),Vector2i(1218,-987),Vector2i(1218,-984),Vector2i(1218,-981),
		Vector2i(1221,-978),Vector2i(1221,-975),Vector2i(1221,-972),Vector2i(1224,-969),Vector2i(1227,-966),
		Vector2i(1227,-963),Vector2i(1230,-960),Vector2i(1230,-957),Vector2i(1233,-954),Vector2i(1233,-951),
		Vector2i(1236,-948),Vector2i(1236,-945),Vector2i(1239,-942),Vector2i(1239,-939),Vector2i(1242,-936),
		Vector2i(1242,-933),Vector2i(1242,-930),Vector2i(1245,-927),Vector2i(1245,-924),Vector2i(1245,-921),
		Vector2i(1245,-918),Vector2i(1245,-915),Vector2i(1245,-912)]],
	[Vector3(1225.5,51.14,-1216.5),Vector3(1228.5,45.14,-1147.5),[
		Vector2i(1224,-1215),Vector2i(1224,-1212),Vector2i(1227,-1209),Vector2i(1227,-1206),Vector2i(1227,-1203),
		Vector2i(1227,-1200),Vector2i(1227,-1197),Vector2i(1227,-1194),Vector2i(1227,-1191),Vector2i(1227,-1188),
		Vector2i(1227,-1185),Vector2i(1227,-1182),Vector2i(1227,-1179),Vector2i(1227,-1176),Vector2i(1227,-1173),
		Vector2i(1227,-1170),Vector2i(1227,-1167),Vector2i(1227,-1164),Vector2i(1227,-1161),Vector2i(1227,-1158),
		Vector2i(1227,-1155),Vector2i(1227,-1152)]],
	[Vector3(1261.5,51.14,-1258.5),Vector3(1348.5,51.14,-1267.5),[
		Vector2i(1263,-1260),Vector2i(1266,-1260),Vector2i(1269,-1260),Vector2i(1272,-1260),Vector2i(1275,-1260),
		Vector2i(1278,-1260),Vector2i(1281,-1260),Vector2i(1284,-1260),Vector2i(1287,-1263),Vector2i(1290,-1263),
		Vector2i(1293,-1263),Vector2i(1296,-1263),Vector2i(1299,-1263),Vector2i(1302,-1263),Vector2i(1305,-1263),
		Vector2i(1308,-1266),Vector2i(1311,-1266),Vector2i(1314,-1266),Vector2i(1317,-1266),Vector2i(1320,-1266),
		Vector2i(1323,-1266),Vector2i(1326,-1266),Vector2i(1329,-1266),Vector2i(1332,-1266),Vector2i(1335,-1269),
		Vector2i(1338,-1269),Vector2i(1341,-1269),Vector2i(1344,-1269)]],
	[Vector3(1294.5,45.14,-1096.5),Vector3(1378.5,48.14,-1126.5),[
		Vector2i(1296,-1101),Vector2i(1299,-1104),Vector2i(1302,-1104),Vector2i(1305,-1104),Vector2i(1308,-1107),
		Vector2i(1311,-1107),Vector2i(1314,-1107),Vector2i(1317,-1110),Vector2i(1320,-1110),Vector2i(1323,-1110),
		Vector2i(1326,-1113),Vector2i(1329,-1113),Vector2i(1332,-1113),Vector2i(1335,-1116),Vector2i(1338,-1116),
		Vector2i(1341,-1116),Vector2i(1344,-1119),Vector2i(1347,-1119),Vector2i(1350,-1119),Vector2i(1353,-1122),
		Vector2i(1356,-1122),Vector2i(1359,-1122),Vector2i(1362,-1125),Vector2i(1365,-1125),Vector2i(1368,-1125),
		Vector2i(1371,-1128),Vector2i(1374,-1128)]],
	[Vector3(1444.5,48.14,-1114.5),Vector3(1510.5,42.14,-1063.5),[
		Vector2i(1446,-1113),Vector2i(1449,-1110),Vector2i(1452,-1110),Vector2i(1452,-1107),Vector2i(1455,-1107),
		Vector2i(1458,-1104),Vector2i(1461,-1101),Vector2i(1464,-1101),Vector2i(1464,-1098),Vector2i(1467,-1098),
		Vector2i(1470,-1095),Vector2i(1473,-1092),Vector2i(1476,-1092),Vector2i(1476,-1089),Vector2i(1479,-1089),
		Vector2i(1482,-1086),Vector2i(1485,-1083),Vector2i(1488,-1083),Vector2i(1488,-1080),Vector2i(1491,-1080),
		Vector2i(1494,-1077),Vector2i(1497,-1074),Vector2i(1500,-1074),Vector2i(1500,-1071),Vector2i(1503,-1071),
		Vector2i(1506,-1068)]],
]
# Bases de los dieciocho pilares de amatista y nueva cota máxima bajo el tablero.
const PILARES:={
	Vector2i(1231,-956):Vector3i(1232,29,-956),
	Vector2i(1219,-986):Vector3i(1223,38,-987),
	Vector2i(1216,-1004):Vector3i(1218,42,-1004),
	Vector2i(1129,-1106):Vector3i(1129,42,-1106),
	Vector2i(1096,-1115):Vector3i(1096,41,-1115),
	Vector2i(1321,-1109):Vector3i(1322,45,-1107),
	Vector2i(1351,-1118):Vector3i(1351,46,-1117),
	Vector2i(1354,-1121):Vector3i(1355,46,-1119),
	Vector2i(1228,-1163):Vector3i(1227,45,-1163),
	Vector2i(1228,-1184):Vector3i(1226,47,-1184),
	Vector2i(1228,-1205):Vector3i(1226,48,-1205),
	Vector2i(1177,-1259):Vector3i(1177,49,-1260),
	Vector2i(1159,-1262):Vector3i(1159,49,-1262),
	Vector2i(1141,-1265):Vector3i(1141,48,-1264),
	Vector2i(1282,-1259):Vector3i(1282,50,-1261),
	Vector2i(1306,-1262):Vector3i(1306,50,-1264),
	Vector2i(1309,-1265):Vector3i(1309,50,-1264),
	Vector2i(1330,-1265):Vector3i(1330,50,-1266),
}
static func despejar(p:Vector2)->bool:
	for r in RUTAS:
		for i in 2:
			var a:=Vector2(r[i].x,r[i].z)
			var d:Vector2=p-a
			if d.length_squared()>22.:continue
			var dir:Vector2=(Vector2(r[1-i].x,r[1-i].z)-a).normalized()
			if absf(d.cross(dir))<3.22 and d.dot(dir)>-1.78:return true
	return false

const UP:=Vector3.UP
const ANCHO:=3.92
const BARANDA:=1.28
const BORDE:=1.81
const HIERRO:=Color("383450")
const ORO:=Color("eca954")
const JADE:=Color("197479")
const NOGAL:=Color("6c3830")
static var indice:={}
static var material:ShaderMaterial
var malla:=SurfaceTool.new()
var tramo:Vector3
var eje:Vector3
var lado:Vector3
var dados:=RandomNumberGenerator.new()
var cantidad:=0
var estribos:=0
var cuerpos:Array[CollisionShape3D]=[]

func _init()->void:
	malla.begin(Mesh.PRIMITIVE_TRIANGLES)

static func reconoce(c:Vector2i)->bool:
	if indice.is_empty():
		for r in RUTAS:
			for i in r[2].size():indice[r[2][i]]=[r,i]

	return indice.has(c)

static func punto(r:Array,i:int)->Vector3:
	var a:Vector3=r[0]
	var b:Vector3=r[1]
	var n:int=r[2].size()
	var p:=a.lerp(b,float(i)/n)
	# Un umbral horizontal a cada lado, incluso en la bajada de 28 m.
	p.y=lerpf(a.y,b.y,clampf(float(i-1)/(n-2),0.,1.))
	return p

func caja(x:float,y:float,z:float,a:float,h:float,b:float,tinte:Color)->void:
	var p:=tramo+eje*x+lado*z+UP*y
	prisma(p,eje*a,UP*h,lado*b,tinte)

func prisma(p:Vector3,a:Vector3,b:Vector3,c:Vector3,tinte:Color)->void:
	var dimensiones:=[a*.5,b*.5,c*.5]
	for j in 3:
		var r:Vector3=dimensiones[(j+1)%3]
		var s:Vector3=dimensiones[(j+2)%3]
		for d in [-1.,1.]:
			var cara:Vector3=p+dimensiones[j]*d
			var normal:Vector3=r.cross(s).normalized()*d
			var col:=tinte if normal.y>.5 else tinte.darkened(.28 if normal.y<-.5 else .1)
			for v in [cara+r-s,cara-r-s,cara-r+s,cara+r-s,cara-r+s,cara+r+s]:
				malla.set_normal(normal)
				malla.set_color(col)
				malla.add_vertex(v)

func tirante(a:Vector3,b:Vector3,grosor:float,color:Color)->void:
	var d:=b-a
	prisma((a+b)*.5,d,lado.cross(d).normalized()*grosor,lado*grosor,color)

func soporte(x:float,s:float,principal:bool)->void:
	var z:=s*BORDE
	var ancho:=.29 if principal else .195
	var h:=1.74 if principal else 1.44
	caja(x,h*.5-.35,z,ancho,h+.7,ancho,NOGAL)
	caja(x,.137,z,ancho+.046,.274,ancho+.046,HIERRO)
	for y in [.274,1.10,h-.09]:
		caja(x,y,z,ancho+.058,.061,ancho+.058,ORO)
	caja(x,h,z,ancho+.092,.12,ancho+.092,JADE)
	caja(x,h+.079,z,ancho+.062,.046,ancho+.062,ORO)
	if principal:
		caja(x,h+.244,z,.228,.297,.228,Color("ffe39a"))
		for u in [-1.,1.]:
			for v in [-1.,1.]:
				caja(x+.116*u,h+.24,z+.116*v,.036,.31,.036,HIERRO)
		caja(x,h+.42,z,.43,.085,.43,HIERRO)
		caja(x,h+.5,z,.297,.084,.297,JADE)
		caja(x,h+.582,z,.133,.094,.133,ORO)

func solido(p:Vector3,l:float,h:float,w:float)->void:
	var cs:=CollisionShape3D.new()
	var volumen:=BoxShape3D.new()
	volumen.size=Vector3(l,h,w)
	cs.shape=volumen
	cs.transform=Transform3D(Basis(eje.normalized(),lado.cross(eje).normalized(),lado),p)
	cuerpos.append(cs)

func segmento(_m,c:Vector2i,_y:int)->void:
	var clave:Array=indice[c]
	var ruta:Array=clave[0]
	var i:int=clave[1]
	var ultimo:bool=i+1==ruta[2].size()
	var a:=punto(ruta,i)
	var b:=punto(ruta,i+1)
	var largo:=Vector2(b.x-a.x,b.z-a.z).length()
	tramo=(a+b)*.5
	eje=(b-a)/largo
	lado=eje.cross(UP).normalized()
	cantidad+=1
	dados.seed=hash(c)
	var mitad:=largo*.5
	var normal:=lado.cross(eje).normalized()
	solido(tramo-normal*.29,a.distance_to(b)+.014,.58,ANCHO)
	caja(0.,-.37,0.,largo,.34,ANCHO,Color("522e29"))
	var n:=roundi(largo/.391)
	var paso:=largo/n
	for j in n:
		var x:float=(j+.5)*paso-mitad
		caja(x,-.11,0.,paso-.014,.22,ANCHO,Color("a76038").lerp(Color("d69759"),dados.randf()))
		for s in [-1.,1.]:caja(x,.004,s*1.427,.07,.009,.07,HIERRO)
	for s in [-1.,1.]:
		var z:float=s*BORDE
		var alto:=BARANDA/eje.length()
		solido(tramo+lado*z+UP*(BARANDA*.5),a.distance_to(b)+.07,alto+.06,.235)
		caja(0.,-.58,z,largo,.61,.322,NOGAL)
		caja(0.,-.627,z+s*.166,largo,.081,.022,ORO)
		caja(0.,.093,z,largo,.186,.17,HIERRO)
		caja(0.,1.198,z,largo,.13,.19,NOGAL)
		caja(0.,1.266,z,largo,.052,.232,ORO)
		caja(0.,1.115,z,largo,.064,.155,JADE)
		caja(0.,.588,z,largo,.094,.109,NOGAL)
		for k in [-1.,1.]:
			var p:=tramo+lado*z
			tirante(p+eje*(k*(mitad-.08))+UP*.248,p+UP*1.086,.089,JADE)
			tirante(p+eje*(k*(mitad-.08))+UP*1.086,p+UP*.248,.089,JADE)
		caja(0.,.692,z,.125,.923,.146,NOGAL)
		caja(0.,.638,z,.18,.176,.189,ORO)
		soporte(-mitad,s,i%4==0)
		if ultimo:soporte(mitad,s,true)
	# Cada pilar recibe un cabezal transversal que se apoya bajo las dos vigas.
	for dato in PILARES.values():
		var p:=Vector3(dato.x+.5,dato.y,dato.z+.5)
		var t:float=(p-tramo).dot(eje*Vector3(1.,0.,1.))
		if t< -mitad or t>=mitad or absf((p-tramo).dot(lado))>1.:continue
		var alto:float=(tramo+eje*t).y-p.y
		caja(t,-.62,0.,.78,.52,3.96,NOGAL)
		caja(t,-.79,0.,.81,.09,4.,ORO)
		caja(t,-alto*.5-.2,0.,1.,maxf(.4,alto-.15),1.86,HIERRO)
		for s in [-1.,1.]:
			tirante(tramo+eje*t-UP*(alto+.35),tramo+eje*t+lado*(1.75*s)-UP*.62,.24,NOGAL)
	if i==0 or ultimo:
		estribos+=1
		var x:=(-mitad+.42) if i==0 else (mitad-.42)
		caja(x,-.746,0.,.47,.474,4.21,HIERRO)
		for s in [-1.,1.]:
			caja(x,-1.474,s*1.55,.412,2.23,.449,NOGAL)
			caja(x,-1.19,s*1.55,.46,.148,.5,ORO)
			tirante(tramo+lado*(s*1.55)+eje*x-UP*2.35,tramo+lado*(s*1.55)-eje*x-UP*.54,.21,NOGAL)

func terminar(padre:Node3D)->void:
	if cantidad==0:return
	var cuerpo:=StaticBody3D.new()
	cuerpo.name="PuenteContinuo"
	for cs in cuerpos:cuerpo.add_child(cs)
	padre.add_child(cuerpo)
	malla.index()
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/patina.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var obj:=MeshInstance3D.new()
	obj.name="Tablones"
	obj.mesh=malla.commit()
	obj.material_override=material
	padre.add_child(obj)
