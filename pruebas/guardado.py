"""Corre pruebas/guardado.lua con los catálogos de juego/datos (como red_local.py). Desde la raíz."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def literal(x):
    if isinstance(x, dict):
        return '{' + ','.join('[' + literal(k) + ']=' + literal(v) for k, v in x.items()) + '}'
    if isinstance(x, list):
        return '{' + ','.join(map(literal, x)) + '}'
    return 'nil' if x is None else json.dumps(x, ensure_ascii=False)


if __name__ == '__main__':
    raiz = Path('juego/datos')
    nombres = 'aventura battleground bendiciones campamentos equipo forja habilidades historia mascotas mercado monstruos santuarios mundo/indice'.split()
    datos = {(raiz / (k + '.json')).relative_to('juego').as_posix(): json.loads((raiz / (k + '.json')).read_text('utf8'))
             for k in nombres}
    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / 'datos.lua'
        destino.write_text('return ' + literal(datos), encoding='utf8')
        lua = shutil.which('lua') or shutil.which('lua5.3') or shutil.which('lua5.4') or 'texlua'
        sys.exit(subprocess.call([lua, "pruebas/guardado.lua", str(destino)] + sys.argv[1:]))
