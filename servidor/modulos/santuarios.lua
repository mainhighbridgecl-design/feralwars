--[[
Santuarios elementales: mazmorras de grupo al estilo de las del WoW, dentro de la partida del mundo.
Datos: juego/datos/santuarios.json (herramientas/santuarios.py). Cliente: juego3d/santuarios/.

- Se entra por un portal del Círculo de los Elementos (hay que estar a menos de CERCA_PORTAL de él), eligiendo
  la dificultad (normal, heroica, mítica: cada una pide más nivel). El grupo es la party (o uno solo) y entran
  hasta salas.max_grupo. Cada grupo tiene su propia sala, lejos del mapa (una copia privada).
- Tres jefes en orden, como en el WoW se camina de uno al siguiente: tres arenas en fila (hacia -z, cada salas.sep)
  unidas por dos pasillos. Fases: "jefe" (el jefe n en su arena) y "pasillo" (al caer el jefe n se abre la puerta
  del pasillo n, con sus esbirros; al caer todos aparece el jefe n + 1 y se abre su arena).
  La vida del jefe y de los esbirros la lleva el servidor: los golpes llegan con "impacto" (i = 0 el jefe, 1..n un
  esbirro) y un tope por golpe según los stats. El que mueve a los monstruos (dueño) manda sus posiciones, el golpe
  normal y los especiales del jefe, que se reenvían al resto (cada cliente se aplica a sí mismo el daño si quedó a
  su alcance). Los esbirros dan experiencia a todos los del grupo que están adentro.
- Al caer un jefe, todos los del grupo que están en la sala ganan su experiencia. El botín (oro, materiales del
  tramo y, en el último jefe, una pieza de equipo) se da una vez por semana por jefe y dificultad: queda anotado en
  el almacenamiento ("santuarios"/"botin" de cada jugador). La semana empieza el miércoles 12:00 UTC.

  cliente -> mundo (op 80)  {op = "bloqueos"}                 pide qué botín ya sacó esta semana
                            {op = "entrar", s, dif}           s = 1..6 (orden de santuarios.json)
                            {op = "salir"}
                            {op = "impacto", gen, i, dano, seq}  le pegó al jefe (i = 0) o al esbirro i
                            {op = "posicion", gen, l = {{i, x, z}}}  (el dueño) dónde están el jefe y los esbirros
                            {op = "especial", gen, k, x, z}   (el dueño) el jefe lanzó su ataque especial k
                            {op = "golpe", gen, i}            (el dueño) el jefe o un esbirro empezó su golpe: los demás
                                                              lo ven y se lo aplican si están a su alcance
  mundo -> uno (op 81)      {v = 1, s, dif, sala, fase, hp, maximo, gen, cx, cz, x, z, local_ai, miembros, fin,
                             esbirros = {{tipo, hp, maximo, x, z}}}   (sala = el jefe que toca o el pasillo tras él)
                            {aviso}  {salida = true}  {completo = true}
                            {botin = {textos}, jefe, bloqueado}  {especial = {k, x, z, gen}}  {golpe = {gen, i}}
                            {bloqueos = {"s|dif|n", ...}, fin_semana}
]]
local nk = require("nakama")

local S = {}
local CERCA_PORTAL = 7
local COLECCION, CLAVE = "santuarios", "botin"

function S.crear(c, tps)
  local api = {}
  local SALAS = c.salas
  local R = SALAS.radio

  local function semana(ahora)
    return math.floor((ahora - c.semana.desde) / c.semana.largo)
  end
  local function fin_semana(ahora)
    return c.semana.desde + (semana(ahora) + 1) * c.semana.largo
  end
  local function datos(s)
    s.santuarios = s.santuarios or { grupos = {} }
    return s.santuarios
  end
  local function contar(t)
    local n = 0
    for _ in pairs(t) do n = n + 1 end
    return n
  end
  local function clave(id, j)
    return j.party or ("solo/" .. id)
  end
  local function nivel_pedido(san, dif)
    return math.min(c.nivel_max or 80, san.nivel + (c.dificultades[dif].nivel or 0))
  end

  -- Botín de esta semana: se lee una vez por jugador y se guarda al ganar algo.
  local function botin_de(j, ahora)
    local sem = semana(ahora)
    if not j.santuario_botin then
      local b = nil
      local ok, r = pcall(nk.storage_read, { { collection = COLECCION, key = CLAVE, user_id = j.presencia.user_id } })
      if ok and r and r[1] and type(r[1].value) == "table" then b = r[1].value end
      j.santuario_botin = b or {}
    end
    local b = j.santuario_botin
    if b.semana ~= sem then
      b.semana, b.hechos = sem, {}
    end
    b.hechos = type(b.hechos) == "table" and b.hechos or {}
    return b
  end
  local function guardar_botin(j)
    pcall(nk.storage_write, { { collection = COLECCION, key = CLAVE, user_id = j.presencia.user_id,
      value = j.santuario_botin, permission_read = 1, permission_write = 0 } })
  end

  local function arena_z(g, n)
    return g.cz - (n - 1) * SALAS.sep
  end
  local function gente(g)
    return 1 + 0.5 * (math.max(1, contar(g.miembros)) - 1)
  end
  local function iniciar(g, n, tick)
    local san = c.santuarios[g.s]
    local jefe = san.jefes[n]
    local d = c.dificultades[g.dif]
    g.gen = (g.gen or 0) + 1
    g.sala, g.fase, g.esbirros = n, "jefe", nil
    g.maximo = math.floor(jefe.vida * d.vida * gente(g))
    g.hp = g.maximo
    g.x, g.z, g.mov = g.cx, arena_z(g, n) - 3, tick
    g.velocidad = jefe.velocidad or 2.5
    g.ultimo = tick
    g.especial = 0
    for _, m in pairs(g.miembros) do m.golpes = 0 end
  end
  -- el pasillo tras el jefe n: sus esbirros con la fuerza del santuario y la dificultad
  local function iniciar_pasillo(g, n, tick)
    local p = c.santuarios[g.s].pasillos[n]
    local d = c.dificultades[g.dif]
    g.gen = (g.gen or 0) + 1
    g.sala, g.fase = n, "pasillo"
    g.ultimo = tick
    g.esbirros = {}
    local vida = math.floor(p.vida * d.vida * gente(g))
    for k, e in ipairs(p.esbirros) do
      g.esbirros[k] = { tipo = e.tipo, hp = vida, maximo = vida, x = g.cx + e.x, z = g.cz + e.z, mov = tick }
    end
  end

  local function avisar(s, g, emit)
    local dueno = s.jugadores[g.dueno]
    if not g.miembros[g.dueno] or not dueno or dueno.santuario ~= g.clave or dueno.ko ~= 0 then
      g.dueno = nil
      for uid in pairs(g.miembros) do
        local o = s.jugadores[uid]
        if o and o.santuario == g.clave and o.ko == 0 then g.dueno = uid; break end
      end
    end
    local n = contar(g.miembros)
    for uid in pairs(g.miembros) do
      local j = s.jugadores[uid]
      if j and j.santuario == g.clave then
        local es = nil
        if g.esbirros then
          es = {}
          for k, e in ipairs(g.esbirros) do es[k] = { tipo = e.tipo, hp = e.hp, maximo = e.maximo, x = e.x, z = e.z } end
        end
        emit(j, { v = 1, s = g.s, dif = g.dif, sala = g.sala, fase = g.fase, hp = g.hp, maximo = g.maximo, gen = g.gen,
          cx = g.cx, cz = g.cz, x = g.x, z = g.z, local_ai = uid == g.dueno, miembros = n, esbirros = es,
          fin = g.fin and true or nil })
      end
    end
  end

  -- al entrar (o volver a entrar): al comienzo de donde va el grupo
  local function situar(j, g)
    if g.fase == "pasillo" then
      j.x, j.y, j.z = g.cx, SALAS.y, arena_z(g, g.sala) - R + 1
    else
      j.x, j.y, j.z = g.cx, SALAS.y, arena_z(g, g.sala) + R - 4
    end
  end
  -- dentro de las arenas y los pasillos (un rectángulo que los cubre a todos)
  local function adentro(g, x, z, margen)
    local n = #c.santuarios[g.s].jefes
    return math.abs(x - g.cx) <= R + margen and z <= g.cz + R + margen and z >= arena_z(g, n) - R - margen
  end

  local function salir(s, id, emit)
    local j = s.jugadores[id]
    if not j or not j.santuario then return end
    local a = datos(s)
    local g = a.grupos[j.santuario]
    if g then
      g.miembros[id] = nil
      if not next(g.miembros) then a.grupos[j.santuario] = nil else avisar(s, g, emit) end
    end
    if j.casa then j.x, j.y, j.z = j.casa.x, j.casa.y, j.casa.z end
    j.santuario, j.casa = nil, nil
    emit(j, { salida = true })
  end

  -- Dentro de la sala solo valen posiciones de la sala de su grupo.
  function api.movimiento(s, j, d)
    local g = datos(s).grupos[j.santuario]
    return g ~= nil and adentro(g, d.x, d.z, 1) and d.y >= SALAS.y - 2 and d.y <= SALAS.y + 16
  end

  function api.desconectar(s, id)
    local j = s.jugadores[id]
    if not j or not j.santuario then return end
    local a = datos(s)
    local g = a.grupos[j.santuario]
    if g then
      g.miembros[id] = nil
      if not next(g.miembros) then a.grupos[j.santuario] = nil end
    end
  end

  -- El jefe cayó: experiencia para todos los del grupo que están en la sala; botín si no lo sacaron esta semana.
  local function premiar_todos(s, g, emit, premiar, ahora)
    local san = c.santuarios[g.s]
    local jefe = san.jefes[g.sala]
    local d = c.dificultades[g.dif]
    for uid in pairs(g.miembros) do
      local j = s.jugadores[uid]
      if j and j.santuario == g.clave then
        local b = botin_de(j, ahora)
        local k = g.s .. "|" .. g.dif .. "|" .. g.sala
        local p = { exp = jefe.exp }
        local bloqueado = b.hechos[k] == true
        if not bloqueado then
          p.oro = math.floor(jefe.oro * (d.oro or 1))
          p.items = {}
          local mats = san.materiales
          p.items[mats[math.random(#mats)]] = d.materiales or 2
          if (d.esencia or 0) > 0 then p.items[san.esencia] = d.esencia end
          if jefe.ultimo then
            p.items[san.nucleo] = 1
            p.pieza = { tramo = san.tramo, rareza = d.rareza }
          end
          b.hechos[k] = true
          guardar_botin(j)
        end
        local textos = premiar(j, p)
        emit(j, { botin = textos, jefe = jefe.nombre, bloqueado = bloqueado })
      end
    end
  end

  function api.accion(s, id, d, emit, premiar, limite, ahora)
    local j = s.jugadores[id]
    if not j or s.bg then return end
    local a = datos(s)
    local function aviso(t) emit(j, { aviso = t }) end
    if d.op == "salir" then salir(s, id, emit); return end
    if d.op == "bloqueos" then
      local b = botin_de(j, ahora)
      local lista = {}
      for k in pairs(b.hechos) do lista[#lista + 1] = k end
      emit(j, { bloqueos = lista, fin_semana = fin_semana(ahora) })
      return
    end
    if j.ko ~= 0 or not j.x then return end
    if d.op == "entrar" then
      if j.santuario then return end
      local san = type(d.s) == "number" and c.santuarios[d.s]
      local dif = type(d.dif) == "string" and c.dificultades[d.dif] and d.dif
      if not san or not dif then return end
      if j.incursion or j.sede or j.casa or j.vu then return aviso("Termina lo que estás haciendo antes de entrar.") end
      local p = san.portal
      if (j.x - p.x) ^ 2 + (j.z - p.z) ^ 2 > CERCA_PORTAL ^ 2 then return aviso("Acércate al portal.") end
      local pide = nivel_pedido(san, dif)
      if (j.progreso.nivel or 1) < pide then return aviso("Necesitas nivel " .. pide .. ".") end
      local k = clave(id, j)
      local g = a.grupos[k]
      if g and not next(g.miembros) then a.grupos[k] = nil; g = nil end
      if g then
        if g.s ~= d.s or g.dif ~= dif then
          return aviso("Tu grupo está en " .. c.santuarios[g.s].nombre .. " (" .. c.dificultades[g.dif].nombre .. ").")
        end
        if g.fin then return aviso("Tu grupo ya terminó el santuario.") end
        if contar(g.miembros) >= SALAS.max_grupo then return aviso("El grupo ya tiene " .. SALAS.max_grupo .. " adentro.") end
      else
        local usados = {}
        for _, o in pairs(a.grupos) do usados[o.cx] = true end
        local cx = SALAS.x
        while usados[cx] do cx = cx - SALAS.paso end
        g = { s = d.s, dif = dif, clave = k, cx = cx, cz = SALAS.z, miembros = {}, dueno = id }
        a.grupos[k] = g
        g.miembros[id] = { golpes = 0, seq = 0 }
        iniciar(g, 1, s.tick)
      end
      botin_de(j, ahora)
      j.casa = { x = j.x, y = j.y, z = j.z }
      j.santuario = k
      j.cerca = nil
      g.miembros[id] = g.miembros[id] or { golpes = 0, seq = 0 }
      situar(j, g)
      avisar(s, g, emit)
      return
    end
    local g = j.santuario and a.grupos[j.santuario]
    if not g or not g.miembros[id] or d.gen ~= g.gen or g.fin then return end
    -- el monstruo i de la fase: 0 el jefe, 1..n los esbirros del pasillo
    local function monstruo(i)
      if g.fase == "jefe" then return i == 0 and g or nil end
      return type(i) == "number" and g.esbirros and g.esbirros[i] or nil
    end
    if d.op == "posicion" then
      if g.dueno ~= id or type(d.l) ~= "table" then return end
      for _, e in ipairs(d.l) do
        local m = type(e) == "table" and monstruo(e.i)
        if m and m.hp > 0 and type(e.x) == "number" and type(e.z) == "number" and (m.mov or 0) < s.tick then
          local paso = (g.velocidad or 3) * 1.8 * math.min(1, (s.tick - (m.mov or 0)) / tps) + 0.6
          if adentro(g, e.x, e.z, 0) and (e.x - m.x) ^ 2 + (e.z - m.z) ^ 2 <= paso * paso then
            m.x, m.z, m.mov = e.x, e.z, s.tick
          end
        end
      end
      return
    end
    if d.op == "golpe" then
      local i = type(d.i) == "number" and math.floor(d.i) or 0
      local m = monstruo(i)
      if g.dueno ~= id or not m or m.hp <= 0 then return end
      g.golpes_t = g.golpes_t or {}
      if s.tick - (g.golpes_t[i] or -99) < tps then return end
      g.golpes_t[i] = s.tick
      for uid in pairs(g.miembros) do
        local o = s.jugadores[uid]
        if uid ~= id and o and o.santuario == g.clave then
          emit(o, { golpe = { gen = g.gen, i = i } })
        end
      end
      return
    end
    if d.op == "especial" then
      if g.fase ~= "jefe" or g.hp <= 0 or g.dueno ~= id or type(d.x) ~= "number" or type(d.z) ~= "number" or type(d.k) ~= "number" then return end
      if s.tick - (g.especial or 0) < 2 * tps then return end
      if not adentro(g, d.x, d.z, 1) then return end
      g.especial = s.tick
      for uid in pairs(g.miembros) do
        local o = s.jugadores[uid]
        if uid ~= id and o and o.santuario == g.clave then
          emit(o, { especial = { k = math.floor(d.k), x = d.x, z = d.z, gen = g.gen } })
        end
      end
      return
    end
    local objetivo = d.op == "impacto" and monstruo(type(d.i) == "number" and math.floor(d.i) or 0)
    if not objetivo or objetivo.hp <= 0 or (j.x - objetivo.x) ^ 2 + (j.z - objetivo.z) ^ 2 > 26 ^ 2 then return end
    local m = g.miembros[id]
    if type(d.seq) ~= "number" or d.seq <= m.seq or d.seq ~= math.floor(d.seq) then return end
    if type(d.dano) ~= "number" or not (d.dano >= 1 and d.dano <= (limite or 0)) then return end
    if m.tick ~= s.tick then m.tick, m.n = s.tick, 0 end
    if m.n >= 16 then return end
    m.n, m.seq, m.golpes = m.n + 1, d.seq, m.golpes + 1
    objetivo.hp = math.max(0, objetivo.hp - math.floor(d.dano))
    g.ultimo = s.tick
    if objetivo.hp > 0 then return end
    local san = c.santuarios[g.s]
    if g.fase == "pasillo" then
      -- un esbirro menos: experiencia para el grupo; sin esbirros, el jefe siguiente
      local p = san.pasillos[g.sala]
      for uid in pairs(g.miembros) do
        local o = s.jugadores[uid]
        if o and o.santuario == g.clave then premiar(o, { exp = p.exp }) end
      end
      for _, e in ipairs(g.esbirros) do
        if e.hp > 0 then avisar(s, g, emit); return end
      end
      iniciar(g, g.sala + 1, s.tick)
      avisar(s, g, emit)
      return
    end
    premiar_todos(s, g, emit, premiar, ahora)
    if g.sala < #san.jefes then
      iniciar_pasillo(g, g.sala, s.tick)               -- se abre la puerta: a caminar al siguiente
    else
      g.fin = s.tick + 12 * tps                        -- terminado: todos salen al rato
      for uid in pairs(g.miembros) do
        local o = s.jugadores[uid]
        if o and o.santuario == g.clave then emit(o, { completo = true }) end
      end
    end
    avisar(s, g, emit)
  end

  function api.tick(s, emit)
    if s.bg or not s.santuarios then return end
    local a = s.santuarios
    for k, g in pairs(a.grupos) do
      if s.tick % 2 == 0 then
        avisar(s, g, emit)
      end
      if s.tick % tps == 0 then
        for uid in pairs(g.miembros) do
          local j = s.jugadores[uid]
          if not j or j.santuario ~= k then g.miembros[uid] = nil
          elseif j.ko ~= 0 or (g.fin and s.tick >= g.fin) or s.tick - g.ultimo > 300 * tps then
            salir(s, uid, emit)
          end
        end
        if not next(g.miembros) then a.grupos[k] = nil end
      end
    end
  end

  return api
end

return S
