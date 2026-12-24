import json, os, sys, math
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas']
import lobo_feroz_pelea as K, lobo_feroz_rival as RI
E_ = 1.300
def S(tit, anim, t0, t1, cam, **k): return dict(tit=tit, anim=anim, t0=t0, t1=t1, cam=list(cam), **{a: (list(b) if isinstance(b, tuple) else b) for a, b in k.items()})
GU, GG = 'Guardia', 24                                       # en el duelo mira un poco hacia la cámara
B = [-.70, -.80, GG]; B2 = [.70, -.80, -GG]                      # dónde pelea (B2: en espejo, para verlo desde su izquierda)
def en(d, lado=0.0, b=B): a = math.radians(b[2]); return [round(b[0] + d*math.sin(a) + lado*math.cos(a), 3), round(b[1] + d*math.cos(a) - lado*math.sin(a), 3)]      # a d metros delante de él, y lado a su izquierda
def Z(d, giro=None, lado=0.0, b=B): return [*en(d, lado, b), (b[2] + 222) if giro is None else giro]
V_CAM, V_COR = 1.01, 5.50; NADA = dict(paja=None, palos=None, ladrillos=None)
SB = [-2.55, -1.10, 58]; s1, s2, s3 = K.SOPLOS; VI, (SALE, CAE_L, TOCA) = RI.viaje(K)                              # el soplido, de costado: él a la izquierda y el leñador a la derecha; VI: lo que le pasa segundo a segundo
SO = dict(de=SB, casas=NADA, lena=[0, 0, SB[2] + 222], viaje=VI, surco=SALE, escondido=[[K.G_SOP - .06, K.G_SOP + .14]], nevado=K.G_SOP - .1, monton=CAE_L, monton_d=9.2, luego=GU, ruidos=[[s1[0] + .10, 'Arrastra', .8], [s2[0] + .10, 'Arrastra', 1.0], [s2[0] + .12, 'gira', .8], [s3[0] + .12, 'Arrastra', 1.0], [SALE + .05, 'Vuela', 1.0], [CAE_L - .02, 'Clavado', 1.0], [TOCA - .03, 'Cae_tieso', 1.0]], empuja=[[s1[0] + .07, s1[1] + .08, 40], [s2[0] + .07, s2[1] + .10, 66], [s3[0] + .07, K.G_SOP + .02, 92]], molino=[[s2[0] + .10, s2[1] + 1.0, 3]],
          pufs=[[CAE_L, 9.2, .10, 1.25], [TOCA, 10.9, .05, 1.0]], globos=[[.44, .95, '¡Soplaré!', True, 3.95, .70, .5], [1.86, 1.00, '¡Y soplaré!', True, 3.95, .70, .5], [3.50, 1.30, '¡Y VOLAR TE HARÉ!', True, 3.95, .74, .5]])
G = [
S('Todo cuento necesita un lobo', 'Aparecer', 0, K.T_APA, (.16, .10, 15.5, 0, 1.55, -.9), cam2=(-.10, .05, 12.4, 0, 1.75, -.2), corte=1, luna=(3, -10, .8), tiembla=[[.20, 1.4], [K.G_APA, 1.9], [2.90, .6]]),
S('Lobo Feroz', 'Idle', 0, 4.4, (-.10, .05, 12.4, 0, 1.75, -.2), cam2=(.24, .02, 8.2, -.10, 2.45, .2)),
S('Un caballero de paseo', 'Caminar', 0, 4.08, (-.56, .05, 11.8, .1, 1.85, -.3), cam2=(-.40, .04, 10.8, 0, 1.90, -.2), de=[.4, -4.2, 4], a=[.4 + 4.08*V_CAM*math.sin(math.radians(4)), -4.2 + 4.08*V_CAM, 4], parejo=1, sigue=1, corte=1, luna=(-7, -9, .75)),
S('«Toc, toc, toc…»', 'Toc_toc', .35, 5.55, (.34, .02, 10.2, .05, 1.85, .4), cam2=(.10, .02, 9.0, .05, 1.90, .4), corte=1, luna=(8, -9, .75)),
S('Merienda: la guarda para después', 'Para_despues', .55, 2.20, (-.90, .06, 8.0, -.50, 2.20, .7), cam2=(-1.02, .06, 7.2, -.45, 2.25, .8), corte=1, luna=(9, -9, .75), lado=-1),
S('Merienda: la guarda para después', 'Para_despues', 2.20, 4.70, (-1.44, .09, 4.5, -.12, 2.36, 1.0), cam2=(-1.32, .08, 3.8, -.08, 2.44, 1.1), corte=1, mezcla=0, luna=(9, -9, .75), lado=-1),
S('Merienda: la guarda para después', 'Para_despues', 4.70, 8.15, (-.70, .05, 7.8, -.40, 2.25, .6), cam2=(-.48, .04, 7.0, -.45, 2.35, .6), corte=1, mezcla=0, luna=(9, -9, .75), lado=-1),
S('Se lee su propio cuento', 'Cuento', .60, 6.70, (.48, .03, 7.6, .05, 2.10, .6), cam2=(.24, .04, 6.2, .06, 2.12, .7), corte=1, luna=(-9, -9, .75)),
S('La siesta de la abuelita', 'Siesta', 2.10, 6.75, (-.34, .03, 10.2, -.15, 1.95, .2), cam2=(-.16, .03, 9.6, -.10, 1.95, .2), corte=1, luna=(10, -8, .75), tiembla=[[6.10, .5]]),
S('¡Un leñador!', 'Alerta', 0, K.T_ALE, (-.60, .05, 13.2, .35, 1.75, .8), cam2=(-.44, .04, 12.0, .35, 1.75, .8), corte=1, de=B, lena=Z(4.2), luego=GU, luna=(9, -4), tiembla=[[K.G_ALE, 1.0]]),
S('Hachazo', 'Hachazo', 0, K.T_HAC, (-.72, .04, 12.8, .45, 1.85, .9), de=B, lena=Z(2.95), golpes=[[K.G_HAC, 7.5, .6, .8]], luego=GU, tiembla=[[K.G_HAC, 1.7]]),
S('Barrido', 'Barrido', 0, K.T_BAR, (-.72, .05, 12.8, .45, 1.75, .9), de=B, lena=Z(3.05), golpes=[[K.G_BAR, 1.8, 5.5]], molino=[[K.G_BAR, K.T_BAR + .6, -2]], luego=GU, tiembla=[[K.G_BAR, .8]]),
S('Zarpazo, revés y… portazo', 'Zarpazos', 0, K.T_ZAR + .1, (.80, .04, 12.0, -.30, 1.80, .8), corte=1, de=B2, lena=Z(2.62, B2[2] - 222, 0, B2), golpes=[[K.G_ZAR[0], 2.0, 3.6], [K.G_ZAR[1], 2.0, -3.8], [K.G_ZAR[2], 8.5, 0, .9]], luego=GU, luna=(-9, -4), tiembla=[[K.G_ZAR[0], .4], [K.G_ZAR[1], .4], [K.G_ZAR[2], 1.4]]),
S('«¡Para comerte mejor!»', 'Comerte', 0, 1.20, (-.16, .02, 8.4, -.45, 2.45, .0), cam2=(-.20, .02, 7.4, -.45, 2.55, .1), corte=1, de=B, lena=Z(3.35), luna=(-11, -4)),
S('«¡Para comerte mejor!»', 'Comerte', 1.20, K.T_COM + .05, (-.80, .04, 12.4, .35, 1.75, .8), corte=1, mezcla=0, de=B, lena=Z(3.35), golpes=[[K.G_COM, 10.5, 1.0, 1.1]], luego=GU, luna=(8, -4), tiembla=[[K.G_COM, 2.2]]),
S('Colmillos de hielo', 'Colmillos', 0, K.T_COL - .1, (-.46, .06, 16.0, .80, 2.05, 1.3), cam2=(-.40, .07, 15.6, 1.00, 1.95, 1.7), corte=1, de=B, lena=Z(K.LARGO_H*E_), golpes=[[K.CORRE_H[-1] + .06, 9.5, .6, .9], [K.SACA + .05, 15.0, -.8, 1.25]], hielo=[[K.CORRE_H[-1] + .13, K.SACA + .05]], casas=NADA, luego=GU, luna=(-14, 0), tiembla=[[K.G_COL, 1.7], [K.CORRE_H[3], .7], [K.CORRE_H[-1], 1.1], [K.SACA + .04, 2.0]]),
S('Las piedras de la panza', 'Piedras', .10, K.T_PIE, (-.56, .07, 14.2, .75, 1.75, 1.2), cam2=(-.46, .07, 13.6, .70, 1.75, 1.2), corte=1, de=B, lena=Z(4.35), golpes=[[K.G_PIE[0] + K.V_PIE, 5.5, .8], [K.G_PIE[2] + K.V_PIE, 3.0, -2.5], [K.G_PIE[3] + K.V_PIE, 6.5, .5, .8]], luego=GU, luna=(10, -4), tiembla=[[g + K.V_PIE, .5] for g in K.G_PIE]),
S('Lobo con piel de oveja', 'Oveja', .05, K.T_OVE - .1, (-.62, .06, 13.0, .55, 1.75, .9), cam2=(-.50, .05, 12.2, .55, 1.70, .9), corte=1, de=B, lena=Z(3.75), golpes=[[K.G_OVE, 11.0, .6, 1.2]], luego=GU, luna=(9, -4), tiembla=[[K.G_OVE, 2.2]]),
S('El leñador también pega', 'Barrido', .18, .74, (-.66, .05, 12.0, .35, 1.75, .8), corte=1, de=B, lena=Z(3.05), golpes=[[K.G_BAR, .4, 2.0]], molino=[[K.G_BAR, 1.5, -2.5]], luna=(9, -4), tiembla=[[K.G_BAR, .6]]),
S('El leñador también pega', 'Impacto_fuerte', 0, K.T_FUE, (-.66, .05, 12.0, .35, 1.75, .8), cam2=(-.50, .04, 11.0, -.20, 1.75, -.4), mezcla=.05, de=B, lena=Z(3.05), molino=[[-.12, 1.1, -3]], luego=GU, tiembla=[[.03, 1.6], [.27, .6], [1.68, .4]]),
S('Tres chanchitos muertos de la risa', 'Aturdido', 0, 2.40, (-.34, .03, 9.6, -.75, 2.35, -.5), cam2=(-.18, .02, 8.8, -.75, 2.45, -.5), corte=1, de=B, luna=(9, -4)),
S('Furia', 'Furia', 0, K.T_FUR, (-.12, .02, 11.4, -.55, 2.00, -.3), cam2=(-.04, -.01, 9.4, -.65, 2.30, -.5), corte=1, de=B, luego=GU, luna=(-10, -3), luz=[[0, 1], [.55, .70], [.70, .62], [.80, 1.25], [1.5, 1.0], [2.8, 1.0]], tiembla=[[K.G_FUR, 2.4], [1.3, .9]]),
S('La manada', 'Aullido', .10, K.T_AUL, (-.20, .03, 17.6, .35, 2.35, .7), cam2=(-.36, .05, 16.4, .45, 2.15, 1.0), corte=1, de=[-.7, -1.0, 10], lena=[.65, 4.1, 226], golpes=[[t + .72, 3.6 + i*.5, (-1)**i*2.5, .8] for i, t in enumerate(K.CORRE)], luego=GU, luna=(-24, 0), luz=[[0, 1], [.9, .80], [1.2, 1.05], [4, 1]], tiembla=[[K.G_AUL, .9]] + [[t + .72, .55] for t in K.CORRE]),
S('En cuatro patas', 'Correr', 0, 2.48, (-1.10, .03, 12.0, 0, 1.55, .5), cam2=(-.70, .03, 11.4, 0, 1.55, .6), corte=1, de=[.2, -9.6, 3], a=[.2 + 2.48*V_COR*math.sin(math.radians(3)), -9.6 + 2.48*V_COR, 3], parejo=1, sigue=1, luna=(12, -4)),
S('«¡Soplaré…»', 'Soplare', .10, 1.98, (.10, .07, 13.6, -.95, 2.52, .4), cam2=(.13, .07, 13.0, -.75, 2.48, .4), corte=1, luna=(-13, -2), viento=[[0, 0], [1.1, 0], [1.2, 9], [1.7, 7], [2.2, 0]], tiembla=[[s1[0] + .05, .8]], **SO),
S('«…y soplaré…»', 'Soplare', 1.98, 3.64, (.10, .07, 14.0, -.40, 2.55, .5), cam2=(.13, .07, 13.6, -.05, 2.50, .5), corte=1, mezcla=0, luna=(-13, -2), viento=[[2, 0], [2.8, 0], [2.95, 13], [3.5, 10], [3.9, 0]], tiembla=[[s2[0] + .05, 1.2]], **SO),
S('«…¡y volar te haré!»', 'Soplare', 3.64, 5.30, (.40, .00, 10.6, -2.20, 2.75, -1.0), cam2=(.58, -.04, 9.2, -2.30, 3.00, -1.0), corte=1, mezcla=0, luna=(8, -5), luz=[[4.0, 1], [4.6, .85], [5.3, .60]], viento=[[3.8, 0], [4.4, -3], [5.3, -9]], tiembla=[[4.5, .3], [4.8, .4], [5.1, .5]], **{**SO, 'lena': None, 'globos': [[3.50, 1.30, '¡Y VOLAR TE HARÉ! ', True, 3.72, .66, .3]]}),
S('«…¡y volar te haré!»', 'Soplare', 5.30, 7.70, (.02, .07, 17.0, .80, 2.45, .8), cam2=(.06, .06, 17.8, 1.60, 2.30, 1.0), corte=1, mezcla=0, luna=(-13, -2), luz=[[5.30, .60], [5.44, 1.15], [6.2, 1.0]], viento=[[5.3, 0], [5.4, 18], [6.3, 15], [6.7, 0]], tiembla=[[s3[0] + .04, 1.6], [5.6, 1.2], [5.8, 1.2], [6.0, 1.2], [K.G_SOP, 2.6], [CAE_L, 1.2]], **SO),
S('Merienda ayuda: «fff»', 'Soplare', 7.70, 8.40, (.40, .04, 4.4, -2.77, 2.44, -.05), cam2=(.40, .04, 3.9, -2.75, 2.42, -.05), corte=1, mezcla=0, luna=(10, -5), **SO),
S('Merienda ayuda: «fff»', 'Soplare', 8.40, 8.94, (.10, .06, 14.6, 2.45, 1.95, 1.2), cam2=(.12, .06, 13.8, 2.75, 1.85, 1.3), corte=1, mezcla=0, luna=(-13, -2), **SO),
S('Merienda ayuda: «fff»', 'Soplare', 8.94, 10.64, (.60, .09, 11.6, 3.75, 1.60, 2.4), cam2=(.53, .085, 10.4, 3.95, 1.42, 2.55), corte=1, mezcla=0, luna=(9, -3), tiembla=[[TOCA, .7]], **{**SO, 'luego': 'Idle'}),
S('Victoria, a dos voces', 'Victoria', .25, 4.85, (-.26, .02, 11.0, 0, 2.15, 0), cam2=(-.12, .02, 9.4, -.10, 2.45, .1), corte=1, luna=(-4, -7), casas=NADA),
S('Colorín, colorado…', 'Muerte', 0, K.T_MUE, (-.34, .06, 12.6, .10, 1.75, .3), cam2=(-.52, .22, 9.6, -.10, .85, .2), corte=1, luz=[[0, 1], [3.0, .95], [5.0, .88]], luna=(7, -4), tiembla=[[.03, 1.4], [K.CAE, 1.9], [3.2, .5]]),
S('Colorín, colorado…', 'Derrotado', 0, 4.4, (-.52, .22, 9.6, -.10, .85, .2), cam2=(-.46, .34, 3.9, -.06, 1.14, -.42), mezcla=0, luz=[[0, .88], [4.4, .84]]),
]
PELEA = ('Alerta', 'Hachazo', 'Barrido', 'Zarpazos', 'Comerte', 'Colmillos', 'Piedras', 'Oveja', 'Impacto_fuerte', 'Aturdido', 'Furia', 'Aullido', 'Correr')
for g in G:
    if g['anim'] in PELEA: g['casas'] = NADA                         # en la pelea no se ve ninguna casa, ni al fondo
BUC = {'Idle': 7.0, 'Guardia': 2.2, 'Caminar': 1.36, 'Correr': .62, 'Avanzar': 1.16, 'Aturdido': 2.40, 'Derrotado': 3.6}
cuadros = lambda a, b, v=1: int(math.floor((b - a)*30/v + .5 + 1e-9))
TOTAL = sum(cuadros(g['t0'], g['t1'], g.get('vel', 1)) for g in G)
def base(**k): return dict(lobo=os.environ.get('LOBO', '/tmp/lobo/M/todo.glb'), bosque='/tmp/lobo/M/Bosque.glb', lenador='/tmp/lobo/M/Lenador.glb', casas={n: f'/tmp/lobo/M/Casa_{n}.glb' for n in ('paja', 'palos', 'ladrillos')}, tono=json.loads(os.environ.get('TONO', '{}')), prefijo='g', guion=[{k_: v for k_, v in g.items() if k_ != 'tit'} for g in G], **k)
if __name__ == '__main__':
    os.makedirs('/tmp/lobo/ev', exist_ok=True); P = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    for i in range(P): json.dump(base(salida='/tmp/lobo/ev', desde=TOTAL*i//P, hasta=TOTAL*(i + 1)//P), open('/tmp/lobo/g%d.json' % i, 'w'))
    print(TOTAL, TOTAL/30)
