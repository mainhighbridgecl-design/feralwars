"""Láminas del Dragón Esmeralda: fotos quietas en su cumbre y las hojas que se muestran.
python3 esmeralda_lamina.py foto carpeta escala muestras [nombres...]   |   python3 esmeralda_lamina.py hojas carpeta salida"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) > 1 and sys.argv[1] == 'foto':
    from esmeralda_guion import *
    FOTOS = {}
    def foto(n, W, H, t, **k):
        def d(f): toma(n, max(t + .3, 1), **k)(f); ORDEN.remove(n); FOTOS[n] = (W, H, t); return f
        return d
    LIMPIO = lambda S: setattr(S, 'letras', lambda o, t: o)
    # ------------------------------------------------------------------ retrato grande
    CAL = lambda t: ((-8, 7, 10), (0, 4, 2), (1, .88, .74), 700, 3)
    @foto('retrato', 2380, 1340, 1.62)
    def _(S):
        LIMPIO(S); S.drag = clipf('Rugido'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1)], [(0, 1.5, 9.7), (2, 1.5, 9.7)], lambda t: 196); S.camk((0, (6.3, .95, 13.3), (-.35, 4.25, .3), 49)); S.brillo = lambda t: dict(cora=1.9, garg=1.0, gf=.30, heridas=2.0, ojo=1.3)
        S.clave = lambda t: ((-3, 7, 15), (0, 4, 2), (1, .88, .72), 900, 3); S.contra = lambda t: ((-9, 8, -9), (0, 5, 0), (1, .58, .30), 1500); S.motas = 150
        S.fx = lambda t, F, pu: (F.post.polvareda(t - 1.0, V(0, 0, 2.5), 26, 5.0, 81, TIERRA, 2.2, .7, .24, 1.3, .5), aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), 6, 3, .08))
    # ------------------------------------------------------------------ vueltas
    def vuelta(n, cam, drag, t=1.0, W=788, H=600, cl=None, co=None, **k):
        @foto(n, W, H, t, **k)
        def _(S): LIMPIO(S); S.drag = drag; S.camk((0, *cam)); S.brillo = lambda t: dict(cora=1.3, heridas=1.4, ojo=1.1); (setattr(S, 'clave', lambda t: cl) if cl else None); (setattr(S, 'contra', lambda t: co) if co else None)
    G_ = lambda t: C.guardia(t)
    vuelta('frente', ((0, 1.9, 16.2), (0, 3.15, 0), 34), G_)
    vuelta('perfil', ((12.6, 2.2, .4), (0, 2.75, -.7), 55), G_, cl=((14, 8, 10), (0, 3, 0), (1, .9, .78), 1100, 4), co=((-6, 7, -9), (0, 4, 0), (1, .6, .34), 700))
    vuelta('atras', ((6.4, 5.6, -9.4), (-.3, 3.4, .4), 58), lambda t: C.abre(1.9 + t*.3), cl=((12, 10, -12), (0, 4, 0), (1, .86, .70), 1300, 5), co=((-10, 7, 8), (0, 4, 0), (1, .6, .34), 900))
    # ------------------------------------------------------------------ de cerca
    def cerca(n, punto, hueso, d, dist, fov, drag, t=1.0, sub=(0, 0, 0), W=588, H=500, luz=160, col=(1, .86, .68), dl=(0, 0, 0), br=None, foco=5.6, ld=None, **k):
        @foto(n, W, H, t, **k)
        def _(S):
            LIMPIO(S); S.drag = drag; S.brillo = lambda t: br or dict(cora=1.3, heridas=1.8, ojo=1.6)
            def cam(t): q = S.en(punto, t) + S.dire(hueso, t, sub); v = uni(S.dire(hueso, t, d)); return q + v*dist, q, fov, 0
            S.cam = cam; S.foco = lambda t, pu: S.en(punto, t); S.f = foco; S.clave = lambda t: (S.en(punto, t) + S.dire(hueso, t, ld or tuple(np.asarray(d, float)*3 + V(1.2, 2.4, 1.0))), S.en(punto, t), col, luz, 2.0)
    cerca('ojo_oro', 'ojoD', 'cabeza', (1, .24, .62), 2.5, 33, lambda t: {**C.guardia(t), 'parp': (.10, .05)}, sub=(0, -.08, .12))
    cerca('ojo_verde', 'ojoI', 'cabeza', (-1, .24, .62), 2.5, 33, G_, sub=(0, -.08, .12), col=(.85, 1, .90))
    cerca('corazon', 'corazon', 'pecho', (.22, -.02, 1), 3.3, 36, G_, luz=170, br=dict(cora=1.0, heridas=1.6))
    @foto('vitral', 588, 500, 1.0)
    def _(S):
        LIMPIO(S); S.drag = lambda t: C.abre(2.2 + .2*t); S.contra = lambda t: ((-7, 9, -8), (-4, 5, 0), (1, .78, .52), 2600); S.clave = lambda t: ((-3, 4, 12), (-4, 5, 0), (1, .9, .8), 200)
        S.cam = lambda t: (lambda q: (q + V(1.9, -2.0, 5.2), q + V(1.15, -1.0, 0), 42, 0))(S.en('munecaI', t))
    @foto('lanza', 588, 500, 1.0)
    def _(S):
        LIMPIO(S); S.drag = G_; S.cam = lambda t: (lambda q: (q + V(2.9, 1.3, .9), q + V(0, .15, .35), 40, 0))(S.en('cola', t)); S.foco = lambda t, pu: pu('cola'); S.f = 5.6; S.clave = lambda t: (S.en('cola', t) + V(4, 4, -2), S.en('cola', t), (1, .88, .72), 190, 2)
    # ------------------------------------------------------------------ su mundo
    @foto('huevo', 588, 500, 1.0)
    def _(S):
        LIMPIO(S); S.drag = lambda t: anclado(C.guardia(t), 6, 6, 40); S.camk((0, (-3.2, 2.3, -7.4), (0, 1.55, -11.6), 36)); S.huevo = lambda t: 1.5; S.clave = lambda t: ((-4, 5, -6), (0, 1.5, -11.6), (1, .84, .62), 190, 2); S.contra = lambda t: ((5, 4, -15), (0, 1.6, -11), (1, .56, .32), 300); S.f = 5.6; S.foco = lambda t, pu: ea.HUEVO
    @foto('espada', 588, 500, 3.0)
    def _(S): TOMAS['b3_pena'][1](S); LIMPIO(S); cam0 = S.cam; S.cam = lambda t: (lambda c: (c[0] + (c[0] - c[1])*.10, c[1] + V(.0, -.15, 0) + (lambda v: v*1.1)(uni(np.cross(c[1] - c[0], V(0, 1, 0))))*-1, 50, 0))(cam0(t))
    @foto('cicatrices', 588, 500, 2.2)
    def _(S):
        LIMPIO(S); S.drag = lambda t: C.orgullo(.9 + t*.9); S.brillo = lambda t: dict(cora=1.1, heridas=2.4, ojo=1.5); S.cam = lambda t: (lambda q: (q + V(-4.4, .9, 4.6), q + V(-.25, -.75, -.4), 40, 0))(S.en('ojoI', t)); S.clave = lambda t: ((-6, 8, 9), (0, 5, 2), (1, .92, .84), 480, 3); S.contra = lambda t: ((-6, 6, -6), (0, 5, 1), (1, .55, .30), 700)
    @foto('tormenta', 588, 500, 2.75)
    def _(S): TOMAS['f2_furia'][1](S); LIMPIO(S); S.camk((0, (-3.4, 1.5, 13.4), (.1, 4.3, 1.0), 50))
    # ------------------------------------------------------------------ lo que siente
    for n, de, t in (('e_ternura', 'b1_ternura', 1.9), ('e_orgullo', 'b2_orgullo', 3.0), ('e_pena', 'b3_pena', 3.2), ('e_desconfia', 'b4_desconfia', 2.2), ('e_desprecio', 'b5_desprecio', 1.9), ('e_descanso', 'a1_dormido', 1.0), ('e_furia', 'f2_furia', 1.75)):
        def _(S, de=de, n=n):
            TOMAS[de][1](S); LIMPIO(S); S.gato = None; S.sub = []; fx0 = S.fx
            v, dist, fov, sub = {'e_ternura': ((-1, .15, .55), 4.6, 36, (0, -.35, .45)), 'e_orgullo': ((-.75, .02, 1), 5.0, 36, (0, -.45, .1)), 'e_pena': ((-1, .30, .35), 5.0, 38, (0, -.15, .35)), 'e_desconfia': ((.9, .06, .8), 4.6, 36, (0, -.25, .3)), 'e_desprecio': ((.85, .10, .95), 4.8, 36, (0, -.35, .1)), 'e_descanso': ((1, .30, .55), 4.8, 38, (0, -.05, .35)), 'e_furia': ((.55, -.02, 1), 5.0, 38, (0, -.5, .1))}[n]
            def cam(t): q = S.en('frente', t) + S.dire('cabeza', t, sub); return q + uni(S.dire('cabeza', t, v))*dist, q, fov, 0
            S.cam = cam; S.foco = None; S.clave = lambda t: (S.en('frente', t) + S.dire('cabeza', t, tuple(np.asarray(v)*3.5 + V(.8, 3.0, .5))), S.en('frente', t), (1, .88, .72), 260, 2.4)
        foto(n, 334, 400, t, **({'ira': 0}))(_)
    # ------------------------------------------------------------------ los ataques, limpios (aviso y golpe)
    ATQ = {'01_zarpazo': (.95, 1.30), '02_dentellada': (.95, 1.23), '03_coletazo': (.95, 1.79), '04_derrumbe': (1.18, 1.58), '05_aletazo': (1.05, 1.52), '06_embestida': (.95, 1.75), '07_picada': (2.917, 3.02), '08_bajo_la_garra': (1.02, 1.55),
           '09_aliento': (1.18, 2.35), '10_raices': (.98, 1.72), '11_lluvia': (1.42, 2.45), '12_prisma': (1.40, 2.20), '13_muralla': (1.15, 1.72), '14_estrella': (1.12, 2.40), '15_reflejo': (1.50, 1.84), '16_corazon': (3.30, 4.14), 'f2_furia': (1.75, 2.75)}
    for a_, ts_ in ATQ.items():
        for j_, t_ in enumerate(ts_):
            def _(S, a_=a_): TOMAS[a_][1](S); LIMPIO(S)
            foto(f'atq_{a_}_{j_}', 1184, 666, t_, golpes=TOMAS[a_][2].get('golpes', []), ira=TOMAS[a_][2].get('ira', 0), calienta=TOMAS[a_][2].get('calienta', .8))(_)
    # ------------------------------------------------------------------ las 36 animaciones
    ANI = [('Idle', 1.0, 't'), ('Guardia', .6, 't'), ('Caminar', .5, 'l'), ('Correr', .2, 'l'), ('Volar', .25, 'v'), ('Planear', 1.0, 'v'), ('Dormido', 1.0, 'd'), ('Despierta', 3.6, 'd'), ('Abre_las_alas', 2.2, 'a'),
           ('Rugido', 1.6, 'a'), ('Ternura', 2.6, 'n'), ('Orgullo', 2.9, 'i'), ('Pena', 3.0, 'l'), ('Desconfia', 2.4, 't'), ('Desprecio', 2.0, 'i'), ('Impacto', .16, 't'), ('Impacto_fuerte', .35, 't'), ('Aturdido', 1.0, 't'),
           ('Zarpazo', 1.22, 'i'), ('Dentellada', 1.22, 'l'), ('Coletazo', 1.79, 'a'), ('Derrumbe', 1.20, 'a'), ('Aletazo', 1.05, 'a'), ('Embestida', .95, 't'), ('Picada', 1.6, 'p'), ('Bajo_la_garra', 1.0, 't'), ('Aliento', 2.0, 'a'),
           ('Raices', 1.2, 'l'), ('Lluvia', 1.0, 'a'), ('Prisma', 1.9, 'a'), ('Muralla', 1.1, 'a'), ('Estrella', 2.0, 'a'), ('Reflejo', .8, 't'), ('Corazon', 3.6, 't'), ('Furia', 2.6, 'a'), ('Muerte', 10.8, 'd')]
    VIS = dict(t=((9.4, 2.6, 12.6), (.2, 3.4, 1.0), 42), i=((-8.6, 2.8, 12.2), (-.2, 3.7, 1.0), 43), l=((11.4, 2.2, 3.4), (0, 2.9, .9), 54), a=((7.8, 2.2, 15.6), (0, 4.4, .2), 50), v=((9.6, 4.0, 15.4), (0, 8.0, 0), 46), d=((-7.0, 4.6, 10.4), (-.7, 1.2, .5), 38), n=((-10.6, 2.4, 10.4), (0, 2.6, 2.6), 42), p=((9.0, 2.2, 16.4), (0, 10.4, 3.4), 50))
    for n_, t_, v_ in ANI:
        def _(S, n_=n_, v_=v_, t_=t_):
            f_ = C.CLIPS[n_][2]; LIMPIO(S); no = n_ in ('Aliento', 'Raices', 'Lluvia', 'Prisma', 'Muralla', 'Estrella', 'Reflejo', 'Corazon', 'Furia'); r0 = f_(t_).get('raiz', (0, 0)); S.drag = (lambda t: {**f_(t), 'raiz': (f_(t).get('raiz', (0, 0))[0], f_(t).get('raiz', (0, 0))[1])}); p, m, fv = VIS[v_]; S.camk((0, tuple(np.asarray(p) + V(0, 0, r0[1])), tuple(np.asarray(m) + V(0, 0, r0[1])), fv))
            if no: S.brillo = lambda t: dict(cora=2.2, heridas=3.2, furia=1.0, ojo=1.8, garg=1.1 if n_ in ('Aliento', 'Prisma', 'Furia') else 0, gf=.8 if n_ in ('Aliento', 'Prisma', 'Furia') else 0)
            if n_ == 'Muerte': S.brillo = lambda t: dict(cora=.3, heridas=.6, ojo=.2, crist=1.0)
        foto('ani_' + n_, 390, 300, t_, ira=1 if n_ in ('Aliento', 'Raices', 'Lluvia', 'Prisma', 'Muralla', 'Estrella', 'Reflejo', 'Corazon', 'Furia') else 0, alba=1 if n_ == 'Muerte' else 0)(_)
    # ------------------------------------------------------------------ al lado del ratón ladrón
    @foto('raton', 2400, 1500, 1.0)
    def _(S):
        LIMPIO(S); RP = V(2.75, 0, 4.2); S.drag = lambda t: con(C.guardia(t), cab=(.55, 4.5, 4.4), mira=(17, 9, 4), rumbo=6); S.gato = Cuento(S.c.G, [(0, 'Idle_loop', 1)], [(0, -3.05, 4.1), (2, -3.05, 4.1)], lambda t: 16); S.camk((0, (.7, 2.3, 17.6), (-.1, 3.45, 2.4), 31)); trae_raton(RP, 1.0, -14)
        S.clave = lambda t: ((3.5, 6.5, 17), (0, 3.6, 4), (1, .90, .78), 1250, 3.5); S.contra = lambda t: ((-9, 7, -6), (0, 4, 1), (1, .60, .34), 1000)
    def trae_raton(p, esc, rumbo, t=.5):
        import bpy; from mathutils import Matrix, Vector
        antes = set(bpy.data.objects); ac0 = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.environ.get('GVP', os.path.dirname(os.path.abspath(__file__)) + '/../..') + '/arte3d/pruebas/raton/Raton_Ladron.glb'); nue = [o for o in bpy.data.objects if o not in antes]; ac = [a for a in bpy.data.actions if a not in ac0]; idle = [a for a in ac if a.name.startswith('Idle')]
        for o in nue:
            if o.animation_data: [setattr(k, 'mute', not (k.name.startswith('Idle'))) for k in o.animation_data.nla_tracks]; o.animation_data.action = None
        bpy.context.scene.frame_set(int(t*bpy.context.scene.render.fps)); bpy.context.view_layer.update(); raiz = [o for o in nue if o.parent is None or o.parent not in nue]; B = Matrix.Translation((p[0], -p[2], p[1])) @ Matrix.Rotation(math.radians(rumbo), 4, 'Z') @ Matrix.Scale(esc, 4)
        for o in raiz: o.matrix_world = B @ o.matrix_world
        bpy.context.view_layer.update()
        for o in nue:
            if o.type == 'MESH' and (max(o.matrix_world.to_scale()) < .05*esc or 'cosphere' in o.name): o.hide_render = True
        zs = [(o.matrix_world @ Vector(c))[2] for o in nue if o.type == 'MESH' and not o.hide_render for c in o.bound_box]; print('ratón', len(nue), 'piezas, alto', round(max(zs) - min(zs), 2), 'desde', round(min(zs), 2), [m.name for m in bpy.data.materials][-6:])
    FOTOS_ = {n: TOMAS[n][1] for n in FOTOS}
    d, esc, spp = sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); os.makedirs(d, exist_ok=True); import bpy; c = Cine(640, 360, spp)
    import fnmatch; q_ = sys.argv[5:] or ['*']
    for n in [n for n in FOTOS if any(fnmatch.fnmatch(n, x) for x in q_)]:
        W, H, t = FOTOS[n]; W, H = int(W*esc)//2*2, int(H*esc)//2*2; r = bpy.context.scene.render; r.resolution_x, r.resolution_y = W, H; c.W, c.H = W, H
        try: c.rueda(n, [int(round(t*FPS))], d, letras=True); os.replace(f'{d}/{n}_{int(round(t*FPS)):04d}.jpg', f'{d}/{n}.jpg'); print('lista', n, flush=True)
        except Exception: import traceback; traceback.print_exc()
# ====================================================================== hojas
if len(sys.argv) > 1 and sys.argv[1] == 'hojas':
    import json; from PIL import Image, ImageDraw, ImageFont, ImageFilter
    AQ = os.path.dirname(os.path.abspath(__file__)); F, SAL = sys.argv[2], sys.argv[3]; os.makedirs(SAL, exist_ok=True); FONDO, ORO, BL, SU = (9, 22, 18), (246, 196, 84), (244, 252, 247), (150, 214, 182)
    def L(t, w=800):
        f = ImageFont.truetype(f'{AQ}/Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
    CARDO = lambda t: ImageFont.truetype(f'{AQ}/Cardo-Bold.ttf', t)
    def redondo(im, W, H, r=16, dx=.5, dy=.5):
        k = max(W/im.width, H/im.height); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); x, y = int((im.width - W)*dx), int((im.height - H)*dy); im = im.crop((x, y, x + W, y + H)); m = Image.new('L', (W*2, H*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W*2 - 1, H*2 - 1), r*2, fill=255); return im, m.resize((W, H), Image.LANCZOS)
    def pon(H_, im, x, y, W, H, tx=None, t=22, **k): i, m = redondo(im, W, H, **k); H_.paste(i, (x, y), m); (rotulo(H_, x + 12, y + H - 12, tx, t) if tx else None)
    def rotulo(H_, x, y, tx, t=22):
        f = L(t, 650); w = f.getlength(tx); h = t + 18; c = Image.new('RGBA', (int(w + 28), h), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((0, 0, c.width - 1, h - 1), h//2, fill=(6, 26, 19, 215)); ImageDraw.Draw(c).text((14, h/2), tx, font=f, fill=BL, anchor='lm'); H_.paste(c, (x, y - h), c)
    def cabeza(W, tx, der, sub=None):
        c = Image.new('RGB', (W, 118), FONDO); d = ImageDraw.Draw(c); f = L(46, 900); d.text((22, 60), 'Nv 20', font=f, fill=ORO, anchor='lm'); x = 22 + f.getlength('Nv 20') + 26
        for ch in tx: d.text((x, 60), ch, font=CARDO(62), fill=BL, anchor='lm'); x += CARDO(62).getlength(ch) + 5
        d.text((W - 24, 60), der, font=L(30, 550), fill=SU, anchor='rm'); return c
    A = lambda n: Image.open(f'{F}/{n}.jpg').convert('RGB')
    def diseno():
        W, g = 2400, 12; y = 118; H_ = Image.new('RGB', (W, 4200), FONDO); H_.paste(cabeza(W, 'DRAGÓN ESMERALDA', 'Jefe mundial de los Picos del Aullido'), (0, 0)); w = W - 2*g
        pon(H_, A('retrato'), g, y, w, 1340, r=22)
        try: v = Image.open('/tmp/viejo.jpg').convert('RGB'); marco = Image.new('RGB', (322, 322), BL); i, m = redondo(marco, 322, 322, 22); H_.paste(i, (W - g - 346, y + 994), m); pon(H_, v, W - g - 340, y + 1000, 310, 310, 'antes', 24)
        except FileNotFoundError: pass
        y += 1340 + g
        def fila(ns, h, t=22):
            nonlocal y; n = len(ns); x = g
            for i, (a, tx) in enumerate(ns): q = (w - g*(n - 1))//n; q = w - (q + g)*(n - 1) if i == n - 1 else q; pon(H_, A(a), x, y, q, h, tx, t); x += q + g
            y += h + g
        fila([('frente', 'de frente'), ('perfil', 'de perfil'), ('atras', 'alas de vitral, zurcidas con luz')], 600, 24)
        fila([('ojo_oro', 'un ojo vivo, de oro'), ('ojo_verde', 'el que perdió volvió a crecer en esmeralda'), ('corazon', 'su corazón se ve latir'), ('cicatrices', 'cada herida le sanó en cristal')], 470)
        fila([('huevo', 'el último huevo, mil años sin nacer'), ('espada', 'guarda las armas de los valientes'), ('lanza', 'la cola termina en lanza'), ('tormenta', 'a media vida llega la tormenta')], 470)
        fila([('e_ternura', 'ternura'), ('e_orgullo', 'orgullo'), ('e_pena', 'pena'), ('e_desconfia', 'desconfianza'), ('e_desprecio', 'desprecio'), ('e_descanso', 'descanso'), ('e_furia', 'furia')], 400, 20)
        H_.crop((0, 0, W, y)).save(f'{SAL}/2-diseno-dragon-esmeralda.jpg', quality=91); print('diseno', W, y)
    FIS, ESM = ((214, 96, 52), 'FÍSICO'), ((26, 150, 96), 'ESMERALDA')
    LISTA = [('01_zarpazo', 'Zarpazo', 'Sal del abanico rojo hacia atrás'), ('02_dentellada', 'Dentellada', 'Salta hacia atrás cuando abre la boca'), ('03_coletazo', 'Coletazo', 'Salta por encima de la cola'), ('04_derrumbe', 'Derrumbe', 'Aléjate del círculo antes de que caiga'),
             ('05_aletazo', 'Aletazo', 'Te empuja lejos: no te pares de espaldas al borde'), ('06_embestida', 'Embestida', 'Corre hacia un lado, no hacia atrás'), ('07_picada', 'Picada', 'Sigue la marca: ahí cae'), ('08_bajo_la_garra', 'Bajo la garra', 'El único agarre: 1 segundo de stun y te suelta'),
             ('09_aliento', 'Aliento de esmeralda', 'Sal del abanico: donde pasa, crecen cristales'), ('10_raices', 'Raíces de cristal', 'Párate entre dos franjas'), ('11_lluvia', 'Lluvia de esquirlas', 'Muévete entre los círculos'), ('12_prisma', 'Prisma', 'Parte su aliento en tres: quédate entre dos rayos'),
             ('13_muralla', 'Muralla', 'Busca el pasillo sin rojo y deja pasar la ola'), ('14_estrella', 'Estrella de seis rayos', 'Camina con ella, siempre entre dos rayos'), ('15_reflejo', 'Reflejo', 'Golpea dos veces: primero él, después su reflejo'), ('16_corazon', 'Corazón de la montaña', 'El ataque final: escóndete detrás de un cristal')]
    def ataques():
        W, g = 2400, 14; H_ = Image.new('RGB', (W, 5200), FONDO); H_.paste(cabeza(W, 'DRAGÓN ESMERALDA', '16 ataques: 8 con el cuerpo y 8 de esmeralda'), (0, 0)); d = ImageDraw.Draw(H_); y = 118; cw = (W - 3*g - 26)//2; iw = (cw - 8)//2; ih = round(iw*9/16)
        def una(i, a, n, tip):
            x = g + (i % 2)*(cw + g + 26); col, tag = FIS if i < 8 else ESM; f = CARDO(46); nu = f'{i + 1}'; d.text((x + 4, y + 30), nu, font=f, fill=ORO, anchor='lm'); xx = x + 4 + f.getlength(nu) + 16; d.text((xx, y + 30), n, font=f, fill=BL, anchor='lm'); xx += f.getlength(n) + 18; ft = L(18, 800); tw = ft.getlength(tag)
            d.rounded_rectangle((xx, y + 17, xx + tw + 24, y + 45), 14, fill=col); d.text((xx + 12, y + 31), tag, font=ft, fill=(255, 255, 255), anchor='lm'); d.text((x + 4, y + 73), tip, font=L(27, 550), fill=SU, anchor='lm')
            for j in (0, 1): pon(H_, A(f'atq_{a}_{j}'), x + j*(iw + 8), y + 98, iw, ih)
        def furia():
            nonlocal y; h = 560; q = (W - 3*g)//2; pon(H_, A('atq_f2_furia_0'), g, y, q, h, r=20, dy=.35); pon(H_, A('atq_f2_furia_1'), 2*g + q, y, q, h, r=20, dy=.35); rotulo(H_, g + 18, y + h - 18, 'A media vida: «¡A ELLA NO!»', 34); rotulo(H_, 2*g + q + 18, y + h - 18, 'Llega la tormenta y empiezan los de esmeralda', 34); y += h + 34
        for i, (a, n, t) in enumerate(LISTA):
            if i == 8: furia()
            una(i, a, n, t)
            if i % 2: y += 98 + ih + 28
        H_.crop((0, 0, W, y - 8)).save(f'{SAL}/3-lamina-16-ataques.jpg', quality=90); print('ataques', W, y)
    NOM = dict(Idle='Cuida su cumbre', Guardia='En guardia', Caminar='Camina', Correr='Galopa', Volar='Vuela', Planear='Planea', Dormido='Duerme junto al huevo', Despierta='Despierta', Abre_las_alas='Abre las alas', Rugido='«¡VÁYANSE!»', Ternura='Ternura', Orgullo='Orgullo', Pena='Pena', Desconfia='Desconfianza', Desprecio='Desprecio', Impacto='Golpe', Impacto_fuerte='Golpe fuerte', Aturdido='Aturdido',
               Zarpazo='Zarpazo', Dentellada='Dentellada', Coletazo='Coletazo', Derrumbe='Derrumbe', Aletazo='Aletazo', Embestida='Embestida', Picada='Picada', Bajo_la_garra='Bajo la garra', Aliento='Aliento', Raices='Raíces', Lluvia='Lluvia', Prisma='Prisma', Muralla='Muralla', Estrella='Estrella', Reflejo='Reflejo', Corazon='Corazón', Furia='«¡A ELLA NO!»', Muerte='Se vuelve cristal')
    def animaciones():
        W, g, y = 2400, 12, 118; w = (W - 7*g)//6; h = 300; H_ = Image.new('RGB', (W, y + 6*(h + g)), FONDO); H_.paste(cabeza(W, 'DRAGÓN ESMERALDA', '36 animaciones'), (0, 0))
        for i, (k, n) in enumerate(NOM.items()): pon(H_, A('ani_' + k), g + (i % 6)*(w + g), y + (i//6)*(h + g), w, h, n, 22)
        H_.save(f'{SAL}/4-animaciones-dragon-esmeralda.jpg', quality=91); print('animaciones', H_.size)
    def raton():
        W, g = 2400, 12; im = A('raton'); h = round((W - 2*g)*im.height/im.width); H_ = Image.new('RGB', (W, 118 + h + g), FONDO); H_.paste(cabeza(W, 'DRAGÓN ESMERALDA', 'con el Ratón ladrón y el Maine Coon, a escala'), (0, 0)); pon(H_, im, g, 118, W - 2*g, h, r=22)
        for (x, yy, tx) in json.load(open(f'{F}/raton.json')) if os.path.exists(f'{F}/raton.json') else []: rotulo(H_, int(g + x*(W - 2*g)), int(118 + yy*h), tx, 30)
        H_.save(f'{SAL}/5-dragon-esmeralda-con-el-raton-ladron.jpg', quality=91); print('raton', H_.size)
    for q in sys.argv[4:] or ['diseno']: globals()[q]()
