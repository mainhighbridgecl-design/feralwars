-- El Paladín en el servidor (28 dic 2026): lo que sus habilidades pueden hacerles a otros jugadores y a los suyos. Lo que pasa en la pantalla lo revisa
-- pruebas/paladin.tscn. Desde la raíz: python3 pruebas/lua.py paladin
local catalogos = dofile(arg[1])
local guardado, fallas, n = {}, 0, 0
local function ok(si, que) n = n + 1 if not si then fallas = fallas + 1 print("  FALLA " .. que) end end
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
math.random = function(a, b) if a == nil then return 0.999 end return b and a or 1 end
local game = require("gatos_vs_perros")
local TICKS, OP_ATACAR, OP_HABILIDAD, OP_HABILIDAD_GOLPE, OP_HABILIDAD_APOYO, OP_GOLPE_RESULTADO = 10, 2, 4, 5, 6, 8
local ID = "mastin_tibetano__"

local enviados = {}
local D = { broadcast_message = function(op, datos, a) enviados[#enviados + 1] = { op = op, d = datos, a = a } end, match_kick = function() end, match_label_update = function() end }
local st = game.match_init({}, {})
local tick = 0
local function entra(id, raza, x, z, activas)
  guardado[clave("personajes", "actual", id)] = { nombre = id, bando = raza:match("^gato_") and "gatos" or "perros", raza = raza, sexo = "macho", nivel = 60, x = x, y = 10, z = z,
    progreso = { nivel = 60, exp = 0, puntos_stat = 0, stats = { fuerza = 30, agilidad = 0, vitalidad = 40, inteligencia = 0, destreza = 0, suerte = 0 }, puntos_habilidad = 60, rangos = {},
      activas = { "", "", "", "" }, pasivas = {}, equipo = {}, inventario = {}, bolsa = {} } }
  st = game.match_join({}, D, tick, st, { { user_id = id, username = id, session_id = id } })
  local j = st.jugadores[id]
  j.x, j.y, j.z, j.a = x, 10, z, 0
  for i, a in ipairs(activas or {}) do j.progreso.activas[i], j.progreso.rangos[a] = a, 1 end      -- directo: acá no importa por dónde del árbol llegó a ellas
  return j
end
local function pasan(ticks, mensajes)
  for i = 1, ticks do
    tick = tick + 1
    st = game.match_loop({}, D, tick, st, i == 1 and mensajes or {}) or st
  end
end
local function manda(id, op, datos) return { op_code = op, data = datos, sender = { user_id = id, username = id, session_id = id } } end
local function lanza(id, h) pasan(1, { manda(id, OP_HABILIDAD, { id = ID .. h, x = 0, z = 0, dx = 0, dz = 1, px = 0, pz = 3 }) }) end
-- los golpes que le llegan a alguien (OP_GOLPE_ENTRANTE lleva n y danio)
local function golpes(a)
  local r = {}
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.n and e.d.atacante and e.d.danio and e.a and e.a[1] == st.jugadores[a].presencia then r[#r + 1] = e.d end end
  return r
end
local function pega(h, a, danio, veces)
  enviados = {}
  local L = {}
  for i = 1, veces or 1 do L[i] = manda("pala", OP_HABILIDAD_GOLPE, { id = ID .. h, objetivo = a, danio = danio or 999999 }) end
  pasan(1, L)
  return golpes(a)
end

local pala = entra("pala", "perro_mastin_tibetano", 0, 0, { ID .. "puerta_voladora", ID .. "gran_cruz", ID .. "cae_la_cumbre", ID .. "sacrificio" })
local rival = entra("rival", "gato_maine_coon", 0, 3)
ok(pala and rival and pala.progreso.rangos[ID .. "gran_cruz"] == 1, "entra con sus habilidades")
local vm = pala.vida
rival.vida = 1e7

-- Puerta voladora: ida y vuelta, y nada más; y llega a 8 bloques
lanza("pala", "puerta_voladora")
local g = pega("puerta_voladora", "rival", nil, 24)
ok(#g > 0 and #g <= 16, "la puerta pega de ida y de vuelta y no más: " .. #g)
local tope_puerta = g[1].danio

-- Gran cruz: se paga con vida, y nunca deja KO
pala.vida = vm
lanza("pala", "gran_cruz")
ok(math.abs(pala.vida - 0.9 * vm) <= 0.02 * vm, "la Gran cruz le cuesta el 10% de su vida (" .. math.floor(100 * pala.vida / vm) .. "%)")
g = pega("gran_cruz", "rival", nil, 40)
ok(#g >= 4 and #g <= 4 * 8, "cuatro latidos para hasta ocho: " .. #g)
pala.cd, pala.vida = {}, 3
lanza("pala", "gran_cruz")
ok(pala.vida >= 1 and pala.ko == 0, "con 3 de vida la lanza y queda en pie")

-- Cae la cumbre: persigue (se acepta más lejos y aunque quede atrás), ignora la defensa y a un jugador le hace el 60%
pala.vida = vm
lanza("pala", "cae_la_cumbre")
rival.x, rival.z = 0, -10
g = pega("cae_la_cumbre", "rival")
ok(#g == 1 and g[1].ignora and g[1].ignora >= 1, "le cae aunque haya corrido, y su defensa no cuenta")
ok(g[1].danio > tope_puerta and g[1].danio < tope_puerta * 400 / 130 * 0.75, "a otro jugador, el 60% (" .. g[1].danio .. ")")
ok(#pega("cae_la_cumbre", "rival") == 0, "una sola vez")
rival.x, rival.z = 0, 22
pala.cd = {}
lanza("pala", "cae_la_cumbre")
ok(#pega("cae_la_cumbre", "rival") == 0, "más allá de lo que alcanza, no")

-- Sacrificio: el golpe normal puede pegar más, y cada uno le cuesta
rival.x, rival.z = 0, 1.5
pala.enfriamiento = 0
enviados = {}
pasan(1, { manda("pala", OP_ATACAR, { objetivo = "rival", danio = 999999 }) })
local antes = golpes("rival")[1].danio
pala.vida, pala.enfriamiento = vm, 0
lanza("pala", "sacrificio")
pasan(5, {})
local v0 = pala.vida
pala.enfriamiento = 0
enviados = {}
pasan(1, { manda("pala", OP_ATACAR, { objetivo = "rival", danio = 999999 }) })
g = golpes("rival")
ok(#g == 1 and g[1].danio > antes + 0.02 * vm and g[1].danio < antes + 0.06 * vm, "suma cerca del 4% de su vida (" .. antes .. " -> " .. g[1].danio .. ", vida " .. vm .. ")")
ok(math.abs(v0 - pala.vida - 0.02 * vm) < 0.012 * vm, "y paga el 2%")
pasan(10 * TICKS, {})
pala.enfriamiento, enviados = 0, {}
pasan(1, { manda("pala", OP_ATACAR, { objetivo = "rival", danio = 999999 }) })
ok(math.abs(golpes("rival")[1].danio - antes) <= 1, "cuando termina, vuelve a pegar como antes")

-- Cordada: hasta cuatro, a 8 bloques; la mitad del daño va al paladín, y entre todos no más de una vida suya por vez
pala = entra("pala2", "perro_mastin_tibetano", 0, 0, { ID .. "cordada", ID .. "refugio", ID .. "canto_de_la_montana", ID .. "luz_del_farol" })
local vp = pala.vida
for i = 1, 6 do entra("a" .. i, "perro_beagle", i, 0) end
lanza("pala2", "cordada")
enviados = {}
local L = {}
for i = 1, 6 do L[i] = manda("pala2", OP_HABILIDAD_APOYO, { id = ID .. "cordada", objetivo = "a" .. i }) end
pasan(1, L)
local atados = 0
for i = 1, 6 do if st.jugadores["a" .. i].cubierto then atados = atados + 1 end end
ok(atados == 4, "amarra a cuatro como mucho: " .. atados)
local function le_quitan(id, cuanto)
  local j = st.jugadores[id]
  j.vida, j.ko = 1e6, 0
  j.pendientes = { [1] = { atacante = "rival", danio = cuanto, hasta = tick + 50 } }
  enviados = {}
  local antes_ = j.vida
  pasan(1, { manda(id, OP_GOLPE_RESULTADO, { n = 1, danio = cuanto }) })
  return antes_ - j.vida, golpes("pala2")
end
local quita, suyos = le_quitan("a1", 1000)
ok(quita == 500 and #suyos == 1 and suyos[1].danio == 500, "la mitad del golpe corre por la cuerda (" .. tostring(quita) .. " y " .. (suyos[1] and suyos[1].danio or "nada") .. ")")
pala.vida = 1e7
quita, suyos = le_quitan("a2", math.floor(vp * 3))
ok(suyos[1] and suyos[1].danio <= vp and suyos[1].danio > 0.5 * vp, "de un golpe enorme se lleva hasta una vida suya, contando lo que ya se llevó")
quita, suyos = le_quitan("a3", 5000)
ok(quita == 5000 and #suyos == 0, "gastada la cuerda, el resto lo recibe cada uno")
ok(st.jugadores.a5.cubierto == nil, "al quinto no le tocó")

-- Canto de la montaña: una bendición por aliado y estrofa, la que dice `v` (y ninguna que no exista)
lanza("pala2", "canto_de_la_montana")
local function llegan()
  local r = {}
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.de == "pala2" and e.d.id == ID .. "canto_de_la_montana" then r[#r + 1] = e.d.v end end
  return r
end
for g_ = 1, 4 do
  enviados = {}
  pasan(1, { manda("pala2", OP_HABILIDAD_APOYO, { id = ID .. "canto_de_la_montana", objetivo = "a1", v = g_ }), manda("pala2", OP_HABILIDAD_APOYO, { id = ID .. "canto_de_la_montana", objetivo = "a2", v = 77 }) })
  local r = llegan()
  ok(#r == 2 and r[1] == g_ and r[2] == 4, "estrofa " .. g_ .. ": a cada uno la suya")
  pasan(14, {})
end
enviados, L = {}, {}
for i = 1, 60 do L[i] = manda("pala2", OP_HABILIDAD_APOYO, { id = ID .. "canto_de_la_montana", objetivo = "a1", v = 2 }) end
pasan(1, L)
ok(#llegan() <= 24, "y no más de 32 en todo el canto: " .. #llegan())

-- Luz del farol: a uno
lanza("pala2", "luz_del_farol")
enviados, L = {}, {}
for i = 1, 5 do L[i] = manda("pala2", OP_HABILIDAD_APOYO, { id = ID .. "luz_del_farol", objetivo = "a" .. i }) end
pasan(1, L)
k = 0
for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.de == "pala2" and e.d.id == ID .. "luz_del_farol" then k = k + 1 end end
ok(k == 1, "la Luz del farol es para uno (" .. k .. ")")

if fallas > 0 then print(("PALADIN: %d de %d MAL"):format(fallas, n)) os.exit(1) end
print(("PALADIN OK: %d comprobaciones"):format(n))
