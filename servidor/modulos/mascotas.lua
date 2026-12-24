-- Mascotas (juego/datos/mascotas.json, que escribe herramientas/mascotas.py; en el juego, juego3d/mascotas/): de quién es cada una, cuál lleva
-- puesta y lo que hacen en la partida. Lua 5.1 (Nakama 3.30).
--
-- Son de la CUENTA: valen para sus tres personajes. Colección "mascotas" del almacenamiento, que el jugador puede leer pero no escribir:
--   clave "mias"     { tiene = { [id] = { como = "regalo" | "compra" | "pase", fecha = segundos, recibo = "..." } } }
--                    La escriben solo M.dar y M.quitar (el panel de administrador y, cuando exista, la compra ya validada).
--   clave "elegida"  { id = "zarpamiel" }    la que lleva. La escribe la partida. Van aparte para que una no pise a la otra.
--
-- uno -> mundo 86: {que="elegir", id}                    cuál lleva ("" = ninguna)
--                  {que="ataca", a, o}                    la suya empezó un ataque (los básicos no se avisan): lo ven los que están cerca
--                  {que="golpe", objetivo, danio, a}      le pegó a otro jugador
--                  {que="canto", a, k, para = {ids}}      un compás del canto (k = 0 el primero) les llegó a estos de su grupo
-- mundo -> uno 87: {que="mias", tiene = {ids}, elegida} · {que="ataca", id, a, o} · {que="canto", de, a, cura, mana, vel, limpia}
-- En OP_MOVER el cliente manda pt (la que va con él) y pe (contra quién pelea: "m12" un monstruo, "j<id>" un jugador); van en OP_ESTADO.
--
-- El daño lo calcula el cliente, como el de los jugadores. Acá se le pone techo: por golpe, según ese ataque, y por segundo, con un cupo que se
-- va llenando. A los monstruos les baja la vida como un golpe de su dueño, pero en minijefes y jefes no cuenta para los premios (fauna_astra.lua).
local nk = require("nakama")

local M = {}
local COLECCION = "mascotas"
local VE = 36                    -- bloques: hasta dónde se ven los ataques de las de otros
local ALCANCE = 22               -- bloques entre su dueño y el jugador al que le pega
local MARGEN = 2                 -- un golpe puede venir con el elemento a favor (×1,5) y con marcas del dueño encima
local CUPO, CUPO_PVP = 14, 3.2   -- veces el ataque del dueño que puede quitar de una vez (el fuerte, a varios), a monstruos y a jugadores
local RITMO_PVP = 0.75           -- y lo que recupera por segundo contra jugadores

local function d2(a, b) return (a.x - b.x) ^ 2 + (a.z - b.z) ^ 2 end

-- ------------------------------------------------------------------ lo guardado

local function leer(user_id)
  local ok, r = pcall(nk.storage_read, { { collection = COLECCION, key = "mias", user_id = user_id },
                                         { collection = COLECCION, key = "elegida", user_id = user_id } })
  local tiene, elegida, version = {}, "", nil
  for _, o in ipairs(ok and r or {}) do
    if o.key == "mias" then
      tiene, version = type(o.value.tiene) == "table" and o.value.tiene or {}, o.version
    elseif type(o.value.id) == "string" then
      elegida = o.value.id
    end
  end
  return tiene, elegida, version, ok
end

-- Cambia lo que tiene una cuenta. Si otro lo cambió justo en el medio (dos compras a la vez), lo lee de nuevo y vuelve a intentar.
local function cambiar(user_id, como)
  for _ = 1, 4 do
    local tiene, _, version, ok = leer(user_id)
    if not ok then return false end
    if como(tiene) == false then return true end                -- no había nada que cambiar
    local bien = pcall(nk.storage_write, { { collection = COLECCION, key = "mias", user_id = user_id, value = { tiene = tiene },
                                            version = version or "*", permission_read = 1, permission_write = 0 } })
    if bien then return true end
  end
  return false
end

function M.crear(datos, TICKS, u)
  local FICHA, ATAQUE, MAYOR = {}, {}, {}
  local REGLAS = datos.reglas or {}
  for _, m in ipairs(datos.mascotas or {}) do
    FICHA[m.id] = m
    ATAQUE[m.id], MAYOR[m.id] = {}, 0
    local lista = { m.basico, m.fuerte }
    for _, h in ipairs(m.habilidades or {}) do lista[#lista + 1] = h end
    for _, a in ipairs(lista) do
      local mas = 0
      if type(a.pct) == "table" then
        for _, v in pairs(a.pct) do mas = math.max(mas, v) end
      else mas = a.pct or 0 end
      ATAQUE[m.id][a.id] = { id = a.id, mas = mas, basico = a == m.basico, espera = a.espera or a.carga_s or 0, datos = a }
      MAYOR[m.id] = math.max(MAYOR[m.id], mas)
    end
  end
  local api = {}

  function api.existe(id) return FICHA[id] ~= nil end

  -- Lo que se le manda a su dueño: cuáles tiene (en el orden de siempre) y cuál lleva.
  function api.enviar(dispatcher, j)
    local tiene = {}
    for _, m in ipairs(datos.mascotas or {}) do
      if j.mascotas.tiene[m.id] then tiene[#tiene + 1] = m.id end
    end
    dispatcher.broadcast_message(87, nk.json_encode({ que = "mias", tiene = tiene, elegida = j.mascotas.elegida }), { j.presencia })
  end

  -- Al entrar a una partida (y cuando le dan o le quitan una estando adentro).
  function api.entrar(dispatcher, user_id, j)
    local tiene, elegida = leer(user_id)
    if not tiene[elegida] or not FICHA[elegida] then elegida = "" end
    j.mascotas = { tiene = tiene, elegida = elegida }
    if not (j.pt and tiene[j.pt]) then j.pt, j.pe = nil, nil end
    api.enviar(dispatcher, j)
  end

  -- En el mundo, siempre. En la batalla, lo que diga cada modo («mascotas» en battleground.json).
  function api.permitidas(state)
    return not state.bg or u.modo_con_mascotas(state.bg.modo)
  end

  -- Lo que viene en cada movimiento: la que va con él y contra quién pelea.
  function api.mover(state, j, d)
    if type(d.pt) == "string" and FICHA[d.pt] and j.mascotas and j.mascotas.tiene[d.pt] and api.permitidas(state) then
      j.pt = d.pt
      j.pe = type(d.pe) == "string" and #d.pe <= 40 and d.pe:find("^[mj][%w%-]+$") and d.pe or ""
    else
      j.pt, j.pe = nil, nil
    end
  end

  -- Lo que vale su dueño pegando (como companera.gd: su ataque o su poder, el mayor); se saca una vez por segundo.
  local function fuerza(state, j)
    if not j.pf or state.tick - j.pf.t >= TICKS then j.pf = { t = state.tick, v = u.fuerza(j) } end
    return j.pf.v
  end

  -- ¿Le alcanza el cupo para este golpe? Se llena de a poco (veces la fuerza por segundo) y tiene un tope.
  local function gasta(state, j, cual, n, tope, ritmo)
    local c = j[cual] or { v = tope, t = state.tick }
    c.v = math.min(tope, c.v + (state.tick - c.t) / TICKS * ritmo)
    c.t = state.tick
    j[cual] = c
    if n > c.v then return false end
    c.v = c.v - n
    return true
  end

  -- Un golpe suyo a un monstruo compartido (op 71 con m): ¿es posible?
  function api.permite(state, j, danio)
    if not j.pt or type(danio) ~= "number" or not (danio >= 1) then return false end
    local f = fuerza(state, j)
    if danio > math.ceil(f * MAYOR[j.pt] / 100 * MARGEN * 1.15) then return false end
    return gasta(state, j, "pb", danio / f, CUPO, REGLAS.tope_segundo or 1.6)
  end

  local function golpe(dispatcher, state, id_yo, yo, d)
    local a = type(d.a) == "string" and ATAQUE[yo.pt][d.a]
    local otro = type(d.objetivo) == "string" and state.jugadores[d.objetivo]
    local n = tonumber(d.danio)
    if not a or a.mas <= 0 or not otro or not n or not (n >= 1) or otro == yo or otro.ko > 0 or otro.bando == yo.bando or otro.sede
        or not otro.x or not yo.x or d2(yo, otro) > ALCANCE ^ 2 then
      return
    end
    local f = fuerza(state, yo)
    local tope = f * a.mas / 100 * 1.5
    n = math.min(n, tope)
    if not gasta(state, yo, "pj", n / f, CUPO_PVP, RITMO_PVP) then return end
    u.golpe_pvp(dispatcher, state, id_yo, yo, d.objetivo, otro, n, tope, { fisico = FICHA[yo.pt].fisico and true or nil })
  end

  -- Empezó un ataque. Si es un canto, desde acá se cuenta: cuánto puede curar y a quiénes les puede llegar.
  local function ataca(dispatcher, state, id_yo, yo, d)
    local a = type(d.a) == "string" and ATAQUE[yo.pt][d.a]
    if not a or a.basico or not yo.x or not gasta(state, yo, "pa", 1, 6, 1.5) then return end
    local h = a.datos
    if h.cura or h.cura_s or h.mana_s or h.velocidad then
      yo.pcd = yo.pcd or {}
      if (yo.pcd[a.id] or 0) > state.tick then return end
      yo.pcd[a.id] = state.tick + math.floor(a.espera * TICKS * 0.5)            -- margen por la latencia, como en las habilidades
      yo.canto = { a = a.id, h = h, hasta = state.tick + math.ceil(((h.dura or 6) + 2) * TICKS), quedan = (h.dura or 6) + 1, primero = true }
      u.dar_cura(yo, u.vm(yo) * ((h.cura or 0) + (h.cura_s or 0) * (h.dura or 6)) / 100 * 1.3)
    end
    local para = {}
    for id, o in pairs(state.jugadores) do
      if id ~= id_yo and o.x and not o.sede and d2(yo, o) <= VE ^ 2 then para[#para + 1] = o.presencia end
    end
    if #para == 0 then return end
    local contra = type(d.o) == "string" and #d.o <= 40 and d.o:find("^[mj][%w%-]+$") and d.o or ""
    dispatcher.broadcast_message(87, nk.json_encode({ que = "ataca", id = id_yo, a = a.id, o = contra }), para)
  end

  -- Lo que les llega a los de su grupo. Cuánto, lo dice la tabla; el cliente solo dice a quiénes alcanzó.
  local function canto(dispatcher, state, id_yo, yo, d)
    local c = yo.canto
    if not c or c.a ~= d.a or c.hasta < state.tick or c.quedan <= 0 or type(d.para) ~= "table" or not yo.party then return end
    local h, inicio = c.h, d.k == 0
    if inicio and not c.primero then return end
    if inicio then c.primero = false else c.quedan = c.quedan - 1 end
    local cura = inicio and (h.cura or 0) or (h.cura_s or 0)
    local mana, vel = inicio and 0 or (h.mana_s or 0), h.velocidad or 0
    local limpia = inicio and h.limpia and true or false
    if cura <= 0 and mana <= 0 and vel <= 0 and not limpia then return end
    for i = 1, math.min(2, #d.para) do
      local o = type(d.para[i]) == "string" and state.jugadores[d.para[i]]
      if o and o ~= yo and o.ko == 0 and o.x and yo.x and not o.sede and o.party == yo.party and o.bando == yo.bando
          and d2(yo, o) <= ((h.radio or 4) + 5) ^ 2 then
        if cura > 0 then u.dar_cura(o, u.vm(o) * cura / 100 * 1.3) end
        dispatcher.broadcast_message(87, nk.json_encode({ que = "canto", de = id_yo, a = d.a, cura = cura, mana = mana, vel = vel,
          limpia = limpia }), { o.presencia })
      end
    end
  end

  function api.recibir(dispatcher, state, id, yo, d)
    if not yo.mascotas then return end
    if d.que == "elegir" then
      local cual = type(d.id) == "string" and d.id or ""
      if cual ~= "" and not (FICHA[cual] and yo.mascotas.tiene[cual]) then
        api.enviar(dispatcher, yo)                                -- creía tener una que no: se le dice cuáles tiene
        return
      end
      if cual == yo.mascotas.elegida or not gasta(state, yo, "pe_cupo", 1, 5, 1) then return end
      yo.mascotas.elegida = cual
      pcall(nk.storage_write, { { collection = COLECCION, key = "elegida", user_id = id, value = { id = cual },
                                  permission_read = 1, permission_write = 0 } })
      api.enviar(dispatcher, yo)
    elseif not yo.pt or yo.ko > 0 or not api.permitidas(state) then
      return
    elseif d.que == "ataca" then
      ataca(dispatcher, state, id, yo, d)
    elseif d.que == "golpe" then
      golpe(dispatcher, state, id, yo, d)
    elseif d.que == "canto" then
      canto(dispatcher, state, id, yo, d)
    end
  end

  -- Le da una mascota a una cuenta. como: "regalo" (el panel), "compra" (recibo: el de la tienda, ya validado) o "pase".
  -- Devuelve si quedó guardada. Dársela dos veces no hace nada: queda la primera.
  function api.dar(user_id, id, como, recibo)
    if not FICHA[id] then return false end
    return cambiar(user_id, function(tiene)
      if tiene[id] then return false end
      tiene[id] = { como = como, fecha = math.floor(nk.time() / 1000), recibo = recibo }
    end)
  end

  function api.quitar(user_id, id)
    return cambiar(user_id, function(tiene)
      if not tiene[id] then return false end
      tiene[id] = nil
    end)
  end

  -- Para el panel: qué tiene esa cuenta y qué hay para darle.
  function api.resumen(user_id)
    local tiene, elegida = leer(user_id)
    local todas = {}
    for _, m in ipairs(datos.mascotas or {}) do
      local t = tiene[m.id]
      todas[#todas + 1] = { id = m.id, nombre = m.nombre, animal = m.animal, rol = m.rol, venta = m.venta, tiene = t ~= nil,
                            como = t and t.como or "", fecha = t and t.fecha or 0 }
    end
    return { mascotas = todas, elegida = elegida }
  end

  return api
end

return M
