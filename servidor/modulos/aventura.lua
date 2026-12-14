-- Desafíos cooperativos por grupo dentro de la partida de mundo.
-- Los índices de puertas y puestos son de base uno; nunca se aceptan premios del cliente.
local A = {}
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
function A.crear(c,tps)
  local api={}
  local function datos(s)
    s.aventura=s.aventura or {grupos={},torres={}}
    return s.aventura
  end
  local function vista(g)
    return {puerta=g.puerta,sala=g.sala,hp=g.hp,maximo=g.maximo,grupo=g.vida,
      turnos=g.turnos,activos=contar(g.miembros),fin=g.fin,accion=g.accion}
  end
  local function avisar(s,g,emit)
    for uid in pairs(g.miembros) do
      local j=s.jugadores[uid]
      if j then emit(j,vista(g)) end
    end
  end
  local function salir(s,id,emit)
    local j=s.jugadores[id]
    if not j or not j.incursion then return end
    local a=datos(s)
    local g=a.grupos[j.incursion]
    if g then
      g.miembros[id]=nil
      if next(g.miembros) then avisar(s,g,emit) else a.grupos[j.incursion]=nil end
    end
    j.incursion=nil
    emit(j,{salida=true})
  end
  function api.accion(s,id,d,emit,premio)
    local j=s.jugadores[id]
    if not j or s.bg then return end
    if d.op=="salir" then salir(s,id,emit); return end
    if j.ko~=0 or not j.x then return end
    local a=datos(s)
    local k=clave(id,j)
    local g=a.grupos[k]
    local function aviso(t) emit(j,{aviso=t}) end
    if d.op=="entrar" then
      local p=c.puertas[d.i]
      if not cerca(j,p,11) or j.incursion then return end
      if j.progreso.nivel<p.nivel then return aviso("Necesitas nivel "..p.nivel) end
      if (j.descanso or 0)>s.tick then return aviso("Descansa antes de volver a entrar.") end
      if not g then
        g={puerta=d.i,sala=1,vida=100,hp=100,maximo=100,turnos=0,miembros={},ultimo=s.tick}
        a.grupos[k]=g
      end
      if g.puerta~=d.i or g.fin or g.sala>1 then return aviso("Tu grupo ya tiene una expedición.") end
      j.incursion=k
      g.miembros[id]=0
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
        j.extraido=j.extraido or {}
        if (j.extraido[d.i] or 0)>s.tick then return aviso("Este recurso se está regenerando.") end
        if premio(j,p.item,false) then j.extraido[d.i]=s.tick+120*tps end
      end
      return
    end
    if not g or g.fin or j.incursion~=k or not g.miembros[id] or not cerca(j,c.puertas[g.puerta],12) then return end
    if d.op~="atacar" and d.op~="guardia" and d.op~="curar" then return end
    if (j.mov_raid or 0)>s.tick or d.turnos~=g.turnos then return end
    j.mov_raid=s.tick+tps
    g.ultimo=s.tick
    g.miembros[id]=g.miembros[id]+1
    local fuerte=(g.turnos%3==2)
    local golpe=d.op=="atacar" and 34 or (d.op=="guardia" and 14 or 0)
    local contra=fuerte and 35 or 9
    if d.op=="curar" then g.vida=math.min(100,g.vida+34) end
    if d.op=="guardia" then contra=0 end
    g.hp=math.max(0,g.hp-golpe)
    g.turnos=g.turnos+1
    g.accion=j.nombre.." · "..d.op
    if g.hp==0 then
      if g.sala==3 then
        g.fin="victoria"
        for uid,n in pairs(g.miembros) do
          local m=s.jugadores[uid]
          if n>0 and m and m.ko==0 and clave(uid,m)==k and cerca(m,c.puertas[g.puerta],12) then
            m.descanso=s.tick+tps*120
            premio(m,g.puerta,true)
          end
        end
      else
        g.sala=g.sala+1
        g.maximo=60+40*g.sala
        g.hp=g.maximo
        g.vida=math.min(100,g.vida+22)
      end
    else
      g.vida=math.max(0,g.vida-contra)
      if g.vida==0 then g.fin="derrota" end
    end
    avisar(s,g,emit)
  end
  function api.tick(s,emit,ahora)
    if s.bg or s.tick%tps~=0 then return end
    local a=datos(s)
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
        elseif j.ko~=0 or clave(uid,j)~=k or s.tick-g.ultimo>90*tps or not cerca(j,c.puertas[g.puerta],12) then
          salir(s,uid,emit)
        end
      end
      if not next(g.miembros) then a.grupos[k]=nil end
    end
    for i,p in ipairs(c.puestos) do
      if p.tipo=="torre" then
        local t=a.torres[i] or {dueno="",avance=0}
        a.torres[i]=t
        local gatos,perros=false,false
        for _,j in pairs(s.jugadores) do
          if j.ko==0 and not j.vu and cerca(j,p,7) then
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
        if #cercanas>0 or s.tick%(tps*5)==0 then emit(j,{torres=cercanas,utc=ahora,sucesos=s.sucesos}) end
      end
    end
  end
  return api
end
return A
