extends "res://juego3d/mundo/paisaje.gd"

const MODELOS = ["Cantos de río","Granito con musgo","Lajas de arenisca","Basalto quebrado","Veta de cuarzo","Piedra lunar","Matorral bajo","Bayas silvestres","Azalea en flor","Retama dorada","Helecho azul","Zarza de otoño"]

func b(x,y,z,w,h,d,c,g=0.0):
	_bloque(x,y+h/2.0,z,w,h,d,c,false,g)

func piedra(x,z,k,c,g):
	b(x,0,z,k,k*0.37,k*0.77,c,g)
	b(x,k*0.36,z,k*0.73,k*0.19,k*0.56,Color(c).lightened(0.13).to_html(false),g)

func prisma(x,z,h,w,c,t):
	var base = _origen
	_origen = base*Transform3D(Basis(Vector3.BACK,t)*Basis(Vector3.UP,0.47),Vector3(x,0,z))
	b(0,0,0,w,h*0.72,w,c)
	b(0,h*0.72,0,w*0.84,h*0.17,w*0.84,Color(c).lightened(0.26).to_html(false))
	b(0,h*0.89,0,w*0.49,h*0.11,w*0.49,Color(c).lightened(0.58).to_html(false))
	_origen = base

func hojas(x,y,z,k,c):
	b(x,y,z,k,k*0.48,k*0.82,c[0])
	b(x-k*0.06,y+k*0.36,z,k*0.83,k*0.31,k*0.69,c[1])
	b(x-k*0.13,y+k*0.66,z,k*0.47,k*0.14,k*0.5,c[2])

func mata(c,alto):
	for j in 7:
		var a = j*TAU/7
		var k = 0.57+0.11*(j%3)
		hojas(0.65*cos(a),0,0.47*sin(a),k,c)
	hojas(0,0,-0.09,alto,c)

func flor(x,y,z,c,k):
	b(x,y,z,0.31*k,0.12*k,0.15*k,c)
	b(x,y,z,0.15*k,0.12*k,0.31*k,c)
	b(x,y+0.1*k,z,0.09*k,0.075*k,0.09*k,"ffdb60")

func modelo(id,pos,k=1.0,g=0.0):
	_origen = Transform3D(Basis(Vector3.UP,g).scaled_local(Vector3.ONE*k),pos)
	match id:
		0:
			piedra(-0.35,-0.14,1.08,"677489",-0.15)
			piedra(0.57,0.08,0.77,"97a3ac",0.27)
			piedra(-0.05,0.52,0.51,"81949c",0.13)
			piedra(-0.76,0.55,0.26,"abaaa8",0.3)
			piedra(0.5,0.64,0.19,"687381",0.7)
		1:
			b(-0.1,0,-0.06,1.51,0.81,1.16,"586475")
			b(-0.16,0.78,-0.1,1.19,0.39,0.97,"808999")
			b(-0.16,1.16,-0.1,1.22,0.12,0.98,"83b94d")
			b(-0.5,0.83,0.42,0.51,0.41,0.24,"579541")
			b(-0.58,0.65,0.56,0.21,0.34,0.09,"4b813e")
			b(0.39,0.76,0.23,0.5,0.13,0.57,"649b46")
			piedra(0.75,0.23,0.73,"646978",0.16)
			hojas(-0.83,0,0.48,0.5,["38644a","538f43","83b94d"])
		2:
			for j in 6:
				var a = [1.96,1.61,1.79,1.35,1.46,0.96][j]
				b(0.1*sin(j*4),0.17*j,0,a,0.18,0.75*a,["8d493c","c07246","e7a367","a35741","cb7547","f0b36d"][j],0.08*sin(j))
			piedra(0.85,0.57,0.41,"b06243",0.15)
		3:
			for v in [[-0.68,0,0.78,0.6],[-0.26,-0.25,1.64,0.69],[0.39,-0.16,1.19,0.59],[0.83,0.24,0.55,0.42],[0.13,0.41,0.62,0.69],[-0.44,0.52,0.33,0.43]]:
				b(v[0],0,v[1],v[3],v[2],v[3],"394159",0.12)
				b(v[0],v[2],v[1],v[3]*0.96,0.075,v[3]*0.96,"6a7189",0.12)
		4:
			piedra(0,0,1.61,"626076",0)
			piedra(-0.73,0.35,0.62,"807488",0.15)
			piedra(0.77,0.26,0.55,"786183",-0.12)
			for v in [[-0.48,0.17,1.13,0.28,0.34],[0.09,0,1.52,0.39,0.11],[0.3,0.25,1.18,0.34,-0.34],[0.1,0.57,0.71,0.21,-0.14]]:
				prisma(v[0],v[1],v[2],v[3],"d3a3da",v[4])
		5:
			b(0,0,0,1.52,0.27,1.06,"394864")
			b(-0.13,0.26,-0.1,1.07,1.18,0.74,"536481")
			b(-0.2,1.44,-0.1,0.92,0.17,0.68,"7987a0")
			piedra(0.68,0.17,0.62,"536882",0.16)
			for j in 7:
				var a = 0.88+j*0.73
				_bloque(-0.11+0.24*cos(a),0.97+0.26*sin(a),0.28,0.15,0.15,0.04,"71fff5",true)
			prisma(-0.73,0.46,0.64,0.2,"2eafc1",0.29)
			prisma(-0.4,0.48,0.44,0.17,"5de2df",-0.26)
		6: mata(["245941","3b9054","89c65b"],0.97)
		7:
			mata(["17463c","2a7345","66a540"],1.27)
			for j in 13:
				var a = j*2.4
				var r = 0.46 if j%3 else 0.86
				var y = 0.77 if r<0.5 else 0.43
				b(r*cos(a),y,r*sin(a)*0.85,0.16,0.17,0.16,"ff4355")
				b(r*cos(a)+0.13,y-0.09,r*sin(a)*0.85,0.12,0.12,0.12,"c42847")
		8:
			mata(["385747","4b814b","6ca859"],1.23)
			for j in 7:
				var a = j*TAU/7
				hojas(0.63*cos(a),0.35,0.47*sin(a),0.51,["bc4375","f880ad","ffbad3"])
			hojas(0,0.61,-0.05,0.86,["db5488","ff86b4","ffc4db"])
			flor(0.05,1.29,-0.06,"fff4f0",0.83)
		9:
			mata(["586b35","82a331","b9c53d"],0.95)
			for j in 15:
				var a = 2.4*j
				var r = 0.22+0.17*(j%5)
				var y = 1.33-r*0.79+0.14*sin(j*5)
				b(r*cos(a),0.25,r*sin(a)*0.81,0.055,y-0.24,0.055,"608735")
				flor(r*cos(a),y,r*sin(a)*0.81,"ffb41e" if j%3 else "fff5a9",0.92)
		10:
			var base = _origen
			for j in 12:
				_origen = base*Transform3D(Basis(Vector3.UP,j*2.4),Vector3.ZERO)
				for i in 5:
					var y = i*(0.15+0.064*(j%3))-0.028*i*i
					b(0,y+0.12,i*(0.21-0.047*(j%3)),0.40-i*0.046,0.21,0.29,["15435a","1c6573","2e8a93","44b4ac","8addbc"][i])
		11:
			mata(["703446","a7412a","ed6c29"],1.48)
			for j in 7:
				var a = j*TAU/7
				hojas(0.63*cos(a),0.26+0.14*cos(a*3),0.46*sin(a),0.58,["9e3933","ed6823","ffa338"])
			hojas(-0.19,0.77,0,0.79,["c44a21","f88e25","ffce51"])
