-- El Chamán del Mastín tibetano en el servidor (29 dic 2026): su árbol propio, el tótem que va y vuelve, las mezclas, las tres caras, los estados nuevos y sus pasivas.
-- Lo que pasa en la pantalla lo revisa pruebas/chaman_mastin.tscn. Desde la raíz: python3 pruebas/lua.py chaman_mastin
local catalogos = dofile(arg[1])
local guardado, fallas, n = {}, 0, 0
local function ok(si, que) n = n + 1 if not si then fallas = fallas + 1 print("  FALLA " .. que) end end
local function clave(c, k, u) return c .. "/" .. k .. "/" .. tostring(u) end
local azar = 0.999
package.path = "servidor/modulos/?.lua;" .. package.path
math.random = function(a, b) if a == nil then return azar end return b and a or 1 end
local TICKS, OP_ATACAR, OP_HABILIDAD, OP_HABILIDAD_GOLPE, OP_HABILIDAD_APOYO, OP_GOLPE_RESULTADO = 10, 2, 4, 5, 6, 8
local ID = "mastin_chaman__"

local game, st, tick, enviados, D
local function arranca(prendido)
  for _, a in ipairs(catalogos["datos/habilidades.json"].arboles) do a.apagado = not prendido or nil end
  package.loaded.gatos_vs_perros = nil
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
  game = require("gatos_vs_perros")
  enviados, tick = {}, 0
  D = { broadcast_message = function(op, datos, a) enviados[#enviados + 1] = { op = op, d = datos, a = a } end, match_kick = function() end, match_label_update = function() end }
  st = game.match_init({}, {})
end
local function entra(id, raza, x, z, clase, extra)
  local pr = { nivel = 60, exp = 0, puntos_stat = catalogos["datos/habilidades.json"].reglas.stats.puntos_por_nivel * 59 - 70, stats = { fuerza = 0, agilidad = 0, vitalidad = 30, inteligencia = 40, destreza = 0, suerte = 0 }, puntos_habilidad = 60, rangos = {},
    activas = { "", "", "", "" }, pasivas = {}, equipo = {}, inventario = {}, bolsa = {}, clase = clase, jurada = clase and true or nil }
  for k, v in pairs(extra or {}) do pr[k] = v end
  guardado[clave("personajes", "actual", id)] = { nombre = id, bando = raza:match("^gato_") and "gatos" or "perros", raza = raza, sexo = "macho", nivel = 60, x = x, y = 10, z = z, progreso = pr }
  st = game.match_join({}, D, tick, st, { { user_id = id, username = id, session_id = id } })
  local j = st.jugadores[id]
  j.x, j.y, j.z, j.a = x, 10, z, 0
  return j
end
local function aprende(j, activas, pasivas)
  for i, a in ipairs(activas) do j.progreso.activas[i], j.progreso.rangos[ID .. a] = ID .. a, 1 end      -- directo: acá no importa por dónde del árbol llegó a ellas
  for i, a in ipairs(pasivas or {}) do j.progreso.pasivas[i], j.progreso.rangos[ID .. a] = ID .. a, 1 end
end
local function pasan(ticks, mensajes)
  for i = 1, ticks do
    tick = tick + 1
    st = game.match_loop({}, D, tick, st, i == 1 and mensajes or {}) or st
  end
end
local function manda(id, op, datos) return { op_code = op, data = datos, sender = { user_id = id, username = id, session_id = id } } end
-- La lanza y devuelve la «v» que vieron los demás: nil si el servidor no la dejó pasar, 0 si no llevaba nada
local function lanza(id, h, v)
  enviados = {}
  pasan(1, { manda(id, OP_HABILIDAD, { id = ID .. h, x = 0, z = 0, dx = 0, dz = 1, px = 0, pz = 4, v = v }) })
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.lanzador == id and e.d.id == ID .. h then return e.d.v or 0 end end
end
local function golpes(a)
  local r = {}
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.n and e.d.atacante and e.d.danio and e.a and e.a[1] == st.jugadores[a].presencia then r[#r + 1] = e.d end end
  return r
end
local function pega(id, h, a, danio, veces)
  enviados = {}
  local L = {}
  for i = 1, veces or 1 do L[i] = manda(id, OP_HABILIDAD_GOLPE, { id = ID .. h, objetivo = a, danio = danio or 999999 }) end
  pasan(1, L)
  return golpes(a)
end
local function descansa(j) j.cd = {} end

-- Apagado: sus habilidades son las del Golden retriever, y las suyas no existen
arranca(false)
local R = { rangos = { golden_retriever__totem_de_vida = 5 }, puntos_habilidad = 55, activas = { "golden_retriever__totem_de_vida", "", "", "" } }
local j = entra("viejo", "perro_mastin_tibetano", 0, 0, "chaman", R)
ok(j.progreso.rangos.golden_retriever__totem_de_vida == 5 and j.progreso.activas[1] == "golden_retriever__totem_de_vida", "apagado, sigue con las del Chamán sanador")
j.progreso.activas[2], j.progreso.rangos[ID .. "zorro_de_fuego"] = ID .. "zorro_de_fuego", 1
entra("otro", "gato_maine_coon", 0, 3)
ok(lanza("viejo", "zorro_de_fuego", 0) == nil, "y las nuevas el servidor no las conoce")

-- Prendido: le vuelven los puntos; el Golden y el Labrador, como siempre
arranca(true)
R.rangos, R.activas = { golden_retriever__totem_de_vida = 5 }, { "golden_retriever__totem_de_vida", "", "", "" }
j = entra("viejo", "perro_mastin_tibetano", 0, 0, "chaman", R)
ok(next(j.progreso.rangos) == nil and j.progreso.puntos_habilidad == 60 and j.progreso.activas[1] == "" and j.progreso.nivel == 60, "al prenderlo le vuelven los puntos y no pierde nada")
R.rangos, R.activas = { golden_retriever__totem_de_vida = 5 }, { "golden_retriever__totem_de_vida", "", "", "" }
j = entra("golden", "perro_golden_retriever", 40, 0, "chaman", R)
ok(j.progreso.rangos.golden_retriever__totem_de_vida == 5, "el Golden retriever sigue con las suyas")

local cha = entra("cha", "perro_mastin_tibetano", 0, 0, "chaman")
local rival = entra("rival", "gato_maine_coon", 0, 4)
local amiga = entra("amiga", "perro_beagle", 1, 1)
local vm = cha.vida
rival.vida = 1e7
aprende(cha, { "totem_de_agua", "totem_de_tormenta", "aguila_del_trueno", "estampida" })

-- El tótem
ok(lanza("cha", "totem_de_agua", 3) == nil, "no puede llamar un tótem que no plantó")
ok(lanza("cha", "totem_de_agua", 1) == 1, "lo planta")
ok(lanza("cha", "totem_de_agua", 1) == nil, "plantarlo de nuevo, no: está recargando")
ok(lanza("cha", "totem_de_agua", 3) == 3, "llamarlo de vuelta, sí, y al tiro")
ok(lanza("cha", "totem_de_agua", 3) == nil, "dos veces no")
ok(#pega("cha", "totem_de_agua", "rival", nil, 20) == 8, "al volver le pega a ocho como mucho")
local tope = golpes("rival")[1].danio
descansa(cha)
ok(lanza("cha", "totem_de_agua", 2) == 1, "cambiarle el elemento a uno que no está es plantarlo")
ok(lanza("cha", "totem_de_tormenta", 2) == 2, "y si está, se lo cambia")
ok(lanza("cha", "totem_de_agua", 3) == nil and lanza("cha", "totem_de_tormenta", 3) == 3, "y ahora se lo llama con el otro")
descansa(cha)
lanza("cha", "totem_de_agua", 1)
pasan(16 * TICKS, {})
ok(lanza("cha", "totem_de_agua", 3) == nil, "cuando se acaba, ya no está")

-- Las mezclas y las caras
local AGUA_RAYO, ESTALLIDO = 2, 6
cha.chaman.caras, cha.chaman.duermen = 0, 0
descansa(cha)
ok(lanza("cha", "aguila_del_trueno", AGUA_RAYO) == 0 and cha.chaman.caras == 0, "sin tótem no hay mezcla")
descansa(cha)
lanza("cha", "totem_de_agua", 1)
descansa(cha)
ok(lanza("cha", "aguila_del_trueno", ESTALLIDO) == 0 and cha.chaman.caras == 0, "ni una que no corresponde")
descansa(cha)
ok(lanza("cha", "aguila_del_trueno", 1) == 0, "ni gigante, con otro elemento")
for i = 1, 3 do
  ok(lanza("cha", "estampida", 0) == nil, "con " .. (i - 1) .. " caras no hay estampida")
  descansa(cha)
  ok(lanza("cha", "aguila_del_trueno", AGUA_RAYO) == AGUA_RAYO and cha.chaman.caras == i, "corriente: enciende la cara " .. i)
end
descansa(cha)
ok(lanza("cha", "totem_de_tormenta", 2) == 2, "le cambia el elemento")
descansa(cha)
ok(lanza("cha", "aguila_del_trueno", 1) == 1 and cha.chaman.caras == 3, "águila gigante: rayo con rayo, y no enciende nada")
ok(lanza("cha", "estampida", 0) == 0 and cha.chaman.caras == 0, "con las tres, sale")
local g = pega("cha", "estampida", "rival", nil, 200)
ok(#g > 20 and #g <= 112, "sus golpes tienen un tope: " .. #g)
descansa(cha)
ok(lanza("cha", "totem_de_agua", 2) == 2, "agua otra vez")
descansa(cha)
lanza("cha", "aguila_del_trueno", AGUA_RAYO)
ok(cha.chaman.caras == 0, "después las caras duermen")
pasan(15 * TICKS, {})
descansa(cha)
lanza("cha", "totem_de_agua", 1)
descansa(cha)
lanza("cha", "aguila_del_trueno", AGUA_RAYO)
ok(cha.chaman.caras == 1, "a los 15 segundos se vuelven a encender")
g = pega("cha", "aguila_del_trueno", "rival")
ok(#g == 1 and g[1].danio > tope * 4.5 and g[1].danio < tope * 6 and not g[1].df, "el tope del águila gigante es cinco veces el del tótem, y la frena la defensa mágica (" .. tope .. " y " .. (g[1] and g[1].danio or 0) .. ")")
rival.x, rival.z = 0, 21
ok(#pega("cha", "aguila_del_trueno", "rival") == 1, "llega hasta donde puede estar el tótem")
rival.x, rival.z = 0, 24
ok(#pega("cha", "aguila_del_trueno", "rival") == 0, "más lejos, no")
rival.x, rival.z = 0, 4

-- Los apoyos: cada uno el suyo, y el tótem los sigue dando
local function apoyos(h, a, v, veces)
  enviados = {}
  local L = {}
  for i = 1, veces or 1 do L[i] = manda("cha", OP_HABILIDAD_APOYO, { id = ID .. h, objetivo = a, v = v }) end
  pasan(1, L)
  local r = {}
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.de == "cha" and e.d.id == ID .. h and e.a then r[#r + 1] = e.d.v end end
  return r
end
descansa(cha)
lanza("cha", "totem_de_agua", 1)
amiga.cura_permitida = 0
for i = 1, 5 do
  local r = apoyos("totem_de_agua", "amiga", 0)
  ok(#r == 1 and r[1] == 0, "el tótem la cura en el segundo " .. i)
  pasan(9, {})
end
local cura = amiga.cura_permitida
ok(cura > 0.25 * vm * 0.9 and cura < 0.25 * 3 * vm, "y le deja curarse lo que corresponde (" .. math.floor(cura) .. ")")
ok(#apoyos("totem_de_agua", "amiga", 7) == 0, "un apoyo que no existe, no")
ok(#apoyos("totem_de_agua", "rival", 0) == 0, "a los del otro bando, no")
ok(#apoyos("totem_de_agua", "amiga", 0, 400) < 160, "y no son infinitos")

-- Gran espíritu
aprende(cha, { "gran_espiritu", "cuervo_en_la_cabeza", "sombra_clavada", "vuelvete_raton" })
cha.chaman.caras, cha.chaman.duermen = 3, 0
amiga.ko, amiga.vida = 30, 0
ok(lanza("cha", "gran_espiritu", 0) == 0, "Gran espíritu")
apoyos("gran_espiritu", "amiga", 0)
ok(amiga.ko == 0 and amiga.vida > 0.38 * amiga.vm and amiga.vida < 0.42 * amiga.vm, "levanta al caído con 40% (" .. math.floor(100 * amiga.vida / amiga.vm) .. "%)")
ok(amiga.sin_ko_hasta > st.tick and cha.sin_ko_hasta > st.tick, "y por unos segundos nadie cae")
amiga.pendientes = { [1] = { atacante = "rival", danio = 1e6, hasta = tick + 50 } }
pasan(1, { manda("amiga", OP_GOLPE_RESULTADO, { n = 1, danio = 1e6 }) })
ok(amiga.ko == 0 and amiga.vida >= 1, "ni con un golpe enorme")

-- Las maldiciones y sus caras
cha.chaman = { caras = 0, puestas = {} }
descansa(cha)
ok(lanza("cha", "cuervo_en_la_cabeza", 5) == 0 and cha.chaman.caras == 0, "una maldición sola no enciende nada")
descansa(cha)
lanza("cha", "cuervo_en_la_cabeza", 0)
ok(cha.chaman.caras == 0, "ni la misma dos veces")
lanza("cha", "sombra_clavada", 0)
ok(cha.chaman.caras == 1, "otra distinta, sí")
lanza("cha", "vuelvete_raton", 0)
ok(cha.chaman.caras == 2, "y la tercera, otra")

-- Los estados nuevos
local function estado(tipo, s, v, extra)
  enviados = {}
  local d = { objetivo = "rival", tipo = tipo, s = s, v = v }
  for k, x in pairs(extra or {}) do d[k] = x end
  pasan(1, { manda("cha", 65, d) })
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.tipo == tipo and e.d.atacante == "cha" then return e.d end end
end
local OP_ESTADO
for op = 1, 120 do                                  -- el número de OP_ESTADO_PVP: el que contesta
  enviados = {}
  cha.cupo_estados = 12
  pasan(1, { manda("cha", op, { objetivo = "rival", tipo = "mojado", s = 4, v = 0 }) })
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.tipo == "mojado" then OP_ESTADO = op end end
  if OP_ESTADO then break end
end
ok(OP_ESTADO ~= nil, "mojado entra (" .. tostring(OP_ESTADO) .. ")")
local function pone(tipo, s, v, extra)
  enviados = {}
  cha.cupo_estados = 12
  local d = { objetivo = "rival", tipo = tipo, s = s, v = v }
  for k, x in pairs(extra or {}) do d[k] = x end
  pasan(1, { manda("cha", OP_ESTADO, d) })
  for _, e in ipairs(enviados) do if type(e.d) == "table" and e.d.tipo == tipo and e.d.atacante == "cha" then return e.d end end
end
local e = pone("clavado", 6, 2.4, { cx = 0.5, cz = 4.5 })
ok(e and e.s == 6 and e.v == 2.4 and e.cx == 0.5 and e.cz == 4.5, "clavado: dice dónde le clavaron la sombra")
e = pone("clavado", 6, 2.4, { cx = 60, cz = 60 })
ok(e and e.cx == nil, "pero no en la otra punta del mapa")
e = pone("raton", 3, 0)
ok(e and e.s <= 2, "ratón: entre jugadores, 2 segundos como mucho (" .. (e and e.s or -1) .. ")")
pasan(3 * TICKS, {})
e = pone("raton", 3, 0)
ok(e and e.r and e.f, "y no se puede encadenar: queda firme")
e = pone("cuervo", 8, 0)
ok(e and e.s == 8 and not e.r, "cuervo, 8 segundos")
ok(pone("hilo", 8, 0) and pone("sin_maldicion", 0.1, 0), "hilo, y la lechuza se las saca")
enviados = {}
rival.cupo_estados = 12
pasan(1, { manda("rival", OP_ESTADO, { objetivo = "cha", tipo = "sin_maldicion", s = 1, v = 0 }) })
local pasa = false
for _, x in ipairs(enviados) do if type(x.d) == "table" and x.d.tipo == "sin_maldicion" then pasa = true end end
ok(not pasa, "sin_maldicion solo la manda este Chamán")
azar = 0
e = pone("cuervo", 8, 0)
ok(e and (e.r or false) == ((rival.progreso.stats.inteligencia or 0) > 0), "la Inteligencia puede resistirlo")
azar = 0.999

-- Vuelta del otro lado: entre jugadores la decide el servidor
aprende(cha, { "gran_espiritu", "cuervo_en_la_cabeza", "sombra_clavada", "vuelvete_raton" }, { "vuelta_del_otro_lado", "paso_de_espiritu" })
cha.sin_ko_hasta, cha.vida, cha.ko, cha.evitados = nil, 50, 0, {}
local function mata()
  enviados = {}
  cha.pendientes = { [1] = { atacante = "rival", danio = 5000, hasta = tick + 50 } }
  pasan(1, { manda("cha", OP_GOLPE_RESULTADO, { n = 1, danio = 5000 }) })
  for _, x in ipairs(enviados) do if type(x.d) == "table" and x.d.objetivo == "cha" and x.d.vm then return x.d end end
end
local d = mata()
ok(d and d.sv == "vuelta" and cha.ko == 0 and cha.vida >= 1, "iba a caer: el servidor le avisa que vuelve")
cha.cura_permitida = 0
ok(lanza("cha", "vuelta_del_otro_lado", 0) == 0, "su juego contesta, y los demás lo ven caer y levantarse")
ok(cha.cura_permitida >= 0.35 * cha.vm, "y puede curarse el 35%")
ok(lanza("cha", "vuelta_del_otro_lado", 0) == nil, "una sola vez")
d = mata()
ok(d and not d.sv and cha.ko == 0, "mientras se levanta no lo pueden matar")
pasan(4 * TICKS, {})
cha.vida = 50
d = mata()
ok(d and not d.sv and cha.ko > 0, "la segunda vez, cae de verdad")
cha.ko, cha.vida = 0, vm
descansa(cha)
ok(lanza("cha", "paso_de_espiritu", 0) == 0 and lanza("cha", "paso_de_espiritu", 0) == nil, "Paso de espíritu se ve, y no más de una vez cada 40 s")
j = st.jugadores.golden
j.vida, j.ko, j.evitados = 50, 0, {}
j.pendientes = { [1] = { atacante = "rival", danio = 5000, hasta = tick + 50 } }
pasan(1, { manda("golden", OP_GOLPE_RESULTADO, { n = 1, danio = 5000 }) })
ok(j.ko > 0, "a los otros chamanes no les pasa")

-- El prestado de la misión trae las suyas
local P54 = 54
local nuevo = entra("prueba", "perro_mastin_tibetano", 2, 2)
pasan(1, { manda("prueba", P54, { op = "prestar", id = "chaman" }) })
nuevo = st.jugadores.prueba
local suyas = 0
for id in pairs(nuevo.progreso.rangos) do if id:sub(1, #ID) == ID then suyas = suyas + 1 else suyas = -99 end end
ok(nuevo.progreso.clase == "chaman" and suyas > 4 and nuevo.progreso.activas[1]:sub(1, #ID) == ID, "el prestado de la misión trae sus habilidades (" .. suyas .. ")")
ok(nuevo.progreso.equipo.arma ~= nil, "y un tótem de los de siempre")

if fallas > 0 then print(("CHAMAN: %d de %d MAL"):format(fallas, n)) os.exit(1) end
print(("CHAMAN OK: %d comprobaciones"):format(n))
