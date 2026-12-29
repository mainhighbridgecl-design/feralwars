--[[
Gatos vs Perros — lógica del servidor (Nakama, runtime Lua). Fase 2: online.

- Personaje guardado en el servidor (colección "personajes", clave "actual", solo el servidor escribe):
  { bando, raza, nivel, x, y, z, progreso }   (x/y/z = última posición; nil hasta que entra al mundo)
  progreso = {nivel, exp, puntos_stat, puntos_habilidad, stats{}, rangos{}, activas[4], pasivas[] (todas las aprendidas)}
  (mismo formato que Progresion.a_diccionario() del cliente; reglas en juego3d/progresion/progresion.gd).
- RPC "personaje_obtener"  -> el personaje guardado o {} si no tiene.
- RPC "personaje_crear"    {bando, raza, nombre, sexo} -> lo valida (la raza debe ser de su bando, el nombre libre) y lo
                           guarda (nivel 1) como el personaje activo. sexo = "macho" o "hembra" (dic 2026: cambia solo
                           el modelo, juego3d/jugador/razas.gd); otro valor o sin sexo (personajes de antes) = macho.
                           {ojos, boca} (dic 2026): la cara elegida, números 0..OJOS_N-1 y 0..BOCAS_N-1 (Razas.OJOS /
                           Razas.BOCAS del cliente); otro valor o nada (personajes de antes) = 0, la cara de siempre.
                           {tonos} (dic 2026): los colores elegidos, [pelaje, rayas, modelo de rayas, ojos] (P.tonos);
                           sin tonos = los de siempre.
- HASTA 3 PERSONAJES por cuenta (dic 2026): el activo sigue en "personajes"/"actual" (todo lo demás lo lee de ahí) y
  los otros en "personajes"/"ranuras" {activa = 1..3, otras = {["2"] = personaje, ...}}. Cada personaje tiene su
  "nombre" (3 a 16 letras, números o _; único: "nombres_personaje"/<nombre en minúsculas> del sistema). Los de antes
  sin nombre usan el usuario de la cuenta.
- RPC "personajes_lista"   -> {activa, ranuras = [{nombre, bando, raza, clase, sexo, ojos, boca, tonos, nivel} o {} vacía] x3}
- RPC "personaje_elegir"   {ranura} -> lo deja como activo (el que estaba pasa a su ranura)
- RPC "personaje_borrar"   {ranura, nombre} -> lo borra para siempre (hay que escribir su nombre para confirmar)
- RPC "mundo_unirse"       -> id de la partida del mundo (una sola, autoritativa; se crea si no existe).
- Partida del mundo (este mismo módulo es su manejador, etiqueta "mundo", 10 ticks/s):
    cliente -> servidor  OP_MOVER   {x, y, z, a, m, g, gd, gx, gz, mo, vu, iv}  posición, ángulo, si camina, ataques
                                    hechos, lo que dura su animación y adonde fue el último (los demás ven el proyectil);
                                    iv = está invisible (el otro bando no lo ve)
                         OP_ATACAR  {objetivo, danio, corte, ejecuta, cr}  su ataque básico le pegó a ese jugador, con
                                    el daño que calculó (como contra un monstruo); corte = 4.º golpe del Samurái;
                                    cr = fue crítico (ignora parte de su defensa según el stat Suerte)
                         OP_ATACAR  {objetivo, danio, e = true}  daño que sigue al golpe (quemado, veneno, marcas...)
                         OP_PROGRESO {progreso}          al subir de nivel, al gastar puntos y al salir
                         OP_HABILIDAD {id, x, z, dx, dz, px, pz}   lanzó una activa (los demás la ven)
                         OP_HABILIDAD {id, c}                     empezó a castear una activa con "casteo" (c = s que
                                    tarda con su Destreza; c = 0: se le cortó). Las que tienen casteo solo valen si la
                                    casteó al menos la mitad de lo que pide su Destreza (margen por la latencia).
                         OP_HABILIDAD_GOLPE {id, objetivo, danio, cr} esa activa le pegó a un jugador del otro bando
                                    (cr = fue crítico: ignora parte de su resistencia según el stat Suerte)
                         OP_HABILIDAD_APOYO {id, objetivo, v}     esa activa curó, protegió o revivió a un aliado (v: qué bendición del Canto de la montaña)
                         OP_ESTADO_PVP {objetivo, tipo, s, v}     le puso un estado (aturdido, veneno...) a otro
                         OP_GOLPE_RESULTADO {n, danio}            lo que le quitó de verdad el golpe n que recibió
                         OP_CURA {c}                              se curó c (habilidad, poción, robo de vida...)
                         OP_CUBRIR {a, d}                         lo cubre el Pastor a: le pasa d de un golpe de monstruo
    servidor -> todos    OP_ESTADO  [{id, nombre, bando, raza, clase, sexo, ojos, boca, x, y, z, a, m, vida, vm, ko, eq, g, gd, mo, vu, iv, as}]
                         cada tick (vm = su vida máxima; as = lleva Aura serena: +8% defensa a sus aliados cerca)
                         (g sube con cada ataque básico: los demás animan el golpe)
                         (eq = {slot: rareza} de lo que lleva puesto, para que los demás vean su equipo)
                         (mo = montura en la que va, "" a pie; vu = va volando en ella)
                         (tonos = sus colores; solo va si no son los de siempre)
                         OP_GOLPE   {atacante, objetivo, danio, vida, vm, habilidad, forzado, cu, sv}  (forzado: lo
                                    resolvió el servidor porque el que lo recibió no contestó a tiempo; cu: la parte
                                    que se llevó el Pastor que lo cubre; sv: Siete vidas lo dejó con 1)
                         OP_KO      {atacante, objetivo}
                         OP_REAPARECER {objetivo, x, y, z} en la base de su bando (gatos: Bosque de los Bigotes,
                                                          perros: Prados del Hueso; "aparicion" de indice.json)
    servidor -> uno      OP_PROGRESO_SERVIDOR {progreso, motivo}  si rechazó lo que mandó: vuelve a lo válido
                         OP_EXP     {cantidad, nivel, exp}  experiencia ganada por un KO en PvP
    servidor -> otros    OP_HABILIDAD_VISTA {lanzador, id, x, z, dx, dz, px, pz}  para dibujar el efecto
                         OP_HABILIDAD_VISTA {lanzador, id, c}  empezó a cargarla (c = s) o se le cortó (c = 0)
                         OP_ESTADO_PVP {atacante, objetivo, tipo, s, v, x, z}  el estado que le puso (al que lo recibe:
                                    lo aplica con sus inmunidades; a los demás: para que lo vean)
    servidor -> uno      OP_GOLPE_ENTRANTE {n, atacante, danio, habilidad, fisico, ignora, ejecuta, pr}  le pegaron: aplica
                                    lo suyo y contesta con OP_GOLPE_RESULTADO
                         OP_APOYO_ENTRANTE {id, de, m, du, co, v}  un aliado le tiró esa habilidad de apoyo (m = su mejora
                                    de rango; v = qué bendición del Canto de la montaña; du = s de más por Raíces; co = Corriente: mejora de su rango, +10% velocidad 3 s
                                    en el rango 1; as en OP_ESTADO = Aura serena: mejora de su rango)
                         OP_CUBRIR_ENTRANTE {de, d}  cubre a de (Cubrir aliado): recibe d de un golpe de monstruo
    servidor -> todos    OP_REVIVIR {objetivo}            un aliado lo levantó del KO (sin volver a la base)
  PvP igual que contra monstruos: cada cliente calcula su daño con todo lo suyo (mejoras, pasivas, cartas, crítico)
  y el que recibe aplica lo suyo (esquivas, guardias, escudos, sin KO, defensa o resistencia), igual que contra un
  monstruo. El servidor revisa que la habilidad esté desbloqueada y equipada, su enfriamiento, el alcance, cuántos
  golpes puede dar y un tope de daño según los stats; lleva la vida (vida máxima de cada uno, misma fórmula que el
  cliente), el KO, la experiencia y revivir, y solo acepta las curas que permiten sus habilidades, pociones, robo
  de vida y regeneración. PvP solo entre bandos distintos.
  Pasivas de grupo (las mismas que en el cliente, lanzador.gd): Buen amigo (cura 1%/s a los aliados cerca del Golden),
  Aura serena (as), Cubrir aliado (otro.cubierto: el golpe se reparte con el Pastor), Siete vidas (Gato negro, una
  vez cada 3 min), Hijo del Nilo (cura al derrotar), Raíces y Corriente (en el apoyo).
  Progreso: el servidor manda en nivel y experiencia (la del PvP la da él: 40 x nivel del derrotado). Del cliente
  solo acepta la experiencia del muñeco de práctica (hasta nivel 3) y el gasto de puntos, que valida: nivel 1..15,
  puntos que cuadren con el nivel, habilidades de su clase con su nivel y la anterior de la rama, slots válidos.
  Experiencia de monstruos (los monstruos aún son del cliente): OP_EXP_MONSTRUO {monstruo} por cada derrota; el
  servidor usa la exp de monstruos.json, revisa que el monstruo sea de la zona donde está el jugador y que no pase
  de MAX_DERROTAS_MINUTO por minuto, y la suma él mismo.
  Botín de monstruos (materiales, usables, material de montura, carta y barra de carta): lo sortea el servidor con
  el oro (P.soltar_botin, mismas reglas de forja.json que tenía el cliente) y lo manda en P.OP_BOTIN; el cliente ya
  no puede traer en OP_PROGRESO más cosas de la bolsa ni cartas que las que tenía aquí (P.bolsa_ok), y las barras
  de carta son las del servidor.
  Equipo e inventario van dentro del progreso: objetos que existan, de su clase y nivel (equipo), máx 40 (inventario).
  Clase (juego/datos/clases.json): cada raza elige una de 3, una sola vez, con P.OP_CLASE; hasta entonces es la de siempre de su raza. Los stats, el
  crítico y la pasiva de raza son de la raza; las habilidades, el arma, la ropa y el stat de poder, de la clase (P.casa). Una raza puede tener
  habilidades propias en una clase que comparte (el Chamán del Mastín tibetano): entonces las habilidades y el stat de poder salen de P.arbol.
  Bolsa (materiales, usables y cartas de forja.json, apilados {id: cantidad}): que existan y de 1 a pila_max.
  Monturas (forja.json "monturas", las mismas para todos): las creadas, que existan; la elegida, una de ellas. En
  OP_MOVER "mo" solo vale una montura creada y con su nivel.
  Piezas con cartas ("id|carta_a|carta_b"): cartas que existan, que vayan en ese slot, que quepan en las ranuras.
  Los datos salen de juego/datos/ (habilidades, equipo, monstruos, mundo/indice): docker-compose monta la carpeta
  junto a este módulo como datos/.
  Al KO, a los 3 s reaparece con la vida llena. Se guarda cada cambio (en menos de 1 s), todos cada 10 s (con la
  posición), al subir de nivel, al salir y al apagar Nakama;
  un guardado que ya no valida se rescata sin bajar de nivel (servidor/LEEME.md, "Qué guarda el servidor").

- Battleground (como en Ragnarok Online; reglas en juego/datos/battleground.json, herramientas/battleground.py):
  gatos contra perros en 4 modos (bandera, puntos, muerte, cristal), mínimo 3 por equipo, solo jugadores reales.
    cliente -> mundo  OP_BG_COLA {modo}   entra a la cola de ese modo ("" = sale)
                      OP_BG_COMPRAR {id}  compra en la tienda con monedas de batalla (equipo de batalla o consumible)
    cliente -> ambas  OP_USAR {id}        usa una poción de la bolsa: también cura la vida del PvP
    mundo -> uno      OP_BG_COLA_ESTADO {modo, gatos, perros, min}   cada 1 s mientras está en cola
                      OP_BG_LISTO {match_id, modo}   hay equipos: el cliente sale del mundo y entra a esa partida
                      OP_BG_MONEDAS {monedas}
  La partida de Battleground es este mismo manejador con params {bg = modo, gatos = {ids}, perros = {ids}}
  (etiqueta "bg_<modo>"): solo entran los de la lista, aparecen en la base de su bando en la arena, 10 s sin daño,
  luego el modo; a los 10 min gana quien va arriba. Al terminar, monedas de batalla a los que están (gana / empate /
  pierde) y la partida se cierra a los 15 s. La posición del mundo no se toca (se guarda la de antes de entrar).
    servidor -> uno   OP_BG_INICIO {modo, bando, x, y, z}
    servidor -> todos OP_BG_ESTADO {modo, prep, queda, puntos, banderas, altares, cristales, vida_cristal}  2 veces/s
                      OP_BG_AVISO {texto}   (tomó la bandera, capturó, tomó un altar...)
                      OP_BG_FIN {ganador, puntos, monedas = {id: total}, ganadas = {id: n}}
    cliente -> bg     OP_BG_CRISTAL {bando}  su ataque básico le pegó al cristal de ese bando
  Equipo de batalla: bonos normales y "pvp" {danio, reduccion} que solo cuentan entre jugadores (en golpe_pvp()).

- Santuarios elementales (servidor/modulos/santuarios.lua, juego/datos/santuarios.json): mazmorras de grupo como las
  del WoW. Ops 80 (cliente -> mundo) y 81 (mundo -> uno); la explicación está en santuarios.lua. Mientras está
  adentro, j.santuario = su grupo y j.casa = su posición del mundo (la que se guarda).

- Oro y mercado (juego/datos/mercado.json, herramientas/mercado.py). El oro (oro del personaje) lo da el servidor al
  validar cada derrota de monstruo (OP_EXP_MONSTRUO). Mercado entre jugadores, uno solo para todos, en la partida
  del mundo; las publicaciones se guardan (colección "mercado", del sistema) y se cargan al crear la partida.
    cliente -> mundo  OP_MERCADO_VER {}                       pide la lista
                      OP_MERCADO_PUBLICAR {de, cosa, n, precio}  de "inventario" (pieza, con sus cartas) o "bolsa"
                      OP_MERCADO_COMPRAR {id} / OP_MERCADO_RETIRAR {id}
    mundo -> uno      OP_MERCADO_LISTA {lista, oro}   OP_ORO {oro, ganado}   OP_MERCADO_AVISO {texto}
  Al vendedor le llega el precio menos la comisión: si está en el mundo, al tiro; si no, queda pendiente
  (colección "mercado_pendiente") y lo cobra al volver a entrar.

- Chat y grupos. OP_CHAT {canal, texto} -> OP_CHAT_MSG {canal, id, nombre, bando, texto} a quien corresponda:
    global y comercio: todos los de la partida · local: a menos de CHAT_LOCAL bloques · party: su party (en el
    Battleground: su equipo) · gremio: los de su gremio en la partida · sistema: avisos (solo a uno).
  Máx CHAT_LARGO letras y un mensaje por CHAT_ESPERA ticks por jugador.
  OP_SOCIAL_ACCION {que, nombre} (en el mundo): party_invitar / party_aceptar / party_salir (máx PARTY_MAX, mismo
  bando, en memoria de la partida del mundo) y gremio_crear / gremio_invitar / gremio_aceptar / gremio_salir (mismo
  bando, se guardan: colección "gremios" del sistema y "gremio" del personaje).
  servidor -> uno: OP_SOCIAL {party = {lider, miembros}, gremio = {nombre, lider, miembros}}
                   OP_INVITACION {tipo = "party"|"gremio", de, nombre}

- Panel de administrador (servidor/panel/, página web en el puerto 8080 del VPS). Sus RPC admin_* solo responden
  llamadas con la clave http del servidor (?http_key=CLAVE_HTTP de servidor/.env): un jugador nunca la tiene (sus
  llamadas siempre traen user_id). Si el jugador está conectado, los cambios se le aplican en vivo por
  match_signal (la partida del mundo o la de su batalla) y le llegan con OP_PROGRESO_SERVIDOR motivo "admin".
    admin_yo · admin_cuentas {texto, pagina} · admin_cuenta {id} · admin_guardar {id, personaje}
    admin_banear {id, si} · admin_echar {id} · admin_borrar_personaje {id} · admin_catalogo
    admin_mercado · admin_mercado_quitar {id}   (lo publicado vuelve al vendedor)

- borrar_mi_cuenta {confirmar = "BORRAR"} (lo pide Google Play): el jugador borra su cuenta desde el juego. Sale
  del gremio, sus publicaciones del mercado se quitan, se le echa de las partidas y se borra la cuenta (con todo).
]]

local nk = require("nakama")

local COLECCION = "personajes"
local CLAVE = "actual"

local RAZAS = {
  gatos = { gato_maine_coon = true, gato_esfinge = true, gato_mau_egipcio = true, gato_angora = true,
            gato_gato_negro = true, gato_siames = true, gato_gato_rubio = true },
  perros = { perro_mastin_tibetano = true, perro_golden_retriever = true, perro_labrador = true, perro_beagle = true,
             perro_rottweiler = true, perro_pastor_aleman = true, perro_husky_siberiano = true },
}

-- macho o hembra (solo cambia el modelo): cualquier otro valor, o nada, es macho
local function sexo_valido(s)
  return s == "hembra" and "hembra" or "macho"
end

-- cara elegida al crear el personaje (solo cambia el modelo): ojos y boca, cada uno un número de 0 a N-1 (0 = la de siempre)
local OJOS_N, BOCAS_N = 6, 6
local function opcion(n, cuantas)
  n = tonumber(n)
  if not n or n ~= n then return 0 end
  n = math.floor(n)
  if n < 0 or n >= cuantas then return 0 end
  return n
end

local OP_MOVER, OP_ATACAR, OP_PROGRESO = 1, 2, 3
local OP_ESTADO, OP_GOLPE, OP_KO, OP_REAPARECER = 10, 11, 12, 13
local OP_PROGRESO_SERVIDOR, OP_EXP = 14, 15
local OP_HABILIDAD, OP_HABILIDAD_GOLPE, OP_HABILIDAD_APOYO = 4, 5, 6
local OP_HABILIDAD_VISTA, OP_REVIVIR = 16, 17
local OP_EXP_MONSTRUO = 7
-- golpes, curas, estados y apoyos entre jugadores (las funciones están en "golpes entre jugadores")
local P = { OP_GOLPE_RESULTADO = 8, OP_CURA = 9, OP_ESTADO_PVP = 18, OP_GOLPE_ENTRANTE = 19, OP_APOYO_ENTRANTE = 28,
            OP_CUBRIR = 29, OP_CUBRIR_ENTRANTE = 45 }
local OP_BG_COLA, OP_BG_COMPRAR, OP_USAR, OP_BG_CRISTAL = 20, 21, 22, 23
local OP_MERCADO_VER, OP_MERCADO_PUBLICAR, OP_MERCADO_COMPRAR, OP_MERCADO_RETIRAR = 24, 25, 26, 27
local OP_MERCADO_LISTA, OP_ORO, OP_MERCADO_AVISO = 37, 38, 39
local OP_REINICIAR_STATS = 46       -- uno -> mundo: devolver los puntos de stat a cambio de oro (Atributos)
local OP_CHAT, OP_SOCIAL_ACCION, OP_CHAT_MSG, OP_SOCIAL, OP_INVITACION = 40, 41, 42, 43, 44
local CHAT_LARGO, CHAT_ESPERA, CHAT_LOCAL = 140, 8, 30          -- letras, ticks (0,8 s), bloques
local PARTY_MAX, GREMIO_MAX = 6, 50
local OP_BG_COLA_ESTADO, OP_BG_LISTO, OP_BG_INICIO, OP_BG_ESTADO, OP_BG_FIN, OP_BG_MONEDAS, OP_BG_AVISO =
  30, 31, 32, 33, 34, 35, 36
P.MAX_DERROTAS_MINUTO = 25

-- Colores elegidos al crear el personaje (solo cambian el modelo): una lista de números en el orden de Vivo.RASGOS del
-- cliente (pelaje, rayas, modelo de rayas, ojos). nil = los de siempre. El servidor no sabe cuántos hay de cada uno, así
-- que sumar colores o rasgos en el juego no pide tocar esto: el cliente muestra el de siempre si no conoce el número.
function P.tonos(t)
  if type(t) ~= "table" then return nil end
  local limpio, ultimo = {}, 0
  for i = 1, 16 do                             -- lugar para rasgos que todavía no existen
    limpio[i] = opcion(t[i], 64)
    if limpio[i] > 0 then ultimo = i end
  end
  if ultimo == 0 then return nil end
  for i = ultimo + 1, 16 do limpio[i] = nil end
  return limpio
end

local TICKS = 10
P.DANIO_MIN, P.DANIO_MAX = 60, 80            -- golpe a un cristal del Battleground
local ALCANCE = 2.2                          -- cuerpo a cuerpo: 1.6 del cliente + margen por la latencia
-- alcance del ataque básico según el arma de la raza (juego3d/combate/ataque_basico.gd) + margen:
-- a distancia el daño llega cuando llega el proyectil, así que el margen es mayor
local ALCANCE_RAZA = {
  mau_egipcio = 16.5,                           -- arco 9 + Ojo de cazador 2 + Ojo del halcón 4
  beagle = 14.5,                                -- arma que cambia de forma: lo más lejos, el fusil 13 (ALCANCE_BEAGLE)
  esfinge = 9.5, angora = 9.5,                  -- bastón: 8
  golden_retriever = 8.5, labrador = 8.5,       -- tótem, báculo (brujo): 7
  pastor_aleman = 3.2,                          -- lanza: 2.6
  husky_siberiano = 7.0,                        -- ninja: shuriken 5.4 (60% del arco); de cerca, ninjatō
}
-- dos armas (dagas, puños, hachas): 2 golpes por ataque al mismo ritmo, cada uno con el 60% del daño
local DOS_ARMAS = { gato_negro = true, siames = true, rottweiler = true }
-- Beagle: el arma cambia de forma con la rama de la última habilidad (el cliente manda "ma" en OP_MOVER;
-- juego3d/combate/ataque_basico.gd). "" = escopeta (4,5 y ×1,5 de daño), pistolas (7,5, dos armas), rifle (13, ×2,3 y
-- 1,8 veces más lento). Alcance con el margen de los proyectiles.
P.MODOS_BEAGLE = { [""] = true, pistolas = true, rifle = true }
P.ALCANCE_BEAGLE = { [""] = 6.0, pistolas = 9.0, rifle = 14.5 }
P.MULT_BEAGLE = { [""] = 1.5, rifle = 2.3 }
P.CADENCIA_BEAGLE = { rifle = 1.8 }
-- ritmo del ataque básico: enfriamiento_golpe() según la agilidad
local TICKS_KO = 3 * TICKS
local TICKS_GUARDAR = 10 * TICKS

-- progresión (mismas reglas que juego3d/progresion/progresion.gd)
local NIVEL_MAX = 80
local RANGO_MAX = 5
local INVENTARIO_MAX = 40
local NIVEL_MAX_MUNECO = 3                   -- hasta aquí el cliente puede subir con el muñeco de práctica
P.EXP_POR_NIVEL_KO = 40                      -- experiencia por KO en PvP = 40 x nivel del derrotado
-- las 6 stats (dic 2026); los progresos con las 7 de antes reciben todos sus puntos de vuelta (validar_progreso)
local STATS = { "fuerza", "agilidad", "vitalidad", "inteligencia", "destreza", "suerte" }
local ES_STAT = {}
for _, s in ipairs(STATS) do ES_STAT[s] = true end
-- equipo o cartas con stats de antes: cuentan en la nueva más parecida (mismo mapa que Progresion.STAT_VIEJA)
local STAT_VIEJA = { vida = "vitalidad", defensa = "vitalidad", habilidad = "inteligencia", resistencia = "inteligencia",
                     critico = "suerte", velocidad = "agilidad" }

-- habilidades por raza: HABILIDADES["maine_coon"] = { [id] = {tipo, rama, fila, requiere, rango_max, mejora, ...} }
-- Árbol como el del WoW (herramientas/habilidades.py): la fila f de una rama pide PUNTOS_FILA·f puntos gastados en
-- las filas de arriba de esa rama; "requiere" pide la de la flecha. Las "mejora" no van en slots.
local HABILIDADES = {}
-- stats de raza (mismo archivo): P.STATS_RAZA["maine_coon"] = {fuerza = 2, agilidad = -2, ...}; P.STAT_PODER[raza] = el stat
-- de donde sale el poder de las habilidades de su clase. Van en P por el tope de 200 locales.
P.STATS_RAZA, P.STAT_PODER = {}, {}
-- ajuste de cada clase (mismo archivo, reglas.equilibrio): P.EQUILIBRIO[clase] = {danio = %, recibe = %}; P.CLASE_DE[raza] = su clase.
P.EQUILIBRIO, P.CLASE_DE = {}, {}
-- golpe básico de las clases de magia (mismo archivo, reglas.golpe_magico; juego3d/combate/golpe_magico.gd): P.GOLPE = la tabla;
-- P.GOLPE_DE[raza] = {elemento = {estado, prob, s, valor}} de su clase, nil si no es de magia.
P.GOLPE, P.GOLPE_DE = { parte_poder = 0, cadencia = 1, inmune_s = 0, clases = {} }, {}
-- Árboles propios (mismo archivo, "arboles"): las habilidades de una raza en una clase que comparte con otras. P.ARBOL_DE["mastin_tibetano/chaman"] = "mastin_chaman",
-- que es la clave en HABILIDADES, STAT_PODER, CLASE_DE y GOLPE_DE. Con "apagado" no existe, y esa raza usa las de la clase. P.MEZCLAS_DE[árbol] = sus mezclas.
P.ARBOL_DE, P.MEZCLAS_DE, P.REGLAS_DE = {}, {}, {}
local PUNTOS_FILA = 5
do
  local ok, txt = pcall(nk.file_read, "datos/habilidades.json")
  if ok and txt then
    local datos = nk.json_decode(txt)
    P.GOLPE = (datos.reglas or {}).golpe_magico or P.GOLPE
    P.R = (datos.reglas or {}).stats or P.R
    P.EQUILIBRIO = ((datos.reglas or {}).equilibrio or {}).clases or P.EQUILIBRIO
    local todas = {}
    for _, r in ipairs(datos.razas or {}) do table.insert(todas, r) end
    for _, r in ipairs(datos.arboles or {}) do
      if not r.apagado then
        table.insert(todas, r)
        P.ARBOL_DE[r.raza .. "/" .. r.clase_id], P.MEZCLAS_DE[r.id], P.REGLAS_DE[r.id] = r.id, r.mezclas or {}, r.reglas or {}
      end
    end
    for _, r in ipairs(todas) do
      local lista = {}
      for i, rama in ipairs(r.ramas or {}) do
        for _, h in ipairs(rama.habilidades or {}) do
          lista[h.id] = { tipo = h.tipo, nivel = h.nivel, rama = i, fila = h.fila or 0, requiere = h.requiere,
                          rango_max = h.rango_max or 5, mejora = h.mejora, mec = h.mecanica,
                          enfriamiento = h.enfriamiento or 1 }
        end
      end
      HABILIDADES[r.id] = lista
      P.STATS_RAZA[r.id], P.STAT_PODER[r.id] = r.stats or {}, r.stat_poder
      P.CLASE_DE[r.id] = r.clase
      P.GOLPE_DE[r.id] = P.GOLPE.clases[r.clase]
    end
  else
    nk.logger_error("no se pudo leer habilidades.json: el progreso no se podrá validar")
  end
end

local function leer_json(ruta)
  local ok, txt = pcall(nk.file_read, ruta)
  if ok and txt then
    return nk.json_decode(txt)
  end
  nk.logger_error("no se pudo leer " .. ruta)
  return {}
end

-- equipo: OBJETOS[id] = {slot, nivel, razas = {raza = true}, bonos}
local OBJETOS = {}
for _, o in ipairs(leer_json("datos/equipo.json").objetos or {}) do
  local razas = {}
  for _, r in ipairs(o.razas or {}) do razas[r] = true end
  OBJETOS[o.id] = { slot = o.slot, nivel = o.nivel or 1, razas = razas, bonos = o.bonos or {}, rareza = o.rareza or "normal" }
end
-- forja (herramientas/forja.py): piezas forjadas (equipo como el de arriba) y COSAS de la bolsa (materiales y usables)
local FORJA = leer_json("datos/forja.json")
for _, o in ipairs(FORJA.piezas or {}) do
  local razas = {}
  for _, r in ipairs(o.razas or {}) do razas[r] = true end
  OBJETOS[o.id] = { slot = o.slot, nivel = o.nivel or 1, razas = razas, bonos = o.bonos or {}, rareza = o.rareza or "normal",
                    tramo = o.tramo }
end
local COSAS = {}
for _, c in ipairs(FORJA.materiales or {}) do COSAS[c.id] = true end
for _, c in ipairs(FORJA.usables or {}) do COSAS[c.id] = true end
local PILA_MAX = FORJA.pila_max or 999
-- cartas: CARTAS[id] = {pieza, jefe, efectos}; una pieza con cartas viaja como "id|carta_a|carta_b"
local CARTAS = {}
for _, c in ipairs(FORJA.cartas or {}) do
  COSAS[c.id] = true
  CARTAS[c.id] = { pieza = c.pieza, jefe = c.jefe, efectos = c.efectos or {}, tramo = c.tramo or 1 }
end
local RANURAS = FORJA.ranuras or {}
-- refinado (+1..+max, en la pieza como "+N": "id|+3|carta"), sacar cartas pagando y barras de carta
-- (en P: el cuerpo principal ya está en el tope de 200 variables locales de Lua)
P.OP_REFINAR, P.OP_SACAR_CARTA, P.OP_REFINADO = 47, 48, 49   -- refinar / sacar una carta sin romperla (uno -> mundo)
                                                             -- y el resultado del refinado (mundo -> uno)
P.REFINADO = FORJA.refinado or { max = 10, exito = {}, bono_por_nivel = 0.1, oro_por_nivel = 10,
                                 comun_por_nivel = 2, esencia_desde = 6, falla_baja = 1 }
P.REFINO_MAX = P.REFINADO.max or 10
P.SACAR_CARTA_ORO = FORJA.sacar_carta_oro or 50
P.BARRA_LLENA = 1000                        -- la barra de carta va de 0 a 999; al llegar a 1000 entrega la carta
P.OP_BENDICION = 82
P.OP_BENDICION_ESTADO = 83
P.OP_BOTIN = 50                             -- botín de una derrota, sorteado aquí (mundo -> uno)
-- monturas (las mismas para todos): MONTURAS[id] = {nivel}; sus materiales van a la bolsa como los demás
local MONTURAS = {}
for _, m in ipairs(FORJA.monturas or {}) do
  MONTURAS[m.id] = { nivel = m.nivel or 1, vuela = m.vuela == true, especial = m.especial == true }
end
for _, c in ipairs(FORJA.materiales_montura or {}) do COSAS[c.id] = true end
-- Battleground: equipo de batalla (como el de arriba, con "pvp"), consumibles y tienda
local BG = leer_json("datos/battleground.json")
local USABLES = {}                           -- id -> {efecto, valor, espera}
for _, c in ipairs(FORJA.usables or {}) do USABLES[c.id] = c end
local TIENDA = {}                            -- id -> precio
for _, o in ipairs(BG.piezas or {}) do
  local razas = {}
  for _, r in ipairs(o.razas or {}) do razas[r] = true end
  OBJETOS[o.id] = { slot = o.slot, nivel = o.nivel or 1, razas = razas, bonos = o.bonos or {},
                    rareza = o.rareza or "normal", pvp = o.pvp }
  if o.tienda ~= false then TIENDA[o.id] = o.precio end   -- las de nivel 10 y 30 ya no se venden (BG desde nivel 50)
end
for _, c in ipairs(BG.usables or {}) do
  COSAS[c.id] = true
  USABLES[c.id] = c
  TIENDA[c.id] = c.precio
end
for _, v in ipairs(BG.vende or {}) do TIENDA[v.id] = v.precio end
local BG_MIN, BG_MAX = BG.min_equipo or 3, BG.max_equipo or 10
local BG_NIVEL = BG.nivel_minimo or 50       -- nivel desde el que se entra a la cola (sin tope hacia arriba)
-- mercado: qué es cada cosa de la bolsa (para filtrar) y las reglas
local TIPO_COSA = {}
for _, c in ipairs(FORJA.materiales or {}) do TIPO_COSA[c.id] = "material" end
for _, c in ipairs(FORJA.usables or {}) do TIPO_COSA[c.id] = "usable" end
for _, c in ipairs(BG.usables or {}) do TIPO_COSA[c.id] = "usable" end
for _, c in ipairs(FORJA.cartas or {}) do TIPO_COSA[c.id] = "carta" end
for _, c in ipairs(FORJA.materiales_montura or {}) do TIPO_COSA[c.id] = "material" end
local MERCADO = leer_json("datos/mercado.json")
local SISTEMA = "00000000-0000-0000-0000-000000000000"

-- "id|+3|carta_a|carta_b" -> "id", {"carta_a", "carta_b"}, 3 (refinado; 0 si no tiene). Un segundo "+N" queda
-- entre las cartas (y la pieza no vale).
local function partir_pieza(pieza)
  local base, cartas, refino = nil, {}, 0
  for parte in string.gmatch(pieza, "[^|]+") do
    local n = string.match(parte, "^%+([1-9]%d?)$")
    if base == nil then
      base = parte
    elseif n and refino == 0 then
      refino = tonumber(n)
    else
      table.insert(cartas, parte)
    end
  end
  return base or "", cartas, refino
end

-- Arma la pieza: "id", "id|+3", "id|+3|carta_a|carta_b" (el refinado siempre antes de las cartas).
function P.armar_pieza(base, refino, cartas)
  local partes = { base }
  if refino and refino > 0 then table.insert(partes, "+" .. refino) end
  for _, c in ipairs(cartas or {}) do table.insert(partes, c) end
  return table.concat(partes, "|")
end

-- Bono de una stat con el refinado (el cliente hace lo mismo en Progresion.bono_refinado): cada nivel suma
-- bono_por_nivel del bono, redondeado; solo a los bonos positivos.
function P.bono_refinado(b, refino)
  if refino <= 0 or b <= 0 then return b end
  return b + math.floor(b * (P.REFINADO.bono_por_nivel or 0.1) * refino + 0.5)
end

-- La pieza existe y sus cartas son válidas: devuelve el objeto, o nil.
local function pieza_valida(pieza)
  if type(pieza) ~= "string" then return nil end
  local base, cartas, refino = partir_pieza(pieza)
  local o = OBJETOS[base]
  if not o or #cartas > (RANURAS[o.rareza] or 1) then return nil end
  if refino > P.REFINO_MAX then return nil end
  local vistas = {}
  for _, id in ipairs(cartas) do
    local c = CARTAS[id]
    if not c or (c.pieza ~= "cualquiera" and c.pieza ~= o.slot) or (c.jefe and vistas[id]) then return nil end
    vistas[id] = true
  end
  return o, cartas
end

-- Cartas puestas en el equipo (las de jefe una sola vez): lista de efectos.
local function efectos_puestos(pr)
  local r, jefes = {}, {}
  for _, pieza in pairs(pr.equipo or {}) do
    local _, cartas = partir_pieza(pieza)
    for _, id in ipairs(cartas) do
      local c = CARTAS[id]
      if c and not (c.jefe and jefes[id]) then
        jefes[id] = true
        table.insert(r, c.efectos)
      end
    end
  end
  return r
end

-- monstruos y zonas: MONSTRUOS[id] = {zonas = {zona = true}, exp}; ZONAS = {{id, x0, z0, x1, z1}}; EXP_MAX_ZONA[zona]
-- (un monstruo puede vivir en varias zonas: los de la isla de los gatos también en la equivalente de los perros)
local MONSTRUOS, EXP_MAX_ZONA, ZONAS = {}, {}, {}
for _, m in ipairs(leer_json("datos/monstruos.json").monstruos or {}) do
  local zonas = {}
  for _, z in ipairs(m.zonas or { m.zona }) do
    zonas[z] = true
    EXP_MAX_ZONA[z] = math.max(EXP_MAX_ZONA[z] or 0, m.exp or 0)
  end
  MONSTRUOS[m.id] = { vida = m.vida, velocidad = m.velocidad, zonas = zonas, exp = m.exp or 0, nivel = m.nivel or 1, rango = m.rango or "normal",
                      id = m.id, modelo = m.modelo or m.id }
end
-- bases de cada bando (gatos: Bosque de los Bigotes; perros: Prados del Hueso, en su isla)
local INDICE = leer_json("datos/mundo/indice.json")
local BASES = {}
for bando, p in pairs(INDICE.aparicion or {}) do
  BASES[bando] = { x = p.x + 0.5, y = p.y or 0, z = p.z + 0.5 }
end
for _, z in ipairs(INDICE.zonas or {}) do
  local o = z.origen or { x = 0, z = 0 }
  table.insert(ZONAS, { id = z.id, bando = z.bando, x0 = o.x, z0 = o.z, x1 = o.x + (z.ancho or 0), z1 = o.z + (z.largo or 0) })
end

local function zona_en(x, z)
  for _, zn in ipairs(ZONAS) do
    if x >= zn.x0 and x < zn.x1 and z >= zn.z0 and z < zn.z1 then
      return zn
    end
  end
  return nil
end

local function zona_de(x, z)
  local zn = zona_en(x, z)
  return zn and zn.id or nil
end

-- Un perro guardado en la isla de los gatos (la base perruna vieja estaba en su Fortaleza) entra en su base nueva.
-- Lo mismo hace el cliente (juego3d/red/bases.gd fuera_de_casa).
local function fuera_de_casa(bando, x, z)
  if bando ~= "perros" or not x or not z then
    return false
  end
  local zn = zona_en(x, z)
  return zn ~= nil and zn.bando == "gatos"
end

local function raza_corta(raza)
  return (string.gsub(string.gsub(raza or "", "^gato_", ""), "^perro_", ""))
end

-- Las clases (juego/datos/clases.json; juego3d/progresion/clases.gd en el cliente): P.CLASES.razas[raza corta] = las 3 que puede elegir, la suya
-- primero; P.CLASES.clases[id].casa = la raza que nació con ella, el nombre con que se busca todo lo de la clase (habilidades, arma, ropa, stat).
-- progreso.clase = la que eligió o está probando (nil = la de siempre de su raza); jurada = ya la eligió, para siempre; propio = lo suyo mientras
-- prueba una con el arma prestada. Las tres las pone el servidor (P.clase): lo que mande el cliente no cuenta.
P.CLASES = leer_json("datos/clases.json")
P.CLASES.razas, P.CLASES.clases = P.CLASES.razas or {}, P.CLASES.clases or {}

function P.casa(pr)
  local c = P.CLASES.clases[pr.clase or ""]
  return c and c.casa or pr.raza
end

-- De dónde salen sus habilidades y su stat de poder: de la casa de su clase o, si su raza tiene un árbol propio para ella, de ese.
function P.arbol(pr)
  return P.ARBOL_DE[tostring(pr.raza) .. "/" .. tostring(pr.clase)] or P.casa(pr)
end

-- ¿Es una de las 3 de su raza? La devuelve, o nil.
function P.clase_valida(raza, id)
  for _, c in ipairs(P.CLASES.razas[raza_corta(raza)] or {}) do
    if c == id then return id end
  end
  return nil
end

local function exp_para_nivel(n)
  if n >= NIVEL_MAX then
    return 0
  end
  return math.floor(100 * n ^ 1.6 / 10 + 0.5) * 10
end

P.bendiciones = require("bendiciones").crear(leer_json("datos/bendiciones.json"), TICKS)

-- progreso.raza (nombre corto): de ahí salen los stats de raza (stat()). Siempre lo pone el servidor, nunca el cliente.
local function progreso_nuevo(raza)
  local st = {}
  for _, s in ipairs(STATS) do
    st[s] = 0
  end
  return { nivel = 1, exp = 0, puntos_stat = 0, puntos_habilidad = 1, stats = st, rangos = {},
           activas = { "", "", "", "" }, pasivas = { "", "" }, equipo = {}, inventario = {}, bolsa = {},
           raza = raza and raza_corta(raza) or nil }
end

-- Los puntos de stat que ha ganado en total un personaje de ese nivel (habilidades.json reglas.stats.puntos_por_nivel).
function P.puntos_de(nivel)
  return P.R.puntos_por_nivel * (nivel - 1)
end

local function entero(v, minimo, maximo)
  return type(v) == "number" and v == math.floor(v) and v >= minimo and v <= maximo
end

-- Devuelve el progreso limpio, o nil y el motivo. `base` es lo que el servidor sabe (manda en nivel y exp).
local function validar_progreso(pr, raza, base)
  if type(pr) ~= "table" then
    return nil, "progreso inválido"
  end
  local rc, clase = raza_corta(raza), P.clase_valida(raza, base.clase)
  local casa = P.casa({ raza = rc, clase = clase })
  local lista = HABILIDADES[P.arbol({ raza = rc, clase = clase })]
  if not lista then
    return nil, "raza sin habilidades"
  end
  if (pr.clase or "") ~= (clase or "") then
    return nil, "la clase no es la suya"
  end
  local nivel, exp = base.nivel, base.exp
  local extra = 0                            -- niveles que el cliente aún no había contado (llegó un KO en camino)
  if entero(pr.nivel, 1, NIVEL_MAX) then
    if pr.nivel > base.nivel and pr.nivel <= NIVEL_MAX_MUNECO then
      nivel = pr.nivel                       -- subió con el muñeco de práctica
      exp = pr.exp
    elseif pr.nivel == base.nivel and nivel < NIVEL_MAX_MUNECO and entero(pr.exp, 0, 1e9) and pr.exp > exp then
      exp = pr.exp
    elseif pr.nivel < base.nivel then
      extra = base.nivel - pr.nivel
    elseif pr.nivel > base.nivel then
      return nil, "nivel no válido"
    end
  else
    return nil, "nivel fuera de 1..15"
  end
  if not entero(exp, 0, 1e9) then
    exp = 0
  end
  if nivel >= NIVEL_MAX then
    exp = 0
  elseif exp >= exp_para_nivel(nivel) then
    return nil, "experiencia no válida"
  end
  -- stats
  if not entero(pr.puntos_stat, 0, P.puntos_de(NIVEL_MAX)) or type(pr.stats) ~= "table" then
    return nil, "stats inválidas"
  end
  local st, suma = {}, 0
  -- stats de antes de las 6 nuevas: se devuelven todos los puntos para repartirlos de nuevo (el cliente hace lo mismo)
  local de_antes, devueltos = false, 0
  for k, v in pairs(pr.stats) do
    if not ES_STAT[k] then de_antes = true end
    if type(v) == "number" and v > 0 then devueltos = devueltos + math.floor(v) end
  end
  if de_antes then
    local cero = {}
    for _, s in ipairs(STATS) do cero[s] = 0 end
    pr.stats = cero
    pr.puntos_stat = pr.puntos_stat + devueltos
    if not entero(pr.puntos_stat, 0, P.puntos_de(NIVEL_MAX)) then
      return nil, "stats inválidas"
    end
    devueltos = 0
  end
  -- de cuando se ganaba 1 punto por nivel (hasta dic 2026): recibe todos los de ahora, libres y sin costo (el cliente hace lo mismo)
  if pr.nivel > 1 and pr.puntos_stat + devueltos == pr.nivel - 1 then
    pr.stats, pr.puntos_stat = {}, P.puntos_de(pr.nivel)
  end
  for _, s in ipairs(STATS) do
    local v = pr.stats[s] or 0
    local tope = P.R.tope - P.R.base
    if entero(v, tope, P.R.tope) then                -- lo que pase del tope vuelve a los libres (el cliente hace lo mismo)
      pr.puntos_stat, v = pr.puntos_stat + v - tope, tope
    end
    if not entero(v, 0, tope) then
      return nil, "stat inválida: " .. s
    end
    st[s] = v
    suma = suma + v
  end
  local puntos_stat = pr.puntos_stat + extra * P.R.puntos_por_nivel
  if suma + puntos_stat ~= P.puntos_de(nivel) then
    return nil, "los puntos de stat no cuadran con el nivel"
  end
  -- árbol
  if not entero(pr.puntos_habilidad, 0, NIVEL_MAX) then
    return nil, "puntos de habilidad inválidos"
  end
  -- habilidades que ya no existen (el Husky pasó de Explorador a Ninja, el Labrador a Brujo): se devuelven sus
  -- puntos y se sacan de los slots, en vez de perder el personaje
  if type(pr.rangos) == "table" then
    for id, r in pairs(pr.rangos) do
      if not lista[id] then
        pr.rangos[id] = nil
        if entero(r, 1, RANGO_MAX) then
          pr.puntos_habilidad = pr.puntos_habilidad + r
        end
      end
    end
  end
  for _, campo in ipairs({ "activas", "pasivas" }) do
    if type(pr[campo]) == "table" then
      for i, id in ipairs(pr[campo]) do
        if type(id) == "string" and id ~= "" and not lista[id] then
          pr[campo][i] = ""
        end
      end
    end
  end
  local rangos, suma_h = {}, 0
  for id, r in pairs(type(pr.rangos) == "table" and pr.rangos or {}) do
    local h = lista[id]
    if not h then
      return nil, "habilidad que no es de su clase: " .. tostring(id)
    end
    if not entero(r, 1, RANGO_MAX) then
      return nil, "rango inválido: " .. id
    end
    rangos[id] = r
    suma_h = suma_h + r
  end
  -- reglas del árbol (filas y flechas). Un árbol de antes (dic 2026, cuando se pedía nivel) que no las cumpla no
  -- se rechaza: se devuelven todos sus puntos y se vacían los slots (el cliente hace lo mismo al cargar).
  local function arbol_ok()
    for id, r in pairs(rangos) do
      local h = lista[id]
      if r > h.rango_max then return false end
      if h.requiere and not rangos[h.requiere] then return false end
      local antes = 0
      for id2, r2 in pairs(rangos) do
        local h2 = lista[id2]
        if h2.rama == h.rama and h2.fila < h.fila then antes = antes + r2 end
      end
      if antes < PUNTOS_FILA * h.fila then return false end
    end
    return true
  end
  if not arbol_ok() then
    pr.puntos_habilidad = pr.puntos_habilidad + suma_h
    rangos, suma_h = {}, 0
    pr.activas, pr.pasivas = { "", "", "", "" }, { "", "" }
  end
  local puntos_habilidad = pr.puntos_habilidad + extra
  if suma_h + puntos_habilidad ~= nivel then
    return nil, "los puntos de habilidad no cuadran con el nivel"
  end
  -- slots
  local function slots(t, n, tipo)
    local r, vistos = {}, {}
    for i = 1, n do
      local id = type(t) == "table" and t[i] or ""
      if type(id) ~= "string" then
        return nil
      end
      if id ~= "" then
        if not rangos[id] or lista[id].tipo ~= tipo or vistos[id] then
          return nil
        end
        vistos[id] = true
      end
      r[i] = id
    end
    return r
  end
  local activas = slots(pr.activas, 4, "activa")
  -- pasivas: ya no hay slots (dic 2026); todas las aprendidas están puestas siempre
  local pasivas = {}
  for id in pairs(rangos) do
    if lista[id].tipo == "pasiva" then table.insert(pasivas, id) end
  end
  table.sort(pasivas)
  if not activas then
    return nil, "slots inválidos"
  end
  -- equipo {slot: id}: que exista, en su slot, de su clase y con nivel suficiente; inventario: que exista, máx 40
  local equipo, inventario = {}, {}
  for slot, id in pairs(type(pr.equipo) == "table" and pr.equipo or {}) do
    local o = pieza_valida(id)
    if not o or o.slot ~= slot or not o.razas[casa] or o.nivel > nivel then
      return nil, "equipo no válido: " .. tostring(id)
    end
    equipo[slot] = id
  end
  for i, id in ipairs(type(pr.inventario) == "table" and pr.inventario or {}) do
    if not pieza_valida(id) then
      return nil, "objeto que no existe: " .. tostring(id)
    end
    if i > INVENTARIO_MAX then
      return nil, "inventario lleno"
    end
    table.insert(inventario, id)
  end
  -- bolsa {id: cantidad}: materiales y usables que existan, de 1 a PILA_MAX
  local bolsa = {}
  for id, n in pairs(type(pr.bolsa) == "table" and pr.bolsa or {}) do
    if not COSAS[id] or not entero(n, 0, PILA_MAX) then
      return nil, "bolsa no válida: " .. tostring(id)
    end
    if n > 0 then bolsa[id] = n end
  end
  -- monturas creadas (que existan, sin repetir) y la elegida (una de las creadas, o "")
  local monturas, ya = {}, {}
  for _, id in ipairs(type(pr.monturas) == "table" and pr.monturas or {}) do
    if type(id) ~= "string" or not MONTURAS[id] then
      return nil, "montura que no existe: " .. tostring(id)
    end
    -- las especiales (regalos) no se crean: el jugador solo conserva las que ya tenía guardadas
    local regalo_ajeno = false
    if MONTURAS[id].especial and type(base.monturas_previas) == "table" then
      regalo_ajeno = true
      for _, q in ipairs(base.monturas_previas) do if q == id then regalo_ajeno = false end end
    end
    if not ya[id] and not regalo_ajeno then
      ya[id] = true
      table.insert(monturas, id)
    end
  end
  local montura = (type(pr.montura) == "string" and ya[pr.montura]) and pr.montura or ""
  -- barras de carta {monstruo: 0..999}: las que no valgan se dejan fuera (no se rechaza el progreso por eso)
  local barras = {}
  for id, n in pairs(type(pr.barras) == "table" and pr.barras or {}) do
    if type(id) == "string" and CARTAS["carta_" .. id] and entero(n, 1, P.BARRA_LLENA - 1) then barras[id] = n end
  end
  return { nivel = nivel, exp = exp, puntos_stat = puntos_stat, puntos_habilidad = puntos_habilidad,
           stats = st, rangos = rangos, activas = activas, pasivas = pasivas, equipo = equipo, inventario = inventario,
           bolsa = bolsa, monturas = monturas, montura = montura, barras = barras, raza = rc,
           clase = clase, jurada = clase and base.jurada or nil, propio = clase and base.propio or nil }
end

-- Suma experiencia en el servidor (sube niveles y da los puntos). Devuelve los niveles subidos.
local function sumar_exp(pr, cantidad)
  if pr.nivel >= NIVEL_MAX or cantidad <= 0 then
    return 0
  end
  pr.exp = pr.exp + cantidad
  local subidos = 0
  while pr.nivel < NIVEL_MAX and pr.exp >= exp_para_nivel(pr.nivel) do
    pr.exp = pr.exp - exp_para_nivel(pr.nivel)
    pr.nivel = pr.nivel + 1
    pr.puntos_stat = pr.puntos_stat + P.R.puntos_por_nivel
    pr.puntos_habilidad = pr.puntos_habilidad + 1
    subidos = subidos + 1
  end
  if pr.nivel >= NIVEL_MAX then
    pr.exp = 0
  end
  return subidos
end

-- Avisos que tienen que verse en el registro del VPS (allá Nakama corre con --logger.level WARN).
function P.avisar(texto)
  if nk.logger_warn then nk.logger_warn(texto) else nk.logger_info(texto) end
end

function P.copia(t)
  if type(t) ~= "table" then return t end
  local c = {}
  for k, v in pairs(t) do c[k] = P.copia(v) end
  return c
end

-- La pieza tal cual si vale; si solo sobran o fallan sus cartas, la pieza sin cartas; si la pieza ya no existe, nil.
function P.pieza_rescatada(id)
  if type(id) ~= "string" then return nil end
  if pieza_valida(id) then return id end
  local base, _, refino = partir_pieza(id)
  if OBJETOS[base] then return P.armar_pieza(base, math.min(math.max(refino, 0), P.REFINO_MAX), {}) end
  return nil
end

-- Rescate de un progreso guardado que ya no pasa la validación (casi siempre porque cambiaron los datos del juego:
-- un objeto, material, carta o montura que se quitó o cambió, un nivel de equipo que subió...). Antes el servidor
-- lo cambiaba por uno nuevo de nivel 1 y lo guardaba encima a los 10 s: así se perdían personajes enteros.
-- Ahora NUNCA se pierden el nivel ni la experiencia: se saca solo lo que ya no vale (y se anota en `quitado`) y,
-- si los puntos no cuadran, se devuelven todos para que el jugador los vuelva a repartir.
-- Devuelve el progreso limpio y la lista de lo que se tuvo que cambiar.
function P.rescatar_progreso(pr, raza)
  local quitado = {}
  pr = type(pr) == "table" and P.copia(pr) or {}
  local nivel = math.floor(tonumber(pr.nivel) or 1)
  nivel = math.max(1, math.min(NIVEL_MAX, nivel))
  local exp = math.floor(tonumber(pr.exp) or 0)
  exp = math.max(0, math.min(exp, math.max(0, exp_para_nivel(nivel) - 1)))
  pr.nivel, pr.exp = nivel, exp
  -- su clase: la que eligió, si sigue siendo una de las 3 de su raza
  if pr.clase and not P.clase_valida(raza, pr.clase) then
    table.insert(quitado, "clase " .. tostring(pr.clase))
    if type(pr.propio) == "table" then pr.equipo = pr.propio.equipo end      -- la que se fue era prestada: su equipo es el suyo
    pr.clase, pr.jurada, pr.propio = nil, nil, nil
  end
  local casa = P.casa({ raza = raza_corta(raza), clase = pr.clase })
  -- inventario: piezas que existan (sin las cartas que ya no valgan), hasta INVENTARIO_MAX
  local inv = {}
  for _, id in ipairs(type(pr.inventario) == "table" and pr.inventario or {}) do
    local pieza = P.pieza_rescatada(id)
    if pieza and #inv < INVENTARIO_MAX then
      if pieza ~= id then table.insert(quitado, "cartas de " .. tostring(id)) end
      table.insert(inv, pieza)
    else
      table.insert(quitado, "objeto " .. tostring(id))
    end
  end
  -- equipo: lo que ya no se puede llevar puesto vuelve al inventario (si existe y cabe)
  local eq = {}
  for slot, id in pairs(type(pr.equipo) == "table" and pr.equipo or {}) do
    local pieza = P.pieza_rescatada(id)
    local o = pieza and OBJETOS[(partir_pieza(pieza))]
    if pieza and pieza ~= id then table.insert(quitado, "cartas de " .. tostring(id)) end
    if o and o.slot == slot and o.razas[casa] and o.nivel <= nivel then
      eq[slot] = pieza
    elseif o and #inv < INVENTARIO_MAX then
      table.insert(inv, pieza)
      table.insert(quitado, "equipo al inventario: " .. tostring(id))
    else
      table.insert(quitado, "equipo " .. tostring(id))
    end
  end
  pr.inventario, pr.equipo = inv, eq
  -- bolsa: cosas que existan, de 1 a PILA_MAX
  local bolsa = {}
  for id, n in pairs(type(pr.bolsa) == "table" and pr.bolsa or {}) do
    n = math.floor(tonumber(n) or 0)
    if COSAS[id] and n > 0 then
      if n > PILA_MAX then table.insert(quitado, "bolsa " .. tostring(id) .. " (sobre " .. PILA_MAX .. ")") end
      bolsa[id] = math.min(n, PILA_MAX)
    elseif n > 0 then
      table.insert(quitado, "bolsa " .. tostring(id))
    end
  end
  pr.bolsa = bolsa
  -- monturas: las que existan (las especiales que ya tenía se quedan)
  local monturas, ya = {}, {}
  for _, id in ipairs(type(pr.monturas) == "table" and pr.monturas or {}) do
    if type(id) == "string" and MONTURAS[id] and not ya[id] then
      ya[id] = true
      table.insert(monturas, id)
    elseif not ya[id] then
      table.insert(quitado, "montura " .. tostring(id))
    end
  end
  pr.monturas = monturas
  if type(pr.montura) ~= "string" or not ya[pr.montura] then pr.montura = "" end
  local base = { nivel = nivel, exp = exp, monturas_previas = monturas, clase = pr.clase, jurada = pr.jurada, propio = pr.propio }
  local limpio = validar_progreso(P.copia(pr), raza, base)
  if limpio then return limpio, quitado end
  -- los puntos no cuadran: se devuelven todos (stats y árbol) y se vacían los slots
  local st = {}
  for _, s in ipairs(STATS) do st[s] = 0 end
  pr.stats, pr.puntos_stat = st, P.puntos_de(nivel)
  pr.rangos, pr.puntos_habilidad = {}, nivel
  pr.activas, pr.pasivas = { "", "", "", "" }, { "", "" }
  table.insert(quitado, "puntos de stat y de habilidad devueltos")
  limpio = validar_progreso(P.copia(pr), raza, base)
  if limpio then return limpio, quitado end
  -- último recurso (p. ej. una raza que ya no existe): nivel y experiencia, con todos sus puntos por repartir
  local nuevo = progreso_nuevo(raza)
  nuevo.nivel, nuevo.exp, nuevo.puntos_stat, nuevo.puntos_habilidad = nivel, exp, P.puntos_de(nivel), nivel
  nuevo.bolsa, nuevo.inventario, nuevo.monturas = bolsa, inv, monturas
  nuevo.clase, nuevo.jurada = pr.clase, pr.jurada
  table.insert(quitado, "equipo puesto")
  return nuevo, quitado
end

-- El progreso guardado, limpio. Si no pasa la validación se rescata (ver P.rescatar_progreso: nunca vuelve a
-- nivel 1). Con user_id, el personaje tal como estaba guardado queda en "personajes"/"respaldo_rescate" y el
-- motivo en el registro. Sin progreso (personaje recién creado de antes), uno nuevo.
local function progreso_guardado(p, user_id)
  if type(p.progreso) ~= "table" then
    return progreso_nuevo(p.raza)
  end
  local motivo = "nivel no válido: " .. tostring(p.progreso.nivel)
  if entero(p.progreso.nivel, 1, NIVEL_MAX) then
    local base = { nivel = p.progreso.nivel, exp = tonumber(p.progreso.exp) or 0, monturas_previas = p.progreso.monturas,
                   clase = p.progreso.clase, jurada = p.progreso.jurada, propio = p.progreso.propio }
    local ok, limpio, m = pcall(validar_progreso, P.copia(p.progreso), p.raza, base)
    if ok and limpio then
      return limpio
    end
    motivo = ok and m or ("error al validar: " .. tostring(limpio))
  end
  local ok, rescatado, quitado = pcall(P.rescatar_progreso, p.progreso, p.raza)
  if not ok then                              -- ni el rescate pudo: nivel y experiencia, con sus puntos por repartir
    local error_rescate = tostring(rescatado)
    local nivel = math.max(1, math.min(NIVEL_MAX, math.floor(tonumber(p.progreso.nivel) or 1)))
    rescatado = progreso_nuevo(p.raza)
    rescatado.nivel, rescatado.puntos_stat, rescatado.puntos_habilidad = nivel, P.puntos_de(nivel), nivel
    quitado = { "todo menos el nivel (" .. error_rescate .. ")" }
  end
  if user_id then
    P.avisar("progreso rescatado (" .. user_id .. ", nivel " .. tostring(rescatado.nivel) .. "): " .. tostring(motivo)
      .. " | cambiado: " .. table.concat(quitado, ", "))
    pcall(nk.storage_write, { { collection = COLECCION, key = "respaldo_rescate", user_id = user_id,
      value = { personaje = p, motivo = tostring(motivo), quitado = quitado, fecha = math.floor(nk.time() / 1000) },
      permission_read = 0, permission_write = 0 } })
  end
  return rescatado
end

-- ------------------------------------------------------------------ personaje guardado

local function leer_personaje(user_id)
  local r = nk.storage_read({ { collection = COLECCION, key = CLAVE, user_id = user_id } })
  if r and r[1] then
    return r[1].value
  end
  return nil
end

-- Nivel de un personaje guardado (o nil).
function P.nivel_de(p)
  if type(p) ~= "table" then return nil end
  return tonumber(type(p.progreso) == "table" and p.progreso.nivel or nil) or tonumber(p.nivel)
end

-- ¿Hay que frenar este guardado? Devuelve el motivo, o nil si se puede escribir. Lo hecho en una partida solo se
-- escribe encima del MISMO personaje (mismo nombre y raza) y nunca con menos nivel: en el juego el nivel no baja, así
-- que eso solo puede ser un error (datos viejos, un progreso que no se cargó bien...), y si en la ranura activa ya hay
-- otro personaje (el jugador cambió de personaje antes de que la partida lo soltara) se le borraría.
-- Cambiar de personaje (elegir, crear, borrar) y el panel escriben con forzar.
function P.motivo_bloqueo(antes, nuevo)
  if type(antes) ~= "table" or type(nuevo) ~= "table" then return nil end
  local a = type(antes.nombre) == "string" and antes.nombre ~= "" and string.lower(antes.nombre) or nil
  local b = type(nuevo.nombre) == "string" and nuevo.nombre ~= "" and string.lower(nuevo.nombre) or nil
  if (a and b and a ~= b) or antes.raza ~= nuevo.raza then
    return "en la ranura activa ahora hay otro personaje"
  end
  local na, nn = P.nivel_de(antes), P.nivel_de(nuevo)
  if na and nn and nn < na then
    return "bajaba de nivel " .. na .. " a " .. nn
  end
  return nil
end

-- forzar = true: escribe aunque baje el nivel (cambio de personaje en la ranura activa, panel de administrador).
local function guardar_personajes(lista, forzar)
  local antes = {}
  if not forzar and #lista > 0 then
    local leer = {}
    for _, p in ipairs(lista) do
      table.insert(leer, { collection = COLECCION, key = CLAVE, user_id = p.user_id })
    end
    local ok, r = pcall(nk.storage_read, leer)
    if ok and type(r) == "table" then
      for _, o in ipairs(r) do
        if o.user_id then antes[o.user_id] = o.value end
      end
    end
  end
  local escrituras = {}
  for _, p in ipairs(lista) do
    local motivo = not forzar and P.motivo_bloqueo(antes[p.user_id], p.value) or nil
    if motivo then
      P.avisar("guardado bloqueado (" .. tostring(p.user_id) .. "): " .. motivo)
    else
      table.insert(escrituras, { collection = COLECCION, key = CLAVE, user_id = p.user_id, value = p.value,
                                 permission_read = 1, permission_write = 0 })
    end
  end
  if #escrituras > 0 then
    nk.storage_write(escrituras)
  end
end

-- Huella de lo que el jugador gana o cambia (progreso: experiencia, nivel, stats, árbol, equipo, inventario, bolsa,
-- monturas; y oro, monedas de batalla y gremio), sin la posición. Texto con las claves en orden: dos huellas iguales
-- = nada cambió. Sirve para guardar al instante cada cambio sin escribir si no pasó nada.
function P.huella(v)
  local t = type(v)
  if t ~= "table" then return t == "string" and string.format("%q", v) or tostring(v) end
  local claves = {}
  for k in pairs(v) do claves[#claves + 1] = k end
  table.sort(claves, function(a, b) return tostring(a) < tostring(b) end)
  local partes = {}
  for _, k in ipairs(claves) do partes[#partes + 1] = tostring(k) .. "=" .. P.huella(v[k]) end
  return "{" .. table.concat(partes, ",") .. "}"
end

function P.huella_jugador(j)
  return P.huella({ j.progreso, j.oro or 0, j.monedas_bg or 0, j.gremio or "", j.bendiciones or {} })
end

-- Guarda sin tumbar la partida si la base de datos falla (un error en match_loop cierra el mundo para todos y se
-- pierde lo que aún no se había guardado). Devuelve true si guardó.
function P.guardar_seguro(lista)
  local ok, err = pcall(guardar_personajes, lista)
  if not ok then
    P.avisar("no se pudo guardar el progreso de " .. #lista .. " jugador(es): " .. tostring(err))
  end
  return ok
end

-- ------------------------------------------------------------------ hasta 3 personajes por cuenta

local RANURAS_MAX = 3
local CLAVE_RANURAS = "ranuras"
local NOMBRES = "nombres_personaje"

local function leer_ranuras(user_id)
  local r = nk.storage_read({ { collection = COLECCION, key = CLAVE_RANURAS, user_id = user_id } })
  local v = r and r[1] and r[1].value or {}
  if type(v.otras) ~= "table" then v.otras = {} end
  v.activa = tonumber(v.activa) or 1
  return v
end

local function guardar_ranuras(user_id, v)
  nk.storage_write({ { collection = COLECCION, key = CLAVE_RANURAS, user_id = user_id, value = v,
                       permission_read = 1, permission_write = 0 } })
end

-- Letras con tilde y ñ (dos bytes en UTF-8) y su minúscula, para validar y comparar nombres.
local TILDES = { ["á"] = "á", ["é"] = "é", ["í"] = "í", ["ó"] = "ó", ["ú"] = "ú", ["ñ"] = "ñ", ["ü"] = "ü",
                 ["Á"] = "á", ["É"] = "é", ["Í"] = "í", ["Ó"] = "ó", ["Ú"] = "ú", ["Ñ"] = "ñ", ["Ü"] = "ü" }

-- Nombre limpio y su clave en minúsculas, o nil y el motivo. 3 a 16 letras, números o _ (sin espacios).
local function nombre_valido(n)
  if type(n) ~= "string" then return nil, nil, "Escribe un nombre." end
  n = n:gsub("^%s+", ""):gsub("%s+$", "")
  local simple, clave = n, string.lower(n)
  for t, m in pairs(TILDES) do
    simple = simple:gsub(t, "a")
    clave = clave:gsub(t, m)
  end
  if #simple < 3 or #simple > 16 then return nil, nil, "El nombre debe tener entre 3 y 16 letras." end
  if not simple:match("^[%w_]+$") then return nil, nil, "Usa solo letras, números o _ (sin espacios)." end
  return n, clave
end

-- ¿Lo tiene otro? (otro personaje, o el usuario de la cuenta de otro: los personajes de antes se llaman así)
local function nombre_ocupado(clave, user_id)
  local r = nk.storage_read({ { collection = NOMBRES, key = clave, user_id = SISTEMA } })
  if r and r[1] and r[1].value.dueno ~= user_id then return true end
  local ok, us = pcall(nk.users_get_username, { clave })
  if ok and us then
    for _, u in ipairs(us) do
      if u.user_id ~= user_id and string.lower(u.username) == clave then return true end
    end
  end
  return false
end

local function reservar_nombre(clave, nombre, user_id)
  nk.storage_write({ { collection = NOMBRES, key = clave, user_id = SISTEMA, value = { nombre = nombre, dueno = user_id },
                       permission_read = 0, permission_write = 0 } })
end

local function liberar_nombre(nombre)
  local _, clave = nombre_valido(nombre)
  if clave then nk.storage_delete({ { collection = NOMBRES, key = clave, user_id = SISTEMA } }) end
end

-- Nombre del personaje (los de antes, sin nombre propio, usan el usuario de la cuenta).
local function nombre_de(p, user_id)
  if p and type(p.nombre) == "string" and p.nombre ~= "" then return p.nombre end
  local ok, us = pcall(nk.users_get_id, { user_id })
  if ok and us and us[1] then return us[1].username end
  return "Jugador"
end

local function resumen(p, user_id)
  if not p then return {} end
  local nivel = (type(p.progreso) == "table" and tonumber(p.progreso.nivel)) or tonumber(p.nivel) or 1
  return { nombre = nombre_de(p, user_id), bando = p.bando, raza = p.raza, sexo = sexo_valido(p.sexo),
           ojos = opcion(p.ojos, OJOS_N), boca = opcion(p.boca, BOCAS_N), tonos = P.tonos(p.tonos), nivel = nivel,
           clase = type(p.progreso) == "table" and p.progreso.clase or nil }
end

-- Las RPC van en una tabla y no como locales sueltos: Lua permite 200 locales en el bloque principal y este
-- archivo había llegado al tope (Nakama no cargaba el módulo, no arrancaba y el juego recibía error 502).
local RPC = {}

function RPC.personajes_lista(context, _)
  local id = context.user_id
  local rr = leer_ranuras(id)
  local actual = leer_personaje(id)
  local lista = {}
  for i = 1, RANURAS_MAX do
    if i == rr.activa then
      lista[i] = resumen(actual, id)
    else
      lista[i] = resumen(rr.otras[tostring(i)], id)
    end
  end
  return nk.json_encode({ activa = actual and rr.activa or 0, ranuras = lista })
end

function RPC.personaje_elegir(context, payload)
  local id = context.user_id
  local d = nk.json_decode(payload or "{}")
  local i = math.floor(tonumber(d.ranura) or 0)
  if i < 1 or i > RANURAS_MAX then error("ranura inválida") end
  local rr = leer_ranuras(id)
  if i == rr.activa then return nk.json_encode({ ok = true }) end
  local elegido = rr.otras[tostring(i)]
  if not elegido then error("esa ranura está vacía") end
  local actual = leer_personaje(id)
  if actual then
    actual.nombre = nombre_de(actual, id)
    rr.otras[tostring(rr.activa)] = actual
  end
  rr.otras[tostring(i)] = nil
  rr.activa = i
  guardar_personajes({ { user_id = id, value = elegido } }, true)
  guardar_ranuras(id, rr)
  return nk.json_encode({ ok = true })
end

function RPC.personaje_obtener(context, _)
  local p = leer_personaje(context.user_id)
  if p then
    p.progreso = progreso_guardado(p, context.user_id)
    p.nivel = p.progreso.nivel
  end
  return nk.json_encode(p or {})
end

function RPC.personaje_crear(context, payload)
  local id = context.user_id
  local datos = nk.json_decode(payload or "{}")
  local bando, raza = datos.bando, datos.raza
  if not RAZAS[bando] then
    error("bando inválido")
  end
  if not RAZAS[bando][raza] then
    error("la raza no es de ese bando")
  end
  local nombre, clave, motivo = nombre_valido(datos.nombre)
  if not nombre then error(motivo) end
  if nombre_ocupado(clave, id) then error("Ese nombre ya lo tiene otro personaje.") end
  local rr = leer_ranuras(id)
  local actual = leer_personaje(id)
  local mios = { actual }
  for _, o in pairs(rr.otras) do table.insert(mios, o) end
  for _, o in pairs(mios) do                      -- tampoco repetido entre los suyos
    if type(o) == "table" and string.lower(nombre_de(o, id)) == clave then
      error("Ya tienes un personaje con ese nombre.")
    end
  end
  -- ranura libre (la activa primero, si está vacía)
  local libre = nil
  if not actual then
    libre = rr.activa
  else
    for k = 1, RANURAS_MAX do
      if k ~= rr.activa and not rr.otras[tostring(k)] then libre = k break end
    end
  end
  if not libre then error("Ya tienes " .. RANURAS_MAX .. " personajes: borra uno para crear otro.") end
  local p = { nombre = nombre, bando = bando, raza = raza, sexo = sexo_valido(datos.sexo),
              ojos = opcion(datos.ojos, OJOS_N), boca = opcion(datos.boca, BOCAS_N), tonos = P.tonos(datos.tonos),
              nivel = 1, progreso = progreso_nuevo(raza) }
  reservar_nombre(clave, nombre, id)
  if actual then                                 -- el que estaba activo pasa a su ranura
    actual.nombre = nombre_de(actual, id)
    rr.otras[tostring(rr.activa)] = actual
  end
  rr.otras[tostring(libre)] = nil
  rr.activa = libre
  guardar_personajes({ { user_id = id, value = p } }, true)
  guardar_ranuras(id, rr)
  return nk.json_encode(p)
end

function RPC.mundo_unirse(_, _)
  -- una sola partida del mundo: se recuerda en la caché local (el listado de partidas tarda en actualizarse)
  local id = nk.localcache_get("mundo_partida")
  if id and nk.match_get(id) then
    return nk.json_encode({ match_id = id })
  end
  local partidas = nk.match_list(1, true, "mundo", 0, 10000, "")
  if partidas and #partidas > 0 then
    id = partidas[1].match_id
  else
    id = nk.match_create("gatos_vs_perros", {})
  end
  nk.localcache_put("mundo_partida", id, 0)
  return nk.json_encode({ match_id = id })
end

nk.register_rpc(RPC.personaje_obtener, "personaje_obtener")
nk.register_rpc(RPC.personaje_crear, "personaje_crear")
nk.register_rpc(RPC.personajes_lista, "personajes_lista")
nk.register_rpc(RPC.personaje_elegir, "personaje_elegir")
nk.register_rpc(RPC.mundo_unirse, "mundo_unirse")

-- ------------------------------------------------------------------ habilidades en PvP

local valor_guardable                        -- se define con la partida (más abajo)

-- Valores del personaje (mismas fórmulas que Progresion.valores() del cliente): lo de su raza + puntos + bonos del equipo.
-- El cliente muestra los stats partiendo de 10 (P.R.base) y descuenta ese 10 en las cuentas; acá el 10 no se suma nunca,
-- así que stat() ya es "lo que pasa de 10" y puede ser negativo en lo que su raza tiene bajo.
local function bono_stat(t, s)                       -- {stat: n} con stats nuevas o de antes
  local v = 0
  for k, n in pairs(t) do
    if (STAT_VIEJA[k] or k) == s and type(n) == "number" then v = v + n end
  end
  return v
end

-- Lo que da cada punto está en juego/datos/habilidades.json, reglas.stats (P.R), igual que en el juego. P.stat_equipo: los puntos de ese stat
-- que trae el equipo puesto (sin cartas), que además dan lo propio de la pieza (las claves _equipo).
function P.stat_equipo(pr, s)
  local v = 0
  for _, id in pairs(pr.equipo or {}) do
    local o = OBJETOS[(partir_pieza(id))]
    if o then
      local _, _, refino = partir_pieza(id)
      v = v + P.bono_refinado(bono_stat(o.bonos, s), refino)
    end
  end
  return v
end

local function stat(pr, s)
  local v = (pr.stats[s] or 0) + ((P.STATS_RAZA[pr.raza] or {})[s] or 0) + P.stat_equipo(pr, s)
  for _, e in ipairs(efectos_puestos(pr)) do         -- cartas con puntos de stat
    if type(e.stats) == "table" then v = v + bono_stat(e.stats, s) end
  end
  return v
end

-- Lo que un stat le da al ataque ("ataque") o al poder ("poder"): por punto, el premio por decenas (la decena al cuadrado, contando los 10
-- de base) y lo propio del equipo.
function P.aporte(pr, s, que)
  local v = stat(pr, s)
  return P.R[que] * v + P.R.premio * math.floor(math.max(0, v + P.R.base) / 10) ^ 2 + P.R[que .. "_equipo"] * P.stat_equipo(pr, s)
end

-- Ataque básico: Fuerza cuerpo a cuerpo, Destreza a distancia. Para los topes del servidor cuenta la mayor. El de las clases de magia
-- lleva en cambio una parte de su poder (golpe_de).
local function stat_golpe(pr)
  return math.max(P.aporte(pr, "fuerza", "ataque"), P.aporte(pr, "destreza", "ataque"))
end

-- Suma de un % de las cartas puestas (poder, vel_ataque...).
local function pct_cartas(pr, clave)
  local v = 0
  for _, e in ipairs(efectos_puestos(pr)) do v = v + (tonumber(e[clave]) or 0) end
  return v
end

-- El ajuste de su clase como multiplicador (Progresion.ajuste_clase del juego): "danio", lo que hace; "recibe", lo que le quitan.
function P.ajuste(pr, que)
  return 1 + ((P.EQUILIBRIO[P.CLASE_DE[P.arbol(pr)] or ""] or {})[que] or 0) / 100
end

-- Poder de las habilidades, sin el ajuste de su clase (poder_de lo trae): sale del stat de la clase (Fuerza cuerpo a cuerpo, Destreza tiro,
-- Inteligencia magia).
function P.poder_base(pr)
  return math.floor((40 + P.aporte(pr, P.STAT_PODER[P.arbol(pr)] or "inteligencia", "poder") + 2 * (pr.nivel - 1)) * (1 + pct_cartas(pr, "poder") / 100) + 0.5)
end

local function poder_de(pr)
  return math.floor(P.poder_base(pr) * P.ajuste(pr, "danio") + 0.5)
end

-- Lo que el stat le suma al golpe básico (Progresion.valores del juego) o, en las clases de magia, la parte de su poder que
-- diga la tabla. Cuenta la mayor de las dos porque sin arma también ellas pegan zarpazos.
local function golpe_de(pr)
  local n = stat_golpe(pr)
  if P.GOLPE_DE[P.arbol(pr)] then n = math.max(n, P.poder_base(pr) * P.GOLPE.parte_poder / 100) end
  return n
end

local function ataque_medio(pr)
  return (47.5 + golpe_de(pr) + 2 * (pr.nivel - 1)) * P.ajuste(pr, "danio")
end

-- Ritmo mínimo del ataque básico: el cliente pega cada 1 s / velocidad_ataque (ASPD: Agilidad y un poco de Destreza, con tope); se acepta
-- hasta un 40% antes por latencia y por las habilidades que aceleran el ataque.
local function enfriamiento_golpe(pr)
  local entre = math.max(0.05, 1 - (P.R.aspd_agilidad * stat(pr, "agilidad") + P.R.aspd_destreza * stat(pr, "destreza")) / 100)
    * (1 - math.min(P.R.aspd_equipo_tope, P.R.aspd_equipo * P.stat_equipo(pr, "agilidad")) / 100)
  local va = math.min(50 / (200 - P.R.aspd_tope), (1 + pct_cartas(pr, "vel_ataque") / 100) / entre)
  if P.GOLPE_DE[P.arbol(pr)] and (pr.equipo or {}).arma then va = va / P.GOLPE.cadencia end      -- bastón, tótem y báculo: más lentos
  return math.max(1, math.floor(TICKS / va * 0.6))
end

-- Gato de la fortuna (Bobtail japonés): +5%, como Progresion.PASIVAS_STATS del juego.
P.CRITICO_RAZA = { gato_rubio = 5 }
function P.prob_critico(pr)
  return math.min(0.6, 0.05 + (P.R.critico * stat(pr, "suerte") + P.R.critico_equipo * P.stat_equipo(pr, "suerte") + (P.CRITICO_RAZA[pr.raza] or 0)) / 100)
end

-- Stat Suerte (mismas cuentas que Progresion.valores): daño crítico sobre el ×1,5; los críticos ignoran una parte de la defensa del otro (tope
-- 30%) y curan parte de su daño (tope 15%, entra en el margen de robo de vida de golpe_pvp); los que le dan le hacen menos (tope 15%).
function P.danio_critico(pr)
  return 1.5 + (P.R.critico_danio * stat(pr, "suerte") + P.R.critico_danio_equipo * P.stat_equipo(pr, "suerte")) / 100
end

function P.critico_ignora(pr)
  return math.max(0, math.min(30, P.R.critico_ignora * stat(pr, "suerte"))) / 100
end

function P.resiste_critico(pr)
  return math.max(0, math.min(15, P.R.resiste_critico * stat(pr, "suerte"))) / 100
end

-- Suerte del que recibe: probabilidad (tope 30%) de que un crítico le entre como golpe normal.
function P.evita_critico(pr)
  return math.max(0, math.min(30, P.R.evita_critico * stat(pr, "suerte"))) / 100
end

-- Probabilidad de no caer en un estado que le pone otro jugador (Progresion.prob_resistir del juego): Vitalidad los físicos, Inteligencia los
-- mentales; Suerte un poco de los dos.
P.RESISTIBLES = { aturdido = "vitalidad", paralizado = "vitalidad", congelado = "vitalidad", enredado = "vitalidad", veneno = "vitalidad",
  quemado = "vitalidad", cegado = "inteligencia", aterrorizado = "inteligencia", maldito = "inteligencia", petrificado = "inteligencia",
  debilitado = "inteligencia", eclipsado = "inteligencia", clavado = "vitalidad", raton = "inteligencia", cuervo = "inteligencia", hilo = "inteligencia" }
function P.prob_resistir(pr, tipo)
  local s = P.RESISTIBLES[tipo]
  if not s then return 0 end
  return math.max(0, math.min(P.R.estado_tope, P.R.estado * stat(pr, s) + P.R.estado_suerte * stat(pr, "suerte"))) / 100
end

-- Precisión: nivel + Destreza (con los 10 de base). El que recibe el golpe la compara con su esquive (nivel + Agilidad); lo tira su cliente.
function P.precision(pr)
  return pr.nivel + P.R.base + stat(pr, "destreza")
end

-- Casteo: las habilidades con "casteo" se castean antes de salir; la Destreza las acorta y con casteo_instantaneo (150) salen al instante.
-- Segundos que tarda con su Destreza.
function P.tiempo_casteo(pr, casteo)
  if not casteo or casteo <= 0 then return 0 end
  return casteo * math.max(0, 1 - stat(pr, "destreza") / (P.R.casteo_instantaneo - P.R.base))
end

-- Experiencia por derrotar un monstruo: de su zona y a un ritmo razonable. parte: fracción de la experiencia
-- (party con experiencia compartida; 0 = solo el botín); con_oro: si le toca el botín (el oro va con el botín).
-- Devuelve la experiencia que sumó (0 si solo le tocó el botín) o nil si se rechazó.
-- Oro de una derrota (mercado.json): a veces muy poco (normales), siempre un poco más (minijefes y jefes).
local function oro_de(m)
  local r = (MERCADO.oro or {})[m.rango] or (MERCADO.oro or {}).normal
  if not r or math.random() >= (r.prob or 0) then return 0 end
  local n = math.floor((r.base or 1) + m.nivel * (r.por_nivel or 0))
  return math.random(math.max(1, math.ceil(n / 2)), math.max(1, n))
end

local function exp_monstruo(state, yo, datos, dispatcher, parte, con_oro, rango, bonus)
  parte = parte or 1
  if con_oro == nil then con_oro = true end
  local m = MONSTRUOS[datos.monstruo]
  if not m or not yo.x then
    return
  end
  local zona = zona_de(yo.x, yo.z)
  if zona and not m.zonas[zona] then
    nk.logger_info("exp rechazada: " .. tostring(datos.monstruo) .. " no es de la zona " .. zona)
    return
  end
  yo.derrotas = yo.derrotas or {}
  local recientes = {}
  for _, t in ipairs(yo.derrotas) do
    if t > state.tick - 60 * TICKS then table.insert(recientes, t) end
  end
  if #recientes >= P.MAX_DERROTAS_MINUTO then
    yo.derrotas = recientes
    nk.logger_info("exp rechazada: demasiadas derrotas por minuto")
    return
  end
  table.insert(recientes, state.tick)
  yo.derrotas = recientes
  local extra = 0                                   -- cartas de experiencia (Ardilla bellotera)
  for _, e in ipairs(efectos_puestos(yo.progreso)) do extra = extra + (tonumber(e.exp) or 0) end
  local exp = math.floor(m.exp * (1 + extra / 100) * parte * (bonus and bonus.exp or 1) + 0.5)
  if exp > 0 and sumar_exp(yo.progreso, exp) > 0 and yo.presencia then
    P.guardar_seguro({ { user_id = yo.presencia.user_id, value = valor_guardable(yo) } })   -- subió de nivel
  end
  local oro = con_oro and oro_de(m) or 0
  local mr = P.mejora_pasiva(yo, "manos_rapidas")    -- Manos rápidas (Gato negro): +15% de oro (sube con el rango)
  if oro > 0 and mr > 0 then
    local x = oro * (1 + 0.15 * mr)
    oro = math.floor(x) + ((math.random() < x - math.floor(x)) and 1 or 0)
  end
  if oro > 0 and dispatcher then
    yo.oro = (yo.oro or 0) + oro
    dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = yo.oro, ganado = oro }), { yo.presencia })
  end
  if con_oro and dispatcher then P.soltar_botin(dispatcher, yo, m, rango or m.rango, bonus) end   -- con el oro va el botín
  return exp
end

local function mejora_rango(pr, id)
  local m = 1 + 0.15 * math.max(0, (pr.rangos[id] or 1) - 1)
  -- y las mejoras del árbol que apuntan a esa habilidad ("danio": % por rango)
  local lista = HABILIDADES[tostring(id):match("^(.-)__") or ""] or {}      -- el id empieza con la raza
  for t, r in pairs(pr.rangos or {}) do
    local h = lista[t]
    if h and h.tipo == "mejora" and h.mejora and h.mejora.habilidad == id and h.mejora.danio then
      m = m + h.mejora.danio / 100 * r
    end
  end
  return m
end

-- Cuántos golpes puede dar un lanzamiento como máximo (contra jugadores) y por cuánto tiempo (ticks).
local function limites(mec)
  if mec.forma == "chaman" then return mec.tope_golpes or 1, math.floor((mec.tope_s or 5) * TICKS) end      -- los trae escritos (mastin_chaman_datos.py)
  local golpes = mec.golpes or 1
  if mec.duracion and mec.cada and not mec.golpes then
    golpes = math.floor(mec.duracion / mec.cada + 0.5)
  end
  if mec.rebotes then
    golpes = mec.rebotes + 1
  end
  if mec.meteoros then
    golpes = mec.meteoros                      -- Lluvia de meteoros: un golpe por meteoro
  end
  if mec.invoca then
    golpes = math.floor((mec.duracion or 10) / (mec.invoca.cada or 1)) * (mec.invoca.n or 1)
  end
  if mec.vuelve then golpes = golpes * 2 end    -- Puerta voladora: pega al ir y al volver
  local objetivos = (mec.forma == "circulo" or mec.forma == "area" or mec.forma == "cono" or mec.forma == "muro"
                     or mec.forma == "cruz" or mec.perfora) and 8 or 1
  local dur = (mec.retraso or 0) + (mec.duracion or 0) + 3
  return golpes * objetivos, math.floor(dur * TICKS)
end

-- Alcance máximo de un golpe de habilidad desde el que la lanzó (con margen por la latencia).
local function alcance_de(mec)
  if mec.forma == "chaman" then return 22 end    -- el tótem plantado sigue trabajando aunque él se aleje; a los 20 bloques vuelve solo
  local a = (mec.alcance or 0) + (mec.radio or 0) + 2.5
  if mec.mov then
    a = a + (mec.mov.dist or 0)
  end
  if mec.forma == "invocar" or mec.forma == "trampa" then
    a = a + 6
  end
  if mec.contra then
    a = a + 1.5                                -- Iaidō: el contraataque llega hasta 3,5 bloques
  end
  if mec.sigue then
    a = a + 3.5                                -- Cae la cumbre: persigue al que eligió mientras cae
  end
  return a
end

-- ------------------------------------------------------------------ golpes entre jugadores
-- En PvP cada cliente calcula su daño igual que contra un monstruo (sus mejoras, pasivas, cartas, crítico...) y lo
-- manda; el servidor lo valida (lanzamiento, alcance, ritmo y un tope según sus stats) y se lo pasa al que lo
-- recibe (OP_GOLPE_ENTRANTE), que aplica lo suyo igual que contra un monstruo: esquivas, guardias, Iaidō, Kawarimi,
-- escudos, sin KO, su defensa (golpes) o su resistencia (habilidades). El que recibe contesta con lo que le quitó
-- (OP_GOLPE_RESULTADO) y el servidor lo resta de su vida, avisa a todos (OP_GOLPE) y lleva el KO y la experiencia.
-- Si no contesta en ESPERA_RESULTADO, el servidor resuelve el golpe con su defensa o su resistencia.
local bg_ko                                  -- se define con el Battleground (más abajo)

-- {slot: rareza} de lo que lleva puesto (los demás arman su modelo con eso).
local function rarezas_puestas(pr)
  local r = {}                              -- vacío puede llegar como [] (el cliente lo toma como {})
  for slot, id in pairs(pr.equipo or {}) do
    local o = OBJETOS[(partir_pieza(id))]
    if o then r[slot] = o.rareza end
  end
  return r
end

local function distancia2(a, b)
  if a.sede or b.sede then return math.huge end
  local dx, dz = a.x - b.x, a.z - b.z
  return dx * dx + dz * dz
end

-- Equipo de batalla: % de daño contra jugadores y % de daño recibido de jugadores que se ahorra.
local function pvp_de(pr)
  local d, r = 0, 0
  for _, id in pairs(pr.equipo or {}) do
    local o = OBJETOS[(partir_pieza(id))]
    if o and type(o.pvp) == "table" then
      d = d + (tonumber(o.pvp.danio) or 0)
      r = r + (tonumber(o.pvp.reduccion) or 0)
    end
  end
  return d, math.min(60, r)
end

P.ESPERA_RESULTADO = 2 * TICKS
P.TOPE_MULT = 5                          -- margen para mejoras de daño, marcas, Honor, corte limpio...
P.ESTADOS_PVP = { frenado = true, congelado = true, aturdido = true, paralizado = true, derribado = true, elevado = true, enredado = true,
  quemado = true, veneno = true, cegado = true, provocado = true, empujado = true, atraido = true, debilitado = true,
  marcado = true, petrificado = true, maldito = true, pulgas = true, aterrorizado = true, eclipsado = true,
  revelar = true,                            -- revelar: deja a la vista al que estaba invisible
  mojado = true, raton = true, clavado = true, cuervo = true, hilo = true, sin_maldicion = true }      -- los del Chamán del Mastín; sin_maldicion se las saca
P.ESTADOS_DANIO = { quemado = true, veneno = true, maldito = true }   -- su daño llega como golpes "efecto"

-- % de las pasivas que suben stats (las mismas que Progresion.PASIVAS_STATS del cliente)
P.PASIVAS_VIDA = { maine_coon__melena_de_leon = 8, mastin_tibetano__muralla_viva = 15, cuerpo_templado = 10,
                       duro_de_roer = 12, fe = 6 }
P.PASIVAS_ATAQUE = { rottweiler__mandibula_de_hierro = 10, brazos_fuertes = 10 }
P.PASIVAS_DEFENSA = { piel_dura = 10, cuerpo_templado = 10 }

function P.bono_pasivas(j, tabla)
  local rc = raza_corta(j.raza)
  local b = 0
  for id, v in pairs(tabla) do                -- la de raza, con su id completo
    if id:sub(1, #rc + 2) == rc .. "__" then b = b + v end
  end
  for _, id in ipairs(j.progreso.pasivas or {}) do   -- las equipadas: "rama__nombre" cuenta por el nombre
    if type(id) == "string" and id ~= "" then
      local clave = id
      local i = id:find("__", 1, true)
      if i then
        local resto = id:sub(i + 2)
        local k = resto:find("__", 1, true)
        clave = k and resto:sub(1, k - 1) or resto
      end
      b = b + (tabla[clave] or 0) * mejora_rango(j.progreso, id)   -- las equipadas suben con su rango
    end
  end
  return b
end

-- ¿Tiene equipada la pasiva "rama__slug"?
function P.tiene_pasiva(j, slug)
  return P.mejora_pasiva(j, slug) > 0
end

-- Mejora de rango (1..1,6, como mejora_rango) de la pasiva "rama__slug" equipada; 0 si no la tiene.
-- Las pasivas equipables suben +15% por rango igual que las activas (cliente: Progresion.PASIVAS_RANGO).
function P.mejora_pasiva(j, slug)
  for _, id in ipairs(j.progreso.pasivas or {}) do
    if type(id) == "string" and id:sub(-(#slug + 2)) == "__" .. slug then
      return mejora_rango(j.progreso, id)
    end
  end
  return 0
end

P.CERCA = 4                                   -- "aliados cerca" (el radio de Bandera del bando)
P.SIETE_VIDAS = 180 * TICKS

-- Segundos de más de una habilidad por las pasivas del que la lanza (Raíces: el Tótem de vida dura 3 s más).
function P.duracion_extra(j, id)
  if id == "golden_retriever__totem_de_vida" then return 3 * P.mejora_pasiva(j, "raices") end
  return 0
end

-- Buen amigo: el que tiene un Golden aliado cerca (sin KO) se cura 1% por segundo (lo informa el cliente).
function P.buen_amigo(state, id, j)
  if j.ko > 0 or not j.x then return end
  for id2, o in pairs(state.jugadores) do
    if id2 ~= id and o.bando == j.bando and o.ko == 0 and o.x and raza_corta(o.raza) == "golden_retriever"
        and distancia2(o, j) <= (P.CERCA + 1) ^ 2 then
      P.dar_cura(j, 0.01 * P.vm_de(j) * 1.2)
      return
    end
  end
end

-- Cubrir aliado (golpe de monstruo): el cubierto le pasa al Pastor su parte; el servidor revisa que lo cubra de
-- verdad, que estén cerca y que no pase de lo que puede ser (la mitad de su vida máxima por golpe, una vez la vida
-- máxima entera por cada vez que lo cubre).
function P.cubrir(dispatcher, state, id_yo, yo, datos)
  local cu = yo.cubierto
  local d = math.floor(tonumber(datos.d) or 0)
  if not cu or cu.hasta < state.tick or cu.por ~= datos.a or d <= 0 then return end
  local pastor = state.jugadores[cu.por]
  if not pastor or pastor.ko > 0 or not pastor.x or not yo.x or distancia2(pastor, yo) > cu.lejos ^ 2 then
    return
  end
  local vm = P.vm_de(yo)
  d = math.min(d, math.floor(vm * 0.5), math.floor(vm - (cu.total or 0)))
  if d <= 0 then return end
  cu.total = (cu.total or 0) + d
  dispatcher.broadcast_message(P.OP_CUBRIR_ENTRANTE, nk.json_encode({ de = id_yo, d = d }), { pastor.presencia })
end

-- Vida máxima del jugador (la misma fórmula que Progresion.valores() del cliente).
function P.vida_max_de(j)
  local pr = j.progreso
  local base = 600 + P.R.vida * stat(pr, "vitalidad") + P.R.vida_equipo * P.stat_equipo(pr, "vitalidad") + 20 * ((pr.nivel or 1) - 1)
  return math.max(1, math.floor(base * (1 + (P.bono_pasivas(j, P.PASIVAS_VIDA) + pct_cartas(pr, "vida")) / 100) + 0.5))
end

function P.vm_de(j)
  if not j.vm then j.vm = P.vida_max_de(j) end
  return j.vm
end

-- Lo que queda de un golpe después de la defensa o de la defensa mágica del que recibe (Progresion.danio_tras_defensa del juego): la del equipo
-- quita un % y la del stat (Vitalidad o Inteligencia) resta un número fijo, hasta la mitad de lo que quedaba. fisico: golpes básicos y
-- habilidades de las clases de Fuerza y Destreza. Al final, lo que su clase recibe de más o de menos.
function P.tras_defensa(j, danio, fisico, ignora)
  local pr, R = j.progreso, P.R
  local mitad = R.defensa_mitad + R.defensa_mitad_nivel * (pr.nivel or 1)
  local vit, pct, fija = P.stat_equipo(pr, "vitalidad"), 0, 0
  if fisico then
    local m = R.defensa_base + vit
    pct = 1 - mitad / (m + mitad) * (1 - P.bono_pasivas(j, P.PASIVAS_DEFENSA) / 100)
    fija = R.defensa_vitalidad * stat(pr, "vitalidad")
  else
    local m = R.defensa_base + R.resistencia_equipo_inteligencia * P.stat_equipo(pr, "inteligencia") + R.resistencia_equipo_vitalidad * vit
    pct = m / (m + mitad)
    fija = R.resistencia_inteligencia * stat(pr, "inteligencia")
  end
  ignora = 1 - (ignora or 0)
  local queda = danio * (1 - math.min(R.defensa_tope / 100, pct) * ignora)
  queda = queda - math.min(queda / 2, math.max(0, fija) * ignora)
  return math.max(1, math.floor(queda * P.ajuste(pr, "recibe") + 0.5))
end

function P.ataque_max(j)
  local pr = j.progreso
  return (55 + golpe_de(pr) + 2 * ((pr.nivel or 1) - 1)) * (1 + P.bono_pasivas(j, P.PASIVAS_ATAQUE) / 100) * P.ajuste(pr, "danio")
end

-- Lo más que puede llegar a multiplicar un golpe: crítico (con sus cartas) × cartas de daño × P.TOPE_MULT.
function P.mult_tope(pr)
  return P.danio_critico(pr) * (1 + pct_cartas(pr, "critico_danio") / 100) * (1 + math.max(0, pct_cartas(pr, "danio")) / 100)
      * P.TOPE_MULT
end

-- Pelaje sagrado, la pasiva fija del Clérigo: sus curaciones, a él y a sus aliados, son 10% más fuertes.
function P.mult_cura(j)
  return P.CLASE_DE[P.arbol(j.progreso)] == "Clérigo" and 1.1 or 1
end

-- Lo que cura una habilidad (sin el margen de dar_cura): para "top curación" en los jefes.
function P.cura_de(mec, vm, m, du)
  local c = 0
  if mec.cura then c = c + mec.cura / 100 * vm * m end
  if mec.cura_s then c = c + mec.cura_s / 100 * vm * m * ((mec.duracion or 1) + (du or 0)) end
  return c
end

-- La pone la partida del mundo (fauna compartida): anota la curación en las peleas con minijefes y jefes.
function P.curacion_dada() end

-- Cura que el cliente puede informar (OP_CURA): la dan las habilidades y pociones validadas y el robo de vida.
function P.dar_cura(j, cantidad)
  j.cura_permitida = math.min((j.cura_permitida or 0) + math.max(0, cantidad), 3 * P.vm_de(j))
end

-- Habilidades que se reinician al matar (Corte relámpago del Husky): el cliente borra su enfriamiento y acá se quita
-- el margen del servidor, para que el nuevo lanzamiento valga. Con `id`: el KO fue con esa habilidad (PvP). Sin `id`
-- (monstruo compartido, el servidor no sabe con qué golpe): las que lanzó hace poco (ventana del lanzamiento abierta).
function P.reiniciar_al_matar(state, j, id)
  if not j or not j.cd then return end
  if id then
    local lista = HABILIDADES[P.arbol(j.progreso)]
    local h = lista and lista[id]
    if h and h.mec and h.mec.reinicia_al_matar then j.cd[id] = nil end
    return
  end
  for hid, l in pairs(j.lanzamientos or {}) do
    if l.mec and l.mec.reinicia_al_matar and l.hasta >= state.tick then j.cd[hid] = nil end
  end
end

-- Daño ya resuelto a otro jugador: sin KO, vida, aviso a todos, KO y experiencia.
function P.aplicar_danio(dispatcher, state, id_atacante, id_otro, otro, danio, habilidad, forzado)
  if otro.ko > 0 then return end
  local yo = state.jugadores[id_atacante]
  -- Cubrir aliado: su parte del golpe va al Pastor, que la recibe como un golpe (con sus defensas)
  local cubre = 0
  local cu = otro.cubierto
  if cu and cu.hasta >= state.tick and yo and danio > 1 then
    local pastor = state.jugadores[cu.por]
    if pastor and pastor.ko == 0 and pastor.x and otro.x and distancia2(pastor, otro) <= cu.lejos ^ 2 then
      cubre = math.floor(danio * cu.pct / 100)
      if cu.bolsa then                         -- Cordada: entre todos los que ata, hasta una vida suya entera por vez
        cubre = math.min(cubre, math.floor(cu.bolsa.queda))
        cu.bolsa.queda = cu.bolsa.queda - cubre
      end
      if cubre > 0 then
        danio = danio - cubre
        P.entrante(dispatcher, state, id_atacante, pastor, cubre, { habilidad = habilidad, fisico = habilidad == nil })
      end
    end
  end
  if otro.sin_ko_hasta and otro.sin_ko_hasta > state.tick and danio >= otro.vida then
    danio = math.max(0, otro.vida - 1)
  end
  local siete = false                         -- Gato negro: Siete vidas, una vez cada 3 min
  if danio >= otro.vida and raza_corta(otro.raza) == "gato_negro" and (otro.siete_hasta or 0) <= state.tick then
    danio = math.max(0, math.floor(otro.vida) - 1)
    otro.siete_hasta = state.tick + P.SIETE_VIDAS
    siete = true
  end
  if not siete and danio >= otro.vida then siete = P.vuelta(state, otro) end      -- Mastín tibetano, Chamán: cae y se levanta solo
  if siete == "vuelta" then danio = math.max(0, math.floor(otro.vida) - 1) end
  otro.vida = math.max(0, otro.vida - danio)
  dispatcher.broadcast_message(OP_GOLPE, nk.json_encode({
    atacante = id_atacante, objetivo = id_otro, danio = danio, vida = math.floor(otro.vida), vm = P.vm_de(otro),
    habilidad = habilidad, forzado = forzado or nil, cu = cubre > 0 and cubre or nil, sv = siete or nil }))
  if otro.vida <= 0 then
    if yo and habilidad then P.reiniciar_al_matar(state, yo, habilidad) end
    if yo and P.tiene_pasiva(yo, "hijo_del_nilo") then
      P.dar_cura(yo, P.vm_de(yo) * 0.02 * P.mejora_pasiva(yo, "hijo_del_nilo") * 1.5)
    end
    otro.ko = state.bg and (BG.reaparece or 5) * TICKS or TICKS_KO
    otro.m = false
    otro.pendientes = nil
    dispatcher.broadcast_message(OP_KO, nk.json_encode({ atacante = id_atacante, objetivo = id_otro }))
    if state.bg then                          -- en el Battleground los KO dan puntos, no experiencia
      bg_ko(dispatcher, state, yo or { bando = otro.bando == "gatos" and "perros" or "gatos" }, id_otro, otro)
      return
    end
    if yo and yo.progreso.nivel < NIVEL_MAX then
      local cantidad = P.EXP_POR_NIVEL_KO * otro.progreso.nivel
      sumar_exp(yo.progreso, cantidad)
      dispatcher.broadcast_message(OP_EXP, nk.json_encode({ cantidad = cantidad, nivel = yo.progreso.nivel,
        exp = yo.progreso.exp }), { yo.presencia })
      guardar_personajes({ { user_id = id_atacante, value = valor_guardable(yo) } })
    end
  end
end

-- Golpe validado: se le aplica el equipo de batalla y se le pasa al que lo recibe para que aplique lo suyo.
-- info = { habilidad, fisico (ataque básico), ignora (0..1 de su reducción, corte limpio), ejecuta, robo }
function P.golpe_pvp(dispatcher, state, id_yo, yo, id_otro, otro, danio, tope, info)
  if state.bg and (state.bg.fin or state.tick < state.bg.prep_hasta) then
    return                                    -- Battleground: sin daño en la preparación ni al terminar
  end
  danio = math.min(math.floor(tonumber(danio) or 0), math.floor(tope + 0.5))
  if danio <= 0 then return end
  if info.cr and math.random() < P.evita_critico(otro.progreso) then      -- Suerte: el crítico le entra como golpe normal
    danio = math.max(1, math.floor(danio / (P.danio_critico(yo.progreso) * (1 + pct_cartas(yo.progreso, "critico_danio") / 100)) + 0.5))
    info.cr = nil
    if not info.corte then info.ignora = nil end
  end
  local mas, menos = pvp_de(yo.progreso), select(2, pvp_de(otro.progreso))
  menos = menos * (1 - (info.ignora or 0))
  local rc = info.cr and P.resiste_critico(otro.progreso) or 0   -- Suerte del que recibe: resiste los críticos
  danio = math.max(1, math.floor(danio * (1 + mas / 100) * (1 - menos / 100) * (1 - rc) + 0.5))
  -- robo de vida, Luz que pega, Vínculo de almas, Voluntad inquebrantable...: el cliente lo cura y lo informa
  P.dar_cura(yo, danio * (0.4 + (info.robo or 0) / 100))
  P.entrante(dispatcher, state, id_yo, otro, danio, info)
end

-- Se le pasa el golpe (ya validado) al que lo recibe; contesta con OP_GOLPE_RESULTADO (o lo resuelve el servidor).
function P.entrante(dispatcher, state, id_yo, otro, danio, info)
  state.n_golpe = (state.n_golpe or 0) + 1
  local n = state.n_golpe
  otro.pendientes = otro.pendientes or {}
  local atacante = state.jugadores[id_yo]
  -- habilidades de las clases de Fuerza y Destreza: las frena la defensa, como un golpe; las de magia, la defensa mágica
  local df = info.fisico or (atacante and atacante.progreso and (P.STAT_PODER[P.arbol(atacante.progreso)] or "inteligencia") ~= "inteligencia") or nil
  otro.pendientes[n] = { atacante = id_yo, danio = danio, habilidad = info.habilidad, fisico = df,
                         ignora = info.ignora, ejecuta = info.ejecuta, hasta = state.tick + P.ESPERA_RESULTADO }
  -- Peso pesado (Mastín): sus golpes no se esquivan
  local ne = atacante and atacante.progreso and P.tiene_pasiva(atacante, "peso_pesado") or nil
  local pr = atacante and atacante.progreso and P.precision(atacante.progreso) or nil   -- nivel + Destreza, contra su esquive
  dispatcher.broadcast_message(P.OP_GOLPE_ENTRANTE, nk.json_encode({ n = n, atacante = id_yo, danio = danio,
    habilidad = info.habilidad, fisico = info.fisico or nil, ignora = info.ignora, ejecuta = info.ejecuta or nil,
    ne = ne, pr = pr, df = df, cr = info.cr or nil }),                                  -- un crítico no se esquiva (salvo el esquive perfecto)
    { otro.presencia })
end

-- El que recibió el golpe dice cuánto le quitó (0 si lo esquivó, lo bloqueó o se lo comió un escudo).
function P.golpe_resultado(dispatcher, state, id_yo, yo, datos)
  local n = tonumber(datos.n)
  local p = n and yo.pendientes and yo.pendientes[n]
  if not p then return end
  yo.pendientes[n] = nil
  local final = math.max(0, math.min(math.floor(tonumber(datos.danio) or 0), p.danio * 2))
  -- nada de esquivarlo todo: si evitó más de 3 de cada 4 de sus últimos golpes, cuenta un poco igual
  yo.evitados = yo.evitados or {}
  table.insert(yo.evitados, final <= 0 and 1 or 0)
  if #yo.evitados > 20 then table.remove(yo.evitados, 1) end
  local suma = 0
  for _, e in ipairs(yo.evitados) do suma = suma + e end
  if final <= 0 and #yo.evitados >= 10 and suma / #yo.evitados > 0.75 then
    final = math.floor(p.danio * 0.25)
  elseif final > 0 then
    final = math.max(final, math.floor(p.danio * 0.1))
  end
  P.aplicar_danio(dispatcher, state, p.atacante, id_yo, yo, final, p.habilidad)
end

-- No contestó a tiempo (se fue, o mucho retraso): el servidor resuelve con su defensa o su resistencia.
function P.golpes_vencidos(dispatcher, state, id, j)
  if not j.pendientes then return end
  for n, p in pairs(j.pendientes) do
    if p.hasta < state.tick then
      j.pendientes[n] = nil
      P.aplicar_danio(dispatcher, state, p.atacante, id, j, p.ejecuta and p.danio or P.tras_defensa(j, p.danio, p.fisico, p.ignora),
                    p.habilidad, true)
      if j.ko > 0 then return end
    end
  end
end

-- Cura informada por el cliente (habilidades, pociones, robo de vida, regeneración): hasta lo permitido.
function P.cura_informada(state, yo, datos)
  local c = math.floor(tonumber(datos.c) or 0)
  if c <= 0 or yo.ko > 0 then return end
  local vm = P.vm_de(yo)
  c = math.min(c, vm - math.floor(yo.vida))
  local usa = math.min(c, yo.cura_permitida or 0)
  yo.cura_permitida = (yo.cura_permitida or 0) - usa
  local libre = math.min(c - usa, yo.cura_libre or 0)
  yo.cura_libre = (yo.cura_libre or 0) - libre
  yo.vida = math.min(vm, yo.vida + usa + libre)
end

-- Aguante: los controles de otros jugadores (los que quitan el mando) no se encadenan sin fin. Desde el primero corre una racha de RACHA_MAX
-- segundos como mucho; cuando termina, el jugador queda firme FIRME segundos y ninguno le entra. Los mismos números que estados.gd del juego,
-- que además cuenta los de los monstruos. Devuelve cuántos de esos `s` segundos le entran (0 = nada).
P.CONTROL_TOTAL = { aturdido = true, congelado = true, paralizado = true, petrificado = true, derribado = true, elevado = true, aterrorizado = true,
  raton = true }
P.RACHA_MAX, P.RACHA_GRACIA, P.FIRME = 2, 0.25, 3
function P.aguantar(otro, tick, s)
  if otro.racha and tick > otro.racha_fin + P.RACHA_GRACIA * TICKS then
    otro.racha, otro.firme = nil, otro.racha_fin + P.FIRME * TICKS
  end
  if tick < (otro.firme or 0) then return 0 end
  if not otro.racha then otro.racha, otro.racha_fin = tick, tick end
  s = math.min(s, (otro.racha - tick) / TICKS + P.RACHA_MAX)
  if s < 0.08 then return 0 end
  otro.racha_fin = math.max(otro.racha_fin, tick + s * TICKS)
  return s
end

-- Estado a otro jugador (aturdido, congelado, veneno...): del otro bando, cerca y a un ritmo razonable. Se le pasa
-- a él (lo aplica con sus inmunidades y cartas) y a los demás (para que lo vean); el daño de quemado, veneno y
-- maldito llega aparte, como golpes. Con b (de un golpe básico de magia: congelado, paralizado, aturdido, petrificado, enredado) dura como mucho lo de
-- la tabla y al objetivo no le entra otro, venga de quien venga, hasta que pasan GOLPE.inmune_s segundos: no se pueden encadenar.
function P.estado_pvp(dispatcher, state, id_yo, yo, datos)
  local otro = state.jugadores[datos.objetivo]
  local tipo = datos.tipo
  if type(tipo) ~= "string" or not P.ESTADOS_PVP[tipo] or not otro or otro.ko > 0 or otro.bando == yo.bando
      or not otro.x or not yo.x or (state.bg and (state.bg.fin or state.tick < state.bg.prep_hasta)) then
    return
  end
  if distancia2(yo, otro) > 22 * 22 or (yo.cupo_estados or 0) < 1 then return end
  if tipo == "sin_maldicion" and not P.ARBOL_DE[tostring(yo.progreso.raza) .. "/" .. tostring(yo.progreso.clase)] then return end
  local s = math.max(0, math.min(tonumber(datos.s) or 0, 10))
  if datos.b then
    local tope
    for _, e in pairs(P.GOLPE_DE[P.arbol(yo.progreso)] or {}) do
      if e.estado == tipo then tope = math.max(tope or 0, e.s or 0) end
    end
    if not tope or not (yo.progreso.equipo or {}).arma or (otro.sin_golpe or 0) > state.tick then return end
    s = math.min(s, tope)
  end
  yo.cupo_estados = yo.cupo_estados - 1
  if s > 0 and math.random() < P.prob_resistir(otro.progreso, tipo) then      -- lo resistió: se les avisa a los dos y no le entra
    dispatcher.broadcast_message(P.OP_ESTADO_PVP, nk.json_encode({ atacante = id_yo, objetivo = datos.objetivo, tipo = tipo, r = true,
      b = datos.b and true or nil }), { yo.presencia, otro.presencia })
    return
  end
  if s > 0 and P.CONTROL_TOTAL[tipo] then
    s = P.aguantar(otro, state.tick, s)
    if s <= 0 then                                 -- está firme: se les avisa a los dos
      dispatcher.broadcast_message(P.OP_ESTADO_PVP, nk.json_encode({ atacante = id_yo, objetivo = datos.objetivo, tipo = tipo, r = true, f = true,
        b = datos.b and true or nil }), { yo.presencia, otro.presencia })
      return
    end
  end
  if datos.b then otro.sin_golpe = state.tick + math.floor((s + P.GOLPE.inmune_s) * TICKS) end
  local v = math.max(0, math.min(tonumber(datos.v) or 0, 100))
  if P.ESTADOS_DANIO[tipo] then v = 0 end
  if s <= 0 then return end
  -- de dónde empuja, hacia dónde tira o dónde le clavaron la sombra, si no es desde el que lo pone: cerca del que lo recibe
  local cx, cz = tonumber(datos.cx), tonumber(datos.cz)
  if not cx or not cz or distancia2({ x = cx, z = cz }, otro) > 14 * 14 then cx, cz = nil, nil end
  local otros = {}
  for id, j in pairs(state.jugadores) do
    if id ~= id_yo then table.insert(otros, j.presencia) end
  end
  dispatcher.broadcast_message(P.OP_ESTADO_PVP, nk.json_encode({ atacante = id_yo, objetivo = datos.objetivo,
    tipo = tipo, s = s, v = v, x = yo.x, z = yo.z, cx = cx, cz = cz, b = datos.b and true or nil }), otros)
end


-- Lo más que puede hacer un golpe de esta habilidad (con sus mejoras, el crítico y las cartas, con margen).
function P.tope_habilidad(yo, id, mec)
  local pr = yo.progreso
  local base
  if mec.invoca then
    base = P.ataque_max(yo) * (mec.invoca.pct or 40) / 100
  else
    local p = math.max(mec.pct or 0, mec.contra or 0, mec.final or 0, mec.tope_pct or 0)
    if mec.ejecuta then p = p * 2 end
    base = poder_de(pr) * p / 100 * (mec.pvp or 100) / 100     -- pvp: la parte de ese daño que le hace a otro jugador
  end
  return base * mejora_rango(pr, id) * P.mult_tope(pr)
end

-- Paladín: lo que paga con su vida (Gran cruz al lanzarla, Sacrificio con cada golpe). Nunca lo deja KO.
function P.paga_vida(yo, pct)
  yo.vida = math.max(math.min(yo.vida, 1), yo.vida - pct / 100 * P.vm_de(yo))
end

-- Sacrificio (Paladín): mientras dura, cada golpe normal suma este % de su vida máxima. Devuelve cuánto daño suma como mucho (0 = no lo tiene).
function P.sacrificio(state, yo)
  local l = yo.lanzamientos and yo.lanzamientos["mastin_tibetano__sacrificio"]
  if not l or not l.mec.mejora or l.hasta - 2 * TICKS < state.tick then return 0 end      -- la ventana trae 3 s de margen; aquí basta 1
  P.paga_vida(yo, l.mec.cuesta_golpe or 0)
  return (l.mec.mejora.sacrificio or 0) / 100 * mejora_rango(yo.progreso, "mastin_tibetano__sacrificio") * P.vm_de(yo)
end

-- ------------------------------------------------------------------ el Chamán del Mastín tibetano (juego3d/habilidades/chaman.gd)

-- «v» de un animal: qué salió al juntarse con el tótem. Los mismos números que MEZCLAS de chaman.gd (gigante: el mismo elemento dos veces).
P.MEZCLAS = { "gigante", "corriente", "barro", "vapor", "lava", "estallido", "iman" }

local function mezcla_de(arbol, a, b)
  if a == b then return 1 end
  for i, nombre in ipairs(P.MEZCLAS) do
    local de = (P.MEZCLAS_DE[arbol][nombre] or {}).de
    if de and ((de[1] == a and de[2] == b) or (de[1] == b and de[2] == a)) then return i end
  end
  return 0
end

-- Revisa un lanzamiento suyo y lleva la cuenta de su tótem y de sus tres caras. Devuelve la «v» que ven los demás, o nil si no puede.
--   Un tótem: 1 lo planta, 2 le cambia el elemento al que ya está, 3 lo llama de vuelta (gratis, y solo si es el que tiene plantado).
--   Un animal: la mezcla, si tiene plantado un tótem de ese elemento; si no, 0.
-- Cada mezcla enciende una cara, y también juntar dos maldiciones distintas en el mismo enemigo. Aquí no se sabe a quién le cayó cada una (contra monstruos lo
-- lleva el juego de cada uno), así que cuentan todas las que siguen puestas: nunca son menos que las de verdad. La definitiva pide las tres, y después duermen.
function P.chaman(state, yo, id, mec, v)
  local arbol, tick = P.arbol(yo.progreso), state.tick
  local c = yo.chaman or { caras = 3, puestas = {} }             -- recién conectado: la primera definitiva no se le discute
  yo.chaman = c
  if c.totem and c.totem.hasta < tick then c.totem = nil end
  local mas = 0
  if mec.hace == "totem" then
    if v == 3 then
      if not c.totem or c.totem.id ~= id then return nil end
      c.totem = nil
      return 3
    end
    v = c.totem and v == 2 and 2 or 1
    c.totem = { id = id, elem = mec.elem, hasta = tick + math.floor((mec.duracion + 3) * TICKS) }
  elseif mec.caras then
    if c.caras < mec.caras then return nil end
    c.caras, c.duermen, v = 0, tick + math.floor((P.REGLAS_DE[arbol].duermen or 0) * TICKS * 0.8), 0
  elseif mec.elem then
    if v < 1 or not c.totem or mezcla_de(arbol, c.totem.elem, mec.elem) ~= v then v = 0 end
    if v >= 2 then mas = 1 end
  else                                                           -- una maldición
    v = 0
    for otra, hasta in pairs(c.puestas) do
      if otra ~= id and hasta > tick then mas = mas + 1 end
    end
    if not mec.max_objetivos then mas = math.min(mas, 1) end     -- el hilo llega a varios a la vez: una cara por cada uno que ya tenía otra
    c.puestas[id] = tick + math.floor((mec.estado.s * mejora_rango(yo.progreso, id) + 2) * TICKS)
  end
  if mas > 0 and (c.duermen or 0) <= tick then c.caras = math.min(3, c.caras + mas) end
  return v
end

-- Lo que puede curarse él con lo que acaba de lanzar, y su «sin KO» (Gran espíritu).
function P.chaman_lo_suyo(state, id_yo, yo, id, mec, v)
  local m, vm = mejora_rango(yo.progreso, id), P.vm_de(yo)
  local ap = (mec.apoyos or {})[v == 3 and 2 or 1]
  if not ap then return end
  if ap.cura then
    local cura = ap.cura / 100 * vm * m * ((mec.hace == "totem" and v ~= 3) and mec.duracion or 1)
    P.dar_cura(yo, cura * 1.3)
    if mec.hace ~= "totem" then P.curacion_dada(state, id_yo, yo, cura) end      -- la del tótem se la lleva cada vez el que esté peor: no se sabe si es él
  end
  if (ap.mejora or {}).sin_ko then yo.sin_ko_hasta = state.tick + math.floor((1.1 + ap.duracion) * TICKS) end
end

-- Sus apoyos a un aliado: cada habilidad trae los suyos (mec.apoyos; datos.v dice cuál) y el tótem los sigue dando mientras está plantado.
function P.apoyo_chaman(dispatcher, state, id_yo, yo, datos, l, otro)
  local k = math.floor(tonumber(datos.v) or 0)
  local ap = (l.mec.apoyos or {})[k + 1]
  if not ap then return end
  l.apoyos = (l.apoyos or 0) + 1
  if l.apoyos > (l.mec.hace == "totem" and 160 or 16) then return end
  local m, vm = mejora_rango(yo.progreso, datos.id), P.vm_de(otro)
  if otro.ko > 0 then
    if not l.mec.revive then return end
    otro.ko = 0
    otro.vida = math.floor(vm * l.mec.revive / 100)
    dispatcher.broadcast_message(OP_REVIVIR, nk.json_encode({ objetivo = datos.objetivo }))
  end
  if ap.cura then
    local cura = ap.cura / 100 * vm * m
    P.dar_cura(otro, cura * 1.5)
    P.curacion_dada(state, id_yo, yo, cura)
  end
  if (ap.mejora or {}).sin_ko then otro.sin_ko_hasta = state.tick + math.floor(ap.duracion * TICKS) end
  dispatcher.broadcast_message(P.OP_APOYO_ENTRANTE, nk.json_encode({ id = datos.id, de = id_yo, m = m, v = k }), { otro.presencia })
end

-- Vuelta del otro lado: iba a quedar KO por el golpe de otro jugador. Queda con 1 de vida y sin poder caer mientras se levanta (su juego hace el resto).
function P.vuelta(state, j)
  local id = tostring(P.arbol(j.progreso)) .. "__vuelta_del_otro_lado"
  local h = (HABILIDADES[P.arbol(j.progreso)] or {})[id]
  if not h or not P.tiene_pasiva(j, "vuelta_del_otro_lado") then return false end
  j.cd = j.cd or {}
  if (j.cd[id] or 0) > state.tick then return false end
  j.cd[id] = state.tick + h.mec.espera * TICKS
  j.vuelta_ya = state.tick + 3 * TICKS
  j.sin_ko_hasta = math.max(j.sin_ko_hasta or 0, state.tick + math.floor((h.mec.duracion + 1) * TICKS))
  return "vuelta"
end

-- Sus dos pasivas que se ven, Vuelta del otro lado y Paso de espíritu: las dispara su juego. La primera, si la decidió P.vuelta, llega como respuesta a ese aviso.
function P.pasiva_vista(dispatcher, state, id_yo, yo, datos, h)
  if h.mec.forma ~= "chaman" then return end
  local id = datos.id
  yo.cd = yo.cd or {}
  if (yo.cd[id] or 0) > state.tick then
    if h.mec.hace ~= "vuelta" or (yo.vuelta_ya or 0) < state.tick then return end
  else
    yo.cd[id] = state.tick + math.floor(h.mec.espera * TICKS * 0.9)
  end
  yo.vuelta_ya = nil
  if h.mec.cura then P.dar_cura(yo, h.mec.cura / 100 * P.vm_de(yo) * mejora_rango(yo.progreso, id) * 1.2) end
  if h.mec.tope_golpes then
    local golpes, ventana = limites(h.mec)
    yo.lanzamientos = yo.lanzamientos or {}
    yo.lanzamientos[id] = { hasta = state.tick + ventana, golpes = golpes, mec = h.mec }
  end
  P.vista(dispatcher, state, id_yo, datos, {})
end

-- Los demás ven la habilidad: dónde estaba, hacia dónde miraba y a qué lugar iba.
function P.vista(dispatcher, state, id_yo, datos, vista)
  vista.lanzador, vista.id = id_yo, datos.id
  for _, k in ipairs({ "x", "z", "dx", "dz", "px", "pz" }) do
    vista[k] = tonumber(datos[k]) or 0
  end
  local otros = {}
  for id, j in pairs(state.jugadores) do
    if id ~= id_yo then table.insert(otros, j.presencia) end
  end
  if #otros > 0 then
    dispatcher.broadcast_message(OP_HABILIDAD_VISTA, nk.json_encode(vista), otros)
  end
end

-- Lanzamiento: valida y avisa a los demás para que vean el efecto. Lo propio (curas, escudos, mejoras) lo hace el
-- cliente igual que contra monstruos; acá solo se le permite la cura que informe y se lleva el "sin KO".
local function lanzar_habilidad(dispatcher, state, id_yo, yo, datos)
  local lista = HABILIDADES[P.arbol(yo.progreso)]
  local h = lista and lista[datos.id]
  if not h or not h.mec or not yo.progreso.rangos[datos.id] then
    return
  end
  if h.tipo == "pasiva" then return P.pasiva_vista(dispatcher, state, id_yo, yo, datos, h) end
  if h.tipo ~= "activa" then return end
  local equipada = false
  for _, a in ipairs(yo.progreso.activas) do
    if a == datos.id then equipada = true end
  end
  if not equipada then
    return
  end
  yo.cd = yo.cd or {}
  local v = h.mec.forma == "chaman" and math.floor(tonumber(datos.v) or 0) or nil
  if (yo.cd[datos.id] or 0) > state.tick and not (v == 3 and h.mec.hace == "totem") then      -- el tótem que vuelve no espera ni gasta
    return
  end
  if v then
    v = P.chaman(state, yo, datos.id, h.mec, v)
    if not v then return end
  end
  local carga = P.tiempo_casteo(yo.progreso, h.mec.casteo)
  if datos.c ~= nil then
    -- empezó a cargarla (c > 0) o se le cortó (c = 0): se anota y los demás lo ven cargar; no gasta el enfriamiento
    if carga <= 0 then return end
    local c = tonumber(datos.c) or 0
    yo.carga = c > 0 and { id = datos.id, desde = state.tick } or nil
    local otros = {}
    for id, j in pairs(state.jugadores) do
      if id ~= id_yo then table.insert(otros, j.presencia) end
    end
    if #otros > 0 then
      dispatcher.broadcast_message(OP_HABILIDAD_VISTA, nk.json_encode({ lanzador = id_yo, id = datos.id,
        c = c > 0 and math.min(c, carga * 1.5) or 0 }), otros)
    end
    return
  end
  if carga > 0 then
    -- con carga: tuvo que cargarla al menos la mitad de lo que pide su Destreza (margen por la latencia)
    local k = yo.carga
    yo.carga = nil
    if not k or k.id ~= datos.id or state.tick - k.desde < math.floor(carga * TICKS * 0.5) then
      return
    end
  end
  -- margen por la latencia y por lo que acorta los enfriamientos (Sangre fría, Siete oficios, Disciplina)
  if v ~= 3 then yo.cd[datos.id] = state.tick + math.floor(h.enfriamiento * TICKS * 0.5) end
  local mec = h.mec
  local golpes, ventana = limites(mec)
  if v == 3 then ventana = 8 * TICKS end       -- lo que tarda en volver y lo que dura el camino de fuego
  yo.lanzamientos = yo.lanzamientos or {}
  yo.lanzamientos[datos.id] = { hasta = state.tick + ventana, golpes = golpes, mec = mec }
  local m = mejora_rango(yo.progreso, datos.id)
  local vm = P.vm_de(yo)
  local du = P.duracion_extra(yo, datos.id)
  if mec.cura then P.dar_cura(yo, mec.cura / 100 * vm * m * 1.5) end
  if mec.cura_s then P.dar_cura(yo, mec.cura_s / 100 * vm * m * ((mec.duracion or 1) + du) * 1.2) end   -- %/s
  P.curacion_dada(state, id_yo, yo, P.cura_de(mec, vm, m * P.mult_cura(yo), du))
  if mec.cuesta_vida then P.paga_vida(yo, mec.cuesta_vida) end
  if mec.canta then                            -- Canto de la montaña: en cada estrofa le puede tocar la bendición que más cura
    local mas = 0
    for _, b in ipairs(mec.canta.bendice) do mas = math.max(mas, b.cura or 0) end
    P.dar_cura(yo, mas / 100 * vm * m * 1.5 * golpes / 8)
  end
  if (mec.forma == "propio" or mec.forma == "circulo") and mec.mejora and mec.mejora.sin_ko then
    yo.sin_ko_hasta = state.tick + (mec.duracion or 1) * TICKS
  end
  if v then P.chaman_lo_suyo(state, id_yo, yo, datos.id, mec, v) end
  P.vista(dispatcher, state, id_yo, datos, { du = du > 0 and du or nil, v = v and v > 0 and v or nil })
end

-- ¿`otro` está delante de `yo` según hacia dónde mira su personaje (yo.a, el ángulo del modelo)? El cliente solo
-- pega en un cono frontal de 120°; acá se acepta la mitad de adelante (margen por la latencia). Pegados, siempre.
local function delante(yo, otro)
  local dx, dz = otro.x - yo.x, otro.z - yo.z
  local d = math.sqrt(dx * dx + dz * dz)
  if d < 0.6 then return true end
  local a = yo.a or 0
  return (dx * math.sin(a) + dz * math.cos(a)) / d >= 0.0
end

-- Golpe de habilidad a otro jugador: dentro de la ventana del lanzamiento, del otro bando y al alcance.
local function golpe_habilidad(dispatcher, state, id_yo, yo, datos)
  local l = yo.lanzamientos and yo.lanzamientos[datos.id]
  local otro = state.jugadores[datos.objetivo]
  if not l or l.hasta < state.tick or l.golpes <= 0 or not otro or otro.ko > 0 or otro.bando == yo.bando
      or not otro.x or not yo.x then
    return
  end
  local a = alcance_de(l.mec)
  if distancia2(yo, otro) > a * a then
    return
  end
  if (l.mec.forma == "objetivo" or l.mec.forma == "cono") and not l.mec.sigue and not delante(yo, otro) then
    return                                     -- nada de daño hacia atrás
  end
  l.golpes = l.golpes - 1
  -- crítico: ignora parte de su resistencia (stat Suerte); Cae la cumbre, toda
  local ignora = math.max(datos.cr and P.critico_ignora(yo.progreso) or 0, (l.mec.ignora or 0) / 100)
  if ignora <= 0 then ignora = nil end
  P.golpe_pvp(dispatcher, state, id_yo, yo, datos.objetivo, otro, datos.danio, P.tope_habilidad(yo, datos.id, l.mec),
            { habilidad = datos.id, robo = l.mec.robo, ignora = ignora, cr = datos.cr and true or nil })
end

-- Ataque básico a otro jugador: al alcance de su arma, delante y al ritmo de su agilidad (dos armas: 2 golpes).
function P.ataque_basico(dispatcher, state, id_yo, yo, datos)
  local otro = state.jugadores[datos.objetivo]
  if not otro or otro.ko > 0 or otro.bando == yo.bando or not otro.x then return end
  local rc = P.casa(yo.progreso)
  local alcance = ALCANCE_RAZA[rc] or ALCANCE
  local ma = yo.ma or ""
  if rc == "beagle" then alcance = P.ALCANCE_BEAGLE[ma] or alcance end
  if rc == "pastor_aleman" then                  -- Alcance: la lanza llega 1 bloque más (sube con el rango)
    alcance = alcance + P.mejora_pasiva(yo, "alcance")
  end
  if distancia2(yo, otro) > alcance * alcance or not delante(yo, otro) then return end
  if yo.enfriamiento <= 0 then
    yo.enfriamiento = enfriamiento_golpe(yo.progreso)
    if rc == "beagle" and P.CADENCIA_BEAGLE[ma] then
      yo.enfriamiento = math.max(1, math.floor(yo.enfriamiento * P.CADENCIA_BEAGLE[ma]))
    end
    yo.segundo_golpe = (DOS_ARMAS[rc] or (rc == "beagle" and ma == "pistolas")) and 1 or 0
  else
    yo.segundo_golpe = 0                       -- dos armas: el 2.º golpe entra dentro del mismo enfriamiento
  end
  local tope = P.ataque_max(yo) * P.mult_tope(yo.progreso) + P.sacrificio(state, yo)
  if rc == "beagle" then tope = tope * (P.MULT_BEAGLE[ma] or 1) end
  local ejecuta = nil
  -- Pacto de sombra (Ninja): con el otro bajo 10% de vida, el golpe lo ejecuta
  local pacto = yo.lanzamientos and yo.lanzamientos["husky_siberiano__pacto_sombra"]
  if datos.ejecuta and pacto and pacto.hasta >= state.tick and otro.vida <= 0.12 * P.vm_de(otro) then
    tope = math.max(tope, otro.vida + 1)
    ejecuta = true
  end
  -- Samurái: el corte limpio (4.º golpe de la serie, lo cuenta el cliente) ignora 30% de la reducción; un crítico
  -- ignora la parte que da su stat Suerte (se queda la mayor)
  local ignora = (rc == "gato_rubio" and datos.corte) and 0.3 or nil
  if datos.cr then
    local ci = P.critico_ignora(yo.progreso)
    if ci > 0 and ci > (ignora or 0) then ignora = ci end
  end
  P.golpe_pvp(dispatcher, state, id_yo, yo, datos.objetivo, otro, datos.danio, tope,
            { fisico = true, ignora = ignora, ejecuta = ejecuta, cr = datos.cr and true or nil, corte = datos.corte and rc == "gato_rubio" or nil })
end

-- Daño que sigue al golpe (quemado, veneno, maldición, estallido de marcas, espinas, 2.º objetivo...): cerca, a un
-- ritmo razonable y con un tope por golpe.
function P.golpe_efecto(dispatcher, state, id_yo, yo, datos)
  local otro = state.jugadores[datos.objetivo]
  if not otro or otro.ko > 0 or otro.bando == yo.bando or not otro.x or not yo.x
      or distancia2(yo, otro) > 25 * 25 or (yo.cupo_efectos or 0) < 1 then
    return
  end
  yo.cupo_efectos = yo.cupo_efectos - 1
  local tope = math.max(P.ataque_max(yo), poder_de(yo.progreso)) * 3 + 0.1 * P.vm_de(otro)
  P.golpe_pvp(dispatcher, state, id_yo, yo, datos.objetivo, otro, datos.danio, tope, {})
end

-- Apoyo a un aliado (cura, cura en el tiempo, escudo, mejoras, sin KO, quitar estados): mismo bando y al alcance.
-- Revivir lo hace el servidor; lo demás se le pasa al aliado (OP_APOYO_ENTRANTE) y lo aplica su cliente.
local function apoyo_habilidad(dispatcher, state, id_yo, yo, datos)
  local l = yo.lanzamientos and yo.lanzamientos[datos.id]
  local otro = state.jugadores[datos.objetivo]
  if not l or l.hasta < state.tick or not otro or otro.bando ~= yo.bando or not otro.x or not yo.x then
    return
  end
  local a = alcance_de(l.mec)
  if distancia2(yo, otro) > a * a then
    return
  end
  if l.mec.forma == "chaman" then return P.apoyo_chaman(dispatcher, state, id_yo, yo, datos, l, otro) end
  local m = mejora_rango(yo.progreso, datos.id)
  if l.mec.max_aliados or l.mec.canta or l.mec.herido then     -- Cordada: a cuántos amarra; Canto de la montaña: una bendición por aliado y estrofa; Luz del farol: a uno
    l.apoyos = (l.apoyos or 0) + 1
    if l.apoyos > (l.mec.herido and 1 or l.mec.max_aliados or 32) then return end
  end
  if l.mec.canta and otro.ko == 0 then
    local v = math.max(0, math.min(math.floor(tonumber(datos.v) or 0), #l.mec.canta.bendice - 1))
    local b = l.mec.canta.bendice[v + 1]
    if b.cura then
      local cura = b.cura / 100 * P.vm_de(otro) * m
      P.dar_cura(otro, cura * 1.5)
      P.curacion_dada(state, id_yo, yo, cura)
    end
    dispatcher.broadcast_message(P.OP_APOYO_ENTRANTE, nk.json_encode({ id = datos.id, de = id_yo, m = m, v = v }), { otro.presencia })
    return                                     -- la ventana sigue abierta: faltan las otras estrofas
  end
  if l.mec.revive and otro.ko > 0 then
    otro.ko = 0
    otro.vida = math.floor(P.vm_de(otro) * l.mec.revive / 100)
    dispatcher.broadcast_message(OP_REVIVIR, nk.json_encode({ objetivo = datos.objetivo }))
  elseif otro.ko == 0 then
    local vm = P.vm_de(otro)
    local du = P.duracion_extra(yo, datos.id)
    if l.mec.cura then P.dar_cura(otro, l.mec.cura / 100 * vm * m * 1.5) end
    if l.mec.cura_s then P.dar_cura(otro, l.mec.cura_s / 100 * vm * m * ((l.mec.duracion or 1) + du) * 1.2) end
    local cu = P.mult_cura(yo)
    P.curacion_dada(state, id_yo, yo, P.cura_de(l.mec, vm, m * cu, du))
    if l.mec.mejora and l.mec.mejora.sin_ko then
      otro.sin_ko_hasta = state.tick + (l.mec.duracion or 1) * TICKS
    end
    if l.mec.cubre then                       -- Cubrir aliado (Guardián) y Cordada (Paladín): se lleva su parte de cada golpe
      if l.mec.max_aliados then l.bolsa = l.bolsa or { queda = P.vm_de(yo) } end
      otro.cubierto = { por = id_yo, hasta = state.tick + (l.mec.duracion or 1) * TICKS, pct = l.mec.cubre, bolsa = l.bolsa,
                        lejos = math.max(2 * P.CERCA, (l.mec.radio or 0) + P.CERCA) + 1 }
    end
    local co = (l.mec.cura or l.mec.cura_s) and P.tiene_pasiva(yo, "corriente") and P.mejora_pasiva(yo, "corriente")
               or nil
    dispatcher.broadcast_message(P.OP_APOYO_ENTRANTE, nk.json_encode({ id = datos.id, de = id_yo, m = m,
      du = du > 0 and du or nil, co = co, cu = cu > 1 and cu or nil }), { otro.presencia })
  end
  l.hasta = math.min(l.hasta, state.tick + TICKS)            -- un apoyo por lanzamiento y aliado cercano
end


-- ------------------------------------------------------------------ Battleground

local function otro_bando(b)
  return b == "gatos" and "perros" or "gatos"
end

local function d2(x1, z1, x2, z2)
  local dx, dz = x1 - x2, z1 - z2
  return dx * dx + dz * dz
end

local function bg_aviso(dispatcher, texto)
  dispatcher.broadcast_message(OP_BG_AVISO, nk.json_encode({ texto = texto }))
end

local NOMBRE_BANDO = { gatos = "los gatos", perros = "los perros" }

-- Termina la partida: monedas de batalla a los que están, se guarda y se avisa a todos.
local function bg_fin(dispatcher, state, ganador)
  local bg = state.bg
  if bg.fin then return end
  bg.fin = { ganador = ganador, tick = state.tick }
  local rec = BG.recompensa or { gana = 10, empate = 6, pierde = 4 }
  local monedas, ganadas, g = {}, {}, {}
  for id, j in pairs(state.jugadores) do
    local n = (ganador == nil and rec.empate) or (j.bando == ganador and rec.gana) or rec.pierde
    j.monedas_bg = (j.monedas_bg or 0) + n
    monedas[id], ganadas[id] = j.monedas_bg, n
    table.insert(g, { user_id = id, value = valor_guardable(j) })
  end
  guardar_personajes(g)
  dispatcher.broadcast_message(OP_BG_FIN, nk.json_encode({ ganador = ganador or "", puntos = bg.puntos,
    monedas = monedas, ganadas = ganadas }))
end

local function bg_sumar(dispatcher, state, bando, n)
  local bg = state.bg
  bg.puntos[bando] = bg.puntos[bando] + n
  local meta = BG.modos[bg.modo].meta or BG.modos[bg.modo].capturas
  if meta and bg.puntos[bando] >= meta then
    bg_fin(dispatcher, state, bando)
  end
end

-- La bandera que llevaba (si llevaba) cae al suelo donde está.
local function bg_soltar(dispatcher, state, id, j)
  for bando, f in pairs(state.bg.banderas or {}) do
    if f.estado == "llevada" and f.portador == id then
      f.estado, f.portador, f.x, f.z, f.desde = "suelo", nil, j.x, j.z, state.tick
      bg_aviso(dispatcher, j.nombre .. " soltó la bandera de " .. NOMBRE_BANDO[bando])
    end
  end
end

bg_ko = function(dispatcher, state, yo, id_otro, otro)
  local bg = state.bg
  if bg.modo == "muerte" then
    bg_sumar(dispatcher, state, yo.bando, 1)
  elseif bg.modo == "bandera" then
    bg_soltar(dispatcher, state, id_otro, otro)
  end
end

local function bg_nuevo(params)
  local modo = params.bg
  local m = BG.modos[modo]
  local bg = { modo = modo, lista = {}, puntos = { gatos = 0, perros = 0 }, vacio = {} }
  for _, b in ipairs({ "gatos", "perros" }) do
    for _, id in ipairs(params[b] or {}) do bg.lista[id] = b end
  end
  if modo == "bandera" then
    bg.banderas = {}
    for b, p in pairs(m.banderas) do bg.banderas[b] = { estado = "base", x = p.x, z = p.z } end
  elseif modo == "puntos" then
    bg.altares = {}
    for i, p in ipairs(m.puntos) do bg.altares[i] = { id = p.id, x = p.x, z = p.z, prog = 0 } end
  elseif modo == "cristal" then
    bg.cristales = { gatos = m.vida, perros = m.vida }
  end
  return bg
end

-- Reglas del modo, cada tick (después de la preparación).
local function bg_paso(dispatcher, state, tick)
  local bg = state.bg
  local m = BG.modos[bg.modo]
  if bg.modo == "bandera" then
    local r2 = m.radio * m.radio
    for id, j in pairs(state.jugadores) do
      if j.ko == 0 and j.x then
        local suya, ajena = bg.banderas[j.bando], bg.banderas[otro_bando(j.bando)]
        if ajena.estado ~= "llevada" and d2(j.x, j.z, ajena.x, ajena.z) <= r2 then
          ajena.estado, ajena.portador = "llevada", id
          bg_aviso(dispatcher, j.nombre .. " tomó la bandera de " .. NOMBRE_BANDO[otro_bando(j.bando)])
        end
        if suya.estado == "suelo" and d2(j.x, j.z, suya.x, suya.z) <= r2 then
          local b = m.banderas[j.bando]
          suya.estado, suya.x, suya.z = "base", b.x, b.z
          bg_aviso(dispatcher, j.nombre .. " devolvió su bandera")
        end
        local casa = m.banderas[j.bando]
        if ajena.portador == id and suya.estado == "base" and d2(j.x, j.z, casa.x, casa.z) <= r2 then
          local b = m.banderas[otro_bando(j.bando)]
          ajena.estado, ajena.portador, ajena.x, ajena.z = "base", nil, b.x, b.z
          bg_aviso(dispatcher, "¡" .. j.nombre .. " capturó la bandera!")
          bg_sumar(dispatcher, state, j.bando, 1)
        end
      end
    end
    for b, f in pairs(bg.banderas) do
      if f.estado == "llevada" then
        local j = state.jugadores[f.portador]
        if not j then
          f.estado, f.portador, f.desde = "suelo", nil, tick
        else
          f.x, f.z = j.x, j.z
        end
      elseif f.estado == "suelo" and tick - (f.desde or tick) >= (m.vuelve_sola or 30) * TICKS then
        local p = m.banderas[b]
        f.estado, f.x, f.z = "base", p.x, p.z
        bg_aviso(dispatcher, "La bandera de " .. NOMBRE_BANDO[b] .. " volvió a su base")
      end
    end
  elseif bg.modo == "puntos" then
    local r2 = m.radio * m.radio
    local paso = 1 / ((m.captura or 5) * TICKS)
    for i, a in ipairs(bg.altares) do
      local g, p = 0, 0
      for _, j in pairs(state.jugadores) do
        if j.ko == 0 and j.x and d2(j.x, j.z, a.x, a.z) <= r2 then
          if j.bando == "gatos" then g = g + 1 else p = p + 1 end
        end
      end
      if g > 0 and p == 0 then a.prog = math.min(1, a.prog + paso)
      elseif p > 0 and g == 0 then a.prog = math.max(-1, a.prog - paso) end
      local antes = a.dueno
      if a.prog >= 1 then a.dueno = "gatos"
      elseif a.prog <= -1 then a.dueno = "perros"
      elseif (a.dueno == "gatos" and a.prog <= 0) or (a.dueno == "perros" and a.prog >= 0) then a.dueno = nil end
      if a.dueno ~= antes then
        local nombre = m.puntos[i].nombre
        bg_aviso(dispatcher, a.dueno and (NOMBRE_BANDO[a.dueno]:gsub("^%l", string.upper) .. " tomaron el " .. nombre)
          or (nombre .. " quedó libre"))
      end
    end
    if tick % ((m.cada or 2) * TICKS) == 0 then
      for _, a in ipairs(bg.altares) do
        if a.dueno and not bg.fin then bg_sumar(dispatcher, state, a.dueno, 1) end
      end
    end
  end
end

-- Ataque básico al cristal del otro bando (mismo ritmo y daño que el ataque a jugadores).
local function bg_cristal(dispatcher, state, yo, datos)
  local bg = state.bg
  if bg.modo ~= "cristal" or bg.fin or state.tick < bg.prep_hasta or yo.ko > 0 or not yo.x then return end
  local bando = datos.bando
  if bando == yo.bando or not bg.cristales[bando] or yo.enfriamiento > 0 then return end
  local c = BG.modos.cristal.cristales[bando]
  local alcance = math.max(BG.modos.cristal.alcance or 3.5, (ALCANCE_RAZA[P.casa(yo.progreso)] or 0))
  if d2(yo.x, yo.z, c.x, c.z) > alcance * alcance then return end
  yo.enfriamiento = enfriamiento_golpe(yo.progreso)
  bg.cristales[bando] = math.max(0, bg.cristales[bando] - math.random(P.DANIO_MIN, P.DANIO_MAX))
  if bg.cristales[bando] <= 0 then
    bg_aviso(dispatcher, "¡Se rompió el cristal de " .. NOMBRE_BANDO[bando] .. "!")
    bg_fin(dispatcher, state, yo.bando)
  end
end

local function bg_enviar_estado(dispatcher, state, tick)
  local bg = state.bg
  local m = BG.modos[bg.modo]
  local fin_juego = bg.prep_hasta + (BG.duracion or 600) * TICKS
  local e = { modo = bg.modo, puntos = bg.puntos, prep = math.max(0, math.ceil((bg.prep_hasta - tick) / TICKS)),
              queda = math.max(0, math.ceil((fin_juego - math.max(tick, bg.prep_hasta)) / TICKS)),
              fin = bg.fin and true or false }
  if bg.banderas then
    e.banderas = {}
    for b, f in pairs(bg.banderas) do
      e.banderas[b] = { estado = f.estado, x = f.x, z = f.z, portador = f.portador or "" }
    end
  end
  if bg.altares then
    e.altares = {}
    for i, a in ipairs(bg.altares) do e.altares[i] = { id = a.id, dueno = a.dueno or "", prog = a.prog } end
  end
  if bg.cristales then
    e.cristales = bg.cristales
    e.vida_cristal = m.vida
  end
  dispatcher.broadcast_message(OP_BG_ESTADO, nk.json_encode(e))
end

-- Un tick del Battleground: tiempo, equipos vacíos, reglas, estado. Devuelve false cuando hay que cerrar la partida.
local function bg_tick(dispatcher, state, tick)
  local bg = state.bg
  if bg.fin then
    return tick < bg.fin.tick + 15 * TICKS
  end
  if tick >= bg.prep_hasta then
    -- un equipo sin nadie por 20 s: gana el otro (si no queda nadie, se cierra)
    local hay = { gatos = 0, perros = 0 }
    for _, j in pairs(state.jugadores) do hay[j.bando] = hay[j.bando] + 1 end
    if hay.gatos + hay.perros == 0 and tick > bg.prep_hasta + 20 * TICKS then
      return false
    end
    for _, b in ipairs({ "gatos", "perros" }) do
      if hay[b] == 0 then
        bg.vacio[b] = bg.vacio[b] or tick
        if tick - bg.vacio[b] >= 20 * TICKS then
          bg_aviso(dispatcher, "No quedan " .. b .. ": gana el otro equipo")
          bg_fin(dispatcher, state, otro_bando(b))
          return true
        end
      else
        bg.vacio[b] = nil
      end
    end
    bg_paso(dispatcher, state, tick)
    if not bg.fin and tick >= bg.prep_hasta + (BG.duracion or 600) * TICKS then
      local a, b = bg.puntos.gatos, bg.puntos.perros
      if bg.modo == "cristal" then a, b = bg.cristales.gatos, bg.cristales.perros end
      bg_fin(dispatcher, state, a > b and "gatos" or (b > a and "perros" or nil))
    end
  end
  if tick % 5 == 0 then
    bg_enviar_estado(dispatcher, state, tick)
  end
  return true
end

-- Cola del mundo: entrar (o salir con modo "").
local function cola_salir(state, id)
  for _, c in pairs(state.colas) do
    for _, b in ipairs({ "gatos", "perros" }) do
      for i = #c[b], 1, -1 do
        if c[b][i] == id then table.remove(c[b], i) end
      end
    end
  end
end

local function cola_modo(state, id)
  for modo, c in pairs(state.colas) do
    for _, b in ipairs({ "gatos", "perros" }) do
      for _, x in ipairs(c[b]) do
        if x == id then return modo end
      end
    end
  end
  return ""
end

-- Cada segundo: arma partidas con las colas que llegan al mínimo y avisa a los que esperan.
local function colas_tick(dispatcher, state)
  for modo, c in pairs(state.colas) do
    if #c.gatos >= BG_MIN and #c.perros >= BG_MIN then
      local n = math.min(#c.gatos, #c.perros, BG_MAX)
      local params = { bg = modo, gatos = {}, perros = {} }
      for _, b in ipairs({ "gatos", "perros" }) do
        for i = 1, n do table.insert(params[b], table.remove(c[b], 1)) end
      end
      local id = nk.match_create("gatos_vs_perros", params)
      local avisar = {}
      for _, b in ipairs({ "gatos", "perros" }) do
        for _, uid in ipairs(params[b]) do
          if state.jugadores[uid] then table.insert(avisar, state.jugadores[uid].presencia) end
        end
      end
      if #avisar > 0 then
        dispatcher.broadcast_message(OP_BG_LISTO, nk.json_encode({ match_id = id, modo = modo }), avisar)
      end
    end
  end
  for id, j in pairs(state.jugadores) do
    local modo = cola_modo(state, id)
    if modo ~= "" or j.avisar_cola then
      j.avisar_cola = modo ~= ""
      local c = state.colas[modo]
      dispatcher.broadcast_message(OP_BG_COLA_ESTADO, nk.json_encode({ modo = modo, gatos = c and #c.gatos or 0,
        perros = c and #c.perros or 0, min = BG_MIN }), { j.presencia })
    end
  end
end

-- Tienda (en el mundo): equipo de batalla al inventario, consumibles a la bolsa.
local function comprar(dispatcher, state, id_yo, yo, id)
  local precio = TIENDA[id]
  if not precio or (yo.monedas_bg or 0) < precio then return end
  local o = OBJETOS[id]
  local pr = yo.progreso
  if o then
    if not o.razas[P.casa(pr)] or #pr.inventario >= INVENTARIO_MAX then return end
    table.insert(pr.inventario, id)
  elseif COSAS[id] then
    pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
    if (pr.bolsa[id] or 0) >= PILA_MAX then return end
    pr.bolsa[id] = (pr.bolsa[id] or 0) + 1
  else
    return
  end
  yo.monedas_bg = yo.monedas_bg - precio
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(yo) } })
  dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = pr, motivo = "compra" }),
    { yo.presencia })
  dispatcher.broadcast_message(OP_BG_MONEDAS, nk.json_encode({ monedas = yo.monedas_bg }), { yo.presencia })
end

-- Poción de la bolsa: la cura el cliente (y la informa con OP_CURA); acá se gasta y se permite esa cura.
local function usar(state, yo, id)
  local c = USABLES[id]
  local pr = yo.progreso
  if not c or c.efecto ~= "curar" or yo.ko > 0 or type(pr.bolsa) ~= "table" or (pr.bolsa[id] or 0) <= 0 then return end
  if (yo.pocion_lista or 0) > state.tick then return end
  yo.pocion_lista = state.tick + math.floor((c.espera or 10) * TICKS)
  pr.bolsa[id] = pr.bolsa[id] - 1
  if pr.bolsa[id] <= 0 then pr.bolsa[id] = nil end
  P.dar_cura(yo, P.vm_de(yo) * (c.valor or 0.3))          -- la cura la hace el cliente y la informa (OP_CURA)
end


-- ------------------------------------------------------------------ mercado (en la partida del mundo)

local function mercado_cargar()
  local lista, n, cursor = {}, 0, nil
  repeat
    local objs, sig = nk.storage_list(SISTEMA, "mercado", 100, cursor)
    for _, o in ipairs(objs or {}) do
      lista[o.key] = o.value
      n = math.max(n, tonumber(string.match(o.key, "%d+$") or "0") or 0)
    end
    cursor = sig
  until not cursor or cursor == ""
  return { lista = lista, n = n }
end

local function mercado_enviar(dispatcher, state, yo)
  local l = {}
  for _, p in pairs(state.mercado.lista) do table.insert(l, p) end
  table.sort(l, function(a, b) return (a.fecha or 0) > (b.fecha or 0) end)
  dispatcher.broadcast_message(OP_MERCADO_LISTA, nk.json_encode({ lista = l, oro = yo.oro or 0 }), { yo.presencia })
end

-- Aviso al jugador: texto, o qué pasó con qué cosa (el cliente arma el texto con el nombre de la cosa).
local function mercado_aviso(dispatcher, j, texto, accion, p, oro)
  local d = { texto = texto, accion = accion or "", oro = oro or 0 }
  if p then d.cosa, d.n = p.cosa, p.n end
  dispatcher.broadcast_message(OP_MERCADO_AVISO, nk.json_encode(d), { j.presencia })
end

local function progreso_al_cliente(dispatcher, j)
  dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = j.progreso, motivo = "mercado" }),
    { j.presencia })
  dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro or 0, ganado = 0 }), { j.presencia })
end

-- Reiniciar atributos: cobra (mercado.json reiniciar_stats_por_punto) por cada punto puesto y los devuelve todos a
-- puntos libres. El cliente pide (OP_REINICIAR_STATS) y recibe el progreso nuevo con motivo "reinicio" y su oro.
local function reiniciar_stats(dispatcher, j)
  local pr = j.progreso
  if type(pr) ~= "table" or type(pr.stats) ~= "table" or pr.propio then return end      -- los puntos prestados no se reinician
  local puestos = 0
  for _, s in ipairs(STATS) do puestos = puestos + (tonumber(pr.stats[s]) or 0) end
  if puestos <= 0 then return end
  local costo = puestos * (tonumber(MERCADO.reiniciar_stats_por_punto) or 10)
  if (j.oro or 0) < costo then
    mercado_aviso(dispatcher, j, "No te alcanza el oro para reiniciar los atributos")
    return
  end
  j.oro = j.oro - costo
  for _, s in ipairs(STATS) do pr.stats[s] = 0 end
  pr.puntos_stat = (tonumber(pr.puntos_stat) or 0) + puestos
  dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = pr, motivo = "reinicio" }), { j.presencia })
  dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro, ganado = -costo }), { j.presencia })
  mercado_aviso(dispatcher, j, "Reiniciaste tus atributos por " .. costo .. " de oro")
end

-- Peluquería: cambiar la cara y los colores de un personaje ya creado, a cambio de oro (mercado.json "peluqueria").
-- El cliente pide P.OP_PELUQUERIA {tonos, ojos, boca} y recibe por ahí mismo {ok, tonos, ojos, boca} con lo que quedó;
-- los demás lo ven en el OP_ESTADO siguiente. Si no cambió nada, no se cobra.
P.OP_PELUQUERIA = 53
function P.peluqueria(dispatcher, j, d)
  local tonos, ojos, boca = P.tonos(d.tonos), opcion(d.ojos, OJOS_N), opcion(d.boca, BOCAS_N)
  local costo = math.max(0, math.floor(tonumber(MERCADO.peluqueria) or 50))
  local cambia = ojos ~= (j.ojos or 0) or boca ~= (j.boca or 0)
    or table.concat(tonos or {}, ",") ~= table.concat(j.tonos or {}, ",")
  local ok = not cambia or (j.oro or 0) >= costo
  if not ok then
    mercado_aviso(dispatcher, j, "No te alcanza el oro para la peluquería: cuesta " .. costo)
  elseif cambia then
    j.oro = (j.oro or 0) - costo
    j.tonos, j.ojos, j.boca = tonos, ojos, boca
    dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro, ganado = -costo }), { j.presencia })
  end
  dispatcher.broadcast_message(P.OP_PELUQUERIA, nk.json_encode({ ok = ok, tonos = j.tonos, ojos = j.ojos or 0,
    boca = j.boca or 0 }), { j.presencia })
end

-- ------------------------------------------------------------------ refinado y cartas (Forja)

-- Tramo de una pieza: el suyo (forja.json) o el de su nivel (equipo viejo y de batalla).
function P.tramo_pieza(o)
  if o.tramo then return o.tramo end
  return math.max(1, math.min(8, 1 + math.floor(((o.nivel or 1) - 1) / 10)))
end

-- Costo de refinar de `refino` a refino+1: oro y {material: n}.
function P.costo_refinar(o, refino)
  local t, destino = P.tramo_pieza(o), refino + 1
  local mats = { ["mat_" .. t .. "_a"] = (P.REFINADO.comun_por_nivel or 2) * destino }
  if destino >= (P.REFINADO.esencia_desde or 6) then mats["mat_" .. t .. "_esencia"] = 1 end
  return (P.REFINADO.oro_por_nivel or 10) * destino * t, mats
end

-- La pieza en {de = "equipo", clave = slot} o {de = "inventario", clave = índice desde 0}, si es la que el cliente
-- dice (d.pieza): devuelve la pieza y una función para dejar otra en su lugar.
function P.pieza_en(pr, d)
  if type(d.pieza) ~= "string" then return nil end
  if d.de == "equipo" and type(d.clave) == "string" and type(pr.equipo) == "table" and not pr.propio then      -- lo prestado no se refina
    if pr.equipo[d.clave] ~= d.pieza then return nil end
    return d.pieza, function(nueva) pr.equipo[d.clave] = nueva end
  elseif d.de == "inventario" and type(d.clave) == "number" and type(pr.inventario) == "table" then
    local i = math.floor(d.clave) + 1
    if pr.inventario[i] ~= d.pieza then return nil end
    return d.pieza, function(nueva) pr.inventario[i] = nueva end
  end
  return nil
end

-- Tras cambiar la bolsa o una pieza en el servidor: el cliente recibe el progreso (y descarta lo que mandó antes).
function P.progreso_cambiado(dispatcher, j, motivo, gastado)
  j.revision_bolsa = (j.revision_bolsa or 0) + 1
  dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = j.progreso, motivo = motivo,
    revision_bolsa = j.revision_bolsa }), { j.presencia })
  dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro or 0, ganado = -gastado }), { j.presencia })
end

-- Refinar (P.OP_REFINAR {de, clave, pieza}): cobra oro y materiales y sortea (forja.json "refinado"). Si sale, la
-- pieza sube un nivel; si no, baja falla_baja (sin bajar de +0). Nunca se rompe. Responde P.OP_REFINADO {ok, nivel}.
function P.refinar(dispatcher, id_yo, j, d)
  local pr = j.progreso
  if type(pr) ~= "table" then return end
  local pieza, poner = P.pieza_en(pr, d)
  local o = pieza and pieza_valida(pieza)
  if not o then
    progreso_al_cliente(dispatcher, j)
    return
  end
  local base, cartas, refino = partir_pieza(pieza)
  if refino >= P.REFINO_MAX then
    mercado_aviso(dispatcher, j, "Esa pieza ya está en +" .. P.REFINO_MAX)
    return
  end
  local oro, mats = P.costo_refinar(o, refino)
  if (j.oro or 0) < oro then
    mercado_aviso(dispatcher, j, "No te alcanza el oro para refinar (" .. oro .. ")")
    return
  end
  pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
  for id, n in pairs(mats) do
    if (pr.bolsa[id] or 0) < n then
      mercado_aviso(dispatcher, j, "Te faltan materiales para refinar")
      return
    end
  end
  j.oro = j.oro - oro
  for id, n in pairs(mats) do
    pr.bolsa[id] = pr.bolsa[id] - n
    if pr.bolsa[id] <= 0 then pr.bolsa[id] = nil end
  end
  local destino = refino + 1
  local ok = math.random() < (tonumber((P.REFINADO.exito or {})[destino]) or 0)
  local nivel = ok and destino or math.max(0, refino - (P.REFINADO.falla_baja or 1))
  poner(P.armar_pieza(base, nivel, cartas))
  P.progreso_cambiado(dispatcher, j, "refinado", oro)
  dispatcher.broadcast_message(P.OP_REFINADO, nk.json_encode({ ok = ok, nivel = nivel }), { j.presencia })
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(j) } })
end

-- Sacar una carta sin romperla (P.OP_SACAR_CARTA {de, clave, pieza, n desde 0}): cuesta sacar_carta_oro x tramo de la
-- carta; la carta vuelve a la bolsa.
function P.sacar_carta(dispatcher, id_yo, j, d)
  local pr = j.progreso
  if type(pr) ~= "table" then return end
  local pieza, poner = P.pieza_en(pr, d)
  if not pieza or not pieza_valida(pieza) or type(d.n) ~= "number" then
    progreso_al_cliente(dispatcher, j)
    return
  end
  local base, cartas, refino = partir_pieza(pieza)
  local k = math.floor(d.n) + 1
  local carta = cartas[k]
  if not carta or not CARTAS[carta] then return end
  local oro = P.SACAR_CARTA_ORO * (CARTAS[carta].tramo or 1)
  if (j.oro or 0) < oro then
    mercado_aviso(dispatcher, j, "No te alcanza el oro para sacar la carta (" .. oro .. ")")
    return
  end
  pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
  if (pr.bolsa[carta] or 0) + 1 > PILA_MAX then
    mercado_aviso(dispatcher, j, "No cabe otra carta igual en la bolsa")
    return
  end
  j.oro = j.oro - oro
  table.remove(cartas, k)
  poner(P.armar_pieza(base, refino, cartas))
  pr.bolsa[carta] = (pr.bolsa[carta] or 0) + 1
  P.progreso_cambiado(dispatcher, j, "carta", oro)
  mercado_aviso(dispatcher, j, "", "carta_sacada", { cosa = carta, n = 1 }, oro)
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(j) } })
end

-- Premios de las misiones de la historia (juego/datos/historia.json, "misiones"[i].premio = {exp, oro, cosas = {id: n}}).
-- El cliente avisa la misión que cumplió (P.OP_PREMIO_MISION {i}, desde 0) y aquí se paga una sola vez por personaje:
-- j.historia = cuántas misiones ya cobró (se guarda con el personaje). Una misión anterior a j.historia no se vuelve a
-- pagar (otro equipo, otra vez la cadena); saltarse misiones las pierde. Vuelve OP_PROGRESO_SERVIDOR "mision" y OP_ORO.
P.OP_PREMIO_MISION = 52
P.HISTORIA = leer_json("datos/historia.json")
function P.premio_mision(dispatcher, id_yo, j, d)
  local pr = j.progreso
  local misiones = type(P.HISTORIA.misiones) == "table" and P.HISTORIA.misiones or {}
  local i = math.floor(tonumber(d.i) or -1)
  if type(pr) ~= "table" or i < (j.historia or 0) or i >= #misiones then return end
  j.historia = i + 1
  local premio = type(misiones[i + 1].premio) == "table" and misiones[i + 1].premio or {}
  local oro = math.max(0, math.floor(tonumber(premio.oro) or 0))
  local exp = math.max(0, math.floor(tonumber(premio.exp) or 0))
  pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
  if type(premio.cosas) == "table" then
    for id, n in pairs(premio.cosas) do
      n = math.max(0, math.floor(tonumber(n) or 0))
      if COSAS[id] and n > 0 then pr.bolsa[id] = math.min(PILA_MAX, (pr.bolsa[id] or 0) + n) end
    end
  end
  j.oro = (j.oro or 0) + oro
  if exp > 0 then sumar_exp(pr, exp) end
  P.progreso_cambiado(dispatcher, j, "mision", -oro)
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(j) } })
end

-- Elegir clase (juego/datos/clases.json; la quest «El arma que te elige»). Las mismas reglas que Progresion.prestar / devolver / jurar del cliente.
-- El cliente pide P.OP_CLASE {op, id}: "prestar" (probar una de las 3 de su raza con un arma prestada: puntos, habilidades y equipo listos),
-- "devolver" (vuelve a lo suyo) y "jurar" (la elige, una sola vez y para siempre). Vuelve OP_PROGRESO_SERVIDOR "clase", o un aviso si no se puede.
P.OP_CLASE = 54

-- El personaje prestado: los puntos de ese nivel ya repartidos, sus habilidades y un arma y ropa normales de la clase (Clases.prestado del cliente).
-- raza: de quién, por si en esa clase tiene habilidades propias (P.arbol).
function P.prestado(id, nivel, raza)
  local casa = P.CLASES.clases[id].casa
  local arbol = P.arbol({ raza = raza_corta(raza or ""), clase = id })
  local total, tope = P.puntos_de(nivel), P.R.tope - P.R.base
  local st, libres = {}, total
  for _, s in ipairs(STATS) do st[s] = 0 end
  local function poner(s, n)
    n = math.min(tope - st[s], n)
    st[s] = st[s] + n
    libres = libres - n
  end
  local q = P.CLASES.prestado
  poner(P.STAT_PODER[arbol] or "fuerza", math.floor(total * q.reparto.poder))
  poner("vitalidad", math.floor(total * q.reparto.vitalidad))
  poner("agilidad", math.floor(total * q.reparto.agilidad))
  for _, s in ipairs({ "vitalidad", "destreza", "suerte", "agilidad" }) do poner(s, libres) end      -- lo que sobra del redondeo o del tope
  local rangos, faltan, vistas = {}, nivel, {}
  for _, paso in ipairs((q.orden_arbol or {})[arbol] or q.orden[id]) do
    local h, n = paso[1], math.min(faltan, paso[2])
    if n > 0 then
      if not rangos[h] and HABILIDADES[arbol][h].tipo == "activa" then table.insert(vistas, h) end
      rangos[h] = (rangos[h] or 0) + n
      faltan = faltan - n
    end
  end
  -- los 4 botones: las 3 primeras activas que aprende y la última
  local activas = { vistas[1] or "", vistas[2] or "", vistas[3] or "", vistas[4] and vistas[#vistas] or "" }
  local equipo = {}
  for _, o in ipairs(FORJA.piezas or {}) do                  -- la normal más alta que puede usar en cada slot
    local x = OBJETOS[o.id]
    if x.rareza == "normal" and x.nivel <= nivel and x.razas[casa]
        and x.nivel > (equipo[x.slot] and OBJETOS[equipo[x.slot]].nivel or 0) then
      equipo[x.slot] = o.id
    end
  end
  return { clase = id, stats = st, puntos_stat = libres, rangos = rangos, puntos_habilidad = faltan, activas = activas, equipo = equipo }
end

local function ponerse(pr, d)
  for _, k in ipairs({ "clase", "stats", "puntos_stat", "rangos", "puntos_habilidad", "activas", "equipo" }) do pr[k] = P.copia(d[k]) end
  pr.pasivas = {}
  for id in pairs(pr.rangos) do
    local h = HABILIDADES[P.arbol(pr)][id]
    if h and h.tipo == "pasiva" then table.insert(pr.pasivas, id) end
  end
  table.sort(pr.pasivas)
end

-- Mientras prueba una prestada, los puntos y el equipo son los que le dio el servidor: lo que mande el cliente no cuenta. Sí suma lo que ganó con
-- el muñeco de práctica (niveles que el servidor todavía no sabe) y puede ordenar los botones.
function P.lo_prestado(datos, pr)
  local mas = 0
  if entero(datos.nivel, 1, NIVEL_MAX) then
    if datos.nivel > pr.nivel then mas = datos.nivel - pr.nivel elseif datos.nivel < pr.nivel then datos.nivel, datos.exp = pr.nivel, pr.exp end
  end
  for _, k in ipairs({ "stats", "rangos", "equipo" }) do datos[k] = P.copia(pr[k]) end
  datos.puntos_stat = pr.puntos_stat + P.R.puntos_por_nivel * mas
  datos.puntos_habilidad = pr.puntos_habilidad + mas
end

-- Devuelve lo prestado: vuelve a ser como era, con los puntos de los niveles que subió mientras tanto. La clase no: eso es de P.clase.
function P.devolver(pr)
  local mio = pr.propio
  if type(mio) ~= "table" then return end
  pr.propio = nil
  local subio = math.max(0, pr.nivel - (tonumber(mio.nivel) or pr.nivel))
  mio.puntos_stat = (tonumber(mio.puntos_stat) or 0) + P.R.puntos_por_nivel * subio
  mio.puntos_habilidad = (tonumber(mio.puntos_habilidad) or 0) + subio
  if mio.clase == "" then mio.clase = nil end
  ponerse(pr, mio)
end

-- Cambia el progreso ya hecho en `nuevo`: se revisa como cualquier otro (si algo no cuadrara, se rescata: no se pierde nada).
function P.poner_clase(dispatcher, id_yo, j, nuevo)
  local base = { nivel = nuevo.nivel, exp = nuevo.exp, monturas_previas = nuevo.monturas, clase = nuevo.clase, jurada = nuevo.jurada, propio = nuevo.propio }
  local limpio, motivo = validar_progreso(P.copia(nuevo), j.raza, base)
  if not limpio then
    P.avisar("clase: el progreso no cuadraba (" .. id_yo .. "): " .. tostring(motivo))
    limpio = P.rescatar_progreso(nuevo, j.raza)
  end
  j.progreso = limpio
  j.ma, j.vm = "", nil
  j.vida = math.min(j.vida or 0, P.vm_de(j))
  P.progreso_cambiado(dispatcher, j, "clase", 0)
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(j) } })
end

function P.clase(dispatcher, id_yo, j, d)
  local pr = j.progreso
  if type(pr) ~= "table" then return end
  if d.op == "devolver" then
    if pr.propio then
      local nuevo = P.copia(pr)
      P.devolver(nuevo)
      P.poner_clase(dispatcher, id_yo, j, nuevo)
    end
    return
  end
  if d.op ~= "prestar" and d.op ~= "jurar" then return end
  local id = P.clase_valida(j.raza, d.id)
  local no
  if pr.jurada then no = "Ya elegiste tu clase: es para siempre"
  elseif not id then no = "Esa clase no es de tu raza"
  elseif pr.nivel < P.CLASES.nivel then no = "Tu clase se elige desde el nivel " .. P.CLASES.nivel end
  if no then return mercado_aviso(dispatcher, j, no) end
  local nuevo = P.copia(pr)
  if d.op == "prestar" then
    local mio = pr.propio or { nivel = pr.nivel, clase = pr.clase or "", stats = pr.stats, puntos_stat = pr.puntos_stat, rangos = pr.rangos,
                               puntos_habilidad = pr.puntos_habilidad, activas = pr.activas, equipo = pr.equipo }
    ponerse(nuevo, P.prestado(id, pr.nivel, j.raza))
    nuevo.propio = P.copia(mio)
    return P.poner_clase(dispatcher, id_yo, j, nuevo)
  end
  -- jurar: todos sus puntos libres, un arma normal de su clase y al inventario lo que ya no le sirve
  P.devolver(nuevo)
  local casa = P.CLASES.clases[id].casa
  local fuera = {}
  for slot, pieza in pairs(nuevo.equipo) do
    if not OBJETOS[(partir_pieza(pieza))].razas[casa] then table.insert(fuera, slot) end
  end
  local faltan = #nuevo.inventario + #fuera + 1 - INVENTARIO_MAX
  if faltan > 0 then
    return mercado_aviso(dispatcher, j, "Deja " .. faltan .. (faltan == 1 and " espacio más" or " espacios más") .. " en tu inventario")
  end
  for _, slot in ipairs(fuera) do
    table.insert(nuevo.inventario, nuevo.equipo[slot])
    nuevo.equipo[slot] = nil
  end
  local arma = P.prestado(id, nuevo.nivel, j.raza).equipo.arma
  if nuevo.equipo.arma then table.insert(nuevo.inventario, arma) else nuevo.equipo.arma = arma end
  for _, s in ipairs(STATS) do nuevo.stats[s] = 0 end
  nuevo.puntos_stat, nuevo.puntos_habilidad = P.puntos_de(nuevo.nivel), nuevo.nivel
  nuevo.rangos, nuevo.activas, nuevo.pasivas = {}, { "", "", "", "" }, {}
  nuevo.clase, nuevo.jurada = id, true
  P.poner_clase(dispatcher, id_yo, j, nuevo)
end

-- Antitrampa del refinado (solo lo sube el servidor): las piezas refinadas que manda el cliente, contadas por pieza
-- y nivel, tienen que estar en lo que el servidor ya tenía (pueden faltar: vendidas, en el mercado, rescatadas).
function P.refinados_ok(nuevo, previo)
  local cuenta = {}
  local function contar(pr, signo)
    for _, lista in ipairs({ pr.equipo or {}, pr.inventario or {} }) do
      for _, pieza in pairs(lista) do
        if type(pieza) == "string" then
          local base, _, refino = partir_pieza(pieza)
          if refino > 0 then
            local k = base .. "+" .. refino
            cuenta[k] = (cuenta[k] or 0) + signo
          end
        end
      end
    end
  end
  contar(previo or {}, 1)
  contar(nuevo, -1)
  for k, n in pairs(cuenta) do
    if n < 0 then return false, k end
  end
  return true
end

-- Botín de una derrota (como el cliente lo sorteaba en monstruos.gd _soltar_botin, mismas probabilidades de
-- forja.json "botin", "botin_usables", "botin_montura", "prob_carta" y "barra_carta"): lo sortea el servidor, lo
-- pone en la bolsa (tope pila_max) y manda P.OP_BOTIN {cosas = [{id, n}], llenas = [ids], bolsa = {id: total},
-- barras = {monstruo: 0..999}, revision_bolsa}. rango: el del reparto (los de un suceso de clima son jefes).
function P.soltar_botin(dispatcher, j, m, rango, bonus)
  local pr = j.progreso
  if type(pr) ~= "table" or not m or not m.id then return end
  local tramos = #(FORJA.tramos or {})
  local t = math.max(1, math.min(1 + math.floor((math.max(1, m.nivel or 1) - 1) / 10), math.max(1, tramos)))
  local botin = FORJA.botin or {}
  local pb = botin[rango] or botin.normal or {}
  local pu = (FORJA.botin_usables or {})[rango] or {}
  local mat, poc = 0, 0
  for _, e in ipairs(efectos_puestos(pr)) do
    mat = mat + (tonumber(e.materiales) or 0)                -- carta del Ratón ladrón: a veces un material más
    poc = poc + (tonumber(e.pociones) or 0)                  -- carta del Mapache: más pociones
  end
  mat = mat / 100
  local mb = 1 + 0.15 * P.mejora_pasiva(j, "manos_rapidas")  -- Manos rápidas (Gato negro): más botín
  local mas_poc = (1 + poc / 100) * mb
  local sale, orden = {}, {}
  local function sumar(id, n)
    if not sale[id] then orden[#orden + 1] = id end
    sale[id] = (sale[id] or 0) + n
  end
  local r = math.random
  local normal = rango == "normal"
  if r() < (pb.comun or 0) * mb then sumar(("mat_%d_%s"):format(t, r() < 0.6 and "a" or "b"), normal and 1 or 3) end
  if r() < (pb.comun_extra or 0) * mb then sumar(("mat_%d_%s"):format(t, r() < 0.6 and "b" or "a"), normal and 1 or 3) end
  if r() < (pb.esencia or 0) * mb then sumar(("mat_%d_esencia"):format(t), rango ~= "jefe" and 1 or 2) end
  if r() < (pb.nucleo or 0) * mb then sumar(("mat_%d_nucleo"):format(t), 1) end
  if mat > 0 and r() < mat then sumar(("mat_%d_%s"):format(t, r() < 0.5 and "a" or "b"), 1) end
  if r() < (pu.pocion or 0) * mas_poc then sumar(("pocion_%d"):format(t), normal and 1 or 2) end
  if r() < (pu.pergamino or 0) * mb then sumar("pergamino_regreso", 1) end
  local bm = FORJA.botin_montura or {}
  local mat_mon = (bm.por_monstruo or {})[m.modelo or m.id]
  if mat_mon and r() < ((bm.prob or {})[rango] or 0) then sumar(mat_mon, (bm.cantidad or {})[rango] or 1) end
  local carta = "carta_" .. m.id
  if CARTAS[carta] then
    if r() < math.min(1, (FORJA.prob_carta or 0.0001) * (bonus and bonus.cartas or 1)) then sumar(carta, 1) end
    -- barra de carta (como Ragnarok Origin): cada derrota con botín la llena un poco; llena, entrega la carta
    pr.barras = type(pr.barras) == "table" and pr.barras or {}
    local paso = math.max(1, math.floor(P.BARRA_LLENA / math.max(1, (FORJA.barra_carta or {})[rango] or 500) + 0.5))
    local v = (pr.barras[m.id] or 0) + paso
    if v >= P.BARRA_LLENA then
      pr.barras[m.id] = nil
      sumar(carta, 1)
    else
      pr.barras[m.id] = v
    end
  end
  pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
  local cosas, llenas, totales = {}, {}, {}
  for _, id in ipairs(orden) do
    if COSAS[id] then
      local cantidad = require("bendiciones").cantidad(id, sale[id], bonus and bonus.botin or 1, r)
      local entra = math.min(cantidad, PILA_MAX - (pr.bolsa[id] or 0))
      if entra > 0 then
        pr.bolsa[id] = (pr.bolsa[id] or 0) + entra
        cosas[#cosas + 1] = { id = id, n = entra }
      else
        llenas[#llenas + 1] = id
      end
      totales[id] = pr.bolsa[id] or 0
    end
  end
  j.revision_bolsa = (j.revision_bolsa or 0) + 1
  if j.presencia then
    dispatcher.broadcast_message(P.OP_BOTIN, nk.json_encode({ cosas = cosas, llenas = llenas, bolsa = totales,
      barras = { [m.id] = pr.barras and pr.barras[m.id] or 0 }, revision_bolsa = j.revision_bolsa }), { j.presencia })
  end
end

-- Cuántas de cada cosa tiene un progreso: las de la bolsa y las cartas puestas en piezas.
function P.totales_cosas(pr)
  local t = {}
  for id, n in pairs(type(pr.bolsa) == "table" and pr.bolsa or {}) do
    if type(n) == "number" then t[id] = (t[id] or 0) + n end
  end
  for _, lista in ipairs({ pr.equipo or {}, pr.inventario or {} }) do
    for _, pieza in pairs(lista) do
      if type(pieza) == "string" then
        local _, cartas = partir_pieza(pieza)
        for _, c in ipairs(cartas) do t[c] = (t[c] or 0) + 1 end
      end
    end
  end
  return t
end

-- Antitrampa: con el botín sorteado aquí, el cliente no puede traer más materiales, usables ni cartas que los que
-- el servidor le dio (puede tener menos: forjar, ponerlas en piezas, usarlas, venderlas). false y el id si no.
function P.bolsa_ok(nuevo, previo)
  local antes = P.totales_cosas(previo or {})
  for id, n in pairs(P.totales_cosas(nuevo)) do
    if n > (antes[id] or 0) then return false, id end
  end
  return true
end

-- ¿Cabe esta cosa en el progreso? (pieza -> inventario; si no -> bolsa)
local function cabe(pr, p)
  if p.de == "inventario" then return #pr.inventario < INVENTARIO_MAX end
  pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
  return (pr.bolsa[p.cosa] or 0) + p.n <= PILA_MAX
end

local function entregar(pr, p)
  if p.de == "inventario" then
    table.insert(pr.inventario, p.cosa)
  else
    pr.bolsa[p.cosa] = (pr.bolsa[p.cosa] or 0) + p.n
  end
end

local function mercado_publicar(dispatcher, state, id_yo, yo, d)
  local pr = yo.progreso
  local precio, n = tonumber(d.precio), tonumber(d.n) or 1
  if not precio or precio ~= math.floor(precio) or precio < 1 or precio > (MERCADO.precio_max or 9999999) then return end
  if type(d.cosa) ~= "string" or (d.de ~= "inventario" and d.de ~= "bolsa") then return end
  if d.cosa == "bendicion_15" or d.cosa == "bendicion_30" then
    mercado_aviso(dispatcher, yo, "Este consumible está ligado al personaje")
    return
  end
  local mias = 0
  for _, p in pairs(state.mercado.lista) do
    if p.vendedor == id_yo then mias = mias + 1 end
  end
  if mias >= (MERCADO.max_publicaciones or 10) then
    mercado_aviso(dispatcher, yo, "Ya tienes el máximo de publicaciones")
    return
  end
  local tipo
  if d.de == "inventario" then
    n = 1
    local i = nil
    for k, x in ipairs(pr.inventario) do if x == d.cosa then i = k; break end end
    if not i or not pieza_valida(d.cosa) then return end
    table.remove(pr.inventario, i)
    tipo = "equipo"
  else
    if n ~= math.floor(n) or n < 1 or type(pr.bolsa) ~= "table" or (pr.bolsa[d.cosa] or 0) < n or not TIPO_COSA[d.cosa] then
      return
    end
    pr.bolsa[d.cosa] = pr.bolsa[d.cosa] - n
    if pr.bolsa[d.cosa] <= 0 then pr.bolsa[d.cosa] = nil end
    tipo = TIPO_COSA[d.cosa]
  end
  state.mercado.n = state.mercado.n + 1
  local id = string.format("p%09d", state.mercado.n)
  local p = { id = id, vendedor = id_yo, nombre = yo.nombre, de = d.de, cosa = d.cosa, n = n, precio = precio,
              tipo = tipo, fecha = nk.time and nk.time() or state.tick }
  state.mercado.lista[id] = p
  nk.storage_write({ { collection = "mercado", key = id, user_id = SISTEMA, value = p, permission_read = 2,
                       permission_write = 0 } })
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(yo) } })
  progreso_al_cliente(dispatcher, yo)
  mercado_enviar(dispatcher, state, yo)
end

local function mercado_quitar(id)
  nk.storage_delete({ { collection = "mercado", key = id, user_id = SISTEMA } })
end

local function mercado_comprar(dispatcher, state, id_yo, yo, id)
  local p = state.mercado.lista[id]
  if not p or p.vendedor == id_yo then return end
  if (yo.oro or 0) < p.precio then
    mercado_aviso(dispatcher, yo, "No te alcanza el oro")
    return
  end
  if not cabe(yo.progreso, p) then
    mercado_aviso(dispatcher, yo, "No tienes espacio")
    return
  end
  state.mercado.lista[id] = nil
  mercado_quitar(id)
  yo.oro = yo.oro - p.precio
  entregar(yo.progreso, p)
  local escrituras = { { user_id = id_yo, value = valor_guardable(yo) } }
  -- al vendedor: el precio menos la comisión (si no está en el mundo, queda pendiente)
  local ganancia = math.floor(p.precio * (1 - (MERCADO.comision or 0.05)))
  local v = state.jugadores[p.vendedor]
  if v then
    v.oro = (v.oro or 0) + ganancia
    table.insert(escrituras, { user_id = p.vendedor, value = valor_guardable(v) })
    dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = v.oro, ganado = ganancia }), { v.presencia })
    mercado_aviso(dispatcher, v, "Vendiste algo por " .. ganancia .. " de oro", "vendiste", p, ganancia)
  else
    local r = nk.storage_read({ { collection = "mercado_pendiente", key = "oro", user_id = p.vendedor } })
    local antes = (r and r[1] and r[1].value) or { oro = 0, ventas = 0 }
    nk.storage_write({ { collection = "mercado_pendiente", key = "oro", user_id = p.vendedor,
                         value = { oro = (antes.oro or 0) + ganancia, ventas = (antes.ventas or 0) + 1 },
                         permission_read = 1, permission_write = 0 } })
  end
  guardar_personajes(escrituras)
  progreso_al_cliente(dispatcher, yo)
  mercado_aviso(dispatcher, yo, "Compraste algo", "compraste", p, p.precio)
  mercado_enviar(dispatcher, state, yo)
end

local function mercado_retirar(dispatcher, state, id_yo, yo, id)
  local p = state.mercado.lista[id]
  if not p or p.vendedor ~= id_yo then return end
  if not cabe(yo.progreso, p) then
    mercado_aviso(dispatcher, yo, "No tienes espacio para recibirlo")
    return
  end
  state.mercado.lista[id] = nil
  mercado_quitar(id)
  entregar(yo.progreso, p)
  guardar_personajes({ { user_id = id_yo, value = valor_guardable(yo) } })
  progreso_al_cliente(dispatcher, yo)
  mercado_enviar(dispatcher, state, yo)
end

-- Al entrar al mundo: cobra lo vendido mientras no estaba.
local function cobrar_pendiente(dispatcher, j, user_id)
  local r = nk.storage_read({ { collection = "mercado_pendiente", key = "oro", user_id = user_id } })
  local v = r and r[1] and r[1].value
  if v and (v.oro or 0) > 0 then
    nk.storage_delete({ { collection = "mercado_pendiente", key = "oro", user_id = user_id } })
    j.oro = (j.oro or 0) + v.oro
    guardar_personajes({ { user_id = user_id, value = valor_guardable(j) } })
    mercado_aviso(dispatcher, j, "Mientras no estabas vendiste " .. (v.ventas or 1) .. " cosa(s): +" .. v.oro .. " de oro")
  end
end


-- ------------------------------------------------------------------ chat, party y gremio

local function por_nombre(state, nombre)
  if type(nombre) ~= "string" then return nil end
  local n = string.lower(nombre)
  for id, j in pairs(state.jugadores) do
    if string.lower(j.nombre or "") == n then return id, j end
  end
  return nil
end

local function sistema(dispatcher, j, texto)
  dispatcher.broadcast_message(OP_CHAT_MSG, nk.json_encode({ canal = "sistema", id = "", nombre = "", bando = "",
    texto = texto }), { j.presencia })
end

local Gremios = require("gremios")
local Sede = require("sede")
local Banco = require("banco")
local function gremio_leer(nombre)
  if not nombre then return nil end
  local r = nk.storage_read({ { collection = "gremios", key = string.lower(nombre), user_id = SISTEMA } })
  if r and r[1] then return r[1].value,r[1].version end
end

local function gremio_guardar(g)
  nk.storage_write({ { collection = "gremios", key = string.lower(g.nombre), user_id = SISTEMA, value = g,
                       permission_read = 0, permission_write = 0 } })
end

-- Lo que el jugador ve de su party y su gremio.
local function social_enviar(dispatcher, state, id, vista)
  local j = state.jugadores[id]
  if not j then return end
  local d = {}
  local p = state.parties and j.party and state.parties[j.party]
  if p then
    local m = {}
    for _, uid in ipairs(p.miembros) do
      table.insert(m, { id = uid, nombre = p.nombres[uid], aqui = state.jugadores[uid] ~= nil })
    end
    d.party = { lider = p.lider, miembros = m, reparto = P.reparto_party(p) }
  end
  if vista and j.gremio==vista.nombre then
    d.gremio=vista
  else
    local g = j.gremio and gremio_leer(j.gremio)
    if g and g.miembros[id] then
      d.gremio=Gremios.vista(g,state.jugadores,math.floor(nk.time()/1000))
    else
      j.gremio=nil
    end
  end
  dispatcher.broadcast_message(OP_SOCIAL, nk.json_encode(d), { j.presencia })
end

local function gremio_avisar(dispatcher,state,g)
  local vista=Gremios.vista(g,state.jugadores,math.floor(nk.time()/1000))
  for uid in pairs(g.miembros) do
    local j=state.jugadores[uid]
    if j and j.gremio==g.nombre then social_enviar(dispatcher,state,uid,vista) end
  end
end

-- Configuración del reparto de la party (la cambia el líder): experiencia "individual" (toda para el que pegó
-- primero) o "compartida" (en partes iguales entre los de la party que están cerca), y botín "individual" (para
-- el que pegó primero) o "turnos" (por turnos entre los de la party que están cerca). Solo en monstruos normales.
P.REPARTO_EXP = { individual = true, compartida = true }
P.REPARTO_BOTIN = { individual = true, turnos = true }
function P.reparto_party(p)
  p.reparto = p.reparto or { exp = "compartida", botin = "individual" }
  return p.reparto
end

local function party_avisar(dispatcher, state, p)
  for _, uid in ipairs(p.miembros) do social_enviar(dispatcher, state, uid) end
end

local function party_salir(dispatcher, state, id)
  local j = state.jugadores[id]
  local pid = j and j.party
  local p = pid and state.parties[pid]
  if not p then return end
  for i = #p.miembros, 1, -1 do
    if p.miembros[i] == id then table.remove(p.miembros, i) end
  end
  j.party = nil
  if #p.miembros <= 1 then                  -- una party de uno se deshace
    for _, uid in ipairs(p.miembros) do
      if state.jugadores[uid] then state.jugadores[uid].party = nil end
    end
    state.parties[pid] = nil
    for _, uid in ipairs(p.miembros) do social_enviar(dispatcher, state, uid) end
  else
    if p.lider == id then p.lider = p.miembros[1] end
    party_avisar(dispatcher, state, p)
  end
  social_enviar(dispatcher, state, id)
end

local function social_accion(dispatcher, state, id, yo, d)
  local que = d.que
  if que=="banco_ver" or que=="banco_depositar" or que=="banco_retirar" then
    local g,version=gremio_leer(yo.gremio)
    local function responder(aviso,ok)
      local v={aviso=aviso,ok=ok}
      if g and g.miembros[id] then v=Banco.vista(g,yo,TIPO_COSA,PILA_MAX) end
      v.aviso,v.ok=aviso,ok
      dispatcher.broadcast_message(76,nk.json_encode(v),{yo.presencia})
    end
    if not g or not g.miembros[id] then return responder("Ya no perteneces al gremio.",false) end
    if que=="banco_ver" then return responder("",true) end
    local err=Banco.mover(g,id,yo,d,TIPO_COSA,PILA_MAX,math.floor(nk.time()/1000),function(reg,j)
      nk.storage_write({
        {collection="gremios",key=string.lower(reg.nombre),user_id=SISTEMA,value=reg,
          version=version,permission_read=0,permission_write=0},
        {collection=COLECCION,key=CLAVE,user_id=id,value=valor_guardable(j),
          permission_read=1,permission_write=0}
      })
    end)
    if err then
      g=gremio_leer(yo.gremio)
      return responder(err,false)
    end
    if d.recurso~="oro" then
      yo.revision_bolsa=(yo.revision_bolsa or 0)+1
      dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR,nk.json_encode({progreso=yo.progreso,
        motivo="mercado",revision_bolsa=yo.revision_bolsa}),{yo.presencia})
    else
      dispatcher.broadcast_message(OP_ORO,nk.json_encode({oro=yo.oro,ganado=0}),{yo.presencia})
    end
    responder(que=="banco_depositar" and "Depósito registrado." or "Retiro registrado.",true)
    gremio_avisar(dispatcher,state,g)
    return
  end
  if que == "party_invitar" then
    local oid, otro = por_nombre(state, d.nombre)
    if not otro or oid == id then return sistema(dispatcher, yo, "No está en el mundo: " .. tostring(d.nombre)) end
    if otro.bando ~= yo.bando then return sistema(dispatcher, yo, "Solo puedes invitar a los de tu bando") end
    if otro.party then return sistema(dispatcher, yo, otro.nombre .. " ya está en una party") end
    local p = yo.party and state.parties[yo.party]
    if p and #p.miembros >= PARTY_MAX then return sistema(dispatcher, yo, "La party está llena") end
    otro.invitacion_party = id
    dispatcher.broadcast_message(OP_INVITACION, nk.json_encode({ tipo = "party", de = yo.nombre, nombre = "" }),
      { otro.presencia })
    sistema(dispatcher, yo, "Invitaste a " .. otro.nombre .. " a tu party")
  elseif que == "party_aceptar" then
    local lid = yo.invitacion_party
    local lider = lid and state.jugadores[lid]
    yo.invitacion_party = nil
    if not lider or yo.party then return end
    if not lider.party then
      state.n_party = (state.n_party or 0) + 1
      local pid = "party" .. state.n_party
      state.parties[pid] = { lider = lid, miembros = { lid }, nombres = { [lid] = lider.nombre } }
      lider.party = pid
    end
    local p = state.parties[lider.party]
    if #p.miembros >= PARTY_MAX then return sistema(dispatcher, yo, "La party está llena") end
    table.insert(p.miembros, id)
    p.nombres[id] = yo.nombre
    yo.party = lider.party
    party_avisar(dispatcher, state, p)
  elseif que == "party_salir" then
    party_salir(dispatcher, state, id)
  elseif que == "party_reparto" then
    local p = yo.party and state.parties[yo.party]
    if not p then return end
    if p.lider ~= id then return sistema(dispatcher, yo, "Solo el líder cambia el reparto") end
    local r = P.reparto_party(p)
    if P.REPARTO_EXP[d.exp] then r.exp = d.exp end
    if P.REPARTO_BOTIN[d.botin] then r.botin = d.botin end
    party_avisar(dispatcher, state, p)
  elseif que == "gremio_crear" then
    local nombre = type(d.nombre) == "string" and d.nombre:gsub("^%s+", ""):gsub("%s+$", "") or ""
    if yo.gremio then return sistema(dispatcher, yo, "Ya estás en un gremio") end
    if #nombre < 3 or #nombre > 20 or nombre:find("[^%w áéíóúñÁÉÍÓÚÑ]") then
      return sistema(dispatcher, yo, "El nombre del gremio: de 3 a 20 letras o números")
    end
    if gremio_leer(nombre) then return sistema(dispatcher, yo, "Ya existe un gremio con ese nombre") end
    gremio_guardar({ nombre = nombre, bando = yo.bando, lider = id, miembros = { [id] = yo.nombre } })
    yo.gremio = nombre
    guardar_personajes({ { user_id = id, value = valor_guardable(yo) } })
    social_enviar(dispatcher, state, id)
    sistema(dispatcher, yo, "Creaste el gremio " .. nombre)
  elseif que == "gremio_consultar" then
    if (yo.proxima_consulta or 0)<=state.tick then
      yo.proxima_consulta=state.tick+TICKS
      social_enviar(dispatcher,state,id)
    end
  elseif que=="gremio_ascender" or que=="gremio_degradar" or que=="gremio_transferir" or que=="gremio_blason" then
    local g=gremio_leer(yo.gremio)
    if Gremios.cambiar(g,id,que,d.nombre) then
      gremio_guardar(g)
      gremio_avisar(dispatcher,state,g)
    else
      sistema(dispatcher,yo,"No se pudo aplicar ese cambio de gremio.")
    end
  elseif que == "gremio_invitar" then
    local g = gremio_leer(yo.gremio)
    if not g then return end
    local oid, otro = por_nombre(state, d.nombre)
    if not otro or oid == id then return sistema(dispatcher, yo, "No está en el mundo: " .. tostring(d.nombre)) end
    if otro.bando ~= g.bando then return sistema(dispatcher, yo, "Solo puedes invitar a los de tu bando") end
    if otro.gremio then return sistema(dispatcher, yo, otro.nombre .. " ya está en un gremio") end
    otro.invitacion_gremio = g.nombre
    dispatcher.broadcast_message(OP_INVITACION, nk.json_encode({ tipo = "gremio", de = yo.nombre, nombre = g.nombre }),
      { otro.presencia })
    sistema(dispatcher, yo, "Invitaste a " .. otro.nombre .. " al gremio")
  elseif que == "gremio_aceptar" then
    local g = gremio_leer(yo.invitacion_gremio)
    yo.invitacion_gremio = nil
    if not g or yo.gremio then return end
    local n = 0
    for _ in pairs(g.miembros) do n = n + 1 end
    if n >= GREMIO_MAX then return sistema(dispatcher, yo, "El gremio está lleno") end
    g.miembros[id] = yo.nombre
    gremio_guardar(g)
    yo.gremio = g.nombre
    guardar_personajes({ { user_id = id, value = valor_guardable(yo) } })
    gremio_avisar(dispatcher,state,g)
  elseif que == "gremio_salir" then
    local g = gremio_leer(yo.gremio)
    if g and Banco.ocupado(g) and g.miembros[id] and next(g.miembros)==id and not next(g.miembros,id) then
      return sistema(dispatcher,yo,"Vacía el banco antes de disolver el gremio.")
    end
    yo.gremio = nil
    guardar_personajes({ { user_id = id, value = valor_guardable(yo) } })
    if g then
      local otro = Gremios.retirar(g,id)
      if not otro then
        nk.storage_delete({ { collection = "gremios", key = string.lower(g.nombre), user_id = SISTEMA } })
      else
        gremio_guardar(g)
        gremio_avisar(dispatcher,state,g)
      end
    end
    social_enviar(dispatcher, state, id)
  end
end

local CANALES = { global = true, ["local"] = true, party = true, gremio = true, comercio = true }

local function chat(dispatcher, state, id, yo, d)
  if not CANALES[d.canal] or type(d.texto) ~= "string" then return end
  if (yo.chat_listo or 0) > state.tick then return end
  yo.chat_listo = state.tick + CHAT_ESPERA
  local texto = d.texto:gsub("[%c]", " "):gsub("^%s+", ""):gsub("%s+$", "")
  if texto == "" then return end
  if #texto > CHAT_LARGO then texto = texto:sub(1, CHAT_LARGO) end
  local a = {}
  for uid, j in pairs(state.jugadores) do
    local va = false
    if d.canal == "global" or d.canal == "comercio" then va = true
    elseif d.canal == "local" then va = not j.sede and not yo.sede and j.x and yo.x and d2(j.x, j.z, yo.x, yo.z) <= CHAT_LOCAL * CHAT_LOCAL
    elseif d.canal == "party" then
      if state.bg then va = j.bando == yo.bando else va = yo.party ~= nil and j.party == yo.party end
    elseif d.canal == "gremio" then va = yo.gremio ~= nil and j.gremio == yo.gremio end
    if va then table.insert(a, j.presencia) end
  end
  if #a == 0 then return end
  dispatcher.broadcast_message(OP_CHAT_MSG, nk.json_encode({ canal = d.canal, id = id, nombre = yo.nombre,
    bando = yo.bando, texto = texto }), a)
end

-- ------------------------------------------------------------------ partida del mundo (y del Battleground)


-- ------------------------------------------------------------------ panel de administrador

-- Solo con la clave http del servidor (llamada sin usuario): ningún jugador puede.
local function solo_admin(context)
  if context.user_id and context.user_id ~= "" then
    error("no autorizado")
  end
end

-- Manda una señal a todas las partidas (mundo y batallas); devuelve las respuestas que no vienen vacías.
local function a_partidas(datos)
  local r = {}
  local ok, lista = pcall(nk.match_list, 200, true, nil, nil, nil, nil)
  for _, m in ipairs(ok and lista or {}) do
    local bien, res = pcall(nk.match_signal, m.match_id, nk.json_encode(datos))
    if bien and res and res ~= "" then
      table.insert(r, { partida = m.match_id, etiqueta = m.label, res = res })
    end
  end
  return r
end

function RPC.admin_yo(context, _)
  solo_admin(context)
  return nk.json_encode({ admin = true })
end

local function jsonb(v)
  if type(v) == "string" then
    local ok, d = pcall(nk.json_decode, v)
    return ok and d or nil
  end
  return v
end

function RPC.admin_cuentas(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload ~= "" and payload or "{}")
  local texto = type(d.texto) == "string" and d.texto or ""
  local pagina = math.max(0, math.floor(tonumber(d.pagina) or 0))
  local filas = nk.sql_query([[
    SELECT u.id, u.username, u.email, u.google_id, u.create_time, u.disable_time, s.value
    FROM users u
    LEFT JOIN storage s ON s.user_id = u.id AND s.collection = $1 AND s.key = $2
    WHERE u.id <> '00000000-0000-0000-0000-000000000000'
      AND ($3 = '' OR u.username ILIKE '%' || $3 || '%' OR u.email ILIKE '%' || $3 || '%' OR u.id::text = $3)
    ORDER BY u.create_time DESC LIMIT 50 OFFSET ]] .. string.format("%d", pagina * 50), { COLECCION, CLAVE, texto })
  local r = {}
  for _, f in ipairs(filas or {}) do
    local p = jsonb(f.value) or {}
    local pr = type(p.progreso) == "table" and p.progreso or {}
    table.insert(r, { id = f.id, usuario = f.username, correo = f.email or "", google = (f.google_id or "") ~= "",
      creado = tostring(f.create_time or ""), baneado = f.disable_time ~= nil and tostring(f.disable_time) ~= ""
        and not tostring(f.disable_time):find("^1970"),
      bando = p.bando or "", raza = p.raza or "", sexo = sexo_valido(p.sexo), nivel = pr.nivel or p.nivel or 0, oro = p.oro or 0 })
  end
  return nk.json_encode({ cuentas = r, pagina = pagina })
end

function RPC.admin_cuenta(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  local id = d.id
  local cuenta = nk.account_get_id(id)
  local u = cuenta.user or {}
  local p = leer_personaje(id)
  if p then
    p.progreso = progreso_guardado(p)
    p.nivel = p.progreso.nivel
  end
  local vivo = a_partidas({ que = "leer", id = id })
  local donde = ""
  if vivo[1] then                              -- conectado: lo de la partida es lo más nuevo
    local v = nk.json_decode(vivo[1].res)
    p = v.personaje
    donde = v.en
  end
  local pend = nk.storage_read({ { collection = "mercado_pendiente", key = "oro", user_id = id } })
  return nk.json_encode({
    cuenta = { id = id, usuario = u.username, correo = cuenta.email or "", google = (u.google_id or "") ~= "",
               creado = tostring(u.create_time or ""), baneado = cuenta.disable_time ~= nil
                 and tostring(cuenta.disable_time) ~= "" and not tostring(cuenta.disable_time):find("^1970") },
    personaje = p or {}, conectado = donde,
    pendiente = pend and pend[1] and pend[1].value or {} })
end

-- Guarda lo que el panel editó (el personaje completo). Revisa que el juego lo pueda cargar.
function RPC.admin_guardar(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  local id, p = d.id, d.personaje
  if type(p) ~= "table" then error("falta el personaje") end
  if not RAZAS[p.bando] or not RAZAS[p.bando][p.raza] then error("bando o raza no válidos") end
  local pr = type(p.progreso) == "table" and p.progreso or progreso_nuevo(p.raza)
  local limpio, err = validar_progreso(pr, p.raza, { nivel = tonumber(pr.nivel) or 1, exp = tonumber(pr.exp) or 0,
    clase = pr.clase, jurada = pr.jurada, propio = pr.propio })
  if not limpio then error("el progreso no cuadra: " .. tostring(err)) end
  local nuevo = { bando = p.bando, raza = p.raza, sexo = sexo_valido(p.sexo), nivel = limpio.nivel, progreso = limpio,
                  ojos = opcion(p.ojos, OJOS_N), boca = opcion(p.boca, BOCAS_N), tonos = P.tonos(p.tonos),
                  x = tonumber(p.x), y = tonumber(p.y), z = tonumber(p.z),
                  oro = math.max(0, math.floor(tonumber(p.oro) or 0)),
                  monedas_bg = math.max(0, math.floor(tonumber(p.monedas_bg) or 0)),
                  gremio = (type(p.gremio) == "string" and p.gremio ~= "") and p.gremio or nil }
  guardar_personajes({ { user_id = id, value = nuevo } }, true)
  local vivo = a_partidas({ que = "poner", id = id, personaje = nuevo })
  return nk.json_encode({ ok = true, en_vivo = #vivo > 0, personaje = nuevo })
end

function RPC.admin_banear(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  if d.si then
    nk.users_ban_id({ d.id })
    a_partidas({ que = "echar", id = d.id })
  else
    nk.users_unban_id({ d.id })
  end
  return nk.json_encode({ ok = true })
end

function RPC.admin_echar(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  return nk.json_encode({ ok = true, echado = #a_partidas({ que = "echar", id = d.id }) > 0 })
end

function RPC.admin_borrar_personaje(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  a_partidas({ que = "echar", id = d.id, borrar = true })   -- borrar: al salir no se vuelve a guardar
  nk.storage_delete({ { collection = COLECCION, key = CLAVE, user_id = d.id } })
  return nk.json_encode({ ok = true })
end

-- Todo lo que se puede dar: equipo (con nombre, slot, rareza, nivel y razas) y cosas de la bolsa.
function RPC.admin_catalogo(context, _)
  solo_admin(context)
  local objetos, cosas = {}, {}
  local function pieza(o, origen)
    table.insert(objetos, { id = o.id, nombre = o.nombre, slot = o.slot, rareza = o.rareza, nivel = o.nivel or 1,
                            razas = o.razas or {}, origen = origen })
  end
  for _, o in ipairs((leer_json("datos/equipo.json").objetos) or {}) do pieza(o, "viejo") end
  for _, o in ipairs(FORJA.piezas or {}) do pieza(o, "forja") end
  for _, o in ipairs(BG.piezas or {}) do pieza(o, "batalla") end
  for _, c in ipairs(FORJA.materiales or {}) do table.insert(cosas, { id = c.id, nombre = c.nombre, tipo = "material" }) end
  for _, c in ipairs(FORJA.usables or {}) do table.insert(cosas, { id = c.id, nombre = c.nombre, tipo = "usable" }) end
  for _, c in ipairs(BG.usables or {}) do table.insert(cosas, { id = c.id, nombre = c.nombre, tipo = "usable" }) end
  for _, c in ipairs(FORJA.cartas or {}) do
    table.insert(cosas, { id = c.id, nombre = c.nombre, tipo = "carta", pieza = c.pieza })
  end
  local razas = {}
  for b, lista in pairs(RAZAS) do
    razas[b] = {}
    for r, _ in pairs(lista) do table.insert(razas[b], r) end
    table.sort(razas[b])
  end
  return nk.json_encode({ objetos = objetos, cosas = cosas, razas = razas, nivel_max = NIVEL_MAX,
                          pila_max = PILA_MAX, inventario_max = INVENTARIO_MAX, ranuras = RANURAS, stats = STATS })
end

function RPC.admin_mercado(context, _)
  solo_admin(context)
  local r = a_partidas({ que = "mercado" })
  return r[1] and r[1].res or nk.json_encode({ lista = {} })
end

function RPC.admin_mercado_quitar(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  return nk.json_encode({ ok = #a_partidas({ que = "mercado_quitar", id = d.id }) > 0 })
end

-- El jugador borra su cuenta (lo pide Google Play): sale del gremio, sus publicaciones salen del mercado, se le
-- echa de las partidas y se borra la cuenta con todo lo guardado. Hay que mandar { confirmar = "BORRAR" }.
function RPC.personaje_borrar(context, payload)
  local id = context.user_id
  local d = nk.json_decode(payload or "{}")
  local i = math.floor(tonumber(d.ranura) or 0)
  if i < 1 or i > RANURAS_MAX then error("ranura inválida") end
  local rr = leer_ranuras(id)
  local p = (i == rr.activa) and leer_personaje(id) or rr.otras[tostring(i)]
  if not p then error("esa ranura está vacía") end
  local nombre = nombre_de(p, id)
  if type(d.nombre) ~= "string" or string.lower(d.nombre) ~= string.lower(nombre) then
    error("Para borrarlo escribe su nombre: " .. nombre)
  end
  if p.gremio then                               -- sale de su gremio
    local g = gremio_leer(p.gremio)
    if g and g.miembros and g.miembros[id] then
      local otro = Gremios.retirar(g,id)
      if not otro then
        nk.storage_delete({ { collection = "gremios", key = string.lower(g.nombre), user_id = SISTEMA } })
      else
        gremio_guardar(g)
      end
    end
  end
  liberar_nombre(nombre)
  if i == rr.activa then
    nk.storage_delete({ { collection = COLECCION, key = CLAVE, user_id = id } })
    -- otra ranura con personaje pasa a ser la activa
    for k = 1, RANURAS_MAX do
      local o = rr.otras[tostring(k)]
      if o then
        rr.otras[tostring(k)] = nil
        rr.activa = k
        guardar_personajes({ { user_id = id, value = o } }, true)
        break
      end
    end
  else
    rr.otras[tostring(i)] = nil
  end
  guardar_ranuras(id, rr)
  nk.logger_info("personaje borrado por su dueño: " .. id .. " " .. nombre)
  return nk.json_encode({ ok = true })
end

function RPC.borrar_mi_cuenta(context, payload)
  local id = context.user_id
  if not id or id == "" then error("sin cuenta") end
  local ok, d = pcall(nk.json_decode, payload or "")
  if not ok or type(d) ~= "table" or d.confirmar ~= "BORRAR" then error("falta confirmar") end
  local per = leer_personaje(id)
  if per and per.gremio then
    local g = gremio_leer(per.gremio)
    if g and g.miembros then
      local otro = Gremios.retirar(g,id)
      if not otro then
        nk.storage_delete({ { collection = "gremios", key = string.lower(g.nombre), user_id = SISTEMA } })
      else
        gremio_guardar(g)
      end
    end
  end
  a_partidas({ que = "echar", id = id, borrar = true })
  if per then liberar_nombre(nombre_de(per, id)) end
  for _, o in pairs(leer_ranuras(id).otras) do
    if type(o) == "table" then liberar_nombre(nombre_de(o, id)) end
  end
  nk.storage_delete({ { collection = COLECCION, key = CLAVE, user_id = id },
                      { collection = COLECCION, key = CLAVE_RANURAS, user_id = id },
                      { collection = COLECCION, key = "respaldo", user_id = id },
                      { collection = COLECCION, key = "respaldo_rescate", user_id = id },
                      { collection = "mercado_pendiente", key = "oro", user_id = id },
                      { collection = "mascotas", key = "mias", user_id = id },
                      { collection = "mascotas", key = "elegida", user_id = id } })
  nk.account_delete_id(id, false)
  nk.logger_info("cuenta borrada por su dueño: " .. id)
  return nk.json_encode({ ok = true })
end

-- Mascotas de una cuenta: verlas, regalarle una o quitársela. { id, dar = "zarpamiel" } · { id, quitar = "zarpamiel" } · { id }
function RPC.admin_mascotas(context, payload)
  solo_admin(context)
  local d = nk.json_decode(payload)
  if type(d.id) ~= "string" or d.id == "" then error("falta la cuenta") end
  if d.dar or d.quitar then
    if not P.mascotas.existe(d.dar or d.quitar) then error("esa mascota no existe") end
    local bien
    if d.dar then bien = P.mascotas.dar(d.id, d.dar, "regalo") else bien = P.mascotas.quitar(d.id, d.quitar) end
    if not bien then error("no se pudo guardar; prueba de nuevo") end
    a_partidas({ que = "mascotas", id = d.id })
  end
  return nk.json_encode(P.mascotas.resumen(d.id))
end

nk.register_rpc(RPC.borrar_mi_cuenta, "borrar_mi_cuenta")
nk.register_rpc(RPC.admin_mascotas, "admin_mascotas")
nk.register_rpc(RPC.personaje_borrar, "personaje_borrar")
nk.register_rpc(RPC.admin_yo, "admin_yo")
nk.register_rpc(RPC.admin_cuentas, "admin_cuentas")
nk.register_rpc(RPC.admin_cuenta, "admin_cuenta")
nk.register_rpc(RPC.admin_guardar, "admin_guardar")
nk.register_rpc(RPC.admin_banear, "admin_banear")
nk.register_rpc(RPC.admin_echar, "admin_echar")
nk.register_rpc(RPC.admin_borrar_personaje, "admin_borrar_personaje")
nk.register_rpc(RPC.admin_catalogo, "admin_catalogo")
nk.register_rpc(RPC.admin_mercado, "admin_mercado")
nk.register_rpc(RPC.admin_mercado_quitar, "admin_mercado_quitar")

-- Señales del panel a una partida (mundo o batalla).
local function senal(dispatcher, state, datos)
  local j = datos.id and state.jugadores[datos.id]
  if datos.que == "leer" then
    if not j then return "" end
    return nk.json_encode({ en = state.bg and ("batalla " .. state.bg.modo) or "mundo", personaje = valor_guardable(j) })
  elseif datos.que == "poner" then
    if not j then return "" end
    local p = datos.personaje
    j.bando, j.raza, j.progreso = p.bando, p.raza, p.progreso
    j.sexo = sexo_valido(p.sexo)
    j.ojos, j.boca, j.tonos = opcion(p.ojos, OJOS_N), opcion(p.boca, BOCAS_N), P.tonos(p.tonos)
    j.oro, j.monedas_bg, j.gremio = p.oro, p.monedas_bg, p.gremio
    if not state.bg and p.x and p.z then           -- la posición: se le guarda; se nota al volver a entrar
      if j.casa then j.casa = { x = p.x, y = p.y, z = p.z } end
    end
    dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = j.progreso, motivo = "admin" }),
      { j.presencia })
    dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro or 0, ganado = 0 }), { j.presencia })
    dispatcher.broadcast_message(OP_BG_MONEDAS, nk.json_encode({ monedas = j.monedas_bg or 0 }), { j.presencia })
    return "ok"
  elseif datos.que == "mascotas" then            -- le dieron o le quitaron una: que lo sepa al tiro
    if not j then return "" end
    P.mascotas.entrar(dispatcher, datos.id, j)
    return "ok"
  elseif datos.que == "echar" then
    if datos.borrar and state.mercado then       -- borrar la cuenta: sus publicaciones salen del mercado
      for pid, pb in pairs(state.mercado.lista) do
        if pb.vendedor == datos.id then
          state.mercado.lista[pid] = nil
          mercado_quitar(pid)
        end
      end
    end
    if not j then return "" end
    table.insert(state.echar, j.presencia)
    if datos.borrar then                         -- fuera de la partida ya: match_leave no lo vuelve a guardar
      state.jugadores[datos.id] = nil
      if state.colas then cola_salir(state, datos.id) end
    end
    return "ok"
  elseif datos.que == "mercado" and state.mercado then
    local l = {}
    for _, pb in pairs(state.mercado.lista) do table.insert(l, pb) end
    table.sort(l, function(a, b) return (a.fecha or 0) > (b.fecha or 0) end)
    return nk.json_encode({ lista = l })
  elseif datos.que == "mercado_quitar" and state.mercado then
    local pb = state.mercado.lista[datos.id]
    if not pb then return "" end
    state.mercado.lista[datos.id] = nil
    mercado_quitar(datos.id)
    local v = state.jugadores[pb.vendedor]
    if v then                                    -- vuelve al vendedor (aunque no tenga espacio)
      v.progreso.bolsa = type(v.progreso.bolsa) == "table" and v.progreso.bolsa or {}
      entregar(v.progreso, pb)
      guardar_personajes({ { user_id = pb.vendedor, value = valor_guardable(v) } })
      progreso_al_cliente(dispatcher, v)
    else
      local per = leer_personaje(pb.vendedor)
      if per then
        per.progreso = progreso_guardado(per)
        per.progreso.bolsa = type(per.progreso.bolsa) == "table" and per.progreso.bolsa or {}
        entregar(per.progreso, pb)
        guardar_personajes({ { user_id = pb.vendedor, value = per } })
      end
    end
    return "ok"
  end
  return ""
end

local M = {}
local aventura_datos = leer_json("datos/aventura.json")
local aventura = require("aventura").crear(aventura_datos,TICKS,MONSTRUOS)
P.santuarios = require("santuarios").crear(leer_json("datos/santuarios.json"), TICKS)   -- en P: el archivo ya llega al tope de 200 locales
local fauna = require("fauna_astra").crear(INDICE, leer_json("datos/campamentos.json"),
  leer_json("datos/monstruos.json"), TICKS, aventura_datos.sucesos)
-- mascotas.lua: de quién es cada una, cuál lleva y el techo de lo que hacen (ops 86 y 87)
P.mascotas = require("mascotas").crear(leer_json("datos/mascotas.json"), TICKS, {
  fuerza = function(j) return math.max(P.ataque_max(j), poder_de(j.progreso)) end,
  vm = P.vm_de, dar_cura = P.dar_cura, golpe_pvp = P.golpe_pvp,
  modo_con_mascotas = function(modo) return ((BG.modos or {})[modo] or {}).mascotas == true end })
function P.registrar_bendicion(state, j)
  if not state.bg and not j.sede and not j.incursion and not j.santuario and j.ko == 0 then
    P.bendiciones.tocar(j, state.tick, math.floor(nk.time()/1000))
  end
end
P.curacion_dada = function(state, id, j, cantidad)
  if j.sede or j.incursion or j.santuario then return end
  fauna.curacion(state, id, j, cantidad, function(o) P.registrar_bendicion(state, o) end)
end

function P.enviar_bendicion(dispatcher, state, j, aviso, forzar)
  if not j.presencia or state.bg then return end
  local d = P.bendiciones.estado(j, state.tick, math.floor(nk.time()/1000))
  d.personaje = j.nombre
  local huella = P.huella({d.segundos, d.modo, d.activo, d.cazando, d.diarias, d.semanales,
                           d.diario_cobrado, d.semanal_cobrado, d.pendientes})
  if forzar or aviso or j.huella_bendicion ~= huella then
    j.huella_bendicion = huella
    d.aviso = aviso
    dispatcher.broadcast_message(P.OP_BENDICION_ESTADO, nk.json_encode(d), {j.presencia})
  end
end

-- Misiones y logros de caza son opcionales. Se entregan los consumibles solo si caben,
-- y el recibo de bolsa usa la misma revisión que el botín normal.
function P.premios_bendicion(dispatcher, j, ahora)
  local pr = j.progreso
  pr.bolsa = pr.bolsa or {}
  local cosas, totales = {}, {}
  for _, p in ipairs(P.bendiciones.premios(j, ahora)) do
    local id = p.objeto
    if COSAS[id] and (pr.bolsa[id] or 0) < PILA_MAX then
      pr.bolsa[id] = (pr.bolsa[id] or 0) + 1
      P.bendiciones.cobrado(j, p, ahora)
      cosas[#cosas + 1] = { id = id, n = 1 }
      totales[id] = pr.bolsa[id]
    end
  end
  if #cosas > 0 then
    j.revision_bolsa = (j.revision_bolsa or 0) + 1
    dispatcher.broadcast_message(P.OP_BOTIN, nk.json_encode({ cosas = cosas, llenas = {}, bolsa = totales,
      revision_bolsa = j.revision_bolsa }), { j.presencia })
  end
end

function P.accion_bendicion(dispatcher, state, j, d)
  if state.bg or j.sede or j.incursion or j.santuario then
    P.enviar_bendicion(dispatcher, state, j, "Las bendiciones se gestionan en el mundo", true)
    return
  end
  local ahora = math.floor(nk.time()/1000)
  local aviso
  if d.op == "modo" then
    local ok, texto = P.bendiciones.cambiar(j, d.modo, state.tick, ahora)
    if not ok then aviso = texto end
  elseif d.op == "usar" then
    if j.ko > 0 then
      P.enviar_bendicion(dispatcher, state, j, "Espera a reaparecer", true)
      return
    end
    local ok, texto = P.bendiciones.usar(j, d.id, ahora)
    aviso = texto
    if ok then
      j.revision_bolsa = (j.revision_bolsa or 0) + 1
      dispatcher.broadcast_message(P.OP_BOTIN, nk.json_encode({ cosas = {}, llenas = {},
        bolsa = { [d.id] = j.progreso.bolsa[d.id] or 0 }, revision_bolsa = j.revision_bolsa }), { j.presencia })
    end
  elseif d.op == "reclamar" then
    P.premios_bendicion(dispatcher, j, ahora)
  elseif d.op ~= "estado" then
    return
  end
  P.enviar_bendicion(dispatcher, state, j, aviso, true)
end

P.PARTY_CERCA = 40              -- bloques del monstruo: los de la party que entran al reparto de un monstruo normal

-- Monstruo compartido derrotado: experiencia y botín según el reparto (fauna_astra.repartir) y, en los normales,
-- según la party del que pegó primero. A cada uno le llega 73 {i, gen, tipo, exp, botin, ultimo, puestos}: suma esa
-- experiencia y, si botin, saca el botín del monstruo (el oro va con el botín y lo da el servidor).
function P.repartir_fauna(dispatcher, state, tipo, i, gen, reparto, f)
  local recibe = {}
  local function anotar(id)
    recibe[id] = recibe[id] or { parte = 0, botin = false }
    return recibe[id]
  end
  if reparto.rango == "minijefe" or reparto.rango == "jefe" then
    for id in pairs(reparto.exp) do anotar(id).parte = 1 end
    for id, puestos in pairs(reparto.botin) do
      local r = anotar(id)
      r.botin, r.puestos = true, puestos
    end
  elseif reparto.ganador then
    local g = reparto.ganador
    local jg = state.jugadores[g]
    local p = jg and jg.party and state.parties and state.parties[jg.party]
    local cerca = { g }
    if p then
      for _, uid in ipairs(p.miembros) do
        local o = state.jugadores[uid]
        if uid ~= g and o and not o.sede and o.ko == 0 and o.party == jg.party and o.x and o.z
            and (o.x - f.x) ^ 2 + (o.z - f.z) ^ 2 <= P.PARTY_CERCA ^ 2 then
          cerca[#cerca + 1] = uid
        end
      end
    end
    local cfg = p and P.reparto_party(p) or { exp = "individual", botin = "individual" }
    if cfg.exp == "compartida" then
      for _, uid in ipairs(cerca) do anotar(uid).parte = 1 / #cerca end
    else
      anotar(g).parte = 1
    end
    local dueno = g
    if cfg.botin == "turnos" and #cerca > 1 then
      p.turno = (p.turno or 0) + 1
      dueno = cerca[(p.turno - 1) % #cerca + 1]
    end
    local r = anotar(dueno)
    r.botin, r.puestos = true, dueno == g and reparto.botin[g] or { "party" }
  end
  P.reiniciar_al_matar(state, reparto.ultimo and state.jugadores[reparto.ultimo])
  local ahora = math.floor(nk.time()/1000)
  local premiados = {}
  for id, r in pairs(recibe) do
    local j = state.jugadores[id]
    local participante = reparto.rango == "normal" and f.part and f.part[id] ~= nil
    local bonus = j and P.bendiciones.rates(j, state.tick, ahora, participante)
    local exp = j and exp_monstruo(state, j, { monstruo = tipo }, dispatcher, r.parte, r.botin, reparto.rango, bonus)
    if exp then
      if participante then
        P.bendiciones.derrota(j, ahora)
        P.premios_bendicion(dispatcher, j, ahora)
        premiados[id] = true
      end
      dispatcher.broadcast_message(73, nk.json_encode({ i = i, gen = gen, tipo = tipo, exp = exp, botin = r.botin,
        ultimo = id == reparto.ultimo, puestos = r.puestos }), { j.presencia })
    end
  end
  -- Incluso con reparto individual, un tanque o sanador que realmente participó en la party
  -- del ganador cuenta para las metas de caza (sin alterar el reparto base de EXP/botín).
  if reparto.rango == "normal" and reparto.ganador then
    local ganador = state.jugadores[reparto.ganador]
    if ganador and ganador.party then
      for id in pairs(f.part or {}) do
        local j = state.jugadores[id]
        if not premiados[id] and j and j.ko == 0 and j.party == ganador.party and j.x and j.z
            and (j.x - f.x)^2 + (j.z - f.z)^2 <= P.PARTY_CERCA^2 then
          P.bendiciones.derrota(j, ahora)
          P.premios_bendicion(dispatcher, j, ahora)
        end
      end
    end
  end
end

function M.match_init(_, params)
  if type(params) == "table" and type(params.bg) == "string" and BG.modos and BG.modos[params.bg] then
    local st = { jugadores = {}, tick = 0, bg = bg_nuevo(params) }
    st.bg.prep_hasta = ((BG.preparacion or 10) + 5) * TICKS       -- +5 s para que alcancen a entrar
    return st, TICKS, "bg_" .. params.bg
  end
  local colas = {}
  for modo, _ in pairs(BG.modos or {}) do colas[modo] = { gatos = {}, perros = {} } end
  return { jugadores = {}, tick = 0, colas = colas, mercado = mercado_cargar(), parties = {} }, TICKS, "mundo"
end

function M.match_join_attempt(_, _, _, state, presence, _)
  if not leer_personaje(presence.user_id) then
    return state, false, "primero crea tu personaje"
  end
  if state.bg and (not state.bg.lista[presence.user_id] or state.bg.fin) then
    return state, false, "no estás en esta batalla"
  end
  return state, true
end

function M.match_join(_, dispatcher, _, state, presences)
  for _, pr in ipairs(presences) do
    local viejo = state.jugadores[pr.user_id]
    local p = nil
    if viejo and viejo.presencia and viejo.presencia.session_id ~= pr.session_id then
      -- Volvió a entrar (se le cortó la conexión) y la sesión vieja todavía no sale de la partida: lo que hay aquí
      -- es más nuevo que lo guardado, así que sigue con eso. Antes se recargaba lo guardado y, cuando por fin salía
      -- la sesión vieja, match_leave borraba al jugador de la partida: desde ahí no se guardaba nada más.
      state.echar = state.echar or {}
      table.insert(state.echar, viejo.presencia)
      viejo.presencia = pr
      viejo.sede = nil  -- La nueva conexión vuelve a las coordenadas del mundo.
      P.bendiciones.actualizar(viejo, state.tick, math.floor(nk.time()/1000), false)
      P.enviar_bendicion(dispatcher, state, viejo, nil, true)
      P.mascotas.entrar(dispatcher, pr.user_id, viejo)
      dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = viejo.progreso, motivo = "reconexion" }), { pr })
      dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = viejo.oro or 0, ganado = 0 }), { pr })
      dispatcher.broadcast_message(OP_BG_MONEDAS, nk.json_encode({ monedas = viejo.monedas_bg or 0 }), { pr })
      social_enviar(dispatcher, state, pr.user_id)
    else
      p = leer_personaje(pr.user_id)
    end
    if p then
      -- respaldo: el personaje tal como estaba al entrar (lo anterior a esta sesión)
      pcall(nk.storage_write, { { collection = COLECCION, key = "respaldo", user_id = pr.user_id, value = p,
                                  permission_read = 0, permission_write = 0 } })
      local progreso = progreso_guardado(p, pr.user_id)
      local x, y, z = p.x, p.y, p.z
      local casa = nil
      if state.bg then                       -- a la base de su bando en la arena; la del mundo se guarda aparte
        casa = { x = x, y = y, z = z }
        local b = BG.modos[state.bg.modo].bases[p.bando]
        x, y, z = b.x, b.y, b.z
      elseif fuera_de_casa(p.bando, x, z) and BASES[p.bando] then
        x, y, z = BASES[p.bando].x, BASES[p.bando].y, BASES[p.bando].z
      end
      state.jugadores[pr.user_id] = {
        presencia = pr, nombre = (type(p.nombre) == "string" and p.nombre ~= "") and p.nombre or pr.username, bando = p.bando, raza = p.raza, progreso = progreso,
        sexo = sexo_valido(p.sexo), ojos = opcion(p.ojos, OJOS_N), boca = opcion(p.boca, BOCAS_N), tonos = P.tonos(p.tonos),
        x = x, y = y, z = z, a = 0, m = false,
        vida = 0, ko = 0, enfriamiento = 0, casa = casa, monedas_bg = tonumber(p.monedas_bg) or 0,
        oro = tonumber(p.oro) or 0, gremio = p.gremio,
        bendiciones = P.bendiciones.cargar(p.bendiciones, math.floor(nk.time()/1000)),
        historia = math.max(0, math.floor(tonumber(p.historia) or 0)),     -- misiones de la historia ya cobradas
      }
      state.jugadores[pr.user_id].vida = P.vm_de(state.jugadores[pr.user_id])     -- entra con la vida llena
      state.jugadores[pr.user_id].huella = P.huella_jugador(state.jugadores[pr.user_id])
      dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = tonumber(p.oro) or 0, ganado = 0 }), { pr })
      if state.mercado then cobrar_pendiente(dispatcher, state.jugadores[pr.user_id], pr.user_id) end
      -- la party vive en la partida del mundo: si ya era de una (volvió de una batalla), sigue en ella
      if state.parties then
        for pid, pt in pairs(state.parties) do
          for _, uid in ipairs(pt.miembros) do
            if uid == pr.user_id then state.jugadores[pr.user_id].party = pid end
          end
        end
      end
      social_enviar(dispatcher, state, pr.user_id)
      if state.bg then
        dispatcher.broadcast_message(OP_BG_INICIO, nk.json_encode({ modo = state.bg.modo, bando = p.bando,
          x = x, y = y, z = z }), { pr })
      end
      dispatcher.broadcast_message(OP_BG_MONEDAS, nk.json_encode({ monedas = tonumber(p.monedas_bg) or 0 }), { pr })
      P.enviar_bendicion(dispatcher, state, state.jugadores[pr.user_id], nil, true)
      P.mascotas.entrar(dispatcher, pr.user_id, state.jugadores[pr.user_id])
    end
  end
  return state
end

valor_guardable = function(j)
  local c = j.casa or j                       -- en el Battleground se guarda la posición del mundo, no la de la arena
  return { nombre = j.nombre, bando = j.bando, raza = j.raza, sexo = sexo_valido(j.sexo),
           ojos = opcion(j.ojos, OJOS_N), boca = opcion(j.boca, BOCAS_N), tonos = P.tonos(j.tonos), nivel = j.progreso.nivel, x = c.x, y = c.y, z = c.z, progreso = j.progreso,
           monedas_bg = j.monedas_bg or 0, oro = j.oro or 0, gremio = j.gremio, historia = j.historia or 0,
    bendiciones = j.bendiciones }
end

function M.match_leave(_, _, _, state, presences)
  local lista = {}
  for _, pr in ipairs(presences) do
    local j = state.jugadores[pr.user_id]
    -- una sesión vieja que sale cuando el jugador ya volvió a entrar con otra: no se toca al jugador
    if j and j.presencia and j.presencia.session_id ~= pr.session_id then j = nil end
    if j then
      aventura.desconectar(state,pr.user_id)
      P.santuarios.desconectar(state,pr.user_id)
      table.insert(lista, { user_id = pr.user_id, value = valor_guardable(j) })
      state.jugadores[pr.user_id] = nil
      if state.colas then cola_salir(state, pr.user_id) end
      if state.bg and state.bg.banderas then
        for _, f in pairs(state.bg.banderas) do
          if f.portador == pr.user_id then f.estado, f.portador, f.desde = "suelo", nil, state.tick end
        end
      end
    end
  end
  P.guardar_seguro(lista)
  return state
end

function M.match_loop(_, dispatcher, tick, state, messages)
  state.tick = tick
  local function enviar_sede(para,d)
    dispatcher.broadcast_message(78,nk.json_encode(d),para)
  end
  local function notificar(j,d)
    dispatcher.broadcast_message(75,nk.json_encode(d),{j.presencia})
  end
  -- Una lectura y una escritura por gremio aunque todo el grupo venza a la vez.
  local avances={}
  local function publicar_avances()
    for nombre,g in pairs(avances) do
      gremio_guardar(g)
      gremio_avisar(dispatcher,state,g)
      avances[nombre]=nil
    end
  end
  local function recompensar(j,item,jefe)
    local pr=j.progreso
    local texto
    if jefe then
      if j.gremio then
        local g=avances[j.gremio] or gremio_leer(j.gremio)
        if g and g.miembros[j.presencia.user_id] then
          Gremios.victoria(g,j.presencia.user_id,math.floor(nk.time()/1000))
          avances[j.gremio]=g
        end
      end
      local tramo=math.ceil(aventura_datos.puertas[item].nivel/10)
      local rareza=math.random(5)==1 and "legendario" or "epico"
      local opciones={}
      for _,pieza in ipairs(FORJA.piezas) do
        local o=OBJETOS[pieza.id]
        if pieza.tramo==tramo and o.rareza==rareza and o.razas[P.casa(j.progreso)] then
          opciones[#opciones+1]=pieza
        end
      end
      if #opciones>0 and #pr.inventario<INVENTARIO_MAX then
        local pieza=opciones[math.random(#opciones)]
        table.insert(pr.inventario,pieza.id)
        texto=pieza.nombre
      else
        j.oro=(j.oro or 0)+100
        texto="100 de oro"
      end
    else
      pr.bolsa=pr.bolsa or {}
      if not COSAS[item] or (pr.bolsa[item] or 0)>=PILA_MAX then
        notificar(j,{aviso="Bolsa llena"})
        return false
      end
      pr.bolsa[item]=(pr.bolsa[item] or 0)+1
      texto=item
    end
    dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR,nk.json_encode({progreso=pr,motivo="aventura"}),{j.presencia})
    dispatcher.broadcast_message(OP_ORO,nk.json_encode({oro=j.oro or 0}),{j.presencia})
    notificar(j,{premio=texto})
    return true
  end
  -- Santuarios (santuarios.lua): experiencia siempre; oro, materiales y pieza si no lo sacó esta semana.
  -- Devuelve lo que ganó {exp, oro, items = {{id, n}}, pieza} para el aviso del cliente.
  local function premiar_santuario(j, p)
    local pr = j.progreso
    local r = { exp = 0, oro = 0, items = {} }
    local extra = 0
    for _, e in ipairs(efectos_puestos(pr)) do extra = extra + (tonumber(e.exp) or 0) end
    r.exp = math.floor((p.exp or 0) * (1 + extra / 100) + 0.5)
    if r.exp > 0 and sumar_exp(pr, r.exp) > 0 then
      P.guardar_seguro({ { user_id = j.presencia.user_id, value = valor_guardable(j) } })
    end
    if (p.oro or 0) > 0 then
      j.oro = (j.oro or 0) + p.oro
      r.oro = p.oro
    end
    pr.bolsa = type(pr.bolsa) == "table" and pr.bolsa or {}
    for id, n in pairs(p.items or {}) do
      if COSAS[id] then
        local antes = pr.bolsa[id] or 0
        pr.bolsa[id] = math.min(PILA_MAX, antes + n)
        if pr.bolsa[id] > antes then table.insert(r.items, { id = id, n = pr.bolsa[id] - antes }) end
      end
    end
    if p.pieza then
      local opciones = {}
      for _, pieza in ipairs(FORJA.piezas) do
        local o = OBJETOS[pieza.id]
        if o and pieza.tramo == p.pieza.tramo and o.rareza == p.pieza.rareza and o.razas[P.casa(j.progreso)] then
          opciones[#opciones + 1] = pieza
        end
      end
      if #opciones > 0 and #pr.inventario < INVENTARIO_MAX then
        local pieza = opciones[math.random(#opciones)]
        table.insert(pr.inventario, pieza.id)
        r.pieza = pieza.id
      else
        j.oro = (j.oro or 0) + 200
        r.oro = r.oro + 200
      end
    end
    dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = pr, motivo = "santuario" }), { j.presencia })
    dispatcher.broadcast_message(OP_ORO, nk.json_encode({ oro = j.oro or 0, ganado = r.oro }), { j.presencia })
    return r
  end
  local function enviar_santuario(j, d)
    dispatcher.broadcast_message(81, nk.json_encode(d), { j.presencia })
  end
  local ahora_s = math.floor(nk.time() / 1000)
  for _, msg in ipairs(messages) do
    local yo = state.jugadores[msg.sender.user_id]
    if yo and yo.presencia and yo.presencia.session_id ~= msg.sender.session_id then yo = nil end   -- sesión vieja
    local ok, datos = pcall(nk.json_decode, msg.data)
    if yo and ok and type(datos) == "table" then
      if msg.op_code==79 and not state.bg then
        if datos.op=="entrar" then publicar_avances() end
        Sede.accion(state,msg.sender.user_id,datos,gremio_leer,enviar_sede,cola_modo)
      elseif yo.sede and msg.op_code~=OP_CHAT then
        -- El mundo y el recinto nunca comparten movimiento, combate ni interacciones.
      elseif msg.op_code == OP_MOVER and yo.ko == 0 then
        if type(datos.x) == "number" and type(datos.y) == "number" and type(datos.z) == "number" then
          local valido
          if yo.santuario then valido = P.santuarios.movimiento(state, yo, datos)
          else valido = aventura.movimiento(state, yo, datos) end
          if valido then
            yo.x, yo.y, yo.z = datos.x, datos.y, datos.z
          end
          yo.a = tonumber(datos.a) or 0
          if type(datos.g) == "number" then yo.g = math.floor(datos.g) end
          if type(datos.gd) == "number" then yo.gd = math.min(1.2, math.max(0.2, datos.gd)) end
          -- forma del arma (Beagle) o elemento del golpe básico (clases de magia): los demás lo ven
          if type(datos.ma) == "string" and (P.MODOS_BEAGLE[datos.ma] or (P.GOLPE_DE[P.arbol(yo.progreso)] or {})[datos.ma]) then yo.ma = datos.ma end
          if type(datos.gx) == "number" and type(datos.gz) == "number" then yo.gx, yo.gz = datos.gx, datos.gz end
          yo.m = datos.m and true or false
          yo.iv = datos.iv == true              -- invisible: el otro bando no lo ve
          -- montura en la que va ("" = a pie): solo una que haya creado y con su nivel; los demás la ven en OP_ESTADO
          if type(datos.mo) == "string" then
            local m, pr = MONTURAS[datos.mo], yo.progreso or {}
            local suya = false
            for _, id in ipairs(pr.monturas or {}) do if id == datos.mo then suya = true end end
            if datos.mo == "" or (m and suya and (pr.nivel or 1) >= m.nivel) then yo.mo = datos.mo end
          end
          -- vuela: solo si la montura en la que va es de las que vuelan
          yo.vu = datos.vu == true and yo.mo ~= nil and MONTURAS[yo.mo] ~= nil and MONTURAS[yo.mo].vuela
          P.mascotas.mover(state, yo, datos)
        end
      elseif msg.op_code == OP_PROGRESO then
        if yo.progreso.propio then P.lo_prestado(datos, yo.progreso) end
        local limpio, motivo = validar_progreso(datos, yo.raza, { nivel = yo.progreso.nivel, exp = yo.progreso.exp,
                                                                 monturas_previas = yo.progreso.monturas or {}, clase = yo.progreso.clase,
                                                                 jurada = yo.progreso.jurada, propio = yo.progreso.propio })
        if yo.revision_bolsa and datos.revision_bolsa~=yo.revision_bolsa then
          dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR,nk.json_encode({progreso=yo.progreso,
            motivo="mercado",revision_bolsa=yo.revision_bolsa}),{yo.presencia})
        elseif limpio and not P.refinados_ok(limpio, yo.progreso) then
          nk.logger_info("progreso rechazado (" .. msg.sender.user_id .. "): refinado que el servidor no dio")
          dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = yo.progreso,
            motivo = "refinado no válido", revision_bolsa = yo.revision_bolsa }), { yo.presencia })
        elseif limpio and not P.bolsa_ok(limpio, yo.progreso) then
          nk.logger_info("progreso rechazado (" .. msg.sender.user_id .. "): bolsa con cosas que el servidor no dio")
          dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = yo.progreso,
            motivo = "botin no válido", revision_bolsa = yo.revision_bolsa }), { yo.presencia })
        elseif limpio then
          limpio.barras = yo.progreso.barras or {}      -- las barras de carta las lleva el servidor (P.soltar_botin)
          yo.progreso = limpio
        else
          nk.logger_info("progreso rechazado (" .. msg.sender.user_id .. "): " .. tostring(motivo))
          dispatcher.broadcast_message(OP_PROGRESO_SERVIDOR, nk.json_encode({ progreso = yo.progreso, motivo = motivo }),
            { yo.presencia })
        end
      elseif msg.op_code==74 and not state.bg then
        yo.aventura_activa=true
        if datos.op=="hola" then
          notificar(yo,{version=2,utc=math.floor(nk.time()/1000),sucesos=state.sucesos})
        else
          local limite=0
          if datos.op=="impacto" then
            limite=math.ceil(12*math.max(ataque_medio(yo.progreso),poder_de(yo.progreso)))
          end
          aventura.accion(state,msg.sender.user_id,datos,notificar,recompensar,limite)
        end
      elseif msg.op_code == 80 and not state.bg and type(datos.op) == "string" then
        local limite = 0
        if datos.op == "impacto" then
          limite = math.ceil(12 * math.max(ataque_medio(yo.progreso), poder_de(yo.progreso)))
        end
        P.santuarios.accion(state, msg.sender.user_id, datos, enviar_santuario, premiar_santuario, limite, ahora_s)
      elseif (msg.op_code == 70 or msg.op_code == 71 or msg.op_code == 77 or msg.op_code == 84) and not state.bg
          and not yo.incursion and not yo.santuario then
        local limite = 0
        if msg.op_code == 71 then limite = math.ceil(12 * math.max(ataque_medio(yo.progreso), poder_de(yo.progreso))) end
        if datos.m and not P.mascotas.permite(state, yo, datos.dano) then limite = 0 end      -- lo pegó su mascota
        fauna.recibir(state, msg.sender.user_id, yo, msg.op_code, datos, limite, function(tipo,i,gen,reparto,f)
          P.repartir_fauna(dispatcher, state, tipo, i, gen, reparto, f)
        end, function(o) P.registrar_bendicion(state, o) end, function(presencias, d)
          dispatcher.broadcast_message(85, nk.json_encode(d), presencias)
        end)
      elseif msg.op_code == 86 then
        P.mascotas.recibir(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_BENDICION and type(datos.op) == "string" then
        P.accion_bendicion(dispatcher, state, yo, datos)
      elseif msg.op_code == OP_EXP_MONSTRUO and not yo.cerca and type(datos.monstruo) == "string" and not state.bg then
        exp_monstruo(state, yo, datos, dispatcher)
      elseif msg.op_code == OP_REINICIAR_STATS and not state.bg then
        reiniciar_stats(dispatcher, yo)
      elseif msg.op_code == P.OP_CLASE and not state.bg then
        P.clase(dispatcher, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_PELUQUERIA and not state.bg then
        P.peluqueria(dispatcher, yo, datos)
      elseif msg.op_code == P.OP_REFINAR and not state.bg then
        P.refinar(dispatcher, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_SACAR_CARTA and not state.bg then
        P.sacar_carta(dispatcher, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_PREMIO_MISION and not state.bg then
        P.premio_mision(dispatcher, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_USAR and type(datos.id) == "string" then
        usar(state, yo, datos.id)
      elseif msg.op_code == OP_BG_COLA and state.colas and type(datos.modo) == "string" then
        cola_salir(state, msg.sender.user_id)
        local c = state.colas[datos.modo]
        local nivel = tonumber(type(yo.progreso) == "table" and yo.progreso.nivel) or 1
        if c and nivel < BG_NIVEL then
          mercado_aviso(dispatcher, yo, "El Battleground es desde el nivel " .. BG_NIVEL)
        elseif c then
          table.insert(c[yo.bando], msg.sender.user_id)
        end
        yo.avisar_cola = true
      elseif msg.op_code == OP_CHAT then
        chat(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_SOCIAL_ACCION and state.parties and type(datos.que) == "string" then
        publicar_avances()  -- no sobrescribir cambios de rango o salidas del mismo tick
        social_accion(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_MERCADO_VER and state.mercado then
        mercado_enviar(dispatcher, state, yo)
      elseif msg.op_code == OP_MERCADO_PUBLICAR and state.mercado then
        mercado_publicar(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_MERCADO_COMPRAR and state.mercado and type(datos.id) == "string" then
        mercado_comprar(dispatcher, state, msg.sender.user_id, yo, datos.id)
      elseif msg.op_code == OP_MERCADO_RETIRAR and state.mercado and type(datos.id) == "string" then
        mercado_retirar(dispatcher, state, msg.sender.user_id, yo, datos.id)
      elseif msg.op_code == OP_BG_COMPRAR and state.colas and type(datos.id) == "string" then
        comprar(dispatcher, state, msg.sender.user_id, yo, datos.id)
      elseif msg.op_code == OP_BG_CRISTAL and state.bg and type(datos.bando) == "string" then
        bg_cristal(dispatcher, state, yo, datos)
      elseif msg.op_code == OP_HABILIDAD and yo.ko == 0 and type(datos.id) == "string" then
        lanzar_habilidad(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_HABILIDAD_GOLPE and type(datos.id) == "string" then
        golpe_habilidad(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_HABILIDAD_APOYO and yo.ko == 0 and type(datos.id) == "string" then
        apoyo_habilidad(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == OP_ATACAR and yo.ko == 0 and yo.x and type(datos.objetivo) == "string" then
        if datos.e then                       -- daño que sigue al golpe (quemado, veneno, marcas, espinas...)
          P.golpe_efecto(dispatcher, state, msg.sender.user_id, yo, datos)
        elseif yo.enfriamiento <= 0 or (yo.segundo_golpe or 0) > 0 then
          P.ataque_basico(dispatcher, state, msg.sender.user_id, yo, datos)
        end
      elseif msg.op_code == P.OP_GOLPE_RESULTADO then
        P.golpe_resultado(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_CURA then
        P.cura_informada(state, yo, datos)
      elseif msg.op_code == P.OP_CUBRIR and yo.ko == 0 and type(datos.a) == "string" then
        P.cubrir(dispatcher, state, msg.sender.user_id, yo, datos)
      elseif msg.op_code == P.OP_ESTADO_PVP and yo.ko == 0 and type(datos.objetivo) == "string" then
        P.estado_pvp(dispatcher, state, msg.sender.user_id, yo, datos)
      end
    end
  end
  -- vida máxima, cura permitida, ritmo de estados y efectos, golpes sin contestar, enfriamientos y KO
  for id, j in pairs(state.jugadores) do
    if tick % TICKS == 0 or not j.vm then      -- subió de nivel, cambió de equipo...: misma fracción de vida
      local antes = j.vm
      j.vm = P.vida_max_de(j)
      if antes and antes ~= j.vm then j.vida = math.floor(j.vida * j.vm / antes + 0.5) end
    end
    j.cura_libre = math.min(0.2 * j.vm, (j.cura_libre or 0) + 0.01 * j.vm / TICKS)   -- regeneración: 1%/s
    if tick % TICKS == 0 then P.buen_amigo(state, id, j) end
    if not state.bg then
      P.bendiciones.actualizar(j, state.tick, math.floor(nk.time()/1000),
        not j.sede and not j.incursion and not j.santuario and j.ko == 0)
      if tick % TICKS == 0 then P.enviar_bendicion(dispatcher, state, j) end
    end
    j.cupo_estados = math.min(12, (j.cupo_estados or 12) + 0.8)
    j.cupo_efectos = math.min(20, (j.cupo_efectos or 20) + 1.5)
    if j.ko == 0 then P.golpes_vencidos(dispatcher, state, id, j) end
    if j.enfriamiento > 0 then
      j.enfriamiento = j.enfriamiento - 1
    end
    if j.ko > 0 then
      j.ko = j.ko - 1
      if j.ko == 0 then
        j.vida = P.vm_de(j)
        local b = BASES[j.bando] or BASES.gatos
        if state.bg then b = BG.modos[state.bg.modo].bases[j.bando] end
        if b then                               -- reaparece en la base de su bando (el cliente se pone ahí)
          j.x, j.y, j.z = b.x, b.y, b.z
        end
        dispatcher.broadcast_message(OP_REAPARECER, nk.json_encode({ objetivo = id, x = j.x, y = j.y, z = j.z }))
      end
    end
  end
  Sede.tick(state,gremio_leer,enviar_sede,rarezas_puestas,TICKS)
  -- estado de todos
  local lista = {}
  for id, j in pairs(state.jugadores) do
    if j.x and not j.sede then
      table.insert(lista, { id = id, nombre = j.nombre, bando = j.bando, raza = j.raza, clase = j.progreso.clase, sexo = j.sexo, ojos = j.ojos or 0, boca = j.boca or 0,
                            tonos = j.tonos,
                            x = j.x, y = j.y, z = j.z, a = j.a, m = j.m, vida = math.floor(j.vida), vm = P.vm_de(j), ko = j.ko > 0,
                            eq = rarezas_puestas(j.progreso), g = j.g or 0, gd = j.gd or 0.8, ma = j.ma or "",
                            gx = j.gx or j.x, gz = j.gz or j.z, mo = (j.ko > 0) and "" or (j.mo or ""),
                            iv = j.ko == 0 and j.iv == true or nil,
                            as = P.tiene_pasiva(j, "aura_serena") and P.mejora_pasiva(j, "aura_serena") or nil,
                            pt = not j.iv and j.pt or nil, pe = not j.iv and j.pt and j.pe or nil,      -- su mascota y contra quién pelea
                            vu = j.ko == 0 and j.vu == true })
    end
  end
  if #lista > 0 then
    dispatcher.broadcast_message(OP_ESTADO, nk.json_encode(lista))
  end
  publicar_avances()
  aventura.tick(state,notificar,math.floor(nk.time()/1000))
  P.santuarios.tick(state, enviar_santuario)
  fauna.actualizar(state, function(j,datos)
    dispatcher.broadcast_message(72, nk.json_encode(datos), {j.presencia})
  end)
  if state.bg and not bg_tick(dispatcher, state, tick) then
    local g = {}
    for id, j in pairs(state.jugadores) do table.insert(g, { user_id = id, value = valor_guardable(j) }) end
    P.guardar_seguro(g)
    return nil                                  -- se cierra la partida del Battleground
  end
  if state.colas and tick % TICKS == 0 then
    colas_tick(dispatcher, state)
  end
  if state.echar and #state.echar > 0 then       -- el panel echó a alguien (o lo baneó)
    dispatcher.match_kick(state.echar)
    state.echar = {}
  end
  -- guardar: cada 10 s todos (también la posición) y, cada segundo, al que ganó o cambió algo desde el último
  -- guardado (experiencia, un ítem, oro, equipo, puntos...). Lo que pasa dentro del mismo segundo va en una escritura.
  if tick % TICKS_GUARDAR == 0 or tick % TICKS == 0 then
    local todos = tick % TICKS_GUARDAR == 0
    local g, huellas = {}, {}
    for id, j in pairs(state.jugadores) do
      local h = P.huella_jugador(j)
      if todos or h ~= j.huella then
        table.insert(g, { user_id = id, value = valor_guardable(j) })
        huellas[id] = h
      end
    end
    if #g > 0 and P.guardar_seguro(g) then
      for id, h in pairs(huellas) do
        if state.jugadores[id] then state.jugadores[id].huella = h end
      end
    end
  end
  return state
end

-- Nakama se apaga o se reinicia (docker compose restart, actualizar el servidor): se guarda a todos antes de cerrar.
-- Solo se llama si Nakama tiene tiempo de gracia (--shutdown_grace_sec en docker-compose*.yml).
function M.match_terminate(_, _, _, state, _)
  local g = {}
  for id, j in pairs(state.jugadores or {}) do
    table.insert(g, { user_id = id, value = valor_guardable(j) })
  end
  P.guardar_seguro(g)
  return state
end

function M.match_signal(_, dispatcher, _, state, data)
  local ok, datos = pcall(nk.json_decode, data or "")
  if not ok or type(datos) ~= "table" then
    return state, ""
  end
  state.echar = state.echar or {}
  return state, senal(dispatcher, state, datos)
end

return M
