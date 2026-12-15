package.path="servidor/modulos/?.lua;"..package.path
local S=require("sede")
local planos=require("planos_sede")
local function vacio() return "" end
local function eq() return {} end
for _,bando in ipairs({"gatos","perros"}) do
  for _,nivel in ipairs({1,5,10}) do
    local s={tick=0,jugadores={}}
    local db={}
    local recibidos={}
    local function leer(k) return db[k] end
    local function emit(destinos,d)
      for _,id in ipairs(destinos) do
        if d.nombre then assert(d.nombre==s.jugadores[id].gremio) end
        recibidos[id]=d
      end
    end
    local function paso()
      s.tick=s.tick+1
      S.tick(s,leer,emit,eq,10)
    end
    local function entrar(id)
      S.accion(s,id,{op="entrar",nombre="ajeno",grado=10},leer,emit,vacio)
    end
    for i=1,52 do
      local k=i<=51 and "alba" or "noche"
      local id=tostring(i)
      db[k]=db[k] or {nombre=k,bando=bando,renombre=500*(nivel-1),miembros={}}
      local j={x=130,y=2,z=89,nombre="V"..id,ko=0,gremio=k,presencia=id,enfriamiento=0,bando=bando}
      db[k].miembros[id]=j.nombre
      s.jugadores[id]=j
      entrar(id)
    end
    paso()
    assert(recibidos["51"].op=="aviso" and not s.jugadores["51"].sede)
    assert(#recibidos["52"].lista==1 and recibidos["52"].lista[1].id=="52")
    local d=recibidos["1"]
    assert(#d.lista==50 and d.grado==nivel)
    local plano=planos[bando..nivel]
    local plazas={}
    for _,p in ipairs(d.lista) do
      local punto=p.x.."/"..p.z
      assert(not plazas[punto] and S.libre(plano,p.x,p.z))
      plazas[punto]=true
    end
    for i=1,40 do
      S.accion(s,"1",{op="andar",x=0,z=-1},leer,emit,vacio)
      paso()
    end
    local yo=s.jugadores["1"]
    assert(yo.sede.z>=1.9 and yo.sede.z<2.5 and yo.x==130 and yo.z==89)
    s.jugadores["2"]=nil
    paso()
    assert(#recibidos["1"].lista==49)
    entrar("51")
    paso()
    assert(#recibidos["51"].lista==50)
    db.alba.miembros["3"]=nil
    for i=1,20 do paso() end
    assert(recibidos["3"].op=="salida" and not s.jugadores["3"].sede)
    S.accion(s,"1",{op="salir"},leer,emit,vacio)
    assert(recibidos["1"].x==130 and recibidos["1"].z==89)
    yo.incursion="sala"
    entrar("1")
    assert(not yo.sede and recibidos["1"].op=="aviso")
    s.jugadores={}
    paso()
    assert(not next(s.sedes))
  end
end
print("SEDES OK · aislamiento, 50 plazas, colisiones, salida, pérdida de membresía y limpieza")
