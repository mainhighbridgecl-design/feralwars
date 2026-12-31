-- Golpe básico de las clases de magia en el servidor (27 dic 2026): pega más lento, el daño suma una parte de su poder, y congelar, paralizar,
-- aturdir o petrificar con un golpe no se encadena, venga de quien venga. Desde la raíz: python3 pruebas/lua.py golpe_magico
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
local azar = 0.999                            -- lo que sale en cada tirada: 0,999 = nadie resiste ni saca crítico
math.random = function(a, b) if a == nil then return azar end return b and a or 1 end
local game = require("gatos_vs_perros")
local TABLA = catalogos["datos/habilidades.json"].reglas.golpe_magico
local TICKS, OP_MOVER, OP_ESTADO_PVP = 10, 1, 18

local enviados = {}
local D = { broadcast_message = function(op, datos) enviados[#enviados + 1] = { op = op, d = datos } end, match_kick = function() end, match_label_update = function() end }
local st = game.match_init({}, {})
local tick = 0
local function entra(id, raza, arma)
  local bando = raza:match("^gato_") and "gatos" or "perros"
  guardado[clave("personajes", "actual", id)] = { nombre = id, bando = bando, raza = raza, sexo = "macho", nivel = 40, x = 0, y = 10, z = 0,
    progreso = { nivel = 40, exp = 0, puntos_stat = 0, stats = { fuerza = 0, agilidad = 0, vitalidad = 14, inteligencia = 25, destreza = 0, suerte = 0 }, puntos_habilidad = 40, rangos = {},
      activas = { "", "", "", "" }, pasivas = { "", "" }, equipo = { arma = arma }, inventario = {}, bolsa = {} } }
  st = game.match_join({}, D, tick, st, { { user_id = id, username = id, session_id = id } })
  local j = st.jugadores[id]
  j.x, j.y, j.z, j.a = 0, 10, 0, 0
  return j
end
local function arma_de(raza)
  for _, o in ipairs(catalogos["datos/equipo.json"].objetos) do
    if o.slot == "arma" and (o.nivel or 1) <= 40 then for _, r in ipairs(o.razas or {}) do if r == raza then return o.id end end end
  end
end
local function pasan(ticks, mensajes)
  for i = 1, ticks do
    tick = tick + 1
    st = game.match_loop({}, D, tick, st, i == 1 and mensajes or {}) or st
  end
end
local function manda(id, op, datos) return { op_code = op, data = datos, sender = { user_id = id, username = id, session_id = id } } end
local function llegaron(tipo)
  local k, ult = 0, nil
  for _, e in ipairs(enviados) do if e.op == OP_ESTADO_PVP and e.d.tipo == tipo then k = k + 1 ult = e.d end end
  return k, ult
end

local mago = entra("mago", "gato_esfinge", arma_de("esfinge"))
local clerigo = entra("clerigo", "gato_angora", arma_de("angora"))
local guerrero = entra("guerrero", "gato_maine_coon", arma_de("maine_coon"))
local rival = entra("rival", "perro_rottweiler", arma_de("rottweiler"))
ok(mago and clerigo and guerrero and rival and (mago.progreso.equipo or {}).arma ~= nil, "entran los cuatro con su arma")
rival.x, rival.z = 0, 3
pasan(5, {})
rival.x, rival.z, rival.ko = 0, 3, 0

-- congela una vez; la segunda, de él o de otro, no entra hasta que pasa la espera
local s, espera = TABLA.clases["Mago"].agua.s, TABLA.inmune_s
enviados = {}
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "congelado", s = s, v = 0, b = true }) })
ok(llegaron("congelado") == 1, "el primero congela")
enviados = {}
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "paralizado", s = 0.7, v = 0, b = true }) })
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 0.7, v = 0, b = true }) })
ok(llegaron("paralizado") == 0 and llegaron("aturdido") == 0, "ningún otro golpe básico lo controla enseguida")
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 1, v = 0 }) })
ok(llegaron("aturdido") == 1, "una habilidad sí puede: la espera es solo de los golpes básicos")
pasan(math.floor((s + espera) * TICKS) - 6, {})
enviados = {}
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 0.7, v = 0, b = true }) })
ok(llegaron("aturdido") == 0, "sigue sin entrar justo antes de que se cumpla")
pasan(6, {})
-- no puede pedir más de lo que dice la tabla, ni un estado que su clase no tiene
enviados = {}
pasan(1, { manda("guerrero", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 1, v = 0, b = true }), manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "petrificado", s = 1, v = 0, b = true }) })
ok(llegaron("aturdido") == 0 and llegaron("petrificado") == 0, "cada clase, solo lo suyo")
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 9, v = 0, b = true }) })
local k, d = llegaron("aturdido")
ok(k == 1 and math.abs(d.s - TABLA.clases["Clérigo"].luz.s) < 1e-6 and d.b == true, "pasada la espera entra, y con lo que dura en la tabla")

-- Vitalidad: puede resistirlo (se avisa y no queda la espera), y la siguiente vez le entra
pasan(math.floor((s + espera) * TICKS) + 5, {})
enviados, azar = {}, 0
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 0.7, v = 0, b = true }) })
k, d = llegaron("aturdido")
ok(k == 1 and d.r == true and d.s == nil, "lo resiste con su Vitalidad y el servidor lo avisa")
enviados, azar = {}, 0.999
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 0.7, v = 0, b = true }) })
k, d = llegaron("aturdido")
ok(k == 1 and not d.r, "resistirlo no deja inmune")

-- aguante: entre todos, con habilidades, no lo dejan más de 2 s sin control; después queda firme 3 s
pasan(12 * TICKS, {})
enviados = {}
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "congelado", s = 1.5, v = 0 }) })
k, d = llegaron("congelado")
ok(k == 1 and d.s == 1.5, "el primer control entra entero")
pasan(9, {})
pasan(1, { manda("guerrero", OP_ESTADO_PVP, { objetivo = "rival", tipo = "aturdido", s = 1.5, v = 0 }) })
k, d = llegaron("aturdido")
ok(k == 1 and math.abs(d.s - 1) < 1e-6, "al segundo le queda lo que falta para los 2 s")
pasan(12, {})
enviados = {}
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "petrificado", s = 1, v = 0 }), manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "frenado", s = 2, v = 30 }) })
k, d = llegaron("petrificado")
ok(k == 1 and d.r and d.f and not d.s, "ya está firme: no le entra y se avisa")
k, d = llegaron("frenado")
ok(k == 1 and d.s == 2, "lo que no quita el control entra igual")
pasan(3 * TICKS, {})
enviados = {}
pasan(1, { manda("clerigo", OP_ESTADO_PVP, { objetivo = "rival", tipo = "petrificado", s = 1, v = 0 }) })
k, d = llegaron("petrificado")
ok(k == 1 and d.s == 1, "pasados los 3 s se lo puede controlar de nuevo")

-- el elemento del golpe lo ven los demás; uno inventado, no
pasan(1, { manda("mago", OP_MOVER, { x = mago.x, y = mago.y, z = mago.z, a = 0, ma = "electrico" }) })
ok(mago.ma == "electrico", "el servidor pasa el elemento del Mago")
pasan(1, { manda("mago", OP_MOVER, { x = mago.x, y = mago.y, z = mago.z, a = 0, ma = "oscuridad" }) })
ok(mago.ma == "electrico", "y no uno que su clase no tiene")
-- Rediseño del Mago: comprueba los cupos de impactos que realmente utiliza el servidor.
local vistos, limites = {}, nil
local function busca(f, depth)
  if vistos[f] or depth > 7 or limites then return end
  vistos[f] = true
  for i = 1, 255 do
    local nombre, v = debug.getupvalue(f, i)
    if not nombre then break end
    if nombre == "limites" then limites = v return end
    if type(v) == "function" then busca(v, depth + 1) end
    if nombre == "P" and type(v) == "table" then
      for _, g in pairs(v) do if type(g) == "function" then busca(g, depth + 1) end end
    end
  end
end
for _, f in pairs(game) do if type(f) == "function" then busca(f, 0) end end
assert(limites)
local hechizos = {}
for _, r in ipairs(catalogos["datos/habilidades.json"].razas) do
  if r.id == "esfinge" then for _, b in ipairs(r.ramas) do
    for _, h in ipairs(b.habilidades) do hechizos[h.id] = h end
  end end
end
local function mec(id) return hechizos["esfinge__" .. id].mecanica end
local function cupo(id, esperado, ventana)
  local n, ticks = limites(mec(id))
  ok(n == esperado and ticks >= ventana, "cupo y ventana: " .. id)
end
cupo("meteoro", 64, 60)
cupo("ventisca", 96, 60)
cupo("tormenta_electrica", 80, 50)
cupo("campo_estatico", 5, 15)
cupo("chispa", 1, 5)
cupo("descarga", 5, 10)
ok(mec("prision_de_hielo").estado.prob == 65 and mec("prision_de_hielo").estado.s == 3, "Sello glacial")
ok(mec("ventisca").estado.prob == 20 and mec("ventisca").congela_al == nil, "Ventisca congela por probabilidad")
ok(mec("teletransporte").mov.dist == 8 and hechizos.esfinge__teletransporte.enfriamiento == 35, "Paso relámpago")

-- Llamarada y estasis: pruebas de mensajes reales del match.
local llamarada, prision = "esfinge__dardo_de_fuego", "esfinge__fragmentos_de_hielo"
mago.progreso.activas[1], mago.progreso.rangos[llamarada] = llamarada, 1
mago.progreso.activas[2], mago.progreso.rangos[prision] = prision, 1
mago.x, mago.z, rival.x, rival.z = 0, 0, 0, 3
enviados = {}
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "revelar", s = 5 }) })
ok(llegaron("revelar") == 0, "sin lanzamiento no se puede revelar por 5 s")
pasan(1, { manda("mago", 4, { id = llamarada, x = 0, z = 0, dx = 0, dz = 1 }) })
pasan(1, { manda("mago", OP_ESTADO_PVP, { objetivo = "rival", tipo = "revelar", s = 9 }) })
k, d = llegaron("revelar")
ok(k == 1 and d.s == 5 and rival.revelado_hasta == tick + 50, "la llamarada revela 5 s como máximo")
pasan(1, { manda("rival", OP_MOVER, { x = rival.x, y = rival.y, z = rival.z, iv = true }) })
ok(not rival.iv, "no puede ocultarse durante revelado")
pasan(1, { manda("mago", 4, { id = prision, x = 0, z = 0, dx = 0, dz = 1 }) })
ok(mago.estasis_hasta == tick + 30, "estasis exacta de 3 s")
local x0, z0, vida0 = mago.x, mago.z, mago.vida
enviados = {}
pasan(1, { manda("mago", OP_MOVER, { x = x0 + 1, y = mago.y, z = z0 }),
  manda("rival", OP_ESTADO_PVP, { objetivo = "mago", tipo = "frenado", s = 2 }),
  manda("rival", 2, { objetivo = "mago", e = true, danio = 1000 }),
  manda("mago", 8, { n = 99, danio = 1000 }) })
ok(mago.x == x0 and mago.z == z0, "estasis bloquea movimiento")
ok(llegaron("frenado") == 0 and mago.vida == vida0 and next(mago.pendientes or {}) == nil, "estasis bloquea estados y golpes")
pasan(29, {})
ok(tick >= mago.estasis_hasta, "estasis expira a los 3 s")
enviados = {}
pasan(1, { manda("rival", OP_ESTADO_PVP, { objetivo = "mago", tipo = "frenado", s = 2 }) })
ok(llegaron("frenado") == 1, "puede recibir estados tras la estasis")
pasan(25, {})
pasan(1, { manda("rival", OP_MOVER, { x = rival.x, y = rival.y, z = rival.z, iv = true }) })
ok(rival.iv == true, "recupera la posibilidad de ocultarse al expirar")

-- Torrente: una ventana por pulso, un impacto por objetivo y cooldown desde el fin.
local canal, muro = "esfinge__columna_de_fuego", "esfinge__muro_de_llamas"
mago.progreso.activas[3], mago.progreso.rangos[canal] = canal, 1
mago.progreso.activas[4], mago.progreso.rangos[muro] = muro, 1
mago.x,mago.z,rival.x,rival.z=0,0,0,3
pasan(1,{manda("mago",4,{id=canal,canal="inicio"})})
ok(mago.canal and mago.canal.paso==0,"inicia canal sin daño")
pasan(1,{manda("mago",4,{id=canal,canal="pulso",paso=1,dx=0,dz=1})})
ok(mago.canal.paso==0,"no permite pulso prematuro")
pasan(4,{})
pasan(1,{manda("mago",4,{id=canal,canal="pulso",paso=1,dx=0,dz=1})})
ok(mago.canal.paso==1 and mago.lanzamientos[canal].golpes==8,"pulso válido")
pasan(1,{manda("mago",5,{id=canal,objetivo="rival",danio=100}),
  manda("mago",5,{id=canal,objetivo="rival",danio=100})})
ok(mago.lanzamientos[canal].golpes==7,"un impacto por objetivo en cada pulso")
pasan(1,{manda("mago",4,{id=canal,canal="fin"})})
ok(not mago.canal and mago.cd[canal]==tick+150 and mago.lanzamientos[canal].golpes==0,"al soltar cierra impactos y empieza CD15")
pasan(1,{manda("mago",4,{id=canal,canal="inicio"})})
ok(not mago.canal,"no reinicia durante CD")

-- El muro se genera desde la posición del servidor y bloquea exclusivamente al otro bando.
mago.x,mago.z,rival.x,rival.z,clerigo.x,clerigo.z=0,0,0,1,0,1
pasan(1,{manda("mago",4,{id=muro,c=1})})
pasan(8,{})
pasan(1,{manda("mago",4,{id=muro,dx=0,dz=1,px=123,pz=123})})
ok(st.muros_fuego and #st.muros_fuego==1 and st.muros_fuego[1].z==3,"muro ubicado desde el mago, no desde punto arbitrario")
pasan(1,{manda("rival",OP_MOVER,{x=0,y=rival.y,z=5}),manda("clerigo",OP_MOVER,{x=0,y=clerigo.y,z=5})})
ok(rival.z==1,"el enemigo no atraviesa ni con salto de posición")
ok(clerigo.z==5,"el aliado atraviesa libremente")
pasan(1,{manda("rival",OP_MOVER,{x=4,y=rival.y,z=1})})
pasan(1,{manda("rival",OP_MOVER,{x=4,y=rival.y,z=5})})
ok(rival.x==4 and rival.z==5,"el rival puede rodear el extremo")
pasan(1,{manda("rival",OP_MOVER,{x=0,y=rival.y,z=5})})
pasan(50,{})
pasan(1,{manda("rival",OP_MOVER,{x=0,y=rival.y,z=1})})
ok(#st.muros_fuego==0 and rival.z==1,"al extinguirse se puede pasar")

assert(fallas == 0, "GOLPE MAGICO: " .. fallas .. " fallas de " .. n)
print("GOLPE MAGICO OK: " .. n .. " comprobaciones")
