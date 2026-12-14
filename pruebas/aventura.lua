local a=require("servidor.modulos.aventura").crear({
 puertas={{x=0,z=0,nivel=5,salas={"a","b","jefe"}}},puestos={{x=20,z=0,tipo="torre"},{x=20,z=0,tipo="recurso",item="mineral"},{x=20,z=0,tipo="mercader"}},
 sucesos={{clima="noche"},{clima="nieve"}}},10,{a={vida=100},b={vida=110},jefe={vida=120}})
local s={tick=10,jugadores={}}
local premios={}
for _,id in ipairs({"a","b","c"}) do
 s.jugadores[id]={x=0,z=0,nombre=id,ko=0,bando=id=="c" and "perros" or "gatos",party=id=="c" and "otro" or "grupo",progreso={nivel=6},oro=12}
end
local function emit(j,d) j.ultimo=d end
local function premio(j,item,jefe)
 if item=="pocion_1" then return false end
 premios[j.nombre]=(premios[j.nombre] or 0)+1
 return true
end
local function actuar(id,op,i) a.accion(s,id,{version=2,op=op,i=i},emit,premio) end
for _,id in ipairs({"a","b","c"}) do actuar(id,"entrar",1) end
local g=s.aventura.grupos.grupo
assert(s.jugadores.b.ultimo.activos==2)
assert(g.cx~=s.aventura.grupos.otro.cx)
assert(a.movimiento(s,s.jugadores.a,{x=g.cx,y=32,z=-1020}))
assert(not a.movimiento(s,s.jugadores.a,{x=g.cx+40,y=32,z=-1020}))
local function impacto(id,seq,gen,dano)
 a.accion(s,id,{op="impacto",seq=seq,gen=gen,dano=dano},emit,premio,70)
end
for sala=1,3 do
 local gen=g.gen
 assert(g.sala==sala)
 s.tick=s.tick+2
 a.accion(s,"a",{op="posicion",gen=gen,x=g.cx+0.5,z=-1027},emit,premio)
 assert(g.x==g.cx+0.5)
 impacto("a",sala,gen,999)
 impacto("a",sala,gen-1,60)
 assert(g.hp==g.maximo)
 impacto("a",sala,gen,60)
 impacto("a",sala,gen,60)
 assert(g.hp==g.maximo-60)
 -- Dos jugadores golpean al mismo tiempo.
 impacto("b",sala,gen,60)
 impacto("b",sala+1,gen,60)
end
assert(not s.aventura.grupos.grupo and premios.a==1 and premios.b==1 and not premios.c)
assert(s.aventura.grupos.otro.hp==100)
assert(s.jugadores.a.x==0 and s.jugadores.b.z==0)
actuar("c","salir")
actuar("a","salir")
actuar("a","entrar",1)
assert(not s.jugadores.a.incursion)
for id,j in pairs(s.jugadores) do j.x=20 end
s.tick=20
a.tick(s,emit,1800)
local t=s.aventura.torres[1]
assert(t.disputa and t.avance==0 and s.sucesos[1])
s.jugadores.c.x=40
for i=1,15 do s.tick=s.tick+10; a.tick(s,emit,600) end
assert(not s.sucesos[1] and t.dueno=="gatos")
actuar("a","puesto",2)
actuar("a","puesto",2)
actuar("a","puesto",3)
assert(premios.a==2 and s.jugadores.a.oro==12)
-- Reconectar crea un objeto de jugador distinto, pero no reinicia la espera.
s.jugadores.a={x=20,z=0,nombre="a",ko=0,bando="gatos",progreso={nivel=6},oro=12}
actuar("a","puesto",2)
assert(premios.a==2 and s.jugadores.a.ultimo.aviso:find("regenerando"))
s.jugadores.a.x=0
actuar("a","entrar",1)
assert(not s.jugadores.a.incursion and s.jugadores.a.ultimo.aviso:find("Descansa"))
s.tick=2000
a.tick(s,emit,600)
assert(not next(s.aventura.esperas))
s.jugadores.a.x=20
actuar("a","puesto",2)
assert(premios.a==3)
s.jugadores.a.x=0
actuar("a","entrar",1)
assert(s.jugadores.a.incursion)
print("OK grupos, impactos simultáneos, premios, descanso, disputa, captura, horario, material y compra fallida")
