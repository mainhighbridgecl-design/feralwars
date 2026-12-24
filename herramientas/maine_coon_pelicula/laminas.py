"""Las láminas con cuadros de la película: lo que siente y sus quince habilidades."""
import sys
import numpy as np, cv2
src = open('/tmp/peli/monta.py').read().replace('\nmain()\n', '\n'); sys.argv = ['x']; exec(src)
def cuadros(n, ts):
    it = leer(n); next(it); k = {int(round(t*F)): t for t in ts}; o = {}
    for i, c in enumerate(it):
        if i in k: o[k[i]] = c
        if len(o) == len(k): break
    it.close(); return o
TW, TH, G = 540, 360, 10
def hoja(titulo, sub, L, sal, cols=3):
    por = {}
    for n, t, *_ in L: por.setdefault(n, []).append(t)
    C = {n: cuadros(n, ts) for n, ts in por.items()}; filas = (len(L) + cols - 1)//cols; W_ = cols*TW + (cols + 1)*G; H_ = 128 + filas*(TH + G) + G; im = np.zeros((H_, W_, 3), np.uint8); im[:] = (34, 24, 46)
    for i, (n, t, nom, cx, cy, an, *x) in enumerate(L):
        c = C[n][t]; al = an*TH/TW; x0 = int(np.clip(cx - an/2, 0, W - an)); y0 = int(np.clip(cy - al/2, 0, H - al)); q = cv2.resize(c[y0:int(y0 + al), x0:x0 + an], (TW, TH), interpolation=cv2.INTER_AREA if an > TW else cv2.INTER_CUBIC); f, k = divmod(i, cols); y, xx = 128 + f*(TH + G), G + k*(TW + G); im[y:y + TH, xx:xx + TW] = q
    p = Image.fromarray(im); d = ImageDraw.Draw(p); d.text((G + 14, 20), titulo, font=fuente(52, 'Black'), fill=BLANCO); d.text((G + 16, 80), sub, font=fuente(25, 'Bold'), fill=ORO)
    for i, (n, t, nom, *_) in enumerate(L):
        f, k = divmod(i, cols); y, xx = 128 + f*(TH + G), G + k*(TW + G); ft = fuente(27, 'ExtraBold'); d.text((xx + 16, y + TH - 46), nom, font=ft, fill=BLANCO, stroke_width=5, stroke_fill=(30, 18, 40))
    p.save(sal, quality=91); print(sal, p.size)
hoja('MAINE COON · lo que siente', 'todo pasa solo, según lo que le ocurre en el juego', [
 ('emo1', .95, 'Se asusta', 560, 330, 760), ('emo1', 3.4, 'Se enoja', 610, 330, 760), ('emo1', 5.3, 'Se ríe', 600, 340, 760),
 ('emo1', 8.6, 'Posa orgulloso', 600, 370, 860), ('emo1', 10.8, 'Baila', 620, 380, 760), ('emo1', 13.7, 'Sube de nivel', 620, 350, 860),
 ('emo2', 1.2, 'Lo derrotan', 640, 500, 760), ('emo2', 4.6, 'Lo reviven', 640, 330, 860), ('emo2', 7.4, 'Con poca vida', 620, 360, 860),
 ('emo2', 9.1, 'Mareado', 620, 340, 860), ('emo3', 1.9, 'Saluda a un amigo', 660, 400, 960), ('emo3', 6.5, 'Ronronea', 640, 350, 1000),
 ('ocio1', 1.2, 'Se lame', 610, 330, 760), ('ocio1', 4.3, 'Se peina la melena', 630, 330, 760), ('ocio1', 7.7, 'Juega con su ovillo', 620, 350, 700),
 ('ocio1', 11.9, 'Se estira', 620, 360, 820), ('ocio2', 1.5, 'Se sienta', 600, 380, 760), ('ocio2', 5.7, 'Se duerme', 600, 350, 760)], '/tmp/peli/emociones.jpg')
h = {c[2]: (n, c[0]) for n in ('hab_mandoble', 'hab_defensa', 'hab_furia') for c in e(n)['cosas'] if c[1] == 'hab'}
D = {'tajo_giratorio': (.36, 640, 400, 900), 'embestida': (.40, 560, 420, 860), 'estocada_del_leon': (.20, 520, 380, 960), 'golpe_partidor': (.34, 640, 380, 860), 'corte_del_rey': (.40, 640, 360, 980), 'grito_de_guerra': (.30, 620, 380, 960), 'muro_de_acero': (.72, 700, 380, 860), 'golpe_de_pomo': (.30, 560, 360, 860), 'segundo_aliento': (.62, 640, 340, 860), 'fortaleza': (1.0, 640, 420, 960), 'rugido': (1.0, 620, 300, 1000), 'salto_aplastante': (.66, 640, 420, 900), 'tajo_doble': (.22, 600, 380, 900), 'torbellino_de_acero': (.95, 640, 400, 1000), 'furia_del_bosque': (.95, 620, 330, 960)}
hoja('MAINE COON · sus 15 habilidades', 'mandoble · defensa · furia', [(h[k][0], round(h[k][1] + v[0], 3), N[k], *v[1:]) for k, v in D.items()], '/tmp/peli/habilidades.jpg')
