"""Heraldo Cabrío V6 para el juego: escribe arte3d/monstruos/heraldo_abismo/modelo.glb, juego/datos/ataques_heraldo_abismo.json y sus sonidos.

    python3 herramientas/heraldo_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Sale de paquetes/heraldo_v6 (modelo, 15 animaciones y sonidos ya terminados). Ocupa el lugar del «heraldo_cabrio» anterior (Valle de las Sombras, Nv 68): conserva su id, sus lugares, lo que
suelta y su carta. Sigue peleando de lejos: el sello, el fuego y la liturgia aparecen donde está parado el jugador. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.
"""
import os, sys, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import diseno_al_juego as D
from ataques_monstruos import g, ataque
QUIEN = 'heraldo_abismo'; E = 1.45; PAQUETE = os.path.join(RAIZ, 'paquetes/heraldo_v6/Godot'); GLB = '../../paquetes/heraldo_v6/Godot/Heraldo.glb'
FX = ('Sello', 'Llama*', 'Brasa*'); LEJOS = dict(estira=2.4, piezas=['Sello', 'Llama', 'Brasa'], entra=.6)          # lo que aparece junto al blanco se corre hasta donde esté
COPIAS = {'Caminar_loop': 'Procesion_loop', 'Correr_loop': 'Procesion_loop', 'Te_vio': 'Sentencia', 'Impacto_fuerte': 'Impacto'}; FUERA = ('Procesion_loop', 'Retirada_loop', 'Cenizas_loop', 'Invocacion', 'Vigilia_loop')
GESTOS = dict(Rezo=2.5)
HERALDO = dict(id=QUIEN, nombre='Heraldo Cabrío', modelo=GLB, rival=None, escala=E, raiz='Entidad', camina=1.4, corre=2.2, corre_desde=2.0, ficha=dict(nivel=68, rango='normal', velocidad=1.8, alto=2.6, radio=.6, alcance=1.9),
    respiro=(.7, 1.3), gestos=GESTOS, sorpresa=('Te_vio', 1.0, 1.7), gana=('Victoria', 1.0, 2.5), quieto=('Idle', 1.4), aparte={},
    ataques=dict(
        sentencia=ataque('Sentencia', 'Sentencia', [g(.85, .8, ('debilitado', 3, 20), forma='propio', r=2.7)], z=1.4, de=0, hasta=2.6, peso=4, espera=3.0, aviso=1.1, corta=1.7, entra=.1, cono=90, color='#c060ff', esquiva='Sal de su frente cuando abre la mandíbula.'),
        sello=ataque('Sello_del_abismo', 'Sello del abismo', [g(1.10, .4, ('enredado', 1.0), r=1.15)], z=2.04, de=1.2, hasta=6.6, peso=3, espera=9, aviso=1.2, corta=2.8, esquiva='Sal del círculo antes de que se cierre.', color='#ff7ac8', charco=dict(golpe=0, r=1.15, s=2.0, color='#c0407a', estados=[dict(tipo='frenado', s=.8, valor=40)]), **LEJOS),
        fuego=ataque('Fuego_negro', 'Fuego negro', [g(1.55, 1.2, ('quemado', 3, .4), r=1.05)], z=2.04, de=1.2, hasta=6.8, peso=3, espera=5.0, aviso=1.55, corta=3.5, esquiva='Muévete apenas se dibuja el sello: el fuego sale del centro.', color='#ff4060', **LEJOS),
        liturgia=ataque('Liturgia', 'Liturgia', [g(2.48, 1.6, ('quemado', 4, .5), r=1.5)], z=2.04, de=1.2, hasta=6.8, peso=2, espera=16, aviso=2.45, corta=4.3, vida=.7, esquiva='Aléjate mientras reza: el fuego llega al final de la frase.', color='#ff4060', **LEJOS)))

def tabla(): D.tabla(HERALDO, {}, FUERA, cadera='Pecho', con_efectos=['Sello_del_abismo', 'Fuego_negro', 'Liturgia'])

def modelo():
    d = D.Diseno(GLB, fx=FX, aclara=(.22, 2.6)); P = {'Craneo': 1.6, 'Mandibula': 1.5, 'Ojo*': 2.5, 'Baculo': 1.4, 'Granate': 1.8, 'Falange*': 1.3, 'Dedo*': 1.3, 'Particula*': .7, 'Rastro*': .7}
    print(d.escribir(f'arte3d/monstruos/{QUIEN}/modelo.glb', copias=COPIAS, quita=FUERA, entera=(26000, P, 30), niveles=[('PielMedia', 9500, P, 45, .02), ('PielBaja', 3400, P, 70, .07)], efectos=(5000, {}, 46), guarda=('Pecho',), estiran=FX))

def sonido():
    from scipy import signal
    from sinte import SR
    def lee(c):
        w = wave.open(os.path.join(PAQUETE, 'audio', c + '.wav')); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)/32768; return x if w.getframerate() == SR else signal.resample_poly(x, SR, w.getframerate())
    T = {c: len(lee(c))/SR for c in ('Rezo', 'Sentencia', 'Sello_del_abismo', 'Fuego_negro', 'Liturgia', 'Victoria', 'Muerte', 'Impacto')}; golpe = lee('Impacto'); n = lambda x: x/max(np.abs(x).max(), 1e-6)
    corto = lambda x, s: n(x[:int(s*SR)]*np.linspace(1, 0, int(s*SR))[:len(x[:int(s*SR)])]**.7)
    f = lee('Fuego_negro'); i = int(1.42*SR)
    D.sonidos(QUIEN, lambda p, c: p(lee('Sentencia' if c == 'Te_vio' else c), 0.0, 1.0), T, GESTOS, dict(alerta=(corto(lee('Vigilia'), 1.2)*.8, -12), herido1=(corto(golpe, .7)*.8, -11), herido2=(corto(np.interp(np.arange(0, len(golpe) - 1, 1.12), np.arange(len(golpe)), golpe), .6)*.8, -11),
        pega=(corto(f[i:], .5)*.8, -10), golpazo=(corto(f[i:], .9)*.85, -7)), otros=dict(te_vio=('Te_vio', 1.7, -12), victoria=('Victoria', 2.5, -11), muere=('Muerte', 2.95, -9)))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()
