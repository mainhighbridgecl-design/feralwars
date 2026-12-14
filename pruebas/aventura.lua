local a=require("servidor.modulos.aventura").crear({
 puertas={{x=0,z=0,nivel=5}},puestos={{x=20,z=0,tipo="torre"},{x=20,z=0,tipo="recurso",item="mineral"},{x=20,z=0,tipo="mercader"}},
 sucesos={{clima="noche"},{clima="nieve"}}},10)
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
local function actuar(id,op,i,n) a.accion(s,id,{op=op,i=i,turnos=n},emit,premio) end
for id in pairs(s.jugadores) do actuar(id,"entrar",1) end
local g=s.aventura.grupos.grupo
assert(s.jugadores.b.ultimo.activos==2)
for n=0,30 do
 if g.fin then break end
 s.tick=s.tick+10
 local op=n%3==2 and "guardia" or "atacar"
 actuar(n%2==0 and "a" or "b",op,0,n)
 actuar("b",op,0,n)
 assert(g.turnos==n+1)
end
assert(g.fin=="victoria" and premios.a==1 and premios.b==1 and not premios.c)
assert(s.aventura.grupos.otro.hp==100)
actuar("a","salir")
actuar("a","entrar",1)
assert(not s.jugadores.a.incursion)
for id,j in pairs(s.jugadores) do j.x=20 end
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
print("OK grupos, turnos, premios, descanso, disputa, captura, horario, material y compra fallida")
