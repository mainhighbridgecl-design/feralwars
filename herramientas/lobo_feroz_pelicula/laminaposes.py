"""laminaposes.py [fotos [procesos]] [algunas i,j,k] [chicas] : la lámina de las 32 animaciones"""
import sys; sys.path.insert(0, '/tmp/lobo')
import guion as Q, cuadro, math
import lobo_feroz_pelea as K
from guion import B, B2, SB, CA, Z, GG, R1, R2, s3
D = lambda g, d, y=1.7, x=.40, z=.9, a=.05: (g, a, d, x, y, z)
def pe(t, cam, d=None, golpes=None, lado=0.0, b=B, gi=None, **k): return (t, cam, dict(dict(de=b, t0=0.0, **({'lena': Z(d, gi, lado, b)} if d else {}), **({'golpes': golpes} if golpes else {})), **k))
def so(t, cam, **c): return (t, cam, dict(de=SB, t0=0.0, casas=dict(dict(paja=None, palos=None, ladrillos=None), **c), viento=[[0, 0], [1.1, 0], [1.2, 9], [1.7, 0], [2.8, 0], [2.95, 13], [3.5, 0], [5.1, 0], [5.2, 18], [6.1, 0]]))
SC = dict(casas=dict(paja=None, palos=None, ladrillos=None))
# nombre, qué hace, (segundo, cámara, extras)
T = [('TRANQUILO', [('Idle', 'Muy caballero, masticando una ramita', (2.4, (.22, .03, 7.4, -.10, 1.95, .1), {})), ('Caminar', 'El hacha, de bastón de paseo', (.36, (-.62, .04, 8.0, 0, 1.85, -.1), {})), ('Toc_toc', '«Toc, toc, toc…» en su propia puerta', (.98, (.30, .03, 6.6, .08, 2.05, .4), {})), ('Toc_toc', '…y se hace pasar por la abuelita', (3.02, (.16, .02, 5.8, .05, 2.20, .4), {})), ('Harina', 'Se enharina la pata para engañar', (1.55, (.42, .05, 6.2, .10, 1.95, .5), {})),
   ('Harina', '…pero le da alergia', (3.80, (-.34, .03, 7.4, .10, 1.90, .7), {})), ('Para_despues', 'Merienda: ¿se la come ahora?', (2.60, (-1.36, .09, 5.9, -.05, 2.30, .75), dict(lado=-1))), ('Para_despues', 'Mejor la guarda para después', (3.92, (-1.34, .08, 5.4, .0, 2.40, .85), dict(lado=-1))), ('Cuento', 'Se lee su propio cuento…', (2.05, (.36, .03, 6.0, .06, 2.12, .6), {})), ('Cuento', '…y el final no le gusta: se lo come', (5.24, (.30, .03, 6.2, .00, 2.12, .6), {})),
   ('Siesta', 'La siesta, con el gorro de la abuela', (4.45, (-.20, .03, 8.4, .05, 2.25, .2), {})), ('Rascarse', 'Con el hacha, y la pata le zapatea sola', (1.98, (1.78, .10, 8.8, .10, 2.0, .0), {})), ('Olfatear', 'Aquí huele a chanchito', (2.60, (-.95, .04, 7.8, .05, 1.35, .6), {})), ('Palillo', 'El hacha también es palillo', (1.32, (-.30, .03, 5.8, -.12, 2.22, .4), {})), ('Victoria', 'Aúlla, y Merienda lo acompaña', (1.62, (-.16, .02, 7.6, -.05, 2.15, 0), SC))]),
 ('EN COMBATE', [('Alerta', '¡Un intruso! Gira el hacha y ruge', pe(1.36, (-.44, .02, 8.8, -.30, 1.85, .0))), ('Guardia', 'Agachado, listo para saltar', pe(.5, (-.50, .03, 8.4, -.32, 1.75, -.15))), ('Avanzar', 'Acecha a pasos largos', pe(.40, (-.80, .04, 8.8, -.40, 1.65, -.1))), ('Correr', 'Con apuro, en cuatro patas', (.27, (-1.02, .03, 8.4, .1, 1.50, .5), {})), ('Descansar', 'Pasó el peligro: se arregla el moño', (1.40, (.14, .03, 6.8, -.05, 2.05, .1), {}))]),
 ('SUS ATAQUES', [('Hachazo', 'De arriba abajo, hasta clavarla', pe(.70, D(-.74, 9.4, 1.6), 2.95, [[K.G_HAC, 7.5, .6, .8]])), ('Barrido', 'Media vuelta con toda el hacha', pe(.66, D(-.66, 9.6, 1.6), 3.05, [[K.G_BAR, 1.8, 5.5]])), ('Zarpazos', 'Zarpazo, revés… ¡y portazo!', pe(.40, (.62, .04, 9.6, -.05, 1.75, .8), 2.62, [[K.G_ZAR[0], 2, 3.6], [K.G_ZAR[1], 2, -3.8], [K.G_ZAR[2], 8.5, 0, .9]], b=B2, gi=B2[2] - 222)), ('Comerte', '«¡Para verte mejor!»', pe(1.02, (-.18, .02, 6.0, -.45, 2.55, .1))), ('Comerte', '«…¡y para COMERTE mejor!»', pe(1.76, D(-.82, 10.2, 1.85, .10, .6), 3.35)),
   ('Arbol', 'Corta un pino de dos hachazos…', pe(.84, (-.44, .05, 13.6, .50, 2.45, 1.0), 4.9, None, .85)), ('Arbol', '«¡Árbol vaaa!»', pe(1.98, (-.40, .07, 14.6, .85, 2.10, 1.5), 4.9, None, .85)), ('Piedras', 'Escupe las piedras que le cosieron', pe(1.62, D(-.52, 11.4, 1.7, .45, .9), 4.35, [[K.G_PIE[0] + K.V_PIE, 5.5, .8]])), ('Oveja', 'Lobo con piel de oveja: «beee»', pe(1.02, (-.40, .04, 9.0, .30, 1.60, .8), 3.75)), ('Oveja', '…y salta encima', pe(2.36, D(-.62, 10.6, 2.10, .30, .7), 3.75)),
   ('Aullido', 'Llama a la manada de nieve', pe(1.98, (-.22, .04, 13.2, .10, 2.35, .6), None, None, de=[-.7, -1.0, 10], lena=[.65, 4.1, 226], luz=[[0, 1], [.9, .8], [1.2, 1.05]])), ('Furia', 'A media vida se saca la caperuza', pe(1.10, (-.12, -.01, 8.0, -.60, 2.20, -.4))), ('Soplare', '«¡Soplaré…»: la de paja', so(1.58, (.14, .08, 16.4, .35, 2.35, .6), paja=CA('Vuela', Q.V1))), ('Soplare', '«…y soplaré…»: la de palos', so(3.26, (.14, .08, 16.4, .35, 2.35, .6), palos=CA('Vuela', Q.V2))), ('Soplare', '«…¡y TU CASA DERRIBARÉ!»', so(5.70, (.06, .06, 19.4, 1.05, 2.60, .8), ladrillos=CA('Tiembla', s3[0] + .45, d=8.6)))]),
 ('REACCIONES', [('Impacto', 'Le pegan', pe(.10, D(-.60, 9.0, 1.75, -.05, .3), 3.05, None, molino=[[-.25, .9, -2]])), ('Impacto_fuerte', 'Un golpe de los buenos', pe(.22, D(-.56, 9.6, 1.75, -.10, .0), 3.05, None, molino=[[-.12, 1.1, -3]])), ('Aturdido', 'Ve chanchitos muertos de la risa', pe(1.0, (-.26, .03, 7.8, -.75, 2.42, -.5))), ('Aparecer', 'Cae un libro gigante, se abre…', (1.62, (.10, .10, 9.8, 0, 1.35, 0), {})), ('Aparecer', '…y sale del cuento', (2.16, (.06, .06, 11.6, 0, 2.05, 0), {})),
   ('Soplare', 'Merienda ayuda: «fff»…', so(6.90, (.34, .04, 4.7, -2.50, 2.44, -.05))), ('Soplare', '…y la de ladrillos se cae sola', (9.10, (.06, .08, 17.0, 1.10, 2.00, 1.0), dict(de=SB, t0=5.0, casas=dict(paja=None, palos=None, ladrillos=CA('Cae', 7.35, d=8.6)), luego='Idle'))), ('Muerte', 'Se le descose la panza', (1.42, (-.30, .05, 8.6, 0, 1.70, .2), {})), ('Muerte', 'Cae como un pino', (3.10, (-.62, .10, 9.6, .0, 1.35, .0), {})), ('Derrotado', 'Y ella lo tapa, lo besa y se duerme', (3.4, (-.44, .34, 4.9, -.06, 1.08, -.38), {}))])]
A = [q for _, L in T for q in L]
def lamina():
    from PIL import Image, ImageDraw
    v = sys.argv; sys.argv = ['x', 'nada']; import lamina as LA; sys.argv = v
    W, M, S, CO = 2400, 44, 18, 5; cw = (W - 2*M - (CO - 1)*S)//CO; ch = int(cw*.90); pie = 88; alto = ch + pie + 12; H = 250 + sum(78 + ((len(L) + CO - 1)//CO)*alto for _, L in T) + 60
    o = Image.new('RGB', (W, H), LA.FO); LA.titulo(o, (W//2, 92), 'LOBO FEROZ', LA.F(LA.C9, 112), g=6, sombra=10); d = ImageDraw.Draw(o); d.text((W//2, 186), '32 animaciones · cada una con sus efectos y su sonido', font=LA.mo(34, 600), fill=LA.TX, anchor='mm'); y = 236; i = 0
    for tit, L in T:
        d = ImageDraw.Draw(o); d.text((M + 4, y + 34), tit, font=LA.F(LA.C9, 44), fill=LA.OR, anchor='lm'); x1 = M + 4 + d.textlength(tit, font=LA.F(LA.C9, 44)) + 24; d.line((x1, y + 36, W - M, y + 36), fill=(58, 74, 128), width=3); y += 78
        for j, (n, t, _) in enumerate(L):
            x = M + (j % CO)*(cw + S); yy = y + (j//CO)*alto; LA.caja(o, Image.open('/tmp/lobo/po/%02d.jpg' % i), x, yy, cw, ch, None, r=16); d = ImageDraw.Draw(o); d.text((x + 8, yy + ch + 6), NOM.get(n, n.replace('_', ' ')), font=LA.mo(30, 800), fill=LA.OR); f = LA.mo(22, 600)
            while d.textlength(t, font=f) > cw - 14: f = LA.mo(f.size - 1, 600)
            d.text((x + 8, yy + ch + 45), t, font=f, fill=LA.TX); i += 1
        y += ((len(L) + CO - 1)//CO)*alto
    o = o.crop((0, 0, W, y + 24)); o.save('/tmp/lobo/Lobo_Feroz_4_Animaciones.jpg', quality=88); print(o.size)
NOM = {'Toc_toc': 'Toc, toc, toc', 'Para_despues': 'Para después', 'Arbol': 'Árbol', 'Soplare': 'Soplaré', 'Impacto_fuerte': 'Impacto fuerte'}
if __name__ == '__main__':
    pr = int(sys.argv[sys.argv.index('fotos') + 1]) if 'fotos' in sys.argv and len(sys.argv) > sys.argv.index('fotos') + 1 and sys.argv[sys.argv.index('fotos') + 1].isdigit() else 1; res = '456x410' if 'chicas' in sys.argv else '912x820'
    if 'algunas' in sys.argv:
        import shutil, os; I = [int(x) for x in sys.argv[sys.argv.index('algunas') + 1].split(',')]; cuadro.fotos([(A[i][0],) + A[i][2] for i in I], D='/tmp/lobo/po2', res=res, procesos=pr); os.makedirs('/tmp/lobo/po', exist_ok=True); [shutil.copy('/tmp/lobo/po2/%02d.jpg' % k, '/tmp/lobo/po/%02d.jpg' % i) for k, i in enumerate(I)]
    if 'fotos' in sys.argv: cuadro.fotos([(a, t, c, e) for a, _, (t, c, e) in A], D='/tmp/lobo/po', res=res, procesos=pr)
    if 'chicas' in sys.argv: cuadro.plancha(len(A), '/tmp/lobo/po.jpg', 8, 304, 273, ['%d %s %.1f' % (i, q[0], q[2][0]) for i, q in enumerate(A)], D='/tmp/lobo/po')
    else: lamina()
    print(len(A), [len(L) for _, L in T], len({q[0] for q in A}))
