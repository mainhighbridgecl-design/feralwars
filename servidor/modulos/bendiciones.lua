-- Nakama / Lua 5.1. Bendiciones de aventura por personaje. La bolsa de tiempo solo
-- aumenta recompensas normales; nunca disminuye lo que gana un jugador sin bendición.
local B = {}
local function entero(v, defecto)
  local n = tonumber(v)
  if not n or n ~= n or n == math.huge or n == -math.huge then return defecto or 0 end
  return math.max(0, math.floor(n))
end

function B.crear(c, ticks)
  local api = {}
  local diario = entero(c.minutos_diarios, 90) * 60
  local maximo = math.max(diario, entero(c.minutos_maximos, 180) * 60)
  local hora = entero(c.reinicio_hora_utc, 5) % 24
  local ventana = math.max(1, entero(c.ventana_combate_segundos, 3)) * ticks
  local modos = c.modos
  local base = { exp = 1, botin = 1, cartas = 1 }
  local diaria = c.mision_diaria
  local semanal = c.logro_semanal

  local function dia(ahora)
    return math.floor((ahora - hora * 3600) / 86400)
  end
  local function semana(d)
    return math.floor((d + 3) / 7)  -- lunes a la misma hora UTC
  end

  function api.cargar(guardado, ahora)
    local d = dia(ahora)
    local s = type(guardado) == "table" and guardado or {}
    local anterior = math.min(d, entero(s.dia, d))
    local saldo = entero(s.segundos, diario)
    saldo = math.min(maximo, saldo + (d - anterior) * diario)
    local semana_vigente = semana(d)
    local modo = type(s.modo) == "string" and modos[s.modo] and s.modo or "ninguna"
    local eventos = {}
    for k, v in pairs(type(s.eventos) == "table" and s.eventos or {}) do
      if type(k) == "string" and v == true then eventos[k] = true end
    end
    return { dia = d, semana = semana_vigente, segundos = saldo,
      modo = saldo > 0 and modo or "ninguna",
      diarias = anterior == d and math.min(diaria.derrotas, entero(s.diarias)) or 0,
      diario_cobrado = anterior == d and s.diario_cobrado == true or false,
      semanales = entero(s.semana, semana_vigente) == semana_vigente and math.min(semanal.derrotas, entero(s.semanales)) or 0,
      semanal_cobrado = entero(s.semana, semana_vigente) == semana_vigente and s.semanal_cobrado == true or false,
      eventos = eventos }
  end

  local function vigente(j, ahora)
    if not j.bendiciones or j.bendiciones.dia ~= dia(ahora) then
      j.bendiciones = api.cargar(j.bendiciones, ahora)
      j.bendicion_pago_hasta = nil
    end
    return j.bendiciones
  end

  function api.actualizar(j, tick, ahora, permitido)
    local s = vigente(j, ahora)
    if not permitido then
      j.bendicion_actividad_hasta = nil
      j.bendicion_pago_hasta = nil
      if s.segundos == 0 then s.modo = "ninguna" end
      return
    end
    if tick >= (j.bendicion_pago_hasta or 0) then
      j.bendicion_pago_hasta = nil
      if s.segundos > 0 and s.modo ~= "ninguna" and tick < (j.bendicion_actividad_hasta or 0) then
        s.segundos = s.segundos - 1
        j.bendicion_pago_hasta = tick + ticks
      elseif s.segundos == 0 then
        s.modo = "ninguna"
      end
    end
  end

  -- Solo después de una contribución PvE normal validada por el servidor.
  -- Se cobra el segundo al iniciar, para no conseguir bonus gratis al desconectarse.
  function api.tocar(j, tick, ahora)
    vigente(j, ahora)
    j.bendicion_actividad_hasta = tick + ventana
    api.actualizar(j, tick, ahora, true)
  end

  function api.cambiar(j, modo, tick, ahora)
    local s = vigente(j, ahora)
    if type(modo) ~= "string" or not modos[modo] then return false, "Modo no válido" end
    if modo == s.modo then return true, "" end
    if tick < (j.bendicion_actividad_hasta or 0) then return false, "Cambia la bendición al salir del combate" end
    if modo ~= "ninguna" and s.segundos <= 0 then return false, "Sin minutos extra; tus recompensas normales siguen en ×1" end
    s.modo = modo
    j.bendicion_pago_hasta = nil
    return true, ""
  end

  function api.rates(j, tick, ahora, elegible)
    local s = vigente(j, ahora)
    if elegible and tick < (j.bendicion_pago_hasta or 0) and s.modo ~= "ninguna" then
      return modos[s.modo]
    end
    return base
  end

  function api.derrota(j, ahora)
    local s = vigente(j, ahora)
    s.diarias = math.min(diaria.derrotas, s.diarias + 1)
    s.semanales = math.min(semanal.derrotas, s.semanales + 1)
  end

  -- El llamante concede el objeto en la bolsa. Si no cabe, queda pendiente.
  function api.premios(j, ahora)
    local s = vigente(j, ahora)
    local r = {}
    if not s.diario_cobrado and s.diarias >= diaria.derrotas then
      r[#r + 1] = { clave = "diario", objeto = diaria.objeto }
    end
    if not s.semanal_cobrado and s.semanales >= semanal.derrotas then
      r[#r + 1] = { clave = "semanal", objeto = semanal.objeto }
    end
    -- Eventos opcionales configurados por el servidor; id único, inicio/fin Unix UTC y objeto.
    for _, e in ipairs(c.eventos or {}) do
      if type(e.id) == "string" and type(e.inicio) == "number" and type(e.fin) == "number"
          and ahora >= e.inicio and ahora < e.fin and c.consumibles[e.objeto] and not s.eventos[e.id] then
        r[#r + 1] = { clave = "evento", id = e.id, objeto = e.objeto }
      end
    end
    return r
  end

  function api.cobrado(j, p, ahora)
    local s = vigente(j, ahora)
    if p.clave == "diario" then s.diario_cobrado = true
    elseif p.clave == "semanal" then s.semanal_cobrado = true
    elseif p.clave == "evento" then s.eventos[p.id] = true end
  end

  function api.usar(j, id, ahora)
    local s = vigente(j, ahora)
    local minutos = c.consumibles[id]
    if not minutos then return false, "Consumible no válido" end
    local bolsa = j.progreso and j.progreso.bolsa
    if type(bolsa) ~= "table" or (bolsa[id] or 0) <= 0 then return false, "No tienes ese consumible" end
    if s.segundos + minutos * 60 > maximo then return false, "Tu reserva está demasiado llena; no gastaste el consumible" end
    bolsa[id] = bolsa[id] - 1
    if bolsa[id] == 0 then bolsa[id] = nil end
    s.segundos = s.segundos + minutos * 60
    return true, "Añadidos " .. minutos .. " min de bendición"
  end

  function api.estado(j, tick, ahora)
    local s = vigente(j, ahora)
    return { segundos = s.segundos, maximo = maximo, diario = diario, modo = s.modo,
      cazando = tick < (j.bendicion_actividad_hasta or 0),
      activo = s.modo ~= "ninguna" and tick < (j.bendicion_pago_hasta or 0),
      reset_en = (s.dia + 1) * 86400 + hora * 3600 - ahora, hora_utc = hora,
      diarias = s.diarias, objetivo_diario = diaria.derrotas, diario_cobrado = s.diario_cobrado,
      semanales = s.semanales, objetivo_semanal = semanal.derrotas, semanal_cobrado = s.semanal_cobrado,
      pendientes = #api.premios(j, ahora) }
  end
  return api
end

-- Multiplica cantidades obtenidas, no las probabilidades de los objetos raros.
function B.cantidad(id, n, mult, azar)
  local comun = id:match("^mat_%d+_[ab]$") or id:match("^pocion_%d+$") or id == "pergamino_regreso"
  if not comun or mult == 1 then return n end
  local v = n * mult
  local i = math.floor(v)
  if v > i and azar() < v - i then i = i + 1 end
  return i
end

return B
