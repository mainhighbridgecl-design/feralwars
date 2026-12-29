extends Node3D
## Hornea las poses del controlador a 60 Hz. El desplazamiento lo proporciona el juego.
const Selector=preload("res://prototipos/monturas_maine.gd")
const DT:=1./60.
func _ready():
	var id:=OS.get_environment("MONTURA")
	assert(id in ["jabali","dragon_esmeralda"])
	var volador:=id=="dragon_esmeralda"
	var vmax:=9. if volador else 8.4
	var salida=FileAccess.open(OS.get_environment("ARCHIVO"),FileAccess.WRITE)
	var pistas:={}
	var claves:=["Carrera","Trote","Salida_Frenada","Reposo","Curiosidad","Alerta","Enfado","Olfateo","Bostezo","Calma"]
	if volador: claves.append_array(["Rugido","Aleteo","Planeo","Despegue_Aterrizaje"])
	else:claves.append("Bufido")
	for clave in claves:
		var m=Selector.MODELOS[id].new()
		add_child(m)
		m.aislado=true
		m.automatico=false
		m.cargar(id)
		m._rng.seed=3923
		m._t_parpadeo=20.
		m._t_oreja=20.
		m._t_mirada=20.
		var serie:={}
		var frames:=180
		match clave:
			"Carrera","Trote":
				var pasos:=30 if clave=="Carrera" else 40
				frames=3*pasos
				m.fase=.394
				m.velocidad_anterior=vmax if clave=="Carrera" else vmax/3.
				for j in pasos*3:m.avanzar(m.velocidad_anterior,DT)
				m.fatiga=1.
			"Reposo":
				frames=300
				m._t_oreja=.44
				m._t_mirada=.88
				m._t_parpadeo=1.67
			"Salida_Frenada":frames=240
			"Aleteo","Planeo":
				m.en_aire=true
				m.ascendiendo=clave=="Aleteo"
				frames=198 if m.ascendiendo else 180
				for j in 120:m.avanzar(vmax,DT)
			"Despegue_Aterrizaje":frames=360
			_:
				m._t_oreja=1.96
				m._t_parpadeo=2.43
		for i in frames+1:
			var t:=i*DT
			if i==14:
				match clave:
					"Curiosidad":m.reaccionar("curioso",1.)
					"Alerta":m.reaccionar("alerta",-1.)
					"Enfado":m.reaccionar("enfado")
					"Olfateo":m.reaccionar("olfato")
					"Bostezo":m.reaccionar("bostezo")
					"Calma":m.reaccionar("tranquilo")
					"Bufido":m.reaccionar("bufido")
					"Rugido":m.reaccionar("rugido")
			var v:=vmax if clave in ["Carrera","Aleteo","Planeo"] else (vmax/3. if clave=="Trote" else 0.)
			if clave=="Salida_Frenada":v=vmax*smoothstep(.20,.88,t)*(1.-smoothstep(2.36,3.13,t))
			if clave=="Despegue_Aterrizaje":
				v=vmax*smoothstep(.0,.882,t)*(1.-smoothstep(4.50,5.36,t))
				m.en_aire=t>=1. and t<4.38
				m.ascendiendo=m.en_aire and t<1.9
				m.aproxima=smoothstep(4.07,4.38,t)
			m.avanzar(v,DT)
			for nombre in m.nodos:
				if not serie.has(nombre):serie[nombre]=[]
				var n:Node3D=m.nodos[nombre]
				var p:=n.position
				var q:=n.quaternion.normalized()
				var s:=n.scale
				if not n.visible:
					s=Vector3.ONE*.001
					p.z-=.112
				serie[nombre].append([p.x,p.y,p.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z])
		pistas[clave]=serie
		print(clave," ",m.nodos.size()," x ",frames)
		m.free()
	salida.store_string(JSON.stringify(pistas,"",false,true))
	salida.close()
	get_tree().quit()
