-- El identificador semanal cambia los lunes a las 00:00 UTC.
local G={}
local SEMANA=604800
local metas={
  {titulo="Primera avanzada",tipo="victorias",meta=3,xp=50},
  {titulo="Juntos en la brecha",tipo="personas",meta=3,xp=100},
  {titulo="Veteranos del reino",tipo="victorias",meta=12,xp=200}
}
local function preparar(g,ahora)
  g.oficiales=g.oficiales or {}
  g.blason=g.blason or (g.bando=="perros" and "2-2" or "1-1")
  g.renombre=g.renombre or 0
  local semana=math.floor((ahora+259200)/SEMANA)
  if not g.campana or g.campana.semana~=semana then
    g.campana={semana=semana,aportes={},victorias=0,personas=0}
  end
  return g.campana
end

function G.rango(g,id)
  if id==g.lider then return "Líder" end
  if g.oficiales and g.oficiales[id] then return "Oficial" end
  return "Miembro"
end

function G.cambiar(g,id,op,valor)
  if not g or not g.miembros[id] or g.lider~=id then return false end
  g.oficiales=g.oficiales or {}
  if op=="gremio_blason" and type(valor)=="string" and valor:match("^[1-4]%-[1-4]$") then
    if g.blason==valor then return false end
    g.blason=valor
    return true
  end
  if valor==id or not g.miembros[valor] then return false end
  if op=="gremio_ascender" and not g.oficiales[valor] then
    g.oficiales[valor]=true
  elseif op=="gremio_degradar" and g.oficiales[valor] then
    g.oficiales[valor]=nil
  elseif op=="gremio_transferir" and g.oficiales[valor] then
    g.lider=valor
    g.oficiales[valor]=nil
    g.oficiales[id]=true
  else
    return false
  end
  return true
end

function G.retirar(g,id)
  g.miembros[id]=nil
  if g.oficiales then g.oficiales[id]=nil end
  if g.lider==id then
    local candidatos={}
    for uid in pairs(g.miembros) do candidatos[#candidatos+1]=uid end
    table.sort(candidatos,function(a,b)
      local x,y=G.rango(g,a),G.rango(g,b)
      if x~=y then return x=="Oficial" end
      return a<b
    end)
    g.lider=candidatos[1]
    if g.lider and g.oficiales then g.oficiales[g.lider]=nil end
  end
  return next(g.miembros)
end

-- Solo se llama desde la liquidación de una mazmorra del servidor.
function G.victoria(g,id,ahora)
  if not g.miembros[id] then return end
  local c=preparar(g,ahora)
  local nuevo=not c.aportes[id]
  c.aportes[id]=(c.aportes[id] or 0)+1
  c.victorias=c.victorias+1
  if nuevo then c.personas=c.personas+1 end
  g.renombre=g.renombre+25
  for _,m in ipairs(metas) do
    if (m.tipo=="victorias" or nuevo) and c[m.tipo]==m.meta then
      g.renombre=g.renombre+m.xp
    end
  end
end

function G.vista(g,jugadores,ahora)
  local c=preparar(g,ahora)
  local miembros,misiones={},{}
  for uid,nombre in pairs(g.miembros) do
    local j=jugadores[uid]
    miembros[#miembros+1]={id=uid,nombre=nombre,aqui=j~=nil and j.gremio==g.nombre,
      rango=G.rango(g,uid),aporte=c.aportes[uid] or 0}
  end
  table.sort(miembros,function(a,b)
    if a.aporte~=b.aporte then return a.aporte>b.aporte end
    if a.nombre~=b.nombre then return a.nombre<b.nombre end
    return a.id<b.id
  end)
  for i,m in ipairs(metas) do
    misiones[i]={titulo=m.titulo,tipo=m.tipo,xp=m.xp,meta=m.meta,valor=c[m.tipo]}
  end
  return {sede=true,revision_banco=g.banco and g.banco.revision or 0,
    fondos=g.banco and (g.banco.oro>0 or next(g.banco.materiales)~=nil) or false,nombre=g.nombre,lider=g.lider,bando=g.bando,blason=g.blason,miembros=miembros,
    nivel=1+math.floor(g.renombre/500),renombre=g.renombre,meta=500,misiones=misiones,
    restantes=(c.semana+1)*SEMANA-259200-ahora}
end
return G
