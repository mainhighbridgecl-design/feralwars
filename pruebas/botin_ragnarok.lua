-- Refinado (+1..+10), sacar cartas pagando, barras de carta y botín sorteado en el servidor (gatos_vs_perros.lua).
-- Desde la raíz: python3 pruebas/botin_ragnarok.py   (arma los catálogos y corre esto con lua o texlua)
local catalogos = dofile(assert(arg[1], "falta el archivo de catálogos"))
local function copiar(x)
  if type(x) ~= "table" then return x end
  local t = {}
  for k, v in pairs(x) do t[k] = copiar(v) end
  return t
end
local base = catalogos["datos/mundo/indice.json"].monstruos[1]
local CASCO, ARMADURA = "f1_casco_pesado_epico", "f1_armadura_pesado_epico"
local usuarios, db = {}, {}
usuarios.ana = { user_id = "ana", username = "ana", session_id = "ana" }
db.ana = { nombre = "ana", raza = "gato_maine_coon", bando = "gatos", oro = 100000, x = base.x, y = 10, z = base.z,
           progreso = { nivel = 10, exp = 0, puntos_stat = 9, stats = {}, puntos_habilidad = 10,
                        activas = { "", "", "", "" }, pasivas = { "", "" },
                        inventario = { CASCO .. "|carta_cuervo|carta_raton_ladron" }, equipo = { armadura = ARMADURA },
                        bolsa = { mat_1_a = 999, mat_1_esencia = 50 },
                        barras = { raton_ladron = 120, no_existe = 5, cuervo = 1000 } } }
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return x end, time = function() return 600000 end,
  register_rpc = function() end, logger_error = error, logger_info = function(m) if os.getenv("VER") then print(m) end end,
  logger_warn = function(m) if os.getenv("VER") then print(m) end end,
  storage_list = function() return {} end,
  storage_read = function(rs)
    if rs[1].key == "actual" and db[rs[1].user_id] then return { { value = copiar(db[rs[1].user_id]) } } end
    return {}
  end,
  storage_write = function() end, storage_delete = function() end,
}
package.loaded.nakama.file_read = function(path) return assert(catalogos[path], path) end
package.path = "servidor/modulos/?.lua;" .. package.path
local game = require("gatos_vs_perros")
local st = game.match_init({}, {})
local llegados = {}                       -- op -> último mensaje
local D = { broadcast_message = function(op_code, d) llegados[op_code] = d end }
local tick = 0
assert(select(2, game.match_join_attempt({}, D, tick, st, usuarios.ana, {})))
game.match_join({}, D, tick, st, { usuarios.ana })
local function paso(op, datos)
  tick = tick + 1
  llegados = {}
  st = game.match_loop({}, D, tick, st, { { op_code = op, sender = usuarios.ana, data = datos } })
end
local yo = st.jugadores.ana
local pr = yo.progreso

-- barras: solo monstruos con carta y de 1 a 999
assert(pr.barras.raton_ladron == 120 and pr.barras.no_existe == nil and pr.barras.cuervo == nil, "barras validadas")

-- refinar con la pieza equivocada: no cobra
local oro0 = yo.oro
paso(47, { de = "inventario", clave = 0, pieza = CASCO })
assert(yo.oro == oro0, "pieza equivocada no cobra")

-- +1..+4 siempre salen; cobra oro (10 x nivel x tramo) y comunes (2 x nivel)
local pieza = CASCO .. "|carta_cuervo|carta_raton_ladron"
for n = 1, 4 do
  local oro, mat = yo.oro, pr.bolsa.mat_1_a
  paso(47, { de = "inventario", clave = 0, pieza = pieza })
  pieza = pr.inventario[1]
  assert(pieza == CASCO .. "|+" .. n .. "|carta_cuervo|carta_raton_ladron", "refinado +" .. n .. ": " .. pieza)
  assert(oro - yo.oro == 10 * n and mat - pr.bolsa.mat_1_a == 2 * n, "costo +" .. n)
  assert(llegados[49].ok == true and llegados[49].nivel == n and llegados[14].motivo == "refinado")
  assert(llegados[14].revision_bolsa == yo.revision_bolsa and llegados[38].oro == yo.oro)
end
-- hasta +10, con fallas que bajan un nivel; desde +6 gasta una esencia; nunca se rompe
local fallas, intentos = 0, 0
math.randomseed(7)
while not string.find(pieza, "|+10|", 1, true) do
  local antes = tonumber(string.match(pieza, "|%+(%d+)|"))
  pr.bolsa.mat_1_a, pr.bolsa.mat_1_esencia, yo.oro = 999, 50, 100000
  local esencia = pr.bolsa.mat_1_esencia
  paso(47, { de = "inventario", clave = 0, pieza = pieza })
  pieza = pr.inventario[1]
  local ahora = tonumber(string.match(pieza, "|%+(%d+)|"))
  assert(ahora == antes + 1 or ahora == antes - 1, "sube o baja uno")
  if ahora < antes then fallas = fallas + 1; assert(llegados[49].ok == false) end
  assert(esencia - pr.bolsa.mat_1_esencia == ((antes + 1 >= 6) and 1 or 0), "esencia desde +6")
  intentos = intentos + 1
  assert(intentos < 2000, "demasiados intentos")
end
assert(fallas > 0, "con esta semilla alguna vez falla")
-- en +10 ya no sube ni cobra
local oro = yo.oro
paso(47, { de = "inventario", clave = 0, pieza = pieza })
assert(yo.oro == oro and pr.inventario[1] == pieza, "+10 es el tope")
-- sin oro: no refina
yo.oro = 5
paso(47, { de = "equipo", clave = "armadura", pieza = ARMADURA })
assert(pr.equipo.armadura == ARMADURA and yo.oro == 5, "sin oro no refina")
yo.oro = 100000
paso(47, { de = "equipo", clave = "armadura", pieza = ARMADURA })
assert(pr.equipo.armadura == ARMADURA .. "|+1", "refina lo puesto: " .. pr.equipo.armadura)

-- sacar una carta: 50 x tramo de oro, vuelve a la bolsa, la pieza conserva refinado y la otra carta
oro = yo.oro
paso(48, { de = "inventario", clave = 0, pieza = pieza, n = 0 })
assert(pr.inventario[1] == CASCO .. "|+10|carta_raton_ladron", "carta sacada: " .. pr.inventario[1])
assert(pr.bolsa.carta_cuervo == 1 and oro - yo.oro == 50 and llegados[14].motivo == "carta")

-- antitrampa: el cliente no puede subir el refinado por su cuenta
local falso = copiar(pr)
falso.inventario[1] = CASCO .. "|+10|carta_raton_ladron"
falso.equipo.armadura = ARMADURA .. "|+9"
falso.revision_bolsa = yo.revision_bolsa
paso(3, falso)
assert(pr == yo.progreso and yo.progreso.equipo.armadura == ARMADURA .. "|+1", "refinado falso rechazado")
assert(llegados[14] and llegados[14].motivo == "refinado no válido")
-- pero sí puede mandar lo mismo (o soltar una pieza refinada) y mover piezas entre inventario y equipo
local bien = copiar(yo.progreso)
bien.equipo.casco = table.remove(bien.inventario, 1)
bien.revision_bolsa = yo.revision_bolsa
bien.barras = { raton_ladron = 500 }
paso(3, bien)
assert(yo.progreso.equipo.casco == CASCO .. "|+10|carta_raton_ladron", "progreso legítimo aceptado")
assert(yo.progreso.barras.raton_ladron == 120, "las barras de carta son las del servidor, no las del cliente")
-- con la revisión vieja (mandado antes del refinado) se descarta
local viejo = copiar(yo.progreso)
viejo.revision_bolsa = yo.revision_bolsa - 1
viejo.bolsa.mat_1_a = 999
paso(3, viejo)
assert(yo.progreso.bolsa.mat_1_a ~= 999, "revisión vieja descartada")
-- piezas mal armadas
local malo = copiar(yo.progreso)
malo.revision_bolsa = yo.revision_bolsa
malo.inventario = { CASCO .. "|+11", CASCO .. "|+0" }
local antes = yo.progreso
paso(3, malo)
assert(yo.progreso == antes, "+11 y +0 no valen")

-- botín sorteado en el servidor: cada derrota validada (con su oro) saca materiales y suma la barra de carta
local M = base.tipo                                   -- cabra_montes: normal, nivel 17 (tramo 2; dic 2026: las islas llegan hasta el nivel 20)
local function matar(monstruo)
  yo.derrotas = {}
  paso(7, { monstruo = monstruo })
  return llegados[50]
end
math.randomseed(11)
local rev = yo.revision_bolsa or 0
local b = matar(M)
assert(b and b.revision_bolsa == rev + 1 and yo.revision_bolsa == rev + 1, "el botín sube la revisión de la bolsa")
assert(yo.progreso.barras[M] == 2 and b.barras[M] == 2, "barra: 1000 / 500 derrotas = 2 por derrota")
local vistos, n_mat = {}, 0
for _ = 1, 300 do
  local antes = copiar(yo.progreso.bolsa)
  b = matar(M)
  for _, c in ipairs(b.cosas) do
    vistos[c.id] = true
    assert(yo.progreso.bolsa[c.id] == (antes[c.id] or 0) + c.n and b.bolsa[c.id] == yo.progreso.bolsa[c.id],
      "lo que dice el mensaje es lo que entró: " .. c.id)
    if c.id:match("^mat_2_") then n_mat = n_mat + c.n end
  end
end
assert(vistos.mat_2_a and vistos.mat_2_b and n_mat > 100, "materiales del tramo 2 (" .. n_mat .. ")")
assert(not vistos.mat_1_a, "solo del tramo del monstruo")
-- un monstruo de otra zona no da exp, oro ni botín
assert(matar("buho") == nil, "fuera de su zona no hay botín")
-- barra llena: entrega la carta y vuelve a 0
yo.progreso.barras[M] = 999
local cartas0 = yo.progreso.bolsa["carta_" .. M] or 0
b = matar(M)
assert(yo.progreso.bolsa["carta_" .. M] == cartas0 + 1 and yo.progreso.barras[M] == nil and b.barras[M] == 0,
  "barra llena da la carta")
-- bolsa llena: no entra y se avisa
yo.progreso.bolsa.mat_2_a, yo.progreso.bolsa.mat_2_b = 999, 999
local llena = false
for _ = 1, 30 do
  b = matar(M)
  for _, id in ipairs(b.llenas) do if id == "mat_2_a" or id == "mat_2_b" then llena = true end end
end
assert(llena and yo.progreso.bolsa.mat_2_a == 999, "bolsa llena")

-- antitrampa de la bolsa: el cliente no puede traer más materiales ni cartas que los que le dio el servidor
local tramposo = copiar(yo.progreso)
tramposo.revision_bolsa = yo.revision_bolsa
tramposo.bolsa.mat_3_esencia = (tramposo.bolsa.mat_3_esencia or 0) + 5
antes = yo.progreso
paso(3, tramposo)
assert(yo.progreso == antes and llegados[14].motivo == "botin no válido", "material inventado rechazado")
tramposo = copiar(yo.progreso)
tramposo.revision_bolsa = yo.revision_bolsa
tramposo.inventario[#tramposo.inventario + 1] = CASCO .. "|carta_cuervo"     -- una carta de la nada en una pieza
paso(3, tramposo)
assert(yo.progreso == antes and llegados[14].motivo == "botin no válido", "carta inventada rechazada")
-- gastar (forjar, usar) o poner una carta de la bolsa en una pieza sí vale
local legit = copiar(yo.progreso)
legit.revision_bolsa = yo.revision_bolsa
legit.bolsa.mat_2_a = 900
legit.bolsa.carta_cuervo = nil
legit.equipo.casco = CASCO .. "|+10|carta_raton_ladron|carta_cuervo"
paso(3, legit)
assert(yo.progreso.bolsa.mat_2_a == 900 and yo.progreso.equipo.casco == CASCO .. "|+10|carta_raton_ladron|carta_cuervo",
  "gastar y poner cartas vale")
print("BOTIN RAGNAROK (refinado, cartas, barras y botín en el servidor) OK")
