-- Adaptador para pruebas/red_local.py. Almacenamiento aislado en memoria.
local catalogos=dofile(arg[1])
local function json(x)
  if type(x)=="table" then
    local arr=#x>0
    local fields={}
    for k,v in pairs(x) do fields[#fields+1]=(arr and "" or json(tostring(k))..":")..json(v) end
    return (arr and "[" or "{")..table.concat(fields,",")..(arr and "]" or "}")
  end
  if type(x)=="string" then return string.format("%q",x) end
  return tostring(x)
end
local function copiar(x)
  if type(x)~="table" then return x end
  local a={}
  for k,v in pairs(x) do a[k]=copiar(v) end
  return a
end
local puerta=catalogos["datos/aventura.json"].puertas[1]
local db,usuarios,guardados={},{},{}
for _,id in ipairs({"ana","bea","cami","dani","ema","fe"}) do
  usuarios[id]={user_id=id,username=id,session_id=id}
  db[id]={nombre=id,raza="gato_maine_coon",bando="gatos",oro=50,x=puerta.x,y=puerta.y,z=puerta.z,
    progreso={nivel=80,exp=0,puntos_stat=79,stats={},puntos_habilidad=80,activas={"","","",""},pasivas={"",""},inventario={},equipo={},bolsa={mat_1_a=6}}}
end
if arg[2]=="monturas" then
  db.ana.progreso.monturas={"lobo","lince","jabali","dragon_esmeralda","dragon_especial"}
  db.ana.progreso.montura="lobo"
  db.ana.sexo="hembra"
end
local gremios={}
package.loaded.nakama={
  json_decode=function(x) return x end,json_encode=json,time=function()return 600000 end,
  register_rpc=function()end,logger_error=error,logger_info=function()end,
  file_read=function(path)return assert(catalogos[path],path) end,
  storage_list=function()return {} end,
  storage_read=function(r)
    if r[1].collection=="gremios" then
      local g=gremios[r[1].key]
      return g and {{value=copiar(g)}} or {}
    end
    if r[1].key=="actual" then return {{value=copiar(db[r[1].user_id])}} end
    return {}
  end,
  storage_delete=function(rs)
    for _,r in ipairs(rs) do
      if r.collection=="gremios" then gremios[r.key]=nil end
    end
  end,
  storage_write=function(rs)
    for _,r in ipairs(rs) do
      if r.collection=="gremios" then gremios[r.key]=copiar(r.value) end
      if r.key=="actual" then
        assert(r.value.z>-900,"se guardó una posición temporal")
        db[r.user_id]=copiar(r.value)
      end
    end
  end}
package.path="servidor/modulos/?.lua;"..package.path
local game=require("gatos_vs_perros")
local st=game.match_init({},{})
local D={broadcast_message=function(op,d,targets)
  if targets then
    for _,pr in ipairs(targets) do print(">"..pr.user_id.." "..op.." "..d) end
  else print(">* "..op.." "..d) end
end}
local tick,mensajes=0,{}
for line in io.lines() do
  local a={}
  for v in line:gmatch("%S+") do a[#a+1]=v end
  local id=a[2]
  local pr=usuarios[id]
  if a[1]=="join" then
    assert(select(2,game.match_join_attempt({},D,tick,st,pr,{})))
    game.match_join({},D,tick,st,{pr})
    local j=st.jugadores[id]
    assert(j.progreso.nivel==80,"nivel")
    if guardados[id] then assert(#j.progreso.inventario==guardados[id],"botín cambiado") end
  elseif a[1]=="leave" then
    guardados[id]=#st.jugadores[id].progreso.inventario
    game.match_leave({},D,tick,st,{pr})
  elseif a[1]=="message" then
    mensajes[#mensajes+1]={op_code=tonumber(a[3]),sender=pr,data={
      op=a[4],i=tonumber(a[5]),version=tonumber(a[6]),que=a[7],nombre=a[8],
      x=tonumber(a[9]),y=tonumber(a[10]),z=tonumber(a[11]),gen=tonumber(a[12]),
      seq=tonumber(a[13]),dano=tonumber(a[14]),expedicion=tonumber(a[15]),
      gremio=a[16],revision=tonumber(a[17]),recurso=a[18],cantidad=tonumber(a[19]),
      mo=a[20]~="-" and (a[20]=="vacia" and "" or a[20]) or nil,m=a[21]=="1",vu=a[22]=="1"}}
  else
    tick=tick+1
    st=game.match_loop({},D,tick,st,mensajes)
    mensajes={}
  end
  print("end")
  io.flush()
end
