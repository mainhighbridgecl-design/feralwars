"""Corre las pruebas del servidor (pruebas/*.lua) sin tener Lua instalado: usa el que trae lupa (pip install lupa).
    python3 pruebas/lua.py                    todas
    python3 pruebas/lua.py mascotas guardado  esas
Las que piden los catálogos de juego/datos (guardado, reparto_botin, botin_ragnarok, partida_local, mascotas, stats_raza, golpe_magico, clases, paladin, chaman_mastin) los reciben armados."""
import json, os, sys, tempfile
from pathlib import Path
import lupa.lua54 as L

CON_DATOS = ('guardado', 'reparto_botin', 'botin_ragnarok', 'mascotas', 'stats_raza', 'golpe_magico', 'clases', 'paladin', 'chaman_mastin')
SOLAS = ('fauna_astra', 'gremios', 'sede', 'banco', 'aventura', 'bendiciones')


def literal(x):
    if isinstance(x, dict): return '{' + ','.join('[' + literal(k) + ']=' + literal(v) for k, v in x.items()) + '}'
    if isinstance(x, list): return '{' + ','.join(map(literal, x)) + '}'
    return 'nil' if x is None else json.dumps(x, ensure_ascii=False)


def corre(cual, datos):
    lua = L.LuaRuntime(unpack_returned_tuples=True)
    lua.execute('arg = {}; os.exit = function(c) error("__salir__" .. tostring(c == nil or c == true or c == 0)) end')
    if cual in CON_DATOS: lua.globals().arg[1] = datos
    try:
        lua.execute(f'dofile("pruebas/{cual}.lua")')
    except L.LuaError as e:
        if '__salir__true' not in str(e): print(f'{cual}: FALLA  {e}'); return False
    print(f'{cual}: bien'); return True


if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parent.parent); raiz = Path('juego/datos')
    cuales = sys.argv[1:] or [c for c in SOLAS + CON_DATOS if Path(f'pruebas/{c}.lua').exists()]
    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / 'datos.lua'
        catalogos = {k.relative_to('juego').as_posix(): json.loads(k.read_text('utf8')) for k in list(raiz.glob('*.json')) + [raiz / 'mundo/indice.json']}
        for q in ('stats_raza', 'clases_raza'): catalogos[f'pruebas/{q}.json'] = json.loads(Path(f'pruebas/{q}.json').read_text('utf8'))
        destino.write_text('return ' + literal(catalogos), encoding='utf8')
        bien = [corre(c, str(destino)) for c in cuales]
    sys.exit(0 if all(bien) else 1)
