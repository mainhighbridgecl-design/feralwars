"""ojos_al_juego.py: pasa al juego los modelos de ojos que cada uno elige para su personaje. Correrlo después de maine_coon_juego.py y de maine_coon_hembra_juego.py (y del de cada raza nueva).

    python3 herramientas/ojos_al_juego.py            # todas las razas de RAZAS
    python3 herramientas/ojos_al_juego.py revisa     # solo revisa que lo guardado calce

Por cada raza, en arte3d/vivos/<raza>/:
  modelo.glb  los ojos de siempre dejan de dibujarse con el cuerpo: sus triángulos pasan al final de cuerpo_N y la cuenta termina antes. No se borran, así que se puede correr mil veces.
  ojos.glb    una malla por modelo y por distancia, ojos_<id>_0 (cerca), _1 y _2 (lejos), sobre el mismo esqueleto. «siempre» son los que traía el cuerpo.
  datos.json  tonos.mirada: la lista para elegir, {n nombre, v mallas y lo que el juego hace distinto con ellos}; a la raza que no tenía colores de ojos se los agrega.
El servidor guarda el número: los modelos nuevos van al final de la lista de su raza y ninguno cambia de lugar.

Para una raza nueva: su fila en RAZAS con la lista de ids, y de dónde sale cada uno (HACEN). Los perros van con los de botón. Solo numpy."""
import json, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'ojos_boceto')]
from vivo_glb import Vivo, VIVOS, piel_de
import ojos_gato as O, ojos_vidrio as Z
GATOS = ('luna', 'eclipse', 'gota_b', 'canica', 'mimoso', 'almendra', 'alto', 'sonador')
RAZAS = {'gato_maine_coon': dict(R=.152, lista=GATOS), 'gato_maine_coon_hembra': dict(R=.160, lista=GATOS, pestanas=True)}
COLORES_DE = 'gato_maine_coon'                                  # de dónde copia los colores de ojos la raza que no trae los suyos
IRIS = {'D': 3, 'I': 4}; NIVELES = ((1.0, 36), (.5, 24))

def uv2(cl, t=0.0, som=1.0): return [0.0, float(round(min(1, max(0, t))*255) | round(min(255, max(0, som*127.5))) << 8 | cl << 16)] if cl else [0.0, 0.0]
class Malla:
    """Lo que se va juntando de una malla: puntos, normales, color, hueso y UV2."""
    def __init__(s): s.P, s.N, s.C, s.J, s.W, s.U, s.I = [], [], [], [], [], [], []
    def pon(s, P, N, C, hueso, U):
        b = len(s.P); k = len(P); s.P += list(P); s.N += list(N); s.C += list(C); s.J += [(hueso, 0, 0, 0)]*k; s.W += [(1.0, 0, 0, 0)]*k; s.U += list(U); s.I += [(b, b + a, b + a + 1) for a in range(1, k - 1)]
    def copia(s, v, nombre, tri, U=None, mueve=None):
        """Triángulos de una malla que ya existe, tal cual."""
        P, C, J, W, I = v.malla(nombre); N, U2 = v.extra(nombre); I = I[tri]; u, inv = np.unique(I, return_inverse=True); b = len(s.P); Pu = P[u] if mueve is None else mueve(P[u]); s.P += list(Pu); s.N += list(N[u]); s.C += list(C[u]); s.J += [tuple(q) for q in J[u]]; s.W += [tuple(q) for q in W[u]]; s.U += list((U2 if U is None else U)[u]); s.I += [tuple(q) for q in inv.reshape(-1, 3) + b]

def de_siempre(v, k, R):
    """Los ojos que traía el cuerpo. En la raza sin colores para elegir, se anota qué caras son del iris y de qué tono, para que también se puedan pintar."""
    m, nombre = Malla(), f'cuerpo_{k}'; suyo = v.del_ojo(nombre); P, C, J, W, I = v.malla(nombre); _, U = v.extra(nombre); U = U.copy()
    if not U.any():
        A = [np.array(q) for q in O.AMBAR]; tt = np.linspace(0, 1, 21); tabla = np.array([O.interpola(O.AMBAR, t) for t in tt]); cen = {l: v.ojo(l)[0] for l in 'DI'}
        for tr in I[suyo]:
            c = C[tr[0]]; d = np.abs(tabla - c[:3]).max(1); i = int(d.argmin()); l = min('DI', key=lambda q: np.linalg.norm(P[tr].mean(0) - cen[q])); iris = (c[3] < .45 and d[i] < .05) or (k == 2 and np.abs(c[:3]*255 - (255, 196, 48)).max() < 4)
            if iris: U[tr] = uv2(IRIS[l], tt[i])
    m.copia(v, nombre, suyo, U); return m, suyo

def de_modelo(v, nombre, k, q):
    """Un modelo de ojos para una distancia."""
    m = Malla(); fino, puntos = NIVELES[min(k, 1)]; cu = f'cuerpo_{min(k, 1)}'; P, C, J, W, I = v.malla(cu); _, U2 = v.extra(cu); suyo = v.del_ojo(cu); jo = J[np.arange(len(P)), W.argmax(1)][I[:, 0]]; e = v.datos['escala']; vidrio = nombre in Z.VIDRIO; ella = q.get('pestanas', False)
    for l, sg in (('D', 1), ('I', -1)):
        c, n, la, ar = v.ojo(l)
        if k == 2: lejos(m, v, nombre, l, sg, c, n, la, ar, q['R'], e); continue
        if vidrio: g = Z.Ojo(sg, c, n, la, ar, q['R'], e, Z.AMBAR, piel_de(v, l), {**Z.VIDRIO[nombre], 'puntos': puntos}, ella); g.fino = fino; g.prepara(); Z.VIDRIO[nombre]['hace'](g); g.parpado(); hunde = (1 - Z.HUNDE)*(v.reposo[v.hueso['PupilaG' + l]][:3, 3] - c)
        else: g = O.ojo(nombre, sg, c, n, la, ar, q['R'], e, O.AMBAR, ella, fino); hunde = 0
        viejo = np.nonzero(suyo & (jo == v.hueso['Parpado' + l]))[0]; bajo = np.nonzero(suyo & (jo == v.hueso['ParpadoB' + l]))[0]; me = P[I[viejo]].mean(1) - c; col = C[I[viejo][:, 0]][:, :3]; al = np.degrees(np.arctan2(me @ ar, me @ n)); claro = col.max(1) > .22; ex = np.abs(me @ la)/np.linalg.norm(me, axis=1)
        arriba = viejo[claro & (al > 45)]; arriba = arriba if len(arriba) else viejo[claro]; or_ = viejo[claro & (al < 48) & (ex < .45)]; lum = lambda t: C[I[t][:, 0]][:, :3].max(1); medio = lambda t, f: t[np.argsort(lum(t))[int((len(t) - 1)*f)]]; piel = medio(arriba, .6 if not vidrio else .5); orilla = medio(or_, 0) if len(or_) else piel; cb = bajo[lum(bajo) > .4]; clara = medio(cb if len(cb) else bajo, .5)
        for f in g.caras:
            X = f['P'] + (hunde if f['h'] == 'PupilaG' else 0); K_ = len(X); som = np.broadcast_to(np.asarray(f['som'], float), K_); t = np.broadcast_to(np.asarray(f['t'], float), K_); colr = np.asarray(f['col'], float); colr = np.repeat(colr[None], K_, 0) if colr.ndim == 1 else colr; nor = np.cross(X[1] - X[0], X[2] - X[0]) + (np.cross(X[2] - X[0], X[3] - X[0]) if K_ > 3 else 0); s_ = 1 if nor @ (f['P'].mean(0) - c) >= 0 else -1; nor = nor/max(1e-12, np.linalg.norm(nor))*s_; cl = f['cl']
            if cl in (1, 5):                                    # pelo: el color y los datos del párpado que tenía, así cambia con el pelaje y con el modelo de las rayas
                o = clara if cl == 5 else (orilla if not vidrio and f['fila'] < 6 else piel); base, u0 = C[I[o][0]][:3], U2[I[o][0]]; d = int(u0[1] + .5); colr = np.clip(base*som[:, None], 0, 1); U = [[u0[0], float(d & ~(255 << 8) | min(255, round((d >> 8 & 255)*x)) << 8)] if d >> 16 & 7 else [0.0, 0.0] for x in som]
            else: U = [uv2(IRIS[l] if cl == 3 else 0, a, b) for a, b in zip(t, som)]
            N = [nor]*K_ if not f.get('liso') else [z/np.linalg.norm(z) for z in f['P'] - c]; r = slice(None, None, s_); m.pon(X[r], N[r], [(*z, f['a']) for z in colr][r], v.hueso[f['h'] if f['h'] == 'Cabeza' else f['h'] + l], U[r])
        for h in ('Feliz',) if vidrio else ('ParpadoB', 'Feliz'):
            if any(f['h'] == h for f in g.caras): continue
            m.copia(v, cu, suyo & (jo == v.hueso[h + l]), mueve=(lambda X: c + (X - c)*1.022) if h == 'Feliz' else None)
    return m

def lejos(m, v, nombre, l, sg, c, n, la, ar, R, e):
    """De lejos el ojo son unos pocos triángulos: el contorno oscuro, el color y el brillo. Va fijo en la cabeza."""
    d = lambda x, y: n*np.cos(np.radians(x))*np.cos(np.radians(y)) + la*np.sin(np.radians(x))*np.cos(np.radians(y)) + ar*np.sin(np.radians(y)); h = v.hueso['Cabeza']; ne, bl = (.055, .036, .042), (1.0, 1, 1)
    def mancha(C_, r, col, a=1.0, cl=0, t=0.0, som=1.0):
        C_ = np.array(C_, float); ce = C_.mean(0); B = [c + d(*p)*R*e*r for p in C_]; M = c + d(*ce)*R*e*(r + .03); K_ = len(B); so = np.broadcast_to(np.asarray(som, float), K_ + 1); tt = np.broadcast_to(np.asarray(t, float), K_ + 1)
        co = [(*(O.interpola(O.AMBAR, a_)*b_ if cl else col), a) for a_, b_ in zip(tt, so)]; U = [uv2(cl, a_, b_) for a_, b_ in zip(tt, so)]
        for i in range(K_):
            j = (i + 1) % K_; T = [B[i], B[j], M]; k = [i, j, K_]; q = np.cross(T[1] - T[0], T[2] - T[0]) @ n
            if q < 0: T, k = T[::-1], k[::-1]
            m.pon(T, [n]*3, [co[z] for z in k], h, [U[z] for z in k])
    I_ = IRIS[l]; ov = lambda x, y, a, b, N=8: [(x*sg + np.cos(q)*a, y + np.sin(q)*b) for q in np.arange(N)*2*np.pi/N + np.pi/N]
    if nombre in Z.VIDRIO:
        q = Z.VIDRIO[nombre]; g = Z.Ojo(1, c, n, la, ar, R, e, Z.AMBAR, lambda x, y: .8, {**q, 'puntos': 8}, False); F = np.array([(x*sg, y) for x, y in g.C]); ce = F.mean(0); lo, hi = F[:, 1].min(), F[:, 1].max(); vv = (np.append(F[:, 1], ce[1]) - lo)/(hi - lo); osc = nombre in ('mimoso', 'alto')
        mancha(ce + (F - ce)*1.10, .93, ne); mancha(ce + (F - ce)*.96, .97, ne, .42, I_, np.clip(vv*1.2, 0, 1), np.clip(1.05 - vv*(1.6 if osc else .75), .12, 1))
        if not osc: mancha(ov(0, ce[1], 13, 15), 1.0, ne)
        mancha(ov(-5*sg, ce[1] + 9, 7.5, 8.5, 6), 1.06, bl, .5); return
    q = O.OJOS[nombre]; F = [(x, y) for x, y in O.Globo(dict(q), sg, c, n, la, ar, R, e).borde(0, 10)]; ce = np.mean(F, 0); F = np.array(F); g_ = lambda f: ce + (F - ce)*f
    if nombre in ('luna', 'gota_b'): mancha(g_(1.04), 1.02, ne); mancha(ov(ce[0]*sg, -15, 17, 8), 1.04, ne, .4, I_, .4, .95); mancha(ov(4*sg if nombre == 'luna' else 5*sg, 7, 8, 9, 6), 1.08, bl, .5)
    elif nombre == 'eclipse': mancha(g_(1.08), 1.0, ne); mancha(g_(.97), 1.03, ne, .4, I_, .35); mancha(ov(-1.5, .5, 20, 21), 1.06, ne); mancha(ov(6*sg, 10, 7, 7, 6), 1.12, bl, .5)
    else: mancha(g_(1.08), 1.0, ne); mancha(g_(.98), 1.03, ne, .4, I_, .4); mancha(ov(-2, 0, 7.5, 22, 6), 1.06, ne); mancha(ov(8*sg, 11, 7, 7, 6), 1.12, bl, .5)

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

def para_elegir(lista):
    """tonos.mirada: el orden es el número que guarda el servidor."""
    o = [dict(n='Los de siempre', v=['ojos_siempre'])]
    for q in lista: o.append(dict(n=Z.VIDRIO[q]['n'], v=['ojos_' + q], cierra=round(1.05*Z.CIERRA, 3), mira=Z.MIRA, mete=Z.METE, asoma=list(Z.ASOMA), hunde=Z.HUNDE) if q in Z.VIDRIO else dict(n=O.OJOS[q]['n'], v=['ojos_' + q], cierra=O.OJOS[q]['cierra'], mira=O.OJOS[q]['mira']))
    return o

def pasa(raza):
    q = RAZAS[raza]; v = Vivo(raza); S = [de_siempre(v, k, q['R']) for k in range(3)]; mallas = [(f'ojos_siempre_{k}', S[k][0]) for k in range(3)] + [(f'ojos_{n}_{k}', de_modelo(v, n, k, q)) for n in q['lista'] for k in range(3)]; escribe(v, mallas, os.path.join(VIVOS, raza, 'ojos.glb')); quita_del_cuerpo(v, [x[1] for x in S]); f = os.path.join(VIVOS, raza, 'datos.json'); D = json.load(open(f)); T = D.setdefault('tonos', {})
    if 'ojo' not in T: T['ojo'] = json.load(open(os.path.join(VIVOS, COLORES_DE, 'datos.json')))['tonos']['ojo']
    T['mirada'] = para_elegir(q['lista']); json.dump(D, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print(raza, {n: len(m.I) for n, m in mallas}, '%d KB' % (os.path.getsize(os.path.join(VIVOS, raza, 'ojos.glb'))//1024))
if __name__ == '__main__': [pasa(r) for r in RAZAS]
