"""Cuervo Agorero para el juego: escribe arte3d/monstruos/cuervo_agorero/modelo.glb, juego/datos/ataques_cuervo_agorero.json y sus sonidos.

    python3 herramientas/agorero_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Ocupa el lugar del «cuervo» de cajas (Pueblo Tejado, Nv 5): conserva su id, sus lugares, lo que suelta y su carta. El Cuervo de las sombras sigue con la malla
de antes. Lo mueve juego3d/combate/cuervo_agorero.gd. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.
Es de los primeros que se encuentran: pega poco, avisa largo y ningún ataque deja sin mando más de medio segundo.
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import ataques_monstruos as AM
from ataques_monstruos import g, ataque
import agorero_clips as K
QUIEN = 'cuervo_agorero'
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Vuelo_loop='Correr_loop', Festeja='Victoria')          # para perseguir vuela bajito en vez de correr
FUERA = ('Correr_loop', 'Duerme_loop', 'Derrotado_loop'); GESTOS = dict(Acicala=2, Sacude=1.5, Carta=2.5, Carta_mala=1, Grazna=1.5, Ladea=2, Polilla=2, Vela=1.5)
CUERVO = dict(id=QUIEN, nombre='Cuervo Agorero', modelo='agorero/Cuervo_agorero.glb', rival=None, escala=1.15, raiz='Cuervo', camina=.63, corre=2.8, corre_desde=1.8, ficha=dict(nivel=5, rango='normal', velocidad=2.8, alto=1.45, radio=.35, alcance=1.25),
    respiro=(.8, 1.5), gestos=GESTOS, sorpresa=('Te_vio', 1.0, 1.7), gana=('Victoria', 1.0, 3.0), quieto=('Idle', 1.5), aparte={'Carta_mala': 'Si no te da ninguna carta, a veces la mala le sale a él y entra en pánico.'},
    ataques=dict(
        picotazo=ataque('Picotazo', 'Picotazo', [g(.62, .8, r=.6)], z=.80, de=0, hasta=1.9, peso=5, espera=1.6, aviso=.62, corta=1.15, grupo='basico', entra=.7, esquiva='Retrocede cuando echa la cabeza atrás.'),
        aletazo=ataque('Aletazo', 'Aletazo', [g(K.T_ALE_GOLPE, .5, ('empujado', .35, 1.8), forma='propio', r=2.3)], z=1.0, de=0, hasta=2.0, peso=2, espera=9, aviso=1.0, corta=1.35, entra=.1, cono=110, esquiva='Ponte a su espalda: el viento sale para adelante.'),
        cartas=ataque('Cartas', 'Tres cartas', [g(K.T_CAR2_SUELTA, .7, ('debilitado', 3, 15), forma='franja', largo=6.0, ancho=.32)], z=3.0, de=1.8, hasta=6.0, peso=3, espera=7, aviso=.95, corta=1.7, entra=.1, abanico=[-20, 0, 20], vuelan=.7, le_sale=.35,
            esquiva='Pasa entre dos cartas. Si no te da ninguna, a veces la mala le sale a él.'),
        maleficio=ataque('Maleficio', 'Maleficio', [g(K.T_MAL2_CAE, 1.1, ('frenado', 2, 30), r=1.2)], z=1.1, de=1.0, hasta=5.0, peso=2, espera=14, aviso=1.7, corta=2.8, entra=.3, estira=4.0, piezas=['FxCarta', 'FxSello', 'FxHumo', 'FxEstrella'], vida=.75, esquiva='Sal del sello antes de que caigan las cartas.'),
        picada=ataque('Picada', 'Picada', [g(K.T_PCD_GOLPE, 1.0, r=.95)], z=.95, de=1.2, hasta=4.8, peso=2, espera=11, aviso=1.3, corta=2.0, entra=3.8, viaja=(.45, 1.28), esquiva='Muévete cuando se da vuelta en el aire.'),
        graznido=ataque('Graznido', 'Graznido maldito', [g(K.T_GRI_GOLPE, .3, ('aterrorizado', .5, 0), forma='propio', r=3.0)], z=1.2, de=0, hasta=2.8, peso=1.4, espera=18, aviso=.95, corta=1.6, entra=.1, cono=80, vida=.5, esquiva='Córrete a su costado cuando toma aire.')))

def tabla():
    class G(AM.Glb):
        def mundo(s, clip, pieza, t): return super().mundo(clip, 'Cuerpo' if pieza == 'Cadera' else pieza, t)
    AM.Glb = G; AM._ATAQUES = {QUIEN: [a['clip'] for a in CUERVO['ataques'].values()]}; J = AM.arma(CUERVO); no = {c.replace('_loop', '') for c in FUERA}
    J['con_efectos'] = sorted({NOMBRES.get(c, c) for c in J['con_efectos'] if c not in no and c != 'Vuelo'} | {'Aturdido'}); r = os.path.join(RAIZ, f'juego/datos/ataques_{QUIEN}.json'); json.dump({QUIEN: J}, open(r, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(r, J['ficha'])

def modelo():
    import agorero
    import re
    for n, c in list(vars(agorero).items()):          # en la sombra del juego las plumas y el sombrero quedaban negros: lo oscuro se aclara, lo claro y lo rojo no se tocan
        if re.fullmatch(r'[A-Z]+\d?', n) and n not in 'XYZ' and np.shape(c) == (3,) and max(c) < .30 and not n.startswith('ROJO') and n != 'NEGRO': setattr(agorero, n, np.asarray(c)*2.5)
    m = agorero.construir(True); m.clips = [(NOMBRES.get(c[0], c[0]), *c[1:]) for c in m.clips if c[0] not in FUERA]; fx = [n for n in m.orden if n.startswith('Fx')]; hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    P = dict(Sombrero=1.5, Cabeza=1.5, PicoInf=1.3, Polilla=.6, AlaPolD=.6, AlaPolI=.6, Manto=1.1, **{f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 2.0), ('Parpado', 1.5), ('Ceja', 1.4), ('Pie', 1.2))})
    ruta = os.path.join(RAIZ, 'arte3d/monstruos', QUIEN, 'modelo.glb'); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', 9000, P), ('PielBaja', 2800, P)], entera=(26000, P, 26), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')

def sonido():
    """Los de su video (agorero_sonido.py), desde el cero de cada clip y a la velocidad del juego, sin lo que hacía el muñeco."""
    import agorero_sonido as S, agorero_video as V
    from sinte import SR, guardar
    from ataques_monstruos import Reloj
    J = json.load(open(os.path.join(RAIZ, f'juego/datos/ataques_{QUIEN}.json'), encoding='utf-8'))[QUIEN]; T = {n: t for n, t, _ in K.CLIPS}; ESC = {e['clip']: i for i, e in enumerate(V.ESCENAS)}; X = {}
    m, mix = S.pico, S.mix; OTROS = {'Acicala': [(S.fuu(.10, 600, 1800), .5, .3), (S.ras(.08, 2500), 1.2, .3), (S.ras(.08, 2300), 1.9, .3)], 'Sacude': [(S.aleteo(8, .04), .5, .6)], 'Grazna': [(S.cra(760 - 40*k, .28, .8), t - .05, .6) for k, t in enumerate((.5, .95, 1.4))], 'Ladea': [(S.cra(560, .14, .5), .45, .25), (S.cra(700, .14, .5), 1.35, .25)]}
    NO = {'Picotazo': .55, 'Aletazo': 1.0, 'Cartas': 1.4, 'Picada': 1.31}          # desde acá sonaba el golpe al muñeco
    def pista(clip, rel, hasta, ataque):
        y = np.zeros(int((rel.real(hasta) + .5)*SR))
        def p(x, t, v=.5, pan=0.0, rev=.18):
            if t > hasta or (ataque and t >= NO.get(clip, 99)): return
            i = int(rel.real(max(0.0, t))*SR); x = np.asarray(x, float)*v; x = x[:len(y) - i]; y[i:i + len(x)] += x
        if clip in OTROS: [p(*q) for q in OTROS[clip]]
        else: Z = type('Z', (), dict(poner=staticmethod(p))); S.efectos(Z, ESC[clip], 0.0, T[clip])
        k = int(.4*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.6)
    for n, a in J['ataques'].items(): X[n] = (pista(a['clip'], Reloj([(t, v) for t, v in a['ritmos']]), a['corta'], True), -10)
    R1 = Reloj([(0.0, 1.0)])
    for c in GESTOS: X['gesto_' + c.lower()] = (pista(c, R1, T[c], False), -15)
    X.update(te_vio=(pista('Te_vio', R1, 1.7, False), -11), victoria=(pista('Festeja', R1, 3.0, False), -11), muere=(pista('Muerte', R1, 3.4, False), -9), alerta=(m(S.cra(900, .22, .9))*.8, -11), herido1=(m(S.cra(980, .13, .8))*.8, -11), herido2=(m(S.cra(860, .16, .8))*.8, -11),
        pega=(m(mix(S.madera(820, .1), S.pum(170, 60, .22)))*.85, -9), golpazo=(m(mix(S.pum(160, 45, .4), S.cachetada()*.5))*.85, -6))
    d_ = os.path.join(RAIZ, 'juego/audio/efectos'); ind = os.path.join(d_, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items(): guardar(x, os.path.join(d_, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{n:20s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()
