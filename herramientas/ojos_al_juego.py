"""ojos_al_juego.py: pasa al juego los modelos de ojos que cada uno elige para su personaje. Correrlo después de maine_coon_juego.py y de maine_coon_hembra_juego.py (y del de cada raza nueva).

    python3 herramientas/ojos_al_juego.py [raza]     # todas las razas de RAZAS, o esa

Por cada raza, en arte3d/vivos/<raza>/:
  modelo.glb  los ojos de siempre dejan de dibujarse con el cuerpo: sus triángulos pasan al final de cuerpo_N y la cuenta termina antes. No se borran, así que se puede correr mil veces.
  ojos.glb    una malla por modelo y por distancia, ojos_<id>_0 (cerca), _1 y _2 (lejos), sobre el mismo esqueleto. «siempre» son los que traía el cuerpo.
  ojos.glb trae también cicatriz_<id>_0, para la raza con una que cruza el párpado: con cada modelo va pegada al suyo.
  datos.json  tonos.mirada: la lista para elegir, {n nombre, v mallas, en qué malla se cambia por cuál y lo que el juego hace distinto con ellos}; a la raza que no tenía colores de ojos se los agrega.
El servidor guarda el número: los modelos nuevos van al final de la lista de su raza y ninguno cambia de lugar.

Para una raza nueva: su fila en RAZAS con la lista de ids. Cada id sale de TALLADOS, en ojos_tallados.py (la calidad que pidió wAr).
Para un perro: dict(R=.126, lista=PERROS, perro=True, trae='grande', pelo=(sus colores)). La lista y su orden salen de ojos_perro.ORDEN. trae: el de la lista que ya
viene en el cuerpo (el Golden, los Globo); sin él, los seis salen de ojos_perro.py y los del cuerpo van primero, como «Los de siempre». El que no ha elegido lleva el número 0, el primero de la lista.
cejas: para la raza que las trae como manchas de pelo en la frente, cuánto se levantan con los párpados que suben más que el suyo.
distinto: lo que cada ojo de botón lleva distinto en esa raza (ojos_perro.talla, de=), por lado. tonos: el color de fábrica de cada iris, si no son los dos iguales, y su nombre en la lista
(el Husky siberiano: uno celeste y uno miel). pelo_talla: el del párpado de los tallados, si no es el mismo que el de los de botón.
aparte=True: la raza que no trae los ojos cosidos al cuerpo sino en mallas suyas, ojos_siempre_0, _1 y _2 de su modelo.glb (el Mastín tibetano). Pasan a ojos.glb y salen de modelo.glb. Solo numpy."""
import json, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'ojos_boceto')]
from vivo_glb import Vivo, VIVOS, cicatriz
import ojos_tallados as T, ojos_perro as OP
GATOS = ('cachorro', 'gota', 'luna', 'eclipse', 'canica'); PERROS = OP.ORDEN
PELO_MASTIN = tuple(T.rgb(h) for h in ('#80492b', '#6f3d22', '#5c321b', '#a85f2c', '#d1823c'))      # chocolate, el borde canela y, abajo, color fuego
RAZAS = {'gato_maine_coon': dict(R=.152, lista=GATOS), 'gato_maine_coon_hembra': dict(R=.160, lista=GATOS, pestanas=True),
         'perro_mastin_tibetano': dict(R=.150, lista=('grande', 'cachorro', 'luna', 'eclipse', 'sol', 'clasico'), perro=True, trae='grande', aparte=True, pelo=PELO_MASTIN, cejas=.034),      # parte con Globo: son los que aprobó el usuario
         'perro_golden_retriever': dict(R=.126, lista=('grande', 'cachorro', 'luna', 'eclipse', 'sol', 'clasico'), perro=True, trae='grande', aparte=True, pelo=OP.PELO),      # los de ojos_perro.py se dibujaron sobre él: son sus mismos colores
         'perro_rottweiler': dict(R=.106, lista=('clasico', 'grande', 'cachorro', 'luna', 'eclipse', 'sol'), perro=True, trae='clasico', aparte=True, hunde=.0045, funda=lambda *a: __import__('rottweiler').ensancha(*a), pelo=tuple(T.rgb(h) for h in ('#3a3840', '#2a282e', '#1f1d22', '#73717b', '#c86b27'))),      # parte con el botón clásico y la fragua adentro. Párpados negros, y abajo color fuego
         'perro_golden_retriever_hembra': dict(R=.120, lista=('sol', 'cachorro', 'luna', 'eclipse', 'clasico', 'grande'), perro=True, trae='sol', aparte=True, pelo=tuple(T.rgb(h) for h in ('#ffe2a6', '#fbcd84', '#eeb161', '#d28e45', '#ffe8b8')))}      # ella parte con Brillo de sol. Sus pestañas son del cuerpo: van con cualquiera
HUSKY_BOTON, HUSKY_TALLA = ((1.0, 1.0, 1.0), (0.8963, 0.9131, 0.956), (0.6514, 0.7011, 0.8228), (0.3864, 0.4452, 0.5776), (0.8963, 0.9131, 0.956)), ((0.402, 0.4564, 0.5647), (0.2122, 0.2582, 0.3564), (0.1095, 0.1384, 0.2086), (0.0561, 0.0723, 0.117), (0.8963, 0.9131, 0.956))      # su cara blanca, y el gris de arriba
REFLEJO_HUSKY = {'D': ((0.1121, 0.2934, 0.3959), (0.2717, 0.5838, 0.7484)), 'I': ((0.2601, 0.1517, 0.0702), (0.5838, 0.3886, 0.1897))}
CELESTE = ((.86, .98, 1.0), (.38, .74, .96), (.10, .30, .58))
def _reflejo(a, b): return ((-13, 17, .0152, a, 'Fijo'), (-17, 11.5, .0166, b, 'Fijo'))      # el color del fondo de los ojos de botón del Husky: celeste en uno, miel en el otro (husky_siberiano_vivo.REFLEJOS)
RAZAS['perro_husky_siberiano'] = dict(R=.110, lista=('clasico', 'luna', 'cachorro', 'eclipse', 'sol', 'grande'), perro=True, trae='clasico', aparte=True, pelo=HUSKY_BOTON, pelo_talla=HUSKY_TALLA,
    tonos=('Uno de cada color', {'D': CELESTE, 'I': OP.MIEL}), distinto={l: {n: dict(Rb=r, reflejo=_reflejo(*q)) for n, r in dict(clasico=.108, sol=.112, grande=.120).items()} for l, q in REFLEJO_HUSKY.items()})
LABRADOR_BOTON, REFLEJO_LABRADOR = ((0.3058, 0.1342, 0.058), (0.2195, 0.0802, 0.0331), (0.1329, 0.0437, 0.0194), (0.0782, 0.0242, 0.011), (0.5647, 0.2961, 0.1329)), ((0.3656, 0.2375, 0.1121), (0.7084, 0.501, 0.2601))      # chocolate; y la miel del fondo (labrador_luna_vivo.REFLEJO)
RAZAS['perro_labrador'] = dict(R=.120, lista=('clasico', 'luna', 'cachorro', 'eclipse', 'sol', 'grande'), perro=True, trae='clasico', aparte=True, pelo=LABRADOR_BOTON,
    distinto={l: {n: dict(Rb=r, reflejo=_reflejo(*REFLEJO_LABRADOR)) for n, r in dict(clasico=.116, sol=.116, grande=.124).items()} for l in 'DI'})
COLORES_DE = 'gato_maine_coon'                                  # de dónde copia los colores de ojos la raza que no trae los suyos
IRIS = {'D': 3, 'I': 4}

def uv2(cl, t=0.0, som=1.0): return [0.0, float(round(min(1, max(0, t))*255) | round(min(255, max(0, som*127.5))) << 8 | cl << 16)] if cl else [0.0, 0.0]
def planas(P, I, N):
    """Las normales de caras planas que se movieron, del mismo lado que antes."""
    o = np.zeros_like(P); q = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); q *= np.where((q*N[I].sum(1)).sum(1) < 0, -1, 1)[:, None]; [np.add.at(o, I[:, k], q) for k in range(3)]; w = np.linalg.norm(o, axis=1, keepdims=True); return np.where(w > 1e-12, o/np.maximum(w, 1e-12), N)
class Malla:
    """Lo que se va juntando de una malla: puntos, normales, color, hueso y UV2."""
    def __init__(s): s.P, s.N, s.C, s.J, s.W, s.U, s.I = [], [], [], [], [], [], []
    def pon(s, P, N, C, hueso, U):
        b = len(s.P); k = len(P); s.P += list(P); s.N += list(N); s.C += list(C); s.J += [(hueso, 0, 0, 0)]*k; s.W += [(1.0, 0, 0, 0)]*k; s.U += list(U); s.I += [(b, b + a, b + a + 1) for a in range(1, k - 1)]
    def copia(s, v, nombre, tri, U=None, mueve=None):
        """Triángulos de una malla que ya existe, tal cual."""
        P, C, J, W, I = v.malla(nombre); N, U2 = v.extra(nombre); I = I[tri]; u, inv = np.unique(I, return_inverse=True); b = len(s.P); Pu = P[u] if mueve is None else mueve(P[u]); s.P += list(Pu); s.N += list(N[u] if mueve is None else planas(Pu, inv.reshape(-1, 3), N[u])); s.C += list(C[u]); s.J += [tuple(q) for q in J[u]]; s.W += [tuple(q) for q in W[u]]; s.U += list((U2 if U is None else U)[u]); s.I += [tuple(q) for q in inv.reshape(-1, 3) + b]

def de_siempre(v, k, R):
    """Los ojos que traía el cuerpo. En la raza sin colores para elegir, se anota qué caras son del iris y de qué tono, para que también se puedan pintar."""
    m, nombre = Malla(), f'cuerpo_{k}'; suyo = v.del_ojo(nombre); P, C, J, W, I = v.malla(nombre); _, U = v.extra(nombre); U = U.copy()
    if not U.any():
        A = [np.array(q) for q in T.AMBAR]; tt = np.linspace(0, 1, 21); tabla = np.array([T.interpola(T.AMBAR, t) for t in tt]); cen = {l: v.ojo(l)[0] for l in 'DI'}
        for tr in I[suyo]:
            c = C[tr[0]]; d = np.abs(tabla - c[:3]).max(1); i = int(d.argmin()); l = min('DI', key=lambda q: np.linalg.norm(P[tr].mean(0) - cen[q])); iris = (c[3] < .45 and d[i] < .05) or (k == 2 and np.abs(c[:3]*255 - (255, 196, 48)).max() < 4)
            if iris: U[tr] = uv2(IRIS[l], tt[i])
    m.copia(v, nombre, suyo, U); return m, suyo

def todo(v, nombre): m = Malla(); m.copia(v, nombre, np.ones(len(v.malla(nombre)[4]), bool)); return m, None

def de_modelo(v, nombre, k, q, w=None):
    """Un modelo de ojos para una distancia: sus caras, y de los de siempre el párpado (corrido a su arco), el de abajo y los de contento, un poco más afuera para que tapen la pupila."""
    m = Malla(); w = w or v; cu = f"{'ojos_siempre' if q.get('aparte') else 'cuerpo'}_{min(k, 1)}"; P, C, J, W, I = w.malla(cu); suyo = np.ones(len(I), bool) if q.get('aparte') else v.del_ojo(cu); jo = J[np.arange(len(P)), W.argmax(1)][I[:, 0]]; R, e, ella = q['R'], v.datos['escala'], q.get('pestanas', False); perro = q.get('perro', False)
    for l, sg in (('D', 1), ('I', -1)):
        c, n, la, ar = v.ojo(l)
        if k == 2: lejos(m, v, nombre, l, sg, c, n, la, ar, R, e, ella, perro, q.get('tonos', (0, {}))[1].get(l, OP.MIEL)); continue
        for f in OP.ojo(nombre, sg, c, n, la, ar, R, e, q.get('tonos', (0, {}))[1].get(l, OP.MIEL), q.get('pelo_talla', q.get('pelo', OP.PELO)) if 'Rb' not in OP.PERROS[nombre] else q.get('pelo', OP.PELO), q.get('distinto', {}).get(l, {}).get(nombre)) if perro else T.ojo(nombre, sg, c, n, la, ar, R, e, ella=ella):
            X = f['P'] if not (q.get('hunde') and f['h'] == 'Pupila' and min(f['col']) > .97) else [c + (x - c)*(1 - q['hunde']/R) for x in f['P']]; K_ = len(X); X = q['funda'](X, c, n, sg) if q.get('funda') and f['h'] == 'Parpado' else X;      # hunde: los brillos más pegados al globo, para que no asomen sobre un párpado oscuro
            no = np.cross(X[1] - X[0], X[2] - X[0]) + (np.cross(X[2] - X[0], X[3] - X[0]) if K_ > 3 else 0); no = no/max(1e-12, np.linalg.norm(no)); s_ = 1 if no @ f['n'] >= 0 else -1; m.pon(X[::s_], [no*s_]*K_, [(*f['col'], f['a'])]*K_, v.hueso[f['h'] if f['h'] == 'Cabeza' else f['h'] + l], [uv2(IRIS[l] if f['cl'] == 3 else 0, f['t'], f['som'])]*K_)
        for h, mueve in (('Parpado', lambda X: T.corre_parpado(X, nombre, sg, c, n, la, ar, ella)), ('ParpadoB', None), ('Feliz', lambda X: c + (X - c)*1.12), ('Sueno', lambda X: c + (X - c)*1.12))[perro:]:
            if h + l in v.hueso: m.copia(w, cu, suyo & (jo == v.hueso[h + l]), mueve=mueve)
        if q.get('cejas'):                                         # las manchas de la frente son sus cejas: el párpado de estos sube más y las tapaba. Van otra vez, por encima
            Pc, _, Jc, Wc, Ic = v.malla(f'cuerpo_{min(k, 1)}'); m.copia(v, f'cuerpo_{min(k, 1)}', Jc[np.arange(len(Pc)), Wc.argmax(1)][Ic[:, 0]] == v.hueso['Ceja' + l], mueve=lambda X: X + (X - c)/np.linalg.norm(X - c, axis=1)[:, None]*q['cejas']*e)
    return m

def lejos(m, v, nombre, l, sg, c, n, la, ar, R, e, ella, perro=False, miel=OP.MIEL):
    """De lejos el ojo son unos pocos triángulos: el contorno oscuro, el color y el brillo. Va fijo en la cabeza."""
    d = lambda x, y: n*np.cos(np.radians(x))*np.cos(np.radians(y)) + la*np.sin(np.radians(x))*np.cos(np.radians(y)) + ar*np.sin(np.radians(y)); h = v.hueso['Cabeza']; ne, bl = (.055, .036, .042), (1.0, 1, 1)
    def mancha(C_, r, col, a=1.0, cl=0, t=0.0, som=1.0):
        C_ = np.array(C_, float); ce = C_.mean(0); B = [c + d(*p)*R*e*r for p in C_]; M = c + d(*ce)*R*e*(r + .03); K_ = len(B); so = np.broadcast_to(np.asarray(som, float), K_ + 1); tt = np.broadcast_to(np.asarray(t, float), K_ + 1)
        co = [(*(T.interpola(miel if perro else T.AMBAR, a_)*b_ if cl else col), a) for a_, b_ in zip(tt, so)]; U = [uv2(cl, a_, b_) for a_, b_ in zip(tt, so)]
        for i in range(K_):
            j = (i + 1) % K_; X = [B[i], B[j], M]; k = [i, j, K_]; q = np.cross(X[1] - X[0], X[2] - X[0]) @ n
            if q < 0: X, k = X[::-1], k[::-1]
            m.pon(X, [n]*3, [co[z] for z in k], h, [U[z] for z in k])
    I_ = IRIS[l]; q = OP.PERROS[nombre] if perro else T.TALLADOS[nombre]['ella' if ella else 'el']; g = T.Talla(1, c/e, n, la*sg, ar, R, ella, q); (q if perro else T.TALLADOS[nombre])['hace'](g); F = g.C[::max(1, round(len(g.C)/8))]*(sg, 1); ce = F.mean(0); a_, (x0, y0) = q['achica'], g.cen
    g_ = lambda f: ce + (F - ce)*f; me = lambda r: 1 + (r - 1)*.5 - (1 - q['mete'])*.6; ov = lambda x, y, a, b, N=8: [((x0 + x*a_)*sg + np.cos(z)*a*a_, y0 + (y + np.sin(z)*b)*a_) for z in np.arange(N)*2*np.pi/N + np.pi/N]      # x hacia la oreja; con *sg, del mismo lado en los dos
    mancha(g_(1.12), me(.98), ne); color = lambda C_, r, t=.4, s=1.0: mancha(C_, me(r), ne, .4, I_, t, s); luz = lambda *z: mancha(ov(*z), me(1.18), bl, .5)
    if 'Rb' in q:                                              # de botón: negro, con su brillo
        if nombre == 'sol': mancha(ov(0, -15, 16, 7), me(1.04), (.30, .17, .08), .4)
        luz(8*sg, 10, 7.5, 8, 6)
    elif nombre == 'luna': color(ov(0, -15, 20, 7), 1.04, .15); luz(8*sg, 4.5, 6.5, 9.5, 6)
    elif nombre == 'gota': color(ov(0, -19.5, 17, 5.5), 1.04, .35); luz(5.5*sg, 4.5, 7, 9, 6)
    elif nombre == 'canica': color(g_(.96), 1.03, .25); mancha(ov(0, 0, 6.5, 22, 6), me(1.08), ne); luz(11*sg, 11, 7, 6, 6)
    else: color(g_(.94 if nombre == 'cachorro' else .97), 1.03, .45 if nombre == 'cachorro' else .3); mancha(ov(-1, 0, 21, 22) if nombre == 'cachorro' else ov(0, 0, 20.5, 20), me(1.08), ne); luz(7.5*sg, 10, 7.5, 8.5, 6)

def su_cicatriz(v, nombre, m, ella):
    """La cicatriz que cruza el párpado, puesta sobre el de este modelo (m). None en la raza que no la trae."""
    if not any(q['name'] == 'var_cicatriz_0' for q in v.j['meshes']): return None
    P, J, I = np.array(m.P), np.array(m.J)[:, 0], np.array(m.I); X = cicatriz(v, {l: P[I[J[I[:, 0]] == v.hueso['Parpado' + l]]] for l in 'DI'}, lambda l, q: T.corre_parpado(q, nombre, 1 if l == 'D' else -1, *v.ojo(l), ella))
    o = Malla(); I = v.malla('var_cicatriz_0')[4]; u = np.unique(I); o.copia(v, 'var_cicatriz_0', np.ones(len(I), bool), mueve=lambda _: X[u]); return o

def escribe(v, mallas, sal):
    """El .glb con el mismo esqueleto y solo estas mallas."""
    j = v.j; N = j['nodes']; hu = [i for i, x in enumerate(N) if 'mesh' not in x]; nuevo = {a: i for i, a in enumerate(hu)}; nodos = []; bl, vistas, accs, mm = bytearray(), [], [], []
    for i in hu: x = dict(N[i]); h = [nuevo[q] for q in x.pop('children', []) if q in nuevo]; nodos.append({**x, **({'children': h} if h else {})})
    def pon(a, tipo, ct, destino=None, norm=False, lim=False):
        a = np.ascontiguousarray(a); bl.extend(b'\0'*(-len(bl) % 4)); vistas.append({'buffer': 0, 'byteOffset': len(bl), 'byteLength': a.nbytes, **({'target': destino} if destino else {})}); bl.extend(a.tobytes()); accs.append({'bufferView': len(vistas) - 1, 'componentType': ct, 'count': len(a) if a.ndim > 1 else a.size, 'type': tipo, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if lim else {})}); return len(accs) - 1
    ibm = pon(v.acc(v.sk['inverseBindMatrices']).astype(np.float32).reshape(-1, 16), 'MAT4', 5126)
    for nom, m in mallas:
        N_ = np.array(m.N, np.float32); N_ /= np.maximum(1e-9, np.linalg.norm(N_, axis=1, keepdims=True)); W = np.round(np.array(m.W)*255).astype(int); W[np.arange(len(W)), W.argmax(1)] += 255 - W.sum(1); b8 = lambda a: np.clip(np.round(np.array(a)*255), 0, 255).astype(np.uint8)
        at = {'POSITION': pon(np.array(m.P, np.float32), 'VEC3', 5126, 34962, lim=True), 'NORMAL': pon(N_, 'VEC3', 5126, 34962), 'COLOR_0': pon(b8(m.C), 'VEC4', 5121, 34962, norm=True), 'JOINTS_0': pon(np.array(m.J, np.uint8), 'VEC4', 5121, 34962), 'WEIGHTS_0': pon(W.astype(np.uint8), 'VEC4', 5121, 34962, norm=True), 'TEXCOORD_1': pon(np.array(m.U, np.float32), 'VEC2', 5126, 34962)}
        mm.append({'name': nom, 'primitives': [{'attributes': at, 'indices': pon(np.array(m.I, np.uint32).reshape(-1), 'SCALAR', 5125, 34963), 'material': 0}]}); nodos.append({'name': nom, 'mesh': len(mm) - 1, 'skin': 0})
    sk = j['skins'][0]; raices = [nuevo[q] for q in j['scenes'][0]['nodes'] if q in nuevo]; bl.extend(b'\0'*(-len(bl) % 4))
    g = {'asset': {'version': '2.0', 'generator': 'feralwars'}, 'scene': 0, 'scenes': [{'nodes': raices + list(range(len(hu), len(nodos)))}], 'nodes': nodos, 'skins': [{'joints': [nuevo[q] for q in sk['joints']], 'inverseBindMatrices': ibm, **({'skeleton': nuevo[sk['skeleton']]} if 'skeleton' in sk else {})}], 'materials': j['materials'][:1], 'meshes': mm, 'accessors': accs, 'bufferViews': vistas, 'buffers': [{'byteLength': len(bl)}]}
    t = json.dumps(g, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); open(sal, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(t) + len(bl)) + struct.pack('<II', len(t), 0x4e4f534a) + t + struct.pack('<II', len(bl), 0x004e4942) + bytes(bl))

def quita_del_cuerpo(v, suyos):
    """Los triángulos de los ojos, al final de cuerpo_N y fuera de la cuenta."""
    B = bytearray(v.B)
    for k, suyo in enumerate(suyos):
        p = next(m for m in v.j['meshes'] if m['name'] == f'cuerpo_{k}')['primitives'][0]; a = v.j['accessors'][p['indices']]; w = v.j['bufferViews'][a['bufferView']]; I = v.malla(f'cuerpo_{k}')[4]; T = {5125: np.uint32, 5123: np.uint16}[a['componentType']]; o = w.get('byteOffset', 0) + a.get('byteOffset', 0); n = np.concatenate([I[~suyo], I[suyo]]).astype(T).tobytes(); B[o:o + len(n)] = n; a['count'] = int((~suyo).sum()*3); a['extras'] = {'con_ojos': int(len(I)*3)}
    t = json.dumps(v.j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); open(os.path.join(VIVOS, v.raza, 'modelo.glb'), 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(t) + len(B)) + struct.pack('<II', len(t), 0x4e4f534a) + t + struct.pack('<II', len(B), 0x004e4942) + bytes(B))

def aparte(raza):
    """De dónde salen sus ojos cuando van en mallas suyas: del modelo.glb recién hecho o, si ya se pasaron, de ojos.glb."""
    v = Vivo(raza); return v if any(m['name'] == 'ojos_siempre_0' for m in v.j['meshes']) else Vivo(raza, 'ojos.glb')
def saca_mallas(v, empieza):
    """Esas mallas fuera de modelo.glb, con todo lo que ocupaban."""
    j = v.j; N = j['nodes']; fuera = {i for i, x in enumerate(N) if 'mesh' in x and j['meshes'][x['mesh']]['name'].startswith(empieza)}
    if not fuera: return
    quedan = [i for i in range(len(N)) if i not in fuera]; nn = {a: i for i, a in enumerate(quedan)}; me = [i for i, m in enumerate(j['meshes']) if not m['name'].startswith(empieza)]; nm = {a: i for i, a in enumerate(me)}; g = json.loads(json.dumps(j)); g['nodes'] = []
    for i in quedan:
        x = dict(N[i]); h = [nn[k] for k in x.pop('children', []) if k in nn]
        if 'mesh' in x: x['mesh'] = nm[x['mesh']]
        g['nodes'].append({**x, **({'children': h} if h else {})})
    g['meshes'] = [g['meshes'][i] for i in me]; g['scenes'] = [{**z, 'nodes': [nn[k] for k in z['nodes'] if k in nn]} for z in j['scenes']]; ac, vi = {}, {}
    def a(i): return ac.setdefault(i, len(ac))
    for m in g['meshes']:
        for p in m['primitives']: p['attributes'] = {k: a(x) for k, x in p['attributes'].items()}; p.update({'indices': a(p['indices'])} if 'indices' in p else {})
    for sk in g.get('skins', []):
        sk['joints'] = [nn[k] for k in sk['joints']]; sk['inverseBindMatrices'] = a(sk['inverseBindMatrices'])
        if 'skeleton' in sk: sk['skeleton'] = nn[sk['skeleton']]
    for an in g.get('animations', []):
        for sa in an['samplers']: sa['input'], sa['output'] = a(sa['input']), a(sa['output'])
        for ca in an['channels']: ca['target']['node'] = nn[ca['target']['node']]
    g['accessors'] = [dict(j['accessors'][i]) for i in ac]; bl = bytearray()
    for x in g['accessors']: x['bufferView'] = vi.setdefault(x['bufferView'], len(vi))
    g['bufferViews'] = []
    for i in vi: w = dict(j['bufferViews'][i]); o = w.get('byteOffset', 0); bl.extend(b'\0'*(-len(bl) % 4)); w['byteOffset'] = len(bl); bl.extend(v.B[o:o + w['byteLength']]); g['bufferViews'].append(w)
    bl.extend(b'\0'*(-len(bl) % 4)); g['buffers'] = [{'byteLength': len(bl)}]; t = json.dumps(g, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4)
    open(os.path.join(VIVOS, v.raza, 'modelo.glb'), 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(t) + len(bl)) + struct.pack('<II', len(t), 0x4e4f534a) + t + struct.pack('<II', len(bl), 0x004e4942) + bytes(bl))

def para_elegir(lista, ella, cicatriz_, perro=False, trae=None, R=None, distinto={}):
    """tonos.mirada: el orden es el número que guarda el servidor. trae: el de la lista que ya viene en el cuerpo (en los perros, uno de botón); sin él, los del cuerpo van primero como «Los de siempre»."""
    o = [] if trae else [dict(n='Los de siempre', v=['ojos_siempre'])]
    for q in lista:
        if q == trae: o.append(dict(n=OP.PERROS[q]['n'], v=['ojos_siempre'])); continue
        d = OP.PERROS[q] if perro else T.TALLADOS[q]; o.append(dict(n=d['n'], v=['ojos_' + q], cierra=OP.cierra(q, R, distinto.get('D', {}).get(q, {}).get('Rb')) if perro else d['cierra'], **{k: d[k] for k in ('mira', 'abulta', 'tope')}, baja=list((d if perro else d['ella' if ella else 'el'])['baja']), **({'en': {'var_cicatriz': 'cicatriz_' + q}} if cicatriz_ else {})))
    return o

def pasa(raza):
    q = RAZAS[raza]; v = Vivo(raza); nuevos = [n for n in q['lista'] if n != q.get('trae')]; w = aparte(raza) if q.get('aparte') else None; S = [todo(w, f'ojos_siempre_{k}') if w else de_siempre(v, k, q['R']) for k in range(3)]; mallas = [(f'ojos_siempre_{k}', S[k][0]) for k in range(3)] + [(f'ojos_{n}_{k}', de_modelo(v, n, k, q, w)) for n in nuevos for k in range(3)]; ella = q.get('pestanas', False); C = [(f'cicatriz_{n}_0', su_cicatriz(v, n, dict(mallas)[f'ojos_{n}_0'], ella)) for n in nuevos]; C = [x for x in C if x[1]]; mallas += C; escribe(v, mallas, os.path.join(VIVOS, raza, 'ojos.glb')); saca_mallas(v, 'ojos_siempre_') if w else quita_del_cuerpo(v, [x[1] for x in S]); f = os.path.join(VIVOS, raza, 'datos.json'); D = json.load(open(f)); Q = D.setdefault('tonos', {})
    if 'ojo' not in Q: Q['ojo'] = json.load(open(os.path.join(VIVOS, COLORES_DE, 'datos.json')))['tonos']['ojo']; Q['ojo'] = ([dict(n=q['tonos'][0], c=[list(z) for l in 'DI' for z in q['tonos'][1][l]], muestra=[list(q['tonos'][1][l][1]) for l in 'DI'])] if 'tonos' in q else []) + ([dict(n='Miel', c=[list(z) for z in OP.MIEL]*2, muestra=[list(OP.MIEL[1])]*2)] if q.get('perro') else []) + Q['ojo']      # el de fábrica va primero
    Q['mirada'] = para_elegir(q['lista'], ella, bool(C), q.get('perro', False), q.get('trae'), q['R'], q.get('distinto', {})); json.dump(D, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print(raza, {n: len(m.I) for n, m in mallas}, '%d KB' % (os.path.getsize(os.path.join(VIVOS, raza, 'ojos.glb'))//1024))
if __name__ == '__main__': [pasa(r) for r in sys.argv[1:] or RAZAS]
