-- Instancias sociales dentro de la partida del mundo. Solo j.sede guarda posición
-- temporal. Los guardados, incluso al perder conexión, siguen usando j.x/y/z.
local planos=require("planos_sede")
local S={}
local function permitido(g,j,id)
  return g and g.nombre==j.gremio and g.bando==j.bando and g.miembros[id]==j.nombre
end

function S.libre(plano,x,z)
  for _,c in ipairs(plano) do
    if x>c[1]-0.41 and x<c[3]+0.41 and z>c[2]-0.41 and z<c[4]+0.41 then return false end
  end
  return true
end

local function salir(j,emit,motivo)
  j.sede=nil
  emit({j.presencia},{op="salida",aviso=motivo,x=j.x,y=j.y,z=j.z})
end

function S.accion(s,id,d,leer,emit,cola)
  local j=s.jugadores[id]
  local v=j.sede
  if d.op=="salir" then
    if v then salir(j,emit,"") end
    return
  end
  if d.op=="andar" then
    if not v or type(d.x)~="number" or type(d.z)~="number" or
      not (math.abs(d.x)<=1.01 and math.abs(d.z)<=1.01) then return end
    local k=math.max(1,math.sqrt(d.x*d.x+d.z*d.z))
    v.dx,v.dz,v.ultimo=d.x/k,d.z/k,s.tick
    return
  end
  if d.op~="entrar" or v then return end
  local function negar(m)
    emit({j.presencia},{op="aviso",aviso=m})
  end
  if s.bg or j.ko~=0 or j.incursion or j.casa or j.vu or j.enfriamiento>0
    or (j.pendientes and next(j.pendientes)) or cola(s,id)~="" then
    return negar("Termina la actividad actual antes de entrar.")
  end
  local g=j.gremio and leer(j.gremio)
  if not permitido(g,j,id) then return negar("Necesitas pertenecer a un gremio.") end
  s.sedes=s.sedes or {}
  local sala=s.sedes[g.nombre]
  if not sala then
    local nivel=1+math.floor((g.renombre or 0)/500)
    sala={grado=nivel>=10 and 10 or (nivel>=5 and 5 or 1),bando=g.bando,blason=g.blason or
      (g.bando=="gatos" and "1-1" or "2-2"),firma=""}
    s.sedes[g.nombre]=sala
  end
  local usados={}
  for _,otro in pairs(s.jugadores) do
    if otro.sede and otro.sede.nombre==g.nombre then usados[otro.sede.lugar]=true end
  end
  local i=0
  while usados[i] do i=i+1 end
  if i>=50 then return negar("Fortaleza llena.") end
  local x=math.ceil((i%5)/2)*(i%5%2==1 and -1 or 1)
  j.sede={nombre=g.nombre,lugar=i,x=x,z=14.35-math.floor(i/5)*0.94,dx=0,dz=0,ultimo=s.tick,a=math.pi}
  j.m,j.cerca,j.cubierto=false,nil,nil
  sala.firma=""
end

function S.tick(s,leer,emit,equipo,tps)
  if not s.sedes then return end
  for nombre,sala in pairs(s.sedes) do
    local ids,para,lista={},{},{}
    local revisar=s.tick%(2*tps)==0
    local g=revisar and leer(nombre)
    if g and g.blason then sala.blason=g.blason end
    for id,j in pairs(s.jugadores) do
      local v=j.sede
      if v and v.nombre==nombre then
        if j.gremio~=nombre or (revisar and not permitido(g,j,id)) then
          salir(j,emit,"Ya no perteneces a este gremio.")
        else
          ids[#ids+1]=id
          para[#para+1]=j.presencia
        end
      end
    end
    if #ids==0 then
      s.sedes[nombre]=nil
    else
      table.sort(ids)
      local firma=table.concat(ids,"/")..":"..sala.blason
      local completa=firma~=sala.firma
      sala.firma=firma
      local plano=planos[sala.bando..sala.grado]
      local cambio=false
      for _,id in ipairs(ids) do
        local j=s.jugadores[id]
        local v=j.sede
        if s.tick-v.ultimo>=math.ceil(tps*0.35) then v.dx,v.dz=0,0 end
        local x,z=v.x,v.z
        local paso=5/tps
        if S.libre(plano,x+paso*v.dx,z) then v.x=x+paso*v.dx end
        if S.libre(plano,v.x,z+paso*v.dz) then v.z=z+paso*v.dz end
        local m=v.x~=x or v.z~=z
        if m then v.a=math.atan2 and math.atan2(v.dx,v.dz) or math.atan(v.dx,v.dz) end
        cambio=cambio or m or v.m~=m
        v.m=m
        local p={x=v.x,z=v.z,m=m,a=v.a}
        if completa then
          p.id,p.nombre,p.raza,p.sexo,p.clase=id,j.nombre,j.raza,j.sexo,(j.progreso or {}).clase
          p.ojos,p.boca,p.tonos,p.eq=j.ojos,j.boca,j.tonos,equipo(j.progreso)
        end
        lista[#lista+1]=p
      end
      if completa or cambio or s.tick%tps==0 then
        emit(para,{op=completa and "sala" or "paso",nombre=nombre,bando=sala.bando,
          grado=sala.grado,blason=sala.blason,lista=lista})
      end
    end
  end
end
return S
