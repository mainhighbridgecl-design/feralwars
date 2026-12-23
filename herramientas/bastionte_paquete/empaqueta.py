"""Arma Bastionte_V4_Paquete.zip a partir del V3 descomprimido y de lo que hay en el repo.
    python3 herramientas/bastionte_paquete/empaqueta.py <carpeta del V3> <carpeta de salida>
Del V3 se copian, sin tocar, los sonidos con su mapa, el mapa de efectos, su prueba de efectos y los programas que hacen los sonidos."""
import hashlib, json, os, shutil, sys, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); V3, SAL = sys.argv[1], sys.argv[2]; P = os.path.join(SAL, 'Bastionte_V4_Paquete')
shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
def pon(de, a): a = os.path.join(P, a); os.makedirs(os.path.dirname(a), exist_ok=True); shutil.copyfile(de, a)
for f, a in (('project.godot', 'project.godot'), ('demo.gd', 'demo.gd'), ('raton.gd', 'demo/raton.gd'), ('LEEME_BASTIONTE_V4.md', 'LEEME_BASTIONTE_V4.md'), ('LEEME_VFX.md', 'efectos/LEEME_VFX.md'), ('bastionte_vfx.gd', 'efectos/bastionte_vfx.gd'), ('test_cuerpo.gd', 'pruebas/test_cuerpo.gd'), ('huesos_v3.json', 'pruebas/huesos_v3.json')): pon(os.path.join(AQUI, f), a)
pon(os.path.join(RAIZ, 'herramientas/lumisan_paquete/pasto.gdshader'), 'demo/pasto.gdshader')
open(os.path.join(P, 'demo.tscn'), 'w').write('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://demo.gd" id="1"]\n\n[node name="Demo" type="Node3D"]\nscript = ExtResource("1")\n')
for f in sorted(os.listdir(os.path.join(V3, 'sonidos'))):
    if f.endswith(('.wav', '.json', '.gd')): pon(os.path.join(V3, 'sonidos', f), 'sonidos/' + f)
    elif f.endswith('.py'): pon(os.path.join(V3, 'sonidos', f), 'fuentes/v3/' + f)
pon(os.path.join(V3, 'efectos/eventos_vfx.json'), 'efectos/eventos_vfx.json'); pon(os.path.join(V3, 'test_vfx.gd'), 'pruebas/test_vfx.gd')
L = os.path.join(RAIZ, 'juego3d/mascotas/bastionte')
for d, _, fs in os.walk(L):
    for f in fs:
        if not f.endswith(('.import', '.uid')): pon(os.path.join(d, f), 'bastionte/' + os.path.relpath(os.path.join(d, f), L))
pon(os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb'), 'demo/gato.glb')
for c in ('ojos', 'boca'): pon(os.path.join(RAIZ, f'arte3d/caras/gato_maine_coon/vestida_{c}_0.glb'), f'demo/gato_{c}.glb')
pon(os.path.join(RAIZ, 'arte3d/monstruos/raton_ladron/modelo.glb'), 'demo/raton.glb')
for f in ('voxel.gdshader', 'facetado.gdshader'): pon(os.path.join(RAIZ, 'juego3d/materiales', f), 'demo/' + f)
for f in ('bastionte.py', 'bastionte_clips.py', 'bastionte_efectos.py', 'piel_suave.py', 'prismas.py'): pon(os.path.join(RAIZ, 'herramientas', f), 'fuentes/herramientas/' + f)
pon(os.path.join(RAIZ, 'arte3d/pruebas/bastionte/Bastionte_V3.glb'), 'fuentes/arte3d/pruebas/bastionte/Bastionte_V3.glb'); open(os.path.join(P, 'fuentes/.gdignore'), 'w').close()
m = json.load(open(os.path.join(V3, 'manifest.json'))); m['asset'] = 'Bastionte_V4'; json.dump(m, open(os.path.join(P, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    n = 0; z = os.path.join(SAL, 'Bastionte_V4_Paquete.zip'); os.path.exists(z) and os.remove(z)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
        for d, _, fs in os.walk(P):
            for f in sorted(fs): r = os.path.join(d, f); o.write(r, os.path.relpath(r, SAL)); n += 1
    print(n, 'archivos', round(os.path.getsize(z)/1e6, 1), 'MB', hashlib.md5(open(z, 'rb').read()).hexdigest()[:8])
