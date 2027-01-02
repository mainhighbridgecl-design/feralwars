"""La voz y los fierros del Rottweiler jugable: juego/audio/efectos/rw_*.ogg y su volumen en indice.json.

    python3 herramientas/rottweiler_sonidos.py [nombre ...]

Son los de su película (rottweiler_pelicula/pelicula_sonido.py): el yunque, el fuelle que respira y su garganta. Los de cada gesto y cada golpe los pone personaje_vivo.gd en el segundo que dice
SUENA (rottweiler_juego.py lo pasa a datos.json); los de las quince habilidades, juego3d/habilidades/recetas_yunta.gd. Habla poco: casi todo lo dice el fierro.
"""
import os, sys, types
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio'), os.path.join(AQUI, 'rottweiler_pelicula')]
sys.modules.setdefault('pelicula', types.ModuleType('pelicula'))                                                        # el guion del video no hace falta: acá solo se usan los sonidos
import pelicula_sonido as PE
from pelicula_sonido import *
import sonidos_juego as S

PS = PE.PS; J = {}; T0 = {}
def suena(n, que, desde=0.0):
    """desde: en qué segundo de la animación empieza el archivo. Adentro se escribe todo con los segundos de la animación."""
    def pone(f): J['rw_' + n] = (lambda: PON_(desde, *f()), que); T0['rw_' + n] = desde; return f
    return pone
def PON_(desde, seg, *c): return S.corto(seg - desde, *[(max(0.0, t - desde), np.asarray(x, float)[int(max(0.0, desde - t)*SR):], v) for t, x, v in c])
def clang(k=0, v=1.0, seg=.9): return mix(yunque(k, seg)*.95, golpe_seco(340, 120, .09, .9, 5200)*.40, en(.02, crepitar(.30, 420, 1.0))*.14)*v
def lena(n=5, k=0): return une_(*[(madera(420 + 170*((i*3 + k) % 5), .07), .038*i, .8 - .08*i) for i in range(n)])               # el piso que se parte: tablones, uno tras otro
def bom(k=1.0): return np.tanh(mix(PS.pisa_s(k)*1.0, pum(76, 25, .75, 420)*.95, crac_()*.55)*1.2)                      # algo muy pesado que llega al suelo
def lengua(seg=.8, k=1.0): return mix(flama()*.9, en(.05, fuego(seg))*.5, en(.05, crepitar(seg, 160*k, 1.0))*.35)       # el fuego que sube
def paso(k=0): return pie_s(k)
def hum(k=0): return jm(k)

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz', .28)                                                                                             # dos puñetazos en la puerta, y baja la cabeza una vez
def _(): return 1.65, (.33, clang(-3), .85), (.54, clang(0), 1), (1.02, hum(1), .75)
@suena('risa', 'voz', .16)                                                                                             # se aguanta; el fuelle lo delata; carcajada; aquí no pasó nada
def _(): return 2.60, (.20, hum(0), .40), (.39, hum(1), .42), (.58, hum(2), .46), (.80, jo(5), .95), (.80, brasas_s(.6), .22), (1.88, PS.garg([('m', .07, 92, 80)], 1.0, .7), .45), (2.10, resopla(), .28)
@suena('enojo', 'rugido', .40)                                                                                         # uno, dos... al tres ya estás tarde
def _(): return 2.80, (.46, clang(-4), .50), (.46, paso(0), .5), (.90, clang(-2), .62), (.90, paso(0), .6), (.98, fuelle_s(.40, True), .35), (1.36, clang(1, 1.0, 1.2), .72), (1.48, ruge(.95, 80), 1), (1.50, flama(), .5), (2.24, resopla(), .4)
@suena('triste', 'voz', .22)                                                                                           # queda una brasa. La sopla. No prende
def _(): return 3.10, (.26, bisagra(True), .40), (.50, crepitar(1.6, 14, 1.0), .45), (1.22, soplo(.36), .55), (1.26, brasas_s(.5), .25), (1.88, suspira(), 1), (2.38, bisagra(False), .5)
@suena('susto', 'voz', .04)                                                                                            # se le abre sola la puerta del horno
def _(): return 1.60, (.06, PS.toma_aire(.22), .8), (.07, bisagra(True), .6), (.09, flama(), .9), (.28, paso(0), .55), (.31, paso(1), .5), (.69, bisagra(False), .85), (1.10, hum(2), .5), (1.26, hum(0), .45)
@suena('carino', 'habito', .22)
def _(): return 2.70, (.26, bisagra(True), .55), (.45, brasas_s(2.1, .7), .55), (1.10, hum(1), .8), (1.32, hum(0), .7), (1.50, fuelle_s(.9, False), .35)
@suena('orgullo', 'habito', .95)                                                                                       # le saca una mota al filo de un soplido; brilla; al hombro
def _(): return 2.70, (.96, fuelle_s(.16, True), .3), (1.12, soplo(.34), .9), (1.70, yunque(12, 1.0), .42), (1.92, hum(0), .55), (2.14, metalico(690, .4, (1, 1.5, 2.6), 8), .22), (2.16, tela(.12), .3)
@suena('victoria', 'rugido', .28)
def _(): return 2.60, (.30, clang(-9, 1.0, 1.1), .55), (.50, ruge(1.10, 80), 1), (.52, lengua(.8), .6), (1.98, resopla(), .4)
@suena('baile', 'habito', .0)                                                                                          # el piso es el tambor y las hachas, el yunque
def _(): return 1.98, *[(max(.0, .5*i), mix(paso(i), pum(84, 34, .34, 600)*.6), .95) for i in range(4)], (.25, clang(0, 1, .5), .55), (1.25, clang(3, 1, .5), .60), (.98, fuerza_s(0), .5), (1.46, ladra(0, .30), .9)

# ------------------------------------------------------------------ cuando nadie lo apura
@suena('afila', 'habito', .84)                                                                                         # tic. Tic. Tac. Lo mira. Falta poco
def _(): return 3.55, (.86, yunque(2, .7), .55), (1.28, yunque(4, .8), .65), (1.70, yunque(0, 1.1), .85), (2.80, soplo(.34), .7), (3.12, yunque(12, .4), .25), (3.25, hum(0), .5)
@suena('secreto', 'habito', 1.48)                                                                                      # saca una brasa y la deja en el suelo
def _(): return 3.90, (1.52, bisagra(True), .5), (1.70, brasas_s(1.0, .7), .5), (1.90, PS.toma_aire(.2), .35), (2.80, tela(.3), .3), (3.26, golpe_seco(420, 230, .05, .7, 3200), .5), (3.28, crepitar(.5, 200, 1.0), .5)
@suena('nada', 'habito', 4.34)                                                                                         # él no fue
def _(): return 5.10, (4.36, bisagra(False), .9), (4.78, hum(0), .7)
@suena('estira', 'habito', .30)                                                                                        # el cuello para un lado, para el otro, y abre el pecho
def _(): return 3.05, (.34, paso(1), .3), (.86, une_((crac_(), 0, 1), (madera(1300, .03), .03, .5), (madera(1650, .03), .055, .4)), .75), (1.40, une_((crac_(), 0, 1), (madera(1200, .03), .025, .5), (madera(1500, .03), .05, .5)), .85), (1.46, fuelle_s(.40, True), .5), (1.84, grune_s(.62, 62), .9), (1.90, suspira(), .5), (2.82, metalico(610, .3, (1, 2.1, 3.3), 9), .25)
@suena('sienta', 'golpe_', .28)
def _(): return 1.10, (.30, paso(0), .35), (.32, metalico(610, .3, (1, 2.1, 3.3), 9), .18), (.42, tela(.3), .4), (.74, mix(pum(88, 34, .4, 600), tela(.12)*.4), 1), (.75, yunque(-9, .35), .22), (.86, resopla(), .5)
@suena('sentado', 'habito', .30)                                                                                       # se frota las manos frente a su propio pecho
def _(): return 2.90, (.32, brasas_s(2.5, .7), .75), *[(.42 + .25*i, ras(.20, 1500 - 140*(i % 2)), .42) for i in range(4)], (1.60, fuelle_s(1.2, False), .40)
@suena('para', 'esfuerzo', .10)
def _(): return 1.10, (.14, bisagra(False), .4), (.28, fuerza_s(2), .8), (.48, paso(0), .5), (.72, metalico(640, .35, (1, 2.1, 3.3, 4.9), 9), .45)
@suena('bostezo', 'voz', .60)                                                                                          # no estaba durmiendo
def _(): return 2.15, (.74, PS.toma_aire(.18), .5), (.82, hum(2), .8), (1.10, suspira(), .9)
@suena('sueno', 'habito', .15)                                                                                         # ronca con el fuelle
def _(): return 4.95, (.15, fuelle_s(1.10, True), .75), (1.25, mix(fuelle_s(1.25, False), PS.garg([('m', 1.0, 58, 46)], 1.0, .8)*.40), .9), (2.65, fuelle_s(1.10, True), .70), (3.75, mix(fuelle_s(1.18, False), PS.garg([('m', .95, 56, 44)], 1.0, .8)*.40), .82), (.20, brasas_s(4.4, .5), .45)
@suena('despierta', 'voz', .22)                                                                                        # ¿dormido yo?
def _(): return 1.60, (.26, hum(1), .5), (.62, fuelle_s(.28, True), .6), (.90, flama(), .6), (.92, mix(resopla(), hum(0)*.6), .9)

# ------------------------------------------------------------------ pelea
@suena('tajo1', 'golpe_')
def _(): return .40, (0, tajo_s(0), 1), (.03, metalico(760, .20, (1, 1.51, 2.4), 16), .10)
@suena('tajo2', 'golpe_')
def _(): return .44, (0, tajo_s(2), 1), (.03, metalico(690, .24, (1, 1.51, 2.4), 14), .12)
@suena('esfuerzo1', 'esfuerzo')
def _(): return .24, (0, fuerza_s(0), 1)
@suena('esfuerzo2', 'esfuerzo')
def _(): return .26, (0, fuerza_s(2), 1)
@suena('ladra', 'voz')                                                                                                 # uno solo, seco, con todo el pecho
def _(): return .42, (0, ladra(1, .32), 1)
@suena('grunido', 'esfuerzo')
def _(): return .85, (0, grune_s(.78, 66), 1)
@suena('duele', 'esfuerzo', .02)
def _(): return .86, (.03, PS.garg([('a', .05, 126, 118), ('m', .10, 112, 82)], 1.0, 1.0, .85), 1), (.10, raspa(), .35), (.56, resopla(), .45)
@suena('mareo', 'voz')
def _(): return 1.40, (.05, PS.garg([('m', .32, 98, 116), ('o', .30, 116, 86), ('m', .42, 86, 98)], 1.0, .6, .9), 1), (.20, olla_s(1), .25)
@suena('cae', 'golpe_', .10)                                                                                           # cae de rodillas y se le va apagando el fuego
def _(): return 1.55, (.12, PS.garg([('a', .10, 118, 96), ('m', .16, 96, 66)], 1.0, 1.0, .85), .7), (.33, clang(-7, 1, .8), .40), (.36, olla_s(0), .30), (.41, mix(pum(92, 32, .5, 600), paso(1)*.6), 1), (.62, pum(110, 44, .3, 700), .45), (.80, suspira(), .55), (.95, soplo(.36), .18)
@suena('levanta', 'esfuerzo', .28)
def _(): return 1.42, (.32, fuerza_s(1), .7), (.56, paso(0), .5), (.74, flama(), .45), (.76, metalico(640, .35, (1, 2.1, 3.3, 4.9), 9), .40), (.80, grune_s(.42, 70), .8), (1.04, resopla(), .55)

# ------------------------------------------------------------------ hachas (las llama recetas_yunta.gd: el segundo 0 es cuando se dibuja la receta)
@suena('fierro1', 'golpe_')
def _(): return .95, (0, hachazo_s(0), .75), (0, clang(0), .80)
@suena('fierro2', 'golpe_')                                                                                            # el segundo, más adentro
def _(): return 1.35, (0, hachazo_s(1), 1), (0, clang(-5, 1, 1.2), .75), (.01, pum(92, 30, .5, 500), .7), (.03, lena(4), .30), (.03, lengua(.45), .35)
@suena('torbellino', 'golpe_')
def _(): return 1.30, (0, gira_hacha(.64), .85), (0, tajo_s(0), .55), (.25, tajo_s(1), .55), (.50, tajo_s(2), .5), *[(.02 + .25*i, yunque((0, 3, 5)[i], .35), .28) for i in range(3)], (0, fuego(.65), .40), (.612, mix(bom(.6), clang(-7, 1, .6)*.45), .85), (.64, lena(5), .30)
@suena('siega', 'golpe_')                                                                                              # la media luna que corre por el piso
def _(): return 1.10, (0, tajo_s(2), .95), (.0, lengua(.7), .80), (.03, lena(7, 1), .55), (.05, bom(.45), .50)
@suena('vuela', 'golpe_')
def _(): return .78, (0, gira_hacha(.74), 1), (0, tajo_s(0), .5), (0, fuego(.72), .35)
@suena('ataja', 'golpe_')                                                                                              # clac: a la mano
def _(): return .55, (0, cachetada(), .8), (0, yunque(-7, .45), .50), (.02, tela(.10), .25)
@suena('calienta', 'golpe_')                                                                                           # los filos pasan de rojo a blanco
def _(): return .34, (0, al_rojo(.27), 1)
@suena('ejecuta', 'rugido')
def _(): return 2.20, (0, bom(1.35), 1), (0, clang(-12, 1, 1.7), .75), (.02, hachazo_s(1), .75), (.02, lengua(1.3, 1.4), .95), (.05, lena(8), .45), (.60, brasas_s(1.3), .35)

# ------------------------------------------------------------------ furia
@suena('aspira', 'rugido')                                                                                             # se encoge sobre el fuelle, aspira... y ruge
def _(): return 2.40, (0, fuelle_s(.46, True), .65), (.05, al_rojo(.42), .32), (.48, ruge(1.10, 74), 1), (.50, lengua(1.2, 1.3), .80), (.50, bom(.8), .55), (1.20, brasas_s(1.1), .30)
@suena('salta', 'golpe_')
def _(): return .52, (0, bom(.35), .5), (.02, fuerza_s(0), .7), (.08, tela(.25), .35), (.10, tajo_s(0), .6), (.10, fuego(.36), .4)
@suena('cae_todo', 'rugido')
def _(): return 2.10, (0, bom(1.5), 1), (0, clang(-10, 1, 1.5), .65), (.01, lengua(1.1, 1.3), .85), (.04, lena(9, 2), .50), (.62, olla_s(1), .28), (.60, brasas_s(1.2), .30)
@suena('cornada', 'golpe_')
def _(): return 1.10, (0, mix(golpe_seco(210, 74, .16, 1.0, 3200), madera(300, .3)*.9, pum(110, 40, .4, 800)*.8), 1), (.0, clang(-2, 1, .8), .42), (.06, silba(.75, 1500), .22)
@suena('martinete', 'rugido')                                                                                          # la pata que baja: la herradura contra la piedra
def _(): return 1.90, (0, bom(1.2), .72), (0, clang(5, 1, 1.4), 1), (0, une_((crac_(), 0, 1), (crac_(), .05, .8)), .8), (.02, lena(10, 1), 1), (.02, lengua(.7), .85), (.30, pum(70, 26, .6, 380), .45), (.55, brasas_s(1.2), .28)
@suena('frenesi', 'rugido')                                                                                            # un hacha contra la otra, cada vez más rápido
def _(): return 2.20, *[(t, clang((0, 2, 4, 5, 7, 9)[i], 1, .6 + .1*(i == 5)), .46 + .07*i) for i, t in enumerate((.18, .40, .58, .72, .84, .94))], (.05, grune_s(.9, 60), .35), (.20, al_rojo(.8), .25), (1.04, ruge(.55, 88), 1), (1.08, lengua(.9, 1.3), .75)

# ------------------------------------------------------------------ aguante
@suena('grune', 'rugido')                                                                                              # tres vueltas de fuelle, desde muy abajo
def _(): return 1.60, (.10, grune_s(1.10, 50), 1), (.12, PS.tiembla(.95), .50), *[(.16 + .24*i, pum(66 - 4*i, 30, .34, 340), .55) for i in range(3)], (.52, resopla(), .30)
@suena('carbon', 'golpe_')                                                                                             # le echa un carbón, cierra de un palmazo y el fuelle hace el resto
def _(): return 2.60, (.12, bisagra(True), .55), (.22, brasas_s(.8), .45), (.52, madera(900, .06), .5), (.54, crepitar(.3, 400, 1.0), .4), (.93, mix(bisagra(False), clang(-5, 1, .5)*.5, cachetada()*.4), 1), (1.18, fuelle_s(.24, True), .7), (1.42, ruge(.52, 82), .9), (1.44, lengua(.9), .75), (1.50, une_(*[(yunque(12 + q, .8), .10*i, .5) for i, q in enumerate((0, 4, 7, 12))]), .22)
@suena('reto', 'rugido')                                                                                               # clang, clang en su yunque, y te apunta
def _(): return 1.75, (.22, clang(0, 1, 1.0), .85), (.43, clang(-3, 1, 1.3), 1), (.70, grune_s(.90, 56), 1), (.74, pum(72, 30, .6, 380), .7), (.80, fuelle_s(.5, False), .25)
@suena('planchas', 'golpe_')                                                                                           # tres planchas y tres más: clanc, clanc, clanc
def _(): return 1.75, (.18, cachetada(), .3), (.18, yunque(-8, .5), .45), (.20, grune_s(.9, 48), .40), *[(max(0, t - .20), fuu(.20, 2600, 700, .85), .30) for t in (.42, .67, .89)], *[(t, mix(clang((-7, -5, -3, -6, -4, 0)[i], 1, .7), pum(150, 64, .14, 900)*.5), .62 + .06*(i % 3)) for i, t in enumerate((.42, .67, .89, .55, .78, .99))]
@suena('toro', 'rugido')                                                                                               # escarba, resopla, y ya no lo frena nadie
def _(): return 2.20, (.15, raspa(), .60), (.40, raspa(), .68), (.27, resopla(), .55), (.52, resopla(), .60), (.78, ruge(.80, 76), 1), (.79, bom(1.1), .85), (.80, lengua(1.0, 1.2), .70), (.82, clang(-9, 1, 1.0), .35)

# ------------------------------------------------------------------ qué suena en cada animación: [nombre, segundo, qué tan seguido]
def _de(n, *mas): return [['rw_' + n, max(.01, T0['rw_' + n]), *mas]]
SUENA = {'Saludo': _de('hola'), 'Risa': _de('risa'), 'Enojo': _de('enojo'), 'Tristeza': _de('triste'), 'Sorpresa': _de('susto'), 'Carino': _de('carino'), 'Orgullo': _de('orgullo'), 'Victoria': _de('victoria'), 'Baile': _de('baile'),
         'Afila': _de('afila'), 'Secreto': _de('secreto') + _de('nada'), 'Se_estira': _de('estira'), 'Se_sienta': _de('sienta'), 'Sentado': _de('sentado'), 'Se_para': _de('para'), 'Se_duerme': _de('bostezo'), 'Dormido': _de('sueno'), 'Despierta': _de('despierta'),
         'Aturdido': _de('mareo', .6), 'Impacto_fuerte': _de('duele', .7), 'Cae': _de('cae'), 'Levanta': _de('levanta'),
         'Ataque1': [['rw_tajo1', .07], ['rw_tajo2', .41], ['rw_esfuerzo1', .09, .25]], 'Ataque2': [['rw_tajo2', .07], ['rw_tajo1', .40], ['rw_esfuerzo2', .09, .25]], 'Ataque3': [['rw_tajo1', .07], ['rw_tajo2', .39], ['rw_ladra', .40, .5]],
         'Zarpazo1': [['rw_esfuerzo1', .08, .35]], 'Zarpazo2': [['rw_esfuerzo2', .08, .35]],
         'Doble_hachazo': [['rw_tajo1', .11], ['rw_esfuerzo1', .14], ['rw_tajo2', .31], ['rw_ladra', .35]], 'Torbellino': [['rw_grunido', .10]], 'De_lado': [['rw_esfuerzo2', .13]], 'Voladora': [['rw_esfuerzo1', .12], ['rw_tajo1', .13]],
         'Ejecutar': [['rw_tajo2', .37], ['rw_ladra', .41]], 'Salto_furioso': [['rw_tajo2', .34], ['rw_ladra', .37]], 'Cabezazo': [['rw_esfuerzo2', .12]], 'Pisoton': [['rw_esfuerzo1', .12]]}

if __name__ == '__main__': S.FUERTE.update(voz=-27.5, habito=-34.0, golpe_=-26.5, esfuerzo=-31.0, rugido=-23.0); S.guarda(J, [n if n.startswith('rw_') else 'rw_' + n for n in sys.argv[1:]] or None)
