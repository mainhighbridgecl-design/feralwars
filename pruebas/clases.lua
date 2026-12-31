-- Las 3 clases de cada raza en el servidor: el arma prestada y las cuentas iguales a las del juego (pruebas/clases_raza.json), que el progreso de cada
-- mezcla sea válido, y probar, devolver y jurar una clase. La clase es para siempre. Desde la raíz: python3 pruebas/lua.py clases
local catalogos = dofile(arg[1])
local guardado, fallas, n, enviados = {}, 0, 0, {}
local function ok(si, que)
  n = n + 1
  if not si then fallas = fallas + 1 print("  FALLA " .. que) end
end
local function clave(c, k, u) return c .. "/" .. k .. "/" .. tostring(u) end
package.loaded.nakama = {
  json_decode = function(x) return x end, json_encode = function(x) return x end, time = function() return 600000 end,
  register_rpc = function() end, logger_error = error, logger_info = function() end, logger_warn = function(t) print("  AVISO " .. t) end,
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
local D = { broadcast_message = function(op, d, a) enviados[#enviados + 1] = { op = op, d = d, a = a } end, match_kick = function() end }

local vistas, hallado = {}, {}
local function busca(f, hondo)
  if vistas[f] or hondo > 6 then return end
  vistas[f] = true
  for i = 1, 255 do
    local nombre, v = debug.getupvalue(f, i)
    if not nombre then break end
    if (nombre == "P" or nombre == "poder_de" or nombre == "validar_progreso" or nombre == "enfriamiento_golpe") and not hallado[nombre] then hallado[nombre] = v end
    if type(v) == "function" then busca(v, hondo + 1) end
    if nombre == "P" and type(v) == "table" then for _, g in pairs(v) do if type(g) == "function" then busca(g, hondo + 1) end end end
  end
end
for _, f in pairs(game) do if type(f) == "function" then busca(f, 0) end end
local P, poder_de, validar = assert(hallado.P), assert(hallado.poder_de), assert(hallado.validar_progreso)
local copia = P.copia

local function igual(a, b)
  if type(a) ~= type(b) then return false end
  if type(a) == "number" then return math.abs(a - b) < 1e-6 end
  if type(a) ~= "table" then return a == b end
  for k, v in pairs(a) do if not igual(v, b[k]) then return false end end
  for k in pairs(b) do if a[k] == nil then return false end end
  return true
end

-- lo prestado sale igual que en el juego
local J = catalogos["pruebas/clases_raza.json"]
for _, c in ipairs(J.prestados) do
  local s = P.prestado(c.da.clase, c.nivel)
  for k, v in pairs(c.da) do ok(igual(s[k], v), c.da.clase .. " nivel " .. c.nivel .. ": " .. k .. " prestado") end
end

local st = game.match_init({}, {})
local function entrar(id, raza, pr)
  local bando = raza:match("^gato_") and "gatos" or "perros"
  guardado[clave("personajes", "actual", id)] = { nombre = id, bando = bando, raza = raza, sexo = "macho", nivel = pr.nivel, x = 0, y = 10, z = 0, progreso = pr }
  st = game.match_join({}, D, 0, st, { { user_id = id, username = id, session_id = id } })
  return st.jugadores[id]
end
local tick = 10
local function manda(id, op, datos)
  enviados = {}
  tick = tick + 1
  st = game.match_loop({}, D, tick, st, { { op_code = op, sender = { user_id = id, username = id, session_id = id }, data = datos } }) or st
  return st.jugadores[id]
end
local function aviso()
  for _, e in ipairs(enviados) do if type(e.d) == "table" and type(e.d.texto) == "string" then return e.d.texto end end
  return nil
end
local function nuevo(nivel, stats)
  local t = { fuerza = 0, agilidad = 0, vitalidad = 0, inteligencia = 0, destreza = 0, suerte = 0 }
  local suma = 0
  for k, v in pairs(stats or {}) do t[k] = v suma = suma + v end
  return { nivel = nivel, exp = 0, puntos_stat = 3 * (nivel - 1) - suma, stats = t, puntos_habilidad = nivel, rangos = {}, activas = { "", "", "", "" },
           pasivas = {}, equipo = {}, inventario = {}, bolsa = {} }
end

-- las cuentas de cada mezcla: stats de la raza, lo demás de la clase
for i, c in ipairs(J.casos) do
  local id, que = "c" .. i, c.raza .. " " .. c.clase .. ": "
  entrar(id, c.raza, nuevo(40))
  local j = manda(id, 54, { op = "prestar", id = c.clase })
  local pr = j.progreso
  ok(pr.clase == c.clase and pr.propio and pr.equipo.arma, que .. "la prueba")
  ok(P.vm_de(j) == c.vida_max, que .. "vida " .. P.vm_de(j) .. " y debía ser " .. c.vida_max)
  ok(poder_de(pr) == c.poder, que .. "poder " .. poder_de(pr) .. " y debía ser " .. c.poder)
  ok(igual(P.prob_critico(pr), c.prob_critico), que .. "crítico")
  ok(P.tras_defensa(j, 300, true) == c.quedan[1] and P.tras_defensa(j, 300, false) == c.quedan[2], que .. "defensas")
  -- entrar de nuevo con lo guardado: igual y sin rescate
  local antes = copia(guardado[clave("personajes", "actual", id)].progreso)
  st = game.match_leave({}, D, tick, st, { { user_id = id, username = id, session_id = id } }) or st
  st = game.match_join({}, D, tick, st, { { user_id = id, username = id, session_id = id } }) or st
  ok(st.jugadores[id].progreso.clase == c.clase and igual(st.jugadores[id].progreso.equipo, antes.equipo) and not guardado[clave("personajes", "respaldo_rescate", id)], que .. "vuelve a entrar igual")
end

-- la quest entera
local arma
for _, o in ipairs(catalogos["datos/forja.json"].piezas) do
  if o.slot == "arma" and o.rareza == "normal" and o.nivel <= 12 then for _, r in ipairs(o.razas) do if r == "siames" then arma = o.id end end end
end
local base = nuevo(12, { fuerza = 12 })
base.equipo.arma = arma
local j = entrar("ana", "gato_siames", base)
j = manda("ana", 54, { op = "prestar", id = "mago" })
ok(not j.progreso.clase and aviso(), "solo las 3 de su raza")
j = manda("ana", 54, { op = "prestar", id = "samurai" })
j = manda("ana", 54, { op = "prestar", id = "clerigo" })
ok(j.progreso.clase == "clerigo" and j.progreso.propio.equipo.arma == arma and j.progreso.propio.stats.fuerza == 12, "de una prestada a otra, lo suyo sigue guardado")
local estado
for _, e in ipairs(enviados) do if e.op == 10 or (type(e.d) == "table" and type(e.d[1]) == "table" and e.d[1].raza) then estado = e.d end end
local mia
for _, x in ipairs(estado or {}) do if x.id == "ana" then mia = x end end
ok(mia and mia.clase == "clerigo" and mia.raza == "gato_siames", "los demás ven su clase")
-- lo que mande el cliente mientras prueba no cambia lo prestado
local trampa = copia(j.progreso)
trampa.revision_bolsa = j.revision_bolsa
trampa.stats.inteligencia = 89
trampa.equipo = {}
trampa.propio, trampa.jurada = nil, true
j = manda("ana", 3, trampa)
ok(j.progreso.stats.inteligencia < 40 and j.progreso.equipo.arma and j.progreso.propio and not j.progreso.jurada, "el cliente no toca lo prestado ni se jura solo")
local otra = copia(j.progreso)
otra.revision_bolsa, otra.clase = j.revision_bolsa, "samurai"
j = manda("ana", 3, otra)
ok(j.progreso.clase == "clerigo", "el cliente no se cambia de clase por su cuenta: " .. tostring(j.progreso.clase))
-- sube de nivel con la prestada y la devuelve
j.progreso.nivel, j.progreso.puntos_stat, j.progreso.puntos_habilidad = 14, j.progreso.puntos_stat + 6, j.progreso.puntos_habilidad + 2
j = manda("ana", 54, { op = "devolver" })
ok(not j.progreso.clase and not j.progreso.propio and j.progreso.nivel == 14 and j.progreso.puntos_stat == 3 * 13 - 12 and j.progreso.puntos_habilidad == 14
  and j.progreso.stats.fuerza == 12 and j.progreso.equipo.arma == arma, "devuelve la prestada: lo suyo con los puntos de los niveles nuevos")
-- sin espacio no jura
j = manda("ana", 54, { op = "prestar", id = "clerigo" })
for i = 1, 40 do j.progreso.inventario[i] = arma end
j = manda("ana", 54, { op = "jurar", id = "clerigo" })
ok(not j.progreso.jurada and (aviso() or ""):find("2 espacios"), "sin espacio no jura: " .. tostring(aviso()))
j.progreso.inventario = {}
j = manda("ana", 54, { op = "jurar", id = "clerigo" })
local pr = j.progreso
ok(pr.jurada and pr.clase == "clerigo" and not pr.propio, "jura")
ok(pr.inventario[1] == arma and #pr.inventario == 1 and pr.equipo.arma ~= arma, "el arma vieja al inventario y una nueva puesta")
ok(pr.puntos_stat == 3 * 13 and pr.puntos_habilidad == 14 and next(pr.rangos) == nil, "todos sus puntos libres")
ok(guardado[clave("personajes", "actual", "ana")].progreso.jurada == true, "queda guardado")
for _, op in ipairs({ "jurar", "prestar" }) do
  j = manda("ana", 54, { op = op, id = "samurai" })
  ok(j.progreso.clase == "clerigo" and j.progreso.jurada and not j.progreso.propio and (aviso() or ""):find("para siempre"), op .. ": un segundo cambio se rechaza")
end
-- con su clase nueva aprende habilidades del Clérigo y no las del Monje
local suyo = copia(j.progreso)
suyo.revision_bolsa = j.revision_bolsa
local de = catalogos["datos/clases.json"].prestado.orden.clerigo[1]
suyo.rangos = { [de[1]] = 1 }
suyo.puntos_habilidad = 13
suyo.activas = { de[1], "", "", "" }
j = manda("ana", 3, suyo)
ok(j.progreso.rangos[de[1]] == 1, "aprende las del Clérigo")
local ajena = copia(j.progreso)
ajena.revision_bolsa = j.revision_bolsa
ajena.rangos, ajena.activas = { siames__golpe_de_palma = 1 }, { "", "", "", "" }
j = manda("ana", 3, ajena)
ok(next(j.progreso.rangos) == nil or j.progreso.rangos[de[1]] == 1, "no aprende las de otra clase")
-- muy chico, y uno de antes sin clase
j = entrar("bea", "perro_beagle", nuevo(9))
j = manda("bea", 54, { op = "prestar", id = "ninja" })
ok(not j.progreso.clase and (aviso() or ""):find("10"), "desde el nivel 10")
-- guardado con una clase que ya no existe: se rescata sin perder nivel
local roto = nuevo(20)
roto.clase, roto.jurada = "pirata", true
j = entrar("caro", "perro_beagle", roto)
ok(j.progreso.nivel == 20 and not j.progreso.clase and not j.progreso.jurada, "una clase que no existe no rompe el personaje")

-- El nuevo árbol del Mago: conserva los rangos que cumplen las nuevas filas y devuelve los demás.
local viejo = nuevo(12)
viejo.rangos = {esfinge__bola_de_fuego=5, esfinge__llama_viva=1, esfinge__dardo_de_fuego=1,
  esfinge__muro_de_llamas=4, esfinge__brasas=1}
viejo.activas = {"esfinge__bola_de_fuego","esfinge__muro_de_llamas","esfinge__dardo_de_fuego",""}
viejo.puntos_habilidad = 0
j = entrar("mago_migrado","gato_esfinge",viejo)
local r = j.progreso
ok(r.rangos.esfinge__bola_de_fuego==5 and r.rangos.esfinge__llama_viva==1 and r.rangos.esfinge__dardo_de_fuego==1
  and r.rangos.esfinge__brasas==1 and not r.rangos.esfinge__muro_de_llamas,"migración selectiva conserva rangos compatibles")
ok(r.puntos_habilidad==4 and r.activas[1]=="esfinge__bola_de_fuego" and r.activas[2]=="" and r.activas[3]=="esfinge__dardo_de_fuego",
  "devuelve 4 puntos y limpia solo el slot afectado")
ok(#r.pasivas==2,"las pasivas rediseñadas se activan automáticamente")
local otra = validar(copia(r),"gato_esfinge",{nivel=r.nivel,exp=r.exp,clase=r.clase})
ok(otra and igual(otra.rangos,r.rangos) and otra.puntos_habilidad==r.puntos_habilidad,"migración idempotente en siguiente guardado")
local arbol = {}
for _,raza in ipairs(catalogos["datos/habilidades.json"].razas) do
  if raza.id=="esfinge" then for _,rama in ipairs(raza.ramas) do
    for _,h in ipairs(rama.habilidades) do arbol[h.id]=h end
  end end
end
ok(arbol.esfinge__prision_de_hielo.fila==0 and arbol.esfinge__lanza_de_hielo.fila==1 and
  arbol.esfinge__fragmentos_de_hielo.fila==2 and arbol.esfinge__nova_helada.fila==3,"orden correcto de Hielo")
ok(arbol.esfinge__dardo_de_fuego.fila==1 and arbol.esfinge__muro_de_llamas.fila==2 and
  arbol.esfinge__descarga.fila==1 and arbol.esfinge__teletransporte.fila==2,"orden correcto Fuego y Electricidad")
for nivel=1,80 do
  local d=P.prestado("mago",nivel)
  local pr=nuevo(nivel)
  for k,v in pairs(d) do pr[k]=v end
  local limpio=validar(copia(pr),"gato_esfinge",{nivel=nivel,exp=0,clase="mago"})
  ok(limpio and igual(limpio.rangos,d.rangos) and limpio.puntos_habilidad==0,"Mago prestado legal a nv "..nivel)
end
local dom=P.prestado("mago",20)
dom.nivel,dom.raza=20,"esfinge"
dom.pasivas={}
local base=P.tope_habilidad({progreso=dom},"esfinge__bola_de_fuego",arbol.esfinge__bola_de_fuego.mecanica)
dom.pasivas={"esfinge__llama_viva"}
dom.rangos.esfinge__llama_viva=1
local con=P.tope_habilidad({progreso=dom},"esfinge__bola_de_fuego",arbol.esfinge__bola_de_fuego.mecanica)
ok(math.abs(con/base-1.15)<1e-6,"Maestría ígnea amplía tope PvP en 15%")
dom.pasivas={"esfinge__conductor"}
dom.rangos.esfinge__conductor=1
local el=P.tope_habilidad({progreso=dom},"esfinge__chispa",arbol.esfinge__chispa.mecanica)
dom.pasivas={}
local sin=P.tope_habilidad({progreso=dom},"esfinge__chispa",arbol.esfinge__chispa.mecanica)
ok(math.abs(el/sin-1.15)<1e-6,"Conducción amplía tope PvP eléctrico en 15%")
-- Primera fase del Arquero: conserva los IDs de guardado y valida el coeficiente AD.
local arquero={}
for _,raza in ipairs(catalogos["datos/habilidades.json"].razas) do
  if raza.id=="mau_egipcio" then for _,rama in ipairs(raza.ramas) do
    for _,h in ipairs(rama.habilidades) do arquero[h.id]=h end
  end end
end
local function arco(slug) return arquero["mau_egipcio__"..slug].mecanica end
local tri,eva,cono,carga,lluvia=arco("tiro_rapido"),arco("flecha_perforante"),arco("disparo_de_retirada"),arco("disparo_cargado"),arco("lluvia_de_flechas")
ok(tri.golpes==3 and tri.pct==85 and tri.cada==0.18 and tri.triple_flecha,"Ataque triple: tres impactos")
ok(eva.pct==150 and eva.forma=="proyectil" and not eva.perfora and eva.mov.sin_escalon and eva.mov.dist==4 and eva.mov.tipo=="atras","Disparo evasivo: un proyectil y retroceso limitado")
ok(cono.forma=="cono" and cono.estado.tipo=="empujado" and cono.estado.valor==2 and cono.pct==110,"Abanico: empuja en cono")
ok(carga.pct==320 and carga.carga.pct_min==120 and carga.carga.max==1.5,"Disparo cargado: rango de daño")
ok(lluvia.pct==100 and lluvia.golpes==6 and lluvia.cada==1 and lluvia.duracion==6,"Lluvia: seis impactos")
local a=P.prestado("arquero",40)
a.nivel,a.raza=40,"mau_egipcio"
for _,m in ipairs({tri,eva,cono,carga,lluvia}) do
  ok(m.escala_ad==1 and not m.escala_ap,"habilidad de arco escala solo AD")
  ok(math.abs(P.poder_habilidad(a,m)-P.poder_habilidad(a,{escala_ad=1}))<1e-6,"poder AD validado en servidor")
end
assert(fallas == 0, "CLASES: " .. fallas .. " fallas de " .. n)
print("CLASES OK: " .. n .. " comprobaciones")
