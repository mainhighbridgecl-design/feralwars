-- Desafíos cooperativos por grupo dentro de la partida de mundo.
-- Los índices de puertas y puestos son de base uno; nunca se aceptan premios del cliente.
local A = {}
local RESERVA_SEGUNDOS = 45
local function cerca(j,p,r)
  return p and j.x and j.z and (j.x-p.x)^2+(j.z-p.z)^2 <= r*r
end
local function contar(t)
  local n=0
  for _ in pairs(t) do n=n+1 end
  return n
end
local function clave(id,j)
  return j.party or ("solo/"..id)
end
function A.crear(c,tps,tipos)
  local api={}
  local function datos(s)
    s.aventura=s.aventura or {grupos={},torres={},esperas={}}
    return s.aventura
  end
  -- Las esperas pertenecen a la partida, sobreviven al cambio de conexión.
  local function esperar(a,id,clave_hasta,tick)
    local e=a.esperas[id] or {}
    e[clave_hasta]=tick
    a.esperas[id]=e
  end
  local function iniciar(a,g,n,tick)
    local tipo=c.puertas[g.puerta].salas[n]
    local ficha=assert(tipos[tipo],tipo)
    a.gen=(a.gen or 0)+1
    g.gen,g.sala,g.hp,g.maximo=a.gen,n,ficha.vida,ficha.vida
    g.x,g.z,g.velocidad,g.mov=g.cx,-1027,ficha.velocidad or 3,tick
    g.ultimo=tick
  end
  local function avisar(s,g,emit)
    local actual=s.jugadores[g.dueno]
    if not g.miembros[g.dueno] or not actual or actual.incursion~=g.clave then
      for uid in pairs(g.miembros) do
        local candidato=s.jugadores[uid]
        if candidato and candidato.incursion==g.clave then g.dueno=uid; break end
      end
    end
    for uid in pairs(g.miembros) do
      local j=s.jugadores[uid]
      if j and j.incursion==g.clave then
        emit(j,{version=2,puerta=g.puerta,sala=g.sala,hp=g.hp,maximo=g.maximo,
          expedicion=g.expedicion,gen=g.gen,cx=g.cx,x=g.x,z=g.z,local_ai=uid==g.dueno,activos=contar(g.miembros)})
      end
    end
  end
  local function situar(j,g)
    j.x,j.y,j.z=g.cx,32,-1020
  end
  -- Cada grupo tiene coordenadas separadas. Nunca se guardan en el personaje.
  function api.movimiento(s,j,d)
    if not j.incursion then return d.z>-900 end
    local g=datos(s).grupos[j.incursion]
    return g and math.abs(d.x-g.cx)<=12 and math.abs(d.z+1024)<=12 and d.y>=30 and d.y<=46
  end
  -- La reserva pertenece a esta partida y a esta expedición. Los ausentes
  -- no cuentan como activos, no dirigen al rival y no cobran premios.
  function api.desconectar(s,id)
    local j=s.jugadores[id]
    if not j or not j.incursion or s.bg then return end
    local g=datos(s).grupos[j.incursion]
    if not g or not g.miembros[id] then return end
    if j.ko==0 and clave(id,j)==g.clave then
      g.reservas[id]={hasta=s.tick+RESERVA_SEGUNDOS*tps,aporte=g.miembros[id],
        nombre=j.nombre,raza=j.raza,bando=j.bando}
    end
    g.miembros[id]=nil
  end
  local function limpiar(g,tick)
    for uid,r in pairs(g.reservas) do
      if tick>=r.hasta then g.reservas[uid]=nil end
    end
    return not next(g.miembros) and not next(g.reservas)
  end
  local function salir(s,id,emit)
    local j=s.jugadores[id]
    if not j or not j.incursion then return end
    local a=datos(s)
    local g=a.grupos[j.incursion]
    if g then
      g.miembros[id]=nil
      if limpiar(g,s.tick) then a.grupos[j.incursion]=nil else avisar(s,g,emit) end
    end
    if j.casa then j.x,j.y,j.z=j.casa.x,j.casa.y,j.casa.z end
    j.incursion,j.casa=nil,nil
    emit(j,{salida=true})
  end
  function api.accion(s,id,d,emit,premio,limite)
    local j=s.jugadores[id]
    if not j or s.bg then return end
    if d.op=="salir" then salir(s,id,emit); return end
    if j.ko~=0 or not j.x then return end
    local a=datos(s)
    local k=clave(id,j)
    local g=a.grupos[k]
    local function aviso(t) emit(j,{aviso=t}) end
    if g and limpiar(g,s.tick) then a.grupos[k]=nil; g=nil end
    if d.op=="reanudar" then
      if j.incursion then return end
      local r=g and g.reservas[id]
      if not r or d.version~=2 or d.expedicion~=g.expedicion or r.nombre~=j.nombre
          or r.raza~=j.raza or r.bando~=j.bando or s.tick-g.ultimo>180*tps then
        return aviso("La expedición ya no está disponible.")
      end
      g.reservas[id]=nil
      g.miembros[id]=r.aporte
      j.casa={x=j.x,y=j.y,z=j.z}
      j.incursion=k
      j.cerca=nil
      situar(j,g)
      avisar(s,g,emit)
      return
    end
    if d.op=="entrar" then
      if d.version~=2 then return aviso("Actualiza el juego para entrar en tiempo real.") end
      local p=c.puertas[d.i]
      if j.incursion then return end
      -- La boca de la bóveda está delante de su centro original del mapa.
      local radio=p and p.estilo=="cueva" and 14 or 11
      if not cerca(j,p,radio) then return aviso("Acércate a la entrada.") end
      if j.progreso.nivel<p.nivel then return aviso("Necesitas nivel "..p.nivel) end
      if ((a.esperas[id] or {}).descanso or 0)>s.tick then return aviso("Descansa antes de volver a entrar.") end
      if not g then
        local cx=-1024
        local usados={}
        for _,otro in pairs(a.grupos) do usados[otro.cx]=true end
        while usados[cx] do cx=cx-64 end
        g={puerta=d.i,clave=k,cx=cx,miembros={},reservas={},dueno=id}
        iniciar(a,g,1,s.tick)
        g.expedicion=g.gen
        a.grupos[k]=g
      end
      if g.puerta~=d.i or g.sala>1 then return aviso("Tu grupo ya tiene una expedición.") end
      j.casa={x=j.x,y=j.y,z=j.z}
      j.incursion=k
      j.cerca=nil
      situar(j,g)
      g.reservas[id]=nil
      g.miembros[id]={golpes=0,seq=0}
      avisar(s,g,emit)
      return
    end
    if d.op=="puesto" and not j.incursion then
      local p=c.puestos[d.i]
      if not cerca(j,p,12) then return end
      if p.tipo=="mercader" then
        if (j.oro or 0)<12 then return aviso("Necesitas 12 de oro.") end
        if s.hora and (s.hora<6 or s.hora>=22) then return aviso("El mercader descansa.") end
        j.oro=j.oro-12
        if not premio(j,"pocion_1",false) then j.oro=j.oro+12 end
      elseif p.tipo=="recurso" then
        if ((a.esperas[id] or {})[d.i] or 0)>s.tick then return aviso("Este recurso se está regenerando.") end
        if premio(j,p.item,false) then esperar(a,id,d.i,s.tick+120*tps) end
      end
      return
    end
    if not g or j.incursion~=k or not g.miembros[id] or d.gen~=g.gen then return end
    if d.op=="posicion" and g.dueno==id then
      if type(d.x)~="number" or type(d.z)~="number" or g.mov>=s.tick then return end
      local paso=g.velocidad*1.8*math.min(1,(s.tick-g.mov)/tps)+0.6
      if math.abs(d.x-g.cx)<=12 and math.abs(d.z+1024)<=12 and cerca(d,g,paso) then
        g.x,g.z,g.mov=d.x,d.z,s.tick
      end
      return
    end
    if d.op~="impacto" or not cerca(j,g,22) then return end
    local m=g.miembros[id]
    if type(d.seq)~="number" or d.seq<=m.seq or d.seq~=math.floor(d.seq) then return end
    if type(d.dano)~="number" or not (d.dano>=1 and d.dano<=(limite or 0)) then return end
    if m.tick~=s.tick then m.tick,m.n=s.tick,0 end
    if m.n>=16 then return end
    m.n,m.seq,m.golpes=m.n+1,d.seq,m.golpes+1
    g.hp=math.max(0,g.hp-math.floor(d.dano))
    g.ultimo=s.tick
    if g.hp>0 then return end
    avisar(s,g,emit)
    if g.sala<3 then
      iniciar(a,g,g.sala+1,s.tick)
      for uid in pairs(g.miembros) do
        local otro=s.jugadores[uid]
        if otro and otro.incursion==k then situar(otro,g) end
      end
      avisar(s,g,emit)
      return
    end
    a.grupos[k]=nil
    for uid,aporte in pairs(g.miembros) do
      local otro=s.jugadores[uid]
      if otro and otro.incursion==k then
        if aporte.golpes>0 and otro.ko==0 and clave(uid,otro)==k then
          esperar(a,uid,"descanso",s.tick+tps*120)
          premio(otro,g.puerta,true)
        end
        salir(s,uid,emit)
      end
    end
  end
  function api.tick(s,emit,ahora)
    if s.bg then return end
    local a=datos(s)
    if s.tick%2==0 then
      for _,g in pairs(a.grupos) do avisar(s,g,emit) end
    end
    if s.tick%tps~=0 then return end
    if s.tick%(tps*10)==0 then
      for uid,e in pairs(a.esperas) do
        for key,hasta in pairs(e) do
          if hasta<=s.tick then e[key]=nil end
        end
        if not next(e) then a.esperas[uid]=nil end
      end
    end
    local tramo=math.floor(ahora/240)
    local estacion=math.floor(ahora/16800)%4+1
    local horas=({12,14,9,10})[estacion]
    local hora=(ahora/100+6)%24
    s.hora=hora
    s.sucesos={}
    for i,p in ipairs(c.sucesos or {}) do
      local vigente
      if p.clima=="noche" then
        vigente=math.abs(hora-12)>horas/2
      else
        vigente=(tramo+i)%3==0
      end
      s.sucesos[i]=vigente
    end
    for k,g in pairs(a.grupos) do
      for uid in pairs(g.miembros) do
        local j=s.jugadores[uid]
        if not j or j.incursion~=k then g.miembros[uid]=nil
        elseif j.ko~=0 or clave(uid,j)~=k or s.tick-g.ultimo>180*tps then
          salir(s,uid,emit)
        end
      end
      if limpiar(g,s.tick) then a.grupos[k]=nil end
    end
    for i,p in ipairs(c.puestos) do
      if p.tipo=="torre" then
        local t=a.torres[i] or {dueno="",avance=0}
        a.torres[i]=t
        local gatos,perros=false,false
        for _,j in pairs(s.jugadores) do
          if not j.sede and j.ko==0 and not j.vu and cerca(j,p,7) then
            if j.bando=="gatos" then gatos=true else perros=true end
          end
        end
        if gatos~=perros then
          t.avance=math.min(15,math.max(-15,t.avance+(gatos and 1 or -1)))
          if t.avance==15 then t.dueno="gatos" elseif t.avance==-15 then t.dueno="perros" elseif t.avance==0 then t.dueno="" end
        end
        t.disputa=gatos and perros
      end
    end
    for _,j in pairs(s.jugadores) do
      if j.aventura_activa then
        local cercanas={}
        for i,t in pairs(a.torres) do
          if cerca(j,c.puestos[i],60) or s.tick%(tps*10)==0 then
            cercanas[#cercanas+1]={i=i,dueno=t.dueno,avance=t.avance,disputa=t.disputa}
          end
        end
        if #cercanas>0 or s.tick%(tps*5)==0 then emit(j,{version=2,torres=cercanas,utc=ahora,sucesos=s.sucesos}) end
      end
    end
  end
  return api
end
return A
