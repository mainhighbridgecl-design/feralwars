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
    d = dict(nodo='Pecho', pos=[0, 0, 0], siempre=True, tex='suave', add=True, cantidad=20, vida=1.0, una_vez=False, al_apagar=False,
             clip=None, ventana=None, sin_escala=False,
             forma='esfera', radio=0.05, caja=[0.1, 0.1, 0.1], anillo=[0.3, 0.02], dir=[0, 1, 0], dir_mundo=True, abre=20.0,
             vel=[0.2, 0.4], vel_radial=[0, 0], vel_tangente=[0, 0], grav=[0, 0, 0], amort=0.0, acel_radial=0.0,
             local=False, gira=0.0, tam=[0.1, 0.1], curva=[[0, 1], [1, 1]], rampa=[[0, [1, 1, 1, 1]], [1, [1, 1, 1, 0]]],
             giro=[0, 0], rot0=True, alinear=False, estira=1.0, est_max=4.0,
             turb=0.0, suave=0.05, variacion=0.0, plano=False, canal=False, umbral=0.1, largo=None, nombre='')
    d.update(kw)
    return d

def luz(**kw):
    d = dict(nodo='Nucleo', pos=[0, 0, 0], color=[1, 1, 1], energia=1.0, alcance=1.5, parpadeo=0.0, siempre=True, umbral=0.1,
             clip=None, ventana=None, curva_t=None, con_nodo=False, sin_escala=False)
    d.update(kw); return d

def halo(**kw):
    d = dict(nodo='Nucleo', pos=[0, 0, 0], tex='suave', tam=0.4, color=[1, 1, 1, 0.5], add=True, pulso=0.15, siempre=True, umbral=0.1, plano=False, gira=0.0,
             clip=None, ventana=None, curva_t=None, con_nodo=False, sin_escala=False)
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
    for lado in 'DI':
        for k in range(4):
            nm = f'{lado}Garra{k}'; i = ctx.idx(nm)
            P = np.concatenate([q[0] for q in ctx.esc.prims[ctx.j['nodes'][i]['mesh']]])
            A[f'garra_{lado}{k}'] = (nm, [float(x) for x in P[np.argmax(np.linalg.norm(P, axis=1))]])
    if 'Blanco' in ctx.nombres:
        A['cabeza_objetivo'] = ('Blanco', [0.0, 0.86, 0.0])
        A['cuerpo_objetivo'] = ('Blanco', [0.0, 0.0, 0.0])
    for k in range(9):
        nm = f'Velo{k}_2'; i = ctx.idx(nm)
        P = np.concatenate([q[0] for q in ctx.esc.prims[ctx.j['nodes'][i]['mesh']]])
        A[f'velo{k}'] = (nm, [float(x) for x in P[np.argmax(np.linalg.norm(P, axis=1))]])
    return A

def _efectos_v3(elem, A):
    """Emisores, luces y halos de la v3 (el fuego se queda así; los ataques de los demás se cambian en efectos_de)."""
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

# ------------------------------------------------------------------ ataques nuevos (todos menos el fuego)
# Cada ataque tiene fases: CARGA en la mano que toca (antes del golpe), IMPACTO (Choque), PRISIÓN alrededor del objetivo
# (Escarcha, con remolino que gira y sello en el suelo), LIBERACIÓN (la prisión estalla al irse), ORBE y DRENAJE.
PAL = {
    'Agua': dict(nucleo=[0.7, 1.9, 2.4], medio=[0.12, 0.8, 1.3], alfa=[0.55, 0.86, 1.0], luz=[0.25, 0.8, 1.0]),
    'Hielo': dict(nucleo=[1.9, 2.4, 3.0], medio=[0.7, 1.5, 2.6], alfa=[0.86, 0.94, 1.0], luz=[0.55, 0.85, 1.0]),
    'Naturaleza': dict(nucleo=[1.5, 2.6, 0.6], medio=[0.45, 1.6, 0.25], alfa=[0.35, 0.62, 0.2], luz=[0.5, 1.0, 0.25]),
    'Luz': dict(nucleo=[3.4, 3.0, 2.1], medio=[2.6, 1.8, 0.6], alfa=[1.0, 0.9, 0.6], luz=[1.0, 0.85, 0.5]),
    'Oscuridad': dict(nucleo=[3.2, 0.3, 0.18], medio=[1.8, 0.06, 0.05], alfa=[0.03, 0.01, 0.015], luz=[1.0, 0.1, 0.08]),
    'Sin_elemento': dict(nucleo=[1.7, 2.0, 2.6], medio=[0.9, 1.2, 1.9], alfa=[0.8, 0.86, 0.93], luz=[0.8, 0.9, 1.0]),
}
def _m(c, f): return [x*f for x in c]
def r_add(c, a=1.0):
    return [[0, c + [0.0]], [0.08, c + [a]], [0.55, _m(c, 0.8) + [a*0.7]], [1, _m(c, 0.5) + [0.0]]]
def r_flash(c):
    return [[0, _m(c, 1.4) + [1.0]], [0.25, c + [0.9]], [1, _m(c, 0.6) + [0.0]]]
def r_alfa(c, a=0.5, fin=None):
    return [[0, c + [0.0]], [0.15, c + [a]], [0.7, (fin or c) + [a*0.7]], [1, (fin or c) + [0.0]]]
TOQUE = 'Toque_de_la_muerte'
POP = [[0, 0.2], [0.25, 1.0], [1, 0.1]]

def _comun(elem, A, E, L, H):
    """Lo que comparten los seis: carga en la mano, destello del golpe, onda, chispas, luz, sello del suelo, focos."""
    P = PAL[elem]
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    # CARGA: la energía del elemento se junta en la mano que va a tocar
    E += [emisor(nombre='carga_atrae', **mano, clip=TOQUE, ventana=[0.5, 1.22], tex='trazo', cantidad=60, vida=0.42, forma='esfera', radio=0.36,
                 vel=[0, 0], vel_radial=[-0.9, -0.75], tam=[0.05, 0.08], rampa=r_add(P['nucleo']), alinear=True, estira=2.2, est_max=5)]
    H += [halo(nombre='carga_brillo', **mano, clip=TOQUE, ventana=[0.5, 1.35], tam=0.65, color=P['medio'] + [0.75], pulso=0.2,
               curva_t=[[0.5, 0.0], [1.15, 1.0], [1.25, 1.5], [1.35, 0.0]])]
    L += [luz(**mano, clip=TOQUE, ventana=[0.5, 1.35], color=P['luz'], energia=1.6, alcance=1.3, curva_t=[[0.5, 0.0], [1.2, 1.0], [1.35, 0.0]])]
    # IMPACTO
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_destello', **golpe, tex='destello', cantidad=2, vida=0.3, forma='punto', vel=[0, 0], tam=[1.1, 1.3],
                 curva=[[0, 0.5], [0.15, 1.0], [1, 1.2]], rampa=r_flash(P['nucleo']), rot0=False),
          emisor(nombre='impacto_nucleo', **golpe, tex='suave', cantidad=1, vida=0.4, forma='punto', vel=[0, 0], tam=[0.9, 0.9],
                 curva=[[0, 0.4], [0.2, 1.0], [1, 1.3]], rampa=r_flash(P['medio'])),
          emisor(nombre='impacto_onda', **golpe, tex='onda', cantidad=1, vida=0.35, forma='punto', vel=[0, 0], tam=[0.3, 0.3],
                 curva=[[0, 0.3], [1, 4.0]], rampa=[[0, P['medio'] + [1.0]], [1, P['medio'] + [0.0]]], rot0=False),
          emisor(nombre='impacto_chispas', **golpe, tex='trazo', cantidad=44, vida=0.45, forma='esfera', radio=0.04, abre=180, vel=[2.0, 4.5],
                 amort=3.0, tam=[0.05, 0.08], rampa=r_add(P['nucleo']), alinear=True, estira=1.4, est_max=7),
          emisor(nombre='impacto_onda_suelo', **golpe, pos=[0, -0.565, 0.12], sin_escala=True, plano=True, tex='onda', cantidad=1, vida=0.55,
                 forma='punto', vel=[0, 0], tam=[0.4, 0.4], curva=[[0, 0.3], [1, 4.5]], rampa=[[0, P['medio'] + [0.9]], [1, P['medio'] + [0.0]]])]
    L += [luz(nodo='Choque', siempre=False, umbral=0.25, color=P['luz'], energia=3.2, alcance=2.3)]
    # PRISIÓN: sello en el suelo y brillo que crecen con la prisión
    H += [halo(nombre='prision_sello_brillo', nodo='Escarcha', pos=[0, 0.012, 0], siempre=False, plano=True, con_nodo=True, tam=1.8, tex='suave',
               color=_m(P['medio'], 0.6) + [0.45], pulso=0.2)]
    L += [luz(nodo='Escarcha', pos=[0, 0.4, 0], siempre=False, con_nodo=True, color=P['luz'], energia=2.2, alcance=2.0, parpadeo=0.2)]
    # DRENAJE: núcleo brillante que corre por el haz y brillo en las manos
    for k in 'ID':
        E += [emisor(nombre='drenaje_nucleo', nodo=f'Canal{k}0', siempre=False, canal=True, tex='trazo', cantidad=46, vida=0.42, forma='esfera', radio=0.015,
                     tam=[0.06, 0.09], rampa=r_add(P['nucleo']), alinear=True, estira=1.2, est_max=6)]
        H += [halo(nombre='drenaje_foco', nodo=f'Foco{k}', siempre=False, con_nodo=True, tam=0.5, color=P['medio'] + [0.6], pulso=0.25)]
        L += [luz(nodo=f'Foco{k}', siempre=False, con_nodo=True, color=P['luz'], energia=1.0, alcance=1.0)]
    H += [halo(nombre='orbe_aura', nodo='Orbe', siempre=False, con_nodo=True, tam=0.75, color=P['medio'] + [0.55], pulso=0.2)]
    L += [luz(nodo='Orbe', siempre=False, con_nodo=True, color=P['luz'], energia=2.2, alcance=1.9, parpadeo=0.15)]

def ataques_agua(A, E, L, H):
    P = PAL['Agua']
    agua = [[0, [0.06, 0.32, 0.85, 0.0]], [0.15, [0.08, 0.4, 0.95, 0.72]], [0.75, [0.14, 0.52, 1.0, 0.55]], [1, [0.3, 0.7, 1.0, 0.0]]]
    agua_brillo = [[0, [0.1, 0.6, 1.1, 0.0]], [0.15, [0.15, 0.75, 1.3, 0.32]], [1, [0.1, 0.5, 1.0, 0.0]]]
    espuma = [[0, [0.85, 0.96, 1.0, 0.0]], [0.15, [0.85, 0.96, 1.0, 0.7]], [1, [0.9, 0.97, 1.0, 0.0]]]
    gota = [[0, [0.12, 0.42, 0.95, 0.95]], [0.85, [0.15, 0.48, 1.0, 0.85]], [1, [0.2, 0.55, 1.0, 0.0]]]
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    # carga: una bola de agua que gira en la palma
    E += [emisor(nombre='carga_bola', **mano, clip=TOQUE, ventana=[0.55, 1.25], local=True, gira=11.0, tex='chorro', add=False, cantidad=30, vida=0.4,
                 forma='anillo', anillo=[0.1, 0.06], vel=[0.0, 0.05], tam=[0.07, 0.1], rampa=agua, alinear=True, estira=0.5, est_max=2.5)]
    # impacto: corona de salpicaduras, espuma y gotas
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_salpicon', **golpe, tex='gota', add=False, cantidad=120, vida=0.9, forma='esfera', radio=0.05, abre=180, vel=[1.4, 3.2],
                 amort=1.2, grav=[0, -7, 0], tam=[0.04, 0.08], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='impacto_espuma', **golpe, tex='chorro', add=False, cantidad=26, vida=0.75, forma='esfera', radio=0.06, abre=180, vel=[0.6, 1.6],
                 amort=3.0, tam=[0.2, 0.36], curva=CRECE, rampa=espuma, alinear=True, estira=0.6, est_max=2.2)]
    # prisión: torbellino de agua que gira alrededor del objetivo
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_torbellino', **pr, local=True, gira=7.5, tex='chorro', add=False, cantidad=210, vida=1.0, forma='anillo', anillo=[0.27, 0.05],
                 dir=[0, 1, 0], abre=8, vel=[0.55, 0.85], vel_radial=[0.04, 0.14], tam=[0.18, 0.28], curva=[[0, 0.6], [0.3, 1.0], [1, 1.2]], rampa=agua,
                 alinear=True, estira=0.25, est_max=2.5),
          emisor(nombre='prision_torbellino_brillo', **pr, local=True, gira=7.5, tex='chorro', cantidad=100, vida=0.9, forma='anillo', anillo=[0.29, 0.05],
                 dir=[0, 1, 0], abre=8, vel=[0.55, 0.85], vel_radial=[0.04, 0.14], tam=[0.16, 0.24], curva=[[0, 0.6], [0.3, 1.0], [1, 1.2]], rampa=agua_brillo,
                 alinear=True, estira=0.25, est_max=2.5),
          emisor(nombre='prision_espuma', **pr, local=True, gira=7.5, tex='chorro', add=False, cantidad=40, vida=0.6, forma='anillo', anillo=[0.32, 0.06],
                 vel=[0.05, 0.15], tam=[0.1, 0.16], rampa=[[0, [0.85, 0.96, 1.0, 0.0]], [0.2, [0.85, 0.96, 1.0, 0.6]], [1, [0.9, 0.97, 1.0, 0.0]]],
                 alinear=True, estira=0.3, est_max=2.2),
          emisor(nombre='prision_brillo', **pr, local=True, gira=7.5, tex='trazo', cantidad=70, vida=0.55, forma='anillo', anillo=[0.31, 0.7], abre=10,
                 vel=[0.2, 0.5], tam=[0.06, 0.1], rampa=r_add(P['nucleo'], 0.8), alinear=True, estira=1.0, est_max=5),
          emisor(nombre='prision_burbujas', **pr, pos=[0, 0.08, 0], tex='burbuja', add=False, cantidad=26, vida=1.2, forma='caja', caja=[0.12, 0.05, 0.12],
                 vel=[0.3, 0.5], tam=[0.03, 0.06], curva=SUBE_BAJA, rampa=[[0, [0.8, 0.96, 1.0, 0]], [0.15, [0.8, 0.96, 1.0, 0.85]], [1, [0.8, 0.96, 1.0, 0]]], turb=0.05),
          emisor(nombre='prision_gotas', **pr, tex='gota', add=False, cantidad=46, vida=0.7, forma='anillo', anillo=[0.3, 0.75], vel=[0.3, 0.8],
                 vel_tangente=[1.0, 1.6], grav=[0, -6, 0], tam=[0.03, 0.05], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False),
          emisor(nombre='prision_ondas', **pr, pos=[0, 0.01, 0], plano=True, tex='onda', add=False, cantidad=5, vida=1.1, forma='punto', vel=[0, 0],
                 tam=[0.35, 0.45], curva=[[0, 0.4], [1, 2.6]], rampa=[[0, [0.85, 0.96, 1.0, 0.75]], [1, [0.85, 0.96, 1.0, 0.0]]])]
    H += [halo(nombre='prision_remolino', nodo='Escarcha', pos=[0, 0.015, 0], siempre=False, plano=True, con_nodo=True, tex='remolino', add=False, tam=1.25,
               color=[0.8, 0.95, 1.0, 0.7], pulso=0.05, gira=-3.0),
          halo(nombre='prision_remolino_brillo', nodo='Escarcha', pos=[0, 0.02, 0], siempre=False, plano=True, con_nodo=True, tex='remolino', tam=1.3,
               color=[0.15, 0.7, 1.0, 0.5], pulso=0.15, gira=-3.0)]
    # liberación: la columna se rompe en un salpicón
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_salpicon', **fin, pos=[0, 0.3, 0], tex='gota', add=False, cantidad=130, vida=0.85, forma='anillo', anillo=[0.25, 0.6],
                 vel=[0.5, 1.5], vel_radial=[1.0, 2.2], grav=[0, -7, 0], tam=[0.04, 0.07], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='liberacion_espuma', **fin, pos=[0, 0.3, 0], tex='chorro', add=False, cantidad=22, vida=0.8, forma='anillo', anillo=[0.25, 0.5],
                 vel=[0.2, 0.5], vel_radial=[0.6, 1.2], amort=2.5, tam=[0.25, 0.4], curva=CRECE, rampa=espuma)]
    # orbe: esfera de agua que gira y suelta gotas
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    E += [emisor(nombre='orbe_esfera', **ob, local=True, gira=14.0, tex='chorro', add=False, cantidad=80, vida=0.35, forma='esfera', radio=0.13, vel=[0, 0],
                 tam=[0.12, 0.17], rampa=agua, alinear=True, estira=0.6, est_max=2.5),
          emisor(nombre='orbe_esfera_brillo', **ob, local=True, gira=14.0, tex='chorro', cantidad=40, vida=0.35, forma='esfera', radio=0.14, vel=[0, 0],
                 tam=[0.11, 0.15], rampa=agua_brillo, alinear=True, estira=0.6, est_max=2.5),
          emisor(nombre='orbe_brillos', **ob, local=True, gira=14.0, tex='trazo', cantidad=36, vida=0.3, forma='esfera', radio=0.13, vel=[0, 0],
                 tam=[0.05, 0.08], rampa=r_add(P['nucleo'], 0.9), alinear=True, estira=0.8, est_max=4),
          emisor(nombre='orbe_estela', **ob, tex='gota', add=False, cantidad=60, vida=0.5, forma='esfera', radio=0.11, abre=180,
                 vel=[0.1, 0.4], grav=[0, -2.5, 0], tam=[0.03, 0.06], rampa=gota, rot0=False),
          emisor(nombre='orbe_niebla', **ob, tex='humo', add=False, cantidad=26, vida=0.7, forma='esfera', radio=0.1, abre=180,
                 vel=[0.05, 0.15], tam=[0.2, 0.32], curva=CRECE, rampa=AGUA_NIEBLA_R)]
    # drenaje: chorro de agua y gotas que salen del objetivo
    for k in 'ID':
        E += [emisor(nombre='drenaje_agua', nodo=f'Canal{k}0', siempre=False, canal=True, tex='chorro', add=False, cantidad=60, vida=0.55, forma='esfera',
                     radio=0.03, tam=[0.06, 0.1], rampa=agua, alinear=True, estira=0.5, est_max=2.5),
              emisor(nombre='drenaje_gotas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='gota', add=False, cantidad=40, vida=0.6, forma='esfera',
                     radio=0.04, tam=[0.03, 0.05], rampa=gota, rot0=False),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='gota', add=False, cantidad=24, vida=0.4, forma='esfera',
                     radio=0.08, abre=180, vel=[0.3, 0.7], grav=[0, -3, 0], tam=[0.03, 0.05], rampa=gota, rot0=False),
              emisor(nombre='foco_agua', nodo=f'Foco{k}', siempre=False, local=True, gira=10.0, tex='chorro', add=False, cantidad=20, vida=0.35, forma='anillo',
                     anillo=[0.08, 0.02], vel=[0, 0], tam=[0.05, 0.08], rampa=agua, alinear=True, estira=0.5, est_max=2.2)]

def ataques_hielo(A, E, L, H):
    P = PAL['Hielo']
    blanco = [0.88, 0.95, 1.0]
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    E += [emisor(nombre='carga_escarcha', **mano, clip=TOQUE, ventana=[0.55, 1.25], local=True, gira=6.0, tex='cristal', add=False, cantidad=24, vida=0.45,
                 forma='esfera', radio=0.12, vel=[0, 0.03], tam=[0.05, 0.08], curva=POP, rampa=r_alfa(blanco, 0.9), alinear=True, estira=0.6, est_max=2.5),
          emisor(nombre='carga_vaho', **mano, clip=TOQUE, ventana=[0.55, 1.25], tex='humo', add=False, cantidad=12, vida=0.6, forma='esfera', radio=0.08,
                 vel=[0.03, 0.08], tam=[0.12, 0.2], curva=CRECE, rampa=NIEBLA_FRIA_R)]
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_esquirlas', **golpe, tex='cristal', add=False, cantidad=64, vida=0.8, forma='esfera', radio=0.05, abre=180, vel=[1.5, 3.5],
                 amort=1.5, grav=[0, -4, 0], tam=[0.06, 0.12], rampa=r_alfa(blanco, 0.95), alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='impacto_destellos', **golpe, tex='estrella', cantidad=24, vida=0.55, forma='esfera', radio=0.15, vel=[0.3, 1.0], amort=3,
                 tam=[0.1, 0.18], curva=POP, rampa=HIELO_BRILLO_R),
          emisor(nombre='impacto_nube', **golpe, tex='humo', add=False, cantidad=22, vida=1.1, forma='esfera', radio=0.06, abre=180, vel=[0.4, 1.1],
                 amort=2.2, tam=[0.28, 0.48], curva=CRECE, rampa=NIEBLA_FRIA_R)]
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_niebla_giro', **pr, local=True, gira=2.5, tex='humo', add=False, cantidad=34, vida=1.6, forma='anillo', anillo=[0.32, 0.05],
                 vel=[0.08, 0.2], vel_radial=[0.1, 0.25], tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_FRIA_R, suave=0.15),
          emisor(nombre='prision_copos_giro', **pr, local=True, gira=4.0, tex='copo', add=False, cantidad=34, vida=1.2, forma='anillo', anillo=[0.4, 0.85],
                 vel=[0.05, 0.2], tam=[0.04, 0.07], rampa=NIEVE_R, giro=[-3, 3]),
          emisor(nombre='prision_destellos', **pr, pos=[0, 0.42, 0], tex='estrella', cantidad=30, vida=0.5, forma='caja', caja=[0.26, 0.4, 0.26], vel=[0, 0.02],
                 tam=[0.09, 0.17], curva=POP, rampa=HIELO_BRILLO_R),
          emisor(nombre='prision_vaho', **pr, pos=[0, 0.75, 0], tex='humo', add=False, cantidad=12, vida=1.4, forma='esfera', radio=0.12, vel=[0.15, 0.3],
                 tam=[0.2, 0.35], curva=CRECE, rampa=NIEBLA_FRIA_R),
          emisor(nombre='prision_ventisca', **pr, local=True, gira=6.5, tex='trazo', add=False, cantidad=90, vida=0.6, forma='anillo', anillo=[0.4, 0.95],
                 vel=[0.1, 0.3], tam=[0.07, 0.11], rampa=r_alfa([0.9, 0.96, 1.0], 0.75), alinear=True, estira=1.0, est_max=6),
          emisor(nombre='prision_ventisca_brillo', **pr, local=True, gira=6.5, tex='trazo', cantidad=50, vida=0.5, forma='anillo', anillo=[0.36, 0.9],
                 vel=[0.1, 0.3], tam=[0.06, 0.09], rampa=r_add([0.6, 1.2, 2.2], 0.8), alinear=True, estira=1.0, est_max=6),
          emisor(nombre='prision_aura', **pr, pos=[0, 0.4, 0], local=True, tex='suave', cantidad=16, vida=0.8, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.02, 0.06], tam=[0.5, 0.7], rampa=r_add([0.3, 0.7, 1.6], 0.3))]
    H += [halo(nombre='prision_escarcha', nodo='Escarcha', pos=[0, 0.014, 0], siempre=False, plano=True, con_nodo=True, tex='escarcha', add=False, tam=1.7,
               color=[0.85, 0.95, 1.0, 0.85], pulso=0.0),
          halo(nombre='prision_escarcha_brillo', nodo='Escarcha', pos=[0, 0.018, 0], siempre=False, plano=True, con_nodo=True, tex='escarcha', tam=1.75,
               color=[0.3, 0.65, 1.2, 0.4], pulso=0.2)]
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_esquirlas', **fin, pos=[0, 0.35, 0], tex='cristal', add=False, cantidad=100, vida=0.9, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.4, 1.2], vel_radial=[1.2, 2.6], grav=[0, -6, 0], tam=[0.06, 0.12], rampa=r_alfa(blanco, 0.95), alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='liberacion_polvo', **fin, pos=[0, 0.3, 0], tex='humo', add=False, cantidad=20, vida=1.0, forma='caja', caja=[0.2, 0.3, 0.2],
                 vel=[0.1, 0.3], vel_radial=[0.4, 0.9], amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_FRIA_R),
          emisor(nombre='liberacion_brillos', **fin, pos=[0, 0.35, 0], tex='estrella', cantidad=24, vida=0.5, forma='caja', caja=[0.25, 0.35, 0.25],
                 vel=[0.2, 0.6], tam=[0.1, 0.18], curva=POP, rampa=HIELO_BRILLO_R)]
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    E += [emisor(nombre='orbe_cristales', **ob, local=True, gira=9.0, tex='cristal', add=False, cantidad=34, vida=0.5, forma='esfera', radio=0.13, vel=[0, 0],
                 tam=[0.06, 0.1], curva=POP, rampa=r_alfa(blanco, 0.95), alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='orbe_escarcha', **ob, tex='suave', cantidad=60, vida=0.45, forma='esfera', radio=0.09, abre=180, vel=[0.02, 0.12],
                 tam=[0.08, 0.14], curva=[[0, 1], [1, 0.2]], rampa=[[0, [1.2, 1.8, 2.4, 0.6]], [1, [0.6, 1.0, 1.6, 0]]]),
          emisor(nombre='orbe_copos', **ob, tex='copo', add=False, cantidad=30, vida=0.8, forma='esfera', radio=0.1, abre=180, vel=[0.05, 0.2],
                 tam=[0.04, 0.07], rampa=NIEVE_R, giro=[-3, 3]),
          emisor(nombre='orbe_vaho', **ob, tex='humo', add=False, cantidad=20, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.03, 0.1],
                 tam=[0.18, 0.3], curva=CRECE, rampa=NIEBLA_FRIA_R)]
    for k in 'ID':
        E += [emisor(nombre='drenaje_hielo', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=60, vida=0.6, forma='esfera', radio=0.03,
                     tam=[0.06, 0.1], rampa=[[0, [1.2, 1.8, 2.4, 0.7]], [1, [0.8, 1.3, 2.0, 0.2]]]),
              emisor(nombre='drenaje_cristales', nodo=f'Canal{k}0', siempre=False, canal=True, tex='cristal', add=False, cantidad=30, vida=0.6, forma='esfera',
                     radio=0.05, tam=[0.04, 0.07], rampa=r_alfa(blanco, 0.9), alinear=True, estira=0.5, est_max=2.5),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='copo', add=False, cantidad=16, vida=0.5, forma='esfera',
                     radio=0.08, abre=180, vel=[0.2, 0.5], tam=[0.04, 0.06], rampa=NIEVE_R, giro=[-3, 3]),
              emisor(nombre='foco_hielo', nodo=f'Foco{k}', siempre=False, tex='copo', add=False, cantidad=12, vida=0.5, forma='esfera', radio=0.06, abre=180,
                     vel=[0.05, 0.12], tam=[0.05, 0.08], rampa=NIEVE_R, giro=[-3, 3])]

def ataques_naturaleza(A, E, L, H):
    P = PAL['Naturaleza']
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    E += [emisor(nombre='carga_hojas', **mano, clip=TOQUE, ventana=[0.55, 1.25], local=True, gira=8.0, tex='hoja', add=False, cantidad=22, vida=0.5,
                 forma='anillo', anillo=[0.16, 0.08], vel=[0, 0.05], vel_radial=[-0.25, -0.15], tam=[0.05, 0.08], rampa=HOJA_R, giro=[-4, 4], variacion=0.3)]
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_hojas', **golpe, tex='hoja', add=False, cantidad=64, vida=1.1, forma='esfera', radio=0.06, abre=180, vel=[1.0, 2.6],
                 amort=2.2, grav=[0, -0.8, 0], tam=[0.07, 0.12], rampa=HOJA_R, giro=[-8, 8], variacion=0.3),
          emisor(nombre='impacto_petalos', **golpe, tex='hoja', add=False, cantidad=30, vida=1.1, forma='esfera', radio=0.06, abre=180, vel=[0.8, 2.0],
                 amort=2.2, grav=[0, -0.6, 0], tam=[0.05, 0.08], rampa=PETALO_R, giro=[-8, 8]),
          emisor(nombre='impacto_esporas', **golpe, tex='suave', cantidad=50, vida=0.9, forma='esfera', radio=0.06, abre=180, vel=[0.5, 1.8],
                 amort=2.0, tam=[0.035, 0.06], rampa=POLEN_R)]
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_hojas_giro', **pr, local=True, gira=4.5, tex='hoja', add=False, cantidad=90, vida=1.5, forma='anillo', anillo=[0.34, 0.1],
                 vel=[0.55, 0.9], vel_radial=[0.0, 0.1], tam=[0.08, 0.13], rampa=HOJA_R, giro=[-5, 5], variacion=0.3),
          emisor(nombre='prision_enredadera', **pr, local=True, gira=3.2, tex='trazo', cantidad=90, vida=0.9, forma='anillo', anillo=[0.3, 0.0],
                 vel=[0.95, 1.35], tam=[0.07, 0.1], rampa=r_add([0.5, 1.8, 0.35], 0.9), alinear=True, estira=1.2, est_max=6),
          emisor(nombre='prision_aura', **pr, pos=[0, 0.4, 0], local=True, tex='suave', cantidad=16, vida=0.9, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.03, 0.08], tam=[0.5, 0.7], rampa=r_add([0.25, 0.9, 0.15], 0.3)),
          emisor(nombre='prision_petalos_giro', **pr, local=True, gira=3.5, tex='hoja', add=False, cantidad=20, vida=1.3, forma='anillo', anillo=[0.36, 0.3],
                 vel=[0.2, 0.4], tam=[0.04, 0.07], rampa=PETALO_R, giro=[-5, 5]),
          emisor(nombre='prision_esporas', **pr, tex='suave', cantidad=44, vida=1.3, forma='anillo', anillo=[0.3, 0.45], vel=[0.25, 0.5], tam=[0.03, 0.05],
                 rampa=POLEN_R, turb=0.08),
          emisor(nombre='prision_brotes', **pr, pos=[0, 0.02, 0], tex='trazo', cantidad=26, vida=0.6, forma='anillo', anillo=[0.32, 0.0], vel=[0.6, 1.0],
                 tam=[0.05, 0.08], rampa=r_add(P['medio'], 0.8), alinear=True, estira=1.0, est_max=5)]
    H += [halo(nombre='prision_runas', nodo='Escarcha', pos=[0, 0.014, 0], siempre=False, plano=True, con_nodo=True, tex='runas', tam=1.45,
               color=[0.4, 1.5, 0.3, 0.8], pulso=0.15, gira=0.6)]
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_hojas', **fin, pos=[0, 0.35, 0], tex='hoja', add=False, cantidad=70, vida=1.2, forma='caja', caja=[0.25, 0.35, 0.25],
                 vel=[0.4, 1.0], vel_radial=[0.8, 1.8], amort=1.5, grav=[0, -0.8, 0], tam=[0.07, 0.11], rampa=HOJA_R, giro=[-8, 8], variacion=0.3),
          emisor(nombre='liberacion_petalos', **fin, pos=[0, 0.35, 0], tex='hoja', add=False, cantidad=30, vida=1.2, forma='caja', caja=[0.25, 0.35, 0.25],
                 vel=[0.3, 0.8], vel_radial=[0.6, 1.4], amort=1.5, grav=[0, -0.6, 0], tam=[0.05, 0.08], rampa=PETALO_R, giro=[-8, 8]),
          emisor(nombre='liberacion_esporas', **fin, pos=[0, 0.35, 0], tex='suave', cantidad=40, vida=1.0, forma='caja', caja=[0.25, 0.35, 0.25],
                 vel=[0.2, 0.6], vel_radial=[0.3, 0.8], amort=1.5, tam=[0.035, 0.06], rampa=POLEN_R)]
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    E += [emisor(nombre='orbe_hojas_giro', **ob, local=True, gira=8.0, tex='hoja', add=False, cantidad=34, vida=0.5, forma='esfera', radio=0.15, vel=[0, 0],
                 tam=[0.06, 0.1], rampa=HOJA_R, giro=[-4, 4], variacion=0.3),
          emisor(nombre='orbe_hojas', **ob, tex='hoja', add=False, cantidad=30, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.1, 0.35],
                 tam=[0.06, 0.1], rampa=HOJA_R, giro=[-4, 4], variacion=0.25),
          emisor(nombre='orbe_polen', **ob, tex='suave', cantidad=40, vida=0.6, forma='esfera', radio=0.1, abre=180, vel=[0.05, 0.2],
                 tam=[0.03, 0.05], rampa=POLEN_R)]
    for k in 'ID':
        E += [emisor(nombre='drenaje_polen', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=60, vida=0.6, forma='esfera', radio=0.03,
                     tam=[0.035, 0.06], rampa=POLEN_R),
              emisor(nombre='drenaje_hojas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='hoja', add=False, cantidad=24, vida=0.6, forma='esfera',
                     radio=0.05, tam=[0.04, 0.07], rampa=HOJA_R, giro=[-5, 5], variacion=0.3),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='hoja', add=False, cantidad=14, vida=0.5, forma='esfera',
                     radio=0.08, abre=180, vel=[0.2, 0.5], tam=[0.05, 0.08], rampa=PETALO_R, giro=[-5, 5]),
              emisor(nombre='foco_petalos', nodo=f'Foco{k}', siempre=False, tex='hoja', add=False, cantidad=12, vida=0.6, forma='esfera', radio=0.06, abre=180,
                     vel=[0.05, 0.15], tam=[0.04, 0.06], rampa=PETALO_R, giro=[-4, 4])]

def ataques_luz(A, E, L, H):
    P = PAL['Luz']
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    E += [emisor(nombre='carga_estrellas', **mano, clip=TOQUE, ventana=[0.55, 1.25], tex='estrella', cantidad=16, vida=0.4, forma='esfera', radio=0.16,
                 vel=[0, 0.02], tam=[0.08, 0.14], curva=POP, rampa=LUZ_ESTRELLA_R)]
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_rayos', **golpe, tex='trazo', cantidad=34, vida=0.4, forma='esfera', radio=0.04, abre=180, vel=[3.0, 6.0], amort=4.0,
                 tam=[0.08, 0.12], rampa=r_add(P['nucleo']), alinear=True, estira=1.5, est_max=9),
          emisor(nombre='impacto_motas', **golpe, tex='suave', cantidad=60, vida=0.9, forma='esfera', radio=0.05, abre=180, vel=[0.5, 1.6], amort=2.0,
                 tam=[0.04, 0.08], rampa=LUZ_MOTA_R),
          emisor(nombre='impacto_estrellas', **golpe, tex='estrella', cantidad=22, vida=0.6, forma='esfera', radio=0.2, vel=[0.2, 0.8], amort=3.0,
                 tam=[0.1, 0.2], curva=POP, rampa=LUZ_ESTRELLA_R)]
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_pilar', **pr, pos=[0, 1.7, 0], local=True, tex='trazo', cantidad=56, vida=0.45, forma='disco', radio=0.3, dir=[0, -1, 0], abre=2,
                 vel=[2.6, 4.0], tam=[0.07, 0.11], rampa=r_add(P['nucleo'], 0.9), alinear=True, estira=1.1, est_max=9),
          emisor(nombre='prision_columna', **pr, pos=[0, 0.7, 0], local=True, tex='suave', cantidad=18, vida=0.8, forma='caja', caja=[0.16, 0.6, 0.16],
                 vel=[0.05, 0.1], tam=[0.45, 0.65], rampa=r_add(P['medio'], 0.22)),
          emisor(nombre='prision_motas', **pr, local=True, gira=2.0, tex='suave', cantidad=60, vida=1.2, forma='anillo', anillo=[0.28, 0.1], abre=5,
                 vel=[0.5, 0.9], tam=[0.05, 0.09], rampa=LUZ_MOTA_R),
          emisor(nombre='prision_estrellas', **pr, pos=[0, 0.45, 0], tex='estrella', cantidad=18, vida=0.6, forma='caja', caja=[0.3, 0.45, 0.3], vel=[0, 0.05],
                 tam=[0.1, 0.18], curva=POP, rampa=LUZ_ESTRELLA_R)]
    H += [halo(nombre='prision_runas', nodo='Escarcha', pos=[0, 0.014, 0], siempre=False, plano=True, con_nodo=True, tex='runas', tam=1.55,
               color=[1.7, 1.25, 0.45, 0.9], pulso=0.1, gira=0.8)]
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_destello', **fin, pos=[0, 0.4, 0], tex='destello', cantidad=2, vida=0.35, forma='punto', vel=[0, 0], tam=[1.3, 1.5],
                 curva=[[0, 0.5], [0.15, 1.0], [1, 1.2]], rampa=r_flash(P['nucleo']), rot0=False),
          emisor(nombre='liberacion_motas', **fin, pos=[0, 0.4, 0], tex='suave', cantidad=80, vida=1.0, forma='caja', caja=[0.25, 0.4, 0.25],
                 vel=[0.3, 0.8], vel_radial=[0.6, 1.6], amort=2.0, tam=[0.04, 0.08], rampa=LUZ_MOTA_R),
          emisor(nombre='liberacion_rayos', **fin, pos=[0, 0.4, 0], tex='trazo', cantidad=24, vida=0.4, forma='esfera', radio=0.05, abre=180, vel=[3.0, 5.0],
                 amort=4.0, tam=[0.08, 0.12], rampa=r_add(P['nucleo']), alinear=True, estira=1.5, est_max=9)]
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    H += [halo(nombre='orbe_destello', nodo='Orbe', siempre=False, con_nodo=True, tex='destello', tam=1.1, color=P['nucleo'] + [0.8], pulso=0.25)]
    E += [emisor(nombre='orbe_rayos', **ob, local=True, gira=6.0, tex='trazo', cantidad=24, vida=0.25, forma='esfera', radio=0.04, vel=[0, 0],
                 vel_radial=[0.6, 1.0], tam=[0.06, 0.09], rampa=r_add(P['nucleo'], 0.9), alinear=True, estira=2.0, est_max=6),
          emisor(nombre='orbe_estela', **ob, tex='suave', cantidad=60, vida=0.5, forma='esfera', radio=0.06, abre=180, vel=[0.02, 0.1],
                 tam=[0.1, 0.18], curva=[[0, 1], [1, 0.2]], rampa=LUZ_MOTA_R),
          emisor(nombre='orbe_estrellas', **ob, tex='estrella', cantidad=16, vida=0.4, forma='esfera', radio=0.12, vel=[0, 0.05], tam=[0.08, 0.14],
                 rampa=LUZ_ESTRELLA_R)]
    for k in 'ID':
        E += [emisor(nombre='drenaje_luz', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=60, vida=0.5, forma='esfera', radio=0.03,
                     tam=[0.05, 0.09], rampa=LUZ_MOTA_R),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='estrella', cantidad=12, vida=0.4, forma='esfera',
                     radio=0.1, vel=[0, 0.05], tam=[0.08, 0.14], curva=POP, rampa=LUZ_ESTRELLA_R)]

def ataques_oscuridad(A, E, L, H):
    P = PAL['Oscuridad']
    LLAMA_OSCURA = [[0, [1.8, 0.1, 0.05, 0.0]], [0.1, [2.8, 0.14, 0.07, 0.85]], [0.45, [1.3, 0.03, 0.02, 0.55]], [1, [0.25, 0.0, 0.0, 0.0]]]
    LLAMA_NEGRA = [[0, [0.03, 0.0, 0.01, 0.0]], [0.12, [0.03, 0.0, 0.01, 0.9]], [0.7, [0.05, 0.0, 0.02, 0.7]], [1, [0.08, 0.01, 0.02, 0.0]]]
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    E += [emisor(nombre='carga_humo', **mano, clip=TOQUE, ventana=[0.55, 1.25], tex='humo', add=False, cantidad=16, vida=0.45, forma='esfera', radio=0.3,
                 vel=[0, 0], vel_radial=[-0.6, -0.5], tam=[0.18, 0.28], curva=[[0, 1.2], [1, 0.4]], rampa=HUMO_NEGRO_R)]
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_humo', **golpe, tex='humo', add=False, cantidad=26, vida=1.2, forma='esfera', radio=0.08, abre=180, vel=[0.6, 1.6],
                 amort=2.5, tam=[0.3, 0.55], curva=CRECE, rampa=HUMO_NEGRO_R, suave=0.15),
          emisor(nombre='impacto_sangre', **golpe, tex='gota', add=False, cantidad=70, vida=0.85, forma='esfera', radio=0.06, abre=180, vel=[1.2, 3.0],
                 amort=1.0, grav=[0, -7, 0], tam=[0.04, 0.08], rampa=SANGRE_R, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='impacto_brasas', **golpe, tex='chispa', cantidad=44, vida=0.8, forma='esfera', radio=0.05, abre=180, vel=[1.2, 2.8],
                 amort=1.5, tam=[0.03, 0.06], rampa=ROJO_BRASA_R)]
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_llamas_negras', **pr, tex='llama', add=False, cantidad=120, vida=0.8, forma='anillo', anillo=[0.31, 0.05], abre=8,
                 vel=[0.9, 1.6], grav=[0, 0.8, 0], tam=[0.2, 0.34], curva=LLAMA_C, rampa=LLAMA_NEGRA, giro=[-1, 1], turb=0.05),
          emisor(nombre='prision_llamas_oscuras', **pr, tex='llama', cantidad=100, vida=0.7, forma='anillo', anillo=[0.28, 0.05], abre=8,
                 vel=[0.85, 1.45], grav=[0, 0.8, 0], tam=[0.15, 0.26], curva=LLAMA_C, rampa=LLAMA_OSCURA, giro=[-1, 1], turb=0.05),
          emisor(nombre='prision_humo_giro', **pr, local=True, gira=3.5, tex='humo', add=False, cantidad=60, vida=1.3, forma='anillo', anillo=[0.3, 0.3],
                 vel=[0.35, 0.6], vel_radial=[0.05, 0.15], tam=[0.32, 0.5], curva=CRECE, rampa=[[0, [0.02, 0.0, 0.01, 0.0]], [0.25, [0.03, 0.0, 0.01, 0.7]],
                 [1, [0.05, 0.01, 0.02, 0.0]]], suave=0.12),
          emisor(nombre='prision_brasas_giro', **pr, local=True, gira=4.5, tex='chispa', cantidad=64, vida=1.0, forma='anillo', anillo=[0.35, 0.5],
                 vel=[0.3, 0.7], tam=[0.03, 0.06], rampa=ROJO_BRASA_R),
          emisor(nombre='prision_zarcillos', **pr, local=True, gira=2.5, tex='trazo', cantidad=34, vida=0.6, forma='anillo', anillo=[0.28, 0.0],
                 vel=[0.8, 1.2], tam=[0.08, 0.12], rampa=r_add(P['medio'], 0.9), alinear=True, estira=1.0, est_max=5)]
    H += [halo(nombre='prision_runas', nodo='Escarcha', pos=[0, 0.014, 0], siempre=False, plano=True, con_nodo=True, tex='runas', tam=1.5,
               color=[1.7, 0.08, 0.06, 0.95], pulso=0.25, gira=-0.7)]
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_humo', **fin, pos=[0, 0.35, 0], tex='humo', add=False, cantidad=26, vida=1.1, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.2, 0.5], vel_radial=[0.6, 1.2], amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=HUMO_NEGRO_R),
          emisor(nombre='liberacion_brasas', **fin, pos=[0, 0.35, 0], tex='chispa', cantidad=60, vida=0.9, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.3, 0.9], vel_radial=[0.8, 2.0], amort=1.5, tam=[0.03, 0.06], rampa=ROJO_BRASA_R),
          emisor(nombre='liberacion_sangre', **fin, pos=[0, 0.4, 0], tex='gota', add=False, cantidad=40, vida=0.8, forma='caja', caja=[0.2, 0.3, 0.2],
                 vel=[0.4, 1.0], vel_radial=[0.8, 1.8], grav=[0, -7, 0], tam=[0.04, 0.07], rampa=SANGRE_R, alinear=True, estira=0.9, est_max=4, rot0=False)]
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    E += [emisor(nombre='orbe_brasas_giro', **ob, local=True, gira=10.0, tex='chispa', cantidad=44, vida=0.4, forma='esfera', radio=0.14, vel=[0, 0],
                 tam=[0.03, 0.06], rampa=ROJO_BRASA_R),
          emisor(nombre='orbe_llamas_oscuras', **ob, tex='llama', cantidad=70, vida=0.35, forma='esfera', radio=0.08, abre=180, vel=[0.05, 0.2],
                 grav=[0, 0.8, 0], tam=[0.13, 0.22], curva=LLAMA_C, rampa=LLAMA_OSCURA, giro=[-2, 2]),
          emisor(nombre='orbe_humo', **ob, tex='humo', add=False, cantidad=40, vida=0.75, forma='esfera', radio=0.1, abre=180, vel=[0.03, 0.12],
                 tam=[0.24, 0.4], curva=CRECE, rampa=HUMO_NEGRO_R),
          emisor(nombre='orbe_estela', **ob, tex='trazo', cantidad=30, vida=0.35, forma='esfera', radio=0.08, vel=[0, 0.02], tam=[0.06, 0.1],
                 rampa=r_add(P['medio'], 0.8))]
    for k in 'ID':
        E += [emisor(nombre='drenaje_almas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='chispa', cantidad=64, vida=0.55, forma='esfera', radio=0.035,
                     tam=[0.04, 0.07], rampa=ROJO_BRASA_R),
              emisor(nombre='drenaje_humo', nodo=f'Canal{k}0', siempre=False, canal=True, tex='humo', add=False, cantidad=24, vida=0.6, forma='esfera', radio=0.04,
                     tam=[0.1, 0.16], rampa=HUMO_NEGRO_R),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='gota', add=False, cantidad=14, vida=0.45, forma='esfera',
                     radio=0.08, abre=180, vel=[0.3, 0.6], grav=[0, -4, 0], tam=[0.03, 0.05], rampa=SANGRE_R, rot0=False)]

def ataques_neutro(A, E, L, H):
    P = PAL['Sin_elemento']
    FATUO = [[0, [0.15, 0.32, 1.0, 0.0]], [0.1, [0.25, 0.48, 1.25, 0.6]], [0.5, [0.14, 0.3, 0.9, 0.42]], [1, [0.05, 0.08, 0.3, 0.0]]]
    mano = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1])
    E += [emisor(nombre='carga_niebla', **mano, clip=TOQUE, ventana=[0.55, 1.25], tex='humo', add=False, cantidad=14, vida=0.45, forma='esfera', radio=0.28,
                 vel=[0, 0], vel_radial=[-0.55, -0.45], tam=[0.16, 0.26], curva=[[0, 1.2], [1, 0.4]], rampa=NIEBLA_R)]
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25)
    E += [emisor(nombre='impacto_almas', **golpe, tex='trazo', cantidad=40, vida=0.8, forma='esfera', radio=0.05, abre=180, vel=[0.8, 2.2], amort=2.0,
                 tam=[0.06, 0.1], rampa=ALMA_R, alinear=True, estira=1.4, est_max=5),
          emisor(nombre='impacto_motas', **golpe, tex='suave', cantidad=34, vida=0.9, forma='esfera', radio=0.05, abre=180, vel=[0.6, 1.6], amort=2.0,
                 tam=[0.05, 0.09], rampa=ALMA_R),
          emisor(nombre='impacto_niebla', **golpe, tex='humo', add=False, cantidad=26, vida=1.1, forma='esfera', radio=0.08, abre=180, vel=[0.5, 1.4],
                 amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_R)]
    pr = dict(nodo='Escarcha', siempre=False, umbral=0.1)
    E += [emisor(nombre='prision_fuego_fatuo', **pr, tex='llama', cantidad=100, vida=0.85, forma='anillo', anillo=[0.31, 0.05], abre=8,
                 vel=[0.9, 1.55], grav=[0, 0.7, 0], tam=[0.17, 0.3], curva=LLAMA_C, rampa=FATUO, giro=[-1, 1], turb=0.06),
          emisor(nombre='prision_almas_giro', **pr, local=True, gira=5.0, tex='trazo', cantidad=46, vida=1.0, forma='anillo', anillo=[0.3, 0.7],
                 vel=[0.15, 0.3], tam=[0.05, 0.09], rampa=ALMA_R, alinear=True, estira=0.8, est_max=4),
          emisor(nombre='prision_niebla_giro', **pr, local=True, gira=2.5, tex='humo', add=False, cantidad=32, vida=1.6, forma='anillo', anillo=[0.3, 0.1],
                 vel=[0.15, 0.3], vel_radial=[0.05, 0.1], tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_R, suave=0.12),
          emisor(nombre='prision_espiritus', **pr, tex='trazo', cantidad=26, vida=0.5, forma='anillo', anillo=[0.25, 0.2], vel=[0.8, 1.3],
                 tam=[0.05, 0.08], rampa=ALMA_R, alinear=True, estira=1.2, est_max=6)]
    H += [halo(nombre='prision_runas', nodo='Escarcha', pos=[0, 0.014, 0], siempre=False, plano=True, con_nodo=True, tex='runas', tam=1.45,
               color=[0.9, 1.1, 1.6, 0.75], pulso=0.15, gira=0.5)]
    fin = dict(nodo='Escarcha', siempre=False, al_apagar=True, umbral=0.9)
    E += [emisor(nombre='liberacion_almas', **fin, pos=[0, 0.35, 0], tex='trazo', cantidad=50, vida=0.9, forma='caja', caja=[0.22, 0.35, 0.22],
                 vel=[0.3, 0.8], vel_radial=[0.8, 1.8], amort=2.0, tam=[0.06, 0.1], rampa=ALMA_R, alinear=True, estira=1.4, est_max=5),
          emisor(nombre='liberacion_niebla', **fin, pos=[0, 0.3, 0], tex='humo', add=False, cantidad=22, vida=1.1, forma='caja', caja=[0.2, 0.3, 0.2],
                 vel=[0.1, 0.3], vel_radial=[0.4, 0.9], amort=2.0, tam=[0.3, 0.5], curva=CRECE, rampa=NIEBLA_R)]
    ob = dict(nodo='Orbe', siempre=False, umbral=0.1)
    E += [emisor(nombre='orbe_fatuo', **ob, tex='llama', cantidad=70, vida=0.35, forma='esfera', radio=0.07, abre=180, vel=[0.05, 0.2],
                 grav=[0, 0.8, 0], tam=[0.12, 0.2], curva=LLAMA_C, rampa=FATUO, giro=[-2, 2]),
          emisor(nombre='orbe_almas_giro', **ob, local=True, gira=9.0, tex='trazo', cantidad=34, vida=0.45, forma='esfera', radio=0.14, vel=[0, 0],
                 tam=[0.05, 0.08], rampa=ALMA_R, alinear=True, estira=0.8, est_max=4),
          emisor(nombre='orbe_niebla', **ob, tex='humo', add=False, cantidad=34, vida=0.7, forma='esfera', radio=0.1, abre=180, vel=[0.03, 0.12],
                 tam=[0.2, 0.32], curva=CRECE, rampa=NIEBLA_R),
          emisor(nombre='orbe_almas', **ob, tex='suave', cantidad=30, vida=0.5, forma='esfera', radio=0.08, abre=180, vel=[0.05, 0.2],
                 tam=[0.05, 0.09], rampa=ALMA_R)]
    for k in 'ID':
        E += [emisor(nombre='drenaje_almas', nodo=f'Canal{k}0', siempre=False, canal=True, tex='suave', cantidad=56, vida=0.6, forma='esfera', radio=0.035,
                     tam=[0.05, 0.09], rampa=ALMA_R),
              emisor(nombre='drenaje_origen', nodo=f'Canal{k}0', pos=[0, 0.64, 0], siempre=False, tex='humo', add=False, cantidad=12, vida=0.5, forma='esfera',
                     radio=0.08, abre=180, vel=[0.1, 0.3], tam=[0.14, 0.22], curva=CRECE, rampa=NIEBLA_R),
              emisor(nombre='foco_niebla', nodo=f'Foco{k}', siempre=False, tex='humo', add=False, cantidad=12, vida=0.6, forma='esfera', radio=0.05, abre=180,
                     vel=[0.03, 0.1], tam=[0.12, 0.2], curva=CRECE, rampa=NIEBLA_R)]

ATAQUES = {'Agua': ataques_agua, 'Hielo': ataques_hielo, 'Naturaleza': ataques_naturaleza, 'Luz': ataques_luz,
           'Oscuridad': ataques_oscuridad, 'Sin_elemento': ataques_neutro}

def efectos_de(elem, A, version=4):
    """Emisores, luces y halos de cada elemento. A = anclas del cuerpo (anclas_cuerpo).
    version=5 con el agua: habilidades propias del Espectro de la Marea (burbuja, burbuja abisal, cañón de marea)."""
    if elem == 'Agua' and version >= 5:
        return efectos_marea(A)
    d = _efectos_v3(elem, A)
    if elem in ATAQUES:
        def es_ataque(nodo): return nodo in ('Orbe', 'Choque', 'Escarcha') or nodo.startswith(('Canal', 'Foco'))
        d['emisores'] = [e for e in d['emisores'] if not es_ataque(e['nodo'])]
        d['halos'] = [h for h in d['halos'] if not es_ataque(h['nodo'])]
        d['luces'] = [l for l in d['luces'] if not es_ataque(l['nodo'])]
        _comun(elem, A, d['emisores'], d['luces'], d['halos'])
        ATAQUES[elem](A, d['emisores'], d['luces'], d['halos'])
    return d

# ------------------------------------------------------------------ simulación (para el video)
def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

class Simulador:
    """Simula los emisores como lo hará CPUParticles3D en Godot (azar repetible por partícula)."""
    def __init__(self, esc, defs, fps=30):
        self.esc = esc; self.defs = defs; self.fps = fps
        self.nombres = [n['name'] for n in esc.nodos]
        self.idx = {n: i for i, n in enumerate(self.nombres)}
        self.cache = {}
        self.anim = None

    def fijar(self, anim):
        if anim != self.anim:
            self.anim = anim; self.cache = {}

    def mundo(self, t):
        k = int(round(t*self.fps*2))      # cada medio cuadro
        clave = (self.anim, k)
        if clave not in self.cache:
            self.cache[clave] = self.esc.pose(self.anim, max(0.0, k/(self.fps*2)))
        return self.cache[clave]

    def nodo(self, t, nombre):
        return self.mundo(t)[self.idx[nombre]]

    def escala(self, t, nombre):
        return float(np.linalg.norm(self.nodo(t, nombre)[:3, :3], axis=0).mean())

    def visible(self, t, nombre, umbral):
        return float(np.linalg.norm(self.nodo(t, nombre)[:3, :3], axis=0).min()) > umbral

    def en_ventana(self, d, t):
        if d.get('clip') and d['clip'] != self.anim: return False
        v = d.get('ventana')
        return v is None or (v[0] <= t <= v[1])

    def activo(self, d, t):
        return self.en_ventana(d, t) and (d['siempre'] or self.visible(t, d['nodo'], d['umbral']))

    def _centro(self, d, M):
        if d.get('sin_escala'):
            R, _ = ortonormal(M); return R @ np.asarray(d['pos'], float) + M[:3, 3]
        return M[:3, :3] @ np.asarray(d['pos'], float) + M[:3, 3]

    def particulas(self, t):
        P = dict(pos=[], tam=[], rot=[], tex=[], col=[], add=[], suave=[], dir=[], estira=[])
        planos = []
        for ei, e in enumerate(self.defs['emisores']):
            self._emisor(ei, e, t, P, planos)
        for hi, h in enumerate(self.defs['halos']):
            if not self.activo(h, t): continue
            M = self.nodo(t, h['nodo'])
            c = self._centro(h, M)
            f = 1.0
            if h.get('curva_t'): f *= float(tramo(h['curva_t'], t))
            if h.get('con_nodo') == 'libre': f *= self.escala(t, h['nodo'])
            elif h.get('con_nodo'): f *= min(1.0, self.escala(t, h['nodo']))
            if f <= 0.003: continue
            pul = 1 + h['pulso']*math.sin(t*5.3 + hi)
            col = np.array(h['color'], float); col[3] *= pul*min(1.0, f*1.5)
            tam = h['tam']*pul*f
            if h['plano']:
                s = tam/2; a = t*h['gira']
                u = np.array([math.cos(a), 0, math.sin(a)])*s; v = np.array([-math.sin(a), 0, math.cos(a)])*s
                planos.append(([c - u - v, c + u - v, c + u + v, c - u + v], TEX[h['tex']], list(col), h['add']))
            else:
                P['pos'].append(c); P['tam'].append(tam); P['rot'].append(0.0); P['tex'].append(TEX[h['tex']])
                P['col'].append(col); P['add'].append(h['add']); P['suave'].append(0.1); P['dir'].append(np.zeros(3)); P['estira'].append(1.0)
        if P['pos']:
            out = {k: np.array(v, float) for k, v in P.items()}
            out['add'] = out['add'].astype(bool)
            if getattr(self, 'suelo', None) is not None:       # el piso del juego tapa lo que cae bajo el suelo
                ok = out['pos'][:, 1] > self.suelo
                out = {k: x[ok] for k, x in out.items()}
        else:
            out = dict(pos=np.zeros((0, 3)), tam=np.zeros(0), rot=np.zeros(0), tex=np.zeros(0), col=np.zeros((0, 4)), add=np.zeros(0, bool),
                       suave=np.zeros(0), dir=np.zeros((0, 3)), estira=np.zeros(0))
        return out, planos

    def luces(self, t):
        out = []
        for li, l in enumerate(self.defs['luces']):
            if not self.activo(l, t): continue
            M = self.nodo(t, l['nodo'])
            R, _ = ortonormal(M)
            c = R @ np.asarray(l['pos'], float) + M[:3, 3]
            e = l['energia']*(1 + l['parpadeo']*(0.6*math.sin(t*23 + li) + 0.4*math.sin(t*37 + 2*li)))
            if l.get('curva_t'): e *= float(tramo(l['curva_t'], t))
            if l.get('con_nodo') == 'libre': e *= self.escala(t, l['nodo'])
            elif l.get('con_nodo'): e *= min(1.0, self.escala(t, l['nodo']))
            if e > 0.01: out.append((c, np.asarray(l['color'], float), e, l['alcance']))
        return out

    def _largo(self, t, nodo, punta):
        return float(np.linalg.norm(self.nodo(t, punta)[:3, 3] - self.nodo(t, nodo)[:3, 3]))

    def _borde(self, e, t):
        """Momento del último encendido (una_vez) o apagado (al_apagar) del nodo dentro de la vida."""
        paso = 1.0/self.fps
        k = 0
        while k*paso <= e['vida'] + paso:
            ta = t - k*paso; tb = ta - paso
            if tb < 0: return None
            va = self.activo(e, ta); vb = self.activo(e, tb)
            if e['una_vez'] and va and not vb: return ta
            if e['al_apagar'] and vb and not va: return tb
            k += 1
        return None

    def _emisor(self, ei, e, t, P, planos):
        vida = e['vida']; n = e['cantidad']; dte = vida/n
        if e['una_vez'] or e['al_apagar']:
            te = self._borde(e, t)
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
        if not (e['una_vez'] or e['al_apagar']):
            act = np.array([self.activo(e, x) for x in tk])
            if not act.any(): return
            ks = ks[act]; tk = tk[act]; edad = edad[act]
        m = len(ks)
        r = [azar(ks, ei + 1, s) for s in range(14)]
        # forma de emisión (en el espacio del emisor)
        forma = e['forma']
        if forma == 'esfera':
            d = np.stack([r[0]*2 - 1, r[1]*2 - 1, r[2]*2 - 1], 1)
            d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            off = d*(r[3]**(1/3))[:, None]*e['radio']
        elif forma == 'caja':
            off = (np.stack([r[0], r[1], r[2]], 1)*2 - 1)*np.asarray(e['caja'], float)
        elif forma == 'anillo':
            a = r[0]*2*math.pi
            off = np.stack([np.cos(a)*e['anillo'][0]*(0.85 + 0.15*r[1]), r[2]*e['anillo'][1], np.sin(a)*e['anillo'][0]*(0.85 + 0.15*r[1])], 1)
        elif forma == 'superficie':          # sobre la superficie de una esfera
            zz = r[0]*2 - 1; ph_ = r[1]*2*math.pi; rr_ = np.sqrt(np.clip(1 - zz*zz, 0, 1))
            off = np.stack([rr_*np.cos(ph_), zz, rr_*np.sin(ph_)], 1)*e['radio']
        elif forma == 'disco':
            a = r[0]*2*math.pi; rr = np.sqrt(r[1])*e['radio']
            off = np.stack([np.cos(a)*rr, np.zeros(m), np.sin(a)*rr], 1)
        else:
            off = np.zeros((m, 3))
        nrm = np.linalg.norm(off, axis=1, keepdims=True)
        u_off = np.where(nrm > 1e-6, off/np.maximum(nrm, 1e-9), 0.0)
        h_off = off*np.array([1, 0, 1]); hn = np.linalg.norm(h_off, axis=1, keepdims=True)
        tang = np.where(hn > 1e-6, np.stack([-h_off[:, 2], np.zeros(m), h_off[:, 0]], 1)/np.maximum(hn, 1e-9), 0.0)
        # dirección con apertura
        ab = math.radians(e['abre'])
        cth = 1 - r[4]*(1 - math.cos(ab)); sth = np.sqrt(np.clip(1 - cth*cth, 0, 1)); ph = r[5]*2*math.pi
        d0 = np.asarray(e['dir'], float); d0 = d0/max(np.linalg.norm(d0), 1e-9)
        a1 = np.cross(d0, [0, 1, 0] if abs(d0[1]) < 0.9 else [1, 0, 0]); a1 /= np.linalg.norm(a1); a2 = np.cross(d0, a1)
        vdir = d0[None, :]*cth[:, None] + (a1[None, :]*np.cos(ph)[:, None] + a2[None, :]*np.sin(ph)[:, None])*sth[:, None]
        v0 = (e['vel'][0] + (e['vel'][1] - e['vel'][0])*r[6])[:, None]*vdir
        vr = e['vel_radial'][0] + (e['vel_radial'][1] - e['vel_radial'][0])*r[12]
        vt = e['vel_tangente'][0] + (e['vel_tangente'][1] - e['vel_tangente'][0])*r[13]
        v_loc = u_off*vr[:, None] + tang*vt[:, None]          # siempre en el espacio del emisor
        grav = np.asarray(e['grav'], float)
        pos0 = np.asarray(e['pos'], float)
        lg = e.get('largo')
        if lg:
            fb = np.array([self._largo(x, e['nodo'], lg['nodo']) for x in tk])/lg['base']
            off = off.copy(); off[:, 1] = (pos0[1] + off[:, 1])*fb - pos0[1]
        # cómo estaba el emisor al nacer cada partícula
        Rs = np.zeros((m, 3, 3)); org = np.zeros((m, 3)); fines = np.zeros((m, 3))
        for i in range(m):
            M = self.nodo(tk[i], e['nodo'])
            R, _ = ortonormal(M); Rs[i] = R
            if e['canal']:
                org[i] = M[:3, 3]; fines[i] = M[:3, :3] @ np.array([0, 0.64, 0]) + M[:3, 3]
            else:
                org[i] = self._centro(e, M)
        k = e['amort']

        def posicion(tt, ed):
            ed = np.maximum(ed, 0.0)
            ia = ed if k <= 0 else (1 - np.exp(-k*ed))/k
            if e['canal']:
                f = ed/vida
                base = fines + (org - fines)*f[:, None]
                return base + np.einsum('nij,nj->ni', Rs, off)*(1 - 0.5*f)[:, None]
            if e['local']:
                M = self.nodo(tt, e['nodo'])
                vel = v0 + v_loc
                pl = pos0[None, :] + off + vel*ia[:, None] + 0.5*(grav[None, :] + e['acel_radial']*u_off)*(ed**2)[:, None]
                if e['gira']: pl = pl @ _ry(e['gira']*tt).T
                return pl @ M[:3, :3].T + M[:3, 3]
            v0w = v0 if e['dir_mundo'] else np.einsum('nij,nj->ni', Rs, v0)
            vw = v0w + np.einsum('nij,nj->ni', Rs, v_loc)
            acc = grav[None, :] + e['acel_radial']*np.einsum('nij,nj->ni', Rs, u_off)
            return org + np.einsum('nij,nj->ni', Rs, off) + vw*ia[:, None] + 0.5*acc*(ed**2)[:, None]

        pos = posicion(t, edad)
        if lg:
            Mt = self.nodo(t, e['nodo']); Rt, _ = ortonormal(Mt)
            Lt = self._largo(t, e['nodo'], lg['nodo'])
            dentro = (pos - Mt[:3, 3]) @ Rt[:, 1] <= Lt + 0.06
            if not dentro.all():
                if not dentro.any(): return
                sel = np.nonzero(dentro)[0]
                pos = pos[sel]; edad = edad[sel]; tk = tk[sel]; ks = ks[sel]; m = len(sel)
                r = [x[sel] for x in r]; Rs = Rs[sel]; org = org[sel]; fines = fines[sel]; off = off[sel]
                u_off = u_off[sel]; v0 = v0[sel]; v_loc = v_loc[sel]
        if e['turb'] > 0:
            ft = e['turb']*edad
            pos = pos + np.stack([np.sin(edad*3.1 + r[7]*6.3), np.sin(edad*2.3 + r[8]*6.3)*0.6, np.sin(edad*2.7 + r[9]*6.3)], 1)*ft[:, None]
        x = edad/vida
        tam = (e['tam'][0] + (e['tam'][1] - e['tam'][0])*r[10])*tramo(e['curva'], x)
        if e['local']: tam = tam*min(1.0, self.escala(t, e['nodo']))
        col = tramo(e['rampa'], x)
        if e['variacion'] > 0:
            col[:, :3] *= (1 - e['variacion'] + 2*e['variacion']*r[11])[:, None]
        rot = (r[11]*6.283 if e['rot0'] else 0.0) + (e['giro'][0] + (e['giro'][1] - e['giro'][0])*r[9])*edad
        dirs = np.zeros((m, 3)); est = np.ones(m)
        if e['alinear']:
            dtt = 1.0/(self.fps*2)
            p2 = posicion(t - dtt, edad - dtt)
            dv = pos - p2; vel = np.linalg.norm(dv, axis=1)/dtt
            dirs = dv/np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-9)
            est = np.clip(1 + vel*e['estira'], 1, e['est_max'])
        if e['plano']:
            ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
            if e['local']:
                R, _ = ortonormal(self.nodo(t, e['nodo']))
                if e['gira']: R = R @ _ry(e['gira']*t)
                ex, ez = R[:, 0], R[:, 2]
            for i in range(m):
                s = tam[i]/2; a = rot[i]
                if e.get('plano_nodo'): ex, ez = Rs[i][:, 0], Rs[i][:, 2]          # plano del nodo cuando nació
                u = (math.cos(a)*ex + math.sin(a)*ez)*s; v = (-math.sin(a)*ex + math.cos(a)*ez)*s
                c = pos[i]
                planos.append(([c - u - v, c + u - v, c + u + v, c - u + v], TEX[e['tex']], list(col[i]), e['add']))
            return
        P['pos'] += list(pos); P['tam'] += list(tam); P['rot'] += list(rot); P['tex'] += [TEX[e['tex']]]*m
        P['col'] += list(col); P['add'] += [e['add']]*m; P['suave'] += [e['suave']]*m
        P['dir'] += list(dirs); P['estira'] += list(est)


def exportar(defs):
    """Lo que leerá el script de Godot (mismos nombres de campo)."""
    return json.dumps(defs, ensure_ascii=False, separators=(',', ':'))


# ------------------------------------------------------------------ Espectro de la Marea v5: habilidades propias
TOQUE_M = 'Toque_de_la_muerte'
ORBE_M = 'Burbuja_abisal'
RAYO_M = 'Canon_de_marea'
GARRA_D, GARRA_I = 'Garrazo_derecho', 'Garrazo_izquierdo'
REFL_M = 'Reflujo'
CUP_M = 'Cupula_de_marea'
D_GOLPE = 1.5            # distancia del inicio del chorro al objetivo

def efectos_marea(A):
    """Cuerpo y espera igual que la v3 del agua; ataques nuevos (marea.py hace los clips y nodos)."""
    import marea as MA
    T_EN, T_RO, T_CAE = MA.T_ENCIERRA, MA.T_REVIENTA_O, MA.T_CAE
    d = _efectos_v3('Agua', A)
    def fuera(nodo): return nodo in ('Orbe', 'Choque', 'Escarcha') or nodo.startswith(('Canal', 'Foco', 'Flujo'))
    E = [e for e in d['emisores'] if not fuera(e['nodo'])]
    H = [h for h in d['halos'] if not fuera(h['nodo'])]
    L = [l for l in d['luces'] if not fuera(l['nodo'])]
    # lo del cuerpo solo mientras el cuerpo está (al deshacerse en agua se apaga); lo del charco, con el charco
    def del_cuerpo(nd):
        return nd in ('Pecho', 'Vuelo', 'Nucleo', 'Capucha') or nd.startswith(('Goteo_', 'Velo', 'Manto', 'Esquirla', 'DPalma', 'IPalma',
                                                                                 'DGarra', 'IGarra', 'D0', 'D1', 'I0', 'I1'))
    for x in E + H + L:
        if x.get('clip') or not x['siempre']: continue
        if del_cuerpo(x['nodo']): x['siempre'] = False; x['umbral'] = 0.3
        elif x['nodo'] == A['suelo'][0]: x['nodo'] = 'Suelo'; x['siempre'] = False; x['umbral'] = 0.3
    P = PAL['Agua']
    agua = [[0, [0.06, 0.32, 0.85, 0.0]], [0.15, [0.08, 0.4, 0.95, 0.72]], [0.75, [0.14, 0.52, 1.0, 0.55]], [1, [0.3, 0.7, 1.0, 0.0]]]
    agua_suave = [[0, [0.1, 0.45, 1.0, 0.0]], [0.2, [0.12, 0.5, 1.0, 0.35]], [1, [0.3, 0.7, 1.0, 0.0]]]
    agua_brillo = [[0, [0.1, 0.6, 1.1, 0.0]], [0.15, [0.15, 0.75, 1.3, 0.32]], [1, [0.1, 0.5, 1.0, 0.0]]]
    espuma = [[0, [0.85, 0.96, 1.0, 0.0]], [0.15, [0.85, 0.96, 1.0, 0.75]], [1, [0.9, 0.97, 1.0, 0.0]]]
    gota = [[0, [0.12, 0.42, 0.95, 0.95]], [0.85, [0.15, 0.48, 1.0, 0.85]], [1, [0.2, 0.55, 1.0, 0.0]]]
    burbujas = [[0, [0.8, 0.96, 1.0, 0.0]], [0.15, [0.8, 0.96, 1.0, 0.85]], [1, [0.8, 0.96, 1.0, 0.0]]]
    anillo_r = [[0, [0.85, 0.97, 1.0, 0.85]], [1, [0.85, 0.97, 1.0, 0.0]]]
    mano_d = dict(nodo=A['mano_d'][0], pos=A['mano_d'][1]); mano_i = dict(nodo=A['mano_i'][0], pos=A['mano_i'][1])

    # ============================ BURBUJA ABISAL: el golpe al llegar (Choque) y la burbuja que encierra
    golpe = dict(nodo='Choque', siempre=False, una_vez=True, umbral=0.25, clip=ORBE_M)
    E += [emisor(nombre='impacto_destello', **golpe, tex='destello', cantidad=2, vida=0.3, forma='punto', vel=[0, 0], tam=[1.1, 1.3],
                 curva=[[0, 0.5], [0.15, 1.0], [1, 1.2]], rampa=r_flash(P['nucleo']), rot0=False),
          emisor(nombre='impacto_onda', **golpe, tex='onda', cantidad=1, vida=0.35, forma='punto', vel=[0, 0], tam=[0.3, 0.3],
                 curva=[[0, 0.3], [1, 4.0]], rampa=[[0, P['medio'] + [1.0]], [1, P['medio'] + [0.0]]], rot0=False),
          emisor(nombre='impacto_salpicon', **golpe, tex='gota', add=False, cantidad=120, vida=0.9, forma='esfera', radio=0.05, abre=180,
                 vel=[1.4, 3.2], amort=1.2, grav=[0, -7, 0], tam=[0.04, 0.08], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='impacto_espuma', **golpe, tex='chorro', add=False, cantidad=26, vida=0.75, forma='esfera', radio=0.06, abre=180,
                 vel=[0.6, 1.6], amort=3.0, tam=[0.2, 0.36], curva=CRECE, rampa=espuma, alinear=True, estira=0.6, est_max=2.2)]
    L += [luz(nodo='Choque', siempre=False, umbral=0.25, clip=ORBE_M, color=P['luz'], energia=3.2, alcance=2.3)]
    # la burbuja (nodo Burbuja, escala = radio): borde, brillo, agua que gira adentro, burbujitas que suben, gotas que caen
    bu = dict(nodo='Burbuja', siempre=False, umbral=0.05)
    H += [halo(nombre='burbuja_borde', **bu, con_nodo=True, tex='burbuja', add=False, tam=2.12, color=[0.85, 0.97, 1.0, 0.9], pulso=0.03),
          halo(nombre='burbuja_aro', **bu, con_nodo=True, tex='anillo', tam=2.05, color=[0.15, 0.7, 1.1, 0.55], pulso=0.12),
          halo(nombre='burbuja_luz', **bu, con_nodo=True, tex='suave', tam=2.4, color=[0.05, 0.35, 0.8, 0.35], pulso=0.1)]
    E += [emisor(nombre='burbuja_remolino', **bu, local=True, gira=3.0, tex='chorro', add=False, cantidad=44, vida=0.9, forma='esfera', radio=0.92,
                 vel=[0, 0.1], tam=[0.3, 0.46], rampa=agua_suave, alinear=True, estira=0.4, est_max=2.2),
          emisor(nombre='burbuja_brillos', **bu, local=True, gira=3.0, tex='trazo', cantidad=26, vida=0.6, forma='esfera', radio=0.95, vel=[0, 0],
                 tam=[0.16, 0.24], rampa=r_add([0.4, 1.3, 1.9], 0.7), alinear=True, estira=1.0, est_max=4),
          emisor(nombre='burbuja_burbujitas', **bu, local=True, pos=[0, -0.55, 0], tex='burbuja', add=False, cantidad=26, vida=1.1, forma='caja',
                 caja=[0.55, 0.15, 0.55], vel=[0.8, 1.3], tam=[0.07, 0.14], curva=SUBE_BAJA, rampa=burbujas, turb=0.04),
          emisor(nombre='burbuja_destellos', **bu, local=True, tex='estrella', cantidad=12, vida=0.45, forma='esfera', radio=1.0, vel=[0, 0],
                 tam=[0.2, 0.32], curva=POP, rampa=[[0, [1.6, 2.2, 2.6, 0]], [0.3, [1.6, 2.2, 2.6, 0.9]], [1, [1.0, 1.6, 2.2, 0]]]),
          emisor(nombre='burbuja_gotea', **bu, pos=[0, -0.96, 0], tex='gota', add=False, cantidad=10, vida=0.6, forma='esfera', radio=0.12,
                 vel=[0, 0.05], grav=[0, -5, 0], tam=[0.035, 0.05], rampa=gota, rot0=False)]
    L += [luz(nombre='burbuja_luz', nodo='Burbuja', siempre=False, umbral=0.05, color=[0.3, 0.8, 1.0], energia=2.4, alcance=1.8, parpadeo=0.15)]
    # aturdido: estrellitas que giran sobre la cabeza del objetivo mientras está en la burbuja
    if 'cabeza_objetivo' in A:
        for clip, v in ((ORBE_M, [T_EN + 0.3, T_RO - 0.02]),):
            E += [emisor(nombre='aturdido_estrellas', nodo=A['cabeza_objetivo'][0], pos=A['cabeza_objetivo'][1], clip=clip, ventana=v,
                         local=True, gira=7.0, tex='estrella', cantidad=7, vida=0.5, forma='anillo', anillo=[0.15, 0.0], vel=[0, 0],
                         tam=[0.13, 0.17], rampa=[[0, [2.6, 2.3, 1.0, 0.0]], [0.2, [2.6, 2.3, 1.0, 0.95]], [0.8, [2.6, 2.3, 1.0, 0.95]], [1, [2.6, 2.3, 1.0, 0.0]]])]
    # revienta: salpicón grande, aro de agua, espuma y destello
    pop = dict(nodo='Burbuja', siempre=False, al_apagar=True, umbral=0.2)
    E += [emisor(nombre='revienta_gotas', **pop, tex='gota', add=False, cantidad=170, vida=0.85, forma='esfera', radio=0.45, vel=[0.2, 0.8],
                 vel_radial=[1.2, 2.4], grav=[0, -7, 0], tam=[0.04, 0.08], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='revienta_aro', **pop, plano=True, tex='onda', add=False, cantidad=1, vida=0.4, forma='punto', vel=[0, 0], tam=[0.9, 0.9],
                 curva=[[0, 0.8], [1, 3.4]], rampa=anillo_r),
          emisor(nombre='revienta_onda', **pop, tex='onda', add=False, cantidad=1, vida=0.3, forma='punto', vel=[0, 0], tam=[1.0, 1.0],
                 curva=[[0, 0.9], [1, 2.2]], rampa=anillo_r, rot0=False),
          emisor(nombre='revienta_destello', **pop, tex='suave', cantidad=1, vida=0.25, forma='punto', vel=[0, 0], tam=[1.3, 1.3],
                 rampa=r_flash([0.5, 1.5, 2.2])),
          emisor(nombre='revienta_espuma', **pop, tex='chorro', add=False, cantidad=18, vida=0.6, forma='esfera', radio=0.4, vel=[0.1, 0.4],
                 vel_radial=[0.8, 1.4], amort=2.5, tam=[0.18, 0.3], curva=CRECE, rampa=[[0, [0.6, 0.85, 1.0, 0.0]], [0.15, [0.6, 0.85, 1.0, 0.55]],
                 [1, [0.7, 0.9, 1.0, 0.0]]]),
          emisor(nombre='revienta_niebla', **pop, tex='humo', add=False, cantidad=14, vida=1.0, forma='esfera', radio=0.35, vel=[0.05, 0.2],
                 vel_radial=[0.3, 0.7], amort=2.0, tam=[0.35, 0.55], curva=CRECE, rampa=AGUA_NIEBLA_R)]
    # cae al suelo y queda «Mojado»: gotea un rato
    if 'cuerpo_objetivo' in A:
        ob = dict(nodo=A['cuerpo_objetivo'][0])
        for clip, tc in ((ORBE_M, T_RO + T_CAE - 0.02),):
            E += [emisor(nombre='cae_charco', **ob, pos=[0, 0.01, 0], clip=clip, ventana=[tc, tc + 0.12], siempre=True, una_vez=True, plano=True,
                         tex='onda', add=False, cantidad=2, vida=0.7, forma='punto', vel=[0, 0], tam=[0.5, 0.7], curva=[[0, 0.5], [1, 2.6]], rampa=anillo_r),
                  emisor(nombre='cae_salpica', **ob, pos=[0, 0.03, 0], clip=clip, ventana=[tc, tc + 0.12], siempre=True, una_vez=True, tex='gota',
                         add=False, cantidad=40, vida=0.6, forma='anillo', anillo=[0.2, 0.0], dir=[0, 1, 0], abre=45, vel=[0.8, 1.6], grav=[0, -7, 0],
                         tam=[0.03, 0.06], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False)]
        for clip, t0 in ((ORBE_M, T_RO),):
            E += [emisor(nombre='mojado_gotea', **ob, pos=[0, 0.42, 0], clip=clip, ventana=[t0, 9.0], siempre=True, tex='gota', add=False,
                         cantidad=12, vida=0.6, forma='caja', caja=[0.16, 0.3, 0.12], vel=[0, 0.05], grav=[0, -5, 0], tam=[0.03, 0.045], rampa=gota, rot0=False),
                  emisor(nombre='mojado_brillo', **ob, pos=[0, 0.42, 0], clip=clip, ventana=[t0, 9.0], siempre=True, tex='estrella', cantidad=6, vida=0.5,
                         forma='caja', caja=[0.18, 0.32, 0.14], vel=[0, 0], tam=[0.06, 0.1], curva=POP,
                         rampa=[[0, [0.6, 1.4, 2.0, 0]], [0.3, [0.6, 1.4, 2.0, 0.8]], [1, [0.4, 1.0, 1.6, 0]]])]

    # ============================ BURBUJA ABISAL: la carga con las dos manos, crece y crece, la lanza rapidísimo
    orb = dict(nodo='Orbe', siempre=False, umbral=0.02)
    H += [halo(nombre='orbe_borde', **orb, con_nodo=True, tex='burbuja', add=False, tam=2.12, color=[0.85, 0.97, 1.0, 0.92], pulso=0.04),
          halo(nombre='orbe_aro', **orb, con_nodo=True, tex='anillo', tam=2.05, color=[0.15, 0.7, 1.1, 0.6], pulso=0.12),
          halo(nombre='orbe_luz', **orb, con_nodo=True, tex='suave', tam=2.6, color=[0.06, 0.4, 0.9, 0.45], pulso=0.15)]
    E += [emisor(nombre='orbe_remolino', **orb, local=True, gira=9.0, tex='chorro', add=False, cantidad=70, vida=0.4, forma='esfera', radio=0.95,
                 vel=[0, 0], tam=[0.32, 0.46], rampa=agua, alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='orbe_remolino_brillo', **orb, local=True, gira=9.0, tex='chorro', cantidad=40, vida=0.4, forma='esfera', radio=1.0,
                 vel=[0, 0], tam=[0.3, 0.42], rampa=agua_brillo, alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='orbe_burbujitas', **orb, local=True, tex='burbuja', add=False, cantidad=20, vida=0.7, forma='esfera', radio=0.7, vel=[0.3, 0.6],
                 tam=[0.1, 0.18], curva=SUBE_BAJA, rampa=burbujas),
          # mientras carga: chorros de agua que vuelan hacia la burbuja desde todos lados
          emisor(nombre='orbe_absorbe', **orb, clip=ORBE_M, ventana=[0.35, 2.3], tex='trazo', cantidad=70, vida=0.4, forma='esfera', radio=0.95,
                 vel=[0, 0], vel_radial=[-2.3, -1.9], tam=[0.06, 0.09], rampa=r_add([0.3, 1.2, 1.9], 0.85), alinear=True, estira=0.9, est_max=5),
          emisor(nombre='orbe_absorbe_agua', **orb, clip=ORBE_M, ventana=[0.35, 2.3], tex='chorro', add=False, cantidad=40, vida=0.42, forma='esfera',
                 radio=0.9, vel=[0, 0], vel_radial=[-2.0, -1.6], tam=[0.1, 0.15], rampa=agua, alinear=True, estira=0.5, est_max=3)]
    for m in (mano_d, mano_i):
        H += [halo(nombre='orbe_manos', **m, clip=ORBE_M, ventana=[0.3, 2.45], tam=0.38, color=P['medio'] + [0.7], pulso=0.25,
                   curva_t=[[0.3, 0.0], [0.6, 1.0], [2.3, 1.3], [2.45, 0.0]])]
    L += [luz(nodo='Orbe', siempre=False, umbral=0.02, clip=ORBE_M, color=[0.3, 0.8, 1.0], energia=3.4, alcance=2.2, parpadeo=0.12,
              curva_t=[[0.3, 0.2], [2.2, 1.0], [2.45, 1.3], [2.65, 0.0]])]
    # suelta: onda de choque en las manos y estela muy rápida
    E += [emisor(nombre='orbe_suelta_onda', **orb, clip=ORBE_M, ventana=[2.42, 2.5], una_vez=True, tex='onda', add=False, cantidad=2, vida=0.3,
                 forma='punto', vel=[0, 0], tam=[0.7, 0.9], curva=[[0, 0.6], [1, 2.4]], rampa=anillo_r, rot0=False),
          emisor(nombre='orbe_suelta_gotas', **orb, clip=ORBE_M, ventana=[2.42, 2.5], una_vez=True, tex='gota', add=False, cantidad=50, vida=0.6,
                 forma='esfera', radio=0.3, vel=[0.2, 0.6], vel_radial=[1.2, 2.2], grav=[0, -6, 0], tam=[0.04, 0.06], rampa=gota, alinear=True,
                 estira=0.8, est_max=3.5, rot0=False),
          emisor(nombre='orbe_estela', **orb, clip=ORBE_M, ventana=[2.42, 2.66], tex='chorro', add=False, cantidad=200, vida=0.4, forma='esfera',
                 radio=0.22, dir=[0, -0.25, 1], abre=12, vel=[0.8, 2.0], amort=3.0, tam=[0.14, 0.24], curva=CRECE, rampa=agua_suave, alinear=True,
                 estira=0.6, est_max=3),
          emisor(nombre='orbe_estela_lineas', **orb, clip=ORBE_M, ventana=[2.42, 2.66], tex='trazo', cantidad=160, vida=0.22, forma='esfera', radio=0.3,
                 dir=[0, -0.25, 1], abre=4, vel=[3.0, 4.5], amort=2.0, tam=[0.07, 0.1], rampa=r_add([0.4, 1.4, 2.0], 0.9), alinear=True,
                 estira=1.2, est_max=8),
          emisor(nombre='orbe_estela_gotas', **orb, clip=ORBE_M, ventana=[2.42, 2.66], tex='gota', add=False, cantidad=160, vida=0.6, forma='esfera',
                 radio=0.25, abre=180, vel=[0.3, 1.0], grav=[0, -6, 0], tam=[0.03, 0.05], rampa=gota, rot0=False),
          emisor(nombre='orbe_estela_niebla', **orb, clip=ORBE_M, ventana=[2.42, 2.66], tex='humo', add=False, cantidad=60, vida=0.7, forma='esfera',
                 radio=0.2, abre=180, vel=[0.05, 0.2], tam=[0.25, 0.4], curva=CRECE, rampa=AGUA_NIEBLA_R)]
    # impacto de la burbuja abisal (Choque del clip): salpicón enorme
    E += [emisor(nombre='impacto_onda_suelo', **golpe, pos=[0, -0.565, 0.12], sin_escala=True, plano=True, tex='onda', add=False, cantidad=3, vida=0.8,
                 forma='punto', vel=[0, 0], tam=[0.5, 0.9], curva=[[0, 0.4], [1, 4.0]], rampa=anillo_r),
          emisor(nombre='impacto_salpicon_grande', **golpe, tex='gota', add=False, cantidad=70, vida=1.0, forma='esfera', radio=0.2, abre=180,
                 vel=[1.6, 3.8], amort=1.0, grav=[0, -7, 0], tam=[0.05, 0.09], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='impacto_ola', **golpe, tex='chorro', add=False, cantidad=12, vida=0.7, forma='esfera', radio=0.2, abre=180,
                 vel=[1.0, 2.4], amort=2.5, tam=[0.24, 0.4], curva=CRECE, rampa=agua, alinear=True, estira=0.5, est_max=2.5),
          emisor(nombre='impacto_niebla', **golpe, tex='humo', add=False, cantidad=10, vida=1.2, forma='esfera', radio=0.2, abre=180,
                 vel=[0.4, 1.0], amort=2.0, tam=[0.4, 0.65], curva=CRECE, rampa=AGUA_NIEBLA_R)]

    # ============================ CAÑÓN DE MAREA: bola que se carga entre las manos y chorro gordo y largo
    ca = dict(nodo='CargaAgua', siempre=False, umbral=0.02)
    H += [halo(nombre='carga_borde', **ca, con_nodo=True, tex='burbuja', add=False, tam=2.2, color=[0.85, 0.97, 1.0, 0.9], pulso=0.05),
          halo(nombre='carga_luz', **ca, con_nodo=True, tex='suave', tam=5.0, color=[0.1, 0.55, 1.1, 0.55], pulso=0.2),
          halo(nombre='carga_destello', **ca, clip=RAYO_M, ventana=[0.9, 4.85], con_nodo=True, tex='destello', tam=7.0, color=[0.6, 1.5, 2.2, 0.75],
               pulso=0.25)]
    E += [emisor(nombre='carga_remolino', **ca, local=True, gira=12.0, tex='chorro', add=False, cantidad=46, vida=0.35, forma='esfera', radio=1.0,
                 vel=[0, 0], tam=[0.55, 0.8], rampa=agua, alinear=True, estira=0.4, est_max=2.2),
          emisor(nombre='carga_absorbe', **ca, clip=RAYO_M, ventana=[0.1, 0.98], tex='trazo', cantidad=80, vida=0.38, forma='esfera', radio=0.75,
                 vel=[0, 0], vel_radial=[-2.0, -1.6], tam=[0.05, 0.08], rampa=r_add([0.3, 1.2, 1.9], 0.85), alinear=True, estira=1.0, est_max=5),
          emisor(nombre='carga_absorbe_agua', **ca, clip=RAYO_M, ventana=[0.1, 0.98], tex='chorro', add=False, cantidad=40, vida=0.4, forma='esfera',
                 radio=0.7, vel=[0, 0], vel_radial=[-1.7, -1.4], tam=[0.08, 0.12], rampa=agua, alinear=True, estira=0.5, est_max=3)]
    L += [luz(nodo='CargaAgua', siempre=False, umbral=0.02, clip=RAYO_M, color=[0.3, 0.8, 1.0], energia=3.0, alcance=2.0, parpadeo=0.2,
              curva_t=[[0.1, 0.1], [0.95, 1.0], [4.8, 1.0], [5.0, 0.0]])]
    ch = dict(nodo='Chorro', siempre=False, umbral=0.5, local=True)
    E += [emisor(nombre='chorro_agua', **ch, largo=dict(nodo='ChorroPunta', base=3.2),  gira=10.0, tex='chorro', add=False, cantidad=300, vida=0.32, forma='caja', caja=[0.16, 1.6, 0.16],
                 pos=[0, 1.6, 0], dir=[0, 1, 0], dir_mundo=False, abre=4, vel=[3.0, 4.5], tam=[0.22, 0.32], rampa=agua, alinear=True, estira=0.2,
                 est_max=3),
          emisor(nombre='chorro_brillo', **ch, largo=dict(nodo='ChorroPunta', base=3.2),  gira=10.0, tex='chorro', cantidad=160, vida=0.3, forma='caja', caja=[0.16, 1.6, 0.16], pos=[0, 1.6, 0],
                 dir=[0, 1, 0], dir_mundo=False, abre=4, vel=[3.0, 4.5], tam=[0.2, 0.3], rampa=agua_brillo, alinear=True, estira=0.2, est_max=3),
          emisor(nombre='chorro_nucleo', **ch, largo=dict(nodo='ChorroPunta', base=3.2),  tex='trazo', cantidad=90, vida=0.24, forma='caja', caja=[0.03, 1.6, 0.03], pos=[0, 1.6, 0], dir=[0, 1, 0],
                 dir_mundo=False, abre=2, vel=[5.5, 7.0], tam=[0.09, 0.13], rampa=r_add([0.7, 1.9, 2.4], 0.9), alinear=True, estira=1.0, est_max=9),
          emisor(nombre='chorro_espiral', **ch, largo=dict(nodo='ChorroPunta', base=3.2),  gira=14.0, tex='trazo', add=False, cantidad=110, vida=0.3, forma='anillo', anillo=[0.27, 3.2],
                 dir=[0, 1, 0], dir_mundo=False, abre=3, vel=[3.0, 4.0], tam=[0.05, 0.08], rampa=r_alfa([0.88, 0.97, 1.0], 0.85), alinear=True,
                 estira=0.8, est_max=6),
          emisor(nombre='chorro_anillos', **ch, largo=dict(nodo='ChorroPunta', base=3.2),  pos=[0, 0.12, 0], plano=True, tex='onda', add=False, cantidad=9, vida=0.8, forma='punto', dir=[0, 1, 0],
                 dir_mundo=False, abre=0, vel=[3.6, 3.6], tam=[0.65, 0.7], curva=[[0, 0.7], [1, 1.5]], rampa=[[0, [0.85, 0.97, 1.0, 0.0]],
                 [0.1, [0.85, 0.97, 1.0, 0.75]], [1, [0.85, 0.97, 1.0, 0.0]]], rot0=False),
          emisor(nombre='chorro_gotas', nodo='Chorro', siempre=False, umbral=0.5, largo=dict(nodo='ChorroPunta', base=3.2),  tex='gota', add=False, cantidad=90, vida=0.7, forma='caja',
                 caja=[0.16, 1.6, 0.16], pos=[0, 1.6, 0], abre=180, vel=[0.3, 0.9], grav=[0, -6, 0], tam=[0.03, 0.05], rampa=gota, rot0=False),
          emisor(nombre='chorro_niebla', nodo='Chorro', siempre=False, umbral=0.5, largo=dict(nodo='ChorroPunta', base=3.2),  tex='humo', add=False, cantidad=36, vida=0.8, forma='caja',
                 caja=[0.2, 1.6, 0.2], pos=[0, 1.6, 0], abre=180, vel=[0.1, 0.3], tam=[0.3, 0.5], curva=CRECE, rampa=AGUA_NIEBLA_R),
          # golpe continuo en el objetivo
          emisor(nombre='chorro_golpe', nodo='ChorroPunta', siempre=False, umbral=0.5, pos=[0, 0, 0], tex='gota', add=False, cantidad=140, vida=0.6,
                 forma='esfera', radio=0.12, abre=180, vel=[1.4, 3.0], amort=1.0, grav=[0, -6, 0], tam=[0.04, 0.07], rampa=gota, alinear=True, estira=0.9,
                 est_max=4, rot0=False),
          emisor(nombre='chorro_golpe_espuma', nodo='ChorroPunta', siempre=False, umbral=0.5, pos=[0, 0, 0], tex='chorro', add=False, cantidad=40,
                 vida=0.5, forma='esfera', radio=0.12, abre=180, vel=[0.8, 1.6], amort=2.5, tam=[0.2, 0.32], curva=CRECE, rampa=espuma),
          emisor(nombre='chorro_charco', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.01, 0], clip=RAYO_M, ventana=[1.0, 4.8], siempre=True, plano=True,
                 tex='onda', add=False, cantidad=6, vida=0.9, forma='punto', vel=[0, 0], tam=[0.4, 0.6], curva=[[0, 0.5], [1, 3.0]], rampa=anillo_r),
          # el objetivo se arrastra hacia atrás: agua que salta de los pies
          emisor(nombre='empuje_pies', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.03, 0], clip=RAYO_M, ventana=[1.0, 4.8], siempre=True, tex='gota',
                 add=False, cantidad=70, vida=0.5, forma='anillo', anillo=[0.18, 0.0], dir=[0, 1, 0], abre=50, vel=[0.6, 1.3], grav=[0, -6, 0],
                 tam=[0.03, 0.05], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False),
          emisor(nombre='empuje_espuma', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.05, 0], clip=RAYO_M, ventana=[1.0, 4.8], siempre=True, tex='chorro',
                 add=False, cantidad=22, vida=0.5, forma='anillo', anillo=[0.2, 0.0], vel=[0.1, 0.3], tam=[0.15, 0.25], curva=CRECE, rampa=espuma),
          # al cortarse, el último golpe lo tira hacia atrás; cae y salpica
          emisor(nombre='tirado_salpicon', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.45, 0], clip=RAYO_M, ventana=[4.8, 4.86], siempre=True, una_vez=True,
                 tex='gota', add=False, cantidad=100, vida=0.8, forma='esfera', radio=0.2, abre=180, vel=[1.0, 2.6], grav=[0, -7, 0], tam=[0.04, 0.07],
                 rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
          emisor(nombre='aterriza_charco', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.01, 0], clip=RAYO_M, ventana=[5.33, 5.4], siempre=True, una_vez=True,
                 plano=True, tex='onda', add=False, cantidad=2, vida=0.7, forma='punto', vel=[0, 0], tam=[0.5, 0.7], curva=[[0, 0.5], [1, 2.8]],
                 rampa=anillo_r),
          emisor(nombre='aterriza_salpica', nodo=A['cuerpo_objetivo'][0], pos=[0, 0.03, 0], clip=RAYO_M, ventana=[5.33, 5.4], siempre=True, una_vez=True,
                 tex='gota', add=False, cantidad=46, vida=0.6, forma='anillo', anillo=[0.2, 0.0], dir=[0, 1, 0], abre=45, vel=[0.8, 1.6],
                 grav=[0, -7, 0], tam=[0.03, 0.06], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False)]
    H += [halo(nombre='chorro_boca', nodo='Chorro', siempre=False, umbral=0.5, tex='destello', tam=1.2, color=[0.6, 1.5, 2.2, 0.8], pulso=0.2),
          halo(nombre='chorro_golpe_luz', nodo='ChorroPunta', siempre=False, umbral=0.5, pos=[0, 0, 0], tex='suave', tam=1.1,
               color=[0.2, 0.9, 1.4, 0.6], pulso=0.3)]
    L += [luz(nodo='Chorro', siempre=False, umbral=0.5, pos=[0, 0.25, 0], color=[0.3, 0.8, 1.0], energia=2.6, alcance=2.0, parpadeo=0.2),
          luz(nodo='ChorroPunta', siempre=False, umbral=0.5, pos=[0, 0, 0], color=[0.3, 0.85, 1.0], energia=3.0, alcance=2.0, parpadeo=0.25)]
    kit_nuevo(A, MA, P, E, L, H, dict(agua=agua, agua_suave=agua_suave, espuma=espuma, gota=gota, burbujas=burbujas, anillo_r=anillo_r,
                                       mano_d=mano_d, mano_i=mano_i))
    return dict(emisores=E, luces=L, halos=H)


def kit_nuevo(A, MA, P, E, L, H, k_):
    """Garrazo (básico, con cada mano), Reflujo (se deshace en agua y sale de otro charco) y Cúpula de marea."""
    agua, agua_suave, espuma, gota, burbujas, anillo_r = (k_[x] for x in ('agua', 'agua_suave', 'espuma', 'gota', 'burbujas', 'anillo_r'))
    # ============================ GARRAZO: estelas de agua en las cuatro garras y tres tajos de agua al pegar
    for lado, clip, sg in (('D', GARRA_D, 1.0), ('I', GARRA_I, -1.0)):
        for k in range(4):
            gk = dict(nodo=A[f'garra_{lado}{k}'][0], pos=A[f'garra_{lado}{k}'][1], clip=clip, ventana=[0.37, 0.58])
            E += [emisor(nombre='garra_estela', **gk, tex='trazo', cantidad=70, vida=0.17, forma='punto', vel=[0, 0], tam=[0.07, 0.09],
                         curva=[[0, 1.0], [1, 0.25]], rampa=r_add([0.35, 1.4, 2.2], 0.9), rot0=False),
                  emisor(nombre='garra_estela_agua', **gk, tex='chorro', add=False, cantidad=40, vida=0.24, forma='esfera', radio=0.015,
                         vel=[0.0, 0.08], tam=[0.12, 0.16], curva=[[0, 1.0], [1, 0.35]], rampa=agua, rot0=False)]
        mano = k_['mano_d'] if lado == 'D' else k_['mano_i']
        H += [halo(nombre='garra_carga', **mano, clip=clip, ventana=[0.12, 0.5], tam=0.6, color=P['medio'] + [0.75], pulso=0.2,
                   curva_t=[[0.12, 0.0], [0.34, 1.0], [0.45, 1.35], [0.5, 0.0]])]
        L += [luz(**mano, clip=clip, ventana=[0.12, 0.5], color=P['luz'], energia=1.4, alcance=1.2, curva_t=[[0.12, 0.0], [0.36, 1.0], [0.5, 0.0]])]
        E += [emisor(nombre='garra_carga_agua', **mano, clip=clip, ventana=[0.14, 0.4], tex='trazo', cantidad=34, vida=0.3, forma='esfera', radio=0.32,
                     vel=[0, 0], vel_radial=[-1.1, -0.85], tam=[0.04, 0.06], rampa=r_add([0.3, 1.2, 1.9], 0.85), alinear=True, estira=1.0, est_max=5),
              emisor(nombre='garra_carga_gotas', **mano, clip=clip, ventana=[0.14, 0.4], tex='chorro', add=False, cantidad=18, vida=0.32, forma='esfera',
                     radio=0.28, vel=[0, 0], vel_radial=[-0.9, -0.7], tam=[0.07, 0.11], rampa=agua, alinear=True, estira=0.5, est_max=3)]
        E += [emisor(nombre='garra_gotas', **mano, clip=clip, ventana=[0.42, 0.58], tex='gota', add=False, cantidad=40, vida=0.55,
                     forma='esfera', radio=0.12, abre=180, vel=[0.5, 1.4], grav=[0, -7, 0], tam=[0.03, 0.05], rampa=gota, rot0=False)]
        gg = dict(nodo='GolpeGarra', siempre=False, una_vez=True, umbral=0.5, clip=clip)
        dt = [0.75*sg, -0.55, 0.35]
        E += [emisor(nombre='garra_salpicon', **gg, tex='gota', add=False, cantidad=70, vida=0.6, forma='esfera', radio=0.08, dir=dt, dir_mundo=False,
                     abre=70, vel=[1.2, 3.0], grav=[0, -7, 0], tam=[0.035, 0.065], rampa=gota, alinear=True, estira=0.9, est_max=4, rot0=False),
              emisor(nombre='garra_espuma', **gg, tex='chorro', add=False, cantidad=12, vida=0.45, forma='esfera', radio=0.06, dir=dt, dir_mundo=False,
                     abre=80, vel=[0.6, 1.4], amort=3.0, tam=[0.16, 0.26], curva=CRECE, rampa=espuma, alinear=True, estira=0.5, est_max=2.2),
              emisor(nombre='garra_onda', **gg, tex='onda', add=False, cantidad=1, vida=0.28, forma='punto', vel=[0, 0], tam=[0.3, 0.3],
                     curva=[[0, 0.4], [1, 1.8]], rampa=anillo_r, rot0=False),
              emisor(nombre='garra_destello', **gg, tex='suave', cantidad=1, vida=0.16, forma='punto', vel=[0, 0], tam=[0.8, 0.8],
                     rampa=r_flash([0.3, 1.2, 1.9]))]
        for dy in (-0.09, 0.0, 0.09):       # las tres marcas de las garras: tajos de agua que cruzan
            E += [emisor(nombre='garra_tajo', **gg, pos=[0, dy, 0], tex='trazo', cantidad=1, vida=0.2, forma='punto', dir=dt, dir_mundo=False,
                         abre=0, vel=[2.6, 2.6], amort=9.0, tam=[0.11, 0.11], rampa=r_add([0.5, 1.6, 2.3], 0.95), alinear=True, estira=7.0,
                         est_max=10, rot0=False)]
        L += [luz(nodo='GolpeGarra', siempre=False, umbral=0.5, clip=clip, color=P['luz'], energia=2.2, alcance=1.8)]

    # ============================ REFLUJO: se derrite en un charco y se vuelve a formar desde otro charco
    su = dict(nodo=A['suelo'][0], clip=REFL_M)
    fd0, fd1 = MA.T_FUNDE
    E += [emisor(nombre='funde_chorros', nodo='Vuelo', clip=REFL_M, ventana=[fd0, fd1], tex='chorro', add=False, cantidad=60, vida=0.3,
                 forma='superficie', radio=0.36, dir=[0, -1, 0], abre=30, vel=[0.4, 0.9], vel_radial=[0.2, 0.5], grav=[0, -5, 0], tam=[0.12, 0.2],
                 rampa=agua, alinear=True, estira=0.6, est_max=2.5),
          emisor(nombre='funde_gotas', nodo='Vuelo', clip=REFL_M, ventana=[fd0 + 0.05, fd1], tex='gota', add=False, cantidad=60, vida=0.5,
                 forma='esfera', radio=0.4, vel=[0.1, 0.3], vel_radial=[0.6, 1.3], grav=[0, -7, 0], tam=[0.03, 0.06], rampa=gota, alinear=True,
                 estira=0.8, est_max=3.5, rot0=False)]
    cae = dict(**su, ventana=[fd1 - 0.04, fd1], una_vez=True, siempre=True)
    E += [emisor(nombre='funde_salpica', **cae, pos=[0, 0.03, 0], tex='gota', add=False, cantidad=90, vida=0.7, forma='anillo', anillo=[0.45, 0.0],
                 dir=[0, 1, 0], abre=55, vel=[1.2, 2.6], grav=[0, -7, 0], tam=[0.035, 0.065], rampa=gota, alinear=True, estira=0.8, est_max=3.5,
                 rot0=False),
          emisor(nombre='funde_ondas', **cae, pos=[0, 0.012, 0], plano=True, tex='onda', add=False, cantidad=2, vida=0.7, forma='punto', vel=[0, 0],
                 tam=[0.9, 1.1], curva=[[0, 0.6], [1, 3.0]], rampa=anillo_r),
          emisor(nombre='funde_espuma', **cae, pos=[0, 0.05, 0], tex='chorro', add=False, cantidad=20, vida=0.6, forma='anillo', anillo=[0.5, 0.0],
                 vel=[0.05, 0.2], vel_radial=[0.6, 1.2], amort=2.5, tam=[0.2, 0.32], curva=CRECE, rampa=espuma),
          emisor(nombre='desaparece_burbujas', **su, ventana=[MA.T_DESAPARECE, MA.T_DESAPARECE + 0.04], una_vez=True, siempre=True, pos=[0, 0.03, 0],
                 tex='burbuja', add=False, cantidad=26, vida=0.6, forma='disco', radio=0.55, dir=[0, 1, 0], abre=15, vel=[0.5, 1.2], tam=[0.05, 0.1],
                 curva=SUBE_BAJA, rampa=burbujas)]
    H += [halo(nombre='funde_brillo', **su, ventana=[fd0, MA.T_SALTO - 0.06], pos=[0, 0.015, 0], plano=True, tex='suave', tam=1.8,
               color=[0.08, 0.5, 1.1, 0.45], pulso=0.15, curva_t=[[fd0, 0.0], [fd1, 1.0], [MA.T_SALTO - 0.06, 0.4]])]
    # el charco viejo queda en el mundo (partículas sueltas que nacen justo antes del salto) y se seca
    vj = dict(**su, ventana=[MA.T_SALTO - 0.055, MA.T_SALTO - 0.025], una_vez=True, siempre=True)
    E += [emisor(nombre='charco_viejo', **vj, pos=[0, 0.008, 0], plano=True, tex='charco', add=False, cantidad=1, vida=1.7, forma='punto', vel=[0, 0],
                 tam=[1.95, 1.95], curva=[[0, 1.0], [1, 0.72]], rampa=[[0, [0.45, 0.82, 1.0, 0.85]], [0.5, [0.45, 0.82, 1.0, 0.6]], [1, [0.45, 0.82, 1.0, 0.0]]],
                 rot0=False),
          emisor(nombre='charco_viejo_borde', **vj, pos=[0, 0.01, 0], plano=True, tex='onda', add=False, cantidad=1, vida=0.9, forma='punto', vel=[0, 0],
                 tam=[1.7, 1.7], curva=[[0, 1.0], [1, 1.25]], rampa=[[0, [0.8, 0.95, 1.0, 0.3]], [1, [0.8, 0.95, 1.0, 0.0]]], rot0=False),
          emisor(nombre='charco_viejo_brillo', **vj, pos=[0, 0.012, 0], plano=True, tex='suave', cantidad=1, vida=1.2, forma='punto', vel=[0, 0],
                 tam=[1.6, 1.6], rampa=[[0, [0.1, 0.5, 1.0, 0.5]], [1, [0.05, 0.3, 0.8, 0.0]]], rot0=False),
          emisor(nombre='charco_viejo_burbujas', **vj, pos=[0, 0.02, 0], tex='burbuja', add=False, cantidad=18, vida=1.3, forma='disco', radio=0.75,
                 vel=[0.05, 0.15], tam=[0.04, 0.08], curva=SUBE_BAJA, rampa=burbujas),
          emisor(nombre='charco_viejo_ondas', **vj, pos=[0, 0.013, 0], plano=True, tex='onda', add=False, cantidad=3, vida=1.1, forma='disco', radio=0.5,
                 vel=[0, 0], tam=[0.3, 0.5], curva=[[0, 0.5], [1, 2.4]], rampa=anillo_r)]
    # llega: el agua corre por el suelo hacia el charco nuevo, burbujea, sube una columna y se forma
    va = [MA.T_SALTO + 0.02, MA.T_FORMA[0] + 0.02]; vc = [MA.T_FORMA[0] - 0.04, MA.T_FORMA[1]]
    E += [emisor(nombre='llega_converge', **su, ventana=va, siempre=True, pos=[0, 0.05, 0], tex='chorro', add=False, cantidad=80, vida=0.42,
                 forma='anillo', anillo=[1.25, 0.04], vel=[0, 0.05], vel_radial=[-2.6, -2.0], tam=[0.12, 0.2], rampa=agua, alinear=True, estira=0.6,
                 est_max=2.5),
          emisor(nombre='llega_converge_brillo', **su, ventana=va, siempre=True, pos=[0, 0.06, 0], tex='trazo', cantidad=50, vida=0.4, forma='anillo',
                 anillo=[1.25, 0.04], vel=[0, 0.05], vel_radial=[-2.8, -2.2], tam=[0.05, 0.08], rampa=r_add([0.3, 1.2, 1.9], 0.85), alinear=True,
                 estira=1.0, est_max=5),
          emisor(nombre='llega_burbujas', **su, ventana=[MA.T_SALTO + 0.05, MA.T_FORMA[0] + 0.1], siempre=True, pos=[0, 0.02, 0], tex='burbuja',
                 add=False, cantidad=30, vida=0.5, forma='disco', radio=0.6, vel=[0.3, 0.7], tam=[0.05, 0.09], curva=SUBE_BAJA, rampa=burbujas),
          emisor(nombre='llega_columna', **su, ventana=vc, siempre=True, pos=[0, 0.03, 0], tex='chorro', add=False, cantidad=110, vida=0.42,
                 forma='disco', radio=0.32, dir=[0, 1, 0], abre=12, vel=[2.2, 3.4], amort=1.5, tam=[0.16, 0.26], rampa=agua, alinear=True,
                 estira=0.5, est_max=2.8),
          emisor(nombre='llega_columna_brillo', **su, ventana=vc, siempre=True, pos=[0, 0.03, 0], tex='trazo', cantidad=60, vida=0.35, forma='disco',
                 radio=0.28, dir=[0, 1, 0], abre=8, vel=[2.8, 3.8], amort=1.2, tam=[0.05, 0.08], rampa=r_add([0.4, 1.4, 2.1], 0.9), alinear=True,
                 estira=1.0, est_max=6),
          emisor(nombre='llega_rocio', **su, ventana=[MA.T_FORMA[0] - 0.02, MA.T_FORMA[1] - 0.05], siempre=True, pos=[0, 0.05, 0], tex='gota',
                 add=False, cantidad=60, vida=0.7, forma='disco', radio=0.35, dir=[0, 1, 0], abre=28, vel=[1.4, 2.8], grav=[0, -7, 0],
                 tam=[0.03, 0.06], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False)]
    tf = MA.T_FORMA[1]
    fo = dict(clip=REFL_M, ventana=[tf, tf + 0.03], una_vez=True, siempre=True)
    E += [emisor(nombre='llega_forma_gotas', nodo='Vuelo', **fo, tex='gota', add=False, cantidad=90, vida=0.7, forma='esfera', radio=0.35,
                 vel=[0.1, 0.4], vel_radial=[1.3, 2.6], grav=[0, -7, 0], tam=[0.035, 0.065], rampa=gota, alinear=True, estira=0.8, est_max=3.5,
                 rot0=False),
          emisor(nombre='llega_forma_anillo', nodo=A['suelo'][0], **fo, pos=[0, 0.012, 0], plano=True, tex='onda', add=False, cantidad=2, vida=0.7,
                 forma='punto', vel=[0, 0], tam=[1.0, 1.2], curva=[[0, 0.6], [1, 2.8]], rampa=anillo_r),
          emisor(nombre='llega_forma_destello', nodo='Vuelo', **fo, tex='suave', cantidad=1, vida=0.22, forma='punto', vel=[0, 0], tam=[1.6, 1.6],
                 rampa=r_flash([0.3, 1.1, 1.8]))]
    H += [halo(nombre='llega_brillo', **su, ventana=[MA.T_SALTO, 1.5], pos=[0, 0.015, 0], plano=True, tex='suave', tam=1.9, color=[0.08, 0.5, 1.1, 0.5],
               pulso=0.15, curva_t=[[MA.T_SALTO, 0.0], [0.8, 1.0], [1.22, 1.0], [1.5, 0.0]])]
    L += [luz(**su, pos=[0, 0.35, 0], ventana=[MA.T_SALTO, 1.5], color=[0.3, 0.8, 1.0], energia=2.4, alcance=2.0, parpadeo=0.15,
              curva_t=[[MA.T_SALTO, 0.0], [0.85, 1.0], [1.25, 1.2], [1.5, 0.0]])]

    # ============================ CÚPULA DE MAREA: agua que corre por la cúpula, ondas donde le pegan, revienta y empuja
    R = MA.R_CUPULA; Hc = MA.H_CUPULA
    cp = dict(nodo='Cupula', siempre=False, umbral=0.05)
    H += [halo(nombre='cupula_borde', **cp, con_nodo='libre', tex='burbuja', add=False, tam=2.12*R, color=[0.85, 0.97, 1.0, 0.85], pulso=0.03),
          halo(nombre='cupula_aro', **cp, con_nodo='libre', tex='anillo', tam=2.05*R, color=[0.15, 0.7, 1.1, 0.5], pulso=0.12),
          halo(nombre='cupula_luz', **cp, con_nodo='libre', tex='suave', tam=2.6*R, color=[0.05, 0.35, 0.8, 0.3], pulso=0.1)]
    E += [emisor(nombre='cupula_corriente', **cp, local=True, gira=1.6, tex='chorro', add=False, cantidad=110, vida=0.8, forma='superficie',
                 radio=R*0.99, vel=[0, 0], tam=[0.24, 0.36], rampa=agua_suave, alinear=True, estira=0.5, est_max=2.4),
          emisor(nombre='cupula_brillos', **cp, local=True, gira=1.6, tex='trazo', cantidad=44, vida=0.55, forma='superficie', radio=R, vel=[0, 0],
                 tam=[0.12, 0.2], rampa=r_add([0.4, 1.3, 1.9], 0.7), alinear=True, estira=1.0, est_max=4),
          emisor(nombre='cupula_destellos', **cp, local=True, tex='estrella', cantidad=14, vida=0.45, forma='superficie', radio=R, vel=[0, 0],
                 tam=[0.16, 0.26], curva=POP, rampa=[[0, [1.6, 2.2, 2.6, 0]], [0.3, [1.6, 2.2, 2.6, 0.9]], [1, [1.0, 1.6, 2.2, 0]]]),
          emisor(nombre='cupula_burbujitas', **cp, local=True, pos=[0, -0.75, 0], tex='burbuja', add=False, cantidad=26, vida=1.4, forma='disco',
                 radio=0.7, vel=[0.5, 0.9], tam=[0.05, 0.1], curva=SUBE_BAJA, rampa=burbujas, turb=0.04)]
    cb = dict(nodo='Cupula', siempre=False, umbral=0.9)
    rb = math.sqrt(max(0.0, R*R - Hc*Hc))
    E += [emisor(nombre='cupula_base_espuma', **cb, pos=[0, -Hc + 0.03, 0], sin_escala=True, tex='chorro', add=False, cantidad=30, vida=0.6,
                 forma='anillo', anillo=[rb + 0.05, 0.0], vel=[0.05, 0.15], vel_radial=[0.1, 0.3], tam=[0.14, 0.22], curva=CRECE, rampa=espuma),
          emisor(nombre='cupula_base_ondas', **cb, pos=[0, -Hc + 0.012, 0], sin_escala=True, plano=True, tex='onda', add=False, cantidad=4, vida=1.2,
                 forma='punto', vel=[0, 0], tam=[0.8, 0.9], curva=[[0, 0.7], [1, 2.6]],
                 rampa=[[0, [0.85, 0.97, 1.0, 0.0]], [0.15, [0.85, 0.97, 1.0, 0.5]], [1, [0.85, 0.97, 1.0, 0.0]]])]
    L += [luz(**cp, color=[0.3, 0.8, 1.0], energia=2.4, alcance=2.6, parpadeo=0.1)]
    # sale: el agua sube del suelo y el núcleo infla la cúpula
    sc = dict(nodo=A['suelo'][0], clip=CUP_M, ventana=[0.05, MA.T_CRECE_C[1]], siempre=True)
    E += [emisor(nombre='cupula_sube_agua', **sc, pos=[0, 0.04, 0], tex='chorro', add=False, cantidad=70, vida=0.45, forma='anillo', anillo=[0.95, 0.03],
                 dir=[0, 1, 0], abre=15, vel=[1.6, 2.6], vel_radial=[-0.8, -0.4], amort=1.2, tam=[0.14, 0.22], rampa=agua, alinear=True, estira=0.5,
                 est_max=2.6),
          emisor(nombre='cupula_sube_brillo', **sc, pos=[0, 0.05, 0], tex='trazo', cantidad=40, vida=0.4, forma='anillo', anillo=[0.95, 0.03],
                 dir=[0, 1, 0], abre=12, vel=[2.0, 3.0], vel_radial=[-0.8, -0.4], tam=[0.05, 0.08], rampa=r_add([0.4, 1.4, 2.1], 0.9), alinear=True,
                 estira=1.0, est_max=6),
          emisor(nombre='cupula_nace', **cp, una_vez=True, tex='gota', add=False, cantidad=50, vida=0.5, forma='esfera', radio=0.1, abre=180,
                 vel=[0.8, 1.8], grav=[0, -6, 0], tam=[0.035, 0.06], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False),
          emisor(nombre='cupula_nace_onda', **cp, una_vez=True, sin_escala=True, pos=[0, -Hc + 0.012, 0], plano=True, tex='onda', add=False,
                 cantidad=2, vida=0.6, forma='punto', vel=[0, 0], tam=[0.6, 0.8], curva=[[0, 0.6], [1, 3.4]], rampa=anillo_r)]
    H += [halo(nombre='cupula_nucleo', nodo='Nucleo', clip=CUP_M, ventana=[0.15, 0.75], tex='destello', tam=1.4, color=[0.6, 1.5, 2.2, 0.8],
               pulso=0.2, curva_t=[[0.15, 0.0], [0.35, 1.0], [0.6, 0.6], [0.75, 0.0]])]
    # donde le pegan: onda sobre la cúpula, aro de luz, gotas y destello
    for k in range(len(MA.ASEDIO)):
        ok_ = dict(nodo=f'OndaCupula{k}', siempre=False, una_vez=True, umbral=0.5, clip=CUP_M)
        E += [emisor(nombre='cupula_golpe_onda', **ok_, plano=True, plano_nodo=True, tex='onda', add=False, cantidad=2, vida=0.5, forma='punto',
                     vel=[0, 0], tam=[0.35, 0.45], curva=[[0, 0.4], [1, 2.2]], rampa=[[0, [0.85, 0.97, 1.0, 0.95]], [1, [0.85, 0.97, 1.0, 0.0]]],
                     rot0=False),
              emisor(nombre='cupula_golpe_aro', **ok_, plano=True, plano_nodo=True, tex='anillo', cantidad=1, vida=0.35, forma='punto', vel=[0, 0],
                     tam=[0.3, 0.3], curva=[[0, 0.5], [1, 2.6]], rampa=[[0, [0.3, 1.2, 1.9, 0.9]], [1, [0.1, 0.6, 1.2, 0.0]]], rot0=False),
              emisor(nombre='cupula_golpe_gotas', **ok_, tex='gota', add=False, cantidad=40, vida=0.55, forma='esfera', radio=0.05, dir=[0, 1, 0],
                     dir_mundo=False, abre=55, vel=[1.0, 2.2], grav=[0, -7, 0], tam=[0.03, 0.055], rampa=gota, alinear=True, estira=0.8, est_max=3.5,
                     rot0=False),
              emisor(nombre='cupula_golpe_destello', **ok_, tex='suave', cantidad=1, vida=0.18, forma='punto', vel=[0, 0], tam=[0.7, 0.7],
                     rampa=r_flash([0.3, 1.2, 1.9]))]
        L += [luz(nodo=f'OndaCupula{k}', siempre=False, umbral=0.5, clip=CUP_M, color=[0.3, 0.85, 1.0], energia=1.8, alcance=1.4)]
    # se hincha (junta agua) y revienta: gotas, ola por el suelo, aro gigante, destello y niebla
    E += [emisor(nombre='cupula_carga', nodo='Cupula', clip=CUP_M, ventana=[MA.T_HINCHA_C - 0.05, MA.T_REVIENTA_C], siempre=True, tex='trazo',
                 cantidad=70, vida=0.35, forma='superficie', radio=R*1.5, vel=[0, 0], vel_radial=[-2.4, -1.9], tam=[0.06, 0.09],
                 rampa=r_add([0.3, 1.2, 1.9], 0.85), alinear=True, estira=1.0, est_max=5)]
    H += [halo(nombre='cupula_carga_luz', nodo='Cupula', clip=CUP_M, ventana=[MA.T_HINCHA_C - 0.1, MA.T_SE_VA_C], tex='suave', tam=2.6*R,
               color=[0.15, 0.7, 1.3, 0.45], pulso=0.25, curva_t=[[MA.T_HINCHA_C - 0.1, 0.0], [MA.T_REVIENTA_C, 1.2], [MA.T_SE_VA_C, 0.0]])]
    rv = dict(nodo='Cupula', siempre=False, al_apagar=True, umbral=0.05)
    E += [emisor(nombre='cupula_revienta_gotas', **rv, tex='gota', add=False, cantidad=280, vida=1.1, forma='superficie', radio=R*1.3, vel=[0.3, 1.2],
                 vel_radial=[3.2, 6.0], amort=0.7, grav=[0, -8, 0], tam=[0.045, 0.09], rampa=gota, alinear=True, estira=0.9, est_max=4.5, rot0=False),
          emisor(nombre='cupula_revienta_ola', **rv, pos=[0, -Hc + 0.06, 0], sin_escala=True, tex='chorro', add=False, cantidad=60, vida=0.75,
                 forma='anillo', anillo=[1.1, 0.04], vel=[0.1, 0.5], vel_radial=[3.5, 5.0], amort=1.8, tam=[0.22, 0.36], curva=CRECE, rampa=agua_suave,
                 alinear=True, estira=0.5, est_max=2.4),
          emisor(nombre='cupula_revienta_anillo', **rv, pos=[0, -Hc + 0.012, 0], sin_escala=True, plano=True, tex='onda', add=False, cantidad=3,
                 vida=0.95, forma='punto', vel=[0, 0], tam=[1.4, 1.8], curva=[[0, 0.7], [1, 4.2]], rampa=anillo_r),
          emisor(nombre='cupula_revienta_onda', **rv, tex='onda', add=False, cantidad=1, vida=0.35, forma='punto', vel=[0, 0], tam=[2.4, 2.4],
                 curva=[[0, 0.9], [1, 2.4]], rampa=anillo_r, rot0=False),
          emisor(nombre='cupula_revienta_destello', **rv, tex='suave', cantidad=1, vida=0.28, forma='punto', vel=[0, 0], tam=[3.2, 3.2],
                 rampa=r_flash([0.5, 1.5, 2.2])),
          emisor(nombre='cupula_revienta_niebla', **rv, tex='humo', add=False, cantidad=14, vida=1.2, forma='superficie', radio=R*1.2,
                 vel=[0.05, 0.2], vel_radial=[0.8, 1.6], amort=1.6, tam=[0.5, 0.85], curva=CRECE, rampa=AGUA_NIEBLA_R),
          emisor(nombre='cupula_revienta_espuma', **rv, tex='chorro', add=False, cantidad=24, vida=0.6, forma='superficie', radio=R*1.3,
                 vel=[0.1, 0.4], vel_radial=[1.5, 2.8], amort=2.2, tam=[0.2, 0.32], curva=CRECE, rampa=agua, alinear=True, estira=0.5, est_max=2.2)]
    L += [luz(nodo='Cupula', clip=CUP_M, ventana=[MA.T_REVIENTA_C, MA.T_REVIENTA_C + 0.35], color=[0.4, 0.9, 1.0], energia=5.0, alcance=4.0,
              curva_t=[[MA.T_REVIENTA_C, 0.3], [MA.T_SE_VA_C, 1.0], [MA.T_REVIENTA_C + 0.35, 0.0]])]
    # demostración: los gatos empujados salen mojados, gotean en el aire y salpican al caer
    if 'cuerpo_objetivo' in A:
        tc = MA.T_REVIENTA_C + MA.T_VUELO_C
        for nb in ('Blanco', 'Blanco1', 'Blanco2'):
            E += [emisor(nombre='empujado_gotas', nodo=nb, pos=[0, 0.45, 0], clip=CUP_M, ventana=[MA.T_REVIENTA_C + 0.02, tc], siempre=True,
                         tex='gota', add=False, cantidad=30, vida=0.5, forma='caja', caja=[0.18, 0.3, 0.14], vel=[0, 0.1], grav=[0, -6, 0],
                         tam=[0.03, 0.05], rampa=gota, rot0=False),
                  emisor(nombre='empujado_cae_charco', nodo=nb, pos=[0, 0.01, 0], clip=CUP_M, ventana=[tc, tc + 0.1], siempre=True, una_vez=True,
                         plano=True, tex='onda', add=False, cantidad=2, vida=0.7, forma='punto', vel=[0, 0], tam=[0.5, 0.7], curva=[[0, 0.5], [1, 2.6]],
                         rampa=anillo_r),
                  emisor(nombre='empujado_cae_salpica', nodo=nb, pos=[0, 0.03, 0], clip=CUP_M, ventana=[tc, tc + 0.1], siempre=True, una_vez=True,
                         tex='gota', add=False, cantidad=40, vida=0.6, forma='anillo', anillo=[0.2, 0.0], dir=[0, 1, 0], abre=45, vel=[0.8, 1.6],
                         grav=[0, -7, 0], tam=[0.03, 0.06], rampa=gota, alinear=True, estira=0.8, est_max=3.5, rot0=False)]
