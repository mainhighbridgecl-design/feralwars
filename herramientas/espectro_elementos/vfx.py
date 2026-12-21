"""Efectos de partículas del Espectro por elemento.

Cada emisor imita a un CPUParticles3D de Godot (la misma definición se exporta a JSON para el script del juego):
sigue a un nodo del modelo (con un punto en coordenadas locales), emite partículas en espacio de mundo y se
enciende siempre o solo mientras ese nodo está visible (cuando la animación lo agranda).
"""
import math, json, zlib
import numpy as np
import texturas
TEX = {n: i for i, n in enumerate(texturas.NOMBRES)}
MASK = np.uint64(0xffffffff)

def azar(k, e, sal):
    """Números al azar repetibles por partícula (k = índice global, e = emisor, sal = canal)."""
    x = (np.asarray(k, np.int64).astype(np.uint64)*np.uint64(2654435761) + np.uint64((e*7919 + sal*104729 + 17) & 0xffffffff)) & MASK
    x ^= x >> np.uint64(16); x = (x*np.uint64(0x7feb352d)) & MASK
    x ^= x >> np.uint64(15); x = (x*np.uint64(0x846ca68b)) & MASK
    x ^= x >> np.uint64(16)
    return x.astype(np.float64)/4294967296.0

def tramo(curva, x):
    """Curva por tramos [[t, valor], ...] (valor escalar o lista)."""
    ts = np.array([c[0] for c in curva], float)
    vs = np.array([c[1] for c in curva], float)
    if vs.ndim == 1:
        return np.interp(x, ts, vs)
    return np.stack([np.interp(x, ts, vs[:, i]) for i in range(vs.shape[1])], -1)

def ortonormal(M):
    R = M[:3, :3].copy()
    n = np.linalg.norm(R, axis=0); esc = n.copy()
    R = R/np.maximum(n, 1e-9)
    return R, esc

# ------------------------------------------------------------------ definición de emisores
def emisor(**kw):
    d = dict(nodo='Pecho', pos=[0, 0, 0], siempre=True, tex='suave', add=True, cantidad=20, vida=1.0, una_vez=False,
             forma='esfera', radio=0.05, caja=[0.1, 0.1, 0.1], anillo=[0.3, 0.02], dir=[0, 1, 0], dir_mundo=True, abre=20.0,
             vel=[0.2, 0.4], grav=[0, 0, 0], amort=0.0, tam=[0.1, 0.1], curva=[[0, 1], [1, 1]], rampa=[[0, [1, 1, 1, 1]], [1, [1, 1, 1, 0]]],
             giro=[0, 0], rot0=True, turb=0.0, suave=0.05, variacion=0.0, plano=False, canal=False, umbral=0.1, nombre='')
    d.update(kw)
    return d

def luz(**kw):
    d = dict(nodo='Nucleo', pos=[0, 0, 0], color=[1, 1, 1], energia=1.0, alcance=1.5, parpadeo=0.0, siempre=True, umbral=0.1)
    d.update(kw); return d

def halo(**kw):
    d = dict(nodo='Nucleo', pos=[0, 0, 0], tex='suave', tam=0.4, color=[1, 1, 1, 0.5], add=True, pulso=0.15, siempre=True, umbral=0.1, plano=False, gira=0.0)
    d.update(kw); return d

# rampas de color (aditivas usan valores > 1 para que brillen)
FUEGO_R = [[0, [2.6, 2.0, 1.1, 0.0]], [0.07, [2.8, 1.8, 0.7, 0.85]], [0.3, [2.4, 0.95, 0.22, 0.75]], [0.65, [1.4, 0.32, 0.06, 0.45]], [1, [0.4, 0.05, 0.02, 0.0]]]
BRASA_R = [[0, [3.0, 1.9, 0.6, 1]], [0.5, [2.4, 0.8, 0.12, 0.9]], [1, [0.9, 0.12, 0.02, 0]]]
HUMO_R = [[0, [0.08, 0.06, 0.05, 0.0]], [0.25, [0.1, 0.08, 0.07, 0.4]], [1, [0.18, 0.16, 0.16, 0.0]]]
AGUA_GOTA_R = [[0, [0.55, 0.85, 1.0, 0.9]], [0.8, [0.55, 0.85, 1.0, 0.8]], [1, [0.55, 0.85, 1.0, 0.0]]]
AGUA_NIEBLA_R = [[0, [0.75, 0.92, 1.0, 0.0]], [0.3, [0.75, 0.92, 1.0, 0.22]], [1, [0.8, 0.95, 1.0, 0.0]]]
ONDA_R = [[0, [0.8, 0.95, 1.0, 0.7]], [1, [0.8, 0.95, 1.0, 0.0]]]
NIEVE_R = [[0, [0.95, 0.98, 1.0, 0.0]], [0.1, [0.95, 0.98, 1.0, 0.95]], [0.85, [0.95, 0.98, 1.0, 0.9]], [1, [0.95, 0.98, 1.0, 0.0]]]
HIELO_BRILLO_R = [[0, [2.0, 2.6, 3.2, 0]], [0.3, [2.0, 2.6, 3.2, 1]], [1, [1.0, 1.6, 2.4, 0]]]
NIEBLA_FRIA_R = [[0, [0.85, 0.93, 1.0, 0.0]], [0.3, [0.85, 0.93, 1.0, 0.26]], [1, [0.9, 0.96, 1.0, 0.0]]]
HOJA_R = [[0, [0.32, 0.62, 0.14, 0.0]], [0.08, [0.32, 0.62, 0.14, 1.0]], [0.85, [0.38, 0.6, 0.14, 1.0]], [1, [0.42, 0.55, 0.12, 0.0]]]
PETALO_R = [[0, [1.0, 0.55, 0.72, 0.0]], [0.1, [1.0, 0.55, 0.72, 1.0]], [0.85, [1.0, 0.6, 0.75, 1.0]], [1, [1.0, 0.65, 0.8, 0.0]]]
POLEN_R = [[0, [1.6, 1.5, 0.45, 0.0]], [0.2, [1.8, 1.7, 0.5, 0.9]], [0.5, [0.6, 0.6, 0.2, 0.3]], [0.75, [1.8, 1.7, 0.5, 0.9]], [1, [1.6, 1.5, 0.45, 0.0]]]
LUZ_MOTA_R = [[0, [2.4, 1.9, 0.8, 0.0]], [0.2, [2.6, 2.1, 0.9, 0.9]], [1, [2.0, 1.4, 0.5, 0.0]]]
LUZ_ESTRELLA_R = [[0, [3.2, 2.9, 2.0, 0.0]], [0.3, [3.4, 3.0, 2.0, 1.0]], [1, [2.4, 1.8, 0.8, 0.0]]]
ROJO_BRASA_R = [[0, [3.0, 0.25, 0.15, 0.0]], [0.2, [3.0, 0.2, 0.12, 0.95]], [1, [1.2, 0.02, 0.02, 0.0]]]
HUMO_NEGRO_R = [[0, [0.02, 0.01, 0.012, 0.0]], [0.25, [0.03, 0.01, 0.015, 0.55]], [1, [0.05, 0.02, 0.02, 0.0]]]
SANGRE_R = [[0, [0.5, 0.0, 0.03, 0.95]], [0.8, [0.45, 0.0, 0.02, 0.9]], [1, [0.4, 0.0, 0.02, 0.0]]]
NIEBLA_R = [[0, [0.8, 0.86, 0.93, 0.0]], [0.3, [0.8, 0.86, 0.93, 0.26]], [1, [0.85, 0.9, 0.96, 0.0]]]
ALMA_R = [[0, [1.3, 1.6, 2.2, 0.0]], [0.25, [1.4, 1.7, 2.3, 0.9]], [1, [1.0, 1.3, 2.0, 0.0]]]
CRECE = [[0, 0.4], [0.3, 1.0], [1, 1.6]]
LLAMA_C = [[0, 0.5], [0.2, 1.0], [0.7, 0.75], [1, 0.2]]
SUBE_BAJA = [[0, 0.3], [0.2, 1.0], [0.8, 1.0], [1, 0.3]]

def anclas_cuerpo(ctx):
    """Puntos del cuerpo (en local de cada pieza) desde posiciones de mundo en reposo."""
    def local(nodo, p):
        Mi = np.linalg.inv(ctx.mundo(nodo)); return [float(x) for x in (Mi[:3, :3] @ np.asarray(p, float) + Mi[:3, 3])]
    def centro(nodo):
        i = ctx.idx(nodo)
        P = np.concatenate([q[0] for q in ctx.esc.prims[ctx.j['nodes'][i]['mesh']]])
        return [float(x) for x in P.mean(0)]
    A = {
        'cabeza': ('Capucha', local('Capucha', [0.0, 1.56, -0.03])),
        'hombro_d': ('Pecho', local('Pecho', [-0.3, 1.27, -0.03])),
        'hombro_i': ('Pecho', local('Pecho', [0.3, 1.27, -0.03])),
        'pecho': ('Pecho', local('Pecho', [0.0, 0.98, 0.05])),
        'mano_d': ('DPalma', centro('DPalma')),
        'mano_i': ('IPalma', centro('IPalma')),
        'suelo': (ctx.nombres[ctx.j['scenes'][0]['nodes'][0]], [0.0, 0.02, 0.0]),
        'cuerpo': ('Vuelo', [0.0, 0.0, 0.0]),
    }
    for k in range(9):
        nm = f'Velo{k}_2'; i = ctx.idx(nm)
        P = np.concatenate([q[0] for q in ctx.esc.prims[ctx.j['nodes'][i]['mesh']]])
        A[f'velo{k}'] = (nm, [float(x) for x in P[np.argmax(np.linalg.norm(P, axis=1))]])
    return A

def efectos_de(elem, A):
    """Emisores, luces y halos de cada elemento. A = anclas del cuerpo."""
    def en(nombre): return dict(nodo=A[nombre][0], pos=A[nombre][1])
    E, L, H = [], [], []
    mano = [en('mano_d'), en('mano_i')]
    if elem == 'Fuego':
        E += [emisor(nombre='llamas_cabeza', **en('cabeza'), tex='llama', cantidad=60, vida=0.75, forma='esfera', radio=0.12, abre=12, vel=[0.25, 0.5],
                     grav=[0, 0.9, 0], tam=[0.13, 0.24], curva=LLAMA_C, rampa=FUEGO_R, giro=[-0.6, 0.6], turb=0.05)]
        for h in ('hombro_d', 'hombro_i'):
            E += [emisor(nombre='llamas_' + h, **en(h), tex='llama', cantidad=34, vida=0.6, forma='esfera', radio=0.08, abre=14, vel=[0.2, 0.4],
                         grav=[0, 0.8, 0], tam=[0.09, 0.17], curva=LLAMA_C, rampa=FUEGO_R, giro=[-0.6, 0.6], turb=0.04)]
        for m in mano:
            E += [emisor(nombre='llamas_mano', **m, tex='llama', cantidad=22, vida=0.45, forma='esfera', radio=0.06, abre=18, vel=[0.15, 0.3],
                         grav=[0, 0.8, 0], tam=[0.06, 0.12], curva=LLAMA_C, rampa=FUEGO_R)]
        E += [emisor(nombre='brasas', **en('pecho'), tex='chispa', cantidad=36, vida=2.2, forma='esfera', radio=0.45, abre=50, vel=[0.08, 0.25],
                     grav=[0, 0.35, 0], tam=[0.025, 0.05], curva=SUBE_BAJA, rampa=BRASA_R, turb=0.12),
              emisor(nombre='humo', nodo=A['cabeza'][0], pos=[A['cabeza'][1][0], A['cabeza'][1][1] + 0.25, A['cabeza'][1][2]], tex='humo', add=False,
                     cantidad=14, vida=2.0, forma='esfera', radio=0.08, abre=20, vel=[0.15, 0.28], grav=[0, 0.1, 0], tam=[0.2, 0.32], curva=CRECE,
                     rampa=HUMO_R, giro=[-0.4, 0.4], turb=0.06, suave=0.1)]
        # ataques
        E += [emisor(nombre='orbe_llamas', nodo='Orbe', siempre=False, tex='llama', cantidad=110, vida=0.42, forma='esfera', radio=0.07, abre=180,
                     vel=[0.05, 0.25], grav=[0, 0.9, 0], tam=[0.16, 0.3], curva=LLAMA_C, rampa=FUEGO_R, giro=[-2, 2]),
              emisor(nombre='orbe_brasas', nodo='Orbe', siempre=False, tex='chispa', cantidad=40, vida=0.6, forma='esfera', radio=0.08, abre=180,
                     vel=[0.2, 0.6], grav=[0, -0.6, 0], tam=[0.025, 0.05], rampa=BRASA_R),
              emisor(nombre='choque_explosion', nodo='Choque', siempre=False, una_vez=True, tex='llama', cantidad=90, vida=0.65, forma='esfera', radio=0.06,
                     abre=180, vel=[1.0, 2.4], amort=3.0, grav=[0, 1.0, 0], tam=[0.16, 0.32], curva=LLAMA_C, rampa=FUEGO_R, giro=[-3, 3]),
              emisor(nombre='choque_chispas', nodo='Choque', siempre=False, una_vez=True, tex='chispa', cantidad=60, vida=0.8, forma='esfera', radio=0.05,
                     abre=180, vel=[1.5, 3.5], amort=1.5, grav=[0, -3.5, 0], tam=[0.03, 0.06], rampa=BRASA_R),
              emisor(nombre='choque_humo', nodo='Choque', siempre=False, una_vez=True, tex='humo', add=False, cantidad=16, vida=1.4, forma='esfera', radio=0.1,
                     abre=180, vel=[0.3, 0.7], amort=1.5, grav=[0, 0.3, 0], tam=[0.3, 0.5], curva=CRECE, rampa=HUMO_R, suave=0.15),
              emisor(nombre='prision_llamas', nodo='Escarcha', siempre=False, tex='llama', cantidad=150, vida=0.8, forma='anillo', anillo=[0.29, 0.05], abre=8,
                     vel=[0.7, 1.3], grav=[0, 0.8, 0], tam=[0.18, 0.32], curva=LLAMA_C, rampa=FUEGO_R, giro=[-1, 1], turb=0.05),
              emisor(nombre='prision_brasas', nodo='Escarcha', siempre=False, tex='chispa', cantidad=50, vida=1.4, forma='anillo', anillo=[0.25, 0.1], abre=30,
                     vel=[0.4, 1.0], grav=[0, 0.4, 0], tam=[0.03, 0.06], rampa=BRASA_R, turb=0.1)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_fuego', nodo=f'Canal{k}0', siempre=False, canal=True, tex='llama', cantidad=70, vida=0.55, forma='esfera', radio=0.04,
                         tam=[0.1, 0.18], curva=LLAMA_C, rampa=FUEGO_R, giro=[-2, 2], turb=0.04),
                  emisor(nombre='foco_fuego', nodo=f'Foco{k}', siempre=False, tex='llama', cantidad=30, vida=0.35, forma='esfera', radio=0.05, abre=40,
                         vel=[0.1, 0.3], grav=[0, 0.8, 0], tam=[0.1, 0.18], curva=LLAMA_C, rampa=FUEGO_R)]
        for k in range(18):
            E += [emisor(nombre='esquirla_fuego', nodo=f'Rayo{k}', siempre=False, umbral=0.5, tex='llama', cantidad=6, vida=0.35, forma='esfera', radio=0.02,
                         abre=25, vel=[0.1, 0.2], grav=[0, 0.6, 0], tam=[0.05, 0.08], curva=LLAMA_C, rampa=FUEGO_R)]
        L += [luz(nodo=A['cabeza'][0], pos=A['cabeza'][1], color=[1.0, 0.45, 0.12], energia=0.85, alcance=1.3, parpadeo=0.35),
              luz(nodo='Nucleo', color=[1.0, 0.5, 0.15], energia=0.6, alcance=0.9, parpadeo=0.2),
              luz(nodo='Orbe', siempre=False, color=[1.0, 0.5, 0.12], energia=1.8, alcance=1.8, parpadeo=0.3),
              luz(nodo='Escarcha', pos=[0, 0.35, 0], siempre=False, color=[1.0, 0.45, 0.1], energia=2.6, alcance=2.2, parpadeo=0.35)]
        H += [halo(nodo='Nucleo', tam=0.45, color=[1.6, 0.7, 0.2, 0.55]), halo(nodo='Orbe', siempre=False, tam=0.55, color=[2.0, 1.0, 0.35, 0.6])]
    elif elem == 'Agua':
        E += [emisor(nombre='burbujas', **en('pecho'), tex='burbuja', add=False, cantidad=26, vida=2.6, forma='esfera', radio=0.5, abre=25, vel=[0.08, 0.2],
                     tam=[0.03, 0.06], curva=SUBE_BAJA, rampa=[[0, [0.75, 0.95, 1.0, 0]], [0.15, [0.75, 0.95, 1.0, 0.8]], [1, [0.75, 0.95, 1.0, 0]]], turb=0.08),
              emisor(nombre='salpicaduras', **en('suelo'), tex='gota', add=False, cantidad=34, vida=0.55, forma='anillo', anillo=[0.32, 0.0], abre=30,
                     vel=[0.5, 1.0], grav=[0, -5.5, 0], tam=[0.025, 0.045], rampa=AGUA_GOTA_R),
              emisor(nombre='ondas', **en('suelo'), tex='anillo', add=False, plano=True, cantidad=7, vida=1.3, forma='caja', caja=[0.35, 0.0, 0.3], vel=[0, 0],
                     tam=[0.12, 0.2], curva=[[0, 0.3], [1, 3.2]], rampa=ONDA_R),
              emisor(nombre='rocio', **en('cuerpo'), tex='humo', add=False, cantidad=10, vida=2.4, forma='esfera', radio=0.4, abre=60, vel=[0.03, 0.08],
                     tam=[0.3, 0.5], curva=CRECE, rampa=AGUA_NIEBLA_R, suave=0.15)]
        E += [emisor(nombre='orbe_estela', nodo='Orbe', siempre=False, tex='gota', add=False, cantidad=60, vida=0.5, forma='esfera', radio=0.11, abre=180,
                     vel=[0.1, 0.4], grav=[0, -2.5, 0], tam=[0.03, 0.06], rampa=AGUA_GOTA_R),
              emisor(nombre='orbe_niebla', nodo='Orbe', siempre=False, tex='humo', add=False, cantidad=24, vida=0.7, forma='esfera', radio=0.1, abre=180,
                     vel=[0.05, 0.15], tam=[0.18, 0.3], curva=CRECE, rampa=AGUA_NIEBLA_R),
              emisor(nombre='choque_salpicon', nodo='Choque', siempre=False, una_vez=True, tex='gota', add=False, cantidad=90, vida=0.8, forma='esfera', radio=0.06,
                     abre=180, vel=[1.2, 2.8], amort=1.0, grav=[0, -6.0, 0], tam=[0.04, 0.08], rampa=AGUA_GOTA_R),
              emisor(nombre='choque_espuma', nodo='Choque', siempre=False, una_vez=True, tex='humo', add=False, cantidad=18, vida=1.0, forma='esfera', radio=0.08,
                     abre=180, vel=[0.4, 0.8], amort=2.0, tam=[0.25, 0.45], curva=CRECE, rampa=AGUA_NIEBLA_R),
              emisor(nombre='prision_remolino', nodo='Escarcha', siempre=False, tex='gota', add=False, cantidad=90, vida=0.9, forma='anillo', anillo=[0.3, 0.6],
                     abre=60, vel=[0.4, 0.9], grav=[0, -1.5, 0], tam=[0.03, 0.06], rampa=AGUA_GOTA_R, turb=0.1),
              emisor(nombre='prision_niebla', nodo='Escarcha', siempre=False, tex='humo', add=False, cantidad=20, vida=1.6, forma='anillo', anillo=[0.3, 0.5],
                     abre=60, vel=[0.05, 0.15], tam=[0.3, 0.5], curva=CRECE, rampa=AGUA_NIEBLA_R),
              emisor(nombre='prision_ondas', nodo='Escarcha', siempre=False, tex='anillo', add=False, plano=True, cantidad=5, vida=1.2, forma='caja', caja=[0.2, 0, 0.2],
                     vel=[0, 0], tam=[0.3, 0.4], curva=[[0, 0.3], [1, 2.6]], rampa=ONDA_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_agua', nodo=f'Canal{k}0', siempre=False, canal=True, tex='gota', add=False, cantidad=60, vida=0.6, forma='esfera', radio=0.03,
                         tam=[0.03, 0.055], rampa=AGUA_GOTA_R),
                  emisor(nombre='foco_agua', nodo=f'Foco{k}', siempre=False, tex='gota', add=False, cantidad=24, vida=0.5, forma='anillo', anillo=[0.07, 0.0],
                         dir=[0, 0, 1], dir_mundo=False, abre=40, vel=[0.1, 0.25], tam=[0.025, 0.045], rampa=AGUA_GOTA_R)]
        L += [luz(nodo='Nucleo', color=[0.2, 0.85, 0.95], energia=1.0, alcance=1.0),
              luz(nodo='Orbe', siempre=False, color=[0.3, 0.8, 1.0], energia=1.6, alcance=1.6),
              luz(nodo='Escarcha', pos=[0, 0.4, 0], siempre=False, color=[0.3, 0.8, 1.0], energia=1.6, alcance=1.8)]
        H += [halo(nodo='Nucleo', tam=0.4, color=[0.3, 1.2, 1.4, 0.45]), halo(nodo='Orbe', siempre=False, tam=0.45, color=[0.4, 1.0, 1.4, 0.4])]
    elif elem == 'Hielo':
        E += [emisor(nombre='nieve', nodo='Vuelo', pos=[0, 0.85, 0], tex='copo', add=False, cantidad=34, vida=3.2, forma='caja', caja=[0.75, 0.1, 0.6],
                     dir=[0, -1, 0], abre=15, vel=[0.15, 0.28], tam=[0.04, 0.07], rampa=NIEVE_R, giro=[-1.5, 1.5], turb=0.08),
              emisor(nombre='destellos', **en('cabeza'), tex='estrella', cantidad=14, vida=0.7, forma='esfera', radio=0.35, vel=[0, 0.02],
                     tam=[0.06, 0.12], curva=[[0, 0.2], [0.3, 1], [1, 0.1]], rampa=HIELO_BRILLO_R),
              emisor(nombre='niebla_fria', **en('suelo'), tex='humo', add=False, cantidad=12, vida=3.0, forma='anillo', anillo=[0.25, 0.0], dir=[0, 0.2, 0],
                     abre=80, vel=[0.04, 0.1], tam=[0.35, 0.6], curva=CRECE, rampa=NIEBLA_FRIA_R, suave=0.15)]
        E += [emisor(nombre='orbe_escarcha', nodo='Orbe', siempre=False, tex='suave', cantidad=60, vida=0.45, forma='esfera', radio=0.09, abre=180, vel=[0.02, 0.12],
                     tam=[0.08, 0.14], curva=[[0, 1], [1, 0.2]], rampa=[[0, [1.2, 1.8, 2.4, 0.6]], [1, [0.6, 1.0, 1.6, 0]]]),
              emisor(nombre='orbe_copos', nodo='Orbe', siempre=False, tex='copo', add=False, cantidad=26, vida=0.7, forma='esfera', radio=0.1, abre=180,
                     vel=[0.05, 0.2], tam=[0.04, 0.07], rampa=NIEVE_R, giro=[-3, 3]),
              emisor(nombre='choque_hielo', nodo='Choque', siempre=False, una_vez=True, tex='estrella', cantidad=40, vida=0.6, forma='esfera', radio=0.05, abre=180,
                     vel=[1.0, 2.2], amort=2.5, tam=[0.08, 0.16], rampa=HIELO_BRILLO_R),
              emisor(nombre='choque_nieve', nodo='Choque', siempre=False, una_vez=True, tex='humo', add=False, cantidad=18, vida=1.1, forma='esfera', radio=0.06, abre=180,
                     vel=[0.4, 0.9], amort=2.0, tam=[0.25, 0.45], curva=CRECE, rampa=NIEBLA_FRIA_R),
              emisor(nombre='prision_niebla', nodo='Escarcha', siempre=False, tex='humo', add=False, cantidad=20, vida=1.6, forma='anillo', anillo=[0.3, 0.1], abre=40,
                     vel=[0.1, 0.25], tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_FRIA_R),
              emisor(nombre='prision_brillos', nodo='Escarcha', siempre=False, tex='estrella', cantidad=18, vida=0.6, forma='anillo', anillo=[0.25, 0.7], vel=[0, 0.05],
                     tam=[0.08, 0.14], curva=[[0, 0.2], [0.3, 1], [1, 0.1]], rampa=HIELO_BRILLO_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_hielo', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=60, vida=0.6, forma='esfera', radio=0.03,
                         tam=[0.06, 0.1], rampa=[[0, [1.2, 1.8, 2.4, 0.7]], [1, [0.8, 1.3, 2.0, 0.2]]]),
                  emisor(nombre='foco_hielo', nodo=f'Foco{k}', siempre=False, tex='copo', add=False, cantidad=12, vida=0.5, forma='esfera', radio=0.06, abre=180,
                         vel=[0.05, 0.12], tam=[0.05, 0.08], rampa=NIEVE_R, giro=[-3, 3])]
        L += [luz(nodo='Nucleo', color=[0.6, 0.85, 1.0], energia=1.0, alcance=1.0),
              luz(nodo='Orbe', siempre=False, color=[0.6, 0.85, 1.0], energia=1.6, alcance=1.6)]
        H += [halo(nodo='Nucleo', tam=0.4, color=[1.0, 1.4, 1.8, 0.4]), halo(nodo='Orbe', siempre=False, tam=0.45, color=[1.0, 1.5, 2.0, 0.45])]
    elif elem == 'Naturaleza':
        E += [emisor(nombre='hojas', nodo='Vuelo', pos=[0, 0.4, 0], tex='hoja', add=False, cantidad=16, vida=3.0, forma='caja', caja=[0.6, 0.15, 0.4],
                     dir=[0, -1, 0], abre=20, vel=[0.12, 0.22], tam=[0.06, 0.1], rampa=HOJA_R, giro=[-2.5, 2.5], turb=0.12, variacion=0.25),
              emisor(nombre='polen', **en('cuerpo'), tex='suave', cantidad=34, vida=3.0, forma='esfera', radio=0.7, abre=180, vel=[0.02, 0.08],
                     tam=[0.025, 0.045], rampa=POLEN_R, turb=0.1)]
        E += [emisor(nombre='orbe_hojas', nodo='Orbe', siempre=False, tex='hoja', add=False, cantidad=30, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.1, 0.35],
                     tam=[0.06, 0.1], rampa=HOJA_R, giro=[-4, 4], variacion=0.25),
              emisor(nombre='orbe_polen', nodo='Orbe', siempre=False, tex='suave', cantidad=30, vida=0.6, forma='esfera', radio=0.1, abre=180, vel=[0.05, 0.2],
                     tam=[0.03, 0.05], rampa=POLEN_R),
              emisor(nombre='choque_hojas', nodo='Choque', siempre=False, una_vez=True, tex='hoja', add=False, cantidad=46, vida=1.1, forma='esfera', radio=0.06, abre=180,
                     vel=[0.8, 1.8], amort=2.0, grav=[0, -0.6, 0], tam=[0.07, 0.12], rampa=HOJA_R, giro=[-6, 6], variacion=0.3),
              emisor(nombre='choque_petalos', nodo='Choque', siempre=False, una_vez=True, tex='hoja', add=False, cantidad=24, vida=1.1, forma='esfera', radio=0.06, abre=180,
                     vel=[0.6, 1.4], amort=2.0, grav=[0, -0.5, 0], tam=[0.05, 0.08], rampa=PETALO_R, giro=[-6, 6]),
              emisor(nombre='prision_hojas', nodo='Escarcha', siempre=False, tex='hoja', add=False, cantidad=40, vida=1.4, forma='anillo', anillo=[0.32, 0.1], abre=25,
                     vel=[0.4, 0.8], grav=[0, -0.2, 0], tam=[0.06, 0.1], rampa=HOJA_R, giro=[-4, 4], turb=0.1, variacion=0.3),
              emisor(nombre='prision_polen', nodo='Escarcha', siempre=False, tex='suave', cantidad=30, vida=1.4, forma='anillo', anillo=[0.28, 0.6], abre=60,
                     vel=[0.05, 0.2], tam=[0.03, 0.05], rampa=POLEN_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_polen', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=50, vida=0.6, forma='esfera', radio=0.03,
                         tam=[0.035, 0.06], rampa=POLEN_R),
                  emisor(nombre='foco_petalos', nodo=f'Foco{k}', siempre=False, tex='hoja', add=False, cantidad=12, vida=0.6, forma='esfera', radio=0.06, abre=180,
                         vel=[0.05, 0.15], tam=[0.04, 0.06], rampa=PETALO_R, giro=[-4, 4])]
        L += [luz(nodo='Nucleo', color=[0.55, 1.0, 0.25], energia=1.0, alcance=1.0)]
        H += [halo(nodo='Nucleo', tam=0.4, color=[0.8, 1.6, 0.4, 0.45]), halo(nodo='Orbe', siempre=False, tam=0.4, color=[0.8, 1.4, 0.4, 0.35])]
    elif elem == 'Luz':
        E += [emisor(nombre='motas', **en('pecho'), tex='suave', cantidad=40, vida=2.4, forma='esfera', radio=0.55, abre=30, vel=[0.12, 0.28],
                     tam=[0.025, 0.05], rampa=LUZ_MOTA_R, turb=0.06),
              emisor(nombre='destellos', **en('cabeza'), tex='estrella', cantidad=12, vida=0.6, forma='esfera', radio=0.45, vel=[0, 0.02],
                     tam=[0.08, 0.15], curva=[[0, 0.2], [0.3, 1], [1, 0.1]], rampa=LUZ_ESTRELLA_R)]
        E += [emisor(nombre='orbe_estela', nodo='Orbe', siempre=False, tex='suave', cantidad=60, vida=0.5, forma='esfera', radio=0.06, abre=180, vel=[0.02, 0.1],
                     tam=[0.1, 0.18], curva=[[0, 1], [1, 0.2]], rampa=LUZ_MOTA_R),
              emisor(nombre='orbe_estrellas', nodo='Orbe', siempre=False, tex='estrella', cantidad=16, vida=0.4, forma='esfera', radio=0.12, vel=[0, 0.05],
                     tam=[0.08, 0.14], rampa=LUZ_ESTRELLA_R),
              emisor(nombre='choque_estallido', nodo='Choque', siempre=False, una_vez=True, tex='estrella', cantidad=40, vida=0.6, forma='esfera', radio=0.05, abre=180,
                     vel=[1.0, 2.2], amort=3.0, tam=[0.1, 0.2], rampa=LUZ_ESTRELLA_R),
              emisor(nombre='choque_motas', nodo='Choque', siempre=False, una_vez=True, tex='suave', cantidad=50, vida=0.9, forma='esfera', radio=0.05, abre=180,
                     vel=[0.5, 1.5], amort=2.0, tam=[0.04, 0.08], rampa=LUZ_MOTA_R),
              emisor(nombre='prision_columna', nodo='Escarcha', siempre=False, tex='suave', cantidad=60, vida=1.2, forma='anillo', anillo=[0.28, 0.05], abre=5,
                     vel=[0.5, 0.9], tam=[0.05, 0.09], rampa=LUZ_MOTA_R),
              emisor(nombre='prision_estrellas', nodo='Escarcha', siempre=False, tex='estrella', cantidad=14, vida=0.6, forma='anillo', anillo=[0.3, 0.8], vel=[0, 0.05],
                     tam=[0.1, 0.18], curva=[[0, 0.2], [0.3, 1], [1, 0.1]], rampa=LUZ_ESTRELLA_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_luz', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=50, vida=0.5, forma='esfera', radio=0.03,
                         tam=[0.05, 0.09], rampa=LUZ_MOTA_R)]
        L += [luz(nodo='Nucleo', color=[1.0, 0.85, 0.5], energia=1.2, alcance=1.1),
              luz(nodo=A['cabeza'][0], pos=[A['cabeza'][1][0], A['cabeza'][1][1] + 0.15, A['cabeza'][1][2]], color=[1.0, 0.85, 0.5], energia=1.0, alcance=1.2),
              luz(nodo='Orbe', siempre=False, color=[1.0, 0.85, 0.5], energia=2.0, alcance=1.8),
              luz(nodo='Escarcha', pos=[0, 0.4, 0], siempre=False, color=[1.0, 0.85, 0.5], energia=2.0, alcance=2.0)]
        H += [halo(nodo=A['cabeza'][0], pos=[A['cabeza'][1][0], A['cabeza'][1][1] - 0.05, A['cabeza'][1][2] - 0.25], tam=1.3, color=[0.9, 0.7, 0.3, 0.32], pulso=0.08),
              halo(nodo='Nucleo', tam=0.45, color=[1.8, 1.5, 0.8, 0.5]), halo(nodo='Orbe', siempre=False, tam=0.6, color=[2.0, 1.7, 0.9, 0.6])]
    elif elem == 'Oscuridad':
        E += [emisor(nombre='cenizas', **en('pecho'), tex='chispa', cantidad=36, vida=2.2, forma='esfera', radio=0.5, abre=40, vel=[0.08, 0.25],
                     grav=[0, 0.25, 0], tam=[0.025, 0.05], curva=SUBE_BAJA, rampa=ROJO_BRASA_R, turb=0.12),
              emisor(nombre='humo_negro', **en('hombro_d'), tex='humo', add=False, cantidad=10, vida=2.2, forma='esfera', radio=0.1, abre=40, vel=[0.08, 0.18],
                     tam=[0.22, 0.38], curva=CRECE, rampa=HUMO_NEGRO_R, giro=[-0.4, 0.4], suave=0.12),
              emisor(nombre='humo_negro', **en('hombro_i'), tex='humo', add=False, cantidad=10, vida=2.2, forma='esfera', radio=0.1, abre=40, vel=[0.08, 0.18],
                     tam=[0.22, 0.38], curva=CRECE, rampa=HUMO_NEGRO_R, giro=[-0.4, 0.4], suave=0.12)]
        for k in (1, 4, 7):
            E += [emisor(nombre='humo_velo', **en(f'velo{k}'), tex='humo', add=False, cantidad=6, vida=1.8, forma='esfera', radio=0.05, abre=60, vel=[0.03, 0.1],
                         tam=[0.16, 0.28], curva=CRECE, rampa=HUMO_NEGRO_R)]
        E += [emisor(nombre='orbe_brasas', nodo='Orbe', siempre=False, tex='chispa', cantidad=50, vida=0.55, forma='esfera', radio=0.1, abre=180, vel=[0.05, 0.3],
                     tam=[0.03, 0.06], rampa=ROJO_BRASA_R),
              emisor(nombre='orbe_humo', nodo='Orbe', siempre=False, tex='humo', add=False, cantidad=26, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.03, 0.12],
                     tam=[0.2, 0.32], curva=CRECE, rampa=HUMO_NEGRO_R),
              emisor(nombre='choque_sangre', nodo='Choque', siempre=False, una_vez=True, tex='gota', add=False, cantidad=70, vida=0.8, forma='esfera', radio=0.06, abre=180,
                     vel=[1.0, 2.4], amort=1.0, grav=[0, -5.0, 0], tam=[0.04, 0.08], rampa=SANGRE_R),
              emisor(nombre='choque_humo', nodo='Choque', siempre=False, una_vez=True, tex='humo', add=False, cantidad=18, vida=1.2, forma='esfera', radio=0.08, abre=180,
                     vel=[0.3, 0.8], amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=HUMO_NEGRO_R),
              emisor(nombre='choque_brasas', nodo='Choque', siempre=False, una_vez=True, tex='chispa', cantidad=40, vida=0.8, forma='esfera', radio=0.05, abre=180,
                     vel=[1.2, 2.8], amort=1.5, tam=[0.03, 0.06], rampa=ROJO_BRASA_R),
              emisor(nombre='prision_brasas', nodo='Escarcha', siempre=False, tex='chispa', cantidad=50, vida=1.3, forma='anillo', anillo=[0.28, 0.1], abre=25,
                     vel=[0.3, 0.8], tam=[0.03, 0.06], rampa=ROJO_BRASA_R, turb=0.08),
              emisor(nombre='prision_humo', nodo='Escarcha', siempre=False, tex='humo', add=False, cantidad=18, vida=1.6, forma='anillo', anillo=[0.3, 0.05], abre=30,
                     vel=[0.1, 0.25], tam=[0.3, 0.5], curva=CRECE, rampa=HUMO_NEGRO_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_almas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='chispa', cantidad=60, vida=0.55, forma='esfera', radio=0.035,
                         tam=[0.04, 0.07], rampa=ROJO_BRASA_R)]
        L += [luz(nodo='Nucleo', color=[1.0, 0.1, 0.08], energia=1.2, alcance=1.1, parpadeo=0.2),
              luz(nodo='Orbe', siempre=False, color=[1.0, 0.1, 0.08], energia=1.8, alcance=1.6),
              luz(nodo=A['suelo'][0], pos=[0, 0.15, 0], color=[1.0, 0.1, 0.08], energia=1.0, alcance=1.4, parpadeo=0.15)]
        H += [halo(nodo='Nucleo', tam=0.45, color=[1.8, 0.1, 0.08, 0.55]), halo(nodo='Orbe', siempre=False, tam=0.45, color=[1.8, 0.1, 0.08, 0.5]),
              halo(nodo=A['suelo'][0], pos=[0, 0.012, 0], plano=True, tam=1.6, color=[1.2, 0.05, 0.04, 0.35], pulso=0.25, gira=0.15)]
    elif elem == 'Sin_elemento':
        for k in (0, 2, 4, 6, 8):
            E += [emisor(nombre='niebla_velo', **en(f'velo{k}'), tex='humo', add=False, cantidad=8, vida=2.2, forma='esfera', radio=0.05, dir=[0, 0.3, -1], abre=40,
                         vel=[0.05, 0.12], tam=[0.18, 0.32], curva=CRECE, rampa=NIEBLA_R, giro=[-0.5, 0.5], suave=0.12)]
        E += [emisor(nombre='almas', **en('cuerpo'), tex='suave', cantidad=18, vida=3.0, forma='esfera', radio=0.6, abre=180, vel=[0.03, 0.1],
                     tam=[0.04, 0.07], rampa=ALMA_R, turb=0.1),
              emisor(nombre='niebla_suelo', **en('suelo'), tex='humo', add=False, cantidad=10, vida=3.0, forma='anillo', anillo=[0.2, 0.0], dir=[0, 0.15, 0], abre=85,
                     vel=[0.04, 0.1], tam=[0.4, 0.65], curva=CRECE, rampa=NIEBLA_R, suave=0.15)]
        E += [emisor(nombre='orbe_niebla', nodo='Orbe', siempre=False, tex='humo', add=False, cantidad=34, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.03, 0.12],
                     tam=[0.2, 0.32], curva=CRECE, rampa=NIEBLA_R),
              emisor(nombre='orbe_almas', nodo='Orbe', siempre=False, tex='suave', cantidad=30, vida=0.5, forma='esfera', radio=0.08, abre=180, vel=[0.05, 0.2],
                     tam=[0.05, 0.09], rampa=ALMA_R),
              emisor(nombre='choque_niebla', nodo='Choque', siempre=False, una_vez=True, tex='humo', add=False, cantidad=26, vida=1.1, forma='esfera', radio=0.08, abre=180,
                     vel=[0.5, 1.2], amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_R),
              emisor(nombre='choque_almas', nodo='Choque', siempre=False, una_vez=True, tex='suave', cantidad=30, vida=0.8, forma='esfera', radio=0.05, abre=180,
                     vel=[0.8, 1.8], amort=2.0, tam=[0.05, 0.09], rampa=ALMA_R),
              emisor(nombre='prision_niebla', nodo='Escarcha', siempre=False, tex='humo', add=False, cantidad=20, vida=1.6, forma='anillo', anillo=[0.3, 0.05], abre=30,
                     vel=[0.1, 0.25], tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_R),
              emisor(nombre='prision_almas', nodo='Escarcha', siempre=False, tex='suave', cantidad=24, vida=1.4, forma='anillo', anillo=[0.28, 0.3], abre=20,
                     vel=[0.3, 0.6], tam=[0.04, 0.07], rampa=ALMA_R)]
        for k in 'ID':
            E += [emisor(nombre='drenaje_almas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=50, vida=0.6, forma='esfera', radio=0.035,
                         tam=[0.05, 0.09], rampa=ALMA_R),
                  emisor(nombre='foco_niebla', nodo=f'Foco{k}', siempre=False, tex='humo', add=False, cantidad=12, vida=0.6, forma='esfera', radio=0.05, abre=180,
                         vel=[0.03, 0.1], tam=[0.12, 0.2], curva=CRECE, rampa=NIEBLA_R)]
        L += [luz(nodo='Nucleo', color=[0.8, 0.9, 1.0], energia=1.0, alcance=1.0)]
        H += [halo(nodo='Nucleo', tam=0.42, color=[1.2, 1.4, 1.8, 0.45]), halo(nodo='Orbe', siempre=False, tam=0.45, color=[1.2, 1.4, 1.8, 0.45])]
    E2 = __import__('espectro2')
    cfg = E2.ELEMENTOS2[elem]
    vital = [c*1.6 for c in cfg['mats'][4][0]]
    # flujo vital: cada chispa que vuelve del objetivo es una bolita que brilla con estela
    for lado in 'ID':
        for k in range(5):
            H += [halo(nodo=f'Flujo{lado}{k}', siempre=False, umbral=0.2, tam=0.16, color=vital + [0.85], pulso=0.2)]
            E += [emisor(nombre='flujo_estela', nodo=f'Flujo{lado}{k}', siempre=False, umbral=0.2, tex='suave', cantidad=10, vida=0.3, forma='punto',
                         vel=[0, 0], tam=[0.05, 0.07], curva=[[0, 1], [1, 0.2]], rampa=[[0, vital + [0.8]], [1, vital + [0.0]]])]
    # gotas que caen de las puntas (antes eran nodos Gota que movía el script)
    gt = cfg.get('goteo')
    if gt:
        for nm in dict.fromkeys(gt['puntas']):
            base = dict(nodo=f'Goteo_{nm}', forma='punto', vel=[0, 0.02], abre=180)
            if gt['caida'] == 'gota':
                ramp = {'Lava': [[0, [3.0, 1.4, 0.3, 1]], [0.6, [2.4, 0.7, 0.1, 1]], [1, [1.0, 0.2, 0.02, 0]]],
                        'Agua': [[0, [0.55, 0.85, 1.0, 0.95]], [0.85, [0.55, 0.85, 1.0, 0.9]], [1, [0.55, 0.85, 1.0, 0]]],
                        'Sangre': [[0, [0.45, 0.0, 0.02, 1]], [0.85, [0.4, 0.0, 0.02, 1]], [1, [0.4, 0.0, 0.02, 0]]],
                        'Ectoplasma': [[0, [1.0, 1.5, 1.6, 0.9]], [0.85, [0.9, 1.4, 1.6, 0.8]], [1, [0.9, 1.4, 1.6, 0]]]}[gt['mat']]
                E += [emisor(nombre='goteo', **base, tex='gota', add=gt['mat'] in ('Lava', 'Ectoplasma'), cantidad=1, vida=0.75, grav=[0, -4.5, 0],
                             tam=[0.035, 0.05], curva=[[0, 0.3], [0.15, 1], [1, 1]], rampa=ramp, rot0=False)]
            elif gt['caida'] == 'nieve':
                E += [emisor(nombre='goteo', **base, tex='copo', add=False, cantidad=1, vida=2.4, grav=[0, -0.3, 0], amort=1.0,
                             tam=[0.04, 0.06], rampa=NIEVE_R, giro=[-2, 2], turb=0.06)]
            elif gt['caida'] == 'hoja':
                E += [emisor(nombre='goteo', **base, tex='hoja', add=False, cantidad=1, vida=2.6, grav=[0, -0.35, 0], amort=1.2,
                             tam=[0.06, 0.09], rampa=HOJA_R, giro=[-3, 3], turb=0.1, variacion=0.25)]
            else:
                E += [emisor(nombre='goteo', **base, tex='suave', cantidad=1, vida=1.6, grav=[0, 0.25, 0], tam=[0.03, 0.05], rampa=LUZ_MOTA_R, turb=0.05)]
    if elem == 'Sin_elemento':
        for k in range(18):
            H += [halo(nodo=f'Esquirla{k}', siempre=False, umbral=0.2, tam=0.14, color=[1.2, 1.5, 2.0, 0.6], pulso=0.25)]
    return dict(emisores=E, luces=L, halos=H)

# ------------------------------------------------------------------ simulación (para el video)
class Simulador:
    def __init__(self, esc, defs, fps=30):
        self.esc = esc; self.defs = defs; self.fps = fps
        self.nombres = [n['name'] for n in esc.nodos]
        self.cache = {}
        self.anim = None

    def mundo(self, t):
        k = int(round(t*self.fps*2))      # cada medio cuadro
        clave = (self.anim, k)
        if clave not in self.cache:
            self.cache[clave] = self.esc.pose(self.anim, max(0.0, k/(self.fps*2)))
        return self.cache[clave]

    def nodo(self, t, nombre):
        return self.mundo(t)[self.nombres.index(nombre)]

    def visible(self, t, nombre, umbral):
        M = self.nodo(t, nombre)
        return float(np.linalg.norm(M[:3, :3], axis=0).min()) > umbral

    def fijar(self, anim):
        if anim != self.anim:
            self.anim = anim; self.cache = {}

    def particulas(self, t):
        P = dict(pos=[], tam=[], rot=[], tex=[], col=[], add=[], suave=[])
        planos = []
        for ei, e in enumerate(self.defs['emisores']):
            self._emisor(ei, e, t, P, planos)
        for hi, h in enumerate(self.defs['halos']):
            if not h['siempre'] and not self.visible(t, h['nodo'], h['umbral']): continue
            M = self.nodo(t, h['nodo']); R, _ = ortonormal(M)
            c = M[:3, :3] @ np.asarray(h['pos'], float) + M[:3, 3] if np.linalg.norm(M[:3, :3]) > 1e-6 else M[:3, 3]
            pul = 1 + h['pulso']*math.sin(t*5.3 + hi)
            col = np.array(h['color'], float); col[3] *= pul
            if h['plano']:
                s = h['tam']/2*pul; a = t*h['gira']
                u = np.array([math.cos(a), 0, math.sin(a)])*s; v = np.array([-math.sin(a), 0, math.cos(a)])*s
                planos.append(([c - u - v, c + u - v, c + u + v, c - u + v], TEX[h['tex']], list(col), h['add']))
            else:
                P['pos'].append(c); P['tam'].append(h['tam']*pul); P['rot'].append(0.0); P['tex'].append(TEX[h['tex']])
                P['col'].append(col); P['add'].append(h['add']); P['suave'].append(0.1)
        if P['pos']:
            out = dict(pos=np.array(P['pos'], float), tam=np.array(P['tam'], float), rot=np.array(P['rot'], float),
                       tex=np.array(P['tex'], float), col=np.array(P['col'], float), add=np.array(P['add'], bool), suave=np.array(P['suave'], float))
        else:
            out = dict(pos=np.zeros((0, 3)), tam=np.zeros(0), rot=np.zeros(0), tex=np.zeros(0), col=np.zeros((0, 4)), add=np.zeros(0, bool), suave=np.zeros(0))
        return out, planos

    def luces(self, t):
        out = []
        for li, l in enumerate(self.defs['luces']):
            if not l['siempre'] and not self.visible(t, l['nodo'], l['umbral']): continue
            M = self.nodo(t, l['nodo']); R, _ = ortonormal(M)
            c = R @ np.asarray(l['pos'], float) + M[:3, 3]
            e = l['energia']*(1 + l['parpadeo']*(0.6*math.sin(t*23 + li) + 0.4*math.sin(t*37 + 2*li)))
            out.append((c, np.asarray(l['color'], float), e, l['alcance']))
        return out

    def _emisor(self, ei, e, t, P, planos):
        vida = e['vida']; n = e['cantidad']; dte = vida/n
        if e['una_vez']:
            # buscar el último encendido (de apagado a visible) dentro de la vida
            paso = 1.0/self.fps
            te = None
            k = 0
            while k*paso <= vida + paso:
                ta = t - k*paso; tb = ta - paso
                if self.visible(ta, e['nodo'], e['umbral']) and not self.visible(tb, e['nodo'], e['umbral']):
                    te = ta; break
                k += 1
            if te is None: return
            ks = np.arange(n) + int(round(te*1000))*1000
            tk = np.full(n, te)
        else:
            fase = float(azar(ei, 99, 0))*vida
            kmax = math.floor((t + fase)/dte)
            ks = kmax - np.arange(n)
            tk = ks*dte - fase
        edad = t - tk
        ok = (edad >= 0) & (edad < vida)
        if not ok.any(): return
        ks = ks[ok]; tk = tk[ok]; edad = edad[ok]
        if not e['siempre']:
            vis = np.array([self.visible(x, e['nodo'], e['umbral']) for x in tk])
            if not vis.any(): return
            ks = ks[vis]; tk = tk[vis]; edad = edad[vis]
        m = len(ks)
        r = [azar(ks, ei + 1, s) for s in range(12)]
        # transformación del emisor en el momento de nacer
        origen = np.zeros((m, 3)); Rs = np.zeros((m, 3, 3)); fines = np.zeros((m, 3))
        for i in range(m):
            M = self.nodo(tk[i], e['nodo'])
            R, esc = ortonormal(M)
            Rs[i] = R
            origen[i] = M[:3, :3] @ np.asarray(e['pos'], float) + M[:3, 3] if not e['canal'] else M[:3, 3]
            if e['canal']:
                fines[i] = M[:3, :3] @ np.array([0, 0.64, 0]) + M[:3, 3]
        # forma de emisión (local del emisor)
        if e['forma'] == 'esfera':
            d = np.stack([r[0]*2 - 1, r[1]*2 - 1, r[2]*2 - 1], 1)
            d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            off = d*(r[3]**(1/3))[:, None]*e['radio']
        elif e['forma'] == 'caja':
            off = (np.stack([r[0], r[1], r[2]], 1)*2 - 1)*np.asarray(e['caja'], float)
        elif e['forma'] == 'anillo':
            a = r[0]*2*math.pi
            off = np.stack([np.cos(a)*e['anillo'][0]*(0.85 + 0.15*r[1]), r[2]*e['anillo'][1], np.sin(a)*e['anillo'][0]*(0.85 + 0.15*r[1])], 1)
        else:
            off = np.zeros((m, 3))
        # dirección con apertura
        ab = math.radians(e['abre'])
        cth = 1 - r[4]*(1 - math.cos(ab)); sth = np.sqrt(np.clip(1 - cth*cth, 0, 1)); ph = r[5]*2*math.pi
        d0 = np.asarray(e['dir'], float); d0 = d0/max(np.linalg.norm(d0), 1e-9)
        a1 = np.cross(d0, [0, 1, 0] if abs(d0[1]) < 0.9 else [1, 0, 0]); a1 /= np.linalg.norm(a1); a2 = np.cross(d0, a1)
        vdir = d0[None, :]*cth[:, None] + (a1[None, :]*np.cos(ph)[:, None] + a2[None, :]*np.sin(ph)[:, None])*sth[:, None]
        vel = (e['vel'][0] + (e['vel'][1] - e['vel'][0])*r[6])[:, None]*vdir
        if e['canal']:
            f = edad/vida
            base = fines + (origen - fines)*f[:, None]
            lado = np.einsum('nij,nj->ni', Rs, off)
            pos = base + lado*(1 - 0.5*f)[:, None]
        else:
            off_w = np.einsum('nij,nj->ni', Rs, off)
            vel_w = vel if e['dir_mundo'] else np.einsum('nij,nj->ni', Rs, vel)
            k = e['amort']
            ia = edad if k <= 0 else (1 - np.exp(-k*edad))/k
            pos = origen + off_w + vel_w*ia[:, None] + 0.5*np.asarray(e['grav'], float)[None, :]*(edad**2)[:, None]
        if e['turb'] > 0:
            ft = e['turb']*edad
            pos = pos + np.stack([np.sin(edad*3.1 + r[7]*6.3), np.sin(edad*2.3 + r[8]*6.3)*0.6, np.sin(edad*2.7 + r[9]*6.3)], 1)*ft[:, None]
        x = edad/vida
        tam = (e['tam'][0] + (e['tam'][1] - e['tam'][0])*r[10])*tramo(e['curva'], x)
        col = tramo(e['rampa'], x)
        if e['variacion'] > 0:
            col[:, :3] *= (1 - e['variacion'] + 2*e['variacion']*r[11])[:, None]
        rot = (r[11]*6.283 if e['rot0'] else 0.0) + (e['giro'][0] + (e['giro'][1] - e['giro'][0])*r[9])*edad
        if e['plano']:
            for i in range(m):
                s = tam[i]/2; a = rot[i]
                u = np.array([math.cos(a), 0, math.sin(a)])*s; v = np.array([-math.sin(a), 0, math.cos(a)])*s
                c = pos[i]
                planos.append(([c - u - v, c + u - v, c + u + v, c - u + v], TEX[e['tex']], list(col[i]), e['add']))
            return
        P['pos'] += list(pos); P['tam'] += list(tam); P['rot'] += list(rot); P['tex'] += [TEX[e['tex']]]*m
        P['col'] += list(col); P['add'] += [e['add']]*m; P['suave'] += [e['suave']]*m

def exportar(defs):
    """Lo que leerá el script de Godot (mismos nombres de campo)."""
    return json.dumps(defs, ensure_ascii=False, separators=(',', ':'))
