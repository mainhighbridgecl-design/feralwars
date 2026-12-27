-- Mascotas en el servidor (servidor/modulos/mascotas.lua) con la partida de verdad: de quién son, cuál lleva, qué ven los demás y el techo de
-- lo que hacen. Desde la raíz: python3 pruebas/lua.py mascotas
local catalogos = dofile(arg[1])
local function copiar(x)
  if type(x) ~= "table" then return x end
  local t = {}
  for k, v in pairs(x) do t[k] = copiar(v) end
  return t
end
local guardado, versiones, conflicto = {}, 0, 0
local RPCS = {}
local game, st
local tick = 0
local mandado = {}
local D = { broadcast_message = function(op, d, para) mandado[#mandado + 1] = { op = op, d = d, para = para } end, match_kick = function() end }
local function llave(q) return q.collection .. "/" .. q.key .. "/" .. (q.user_id or "") end
local falla = false
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return copiar(x) end, time = function() return 600000 end,
  register_rpc = function(f, n) RPCS[n] = f end, logger_error = error, logger_info = function() end, logger_warn = function() end,
  file_read = function(ruta) return assert(catalogos[ruta], ruta) end, storage_list = function() return {} end,
  storage_read = function(rs)
    if falla then error("la base de datos no responde") end
    local r = {}
    for _, q in ipairs(rs) do
      local v = guardado[llave(q)]
      if v then r[#r + 1] = { collection = q.collection, key = q.key, user_id = q.user_id, value = copiar(v.value), version = v.version } end
    end
    return r
  end,
  storage_write = function(rs)
    for _, w in ipairs(rs) do
      local hay = guardado[llave(w)]
      if w.collection == "mascotas" and w.key == "mias" then
        if conflicto > 0 then                               -- otro lo escribió justo antes
          conflicto = conflicto - 1
          versiones = versiones + 1
          guardado[llave(w)] = guardado[llave(w)] or { value = { tiene = {} } }
          guardado[llave(w)].version = "v" .. versiones
          error("Storage write rejected - version check failed.")
        end
        if w.version == "*" and hay then error("ya existe") end
        if w.version and w.version ~= "*" and (not hay or hay.version ~= w.version) then error("versión vieja") end
      end
      versiones = versiones + 1
      guardado[llave(w)] = { value = copiar(w.value), version = "v" .. versiones, escribe = w.permission_write }
    end
  end,
  storage_delete = function(rs) for _, q in ipairs(rs) do guardado[llave(q)] = nil end end,
  match_list = function() return { { match_id = "m", label = "mundo" } } end,
  match_signal = function(_, d) local s, r = game.match_signal({}, D, tick, st, d) st = s return r end,
  users_get_username = function() return {} end, users_get_id = function() return {} end,
}
package.path = "servidor/modulos/?.lua;" .. package.path
game = require("gatos_vs_perros")

local total = true
local function ok(si, que)
  print((si and "  OK   " or "  FALLA ") .. que)
  total = total and si and true or false
end
local function ses(id) return { user_id = id, username = id, session_id = id } end
local function persona(id, bando, raza, x, z)
  guardado["personajes/actual/" .. id] = { value = { nombre = id, bando = bando, raza = raza, sexo = "macho", nivel = 30, oro = 0, x = x, y = 10, z = z,
    progreso = { nivel = 30, exp = 0, puntos_stat = 0, stats = { fuerza = 20, vitalidad = 9 }, puntos_habilidad = 30, rangos = {},
      activas = { "", "", "", "" }, pasivas = { "", "" }, equipo = {}, inventario = {}, bolsa = {} } }, version = "p" }
end
local function entrar(id) st = game.match_join({}, D, tick, st, { ses(id) }) end
local function paso(ms)
  tick = tick + 1
  mandado = {}
  local l = {}
  for _, m in ipairs(ms or {}) do l[#l + 1] = { sender = ses(m[1]), op_code = m[2], data = m[3] } end
  st = game.match_loop({}, D, tick, st, l)
end
local function hacia(id, op, que)                             -- lo que le llegó a ese jugador
  local r = {}
  for _, m in ipairs(mandado) do
    if m.op == op and (not que or m.d.que == que) then
      if not m.para then r[#r + 1] = m.d
      else for _, p in ipairs(m.para) do if p.user_id == id then r[#r + 1] = m.d end end end
    end
  end
  return r
end
local function mueve(id, pt, pe, dx) local j = st.jugadores[id] return { id, 1, { x = j.x + (dx or 0), y = j.y, z = j.z, a = 0, g = 0, m = false, pt = pt, pe = pe } } end
local function visto(id)
  for _, m in ipairs(mandado) do if m.op == 10 then for _, j in ipairs(m.d) do if j.id == id then return j end end end end
  return {}
end

-- lejos de las bases y de los monstruos: los cuatro en el mismo lugar
local X, Z = 900, 300
persona("ana", "gatos", "gato_maine_coon", X, Z)
persona("bea", "gatos", "gato_maine_coon", X + 2, Z)
persona("tom", "perros", "perro_rottweiler", X + 4, Z)
persona("leo", "gatos", "gato_maine_coon", X + 60, Z)
st = game.match_init({}, {})
for _, id in ipairs({ "ana", "bea", "tom", "leo" }) do entrar(id) end
for id, x in pairs({ ana = X, bea = X + 2, tom = X + 4, leo = X + 60 }) do st.jugadores[id].x, st.jugadores[id].z = x, Z end

print("1) Sin comprar nada no hay mascota")
paso({ mueve("ana", "zarpamiel", "m5") })
ok(st.jugadores.ana.pt == nil and visto("ana").pt == nil, "decir que la lleva no sirve")
paso({ { "ana", 86, { que = "elegir", id = "zarpamiel" } } })
ok(st.jugadores.ana.mascotas.elegida == "" and #hacia("ana", 87, "mias") == 1 and #hacia("ana", 87, "mias")[1].tiene == 0, "elegir una que no tiene: se le contesta que no tiene ninguna")

print("2) El panel las da y las quita")
ok(not pcall(RPCS.admin_mascotas, { user_id = "ana" }, { id = "ana", dar = "zarpamiel" }), "un jugador no se las puede dar solo")
ok(not pcall(RPCS.admin_mascotas, {}, { id = "ana", dar = "dragon" }), "una que no existe no se puede dar")
mandado = {}
local r = RPCS.admin_mascotas({}, { id = "ana", dar = "zarpamiel" })
local suya
for _, m in ipairs(r.mascotas) do if m.id == "zarpamiel" then suya = m end end
ok(#r.mascotas == 5 and suya.tiene and suya.como == "regalo", "queda guardada como regalo")
ok(#hacia("ana", 87, "mias") == 1 and hacia("ana", 87, "mias")[1].tiene[1] == "zarpamiel", "y estando conectada lo sabe al tiro")
ok(guardado["mascotas/mias/ana"].escribe == 0, "el jugador no puede escribir ahí")
conflicto = 2
RPCS.admin_mascotas({}, { id = "ana", dar = "lumisan" })
ok(guardado["mascotas/mias/ana"].value.tiene.lumisan and guardado["mascotas/mias/ana"].value.tiene.zarpamiel, "dos a la vez: no se pierde ninguna")
RPCS.admin_mascotas({}, { id = "ana", dar = "bastionte" })
RPCS.admin_mascotas({}, { id = "ana", quitar = "bastionte" })
ok(not guardado["mascotas/mias/ana"].value.tiene.bastionte, "quitar la quita")

print("3) Elegirla, llevarla y que se vea")
paso({ { "ana", 86, { que = "elegir", id = "zarpamiel" } } })
ok(guardado["mascotas/elegida/ana"].value.id == "zarpamiel", "queda elegida")
paso({ mueve("ana", "zarpamiel", "m12") })
ok(visto("ana").pt == "zarpamiel" and visto("ana").pe == "m12", "los demás la ven, y contra quién pelea")
paso({ mueve("ana", "cromante", "m12") })
ok(visto("ana").pt == nil, "una que no tiene no se ve")
paso({ mueve("ana", "zarpamiel", "<script>") })
ok(visto("ana").pe == "", "y lo raro en «contra quién» se borra")
st = game.match_leave({}, D, tick, st, { ses("ana") })
entrar("ana")
st.jugadores.ana.x, st.jugadores.ana.z = X, Z
ok(st.jugadores.ana.mascotas.elegida == "zarpamiel", "al volver a entrar sigue elegida")

print("4) Sus ataques los ven los que están cerca")
paso({ mueve("ana", "zarpamiel", "jtom") })
paso({ { "ana", 86, { que = "ataca", a = "furia", o = "jtom" } } })
ok(#hacia("tom", 87, "ataca") == 1 and hacia("tom", 87, "ataca")[1].id == "ana" and hacia("tom", 87, "ataca")[1].a == "furia", "Tom ve la furia")
ok(#hacia("leo", 87, "ataca") == 0 and #hacia("ana", 87, "ataca") == 0, "el que está lejos no, y a ella no se le repite")
paso({ { "ana", 86, { que = "ataca", a = "prisma", o = "jtom" } } })
ok(#hacia("tom", 87, "ataca") == 0, "un ataque que no es de ella no pasa")
local cuantas = 0
for _ = 1, 10 do paso({ { "ana", 86, { que = "ataca", a = "zarpazos", o = "jtom" } }, { "ana", 86, { que = "ataca", a = "zarpazos", o = "jtom" } } }) cuantas = cuantas + #hacia("tom", 87, "ataca") end
ok(cuantas < 9, "no se puede llenar de avisos (" .. cuantas .. " de 20 en un segundo)")

print("5) Pegarle a otro jugador")
local OP_ENTRANTE = 19
for _ = 1, 40 do paso() end
paso({ { "ana", 86, { que = "golpe", objetivo = "tom", danio = 12, a = "aranazo" } } })
ok(#hacia("tom", OP_ENTRANTE) == 1 and hacia("tom", OP_ENTRANTE)[1].danio == 12 and hacia("tom", OP_ENTRANTE)[1].fisico, "a uno del otro bando le llega")
paso({ { "ana", 86, { que = "golpe", objetivo = "bea", danio = 12, a = "aranazo" } } })
ok(#hacia("bea", OP_ENTRANTE) == 0, "a uno de su bando, no")
paso({ { "ana", 86, { que = "golpe", objetivo = "tom", danio = 99999, a = "aranazo" } } })
local f = math.max(55 + 5 * 22 + 2 * 29, 40 + 6 * 22 + 2 * 29)     -- Maine Coon: 20 puntos de Fuerza + 2 de su raza; su poder también sale de Fuerza
ok(hacia("tom", OP_ENTRANTE)[1].danio <= f * 1.1 * 0.09 * 1.5 + 1, "con tope por golpe: pidió 99999 y pasó " .. hacia("tom", OP_ENTRANTE)[1].danio)
for _ = 1, 60 do paso() end
local suma = 0
for _ = 1, 100 do paso({ { "ana", 86, { que = "golpe", objetivo = "tom", danio = 99999, a = "furia" } }, { "ana", 86, { que = "golpe", objetivo = "tom", danio = 99999, a = "furia" } } })
  for _, g in ipairs(hacia("tom", OP_ENTRANTE)) do suma = suma + g.danio end
  st.jugadores.tom.vida, st.jugadores.tom.pendientes, st.jugadores.tom.ko = 5000, nil, 0
end
ok(suma > 0 and suma / f < 3.2 + 0.75 * 10 + 1.5, string.format("y por segundo: en 10 s pudo quitar %.1f veces el ataque de su dueña", suma / f))
st.jugadores.tom.x = X + 40
paso({ { "ana", 86, { que = "golpe", objetivo = "tom", danio = 12, a = "aranazo" } } })
ok(#hacia("tom", OP_ENTRANTE) == 0, "lejos, no")
st.jugadores.tom.x = X + 4
paso({ mueve("ana", nil, nil) })
paso({ { "ana", 86, { que = "golpe", objetivo = "tom", danio = 12, a = "aranazo" } } })
ok(#hacia("tom", OP_ENTRANTE) == 0, "guardada, tampoco")

print("6) Los cantos de Lumisán")
paso({ { "ana", 86, { que = "elegir", id = "lumisan" } } })
paso({ mueve("ana", "lumisan", "") })
paso({ { "ana", 86, { que = "canto", a = "canto_verde", k = 0, para = { "bea" } } } })
ok(#hacia("bea", 87, "canto") == 0, "sin haber empezado a cantar no llega nada")
st.jugadores.ana.party, st.jugadores.bea.party = 1, 1
st.parties = { [1] = { miembros = { "ana", "bea" }, lider = "ana" } }
st.jugadores.bea.cura_permitida = 0
st.jugadores.ana.cura_permitida = 0
paso({ { "ana", 86, { que = "ataca", a = "canto_verde", o = "" } }, { "ana", 86, { que = "canto", a = "canto_verde", k = 0, para = { "bea", "tom", "leo" } } } })
local c = hacia("bea", 87, "canto")
ok(#c == 1 and c[1].cura == 5 and c[1].de == "ana", "a la de su grupo le llega, y cuánto lo dice el servidor (5 %)")
ok(#hacia("tom", 87, "canto") == 0 and #hacia("leo", 87, "canto") == 0, "al enemigo y al que está lejos, no")
ok(st.jugadores.bea.cura_permitida > 0 and st.jugadores.ana.cura_permitida > 0, "y las dos se pueden curar eso")
paso({ { "ana", 86, { que = "canto", a = "canto_verde", k = 0, para = { "bea" } } } })
ok(#hacia("bea", 87, "canto") == 0, "el primer golpe de cura va una sola vez")
local n = 0
for k = 1, 20 do paso({ { "ana", 86, { que = "canto", a = "canto_verde", k = k, para = { "bea" } } } }) n = n + #hacia("bea", 87, "canto") end
ok(n >= 6 and n <= 7, "y los compases son los que son (" .. n .. ")")
st.jugadores.ana.cura_permitida = 0
paso({ { "ana", 86, { que = "ataca", a = "canto_verde", o = "" } } })
ok(st.jugadores.ana.cura_permitida == 0, "repetirlo antes de tiempo no da más cura")

print("7) Pegarle a los monstruos: ayuda, pero no gana premios de jefe")
local function pelea(rango)
  local punto, i, ficha
  for k, p in ipairs(catalogos["datos/mundo/indice.json"].monstruos) do
    for _, m in ipairs(catalogos["datos/monstruos.json"].monstruos) do
      if not punto and m.id == p.tipo and (m.rango or "normal") == rango then punto, i, ficha = p, k - 1, m end
    end
  end
  local todos = #catalogos["datos/mundo/indice.json"].monstruos + #catalogos["datos/campamentos.json"].monstruos + #(catalogos["datos/aventura.json"].sucesos or {})
  local ana, bea = st.jugadores.ana, st.jugadores.bea
  ana.x, ana.z, bea.x, bea.z = punto.x + 1, punto.z, punto.x - 1, punto.z
  ana.party, bea.party, st.parties = nil, nil, {}
  local gen
  local function saluda()
    paso({ { "ana", 70, { v = 1, n = todos, zona = { { i = i, tipo = punto.tipo, gen = gen or -1, x = punto.x, z = punto.z } } } },
           { "bea", 70, { v = 1, n = todos, zona = { { i = i, tipo = punto.tipo, gen = gen or -1, x = punto.x, z = punto.z } } } } })
  end
  saluda()
  local fa = st.fauna[i]
  gen = fa.gen
  return { i = i, ficha = ficha, fa = fa, saluda = saluda, golpe = function(quien, n, m, p) return { quien, 71, { i = i, gen = gen, dano = n, m = m, p = p } } end }
end
paso({ { "ana", 86, { que = "elegir", id = "zarpamiel" } } })
paso({ mueve("ana", "zarpamiel", "") })
local p = pelea("normal")
local hp = p.fa.hp
paso({ mueve("ana", "zarpamiel", "m" .. p.i), p.golpe("ana", 30, true) })
ok(p.fa.hp == hp - 30 and p.fa.part.ana.d == 30 and p.fa.primero == "ana", "a uno normal le baja la vida y cuenta para su dueña")
paso({ p.golpe("ana", 99999, true) })
ok(p.fa.hp == hp - 30, "un golpe imposible no pasa")
local antes, dio = p.fa.hp, 0
for _ = 1, 30 do p.saluda() p.fa.hp = 1000000 for _ = 1, 3 do local h = p.fa.hp paso({ p.golpe("ana", 160, true) }) dio = dio + h - p.fa.hp end end
ok(dio > 0 and dio / f < 14 + 1.6 * 12 + 2, string.format("y por segundo tiene techo: en 12 s pudo %.1f veces el ataque de su dueña", dio / f))
p = pelea("jefe")
p.fa.dueno = "bea"
p.saluda()
p.fa.dueno = "bea"
hp = p.fa.hp
for _ = 1, 100 do paso() end
p.saluda()
p.fa.dueno = "bea"
paso({ p.golpe("ana", 40, true) })
ok(p.fa.hp < hp and not (p.fa.part and p.fa.part.ana) and not p.fa.primero, "a un jefe le baja la vida, pero no anota a su dueña")
ok(p.fa.dueno == "bea", "ni se lo quita al que lo está aguantando")
paso({ p.golpe("ana", 2, true, true) })
ok(p.fa.dueno == "ana", "salvo que lo provoque")
paso({ p.golpe("bea", 50) })
p.fa.hp = 20
paso({ p.golpe("ana", 40, true) })
ok(p.fa.hp == 0 and p.fa.ultimo_golpe == "bea", "si la mascota lo remata, el último golpe es del último jugador que le pegó")

print("8) En la batalla, según el modo")
local bg = game.match_init({}, { bg = "muerte", lista = { ana = "gatos", tom = "perros" }, gatos = { "ana" }, perros = { "tom" } })
local mundo = st
st = bg
st.jugadores = mundo.jugadores
st.jugadores.ana.pt = nil
st.jugadores.ana.mascotas = { tiene = { zarpamiel = {} }, elegida = "zarpamiel" }
local M = require("mascotas").crear(catalogos["datos/mascotas.json"], 10, { fuerza = function() return 100 end, modo_con_mascotas = function(m) return (catalogos["datos/battleground.json"].modos[m] or {}).mascotas == true end })
M.mover(st, st.jugadores.ana, { pt = "zarpamiel" })
ok(st.jugadores.ana.pt == nil, "a muerte: afuera")
catalogos["datos/battleground.json"].modos.muerte.mascotas = true
M.mover(st, st.jugadores.ana, { pt = "zarpamiel" })
ok(st.jugadores.ana.pt == "zarpamiel", "si el modo las deja, entra")
catalogos["datos/battleground.json"].modos.muerte.mascotas = false
st = mundo

print("9) Si la base de datos no responde")
local jj = { presencia = ses("ana") }
falla = true
M.entrar(D, "ana", jj)
falla = false
ok(jj.mascotas and jj.mascotas.elegida == "", "entra igual, sin mascota")
assert(total, "MASCOTAS: hay fallas")
print("MASCOTAS OK")
