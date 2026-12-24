"""Las mascotas de punta a punta: el cliente de verdad (juego3d/red/red_astra.gd) contra la partida de verdad (servidor/modulos/gatos_vs_perros.lua),
hablando por un WebSocket en esta máquina, sin cuentas ni servidor de afuera.   python3 pruebas/red_mascotas.py [ruta de godot]
Necesita lupa y websockets (pip). La parte de Godot es pruebas/red_mascotas.gd."""
import asyncio, base64, json, os, sys, tempfile
from pathlib import Path
import lupa.lua54 as L
import websockets
RAIZ = Path(__file__).resolve().parent.parent; PUERTO = 37562

ARRANQUE = """
local json_a_lua, lua_a_json, manda, catalogo, guardado = ...
local versiones, RPCS = 0, {}
local function llave(q) return q.collection .. "/" .. q.key .. "/" .. (q.user_id or "") end
package.loaded.nakama = {
  json_decode = json_a_lua, json_encode = lua_a_json, time = function() return 600000 end,
  register_rpc = function(f, n) RPCS[n] = f end, logger_error = error, logger_info = function() end, logger_warn = function() end,
  file_read = catalogo, storage_list = function() return {} end, storage_delete = function() end,
  storage_read = function(rs)
    local r = {}
    for _, q in ipairs(rs) do
      local v = guardado[llave(q)]
      if v then r[#r + 1] = { collection = q.collection, key = q.key, user_id = q.user_id, value = json_a_lua(v.json), version = v.version } end
    end
    return r
  end,
  storage_write = function(rs)
    for _, w in ipairs(rs) do versiones = versiones + 1 guardado[llave(w)] = { json = lua_a_json(w.value), version = "v" .. versiones } end
  end }
package.path = "servidor/modulos/?.lua;" .. package.path
local game = require("gatos_vs_perros")
local st, tick, cola = game.match_init({}, {}), 0, {}
local function pr(id) return { user_id = id, username = id, session_id = id } end
local D = { broadcast_message = function(op, d, para)
  if para then for _, p in ipairs(para) do manda(p.user_id, op, d) end else manda("*", op, d) end end, match_kick = function() end }
package.loaded.nakama.match_list = function() return { { match_id = "pruebas", label = "mundo" } } end
package.loaded.nakama.match_signal = function(_, d) local s, r = game.match_signal({}, D, tick, st, d) st = s return r end
return {
  entra = function(id) st = game.match_join({}, D, tick, st, { pr(id) }) end,
  sale = function(id) st = game.match_leave({}, D, tick, st, { pr(id) }) end,
  mensaje = function(id, op, d) cola[#cola + 1] = { sender = pr(id), op_code = op, data = d } end,
  tick = function() tick = tick + 1 local l = cola cola = {} st = game.match_loop({}, D, tick, st, l) end,
  panel = function(d) return RPCS.admin_mascotas({}, d) end,
  grupo = function(a, b) st.jugadores[a].party, st.jugadores[b].party = 1, 1 st.parties = { [1] = { lider = a, miembros = { a, b }, nombres = { [a] = a, [b] = b } } } end,
}
"""


class Partida:
    def __init__(self):
        self.clientes = {}; self.antes = {}; self.lua = L.LuaRuntime(unpack_returned_tuples=True)
        datos = {k.relative_to(RAIZ/'juego').as_posix(): k.read_text('utf8') for k in list((RAIZ/'juego/datos').glob('*.json')) + [RAIZ/'juego/datos/mundo/indice.json']}
        self.guardado = self.lua.table()
        for i, (id, bando, raza) in enumerate((('ana', 'gatos', 'gato_maine_coon'), ('bea', 'gatos', 'gato_maine_coon'), ('tom', 'perros', 'perro_rottweiler'))):
            p = {'nombre': id, 'bando': bando, 'raza': raza, 'sexo': 'macho', 'nivel': 30, 'oro': 0, 'x': 900 + 2*i, 'y': 10, 'z': 300,
                 'progreso': {'nivel': 30, 'exp': 0, 'puntos_stat': 0, 'stats': {'fuerza': 20, 'vitalidad': 9}, 'puntos_habilidad': 30, 'rangos': {}, 'activas': [''] * 4, 'pasivas': [''] * 2,
                              'equipo': {}, 'inventario': [], 'bolsa': {}}}
            self.guardado['personajes/actual/' + id] = self.lua.table(json=json.dumps(p), version='p')
        f = self.lua.eval('function(texto, ...) return assert(load(texto))(...) end')
        self.g = f(ARRANQUE, lambda s: self.a_lua(json.loads(s)) if isinstance(s, str) else s, lambda t: json.dumps(self.de_lua(t), ensure_ascii=False), self.manda, lambda r: datos[r], self.guardado)

    def a_lua(self, x):
        if isinstance(x, dict): return self.lua.table_from({k: self.a_lua(v) for k, v in x.items()})
        if isinstance(x, list): return self.lua.table_from([self.a_lua(v) for v in x])
        return x

    def de_lua(self, t):                                      # como Nakama: una tabla vacía sale como {} y no como []
        if L.lua_type(t) != 'table': return t
        n = len(t); c = dict(t.items())
        return [self.de_lua(t[i + 1]) for i in range(n)] if n and len(c) == n else {str(k): self.de_lua(v) for k, v in c.items()}

    def manda(self, a, op, d):
        m = json.dumps({'match_data': {'match_id': 'pruebas', 'op_code': str(op), 'data': base64.b64encode(d.encode()).decode()}})
        for id, ws in self.clientes.items():
            if a in ('*', id): self.cola.put_nowait((ws, m))

    async def reparte(self):
        while True:
            ws, m = await self.cola.get()
            try: await ws.send(m)
            except websockets.ConnectionClosed: pass

    async def conectar(self, ws):
        id = ws.request.path.strip('/')
        try:
            async for t in ws:
                x = json.loads(t)
                if 'match_join' in x:                          # la respuesta y lo que manda match_join salen pegados, como en el servidor
                    self.cola.put_nowait((ws, json.dumps({'cid': x['cid'], 'match': {'match_id': 'pruebas'}}))); self.clientes[id] = ws; self.g.entra(id)
                elif 'match_data_send' in x:
                    d = x['match_data_send']; self.g.mensaje(id, int(d['op_code']), base64.b64decode(d['data']).decode())
                elif 'rpc' in x:                               # el panel de administrador y armar grupo, a mano, para la prueba
                    p = json.loads(x['rpc']['payload'])
                    if x['rpc']['id'] == 'grupo': self.g.grupo(p['a'], p['b'])
                    else: self.g.panel(json.dumps(p))
        except websockets.ConnectionClosed: pass
        finally:
            if self.clientes.pop(id, None): self.g.sale(id)

    async def corre(self, godot):
        self.cola = asyncio.Queue(); r = asyncio.create_task(self.reparte())
        async with websockets.serve(self.conectar, '127.0.0.1', PUERTO):
            j = await asyncio.create_subprocess_exec(godot, '--headless', '--max-fps', '60', 'res://pruebas/red_mascotas.tscn', cwd=os.environ.get('JUEGO', RAIZ), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
            s = asyncio.create_task(j.communicate())
            for _ in range(900):
                if s.done(): break
                self.g.tick(); await asyncio.sleep(.1)
            if not s.done(): j.kill()
            t = (await s)[0].decode(); print('\n'.join(q for q in t.splitlines() if q.startswith('  ') or 'ERROR' in q or 'MASCOTAS' in q)); r.cancel()
            return 'RED MASCOTAS OK' in t and 'SCRIPT ERROR' not in t


if __name__ == '__main__':
    os.chdir(RAIZ); sys.exit(0 if asyncio.run(Partida().corre(sys.argv[1] if len(sys.argv) > 1 else 'godot')) else 1)
