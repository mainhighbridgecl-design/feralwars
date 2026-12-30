-- Stats de raza y poder por clase en el servidor: que saque las mismas cuentas que pruebas/stats_raza.json (las del juego) y que los
-- personajes guardados antes de que hubiera stats de raza entren igual. Desde la raíz: python3 pruebas/lua.py stats_raza
local catalogos = dofile(arg[1])
local guardado, fallas, n = {}, 0, 0
local function ok(si, que)
  n = n + 1
  if not si then fallas = fallas + 1 print("  FALLA " .. que) end
end
local function clave(c, k, u) return c .. "/" .. k .. "/" .. tostring(u) end
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return x end, time = function() return 600000 end,
  register_rpc = function() end, logger_error = error, logger_info = function() end, logger_warn = function() end,
  file_read = function(r) return assert(catalogos[r], r) end, storage_list = function() return {} end,
  storage_read = function(rs)
    local r = {}
    for _, q in ipairs(rs) do local v = guardado[clave(q.collection, q.key, q.user_id)] if v then r[#r + 1] = { collection = q.collection, key = q.key, user_id = q.user_id, value = v } end end
    return r
  end,
  storage_write = function(rs) for _, w in ipairs(rs) do guardado[clave(w.collection, w.key, w.user_id)] = w.value end end,
  storage_delete = function() end, users_get_username = function() return {} end, users_get_id = function() return {} end,
}
package.path = "servidor/modulos/?.lua;" .. package.path
local game = require("gatos_vs_perros")
local D = { broadcast_message = function() end, match_kick = function() end }

-- las cuentas del servidor son locales de su archivo: se buscan por su nombre desde las funciones de la partida
local vistas, hallado = {}, {}
local function busca(f, hondo)
  if vistas[f] or hondo > 6 then return end
  vistas[f] = true
  for i = 1, 255 do
    local nombre, v = debug.getupvalue(f, i)
    if not nombre then break end
    if (nombre == "P" or nombre == "poder_de" or nombre == "enfriamiento_golpe") and not hallado[nombre] then hallado[nombre] = v end
    if type(v) == "function" then busca(v, hondo + 1) end
    if nombre == "P" and type(v) == "table" then for _, g in pairs(v) do if type(g) == "function" then busca(g, hondo + 1) end end end
  end
end
for _, f in pairs(game) do if type(f) == "function" then busca(f, 0) end end
local P, poder_de = assert(hallado.P), assert(hallado.poder_de)

local st = game.match_init({}, {})
local function igual(a, b) return math.abs(a - b) < 1e-6 end
for i, c in ipairs(catalogos["pruebas/stats_raza.json"].casos) do
  local id, bando = "p" .. i, c.raza:match("^gato_") and "gatos" or "perros"
  -- como quedó guardado: sin "raza" adentro del progreso, porque es de antes
  guardado[clave("personajes", "actual", id)] = { nombre = id, bando = bando, raza = c.raza, sexo = "macho", nivel = c.nivel, x = 0, y = 10, z = 0,
    progreso = { nivel = c.nivel, exp = 0, puntos_stat = 3 * (c.nivel - 1) - (c.stats.fuerza + c.stats.agilidad + c.stats.vitalidad + c.stats.inteligencia + c.stats.destreza + c.stats.suerte),
      stats = c.stats, puntos_habilidad = c.nivel, rangos = {}, activas = { "", "", "", "" }, pasivas = { "", "" }, equipo = c.equipo, inventario = {}, bolsa = {} } }
  st = game.match_join({}, D, 0, st, { { user_id = id, username = id, session_id = id } })
  local j = st.jugadores[id]
  local que = c.raza .. " nivel " .. c.nivel .. ": "
  ok(j ~= nil, que .. "entra")
  if j then
    ok(j.progreso.nivel == c.nivel and j.progreso.stats.fuerza == c.stats.fuerza and j.progreso.stats.destreza == c.stats.destreza, que .. "con su nivel y sus puntos")
    ok(guardado[clave("personajes", "respaldo_rescate", id)] == nil, que .. "sin tener que rescatarlo")
    local ad, ap = P.poder_ad_ap(j.progreso)
    ok(P.poder_habilidad(j.progreso, {}) == poder_de(j.progreso), que .. "poder anterior compatible")
    ok(P.poder_habilidad(j.progreso, { escala_ad = 1 }) == ad, que .. "AD puro")
    ok(P.poder_habilidad(j.progreso, { escala_ap = 1 }) == ap, que .. "AP puro")
    ok(igual(P.poder_habilidad(j.progreso, { escala_ad = 0.75, escala_ap = 0.25 }), ad * 0.75 + ap * 0.25), que .. "hibrido")
    local v = { vida_max = P.vm_de(j), poder = poder_de(j.progreso), ataque_max = P.ataque_max(j), 
      evita_critico = P.evita_critico(j.progreso), casteo = P.tiempo_casteo(j.progreso, 1), resistir_fisicos = P.prob_resistir(j.progreso, "aturdido"), resistir_mentales = P.prob_resistir(j.progreso, "cegado"),
      prob_critico = P.prob_critico(j.progreso), danio_critico = P.danio_critico(j.progreso), critico_ignora = P.critico_ignora(j.progreso), resiste_critico = P.resiste_critico(j.progreso), precision = P.precision(j.progreso) }
    -- el servidor deja pegar al ritmo que lleva el juego (10 ticks por segundo), hasta el tope de ASPD
    local lento = P.GOLPE_DE[j.progreso.raza] and j.progreso.equipo.arma and P.GOLPE.cadencia or 1
    local enf = hallado.enfriamiento_golpe(j.progreso)
    ok(enf >= 1 and enf <= 10 * lento / c.da.velocidad_ataque, que .. "un golpe cada " .. enf .. " ticks, y pega " .. c.da.velocidad_ataque .. " por segundo")
    local q = { P.tras_defensa(j, 300, true), P.tras_defensa(j, 300, false), P.tras_defensa(j, 300, true, 0.3), P.tras_defensa(j, 20, true) }
    for k = 1, 4 do ok(q[k] == c.da.quedan[k], que .. "le quedan " .. q[k] .. " y debían ser " .. c.da.quedan[k]) end
    for k, x in pairs(c.da) do
      if v[k] == nil then goto sigue end                         -- las demás solo las lleva el juego (moverse, esquivar, recuperar) o van en "quedan"
      -- el tope de golpe del servidor usa la mayor entre Fuerza y Destreza y no redondea: nunca puede quedar bajo el del juego
      if k == "ataque_max" then ok(v[k] >= x - 0.5, que .. k .. " " .. v[k] .. " alcanza para " .. x)
      else ok(igual(v[k], x), que .. k .. " " .. tostring(v[k]) .. " y debía ser " .. tostring(x)) end
      ::sigue::
    end
  end
end
assert(fallas == 0, "STATS DE RAZA: " .. fallas .. " fallas de " .. n)
print("STATS DE RAZA OK: " .. n .. " comprobaciones")
