extends Node3D
# Captura local de transformaciones para abrir las animaciones de la montura fuera del juego.
const Lobo=preload("res://prototipos/lobo/lobo.gd")
const FRECUENCIA:=60
const DT:=1./FRECUENCIA

func _ready():
	var salida=FileAccess.open(OS.get_environment("ARCHIVO"),FileAccess.WRITE)
	var pistas:={}
	for clave in ["Carrera","Trote","Reposo","Curiosidad","Alerta","Enfado","Olfateo","Bostezo","Calma","Aullido","Salida_Frenada"]:
		var m=Lobo.new()
		add_child(m)
		m.aislado=true
		m.automatico=false
		m.cargar("lobo")
		m._rng.seed=3923
		m._t_parpadeo=20.
		m._t_oreja=20.
		m._t_mirada=20.
		var pistas_clave:={}
		var frames:=180
		match clave:
			"Carrera","Trote":
				var pasos:=30 if clave=="Carrera" else 40
				frames=3*pasos
				m.peso=1.
				m.arranque=1.
				m.va_rapido=1. if clave=="Carrera" else 0.
				m.velocidad_anterior=7.8 if clave=="Carrera" else 2.6
				m.fase=.394
				for j in pasos*2:m.avanzar(m.velocidad_anterior,DT)
				m.fatiga=1.
			"Reposo":
				frames=300
				m._t_oreja=.44
				m._t_mirada=.88
				m._t_parpadeo=1.67
			"Salida_Frenada":frames=240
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
					"Aullido":m.reaccionar("aullido")
			var v:=7.8 if clave=="Carrera" else (2.6 if clave=="Trote" else 0.)
			if clave=="Salida_Frenada":v=7.8*smoothstep(.20,.648,t)*(1.-smoothstep(2.62,3.085,t))
			m.avanzar(v,DT)
			for nombre in m.nodos:
				if not pistas_clave.has(nombre):pistas_clave[nombre]=[]
				var n:Node3D=m.nodos[nombre]
				var p:=n.position
				var q:=n.quaternion.normalized()
				var s:=n.scale
				if not n.visible:
					# glTF no codifica la visibilidad por clave. Se oculta dentro del cráneo.
					s=Vector3.ONE*.001
					p.z-=.115
				pistas_clave[nombre].append([p.x,p.y,p.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z])
		pistas[clave]=pistas_clave
		print(clave," ",m.nodos.size()," x ",frames)
		m.free()
	salida.store_string(JSON.stringify(pistas,"",false,true))
	salida.close()
	get_tree().quit()
