extends RefCounted
## Mobiliario de Miraluna. Reutiliza las mallas y lotes de la ciudad.
const HIERRO:="363349"
const ROBLE:="ad613c"
const CANTO:="e3a960"
const TABLA:="744030"
const LATON:="dba349"

static func bancos(c) -> void:
	var origen:Transform3D=c._origen
	for z in [26.25,40.35]:
		for x in [17.1,33.4]:
			c._marco3(x,0,z,PI if z>33 else 0.0)
			for i in 4:
				c._forma("fachada",0,0.51,-0.215+i*0.153,2.24,0.088,0.142,ROBLE if i%2 else "bc754a")
			for i in 3:
				c._forma("fachada",0,0.692+0.157*i,-0.286-0.023*i,2.24,0.142,0.084,ROBLE)
			for lado in [-1,1]:
				var a:float=lado*0.893
				c._forma("fachada",a,0.415,0,0.107,0.118,0.705,HIERRO)
				for f in [-1,1]:
					c._forma("fachada",a,0.223,f*0.235,0.112,0.44,0.118,HIERRO)
					c._forma("fachada",a,0.068,f*0.235,0.18,0.088,0.18,"595468")
				c._forma("fachada",a,0.733,-0.381,0.094,0.69,0.101,HIERRO)
				c._forma("fachada",a,0.648,0.205,0.075,0.25,0.078,HIERRO)
				c._forma("fachada",a,0.788,0.012,0.128,0.075,0.574,TABLA)
				for j in 3:
					c._forma("petalo",a,0.692+0.157*j,-0.239-0.023*j,0.052,0.052,0.027,LATON)
			c._solido(0,0.507,0,2.2,1.014,0.686)
	c._origen=origen

static func enredadera(c,p:Dictionary) -> void:
	var semilla:=hash(Vector2i(roundi(p.p[0]*10),roundi(p.p[2]*10)))
	var rng:=RandomNumberGenerator.new()
	rng.seed=semilla
	var h:=5.6 if int(p.a)==1 else 4.0
	var lado:=1.0 if semilla%2 else -1.0
	for j in 3:
		var z:=3.142 if j!=1 else -3.142
		var x:=lado*2.41 if j!=2 else -lado*2.41
		var largo:=rng.randi_range(8,15) if j==0 else rng.randi_range(5,9)
		for i in largo:
			var dx:=x+0.081*sin(0.79*i+j)
			var y:=h-0.18-i*0.149
			var prof:=z+signf(z)*0.069
			c._forma("mortero",dx,y,prof,0.041,0.182,0.039,"486335")
			for s in [-1,1]:
				var g:=Basis(Vector3.FORWARD,s*0.87).rotated(Vector3.UP,rng.randf_range(-0.48,0.48))
				var tr:=Transform3D(g.scaled_local(Vector3(0.132,0.266,0.062)),Vector3(dx+s*0.089,y-0.056,prof+signf(z)*0.035))
				var col:=Color("226449").lerp(Color("9dc649"),rng.randf_range(0,0.82))
				c._extra["petalo|0"].append([c._origen*tr,col])
			if i%5==2:
				for k in 3:
					c._forma("petalo",dx+0.047*cos(2.1*k),y+0.045*sin(2.1*k),prof+signf(z)*0.085,0.087,0.092,0.069,"f5b6be")

static func barril(c,x:float) -> void:
	c._forma("suave_cil",x,0.48,0,0.706,0.915,0.706,TABLA)
	for j in 14:
		var a:=TAU*j/14.0
		c._forma("fachada",x+sin(a)*0.344,0.479,cos(a)*0.344,0.154,0.91,0.069,ROBLE if j%3 else "8a482b",false,a)
	for h in [0.128,0.475,0.831]:
		c._forma("suave_cil",x,h,0,0.789,0.073,0.789,HIERRO)
	c._forma("suave_cil",x,0.943,0,0.73,0.042,0.73,CANTO)
	c._forma("suave_cil",x-0.15,0.975,0.085,0.108,0.035,0.108,TABLA)
	c._solido(x,0.49,0,0.72,0.98,0.72)

static func caja(c,x:float) -> void:
	for lado in [-1,1]:
		for s in [-1,1]:
			c._forma("fachada",x+lado*0.39,0.31,s*0.31,0.086,0.573,0.09,TABLA)
		for j in 3:
			c._forma("fachada",x,0.13+j*0.182,lado*0.339,0.88,0.159,0.066,CANTO if j%2 else "c37a40")
			c._forma("fachada",x+lado*0.402,0.13+j*0.182,0,0.058,0.157,0.63,ROBLE)
	c._forma("mortero",x,0.362,0,0.73,0.196,0.595,TABLA)
	for i in 4:
		for j in 3:
			c._forma("petalo",x+(i-1.5)*0.181,0.546+0.03*((i+j)%2),0.183*(j-1),0.187,0.198,0.197,"eeae33" if i%3 else "dd6530")
	c._solido(x,0.308,0,0.86,0.61,0.73)

static func puesto(c,p:Dictionary) -> void:
	var id:=posmod(hash(Vector2i(roundi(p.p[0]*10),roundi(p.p[2]*10))),3)
	# Cajas y barriles a un costado del mostrador, lejos del pasillo central.
	if id==0 or p.p[2]==47:
		barril(c,1.681)
	else:
		caja(c,1.681)
	for i in 9:
		c._forma("fachada",(i-4)*0.238,0.49,0.513,0.224,0.797,0.041,ROBLE if i%2 else "9b5130")
	for j in 3:
		var x:float=(j-1)*0.683
		c._forma("fachada",x,1.024,0,0.652,0.099,0.786,TABLA)
		for s in [-1,1]:
			c._forma("fachada",x,1.104,s*0.38,0.665,0.135,0.051,CANTO)
			c._forma("fachada",x+s*0.302,1.104,0,0.053,0.135,0.727,ROBLE)
		for k in 9:
			var dx:=x+(k%3-1)*0.18
			var dz:float=(floori(k/3.0)-1)*0.214
			var y:=1.168+(0.054 if k==4 else 0.0)
			var fruta:String=["de3943","ffad27","a6c83a"][(id+j)%3]
			c._forma("petalo",dx,y,dz,0.18,0.199,0.192,fruta)
			c._forma("petalo",dx+0.021,y+0.099,dz,0.099,0.032,0.05,"48783b",false,k*0.51)
	# Rótulo suspendido con pictograma de fruta y remaches.
	for s in [-1,1]:
		c._forma("mortero",s*0.282,2.121,1.155,0.027,0.39,0.028,HIERRO)
		c._forma("petalo",s*0.328,1.955,1.225,0.053,0.053,0.035,LATON)
	c._forma("fachada",0,1.955,1.15,0.85,0.475,0.115,"603238")
	c._forma("fachada",0,1.955,1.211,0.736,0.389,0.024,"294e51")
	for s in [-1,1]:
		c._forma("petalo",s*0.05,1.914,1.24,0.179,0.199,0.046,["f54843","ffbb46","b8d953"][id])
	c._forma("petalo",0.041,2.046,1.241,0.131,0.069,0.044,"99c956")
