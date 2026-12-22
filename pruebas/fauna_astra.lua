-- Desde la raíz: lua pruebas/fauna_astra.lua
assert(loadfile("servidor/modulos/gatos_vs_perros.lua"))
local fauna = dofile("servidor/modulos/fauna_astra.lua")
local api = fauna.crear({monstruos={{tipo="raton",x=0,z=0}}},{monstruos={{tipo="raton",x=50,z=50}}},
  {monstruos={{id="raton",vida=100,velocidad=3,reaparece=2}}},10)
local a,b = {x=1,z=0,ko=0},{x=3,z=0,ko=0}
local s = {tick=2,jugadores={a=a,b=b}}
local premios = 0
local function premio(tipo,i,g)
  assert(tipo=="raton" and i==0 and g==2)
  premios=premios+1
end
local function zona(id,x)
  api.recibir(s,id,s.jugadores[id],70,{v=1,n=2,zona={{i=0,tipo="raton",gen=2,x=x,z=0}}},0,premio)
end
local function golpe(id,dano,gen)
  api.recibir(s,id,s.jugadores[id],71,{i=0,dano=dano,gen=gen or 2},80,premio)
end
zona("a",0)
zona("b",0)
s.tick=4
zona("a",0.4)
zona("b",5)
assert(s.fauna[0].x==0.4)
golpe("a",90)
golpe("b",10,99)
assert(s.fauna[0].hp==100)
golpe("b",35)
local vistas=0
api.actualizar(s,function(j,d)
  assert(#d.lista==1 and d.lista[1].hp==65 and d.lista[1].local_ai==(j==b))
  vistas=vistas+1
end)
assert(vistas==2)
s.jugadores.b=nil
s.tick=6
zona("a",0.4)
assert(s.fauna[0].dueno=="a")
s.jugadores.b=b
zona("b",0.4)
golpe("b",65)
golpe("a",70)
assert(premios==1 and s.fauna[0].hp==0)
s.tick=26
zona("a",0.4)
golpe("a",70,2)
assert(s.fauna[0].hp==100 and s.fauna[0].gen==26)
s.bg={}
golpe("a",70,26)
assert(s.fauna[0].hp==100)
-- "impulso": los que saltan o embisten (León del Alba) se mueven más rápido que su paso; el servidor los sigue
for _,impulso in ipairs({false,20}) do
  local rapida = fauna.crear({monstruos={{tipo="leon",x=0,z=0}}},{},
    {monstruos={{id="leon",vida=100,velocidad=3.8,reaparece=2,impulso=impulso or nil}}},10)
  local c = {x=1,z=0,ko=0}
  local m = {tick=2,jugadores={c=c}}
  for k=0,6 do                                              -- 8,8 bloques en 0,8 s, con una consulta cada 0,2 s
    m.tick = 2+k*2
    rapida.recibir(m,"c",c,70,{v=1,n=1,zona={{i=0,tipo="leon",gen=2,x=math.min(8.8,k*2.2),z=0}}},0,premio)
  end
  assert((m.fauna[0].x==8.8)==(impulso==20))
end
print("FAUNA OK")
