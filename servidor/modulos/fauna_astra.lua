-- Nakama, Lua 5.1. Estado por partida, sin escrituras en el catálogo.
-- 70 saludo/área, 71 daño solicitado, 72 instantánea, 73 recompensa confirmada.
-- El servidor arbitra vida y reaparición. El cliente designado simula el
-- desplazamiento con la malla de colisiones de Godot y el ataque contra sí mismo.
local F = {}
local function distancia(a,b)
  return (a.x-b.x)^2 + (a.z-b.z)^2
end

function F.crear(indice, extra, fichas, ticks, eventos)
  local tipos, puntos = {}, {}
  for _,d in ipairs(fichas.monstruos or {}) do tipos[d.id] = d end
  for _,fuente in ipairs({indice,extra}) do
    for _,p in ipairs(fuente.monstruos or {}) do
      if tipos[p.tipo] then puntos[#puntos+1] = p end
    end
  end
  local base = #puntos
  for _,p in ipairs(eventos or {}) do
    if tipos[p.tipo] then puntos[#puntos+1]=p end
  end
  local function activo(st,i)
    return i < base or (st.sucesos and st.sucesos[i-base+1])
  end
  local api = {}
  function api.recibir(st, id, j, op, d, limite, premiar)
    if st.bg or not j.x or not j.z then return end
    st.fauna = st.fauna or {}
    local t = st.tick
    if op == 70 then
      if d.v ~= 1 or d.n ~= #puntos or type(d.zona) ~= "table" then return end
      if j.consulta and t <= j.consulta then return end
      j.consulta, j.cerca = t, {}
      for k,entrada in ipairs(d.zona) do
        if k > 128 then break end
        if type(entrada) == "table" and type(entrada.i) == "number" then
          local i = entrada.i
          local p = puntos[i+1]
          if p and activo(st,i) and entrada.tipo == p.tipo and distancia(j,p) <= 60^2 then
            local f = st.fauna[i]
            local datos = tipos[p.tipo]
            if not f or (f.renace and t >= f.renace) then
              f = {x=p.x,z=p.z,hp=datos.vida*(i>=base and 2 or 1),gen=t,ultimo=t}
              st.fauna[i] = f
            end
            f.ultimo = t
            j.cerca[i] = true
            if f.hp > 0 then
              local anterior = st.jugadores[f.dueno]
              if not anterior or not anterior.cerca or not anterior.cerca[i] or
                  anterior.consulta < t-ticks or anterior.ko > 0 or
                  (distancia(j,f)+9 < distancia(anterior,f) and t > (f.foco or 0)) then
                if j.ko == 0 then f.dueno = id end
              end
              if f.dueno == id and entrada.gen == f.gen and type(entrada.x) == "number"
                  and type(entrada.z) == "number" and distancia(entrada,p) <= 18^2 then
                local paso = (datos.velocidad or 3) * 1.8 * math.min(1,(t-(f.mov or t-2))/ticks) + 0.45
                if distancia(entrada,f) <= paso^2 then
                  f.x, f.z, f.mov = entrada.x, entrada.z, t
                end
              end
            end
          end
        end
      end
    elseif op == 71 and j.cerca and j.cerca[d.i] and j.ko == 0 and j.consulta >= t-ticks then
      local f = st.fauna[d.i]
      if not f or not activo(st,d.i) or f.gen ~= d.gen or f.hp <= 0 or distancia(j,f) > 22^2 then return end
      if type(d.dano) ~= "number" or not (d.dano >= 1 and d.dano <= limite) then return end
      if j.ventana ~= t then j.ventana, j.golpes_fauna = t, 0 end
      if j.golpes_fauna >= 16 then return end
      j.golpes_fauna = j.golpes_fauna+1
      f.hp = math.max(0, f.hp-math.floor(d.dano))
      f.dueno, f.foco, f.ultimo = id, t+ticks*3, t
      if f.hp == 0 then
        local tipo = puntos[d.i+1].tipo
        f.renace = t + tipos[tipo].reaparece*ticks
        premiar(tipo,d.i,f.gen)
      end
    end
  end
  function api.actualizar(st,enviar)
    if not st.fauna or st.bg or st.tick%2 ~= 0 then return end
    for id,j in pairs(st.jugadores) do
      if j.cerca and j.consulta >= st.tick-ticks then
        local lista = {}
        for i in pairs(j.cerca) do
          local f = st.fauna[i]
          if f and activo(st,i) and (not f.renace or f.renace > st.tick) then
            lista[#lista+1] = {i=i,gen=f.gen,hp=f.hp,x=f.x,z=f.z,local_ai=f.dueno==id,
              espera=math.max(0,((f.renace or 0)-st.tick)/ticks)}
          end
        end
        enviar(j,{v=1,t=st.tick,lista=lista})
      end
    end
    if st.tick%ticks == 0 then
      for i,f in pairs(st.fauna) do
        if (f.renace and st.tick>=f.renace) or (not f.renace and st.tick-f.ultimo>ticks*20) then
          st.fauna[i]=nil
        end
      end
    end
  end
  return api
end
return F
