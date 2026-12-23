-- Desde la raíz: lua pruebas/fauna_astra.lua
local servidor = assert(loadfile("servidor/modulos/gatos_vs_perros.lua"))
-- El Lua de Nakama 3.30 no arranca si el cuerpo principal de un archivo pasa de 200 registros (las variables locales
-- sueltas y lo que usa al llamar funciones). El Lua común aguanta 255 y no avisa: acá se cuentan (con Lua 5.4, que dice
-- lo mismo). Si no pasa: poner lo nuevo en la tabla P, no en un "local" suelto.
if _VERSION == "Lua 5.4" then
  local registros = string.dump(servidor, true):byte(38)
  assert(registros <= 200, "el servidor no arrancaría: su cuerpo principal usa "..registros.." registros y el tope es 200")
end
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
-- ataques especiales (84 → 85): los ven todos los que tienen cerca al monstruo, y mientras dura no cambia de víctima
do
  local especial = fauna.crear({monstruos={{tipo="buho",x=0,z=0}}},{},
    {monstruos={{id="buho",vida=1000,velocidad=2,reaparece=2,ataque=10}}},10)
  local js = {}
  for id,x in pairs({a=2,b=-2,c=4,lejos=300}) do js[id] = {x=x,z=0,ko=0,presencia=id} end
  local m = {tick=2,jugadores=js}
  local vio, texto = {}, nil
  local function avisar(presencias, d)
    texto = d
    for _,q in ipairs(presencias) do vio[q] = (vio[q] or 0) + 1 end
  end
  local function manda(id,op,d) especial.recibir(m,id,js[id],op,d,500,function() end,nil,avisar) end
  local function mira(id,x) manda(id,70,{v=1,n=1,zona={{i=0,tipo="buho",gen=2,x=x or 0,z=0}}}) end
  local function todos() m.tick = m.tick + 2 mira("a") mira("b") mira("c") mira("lejos") end
  local function acto(id,a,d)
    vio, texto = {}, nil
    d = d or {}
    d.i, d.gen, d.a, d.x, d.z = 0, d.gen or 2, a, d.x or 0.5, d.z or 0
    manda(id,84,d)
    return (vio.a or 0)..(vio.b or 0)..(vio.c or 0)..(vio.lejos or 0)
  end
  mira("a")                                                 -- el primero que lo ve lo maneja
  todos()
  local f = m.fauna[0]
  assert(f.dueno=="a")
  assert(acto("a","luna",{s=2,p={1.5,-3}})=="0110" and texto.a=="luna" and texto.de=="a" and texto.gen==2 and texto.x==0.5 and texto.p[2]==-3)
  todos()
  manda("b",71,{i=0,gen=2,dano=50})                         -- otro le pega en pleno ataque: el daño cuenta, la víctima no cambia
  assert(f.hp==950 and f.dueno=="a" and acto("b","luna",{s=2})=="0000")
  assert(acto("a","+traga",{s=9})=="0110" and f.acto==24)   -- algo que pasó en ese ataque: no lo alarga
  while m.tick < 24 do todos() end
  manda("b",71,{i=0,gen=2,dano=50})
  assert(f.dueno=="b")
  assert(acto("a","rayo",{s=1})=="0110" and f.dueno=="a")   -- lo había empezado sin saber que lo acababa de perder: vale
  assert(acto("b","luna",{s=1})=="0000")                    -- y el que llega segundo, no
  todos()
  assert(acto("b","",{corta=true})=="1010" and texto.a=="" and f.dueno=="b" and not f.acto)      -- lo aturdió: se lo corta y se lo queda
  assert(acto("a","rayo",{s=1})=="0000")
  todos()
  for _,mal in ipairs({{"Luna",{}},{"luna; x",{}},{("x"):rep(21),{}},{"luna",{gen=3}},{"luna",{x=19}},{"luna",{x=0/0}}}) do
    assert(acto("b",mal[1],mal[2])=="0000",mal[1])
  end
  assert(acto("b","luna",{p={1,"2"},s=99})=="1010" and texto.p==nil and f.acto==m.tick+80)       -- lo más largo, 8 segundos
  js.b.ko = 5                                               -- cae el que lo manejaba: pasa a otro aunque no haya terminado
  js.a.x = 1
  todos()
  assert(f.dueno=="a" or f.dueno=="c")
  js.b.ko = 0
  f.dueno, f.acto = "a", nil
  local x = f.x
  for k = 1,4 do m.tick = m.tick+1 mira("a",x+k) end        -- 1 bloque cada 0,1 s: caminando no puede; saltando, sí
  assert(f.x < x+4)
  x = f.x
  acto("a","salto",{s=1})
  for k = 1,4 do m.tick = m.tick+1 mira("a",x+k) end
  assert(f.x == x+4)
  local n = 0
  for k = 1,40 do if acto("a","luna",{s=0})=="0110" then n = n+1 end end
  assert(n <= 20)                                           -- y nadie inunda a los demás de avisos
end
print("FAUNA OK")
