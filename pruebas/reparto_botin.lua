-- Reparto de experiencia y botín de los monstruos compartidos (fauna_astra.lua + gatos_vs_perros.lua).
-- Desde la raíz: python3 pruebas/reparto_botin.py   (arma los catálogos y corre esto con lua o texlua)
-- Sin argumento solo corre la parte de fauna_astra (reglas puras y anotaciones), que no necesita los catálogos.
local fauna = dofile("servidor/modulos/fauna_astra.lua")

-- ------------------------------------------------------------------ reglas (F.repartir)
local function todos() return true end
local function primero_azar() return 1 end
local function claves(t)
  local r = {}
  for k in pairs(t) do r[#r + 1] = k end
  table.sort(r)
  return table.concat(r, ",")
end
local function tiene(lista, x)
  for _, v in ipairs(lista or {}) do if v == x then return true end end
  return false
end

-- normal: todo para el primero que pegó (aunque otro lo remate)
local r = fauna.repartir("normal", { part = { a = { d = 10, r = 0, c = 0, n = 1 }, b = { d = 90, r = 0, c = 0, n = 2 } },
  primero = "a", ultimo_golpe = "b" }, todos, primero_azar)
assert(r.ganador == "a" and claves(r.exp) == "a" and claves(r.botin) == "a", "normal: primer golpe")
-- normal: si el primero ya no está, el que lo remató
r = fauna.repartir("normal", { part = {}, primero = "a", ultimo_golpe = "b" }, function(id) return id ~= "a" end,
  primero_azar)
assert(r.ganador == "b", "normal: primero ausente")

-- minijefe: más daño (b), más aguante (c) y último golpe (d); a solo participó: experiencia sí, botín no
local part = { a = { d = 5, r = 0, c = 0, n = 1 }, b = { d = 500, r = 0, c = 0, n = 2 },
               c = { d = 50, r = 900, c = 0, n = 3 }, d = { d = 40, r = 10, c = 0, n = 4 } }
r = fauna.repartir("minijefe", { part = part, primero = "a", ultimo_golpe = "d" }, todos, primero_azar)
assert(claves(r.exp) == "a,b,c,d", "minijefe: experiencia para todos")
assert(claves(r.botin) == "b,c,d", "minijefe: botín " .. claves(r.botin))
assert(tiene(r.botin.b, "mas_danio") and tiene(r.botin.c, "mas_aguante") and tiene(r.botin.d, "ultimo_golpe"))
-- minijefe solo: un único botín (los puestos no lo multiplican)
r = fauna.repartir("minijefe", { part = { a = { d = 900, r = 80, c = 0, n = 1 } }, primero = "a", ultimo_golpe = "a" },
  todos, primero_azar)
assert(claves(r.botin) == "a" and #r.botin.a == 3, "minijefe solo")

-- jefe: top daño, defensa, curación, primer golpe, último golpe y uno al azar del resto
part = { a = { d = 30, r = 0, c = 0, n = 1 }, b = { d = 800, r = 0, c = 0, n = 2 }, c = { d = 10, r = 700, c = 0, n = 3 },
         d = { d = 0, r = 0, c = 400, n = 4 }, e = { d = 20, r = 0, c = 0, n = 5 }, f = { d = 25, r = 0, c = 0, n = 6 },
         g = { d = 15, r = 0, c = 0, n = 7 }, h = { d = 12, r = 0, c = 0, n = 8 } }
local pedidos
r = fauna.repartir("jefe", { part = part, primero = "a", ultimo_golpe = "e" }, todos,
  function(n) pedidos = n return 2 end)
assert(tiene(r.botin.b, "mas_danio") and tiene(r.botin.c, "mas_aguante") and tiene(r.botin.d, "mas_curacion"))
assert(tiene(r.botin.a, "primer_golpe") and tiene(r.botin.e, "ultimo_golpe"))
assert(pedidos == 3 and tiene(r.botin.g, "al_azar"), "jefe: al azar entre f, g y h")  -- orden de entrada: f, g, h
assert(claves(r.botin) == "a,b,c,d,e,g" and claves(r.exp) == "a,b,c,d,e,f,g,h", "jefe: " .. claves(r.botin))
-- jefe sin nadie que curó ni aguantó: esos puestos quedan vacíos; el ausente no recibe nada
r = fauna.repartir("jefe", { part = { a = { d = 100, r = 0, c = 0, n = 1 }, b = { d = 50, r = 0, c = 0, n = 2 },
                                      x = { d = 999, r = 0, c = 0, n = 3 } }, primero = "x", ultimo_golpe = "b" },
  function(id) return id ~= "x" end, primero_azar)
assert(claves(r.botin) == "a,b" and claves(r.exp) == "a,b" and tiene(r.botin.a, "mas_danio"), "jefe: ausente")

-- ------------------------------------------------------------------ anotaciones (daño, aguante, curación)
local api = fauna.crear({ monstruos = { { tipo = "oso", x = 0, z = 0 } } }, { monstruos = {} },
  { monstruos = { { id = "oso", rango = "minijefe", vida = 1000, velocidad = 3, reaparece = 30, ataque = 40,
                    enfriamiento = 1 } } }, 10)
local a, b, c = { x = 1, z = 0, ko = 0 }, { x = 2, z = 0, ko = 0 }, { x = 3, z = 0, ko = 0 }
local s = { tick = 2, jugadores = { a = a, b = b, c = c } }
local reparto, veces = nil, 0
local function premio(tipo, i, gen, rp) reparto, veces = rp, veces + 1 end
local function zona(id)
  api.recibir(s, id, s.jugadores[id], 70, { v = 1, n = 1, zona = { { i = 0, tipo = "oso", gen = 2, x = 0, z = 0 } } }, 0,
    premio)
end
local function op(id, n, d, lim) api.recibir(s, id, s.jugadores[id], n, d, lim or 2000, premio) end
for _, id in ipairs({ "a", "b", "c" }) do zona(id) end
local f = s.fauna[0]
op("b", 71, { i = 0, gen = 2, dano = 100 })                -- b pega primero y se vuelve el dueño
assert(f.primero == "b" and f.part.b.d == 100 and f.dueno == "b")
op("b", 77, { i = 0, gen = 2, d = 45 })                    -- el oso le pega a b
op("b", 77, { i = 0, gen = 2, d = 45 })                    -- muy seguido: no cuenta
op("a", 77, { i = 0, gen = 2, d = 45 })                    -- a no lo mueve: no cuenta
op("b", 77, { i = 0, gen = 2, d = 500 })                   -- pasa del tope: no cuenta
assert(f.part.b.r == 45 and not f.part.a, "aguante validado")
api.curacion(s, "c", c, 300)                               -- c cura durante la pelea
assert(f.part.c.c == 300)
s.tick = 3
for _, id in ipairs({ "a", "b", "c" }) do zona(id) end
op("a", 71, { i = 0, gen = 2, dano = 2000 })               -- a lo remata (le quedaban 900: cuenta 900)
assert(veces == 1 and f.hp == 0 and f.part.a.d == 900 and f.ultimo_golpe == "a")
assert(claves(reparto.botin) == "a,b" and tiene(reparto.botin.a, "mas_danio") and tiene(reparto.botin.a, "ultimo_golpe")
  and tiene(reparto.botin.b, "mas_aguante") and claves(reparto.exp) == "a,b,c", "anotaciones: " .. claves(reparto.botin))
print("REPARTO (reglas y anotaciones) OK")

if not arg[1] then return end

-- ------------------------------------------------------------------ partida del mundo (party y mensaje 73)
local catalogos = dofile(arg[1])
local function json(x)
  if type(x) == "table" then
    local arr = #x > 0
    local campos = {}
    for k, v in pairs(x) do campos[#campos + 1] = (arr and "" or json(tostring(k)) .. ":") .. json(v) end
    return (arr and "[" or "{") .. table.concat(campos, ",") .. (arr and "]" or "}")
  end
  if type(x) == "string" then return string.format("%q", x) end
  return tostring(x)
end
local function copiar(x)
  if type(x) ~= "table" then return x end
  local t = {}
  for k, v in pairs(x) do t[k] = copiar(v) end
  return t
end
local base = catalogos["datos/mundo/indice.json"].monstruos[1]
local usuarios, db = {}, {}
for _, id in ipairs({ "ana", "bea", "cami", "dani" }) do
  usuarios[id] = { user_id = id, username = id, session_id = id }
  db[id] = { nombre = id, raza = "gato_maine_coon", bando = "gatos", oro = 0, x = base.x, y = 10, z = base.z,
             progreso = { nivel = 10, exp = 0, puntos_stat = 9, stats = {}, puntos_habilidad = 10,
                          activas = { "", "", "", "" }, pasivas = { "", "" }, inventario = {}, equipo = {}, bolsa = {} } }
end
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return x end, time = function() return 600000 end,
  register_rpc = function() end, logger_error = error, logger_info = function(m) if os.getenv("VER") then print(m) end end,
  storage_list = function() return {} end,
  storage_read = function(rs)
    if rs[1].key == "actual" and db[rs[1].user_id] then return { { value = copiar(db[rs[1].user_id]) } } end
    return {}
  end,
  storage_write = function() end, storage_delete = function() end,
}
-- el módulo lee los catálogos con nk.json_decode(nk.file_read(...)): acá file_read ya da la tabla (json_decode la deja igual)
package.loaded.nakama.file_read = function(path) return assert(catalogos[path], path) end
package.path = "servidor/modulos/?.lua;" .. package.path
local game = require("gatos_vs_perros")
local st = game.match_init({}, {})
local recibidos = {}
local D = { broadcast_message = function(op_code, d, destinos)
  if op_code == 73 then
    for _, pr in ipairs(destinos) do recibidos[#recibidos + 1] = { id = pr.user_id, d = d } end
  end
end }
local tick = 0
for id, pr in pairs(usuarios) do
  assert(select(2, game.match_join_attempt({}, D, tick, st, pr, {})))
  game.match_join({}, D, tick, st, { pr })
end
local function paso(mensajes)
  tick = tick + 1
  local lista = {}
  for _, m in ipairs(mensajes) do
    lista[#lista + 1] = { op_code = m[2], sender = usuarios[m[1]], data = m[3] }
  end
  st = game.match_loop({}, D, tick, st, lista)
end

-- los puntos como los arma fauna_astra (índice, campamentos y sucesos)
local fichas = {}
for _, m in ipairs(catalogos["datos/monstruos.json"].monstruos) do fichas[m.id] = m end
local puntos = {}
for _, fuente in ipairs({ catalogos["datos/mundo/indice.json"], catalogos["datos/campamentos.json"] }) do
  for _, p in ipairs(fuente.monstruos or {}) do
    if fichas[p.tipo] then puntos[#puntos + 1] = p end
  end
end
for _, p in ipairs(catalogos["datos/aventura.json"].sucesos or {}) do
  if fichas[p.tipo] then puntos[#puntos + 1] = p end
end
-- puntos de ese rango (sin los de clima); omitir: los que ya se probaron
local function punto(rango, omitir)
  for i, p in ipairs(puntos) do
    if not p.clima and fichas[p.tipo].rango == rango and not (omitir and omitir[i - 1]) then return i - 1, p end
  end
end

-- pelea: cada jugador consulta la zona y luego pega lo que diga golpes[id] por tick hasta que muere
local function pelear(i, p, quienes, golpes, aguante)
  for _, id in ipairs(quienes) do
    local j = st.jugadores[id]
    j.x, j.z, j.ko = p.x + 0.5, p.z + 0.5, 0
    j.derrotas = {}
  end
  recibidos = {}
  local gen
  for _ = 1, 400 do
    local ms = {}
    for _, id in ipairs(quienes) do
      ms[#ms + 1] = { id, 70, { v = 1, n = #puntos, zona = { { i = i, tipo = p.tipo, gen = gen or -1 } } } }
    end
    paso(ms)
    local f = st.fauna[i]
    gen = f.gen
    if #recibidos > 0 then break end
    ms = {}
    for _, id in ipairs(quienes) do
      for k = 1, (golpes[id] or 0) do ms[#ms + 1] = { id, 71, { i = i, gen = gen, dano = 50 } } end
      if aguante and aguante[id] and f.dueno == id then ms[#ms + 1] = { id, 77, { i = i, gen = gen, d = 1 } } end
    end
    paso(ms)
    if #recibidos > 0 then break end
  end
  local por = {}
  for _, x in ipairs(recibidos) do
    assert(not por[x.id], "dos premios al mismo jugador")
    por[x.id] = x.d
  end
  return por
end

-- normal sin party: todo para ana (pega primero), aunque bea pegue más
local i, p = punto("normal")
local exp_normal = fichas[p.tipo].exp
local por = pelear(i, p, { "ana", "bea" }, { ana = 1 }, nil)
-- ana pegó primero en el primer tick; desde ahí bea también pega
assert(por.ana and por.ana.botin == true and por.ana.exp == exp_normal and not por.bea, "normal sin party")

-- normal en party (exp compartida por defecto, botín individual)
paso({ { "ana", 41, { que = "party_invitar", nombre = "bea" } } })
paso({ { "bea", 41, { que = "party_aceptar" } } })
local pid = st.jugadores.ana.party
assert(pid and st.jugadores.bea.party == pid, "party")
st.fauna[i] = nil
por = pelear(i, p, { "ana", "bea" }, { ana = 1 }, nil)
local mitad = math.floor(exp_normal / 2 + 0.5)
assert(por.ana and por.bea and por.ana.exp == mitad and por.bea.exp == mitad, "exp compartida")
assert(por.ana.botin == true and por.bea.botin == false, "botín individual")

-- solo el líder cambia el reparto; botín por turnos y exp individual
paso({ { "bea", 41, { que = "party_reparto", exp = "individual", botin = "turnos" } } })
assert(st.parties[pid].reparto.exp == "compartida", "solo el líder")
paso({ { "ana", 41, { que = "party_reparto", exp = "individual", botin = "turnos" } } })
assert(st.parties[pid].reparto.exp == "individual" and st.parties[pid].reparto.botin == "turnos")
local duenos = {}
for vuelta = 1, 2 do
  st.fauna[i] = nil
  por = pelear(i, p, { "ana", "bea" }, { ana = 1 }, nil)
  assert(por.ana.exp == exp_normal and (not por.bea or por.bea.exp == 0), "exp individual")
  for id, d in pairs(por) do if d.botin then duenos[#duenos + 1] = id end end
end
table.sort(duenos)
assert(table.concat(duenos, ",") == "ana,bea", "botín por turnos: " .. table.concat(duenos, ","))
paso({ { "bea", 41, { que = "party_salir" } } })

-- minijefe: ana pega fuerte, bea aguanta, cami remata
-- (el servidor no premia un monstruo fuera de sus zonas: se prueba con el primer minijefe que sí está en la suya)
local probados = {}
repeat
  i, p = punto("minijefe", probados)
  assert(i, "ningún minijefe en su zona")
  probados[i] = true
  st.fauna[i] = nil
  por = pelear(i, p, { "ana", "bea", "cami", "dani" }, { ana = 6, cami = 1, dani = 0 }, { ana = true, bea = true })
until next(por)
assert(por.ana and por.ana.botin and por.ana.exp > 0, "minijefe: más daño")
local ultimo
for id, d in pairs(por) do if d.ultimo then ultimo = id end end
assert(ultimo and por[ultimo].botin, "minijefe: último golpe")
assert(not por.dani, "minijefe: dani no participó")
print("REPARTO (partida del mundo y party) OK")

-- Protocolo real del cadáver: habilitar clientes compatibles y matar con carta garantizada.
paso({{"ana",84,{op="estado"}},{"bea",84,{op="estado"}}})
i,p=punto("normal")
local ana,bea=st.jugadores.ana,st.jugadores.bea
ana.progreso.barras=ana.progreso.barras or {}
local carta="carta_"..p.tipo
ana.progreso.barras[p.tipo]=999
local antes=ana.progreso.bolsa[carta] or 0
st.fauna[i]=nil
por=pelear(i,p,{"ana","bea"},{ana=1},nil)
assert(por.ana.botin and not por.bea and (ana.progreso.bolsa[carta] or 0)==antes,"la carta está en el cadáver")
local cad
for id,c in pairs(st.cadaveres or {}) do
  if c.i==i and c.duenos["ana:ana"] then cad=id end
end
assert(cad,"se creó el cadáver en el match")
paso({{"bea",84,{op="recoger",id=cad}}})
assert((ana.progreso.bolsa[carta] or 0)==antes and st.cadaveres[cad],"otro jugador no recoge")
paso({{"ana",84,{op="recoger",id=cad}}})
assert((ana.progreso.bolsa[carta] or 0)>antes and not st.cadaveres[cad],"registro entrega una sola vez")
local nuevo=ana.progreso.bolsa[carta]
paso({{"ana",84,{op="recoger",id=cad}}})
assert(ana.progreso.bolsa[carta]==nuevo,"registro repetido no duplica")
paso({{"ana",84,{op="mascota",activa=true}}})
ana.progreso.barras[p.tipo]=999
st.fauna[i]=nil
por=pelear(i,p,{"ana","bea"},{ana=1},nil)
assert((ana.progreso.bolsa[carta] or 0)==nuevo)
for _=1,40 do paso({}) end
assert((ana.progreso.bolsa[carta] or 0)>nuevo,"la mascota recoge automáticamente por el match")
print("CADAVERES (match real: muerte, propiedad, registro y mascota) OK")
