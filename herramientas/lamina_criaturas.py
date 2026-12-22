"""Lámina con todas las criaturas que hay hoy en el proyecto y el papel que tiene cada una
(mob, minijefe, jefe, jefe elemental o sin rol todavía), para decidir cuáles son jefes y cuáles mobs.

Junta: juego/datos/monstruos.json (con su tinte si reusan un modelo), juego/datos/jefes_elementales.json (todas sus
piezas menos el suelo, el sello y el aliento), los 8 espectros por elemento (con sus partículas en reposo), los paquetes
que mandó el usuario (paquetes/) y los modelos de prueba de arte3d/pruebas. Dibuja cada uno con el visor de herramientas/espectro_elementos (sin Godot).

python3 herramientas/lamina_criaturas.py [salida.jpg]
"""
import sys, os, json, glob, math, re
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos'))
from vista import Escena, render, camara, srgb2lin
from video_mover import F, FC, FM
ESPECTRO = os.environ.get('ESPECTRO', '/tmp/espectro')        # GLB de los espectros (v4; el agua, v6)
CACHE = os.environ.get('LAMINA_CACHE', '/tmp/lamina_criaturas')
TW, TH = 230, 186          # foto de cada criatura
CW, CH = 236, 262          # celda (foto + nombre + papel)
COLS = 12

ROLES = {'mob': ('MOB', (66, 133, 214)), 'minijefe': ('MINIJEFE', (230, 150, 40)), 'jefe': ('JEFE', (214, 64, 64)),
         'jefe_elemental': ('JEFE ELEMENTAL', (150, 84, 214)), 'sin_rol': ('SIN ROL', (120, 130, 140))}
ORDEN_ZONAS = ['bosque', 'pueblo', 'puerto', 'pantano', 'montana', 'fort', 'c_paso_oeste', 'c_paso_este', 'c_ruinas', 'c_selva',
               'c_desierto', 'c_glaciar', 'c_tormenta', 'c_volcan', 'c_sombra']
ELEMENTOS = ['fuego', 'agua', 'naturaleza', 'electrico', 'luz', 'oscuridad']
NOMBRE_ELEMENTO = {'Fuego': 'Fuego', 'Hielo': 'Hielo', 'Oscuridad': 'Oscuridad', 'Tierra': 'Naturaleza', 'Luz': 'Luz', 'Trueno': 'Trueno'}


def nombres_zonas():
    z = {}
    for f in glob.glob(os.path.join(REPO, 'juego/datos/mundo/*.json')):
        for m in re.finditer(r'"([a-z_]+)","nombre":"([^"]+)"', open(f, encoding='utf-8').read()):
            z.setdefault(m.group(1), m.group(2))
    z.setdefault('fort', 'Fortaleza del Huargo'); z.setdefault('bosque', 'Bosque de los Bigotes'); z.setdefault('montana', 'Montañas del Hueso')
    z.setdefault('puerto', 'Puerto Sardina')
    return z


def lista():
    """Secciones: [(título, [criaturas])]; cada criatura es un dict con lo que hace falta para dibujarla y rotularla."""
    zon = nombres_zonas()
    mons = json.load(open(os.path.join(REPO, 'juego/datos/monstruos.json'), encoding='utf-8'))['monstruos']
    rol = lambda m: {'normal': 'mob'}.get(m['rango'], m['rango'])
    def mon(m):
        mod = m.get('malla', m.get('modelo', m['id']))
        return dict(clave='m_' + m['id'], nombre=m['nombre'], rol=rol(m), detalle=f"Nv {m['nivel']} · {zon.get(m['zona'], m['zona'])}",
                    tipo='glb', rutas=[os.path.join(REPO, 'arte3d/monstruos', mod, 'modelo.glb')], tinte=m.get('tinte'))
    orden = lambda m: (ORDEN_ZONAS.index(m['zona']) if m['zona'] in ORDEN_ZONAS else 99, m['nivel'])
    no_animales = [mon(m) for m in sorted([m for m in mons if 'hielo' in m or 'sombra' in m], key=orden)]
    animales = [mon(m) for m in sorted([m for m in mons if not ('hielo' in m or 'sombra' in m)], key=orden)]
    d = json.load(open(os.path.join(REPO, 'juego/datos/jefes_elementales.json'), encoding='utf-8'))
    J = d if isinstance(d, list) else (d.get('jefes') or list(d.values())[0])
    if isinstance(J, dict): J = [dict(v, id=k) for k, v in J.items()]
    J = sorted(J, key=lambda j: ELEMENTOS.index(j['elemento']) if j['elemento'] in ELEMENTOS else 99)
    jefes = [dict(clave='j_' + j['id'], nombre=j['nombre'], rol='jefe_elemental', detalle=f"{j['nombre_elemento']} · {j.get('titulo', '')}",
                  tipo='glb', rutas=[os.path.join(REPO, 'arte3d/jefes_elementales', j['id'], p['archivo']) for k, p in j['partes'].items()
                                     if k not in ('suelo', 'sello', 'aliento')], frente=j.get('frente_yaw', 0.0)) for j in J]
    esp = [('Espectro de Tormenta', 'Eléctrico (el original)', f'{ESPECTRO}/src/Godot/Espectro.glb', None),
           ('Espectro de Magma', 'Fuego', f'{ESPECTRO}/v4/Espectro_Fuego.glb', ('Fuego', 4)),
           ('Espectro de la Marea', 'Agua (kit propio)', f'{ESPECTRO}/v6/Espectro_Agua.glb', ('Agua', 5)),
           ('Espectro de Hielo', 'Hielo', f'{ESPECTRO}/v4/Espectro_Hielo.glb', ('Hielo', 4)),
           ('Espectro de Naturaleza', 'Naturaleza', f'{ESPECTRO}/v4/Espectro_Naturaleza.glb', ('Naturaleza', 4)),
           ('Espectro de Luz', 'Luz', f'{ESPECTRO}/v4/Espectro_Luz.glb', ('Luz', 4)),
           ('Espectro de Oscuridad', 'Oscuridad', f'{ESPECTRO}/v4/Espectro_Oscuridad.glb', ('Oscuridad', 4)),
           ('Espectro sin elemento', 'Sin elemento', f'{ESPECTRO}/v4/Espectro_Sin_elemento.glb', ('Sin_elemento', 4))]
    espectros = [dict(clave='e_' + str(k), nombre=n, rol='sin_rol', detalle=dt + ' · aún no está en el mundo', tipo='espectro', rutas=[r],
                      efectos=ef) for k, (n, dt, r, ef) in enumerate(esp)]
    pruebas = []
    def prueba(ruta, nombre, detalle, **k):
        pruebas.append(dict(clave='p_' + os.path.basename(ruta)[:-4], nombre=nombre, rol='sin_rol', detalle=detalle, tipo='glb', rutas=[ruta],
                            anim='Idle_loop', **k))
    for ruta, nombre, rol, detalle in (                       # paquetes que mandó el usuario (paquetes/), antes de entrar al juego
            (os.path.join(REPO, 'paquetes/heraldo_v6/Godot/Heraldo.glb'), 'Heraldo Cabrío V6', 'mob', 'versión nueva · aún no está en el juego'),):
        if os.path.exists(ruta):
            pruebas.append(dict(clave='q_' + nombre.replace(' ', '_'), nombre=nombre, rol=rol, detalle=detalle, tipo='glb', rutas=[ruta],
                                anim='Idle_loop'))
    P = os.path.join(REPO, 'arte3d/pruebas')
    for el in ('Trueno', 'Fuego', 'Hielo', 'Oscuridad', 'Tierra', 'Luz'):
        r = f'{P}/dragones_elementos/Dragon_{el}_Vivo.glb' if el != 'Luz' else f'{P}/dragon_luz/Dragon_Luz_Vivo.glb'
        prueba(r, 'Dragón del Trueno' if el == 'Trueno' else f'Dragón de {NOMBRE_ELEMENTO[el]}', 'modelo de prueba')
    for fam, nom, carp, cola, normal in (('Grifo', 'Grifo', 'grifos', 'Animado', True), ('Invocador', 'Invocador', 'invocadores', 'Animado', False),
                                         ('Mantis', 'Mantis', 'mantis', 'Animado', True), ('Mantis_Hembra', 'Mantis Hembra', 'mantis', 'Animado', True)):
        if normal:
            prueba(f'{P}/{carp}/{fam}_{"Normal_" if fam != "Mantis_Hembra" else ""}{cola}.glb', nom, 'modelo de prueba')
        for el in ('Fuego', 'Hielo', 'Oscuridad', 'Tierra', 'Luz'):
            prueba(f'{P}/{carp}/{fam}_{el}_{cola}.glb', f'{nom} de {NOMBRE_ELEMENTO[el]}', 'modelo de prueba')
    prueba(f'{P}/leon_alba/Leon_del_Alba.glb', 'León del Alba', 'modelo nuevo (Luz)', luz_juego=True)
    pruebas = [x for x in pruebas if os.path.exists(x['rutas'][0])]
    return [(f'MOBS DE ZONA (no animales)  ·  en el juego', no_animales),
            (f'ANIMALES Y BESTIAS  ·  en el juego, por zona', animales),
            (f'JEFES ELEMENTALES  ·  en el juego, todavía sin lugar en el mapa', jefes),
            (f'ESPECTROS POR ELEMENTO  ·  paquete de prueba de Godot', espectros),
            (f'MODELOS NUEVOS Y DE PRUEBA  ·  todavía fuera del juego', pruebas)]


def unir(escenas):
    """Junta varias piezas (un GLB por pieza) en una sola escena para dibujarlas juntas."""
    base = escenas[0]
    for e in escenas[1:]:
        on, om, omat = len(base.nodos), len(base.prims), len(base.j.get('materials', []))
        for n in e.nodos:
            n2 = dict(n)
            if 'mesh' in n2: n2['mesh'] += om
            if 'children' in n2: n2['children'] = [c + on for c in n2['children']]
            base.nodos.append(n2)
        for c, p in e.padre.items(): base.padre[c + on] = p + on
        for mi, L in e.prims.items():
            base.prims[mi + om] = [(Pp, idx, C, None if mat is None else mat + omat) for Pp, idx, C, mat in L]
        base.j.setdefault('materials', []).extend(e.j.get('materials', []))
    if len(escenas) > 1: base.anims = {}      # las piezas de los jefes no traen clips
    return base


def foto(c):
    """Dibuja una criatura encuadrada en su foto (cámara 3/4 de frente)."""
    salida = os.path.join(CACHE, c['clave'] + '.png')
    if os.path.exists(salida): return salida
    esc = unir([Escena(r) for r in c['rutas']])
    for mi, L in esc.prims.items():          # colores en bytes (0-255, en sRGB): a lineal; los decimales vienen lineales y pueden pasar apenas de 1
        esc.prims[mi] = [(Pp, idx, C if C is None or C.max() <= 1.5 else srgb2lin(C/(65535.0 if C.max() > 255 else 255.0)), mat)
                         for Pp, idx, C, mat in L]
    if c.get('tinte'):
        t = np.array(c['tinte'], float)
        for mi, L in esc.prims.items():
            esc.prims[mi] = [(Pp, idx, None if C is None else np.clip(C*t, 0, 1), mat) for Pp, idx, C, mat in L]
        for m in esc.j.get('materials', []):
            pb = m.get('pbrMetallicRoughness', {})
            if 'baseColorFactor' in pb: pb['baseColorFactor'] = [*list(np.clip(np.array(pb['baseColorFactor'][:3])*t, 0, 1)), pb['baseColorFactor'][3]]
    if c.get('luz_juego'):                   # materiales medidos para la luz de Godot: el color va a la mitad y el brillo entero; acá se compensa
        for m in esc.j.get('materials', []):
            pb = m.get('pbrMetallicRoughness', {}); f = pb.get('baseColorFactor', [1, 1, 1, 1]); pb['baseColorFactor'] = [*(q*2 for q in f[:3]), f[3]]
            m['emissiveFactor'] = [q*4.5 for q in m.get('emissiveFactor', [0, 0, 0])]
    anim = c.get('anim') if c.get('anim') in esc.anims else ('Idle_loop' if 'Idle_loop' in esc.anims else None)
    t0 = 1.2 if c['tipo'] == 'espectro' else 0.0
    mundo = esc.pose(anim, t0)
    pts = []
    for i, n in enumerate(esc.nodos):
        if 'mesh' not in n: continue
        m = mundo[i]
        if abs(np.linalg.det(m[:3, :3])) < 1e-6: continue
        for Pp, idx, C, mat in esc.prims[n['mesh']]:
            pts.append(Pp[::max(1, len(Pp)//500)] @ m[:3, :3].T + m[:3, 3])
    pts = np.concatenate(pts)
    lo, hi = np.percentile(pts, 0.5, axis=0), np.percentile(pts, 99.5, axis=0)
    cen = (lo + hi)/2; rad = 0.5*float(np.linalg.norm(hi - lo))
    giro = c.get('frente', 0.0) - 0.55
    fov = 30.0
    cam = camara(giro=giro, altura=0.3, distancia=rad/math.tan(math.radians(fov/2))*1.02, foco=tuple(cen))
    P = pl = None; L = ()
    if c['tipo'] == 'espectro' and c.get('efectos'):
        import vfx, espectro2 as E2
        A = vfx.anclas_cuerpo(E2.Ctx(f'{ESPECTRO}/src/Godot/Demo.glb'))
        sim = vfx.Simulador(esc, vfx.efectos_de(c['efectos'][0], A, version=c['efectos'][1]), fps=30); sim.fijar('Idle_loop')
        P, pl = sim.particulas(t0); L = sim.luces(t0)
    img = render(esc, mundo, W=TW, H=TH, cam=cam, fov=fov, ss=2, particulas=P, planos=pl, luces=L)
    Image.fromarray(img).save(salida)
    return salida


def pastilla(d, x, y, texto, color, fuente):
    w = d.textlength(texto, font=fuente)
    d.rounded_rectangle((x, y, x + w + 14, y + 20), radius=10, fill=color)
    d.text((x + 7, y + 2), texto, font=fuente, fill=(255, 255, 255))
    return x + w + 22


def lamina(secciones, salida):
    ftit, fsub, fsec = F(FC, 46), F(FM, 19, 500), F(FM, 21, 700)
    fnom, fdet, fpas = F(FM, 15, 700), F(FM, 12, 500), F(FM, 11, 700)
    alto = 150 + sum(64 + CH*math.ceil(len(l)/COLS) for _, l in secciones) + 30
    W = COLS*CW + 40
    im = Image.new('RGB', (W, alto), (24, 30, 42)); d = ImageDraw.Draw(im)
    total = sum(len(l) for _, l in secciones)
    d.text((24, 22), f'Feral Wars  ·  todas las criaturas que hay hoy ({total})', font=ftit, fill=(240, 243, 250))
    x = 26; d.text((x, 92), 'Papel de cada una:', font=fsub, fill=(190, 200, 215)); x += 200
    for k in ('mob', 'minijefe', 'jefe', 'jefe_elemental', 'sin_rol'):
        x = pastilla(d, x, 93, ROLES[k][0], ROLES[k][1], fpas)
    y = 150
    for titulo, l in secciones:
        d.text((24, y + 14), f'{titulo}  ({len(l)})', font=fsec, fill=(120, 214, 230))
        d.line((24, y + 48, W - 24, y + 48), fill=(70, 82, 104), width=2)
        y += 64
        for k, c in enumerate(l):
            cx, cy = 20 + (k % COLS)*CW, y + (k//COLS)*CH
            im.paste(Image.open(os.path.join(CACHE, c['clave'] + '.png')), (cx + 3, cy))
            nombre = c['nombre']; fn = fnom
            while d.textlength(nombre, font=fn) > CW - 10 and fn.size > 11: fn = F(FM, fn.size - 1, 700)
            d.text((cx + 5, cy + TH + 6), nombre, font=fn, fill=(245, 247, 252))
            r, col = ROLES[c['rol']]
            x2 = pastilla(d, cx + 4, cy + TH + 28, r, col, fpas)
            det = c['detalle']
            while det and d.textlength(det, font=fdet) > CW - 10: det = det[:-2].rstrip(' ·') + '…'
            d.text((cx + 5, cy + TH + 53), det, font=fdet, fill=(170, 180, 198))
        y += CH*math.ceil(len(l)/COLS)
    im.save(salida, quality=90)
    return im.size


if __name__ == '__main__':
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'referencias/monstruos/todas_las_criaturas.jpg')
    os.makedirs(CACHE, exist_ok=True)
    secciones = lista()
    todas = [c for _, l in secciones for c in l]
    pesadas = sorted(todas, key=lambda c: -sum(os.path.getsize(r) for r in c['rutas'] if os.path.exists(r)))
    with Pool(2) as pool:
        for k, _ in enumerate(pool.imap_unordered(foto, pesadas)):
            if k % 10 == 0: print('fotos', k, '/', len(todas), flush=True)
    print('lámina', lamina(secciones, salida), salida)
