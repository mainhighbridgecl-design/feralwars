-- Guardado del personaje en el servidor (servidor/modulos/gatos_vs_perros.lua): que nunca vuelva a nivel 1.
-- Desde la raíz: python3 pruebas/guardado.py   (arma los catálogos y corre esto con lua 5.3/5.4 o texlua)
-- Con un segundo argumento (carpeta de módulos) corre lo mismo contra otra versión del servidor.
local catalogos = dofile(arg[1])
local carpeta = arg[2] or "servidor/modulos"

local function copiar(x)
  if type(x) ~= "table" then return x end
  local t = {}
  for k, v in pairs(x) do t[k] = copiar(v) end
  return t
end

-- almacenamiento en memoria: guardado[coleccion][clave][usuario] = valor
local guardado, avisos, escrituras, rpc = {}, {}, 0, {}
local falla_escritura = false
local function poner(c, k, u, v)
  guardado[c] = guardado[c] or {}
  guardado[c][k] = guardado[c][k] or {}
  guardado[c][k][u] = copiar(v)
end
local function sacar(c, k, u)
  return guardado[c] and guardado[c][k] and guardado[c][k][u]
end
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return x end, time = function() return 600000 end,
  register_rpc = function(f, nombre) rpc[nombre] = f end, logger_error = error,
  logger_info = function(m) if os.getenv("VER") then print("info: " .. m) end end,
  logger_warn = function(m) avisos[#avisos + 1] = m if os.getenv("VER") then print("warn: " .. m) end end,
  file_read = function(path) return assert(catalogos[path], path) end,
  storage_list = function() return {} end,
  storage_read = function(rs)
    local r = {}
    for _, q in ipairs(rs) do
      local v = sacar(q.collection, q.key, q.user_id)
      if v then r[#r + 1] = { collection = q.collection, key = q.key, user_id = q.user_id, value = copiar(v) } end
    end
    return r
  end,
  storage_write = function(rs)
    if falla_escritura then error("la base de datos no responde") end
    for _, w in ipairs(rs) do
      if w.collection == "personajes" and w.key == "actual" then escrituras = escrituras + 1 end
      poner(w.collection, w.key, w.user_id, w.value)
    end
  end,
  storage_delete = function(rs)
    for _, q in ipairs(rs) do
      if guardado[q.collection] and guardado[q.collection][q.key] then guardado[q.collection][q.key][q.user_id] = nil end
    end
  end,
  users_get_username = function() return {} end, users_get_id = function() return {} end,
}
package.path = carpeta .. "/?.lua;" .. package.path
local game = require("gatos_vs_perros")
local D = { broadcast_message = function() end, match_kick = function() end }

local function actual(id) return sacar("personajes", "actual", id) end

-- Monje (Siamés) de nivel 12 jugado harto rato: stats, árbol, equipo, inventario, bolsa y una montura
local function monje()
  return {
    nombre = "Monjecito", bando = "gatos", raza = "gato_siames", sexo = "macho", nivel = 12, oro = 340,
    progreso = { nivel = 12, exp = 50, puntos_stat = 23, stats = { fuerza = 6, vitalidad = 4 },      -- 3 puntos por nivel
                 puntos_habilidad = 9, rangos = { siames__rafaga_de_punos = 3 },
                 activas = { "siames__rafaga_de_punos", "", "", "" }, pasivas = { "", "" },
                 equipo = { casco = "casco_monje_superior", armadura = "armadura_monje_normal" },
                 inventario = { "casco_monje_normal" }, bolsa = { mat_1_a = 12, mat_1_b = 3 },
                 monturas = { "lince" }, montura = "lince" } }
end

local tick, st = 0, nil
local function sesion(id, s) return { user_id = id, username = id, session_id = s or id } end
local function nueva_partida()
  tick = 0
  st = game.match_init({}, {})
end
local function entrar(pr)
  assert(select(2, game.match_join_attempt({}, D, tick, st, pr, {})))
  st = game.match_join({}, D, tick, st, { pr })
end
local function paso(mensajes)
  tick = tick + 1
  st = game.match_loop({}, D, tick, st, mensajes or {}) or st
end
local function hasta_guardar()                      -- 10 s de partida: guardado periódico
  for _ = 1, 100 do paso() end
end
local ok_total = true
local function revisar(cond, texto)
  print((cond and "  OK   " or "  FALLA ") .. texto)
  ok_total = ok_total and cond
end

-- 0) Un guardado sano entra tal cual, sin rescate
print("0) Guardado sano")
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober"))
revisar(st.jugadores.rober.progreso.nivel == 12 and st.jugadores.rober.progreso.equipo.casco == "casco_monje_superior"
  and #avisos == 0, "entra en nivel 12 con todo y sin avisos")
-- subir de nivel con un monstruo: se guarda al tiro (sin esperar los 10 s)
local punto = catalogos["datos/mundo/indice.json"].monstruos[1]
local ficha
for _, f in ipairs(catalogos["datos/monstruos.json"].monstruos) do if f.id == punto.tipo then ficha = f end end
local j = st.jugadores.rober
j.x, j.y, j.z = punto.x + 0.5, 10, punto.z + 0.5
local falta = 0
do
  local n = j.progreso.nivel
  falta = math.floor(100 * n ^ 1.6 / 10 + 0.5) * 10 - j.progreso.exp
end
j.progreso.exp = j.progreso.exp + falta - 1
escrituras = 0
paso({ { op_code = 7, sender = sesion("rober"), data = { monstruo = ficha.id } } })
revisar(j.progreso.nivel == 13 and escrituras > 0 and actual("rober").progreso.nivel == 13, "subió a 13 con un " .. ficha.id .. " y quedó guardado al tiro")
game.match_leave({}, D, tick, st, { sesion("rober") })

-- Dos ejemplares pueden compartir diseño. El guardado y el rescate conservan la mano elegida.
do
  local viajero = monje()
  local eq = viajero.progreso.equipo
  for _, pieza in ipairs(catalogos["datos/forja.json"].piezas) do
    for _, casa in ipairs(pieza.razas) do
      if casa == "siames" and pieza.rareza == "normal" and pieza.tramo == 1 then eq[pieza.slot] = pieza.id end
    end
  end
  eq.anillo_1, eq.anillo_2 = "viaje_anillo_2", "viaje_anillo_1"
  local function partida(datos)
    poner("personajes", "actual", "rober", datos)
    nueva_partida()
    entrar(sesion("rober"))
    hasta_guardar()
    game.match_leave({}, D, tick, st, { sesion("rober") })
    return actual("rober").progreso.equipo
  end
  local n = #avisos
  local puesto = partida(viajero)
  local total = 0
  for k, id in pairs(puesto) do if eq[k] == id then total = total + 1 end end
  revisar(total == 14 and n == #avisos, "14 ranuras guardadas con los anillos intercambiados")
  eq.anillo_2 = eq.anillo_1
  puesto = partida(viajero)
  revisar(puesto.anillo_1 == "viaje_anillo_2" and puesto.anillo_2 == "viaje_anillo_2", "dos copias del mismo anillo")
  local anteriores = avisos
  avisos = {}
  eq.casco = "viaje_anillo_1"
  puesto = partida(viajero)
  revisar(not puesto.casco and puesto.anillo_1 == "viaje_anillo_2" and puesto.mochila == "viaje_mochila",
          "el rescate rechaza un anillo como casco y mantiene los demás accesorios")
  avisos = anteriores
end

-- 1) Lo que hizo volver al monje a nivel 1: un guardado que ya no pasa la validación porque cambiaron los datos
--    del juego (aquí: un casco que ya no existe, un material que se quitó y una montura que ya no está).
print("1) Guardado con cosas que ya no existen")
local m = monje()
m.progreso.equipo.casco = "casco_que_ya_no_existe"
m.progreso.bolsa.material_quitado = 5
table.insert(m.progreso.monturas, "montura_quitada")
poner("personajes", "actual", "rober", m)
nueva_partida()
entrar(sesion("rober"))
revisar(st.jugadores.rober.progreso.nivel == 12, "al entrar sigue en nivel 12 (antes: nivel 1)")
hasta_guardar()
local g = actual("rober")
revisar(g.progreso.nivel == 12 and g.nivel == 12, "lo guardado sigue en nivel 12")
revisar(g.progreso.stats.fuerza == 6 and (g.progreso.rangos.siames__rafaga_de_punos or 0) == 3, "conserva stats y árbol")
revisar(g.progreso.equipo.armadura == "armadura_monje_normal" and g.progreso.equipo.casco == nil, "solo sale el casco que no existe")
revisar(g.progreso.bolsa.mat_1_a == 12 and g.progreso.bolsa.material_quitado == nil, "bolsa sin el material quitado")
revisar(sacar("personajes", "respaldo_rescate", "rober") ~= nil, "queda respaldo del guardado original")
revisar(sacar("personajes", "respaldo", "rober") ~= nil, "queda respaldo de cómo estaba al entrar")
revisar(#avisos > 0 and avisos[1]:find("rescatado") ~= nil, "queda aviso en el registro del VPS (nivel WARN)")
game.match_leave({}, D, tick, st, { sesion("rober") })

-- 2) Puntos que no cuadran (p. ej. una regla del árbol que cambió): se devuelven, el nivel queda
print("2) Puntos que no cuadran")
m = monje()
m.progreso.puntos_stat = 7                          -- 10 puestos + 7 libres no cuadra con nivel 12 (son 33)
poner("personajes", "actual", "rober", m)
nueva_partida()
entrar(sesion("rober"))
local pr = st.jugadores.rober.progreso
revisar(pr.nivel == 12 and pr.puntos_stat == 33 and pr.puntos_habilidad == 12, "nivel 12 con todos sus puntos para repartir")
revisar(pr.equipo.casco == "casco_monje_superior", "no pierde el equipo")
game.match_leave({}, D, tick, st, { sesion("rober") })

-- 3) Se corta la conexión y vuelve a entrar antes de que salga la sesión vieja
print("3) Reconexión con la sesión vieja todavía adentro")
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober", "s1"))
st.jugadores.rober.progreso.exp = 900               -- progreso de la sesión que aún no se guardaba
st.jugadores.rober.oro = 999
entrar(sesion("rober", "s2"))                       -- volvió a entrar
revisar(st.jugadores.rober.progreso.exp == 900, "sigue con lo de la partida, no con lo guardado")
st = game.match_leave({}, D, tick, st, { sesion("rober", "s1") })   -- ahora sale la sesión vieja
revisar(st.jugadores.rober ~= nil, "sigue en la partida (antes: lo sacaba y no se guardaba nada más)")
paso({ { op_code = 3, sender = sesion("rober", "s1"), data = monje().progreso } })
revisar(st.jugadores.rober.progreso.exp == 900, "lo que manda la sesión vieja no cuenta")
st.jugadores.rober.progreso.exp = 1000
hasta_guardar()
revisar(actual("rober").progreso.exp == 1000 and actual("rober").oro == 999, "se sigue guardando la sesión nueva")
st = game.match_leave({}, D, tick, st, { sesion("rober", "s2") })
revisar(st.jugadores.rober == nil and actual("rober").progreso.exp == 1000, "al salir de verdad se guarda")

-- 4) Nunca se guarda encima un nivel más bajo del mismo personaje
print("4) No guardar un nivel más bajo encima")
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober"))
st.jugadores.rober.progreso = { nivel = 1, exp = 0, puntos_stat = 0, puntos_habilidad = 1, stats = {}, rangos = {},
  activas = { "", "", "", "" }, pasivas = { "", "" }, equipo = {}, inventario = {}, bolsa = {} }
hasta_guardar()
revisar(actual("rober").progreso.nivel == 12, "el guardado de nivel 1 se bloquea")
game.match_leave({}, D, tick, st, { sesion("rober") })
-- cambió de personaje (Tus personajes) antes de que la partida soltara al monje: no se le escribe encima al otro
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober"))
local otro = monje()
otro.nombre, otro.raza, otro.progreso.nivel = "Bigotes", "gato_maine_coon", 3
poner("personajes", "actual", "rober", otro)
hasta_guardar()
revisar(actual("rober").nombre == "Bigotes", "el otro personaje no se pisa")

-- 5) Nakama se apaga o reinicia: match_terminate guarda a todos
print("5) Apagar o reiniciar Nakama")
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober"))
paso()
st.jugadores.rober.progreso.exp = 777
st.jugadores.rober.x = 123.5
game.match_terminate({}, D, tick, st, 15)
revisar(actual("rober").progreso.exp == 777 and actual("rober").x == 123.5, "guarda antes de cerrar")

-- 6) La base de datos falla un momento: la partida no se cae y luego guarda
print("6) Falla de la base de datos")
falla_escritura = true
local ok = pcall(hasta_guardar)
revisar(ok and st ~= nil and st.jugadores.rober ~= nil, "la partida sigue (antes: se cerraba el mundo para todos)")
falla_escritura = false
st.jugadores.rober.progreso.exp = 778
hasta_guardar()
revisar(actual("rober").progreso.exp == 778, "guarda cuando la base de datos vuelve")

-- 7) Cada cambio se guarda al tiro (dentro de un segundo), y sin cambios no se escribe
print("7) Guardar cada cambio")
poner("personajes", "actual", "rober", monje())
nueva_partida()
entrar(sesion("rober"))
local function un_segundo() for _ = 1, 10 do paso() end end
un_segundo()
escrituras = 0
for _ = 1, 8 do un_segundo() end
revisar(escrituras == 0, "8 s sin ganar nada: no escribe")
j = st.jugadores.rober
j.progreso.exp = j.progreso.exp + 5
un_segundo()
revisar(actual("rober").progreso.exp == j.progreso.exp, "un poco de experiencia: guardada en menos de 1 s")
j.progreso.bolsa.mat_1_a = j.progreso.bolsa.mat_1_a + 1
un_segundo()
revisar(actual("rober").progreso.bolsa.mat_1_a == 13, "un material ganado: guardado en menos de 1 s")
escrituras = 0
j.oro = j.oro + 1
j.progreso.exp = j.progreso.exp + 1
table.insert(j.progreso.inventario, "casco_monje_normal")
un_segundo()
revisar(escrituras == 1 and actual("rober").oro == j.oro and #actual("rober").progreso.inventario == 2,
  "oro, experiencia y un ítem en el mismo segundo: una sola escritura")
-- lo que manda el cliente (gastar un punto) también
local mandado = actual("rober").progreso
mandado.stats.fuerza = (mandado.stats.fuerza or 0) + 1
mandado.puntos_stat = mandado.puntos_stat - 1
paso({ { op_code = 3, sender = sesion("rober"), data = mandado } })
un_segundo()
revisar(actual("rober").progreso.stats.fuerza == 7, "gastar un punto: guardado en menos de 1 s")

game.match_leave({}, D, tick, st, { sesion("rober") })

-- stats de antes de las 6 nuevas (dic 2026): se devuelven todos los puntos para repartirlos de nuevo
local viejo = monje()
viejo.progreso.stats = { vida = 4, fuerza = 3, critico = 2, defensa = 1, habilidad = 1 }
viejo.progreso.puntos_stat = 0
poner("personajes", "actual", "rober", viejo)
nueva_partida()
entrar(sesion("rober"))
local pv = st.jugadores.rober.progreso
local suma = 0
for _, v in pairs(pv.stats) do suma = suma + v end
revisar(suma == 0 and pv.puntos_stat == 33 and pv.stats.vida == nil and pv.stats.vitalidad == 0,
  "stats de antes: sus 33 puntos libres y las 6 nuevas en 0")
revisar(pv.nivel == 12 and (pv.rangos.siames__rafaga_de_punos or 0) == 3, "stats de antes: conserva nivel y árbol")

game.match_leave({}, D, tick, st, { sesion("rober") })

-- personajes de cuando se ganaba 1 punto por nivel (hasta el 27 dic 2026): reciben los 3 por nivel, todos libres y sin cobrar
print("Personajes de 1 punto por nivel")
for _, caso in ipairs({ { 12, 1, { fuerza = 6, vitalidad = 4 } }, { 2, 1, {} }, { 2, 0, { suerte = 1 } }, { 80, 0, { fuerza = 60, agilidad = 19 } }, { 41, 40, {} }, { 1, 0, {} } }) do
  local v = monje()
  v.nivel, v.progreso.nivel, v.progreso.exp, v.progreso.puntos_stat, v.progreso.stats = caso[1], caso[1], 0, caso[2], caso[3]
  v.progreso.puntos_habilidad, v.progreso.rangos, v.progreso.activas = caso[1], {}, { "", "", "", "" }
  poner("personajes", "actual", "rober", v)
  poner("personajes", "respaldo_rescate", "rober", nil)
  nueva_partida()
  entrar(sesion("rober"))
  local n = st.jugadores.rober.progreso
  local puestos = 0
  for _, x in pairs(n.stats) do puestos = puestos + x end
  revisar(n.nivel == caso[1] and puestos == 0 and n.puntos_stat == 3 * (caso[1] - 1) and st.jugadores.rober.oro == 340 and n.equipo.armadura == "armadura_monje_normal"
    and #n.inventario >= 1 and n.bolsa.mat_1_a == 12 and (caso[1] < 10 or sacar("personajes", "respaldo_rescate", "rober") == nil),   -- el casco es de nivel 10
    "nivel " .. caso[1] .. ": " .. n.puntos_stat .. " puntos libres, con su oro y su equipo")
  -- los reparte, sale y vuelve a entrar: se quedan como los dejó
  if caso[1] > 1 then
    local nuevo = actual("rober") and actual("rober").progreso or n
    nuevo = { nivel = n.nivel, exp = n.exp, puntos_stat = n.puntos_stat - 2, stats = { fuerza = 2 }, puntos_habilidad = n.puntos_habilidad, rangos = {}, activas = { "", "", "", "" },
      pasivas = { "", "" }, equipo = n.equipo, inventario = n.inventario, bolsa = n.bolsa, monturas = n.monturas, montura = n.montura }
    paso({ { op_code = 3, sender = sesion("rober"), data = nuevo } })
    hasta_guardar()
    game.match_leave({}, D, tick, st, { sesion("rober") })
    nueva_partida()
    entrar(sesion("rober"))
    n = st.jugadores.rober.progreso
    revisar(n.stats.fuerza == 2 and n.puntos_stat == 3 * (caso[1] - 1) - 2, "nivel " .. caso[1] .. ": lo que repartió sigue ahí al volver")
  end
  game.match_leave({}, D, tick, st, { sesion("rober") })
end
-- más de 89 puntos en un stat (99 con los 10 de base): lo que pasa vuelve a los libres
do
  poner("personajes", "actual", "rober", (function() local v = monje() v.nivel, v.progreso.nivel, v.progreso.exp = 80, 80, 0
    v.progreso.puntos_stat, v.progreso.stats, v.progreso.puntos_habilidad, v.progreso.rangos, v.progreso.activas = 237 - 89, { fuerza = 89 }, 80, {}, { "", "", "", "" } return v end)())
  nueva_partida()
  entrar(sesion("rober"))
  revisar(st.jugadores.rober.progreso.stats.fuerza == 89, "89 puntos en un stat: el tope")
  local n = st.jugadores.rober.progreso
  local pasado = { nivel = 80, exp = 0, puntos_stat = 237 - 95, stats = { fuerza = 95 }, puntos_habilidad = 80, rangos = {}, activas = { "", "", "", "" }, pasivas = { "", "" },
    equipo = n.equipo, inventario = n.inventario, bolsa = n.bolsa, monturas = n.monturas, montura = n.montura }
  paso({ { op_code = 3, sender = sesion("rober"), data = pasado } })
  revisar(st.jugadores.rober.progreso.stats.fuerza == 89 and st.jugadores.rober.progreso.puntos_stat == 237 - 89, "de 95 quedan 89 y 6 vuelven")
  game.match_leave({}, D, tick, st, { sesion("rober") })
end

-- 8) Los colores que eligió al crear su personaje: [pelaje, rayas, modelo de rayas, ojos]
print("8) Colores del personaje")
local function lista(t) return type(t) == "table" and table.concat(t, ",") or "nada" end
local function crear(id, nombre, tonos)
  return rpc.personaje_crear({ user_id = id }, { bando = "gatos", raza = "gato_maine_coon", sexo = "macho", nombre = nombre, tonos = tonos })
end
revisar(lista(crear("leo", "Leoncio", { 5, 1, 0, 8 }).tonos) == "5,1,0,8", "se guardan al crearlo")
revisar(crear("sol", "Solcito", { 0, 0, 0, 0 }).tonos == nil and crear("luna", "Lunita").tonos == nil, "los de siempre no ocupan lugar")
revisar(lista(rpc.personajes_lista({ user_id = "leo" }).ranuras[1].tonos) == "5,1,0,8", "salen en «Tus personajes»")
revisar(lista(crear("malo", "Tramposo", { "x", -3, 64, 2.7, 1 / 0, 0 / 0, {}, 63, 0, 0 }).tonos) == "0,0,0,2,0,0,0,63", "lo que no es un número de 0 a 63 cuenta como 0")
revisar(crear("malo2", "Tramposa", "hola").tonos == nil, "y si no es una lista, los de siempre")
local larga = {}
for i = 1, 40 do larga[i] = 1 end
revisar(#crear("malo3", "Tramposin", larga).tonos == 16, "nunca más de 16 números, mande lo que mande")
local estado
D.broadcast_message = function(op, datos) if op == 10 then estado = datos end end
nueva_partida()
entrar(sesion("leo"))
entrar(sesion("sol"))
for _, j2 in pairs(st.jugadores) do j2.x, j2.y, j2.z = 0, 10, 0 end
paso()
local ve = {}
for _, e in ipairs(estado) do ve[e.id] = e end
revisar(lista(ve.leo.tonos) == "5,1,0,8" and ve.sol.tonos == nil, "los demás jugadores los reciben")
st.jugadores.leo.progreso.exp = 5
un_segundo()
revisar(actual("leo").progreso.exp == 5 and lista(actual("leo").tonos) == "5,1,0,8", "siguen ahí después de guardar la partida")
st = game.match_leave({}, D, tick, st, { sesion("leo") })
revisar(lista(actual("leo").tonos) == "5,1,0,8" and lista(rpc.personaje_obtener({ user_id = "leo" }).tonos) == "5,1,0,8", "y al salir y volver a entrar")
-- el modelo de los ojos es el noveno número: se sumó el 28-dic-2026, con el servidor igual
revisar(lista(crear("mira", "Mirona", { 0, 0, 0, 0, 0, 0, 0, 0, 1 }).tonos) == "0,0,0,0,0,0,0,0,1", "el modelo de los ojos también se guarda")
entrar(sesion("mira"))
un_segundo()
st = game.match_leave({}, D, tick, st, { sesion("mira") })
revisar(lista(rpc.personaje_obtener({ user_id = "mira" }).tonos) == "0,0,0,0,0,0,0,0,1", "y sigue ahí al salir y volver a entrar")
crear("leo", "Leoncito", { 1 })
rpc.personaje_elegir({ user_id = "leo" }, { ranura = 1 })
local dos = rpc.personajes_lista({ user_id = "leo" }).ranuras
revisar(lista(dos[1].tonos) == "5,1,0,8" and lista(dos[2].tonos) == "1", "cada personaje con los suyos al cambiar de uno a otro")

-- 9) La peluquería: cambiarse los colores y la cara de un personaje ya creado, pagando oro
print("9) Peluquería")
local precio = catalogos["datos/mercado.json"].peluqueria
revisar(type(precio) == "number" and precio > 0, "el precio está en mercado.json: " .. tostring(precio) .. " de oro")
poner("personajes", "actual", "rober", monje())
local le_llega = {}
D.broadcast_message = function(op, datos, para)
  if op == 10 then estado = datos elseif para then le_llega[op] = datos end
end
nueva_partida()
entrar(sesion("rober"))
j = st.jugadores.rober
j.x, j.y, j.z = 0, 10, 0
local function pide(d) le_llega = {} paso({ { op_code = 53, sender = sesion("rober"), data = d } }) return le_llega[53] end
j.oro = precio - 1
local r = pide({ tonos = { 7, 1, 3, 8 }, ojos = 2, boca = 1 })
revisar(r and r.ok == false and j.tonos == nil and j.oro == precio - 1 and le_llega[39] ~= nil, "sin oro suficiente no cambia nada, y le avisa")
j.oro = precio + 7
r = pide({ tonos = { 7, 1, 3, 8 }, ojos = 2, boca = 1 })
revisar(r and r.ok and lista(r.tonos) == "7,1,3,8" and r.ojos == 2 and r.boca == 1 and j.oro == 7 and le_llega[38].oro == 7 and le_llega[38].ganado == -precio, "con oro: cobra " .. precio .. " y lo cambia")
revisar(lista(estado[1].tonos) == "7,1,3,8" and estado[1].ojos == 2, "los demás lo ven al tiro")
r = pide({ tonos = { 7, 1, 3, 8 }, ojos = 2, boca = 1 })
revisar(r and r.ok and j.oro == 7, "si pide lo mismo que ya tiene no le cobra")
un_segundo()
revisar(lista(actual("rober").tonos) == "7,1,3,8" and actual("rober").ojos == 2 and actual("rober").oro == 7, "queda guardado en menos de 1 s")
j.oro = precio * 2
r = pide({ tonos = { "x", 900 }, ojos = 99, boca = -4 })
revisar(r and r.ok and r.tonos == nil and r.ojos == 0 and r.boca == 0, "los números raros vuelven al de siempre")
st = game.match_leave({}, D, tick, st, { sesion("rober") })
D.broadcast_message = function() end

print(ok_total and "GUARDADO OK" or "GUARDADO CON FALLAS")
os.exit(ok_total and 0 or 1)
