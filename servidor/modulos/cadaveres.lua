-- Botín efímero del mundo. Las tiradas pertenecen a la derrota, no al registro.
local C = {}
local function cerca(j,c,r)
  return j.x and j.z and (j.x-c.x)^2+(j.z-c.z)^2<=r*r
end
local function elegible(j)
  return j and j.ko==0 and not j.sede and not j.incursion and not j.santuario
end
local function propietario(j)
  return j.presencia and j.presencia.user_id .. ":" .. j.nombre
end
function C.crear(ticks)
  local api={}
  local duracion=30*ticks
  function api.depositar(st,j,f,cosas)
    local dueno=propietario(j)
    if not dueno or #cosas==0 then return end
    st.cadaveres=st.cadaveres or {}
    local id=tostring(f.i)..":"..tostring(f.gen)
    local c=st.cadaveres[id]
    if not c then
      c={id=id,i=f.i,gen=f.gen,tipo=f.tipo,x=f.x,z=f.z,vence=st.tick+duracion,disponible=st.tick+ticks*2,duenos={}}
      st.cadaveres[id]=c
    end
    if not c.duenos[dueno] then c.duenos[dueno]=cosas end
  end
  function api.limpiar(st)
    for id,c in pairs(st.cadaveres or {}) do
      if st.tick>=c.vence or not next(c.duenos) then st.cadaveres[id]=nil end
    end
  end
  function api.vista(st,j)
    local lista={}
    if not elegible(j) then return lista end
    local dueno=propietario(j)
    for _,c in pairs(st.cadaveres or {}) do
      if st.tick<c.vence and cerca(j,c,46) then
        local cosas=c.duenos[dueno]
        lista[#lista+1]={id=c.id,i=c.i,gen=c.gen,tipo=c.tipo,x=c.x,z=c.z,segundos=math.ceil((c.vence-st.tick)/ticks),
          propio=cosas~=nil,cosas=cosas or {}}
      end
    end
    table.sort(lista,function(a,b) return a.id<b.id end)
    return lista
  end
  -- Solo el servidor puede ejecutar la entrega. La función entrega devuelve lo que no cupo.
  function api.recoger(st,j,id,auto,entregar)
    if not elegible(j) or type(id)~="string" then return false,"No puedes registrar ahora" end
    local c=(st.cadaveres or {})[id]
    local dueno=propietario(j)
    if not c or st.tick>=c.vence or not dueno or not c.duenos[dueno] then return false,"Este botín no te pertenece o expiró" end
    if not cerca(j,c,auto and 10 or 5) then return false,"Acércate al cadáver" end
    if auto and (not j.mascota_recolecta or st.tick<c.disponible) then return false end
    local restante=entregar(j,c.duenos[dueno])
    if #restante>0 then c.duenos[dueno]=restante else c.duenos[dueno]=nil end
    api.limpiar(st)
    return true,#restante>0 and "Quedan objetos: bolsa llena" or nil
  end
  function api.objetivo(st,j)
    if not elegible(j) or not j.mascota_recolecta then return nil end
    local dueno=propietario(j)
    local mejor,dist=nil,101
    for id,c in pairs(st.cadaveres or {}) do
      if st.tick<c.vence and st.tick>=c.disponible and c.duenos[dueno] and cerca(j,c,10) then
        local d=(j.x-c.x)^2+(j.z-c.z)^2
        if d<dist or (d==dist and id<(mejor or id)) then mejor,dist=id,d end
      end
    end
    return mejor
  end
  return api
end
return C
