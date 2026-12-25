"""Revisa esta guía antes de subirla: si algo queda mal escrito en SKILL.md, deja de cargarles a todos.

    python3 .claude/skills/personajes-jugables-feral-wars/scripts/revisar.py

Dice LISTO o qué hay que arreglar. Lo que empieza con «ojo» es un aviso y no impide subir. Solo usa lo que trae Python.
"""
import fnmatch, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mal, ojo = [], []
lee = lambda r: open(os.path.join(AQUI, r), encoding='utf-8').read()
todos = [os.path.relpath(os.path.join(d, f), AQUI) for d, _, fs in os.walk(AQUI) for f in fs if '__pycache__' not in d]
guias = sorted(f for f in todos if f.endswith('.md'))
sin_codigo = lambda s: re.sub(r'`[^`\n]*`', '', re.sub(r'^```.*?^```', '', s, flags=re.S | re.M))


def cabecera():
    s = lee('SKILL.md'); q = re.match(r'---\n(.*?)\n---\n', s, re.S)
    if not q: mal.append('SKILL.md tiene que empezar con la cabecera entre dos líneas «---»'); return
    d = dict(re.findall(r'^([a-z-]+):[ \t]*(.*)$', q[1], re.M)); nombre, desc = d.get('name', '').strip('"\' '), d.get('description', '').strip()
    if nombre != os.path.basename(AQUI): mal.append(f'name es «{nombre}» y la carpeta se llama «{os.path.basename(AQUI)}»: tienen que ser iguales')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', nombre) or len(nombre) > 64: mal.append('name: solo minúsculas, números y guiones, hasta 64')
    con_comillas = len(desc) > 1 and desc[0] == desc[-1] == '"'
    if not con_comillas: mal.append('description va entre comillas dobles y en una sola línea: con dos puntos adentro y sin comillas, no se puede leer')
    texto = desc[1:-1] if con_comillas else desc
    if '"' in texto.replace('\\"', ''): mal.append('description: tiene comillas dobles adentro; usar «»')
    if not 40 < len(texto) <= 1024: mal.append(f'description mide {len(texto)} letras: entre 40 y 1.024')
    if '<' in texto or '>' in texto: mal.append('description: sin los signos de menor y mayor')
    n = s.count('\n')
    if n >= 500: mal.append(f'SKILL.md tiene {n} líneas: menos de 500; pasar el detalle a references/')
    elif n > 250: ojo.append(f'SKILL.md ya tiene {n} líneas: conviene pasar detalle a references/')


def enlaces():
    llega = {'SKILL.md'}
    for g in guias:
        for a in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', sin_codigo(lee(g))):
            if re.match(r'[a-z]+:', a): continue
            r = os.path.normpath(os.path.join(os.path.dirname(g), a))
            if os.path.exists(os.path.join(AQUI, r)): llega.add(r)
            else: mal.append(f'{g} enlaza a {a}, que no existe')
    for f in todos:
        if f.startswith(('references', 'assets')) and f not in llega: mal.append(f'{f} no está enlazado desde ninguna parte: nadie lo va a encontrar')


def limpieza():
    for f in todos:
        kb = os.path.getsize(os.path.join(AQUI, f))/1024
        if kb > 600: mal.append(f'{f} pesa {kb:.0f} KB: hasta 600')
        if not f.endswith(('.md', '.py', '.sh', '.json', '.txt')): continue
        s = lee(f)
        if re.search(r'^(<{7}|>{7}|={7})( |$)', s, re.M): mal.append(f'{f}: quedó un choque de git sin resolver')
        if f.endswith('.py'): continue
        for que, r in (('una clave', r'gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN'), ('un correo', r'[\w.+-]+@[\w-]+\.[a-z]{2,}'), ('un enlace a un chat', r'claude\.ai/(?:chat|code)/')):
            if re.search(r, s): mal.append(f'{f}: parece que hay {que}: sacarlo, que esto lo lee mucha gente')
        if f != 'SKILL.md' and s.count('\n') > 250: ojo.append(f'{f} ya tiene {s.count(chr(10))} líneas: conviene partirlo')


def archivos_del_juego():
    """¿Siguen existiendo los archivos que la guía nombra? Mira las ramas que haya bajadas."""
    git = lambda *a: subprocess.run(['git', '-C', AQUI, *a], capture_output=True, text=True)
    ramas = [r for r in ('origin/cuenta-b', 'origin/main') if git('rev-parse', '-q', '--verify', r).returncode == 0]
    hay = {l for r in ramas for l in git('ls-tree', '-r', '--name-only', '--full-tree', r).stdout.splitlines()}
    if not hay: ojo.append('no hay ramas del juego bajadas: no se revisó que existan los archivos que nombra la guía'); return
    nombres = {os.path.basename(h) for h in hay} | {os.path.basename(t) for t in todos}
    for g in guias:
        for t in sorted(set(re.findall(r'`([\w./*-]+\.(?:py|gd|gdshader|tscn|json|glb|ogg|sh|md|c))`', lee(g)))):
            if os.path.exists(os.path.join(AQUI, t)) or os.path.exists(os.path.join(AQUI, os.path.dirname(g), t)): continue
            if '*' in t: esta = any(fnmatch.fnmatch(h, '*' + t) for h in hay)
            else: esta = t in nombres if '/' not in t else any(h == t or h.endswith('/' + t) for h in hay)
            if not esta and not t.startswith('_'): ojo.append(f'{g} nombra {t}, que no está en {" ni en ".join(ramas)}')


if not os.path.exists(os.path.join(AQUI, 'SKILL.md')): sys.exit('no encuentro SKILL.md en ' + AQUI)
for f in (cabecera, enlaces, limpieza, archivos_del_juego): f()
for x in ojo: print('ojo:', x)
for x in mal: print('MAL:', x)
print(f'{len(guias)} archivos de texto y {len(todos) - len(guias)} de apoyo.', 'LISTO' if not mal else f'Arreglar {len(mal)} cosas antes de subir')
sys.exit(1 if mal else 0)
