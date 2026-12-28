"""Seis clientes Godot y el match_loop real sobre WebSocket local, sin cuentas externas."""
import asyncio
import base64
import json
import os

from pathlib import Path
import shutil
import subprocess
import tempfile
import websockets

# Retardo por sentido, sin bloquear el reloj ni a los demás clientes.
RETARDO = float(os.environ.get("RED_MS", "0")) / 1000

def literal(x):
    if isinstance(x, dict):
        return '{'+','.join('['+literal(k)+']='+literal(v) for k,v in x.items())+'}'
    if isinstance(x,list):
        return '{'+','.join(map(literal,x))+'}'
    return 'nil' if x is None else json.dumps(x,ensure_ascii=False)

class Partida:
    def __init__(self, proceso):
        self.proceso = proceso
        self.clientes = {}

    def enviar(self, mensaje):
        print(mensaje, file=self.proceso.stdin, flush=True)
        while True:
            linea = self.proceso.stdout.readline().strip()
            if linea == 'end':
                break
            if not linea.startswith('>'):
                raise RuntimeError(linea)
            uid,op,d = linea[1:].split(' ',2)
            paquete = {'match_data':{'match_id':'pruebas','op_code':op,
                       'data':base64.b64encode(d.encode()).decode()}}
            for nombre,ws in self.clientes.items():
                if uid in ('*',nombre):
                    asyncio.get_running_loop().call_later(RETARDO, websockets.broadcast, [ws], json.dumps(paquete))

    async def conectar(self, ws):
        uid = ws.request.path.strip('/')
        if uid not in ('ana','bea','cami','dani','ema','fe') or uid in self.clientes:
            return
        self.clientes[uid] = ws
        try:
            async for mensaje in ws:
                x = json.loads(mensaje)
                if 'match_join' in x:
                    self.enviar('join '+uid)
                    await ws.send(json.dumps({'cid':x['cid'],'match':{'match_id':'pruebas'}}))
                elif 'match_leave' in x:
                    break
                elif 'match_data_send' in x:
                    datos = x['match_data_send']
                    d = json.loads(base64.b64decode(datos['data']))
                    claves = 'op i version que nombre x y z gen seq dano expedicion gremio revision recurso cantidad'.split()
                    campos = [str(d.get(k,'-')) or '-' for k in claves]
                    if all(len(v.split())==1 and v.strip()==v for v in campos):
                        asyncio.get_running_loop().call_later(RETARDO, self.entregar, uid, ws, f"message {uid} {int(datos['op_code'])} "+' '.join(campos))
        except websockets.ConnectionClosed:
            pass
        finally:
            self.clientes.pop(uid)
            self.enviar('leave '+uid)

    def entregar(self, uid, ws, mensaje):
        if self.clientes.get(uid) is ws:
            self.enviar(mensaje)

    async def ejecutar(self):
        async with websockets.serve(self.conectar,'127.0.0.1',37561):
            juego = await asyncio.create_subprocess_exec('godot','--headless','--max-fps','90',
                'res://pruebas/red_local.tscn',stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT)
            try:
                salida = asyncio.create_task(juego.communicate())
                for _ in range(700):
                    if salida.done():
                        break
                    self.enviar('tick')
                    await asyncio.sleep(0.1)
                if not salida.done():
                    raise TimeoutError('Godot')
                log = salida.result()[0].decode()
                print(log)
                if juego.returncode or 'RED LOCAL OK' not in log or 'ERROR:' in log:
                    raise RuntimeError('Prueba incompleta')
            finally:
                if juego.returncode is None:
                    juego.kill()
                    await juego.wait()

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path('juego/datos')
        archivos = [raiz/(k+'.json') for k in 'aventura battleground bendiciones campamentos equipo forja habilidades historia mascotas mercado monstruos santuarios mundo/indice'.split()]
        datos = {f.relative_to('juego').as_posix():json.loads(f.read_text(encoding='utf8')) for f in archivos}
        destino = Path(tmp)/'datos.lua'
        destino.write_text('return '+literal(datos), encoding='utf8')
        with subprocess.Popen([shutil.which('lua') or 'texlua','pruebas/partida_local.lua',str(destino)],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proceso:
            try:
                asyncio.run(Partida(proceso).ejecutar())
            finally:
                proceso.stdin.close()
                proceso.terminate()
