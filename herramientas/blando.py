"""Modelos de prismas.py con huesos ORIENTADOS: para cuerpos sin huesos de verdad (caracoles, babosas, tentáculos) que se estiran y se encogen.

En prismas.py los huesos nacen todos derechos, así que solo se puede estirar a lo largo de x, y o z. Acá cada hueso puede tener sus propios ejes
(m.ejes[nombre] = matriz con los ejes por columnas) y se estira a lo largo de cualquiera de ellos: un cuello inclinado se alarga sin aplastarse.

    m = Blando("Caracol"); m.ejes["Cuello3"] = marco3(d)        # la columna 1 es «a lo largo»
    m.escribir("x.glb", piel=True, sueltas=[...])               # igual que siempre; la pose da r = giro del mundo ya con sus ejes

Al importarlo, además, el estudio sin Godot (estudio.py) aprende a dibujar estos esqueletos.
"""
import json, os, struct
import numpy as np
from prismas import *
import estudio
from estudio import Estudio, vista, srgb2lin

def marco3(d, lado=None):
    """Ejes de un hueso que va hacia d: columnas (lado, a lo largo, normal)."""
    d = uni(d); l = np.asarray((1, 0, 0) if lado is None else lado, float); l = l - d*np.dot(l, d)
    if np.linalg.norm(l) < 1e-6: l = np.array([0, 0, 1.0]) - d*d[2]
    l = uni(l); return np.column_stack([l, d, np.cross(l, d)])

class Blando(Modelo):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.ejes = {}
    def eje(s, n): return s.ejes.get(n, np.eye(3))
    def giro0(s, n):
        """Giro en reposo respecto de su madre."""
        p = s.piezas[n]['padre']; return (s.eje(p).T if p else np.eye(3)) @ s.eje(n)
    def lugar0(s, n):
        p = s.piezas[n]['padre']; d = s.piezas[n]['pivote'] - (s.piezas[p]['pivote'] if p else 0); return s.eje(p).T @ d if p else d
    def escribir(s, ruta, piel=True, sueltas=(), fps_max=None):
        """Una malla con esqueleto por superficie de material (Piel y PielEfectos), con los huesos orientados. La pose de cada clip trae, por pieza,
        r = giro respecto de su madre (ya con sus ejes), t = corrimiento desde el reposo en los ejes de la madre, s = escala en sus propios ejes."""
        buf = bytearray(); bv, ac = [], []
        def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
            while len(buf) % 4: buf.append(0)
            a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
            ac.append(d); return len(ac) - 1
        mats, im = [], {}
        for n, q in s.mats.items():
            d = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*q['base'], q['alfa']], metallicFactor=q['met'], roughnessFactor=q['rug']))
            if q['emis'] is not None: d['emissiveFactor'] = list(q['emis']); d['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': q['fuerza']}}
            if q['alfa'] < 1: d['alphaMode'] = 'BLEND'
            im[n] = len(mats); mats.append(d)
        ix = {n: i for i, n in enumerate(s.orden)}; hij = {n: [] for n in s.orden}; tri = 0; mallas = []; nodos = []
        for n in s.orden:
            p = s.piezas[n]['padre']
            if p: hij[p].append(ix[n])
        for n in s.orden:
            q = s.piezas[n]; d = dict(name=n, translation=[float(x) for x in s.lugar0(n)])
            if n in s.ejes or (q['padre'] in s.ejes): d['rotation'] = [float(x) for x in cuat(s.giro0(n))]
            if hij[n]: d['children'] = hij[n]
            if q['escala'] != 1.0: d['scale'] = [q['escala']]*3
            nodos.append(d)
        su = set(sueltas)
        for nom, NN in (('Piel', [n for n in s.orden if n not in su]), ('PielEfectos', [n for n in s.orden if n in su])):
            pr = []
            for mt in s.mats:
                P, N, C, I, J, W, b = [], [], [], [], [], [], 0
                for n in NN:
                    Q = [f for f in s.piezas[n]['caras'] if f[3] == mt]
                    if not Q: continue
                    p = np.concatenate([f[0] for f in Q]); j, w = s._pesos(n, p, ix); P.append(p); J.append(j); W.append(w)
                    for f in Q: k = len(f[0]); N.append(np.repeat(f[1][None], k, 0)); C.append(np.repeat(np.array([[*f[2], 1.0]]), k, 0)); I += [(b, b + a, b + a + 1) for a in range(1, k - 1)]; b += k
                if not I: continue
                tri += len(I); I = np.array(I, np.uint32 if b > 65535 else np.uint16).reshape(-1)
                pr.append(dict(attributes=dict(POSITION=dato(np.concatenate(P).astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.concatenate(N).astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(color8(np.concatenate(C)), 'VEC4', 5121, 34962, norm=True),
                                               JOINTS_0=dato(np.concatenate(J).astype(J[0].dtype), 'VEC4', 5121 if J[0].dtype == np.uint8 else 5123, 34962), WEIGHTS_0=dato(np.concatenate(W), 'VEC4', 5121, 34962, norm=True)), indices=dato(I, 'SCALAR', 5125 if I.dtype == np.uint32 else 5123, 34963), material=im[mt]))
            if pr: nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=pr))
        ib = np.tile(np.eye(4), (len(s.orden), 1, 1))
        for n in s.orden: E = s.eje(n); ib[ix[n], :3, :3] = E; ib[ix[n], 3, :3] = -(E.T @ s.piezas[n]['pivote'])          # por columnas, como pide glTF: la transpuesta de la inversa
        skins = [dict(joints=list(range(len(s.orden))), inverseBindMatrices=dato(ib.astype(np.float32).reshape(-1, 16), 'MAT4', 5126), skeleton=ix[s.orden[0]])]; anims = []
        for nombre, dur, pose, fps in s.clips:
            k = max(2, int(round(dur*fps)) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; it = dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ch, sa = [], []
            for n in s.orden:
                r0, g0, e0 = s.lugar0(n), cuat(s.giro0(n)), np.ones(3)*s.piezas[n]['escala']; Q = [cuat(p[n]['r']) if n in p and 'r' in p[n] else g0 for p in pp]
                for i in range(1, k):
                    if np.dot(Q[i], Q[i - 1]) < 0: Q[i] = -Q[i]
                X_ = [r0 + (np.asarray(p[n]['t']) if n in p and 't' in p[n] else 0) for p in pp]; E = [np.asarray(p[n]['s'], float)*np.ones(3) if n in p and 's' in p[n] else e0 for p in pp]
                for path, A, rep, tipo in (('rotation', Q, g0, 'VEC4'), ('translation', X_, r0, 'VEC3'), ('scale', E, e0, 'VEC3')):
                    A = np.array(A)
                    if min(np.abs(A - rep).max(), np.abs(A + rep).max() if path == 'rotation' else 9) < 1e-5: continue
                    if np.abs(A - A[0]).max() < 1e-6: ti, A = dato(np.zeros(1, np.float32), 'SCALAR', 5126, mm=True), A[:1]
                    else: ti = it
                    sa.append(dict(input=ti, output=dato(A.astype(np.float32), tipo, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[n], path=path)))
            if ch: anims.append(dict(name=nombre, channels=ch, samplers=sa))
        while len(buf) % 4: buf.append(0)
        g = dict(asset=dict(version='2.0', generator='blando.py'), scene=0, scenes=[dict(nodes=[ix[n] for n in s.orden if not s.piezas[n]['padre']] + list(range(len(s.orden), len(nodos))))], nodes=nodos, meshes=mallas, materials=mats, skins=skins, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))], extensionsUsed=['KHR_materials_emissive_strength'])
        if anims: g['animations'] = anims
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        return dict(huesos=len(s.orden), triangulos=tri, clips=len(anims), kb=(28 + len(js) + len(buf))//1024)

# ------------------------------------------------------------------------------ el estudio sin Godot, con esqueletos orientados
_pieza0, _tri0 = Estudio._pieza, Estudio.triangulos
def _partes(s, esc):
    """(rígidas por hueso, blandas): los puntos quedan ya en los ejes de cada hueso."""
    k = ('blando', id(esc))
    if k in s.cache: return s.cache[k]
    j, b = esc.j, esc.b; mats = j['materials']; RIG, SOF = {}, []
    for n in esc.nodos:
        if 'mesh' not in n or 'skin' not in n: continue
        sk = j['skins'][n['skin']]; jo = np.array(sk['joints']); IB = vista.acc(j, b, sk['inverseBindMatrices']).astype(float).reshape(-1, 4, 4).transpose(0, 2, 1); ef = n.get('name') == 'PielEfectos'
        for p, (P, idx, C, mat) in zip(j['meshes'][n['mesh']]['primitives'], esc.prims[n['mesh']]):
            J = vista.acc(j, b, p['attributes']['JOINTS_0']).astype(int); Wt = vista.acc(j, b, p['attributes']['WEIGHTS_0']).astype(float); Wt = Wt/Wt.sum(1, keepdims=True); md = mats[mat]; pb = md.get('pbrMetallicRoughness', {}); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])
            em = np.array(md.get('emissiveFactor', [0, 0, 0]), float)*md.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1.0); met = min(1.0, pb.get('metallicFactor', 0)*2.2) if pb.get('metallicFactor', 0) >= .3 else 0.0
            c = (srgb2lin(C/(65535.0 if C.max() > 255 else 255.0)) if C.max() > 1.5 else C)*base; cc = c[idx].mean(1); J3 = J[idx]; rig = (Wt[:, 0] > .999)[idx].all(1) & (J3[:, 0, 0] == J3[:, 1, 0]) & (J3[:, 0, 0] == J3[:, 2, 0])
            for q in np.unique(J3[rig][:, 0, 0]) if rig.any() else ():
                m = rig & (J3[:, 0, 0] == q); M = IB[q]; RIG.setdefault(int(jo[q]), []).append((P[idx[m]] @ M[:3, :3].T + M[:3, 3], cc[m], np.repeat(em[None], m.sum(), 0), np.full(m.sum(), met)))
            if (~rig).any():
                f = idx[~rig]; u, inv = np.unique(f.reshape(-1), return_inverse=True); M = IB[J[u]]; X = np.einsum('vkij,vj->vki', M[:, :, :3, :3], P[u]) + M[:, :, :3, 3]; SOF.append((X, J[u], Wt[u], jo, inv.reshape(-1, 3), cc[~rig], np.repeat(em[None], len(f), 0), np.full(len(f), met)))
    s.cache[k] = ([(i, *(np.concatenate(x) for x in zip(*L))) for i, L in RIG.items()], SOF); return s.cache[k]
def _pieza(s, esc): return _partes(s, esc)[0] if esc.j.get('skins') else _pieza0(s, esc)
def triangulos(s, esc, mundo, ocultar=(), tinte=None, ganancia=1.0, emision=.22):
    if not esc.j.get('skins'): return _tri0(s, esc, mundo, ocultar, tinte, ganancia, emision)
    L = []
    for i, P, c, e, me in _partes(s, esc)[0]:
        m = mundo[i]
        if esc.nodos[i]['name'] in ocultar or np.linalg.norm(m[:3, :3], axis=0).min() < 8e-3: continue
        L.append((P @ m[:3, :3].T + m[:3, 3], c*ganancia if tinte is None else c*ganancia*tinte, e*emision, me))
    if '*blando' not in ocultar:
        for X, J, W, jo, F, c, e, me in _partes(s, esc)[1]:
            M = np.array([mundo[int(k)][:3] for k in jo]); Y_ = np.einsum('vkij,vkj->vki', M[J][:, :, :, :3], X) + M[J][:, :, :, 3]; Y_ = (Y_*W[:, :, None]).sum(1); T_ = Y_[F]; ok = np.abs(T_ - T_[:, :1]).max((1, 2)) > 2e-5
            if ok.any(): L.append((T_[ok], (c*ganancia if tinte is None else c*ganancia*tinte)[ok], (e*emision)[ok], me[ok]))
    return tuple(np.concatenate(x) for x in zip(*L))
Estudio._pieza, Estudio.triangulos = _pieza, triangulos
