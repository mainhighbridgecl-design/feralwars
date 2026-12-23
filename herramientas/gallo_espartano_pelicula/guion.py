import json, os, sys, math
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas']
import gallo_espartano_pelea as K
E_ = 1.285
def S(tit, anim, t0, t1, cam, **k): return dict(tit=tit, anim=anim, t0=t0, t1=t1, cam=list(cam), **{a: (list(b) if isinstance(b, tuple) else b) for a, b in k.items()})
I, GU = 'Idle', 'Guardia'
GG = 24                                                      # en el duelo mira un poco hacia la cámara
def en(d, lado=0.0, g=GG): a = math.radians(g); return [round(d*math.sin(a) + lado*math.cos(a), 3), round(d*math.cos(a) - lado*math.sin(a), 3)]      # a d metros delante de él
B = [-.55, -.45, GG]                                         # dónde pelea
def Z(d, giro=None, lado=0.0): x, z = en(d, lado); return [B[0] + x, B[1] + z, (GG + 228) if giro is None else giro]
V_CAM, V_COR = .93, 3.40
G = [
S('Vuelve como vino al mundo', 'Aparecer', 0, K.T_APA, (-.10, .03, 10.6, 0, 1.75, 0), cam2=(.18, .05, 8.4, 0, 1.75, 0), corte=1, forma=['velan', 'Firme'], tiembla=[[.42, .35], [.78, .5], [1.10, .7], [K.G_APA, 1.7], [1.84, .9]]),
S('Un general de gallinero', 'Idle', 0, 4.2, (.18, .05, 8.4, 0, 1.75, 0), cam2=(-.42, -.02, 5.3, 0, 2.35, 0)),
S('Pasa revista', 'Revista', .2, 6.35, (-.62, .10, 9.4, .10, 1.45, 1.1), cam2=(-.86, .07, 8.6, .15, 1.40, 1.3), corte=1, forma=['fila', 'Firme'], tiembla=[[4.05, .7]]),
S('Marcha', 'Caminar', 0, 3.72, (-.95, .06, 8.6, 0, 1.55, -.6), cam2=(-.62, .04, 8.0, 0, 1.6, -.4), de=[0, -3.0, 0], a=[0, -3.0 + 3.72*V_CAM, 0], parejo=1, sigue=1, corte=1, forma=['columna', 'Marcha']),
S('Nadie lo está mirando...', 'Maiz', 1.05, 4.95, (.62, .05, 6.6, 0, 1.45, .35), cam2=(.42, .05, 5.7, 0, 1.50, .35), corte=1, forma=['calma', 'Descanso']),
S('Duerme parado en una pata', 'Siesta', 1.75, 6.4, (-.18, .05, 6.4, -.10, 1.75, 0), cam2=(.04, .05, 6.0, 0, 1.75, 0), corte=1, forma=['duermen', 'Dormido']),
S('El dibujo que le hicieron', 'Dibujo', 1.70, 4.75, (-1.00, .22, 4.2, .20, 2.10, .50), cam2=(-1.17, .58, 1.72, .62, 1.97, .84), corte=1, forma=['espian', 'Descanso'], fov=36, luz=[[1.7, .92], [4.7, .82]]),
S('El dibujo que le hicieron', 'Dibujo', 4.75, 6.6, (.05, .06, 6.2, 0, 1.75, 0), corte=1, forma=['espian', 'Descanso'], tropa_t=4.75),
S('¡Un zorro!', 'Alerta', 0, K.T_ALE, (-.62, .05, 9.2, .35, 1.65, .75), cam2=(-.46, .05, 8.8, .35, 1.65, .75), corte=1, de=B, zorro=Z(3.6), forma=['calma', 'Descanso'], luego=GU, tiembla=[[K.G_ALE[0], .6], [K.G_ALE[1], .5]]),
S('Estocada', 'Estocada', 0, K.T_EST, (-.72, .05, 8.8, .35, 1.55, .85), de=B, zorro=Z(3.35), golpes=[[K.G_EST, 4.4, .5]], luego=GU, tiembla=[[K.G_EST, .45]]),
S('Barrido', 'Barrido', 0, K.T_BAR, (-.72, .05, 8.8, .35, 1.55, .85), de=B, zorro=Z(3.2), golpes=[[K.G_BAR, 1.5, 5.0]], molino=[[K.G_BAR, K.T_BAR + .3, -1]], luego=GU, tiembla=[[K.G_BAR, .6]]),
S('Escudazo', 'Escudazo', 0, K.T_ESC, (-.50, .05, 8.6, .35, 1.55, .85), de=B, zorro=Z(2.45), golpes=[[K.G_ESC, 6.4, -.6]], luego=GU, tiembla=[[K.G_ESC, .9]]),
S('Doble estocada', 'Doble', 0, K.T_DOB, (-.85, .04, 8.8, .35, 1.50, .95), de=B, zorro=Z(3.45), golpes=[[K.G_DOB[0], 3.8, .5], [K.G_DOB[1], 6.0, -.4]], luego=GU, tiembla=[[K.G_DOB[0], .35], [K.G_DOB[1], .8]]),
S('«¡Este es... MI CORRAL!»', 'Patada', 0, .96, (-.30, .02, 6.4, -.25, 2.20, .1), cam2=(-.34, .02, 5.6, -.25, 2.25, .1), de=B, zorro=Z(2.35), corte=1, forma=['pelea', 'Guardia'], tiembla=[[.26, .3]]),
S('«¡Este es... MI CORRAL!»', 'Patada', .96, K.T_PAT, (-1.02, .02, 9.0, .30, 1.45, .95), corte=1, mezcla=0, de=B, zorro=Z(2.35), golpes=[[K.G_PAT, 10.5, .2, 1.38]], luego=GU, tiembla=[[K.G_PAT, 2.2], [1.49, .8]], tropa_t=.96),
S('Espolonazo', 'Espolonazo', 0, K.T_ESP, (-.80, -.03, 9.8, .15, 1.95, .6), cam2=(-.62, -.04, 9.2, .15, 2.25, .6), corte=1, de=B, zorro=Z(2.85), forma=['pelea', 'Guardia'], golpes=[[K.G_ESP[0], 3.6, 1.5], [K.G_ESP[1], 3.6, -1.5], [K.G_ESP[2], 6.6, .3, .9]], luego=GU, tiembla=[[.52, .5], [K.G_ESP[2], .8], [1.90, 1.3]]),
S('Escudo volador (con pasajero)', 'Escudo_volador', 0, K.T_VOL, (-.66, .09, 10.2, .62, 1.58, 1.5), cam2=(-.50, .09, 9.8, .66, 1.58, 1.5), de=B, zorro=Z(4.3), golpes=[[K.G_VOL[0], 5.2, 2.5], [K.G_VOL[1], -3.6, -2.5]], luego=GU, tiembla=[[.62, .4], [K.G_VOL[0], .5], [K.G_VOL[1], .5], [1.85, .7]]),
S('Jabalina, espada y ayudantes', 'Jabalina', 0, K.T_JAB, (-.92, .07, 10.2, .55, 1.62, 1.35), cam2=(-.72, .06, 9.2, .45, 1.62, 1.2), de=B, zorro=Z(3.05), golpes=[[K.G_JAB[0], 5.4, .8], [K.G_JAB[1], 4.6, -3.0]], luego=GU, tiembla=[[K.G_JAB[0], .6], [K.G_JAB[1], .6]]),
S('La falange', 'Falange', 0, K.T_FAL, (-.62, .06, 9.4, .1, 1.75, .6), cam2=(-.40, .08, 12.6, .1, 1.75, .5), corte=1, de=[0, -.6, 14], zorro=[.85, 2.62, 242], forma=['pelea', 'Guardia'], golpes=[[g, 4.4 + i, .5] for i, g in enumerate(K.G_FAL)], luego=GU, tiembla=[[g, .8 + .2*i] for i, g in enumerate(K.G_FAL)]),
S('«¡Fuego!»: llueven lápices, clavos y fósforos', 'Lluvia', 0, K.T_LLU + .3, (-.52, .11, 10.4, .75, 1.72, 1.6), cam2=(-.40, .10, 9.9, .80, 1.62, 1.7), corte=1, de=B, zorro=Z(3.6), forma=['pelea', 'Guardia'], golpes=[[K.G_LLU[0], 1.8, 1.2], [K.G_LLU[3], 2.2, -1.2], [K.G_LLU[6], 2.6, 1.0]], luego=GU, tiembla=[[g, .30] for g in K.G_LLU]),
S('La tortuga', 'Testudo', 0, K.T_TES + .55, (-.40, .10, 8.8, .15, 1.38, .5), cam2=(-.26, .12, 10.4, .20, 1.42, .6), corte=1, de=B, zorro=Z(3.1), forma=['pelea', 'Guardia'], golpes=[[K.G_TES, 9.0, 1.0, 1.2]], luego=GU, tiembla=[[1.05, .2], [1.42, .2], [1.66, .2], [2.02, .2], [K.G_TES, 2.3]]),
S('El muñeco también pega', 'Barrido', .10, .78, (-.66, .05, 8.6, .30, 1.60, .80), corte=1, de=B, zorro=Z(3.0), forma=['pelea', 'Guardia'], golpes=[[K.G_BAR, .4, 2.0]], molino=[[K.G_BAR, 1.5, -2.5]], tiembla=[[K.G_BAR, .5]]),
S('El muñeco también pega', 'Impacto_fuerte', 0, K.T_FUE, (-.66, .05, 8.6, .30, 1.60, .80), cam2=(-.42, .06, 7.6, -.35, 1.35, -.6), mezcla=.05, de=B, zorro=Z(3.0), molino=[[-.12, 1.1, -3]], luego=GU, tiembla=[[.03, 1.5], [.50, 1.4], [1.80, .3]]),
S('Ve pollitos', 'Aturdido', 0, 2.40, (-.52, .05, 6.4, -.55, 1.95, -.35), cam2=(-.62, .05, 5.9, -.55, 1.95, -.35), de=B, zorro=Z(3.0)),
S('Furia', 'Furia', 0, K.T_FUR, (-.52, .03, 8.2, -.35, 1.90, .1), cam2=(-.34, -.02, 7.2, -.45, 2.15, -.1), corte=1, de=B, zorro=Z(3.3), forma=['pelea', 'Guardia'], luego=GU, luz=[[0, 1], [.9, .72], [1.30, .60], [1.40, 1.20], [2.2, .95], [2.7, .9]], tiembla=[[g, .5] for g in K.G_FUR[:3]] + [[K.G_FUR[3], 2.0]]),
S('A la carga', 'Correr', 0, 2.16, (-1.05, .04, 8.4, 0, 1.55, .3), cam2=(-.78, .03, 8.0, 0, 1.6, .4), corte=1, de=[0, -6.2, 0], a=[0, -6.2 + 2.16*V_COR, 0], parejo=1, sigue=1, forma=['columna', 'Carrera']),
S('EL CANTO DEL ALBA: la cresta se enciende punta por punta', 'Canto', 0, 3.62, (-.30, .03, 6.6, -.10, 2.20, .0), cam2=(-.10, -.03, 5.2, 0, 2.75, 0), corte=1, de=[0, -.4, 6], forma=['pelea', 'Firme'], luz=[[0, 1], [.8, .92], [3.2, .34], [3.62, .28]], tiembla=[[t, .22] for t in K.PRENDE]),
S('EL CANTO DEL ALBA', 'Canto', 3.62, K.T_CAN + .3, (-.16, -.03, 11.6, 0, 2.35, .2), cam2=(-.26, .02, 12.6, .10, 2.10, .5), corte=1, mezcla=0, de=[0, -.4, 6], zorro=[1.62, 2.70, 246], tropa_t=3.62, luz=[[3.62, .28], [3.78, .28], [3.92, 1.35], [4.3, 1.12], [5.3, 1.05], [6.0, 1.0]], golpes=[[3.86, 3.0, 0], [4.92, 5.5, 1.5, .9]], quema=4.88, luego=GU, tiembla=[[K.G_CAN, 2.4], [4.1, .8], [4.4, .8], [4.7, 1.2], [5.0, .8]]),
S('Victoria', 'Victoria', .35, 4.6, (.24, .03, 9.0, .25, 1.85, .4), cam2=(-.14, .03, 8.4, .25, 1.95, .4), corte=1, zorro=[2.75, -1.35, 205], forma=['curiosos', 'Festejo'], tiembla=[[.66, .3], [1.08, .3], [1.50, .3], [2.56, .9]]),
S('Con el escudo... o sobre el escudo', 'Muerte', 0, K.T_MUE, (.06, .08, 9.2, .15, 1.55, .1), cam2=(.56, .20, 7.4, .32, .85, -.25), corte=1, forma=['pelea', 'Guardia'], luz=[[0, 1], [3.0, .94], [4.6, .82]], tiembla=[[.03, 1.4], [1.35, .5], [1.80, .4], [3.45, 1.4], [5.07, .2]]),
S('Con el escudo... o sobre el escudo', 'Derrotado', 0, 1.9, (.56, .20, 7.4, .32, .85, -.25), cam2=(.50, .15, 7.6, .32, .95, -.25), mezcla=0, tropa='Derrotado', alto=[[0, 0], [1.20, 0], [1.80, .64]], luz=[[0, .82], [2, .84]]),
S('Con el escudo... o sobre el escudo', 'Derrotado', 1.9, 7.9, (.50, .15, 7.6, .32, .95, -.25), cam2=(.02, .035, 9.4, .05, 1.75, -2.2), mezcla=0, tropa='Derrotado', de=[0, 0, 0], a=[-.55, -7.6, -22], alto=[[1.9, .64], [8, .64]], mece=1, luz=[[1.9, .84], [7.6, 1.0]]),
]
BUC = {'Idle': 7.0, 'Guardia': 2.0, 'Caminar': 1.24, 'Correr': .72, 'Avanzar': 1.10, 'Aturdido': 2.40, 'Derrotado': 3.6}
cuadros = lambda a, b, v=1: int(math.floor((b - a)*30/v + .5 + 1e-9))
TOTAL = sum(cuadros(g['t0'], g['t1'], g.get('vel', 1)) for g in G)
def base(**k): return dict(gallo=os.environ.get('GALLO', '/tmp/gallo/M/todo.glb'), granja='/tmp/gallo/M/Granja.glb', zorro='/tmp/gallo/M/Zorro.glb', pollitos='/tmp/gallo/M', prefijo='g', guion=[{k_: v for k_, v in g.items() if k_ != 'tit'} for g in G], **k)
if __name__ == '__main__':
    os.makedirs('/tmp/ev', exist_ok=True); P = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    for i in range(P): json.dump(base(salida='/tmp/ev', desde=TOTAL*i//P, hasta=TOTAL*(i + 1)//P), open('/tmp/gallo/g%d.json' % i, 'w'))
    print(TOTAL, TOTAL/30)
