"""Que el estudio sin Godot dibuje también modelos con ESQUELETO (mallas con JOINTS y WEIGHTS), como los que escribe prismas.escribir(piel=True).

Lo rígido (vértices de un solo hueso) se mueve de a piezas, igual de rápido que antes, y se puede esconder por su nombre; lo blando (membranas de
alas, telas) mezcla sus cuatro huesos por vértice. Basta con importar este módulo antes de usar estudio.Estudio o lamina_personaje.Foto.
"""
import numpy as np
import estudio
from estudio import Estudio, vista, srgb2lin

_viejo = Estudio._pieza
def _blando(s, esc):
    k = ('piel', id(esc))
    if k in s.cache: return s.cache[k]
    j, b = esc.j, esc.b; mats = j['materials']; RIG, SOF = {}, []
    for n in esc.nodos:
        if 'mesh' not in n or 'skin' not in n: continue
        sk = j['skins'][n['skin']]; jo = np.array(sk['joints']); IB = vista.acc(j, b, sk['inverseBindMatrices']).astype(float).reshape(-1, 4, 4); tr = IB[:, 3, :3]
        for p, (P, idx, C, mat) in zip(j['meshes'][n['mesh']]['primitives'], esc.prims[n['mesh']]):
            J = vista.acc(j, b, p['attributes']['JOINTS_0']).astype(int); Wt = vista.acc(j, b, p['attributes']['WEIGHTS_0']).astype(float); Wt = Wt/Wt.sum(1, keepdims=True); md = mats[mat]; pb = md.get('pbrMetallicRoughness', {}); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])
            em = np.array(md.get('emissiveFactor', [0, 0, 0]), float)*md.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1.0); met = min(1.0, pb.get('metallicFactor', 0)*2.2) if pb.get('metallicFactor', 0) >= .3 else 0.0
            c = (srgb2lin(C/(65535.0 if C.max() > 255 else 255.0)) if C.max() > 1.5 else C)*base; cc = c[idx].mean(1); rig = (Wt[:, 0] > .999)[idx].all(1) & (J[idx][:, 0, 0] == J[idx][:, 1, 0]) & (J[idx][:, 0, 0] == J[idx][:, 2, 0])
            for q in np.unique(J[idx[rig], 0]) if rig.any() else ():
                m = rig & (J[idx][:, 0, 0] == q); RIG.setdefault(int(jo[q]), []).append((P[idx[m]] + tr[q], cc[m], np.repeat(em[None], m.sum(), 0), np.full(m.sum(), met)))
            if (~rig).any():
                f = idx[~rig]; u, inv = np.unique(f.reshape(-1), return_inverse=True); SOF.append((P[u], J[u], Wt[u], jo, tr, inv.reshape(-1, 3), cc[~rig], np.repeat(em[None], len(f), 0), np.full(len(f), met)))
    s.cache[k] = ([(i, *(np.concatenate(x) for x in zip(*L))) for i, L in RIG.items()], SOF); return s.cache[k]

def _pieza(s, esc):
    if not esc.j.get('skins'): return _viejo(s, esc)
    return _blando(s, esc)[0]

_tri = Estudio.triangulos
def triangulos(s, esc, mundo, ocultar=(), tinte=None, ganancia=1.0, emision=.22):
    R = _tri(s, esc, mundo, ocultar, tinte, ganancia, emision)
    if not esc.j.get('skins') or '*blando' in ocultar: return R
    L = [R]
    for P, J, W, jo, tr, F, c, e, me in _blando(s, esc)[1]:
        M = np.array([mundo[int(k)][:3] for k in jo]); X = np.einsum('vkij,vkj->vki', M[J][:, :, :, :3], P[:, None] + tr[J]) + M[J][:, :, :, 3]; X = (X*W[:, :, None]).sum(1); L.append((X[F], c*ganancia if tinte is None else c*ganancia*tinte, e*emision, me))
    return tuple(np.concatenate(x) for x in zip(*L))
Estudio._pieza = _pieza; Estudio.triangulos = triangulos
