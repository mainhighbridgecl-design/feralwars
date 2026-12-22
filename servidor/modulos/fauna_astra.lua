-- Nakama, Lua 5.1. Estado por partida, sin escrituras en el catálogo.
-- 70 saludo/área, 71 daño solicitado, 72 instantánea, 73 recompensa confirmada,
-- 77 daño que el monstruo le hizo al cliente designado (para "quién aguantó más").
-- El servidor arbitra vida y reaparición. El cliente designado simula el
-- desplazamiento con la malla de colisiones de Godot y el ataque contra sí mismo.
--
-- Reparto (F.repartir): el servidor anota por monstruo quién pegó primero, quién dio el último golpe y, por
-- jugador, el daño que le hizo (d), el daño que aguantó de él (r) y lo que curó mientras peleaban (c).
--   normal:   todo (experiencia y botín) para el primero que le pegó; la party la reparte gatos_vs_perros.lua.
--   minijefe: botín para el que hizo más daño, el que aguantó más y el que dio el último golpe; experiencia
--             para todos los que participaron.
--   jefe:     botín para top daño, top defensa (el que aguantó más), top curación, primer golpe, último golpe y
--             uno al azar entre el resto de los que participaron; experiencia para todos los que participaron.
-- Un jugador con varios puestos recibe un solo botín (el reparto elige a quién, no multiplica el botín).
local F = {}
local function distancia(a,b)
  return (a.x-b.x)^2 + (a.z-b.z)^2
end

-- Jugador que más tiene de una cuenta (d, r o c), más de 0; empate: el que entró antes a la pelea.
local function top(part, campo, presente)
  local mejor, valor, orden = nil, 0, math.huge
  for id, p in pairs(part) do
    local v = p[campo] or 0
    if presente(id) and v > 0 and (v > valor or (v == valor and p.n < orden)) then
      mejor, valor, orden = id, v, p.n
    end
  end
  return mejor
end

-- Quién se lleva qué al caer el monstruo. f: {part = {id = {d, r, c, n}}, primero, ultimo_golpe};
-- presente(id): si sigue en la partida; azar(n): número de 1 a n.
-- Devuelve {rango, ganador, ultimo, exp = {id = true}, botin = {id = {puestos}}}.
function F.repartir(rango, f, presente, azar)
  local part = f.part or {}
  local r = { rango = rango, ultimo = f.ultimo_golpe, exp = {}, botin = {} }
  local function dar(id, puesto)
    if id and presente(id) then
      r.botin[id] = r.botin[id] or {}
      table.insert(r.botin[id], puesto)
    end
  end
  if rango ~= "minijefe" and rango ~= "jefe" then
    local g = f.primero
    if not g or not presente(g) then g = f.ultimo_golpe end
    if g and presente(g) then
      r.ganador = g
      r.exp[g] = true
      dar(g, "primer_golpe")
    end
    return r
  end
  local ids = {}
  for id, p in pairs(part) do
    if presente(id) then
      r.exp[id] = true
      ids[#ids + 1] = id
    end
  end
  table.sort(ids, function(a, b) return part[a].n < part[b].n end)
  dar(top(part, "d", presente), "mas_danio")
  dar(top(part, "r", presente), "mas_aguante")
  if rango == "jefe" then
    dar(top(part, "c", presente), "mas_curacion")
    dar(f.primero, "primer_golpe")
  end
  dar(f.ultimo_golpe, "ultimo_golpe")
  if rango == "jefe" then
    local resto = {}
    for _, id in ipairs(ids) do
      if not r.botin[id] then resto[#resto + 1] = id end
    end
    if #resto > 0 then dar(resto[azar(#resto)], "al_azar") end
  end
  return r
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
  -- como el cliente (monstruos.gd): los de un suceso de clima son jefes ("Nocturno" / "Guardián")
  local function rango_de(i)
    local p = puntos[i+1]
    if p.clima then return "jefe" end
    return tipos[p.tipo].rango or "normal"
  end
  local function participante(f, id)
    f.part = f.part or {}
    local p = f.part[id]
    if not p then
      f.n_part = (f.n_part or 0) + 1
      p = { d = 0, r = 0, c = 0, n = f.n_part }
      f.part[id] = p
    end
    return p
  end
  local api = { rango_de = rango_de }
  function api.recibir(st, id, j, op, d, limite, premiar, registrar_normal)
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
                -- "impulso": lo más rápido que van los que saltan o embisten (León del Alba); los demás, según su velocidad
                local rapidez = math.max((datos.velocidad or 3) * 1.8, datos.impulso or 0)
                local paso = rapidez * math.min(1,(t-(f.mov or t-2))/ticks) + 0.45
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
      local quita = math.min(f.hp, math.floor(d.dano))
      f.hp = f.hp - quita
      f.dueno, f.foco, f.ultimo = id, t+ticks*3, t
      local p = participante(f, id)
      p.d = p.d + quita
      if registrar_normal and rango_de(d.i) == "normal" then registrar_normal(j) end
      f.primero = f.primero or id
      if f.hp == 0 then
        local tipo = puntos[d.i+1].tipo
        f.renace = t + tipos[tipo].reaparece*ticks
        f.ultimo_golpe = id
        premiar(tipo,d.i,f.gen,F.repartir(rango_de(d.i), f, function(uid)
          return st.jugadores[uid] ~= nil
        end, math.random), f)
      end
    elseif op == 77 and j.cerca and j.cerca[d.i] and j.ko == 0 and j.consulta >= t-ticks then
      -- el monstruo le pegó (solo ataca al cliente que lo mueve): lo que aguantó, con tope y a su ritmo
      local f = st.fauna[d.i]
      if not f or not activo(st,d.i) or f.gen ~= d.gen or f.hp <= 0 or f.dueno ~= id or distancia(j,f) > 22^2 then
        return
      end
      local ficha = tipos[puntos[d.i+1].tipo]
      local tope = math.ceil((ficha.ataque or 0) * 1.15 * 2)
      if type(d.d) ~= "number" or not (d.d >= 1 and d.d <= tope) then return end
      f.aguante = f.aguante or {}
      local espera = math.max(1, math.floor((ficha.enfriamiento or 1) * ticks * 0.5))
      if f.aguante[id] and t - f.aguante[id] < espera then return end
      f.aguante[id] = t
      local p = participante(f, id)
      p.r = p.r + math.floor(d.d)
      if registrar_normal and rango_de(d.i) == "normal" then registrar_normal(j) end
    end
  end

  -- Curación que dio un jugador (a sí mismo o a un aliado) mientras pelea con minijefes o jefes cercanos.
  function api.curacion(st, id, j, cantidad, registrar_normal)
    if st.bg or not st.fauna or not j or not j.cerca or not j.x or not j.z or not (cantidad and cantidad > 0) then
      return
    end
    for i in pairs(j.cerca) do
      local f = st.fauna[i]
      if f and f.hp > 0 and f.part and next(f.part) and activo(st,i) and distancia(j,f) <= 30^2 then
        if rango_de(i) ~= "normal" then
          local p = participante(f, id)
          p.c = p.c + math.floor(cantidad)
        elseif registrar_normal and j.ko == 0 then
          -- Curar cuenta en la pelea normal solo para el participante o su party.
          local en_grupo = f.part[id] ~= nil
          if not en_grupo and j.party then
            for uid in pairs(f.part) do
              local miembro = st.jugadores[uid]
              if miembro and miembro.party == j.party then en_grupo = true break end
            end
          end
          if en_grupo then
            local p = participante(f, id)
            p.c = p.c + math.floor(cantidad)
            registrar_normal(j)
          end
        end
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
