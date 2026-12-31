"""La Pantera y el Tigre Muay Thai para el juego: escribe arte3d/monstruos/pantera_muay_thai/modelo.glb y arte3d/monstruos/tigre_muay_thai/modelo.glb.

    python3 herramientas/muay_thai_juego.py pantera|tigre [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

Cada uno trae tres mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico en la pantalla). El fuego y los relámpagos no van en el
modelo: los dibuja juego3d/combate/muay_thai_fx.gd. Se diseñan en pantera.py y tigre.py; sus animaciones salen de *_clips.py, *_ataques.py y desafio_clips.py. Los mueve
juego3d/combate/muay_thai.gd con las tablas de muay_thai_tecnicas.py. Se escriben de tamaño 1: el juego los agranda con "escala". Las marcas rojas del piso
no van en el modelo: las pinta el juego.
"""
import json, os, pickle, struct, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = os.path.dirname(AQUI)
import numpy as np
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Mareado_loop='Aturdido_loop')          # como los busca criatura_comun.gd
NO_VAN = ('Derrotado_loop', 'Se_levanta')          # el caído se borra
N_ENTERA, N_MEDIA, N_BAJA, N_FX = 46000, 15000, 5800, 21000
def _lados(d): return {f'{n}{l}': v for n, v in d.items() for l in 'DI'}
CARA = dict(Cabeza=1.35, Mandibula=1.3, Nariz=1.4, Lengua=1.0, Falta=1.6, Mongkhon=1.1, Pincel=.7, **_lados(dict(Globo=1.5, Pupila=2.2, Parpado=1.5, Bajo=1.2, Ceja=1.5, Gruno=1.2, Sonrisa=1.0, Risa=.8, Equis=.8, Mareo=.8, Paz=.8, Aprieta=1.0, Destello=.8, Oreja=1.1)), **{f'Oreja{l}{k}': 1.1 for l in 'DI' for k in (0, 1)})
CUERPO = _lados(dict(Mano=.9, Dedos=.9, Antebrazo=.95))
SOGAS = ('Antebrazo', 'Canilla', 'Mano', 'Pincel', 'Mongkhon', 'Guirnalda', 'Trofeos', 'Collar', 'Borla', 'Punta', 'Cinta', 'Ramo')          # soga enrollada y colgajos: de lejos se rehacen por volumen
CHICO = [f'{n}{l}' for n in ('Sonrisa', 'Risa', 'Equis', 'Mareo', 'Paz', 'Aprieta', 'Destello', 'Bigotes', 'Yemas') for l in 'DI'] + ['Lengua']
FX = dict(FxCara=.75, FxRugido=.9, FxFel=.8, FxZarpa=.8, FxSalpica=.55, FxRemolino=.7, FxCorona=.7, FxMaestro=.9, FxEnso=.8)
def _guardado(quien, que, f):
    """Con GUARDA=carpeta deja a mano lo que más tarda, para volver a escribir el modelo sin repetirlo."""
    d = os.environ.get('GUARDA'); r = d and os.path.join(d, f'{quien}_{que}.pkl')
    if r and os.path.exists(r): return pickle.load(open(r, 'rb'))
    x = f(); r and pickle.dump(x, open(r, 'wb'), 4); return x
def _ejes(ruta, m, orden):
    """Los huesos de estos dos tienen ejes propios (blando.py) y escribir_juego los supone derechos: sin esto las canillas salen apuntando para arriba."""
    d = open(ruta, 'rb').read(); lj = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + lj]); b = bytearray(d); a = g['accessors'][g['skins'][0]['inverseBindMatrices']]; ini = 28 + lj + g['bufferViews'][a['bufferView']]['byteOffset']
    for i, n in enumerate(orden):
        if n not in m.ejes: continue
        G = np.asarray(m.ejes[n], float); A = np.eye(4); A[:3, :3] = G.T; A[:3, 3] = -G.T @ np.asarray(m.piezas[n]['pivote'], float); b[ini + 64*i:ini + 64*(i + 1)] = A.T.astype(np.float32).tobytes()
    open(ruta, 'wb').write(bytes(b))
def _escondidas(m, fuera):
    C_ = m.clips; m.clips = [(n, T, lambda t, f=f: {k: dict(q, r=np.asarray(q['r'], float) @ m.ejes[k].T) if k in m.ejes and 'r' in q else q for k, q in f(t).items()}, fps) for n, T, f, fps in C_]
    m.sacar_escondidas(fuera=fuera, por_clip=4, vistas=14); m.clips = C_; return {n: q['caras'] for n, q in m.piezas.items()}
def escribe(quien, ruta=None, solo=None):
    t0 = time.time(); C = __import__(quien); V = __import__(quien + '_vivo'); m = C.construir(True); Q = _guardado(quien, 'clips', lambda: V.hornear(m, solo)) if solo is None else V.hornear(m, solo)
    for n in NO_VAN: Q.pop(n, None)
    V.poner(m, {NOMBRES.get(n, n): q for n, q in Q.items()}); fx = [n for n in m.orden if n.startswith('Fx')]; print('horneado', len(m.clips), round(time.time() - t0), 's', flush=True)
    usan, vistas = {}, set()
    for n, T, f, fps in m.clips:
        v = set()
        for k in range(int(round(T*fps)) + 1):
            c = f(k/fps); v |= {q for q in fx if q in c and float(np.max(np.abs(np.asarray(c[q].get('s', 1.0), float)))) > .05}
        vistas |= v; usan[n.replace('_loop', '')] = sorted(v)
    if solo is None:
        # la piel que se dobla no entra en la cuenta: se la mediría tiesa, y se llevaría los codos y las rodillas
        caras = _guardado(quien, 'caras', lambda: _escondidas(m, fx + list(m.blandas)))
        for n, c in caras.items(): m.piezas[n]['caras'] = c
        print('caras que se ven', sum(len(c) for n, c in caras.items() if n not in fx), round(time.time() - t0), 's', flush=True)
    else: vistas = set(fx)
    ruta = ruta or os.path.join(RAIZ, 'arte3d/monstruos', quien + '_muay_thai', 'modelo.glb'); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    carne = {n: (1.7 if n in ('Tronco', 'PieD', 'PieI') or n.startswith(('PielPierna', 'PielBrazo', 'PielCola')) else 1.2) for n in m.orden if n in m.blandas or n.startswith(('Pie', 'Brazo', 'Dedos'))}          # primero el cuerpo: las sogas se comían sus triángulos
    soga = {n: .55 for n in m.orden if n.startswith(SOGAS)}; toscas = tuple(n for n in m.orden if n.startswith(SOGAS))
    entera = {**CARA, **CUERPO}; media = {**CARA, **carne, **soga, **{n: 0 for n in ('Lengua',)}}; baja = {**CARA, **carne, **soga, **{n: 0 for n in CHICO}, **{n: 0 for n in m.orden if n.startswith('Hebra')}}
    peso = {n: next((w for k, w in FX.items() if n.startswith(k)), 1.0) for n in vistas}
    suelto = lambda n: (.012, .0010, .010) if n.startswith(('Fx', 'Luz', 'Cola', 'Cinta', 'Pano', 'Lazo', 'Ruedo', 'Hebra', 'Ramo', 'Borla')) else (.004, .0004, .004)
    print(m.escribir_juego(ruta, fuera=[n for n in fx if n not in vistas], sueltas=sorted(vistas), entera=(N_ENTERA, entera), niveles=[('PielMedia', N_MEDIA, media, 60, True, toscas), ('PielBaja', N_BAJA, baja, 90, True, toscas)], ralear=suelto, efectos=(N_FX, peso, 60) if vistas else None))
    _ejes(ruta, m, [n for n in m.orden if n not in fx or n in vistas])
    json.dump(dict(con_efectos=[n for n, v in usan.items() if v], efectos=usan), open(f'/tmp/{quien}_efectos.json', 'w'), ensure_ascii=False); print(os.path.getsize(ruta)//1024, 'KB', 'con efectos', [n for n, v in usan.items() if v], round(time.time() - t0), 's')
if __name__ == '__main__':
    a = sys.argv[1:]; escribe(a[0], a[1] if len(a) > 1 else None, set(a[2].split(',')) if len(a) > 2 else None)
