extends MultiMeshInstance3D
## Pequeñas motas de tierra para el sendero de prueba. Nacen en el punto donde despega cada pata.
const LIMITE:=54
var patas:={}
var particulas:=[]
var azar:=RandomNumberGenerator.new()

func _ready():
	azar.seed=893
	var caja:=BoxMesh.new()
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.roughness=1.
	caja.material=mat
	multimesh=MultiMesh.new()
	multimesh.transform_format=MultiMesh.TRANSFORM_3D
	multimesh.use_colors=true
	multimesh.mesh=caja
	multimesh.instance_count=LIMITE
	multimesh.visible_instance_count=0
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func avanzar(m,dt:float):
	for clave in m.control_patas:
		var dato:Array=m.control_patas[clave]
		var en_suelo:bool=dato[0]<dato[2]
		if m.galope>.93 and m.peso>.96 and patas.get(clave,false) and not en_suelo:
			var pie:Node3D=m.nodos[clave+"_pie"]
			var pos:=pie.to_global(Vector3(0,-.154,.227))
			pos.y=.04
			for i in (6 if clave.begins_with("tra") else 3):
				if particulas.size()>=LIMITE:break
				var tam:=azar.randf_range(.012,.035)
				var vel:=Vector3(azar.randf_range(-.77,.77),azar.randf_range(.57,1.44),azar.randf_range(-1.69,-.28))
				particulas.append([pos,vel,tam,Color("bc954f") if i%3==0 else Color("ebcb88"),0.])
		patas[clave]=en_suelo
	for i in range(particulas.size()-1,-1,-1):
		var p:Array=particulas[i]
		p[4]+=dt
		p[1].y-=7.6*dt
		p[0]+=p[1]*dt
		if p[0].y<.015 or p[4]>=.37: particulas.remove_at(i)
	for i in particulas.size():
		var p:Array=particulas[i]
		var tam:float=p[2]*(1.-smoothstep(.084,.37,p[4]))
		var base:=Basis.from_euler(Vector3(p[4]*13.,i*.752,p[4]*7.)).scaled(Vector3(.78,.74,1.42)*tam)
		multimesh.set_instance_transform(i,Transform3D(base,p[0]))
		multimesh.set_instance_color(i,p[3])
	multimesh.visible_instance_count=particulas.size()
